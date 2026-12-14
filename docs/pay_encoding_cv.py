"""Reproduce exploratory TRAIN-CV tables from saved v0.4 evidence; stdlib only.

No data loading, estimator import, fit, prediction, calibration, or SHAP path.
Output directory must be new. See docs/pay_encoding_cv.md for interpretation.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def object_hash(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'),
                     ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def load(path):
    def reject(value):
        raise ValueError(f'Invalid JSON constant: {value}')
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(path.read_text(), parse_constant=reject, object_pairs_hook=unique)


def complexity(row):
    p = row['params']
    if row['model'] == 'lr':
        return (p['C'],)
    if row['model'] == 'tree':
        return (p['max_depth'], -p['min_samples_leaf'])
    return (p['n_estimators'], p['max_depth'], p['learning_rate'])


def choose(rows):
    """Exact executed K04 tolerance; PAY/weight fixed by caller in supplement."""
    maximum = max(r['roc_auc'] for r in rows)
    eligible = [r for r in rows if maximum - r['roc_auc'] <= 1e-4 + 1e-15]
    return min(eligible, key=lambda r: (-r['average_precision'], *complexity(r),
               ['numeric', 'onehot', 'hybrid'].index(r['pay']),
               ['uniform', 'balanced'].index(r['weight']), r['index']))


def write_csv(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--registry-commit', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inputs = {name: args.evidence / name for name in
              ('cv-candidates.json', 'cv-fold-scores.csv', 'cv-selection.json')}
    before = {name: digest(path) for name, path in inputs.items()}
    before['config'] = digest(args.config)
    spec, saved, selection = load(args.config), load(inputs['cv-candidates.json']), load(inputs['cv-selection.json'])
    assert selection['status'] == 'complete' and selection['cv_fits'] == 570
    assert selection['test_scored'] is False
    assert selection['context']['provenance']['git_commit'] == '1da491c2226c5a5f52ec52ebf947bb7e792e4278'
    assert spec['tuning']['cv_folds'] == 5 and spec['tuning']['random_state'] == 57721
    expected = []
    for model in ('lr', 'tree', 'xgb'):
        grid = spec['tuning'][model]
        for index, (values, pay, weight) in enumerate(itertools.product(
                itertools.product(*grid.values()), spec['preprocessing']['pay_order'], spec['weights']['order'])):
            row = dict(model=model, params=dict(zip(grid, values)), pay=pay, weight=weight, index=index)
            row['candidate_id'] = object_hash(row)
            expected.append(row)
    assert len(saved) == len(expected) == 114
    assert [{k: r[k] for k in e} for r, e in zip(saved, expected)] == expected
    with inputs['cv-fold-scores.csv'].open(newline='') as stream:
        reader = csv.DictReader(stream)
        folds = list(reader)
        assert all(None not in r and set(r) == set(reader.fieldnames) and all(v is not None for v in r.values()) for r in folds)
    assert len(folds) == 570 and len({r['fit_id'] for r in folds}) == 570
    grouped = {}
    for row in folds:
        key = (row['model'], int(row['candidate_index']))
        grouped.setdefault(key, []).append(row)
        candidate = next(c for c in expected if (c['model'], c['index']) == key)
        assert row['fit_id'] == object_hash(dict(cv_id=selection['cv_id'], candidate_id=candidate['candidate_id'], fold=int(row['fold'])))
        assert int(row['attempts']) == 1 and int(row['warnings']) == 0
        assert all(math.isfinite(float(row[k])) and 0 <= float(row[k]) <= 1 for k in ('roc_auc', 'average_precision', 'brier', 'ece'))
    assert len(grouped) == 114
    recomputed = []
    for row in saved:
        records = grouped[row['model'], row['index']]
        assert sorted(int(r['fold']) for r in records) == list(range(5))
        means = {k: statistics.mean(float(r[k]) for r in records) for k in ('roc_auc', 'average_precision', 'brier', 'ece')}
        assert all(math.isclose(means[k], row[k], rel_tol=0, abs_tol=1e-15) for k in means)
        # Retain executed np.mean values for exact boundary/tie semantics; verify them above.
        recomputed.append(row)
    for model in ('lr', 'tree', 'xgb'):
        rows = [r for r in recomputed if r['model'] == model]
        assert choose(rows)['candidate_id'] == selection['winners'][model]['candidate_id']
        assert choose([r for r in rows if r['weight'] == 'uniform'])['candidate_id'] == selection['uniform'][model]['candidate_id']
    output = []
    for model, weight, pay in itertools.product(('lr', 'tree', 'xgb'), ('uniform', 'balanced'), ('onehot', 'hybrid')):
        rows = [r for r in recomputed if (r['model'], r['weight'], r['pay']) == (model, weight, pay)]
        assert len(rows) == {'lr': 5, 'tree': 6, 'xgb': 8}[model]
        winner = choose(rows)
        records = grouped[model, winner['index']]
        row = dict(model=model, weight=weight, pay=pay, candidate_index=winner['index'],
                   candidate_id=winner['candidate_id'], params=json.dumps(winner['params'], sort_keys=True), n_folds=5)
        for metric in ('roc_auc', 'average_precision'):
            values = [float(r[metric]) for r in records]
            row[metric + '_mean'] = statistics.mean(values)
            row[metric + '_sd'] = statistics.stdev(values)
        output.append(row)
    deltas = []
    for model, weight in itertools.product(('lr', 'tree', 'xgb'), ('uniform', 'balanced')):
        one, hybrid = [r for r in output if r['model'] == model and r['weight'] == weight]
        deltas.append(dict(model=model, weight=weight, onehot_candidate_index=one['candidate_index'],
                           hybrid_candidate_index=hybrid['candidate_index'],
                           delta_roc_auc=hybrid['roc_auc_mean']-one['roc_auc_mean'],
                           delta_average_precision=hybrid['average_precision_mean']-one['average_precision_mean']))
    args.output.mkdir(parents=True, exist_ok=False)
    write_csv(args.output / 'conditions.csv', output)
    write_csv(args.output / 'deltas.csv', deltas)
    meta = dict(status='exploratory_train_cv_not_main_results', new_fits=0, new_predictions=0, new_shap=0,
                source_cv_commit=selection['context']['provenance']['git_commit'], registry_commit=args.registry_commit,
                cv_id=selection['cv_id'], context=selection['context'], input_sha256=before,
                script_sha256=digest(Path(__file__)), scoring='raw class1 ROC-AUC / average_precision; unweighted fold validation',
                selection='within each model/PAY/weight: AUC within 0.0001 (+1e-15 numerical guard) of max; AP descending; simplicity; stable index',
                aggregation='mean and sample SD ddof=1 of five fold scores; no fold CI or test',
                main_weight_policy='pending_owner_decision', condition_rows=12, delta_rows=6,
                output_sha256={name: digest(args.output / name) for name in ('conditions.csv', 'deltas.csv')})
    (args.output / 'metadata.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    lines = ['# TRAIN-CV thăm dò: one-hot và hybrid', '',
             'Mean ± SD mẫu (ddof=1), năm fold; hai strata trọng số riêng. Tham số được tune lại trong từng condition, không phải tác động nhân quả thuần của encoding.', '',
             '| Model | Weight | PAY | Index | Params | ROC-AUC | AP |', '|---|---|---|---:|---|---:|---:|']
    for r in output:
        lines.append(f"| {r['model']} | {r['weight']} | {r['pay']} | {r['candidate_index']} | `{r['params']}` | {r['roc_auc_mean']:.6f} ± {r['roc_auc_sd']:.6f} | {r['average_precision_mean']:.6f} ± {r['average_precision_sd']:.6f} |")
    lines += ['', 'Chênh lệch **hybrid − onehot**, matched weight:', '', '| Model | Weight | Δ ROC-AUC | Δ AP |', '|---|---|---:|---:|']
    for r in deltas:
        lines.append(f"| {r['model']} | {r['weight']} | {r['delta_roc_auc']:+.6f} | {r['delta_average_precision']:+.6f} |")
    lines += ['', 'Chỉ mô tả TRAIN-CV có điều kiện theo tuning; folds không độc lập, không CI/t-test hay kết luận test. Không có calibration/SHAP mười seed hybrid; chưa kiểm robustness RQ2/RQ3.', '',
              'Xem [phương pháp và tái lập](../../../docs/pay_encoding_cv.md), [CSV 12 conditions](conditions.csv), [CSV deltas](deltas.csv), [provenance và SHA256](metadata.json).', '']
    (args.output / 'table.md').write_text('\n'.join(lines))
    assert before == {**{name: digest(path) for name, path in inputs.items()}, 'config': digest(args.config)}
    print('PASS: 114 candidates / 570 folds; IDs, grid, finite scores, 5 folds/candidate, saved means, historical K04 winners; 12 conditions / 6 deltas; inputs unchanged; 0 new fits/predictions/SHAP')


if __name__ == '__main__':
    main()
