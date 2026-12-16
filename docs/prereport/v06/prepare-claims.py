"""Present and audit saved aggregates; no ML imports or customer data."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path
import statistics
import subprocess

E = '1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667'
PREFIX = 'results/evidence/main-v06-20261216/'
METRICS = ('roc_auc', 'average_precision', 'brier', 'ece')


def unique(rows, fields, expected):
    keys = [tuple(row[f] for f in fields) for row in rows]
    if len(keys) != expected or len(set(keys)) != expected:
        raise ValueError(f'Expected {expected} unique keys: {fields}')
    return dict(zip(keys, rows))


def checked_bytes(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('SHA256 mismatch')
    return data


def close(a, b):
    if abs(float(a) - float(b)) > 1e-12:
        raise ValueError(f'Numerical mismatch: {a}, {b}')


def write_csv(path, fields, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--importance', type=Path, required=True)
    parser.add_argument('--importance-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    read = lambda name: subprocess.check_output(['git', 'show', E + ':' + PREFIX + name])
    provenance = json.loads(read('provenance.json'))

    def rows(name):
        data = checked_bytes(read(name), provenance['artifacts_sha256'][name])
        return list(csv.DictReader(io.StringIO(data.decode())))

    final = rows('final-metrics-ci.csv')
    points = unique(final, ('branch', 'model', 'variant', 'metric'), 72)
    seeds = rows('per-seed-metrics.csv')
    unique(seeds, ('branch', 'model', 'variant', 'seed'), 180)
    means, sds = {}, {}
    for key, row in points.items():
        branch, model, variant, metric = key
        values = [float(r[metric]) for r in seeds if
                  (r['branch'], r['model'], r['variant']) == key[:3]]
        assert len(values) == 10
        assert {r['seed'] for r in seeds if
                (r['branch'], r['model'], r['variant']) == key[:3]} == {str(s) for s in range(2101, 2111)}
        means['/'.join(key[:3]), metric] = statistics.mean(values)
        sds['/'.join(key[:3]), metric] = statistics.stdev(values)
        close(row['mean'], means['/'.join(key[:3]), metric])
        close(row['sd'], sds['/'.join(key[:3]), metric])
    table_checks = 0
    for table in ('table5.csv', 'table6.csv', 'supplemental-table5.csv', 'supplemental-table6.csv'):
        for r in rows(table):
            panel = '/'.join(r[k] for k in ('branch', 'model', 'variant'))
            for metric in METRICS:
                close(r[metric + '_mean'], means[panel, metric])
                close(r[metric + '_std'], sds[panel, metric])
                assert r[metric + '_count'] == '10'
                table_checks += 1
    boot = json.loads(checked_bytes(read('conditional-test-bootstrap.json'),
                                   provenance['artifacts_sha256']['conditional-test-bootstrap.json']))
    intervals = boot['intervals']
    assert len(intervals) == 171
    outside = []
    for key, metrics in intervals.items():
        assert set(metrics) == set(METRICS)
        for metric, ci in metrics.items():
            if '-' in key:
                left, right = key.split('-')
                point = means[left, metric] - means[right, metric]
            else:
                point = means[key, metric]
                r = points[tuple(key.split('/')) + (metric,)]
                close(ci['low'], r['ci95_low'])
                close(ci['high'], r['ci95_high'])
            assert ci['low'] <= ci['high']
            if not ci['low'] <= point <= ci['high']:
                outside.append(dict(key=key, metric=metric, point=point, **ci))
    assert [(r['key'], r['metric']) for r in outside] == [('uniform/tree/isotonic', 'ece')]

    def contrast(left, right, metric, rq, scope):
        key, reverse = left + '-' + right, False
        if key not in intervals:
            key, reverse = right + '-' + left, True
        ci = intervals[key][metric]
        low, high = (-ci['high'], -ci['low']) if reverse else (ci['low'], ci['high'])
        # Inverting twice must recover the original endpoints.
        close(-(-ci['high']), ci['high'])
        close(-(-ci['low']), ci['low'])
        return dict(rq=rq, scope=scope, left=left, right=right, metric=metric,
                    delta=means[left, metric] - means[right, metric], low=low, high=high,
                    source_key=key, reversed=reverse)

    contrasts = []
    for left, right in (('xgb', 'lr'), ('xgb', 'tree'), ('lr', 'tree')):
        for metric in METRICS:
            contrasts.append(contrast(f'uniform/{left}/raw', f'uniform/{right}/raw', metric,
                                      'RQ1' if metric in METRICS[:2] else 'RQ2', 'primary'))
    for branch, model, variant, metric in itertools.product(
            ('uniform', 'balanced'), ('lr', 'tree', 'xgb'), ('platt', 'isotonic'), METRICS):
        contrasts.append(contrast(f'{branch}/{model}/{variant}', f'{branch}/{model}/raw',
                                  metric, 'RQ1/RQ2', 'primary' if branch == 'uniform' else 'supplement'))
    unique(contrasts, ('left', 'right', 'metric'), 60)
    weights = rows('cross-weight-deltas.csv')
    unique(weights, ('model', 'variant', 'measure'), 36)
    for r in weights:
        c = contrast(f"balanced/{r['model']}/{r['variant']}",
                     f"uniform/{r['model']}/{r['variant']}", r['measure'], 'RQ1/RQ2', 'supplement')
        assert r['sign'] == 'balanced - uniform'
        for field in ('delta', 'low', 'high'):
            close(r[field], c[field])
    importance = list(csv.DictReader(io.StringIO(checked_bytes(
        args.importance.read_bytes(), args.importance_sha256).decode())))
    unique(importance, ('model', 'seed', 'feature'), 690)
    assert {r['branch'] for r in importance} == {'uniform'}
    assert {r['model'] for r in importance} == {'lr', 'tree', 'xgb'}
    assert {r['seed'] for r in importance} == {str(s) for s in range(2101, 2111)}
    features = {r['feature'] for r in importance}
    assert len(features) == 23
    assert {(r['model'], r['seed'], r['feature']) for r in importance} == set(
        itertools.product(('lr', 'tree', 'xgb'), (str(s) for s in range(2101, 2111)), features))
    table7 = rows('table7.csv')
    unique(table7, ('model', 'feature'), 69)
    ranks = []
    for r in table7:
        group = [v for v in importance if (v['model'], v['feature']) == (r['model'], r['feature'])]
        assert len(group) == 10
        close(statistics.mean(float(v['mean_abs_shap']) for v in group), r['mean'])
        close(statistics.stdev(float(v['mean_abs_shap']) for v in group), r['std'])
        midranks = []
        for v in group:
            values = [float(x['mean_abs_shap']) for x in importance
                      if (x['model'], x['seed']) == (v['model'], v['seed'])]
            x = float(v['mean_abs_shap'])
            midranks.append(1 + sum(y > x for y in values) + (sum(y == x for y in values) - 1) / 2)
        ranks.append(dict(model=r['model'], feature=r['feature'], rank_mean_importance=r['rank'],
                          min_seed_midrank=min(midranks), max_seed_midrank=max(midranks),
                          zero_seeds=sum(float(v['mean_abs_shap']) == 0 for v in group)))
    lock = json.loads(Path('docs/protocol/lock-v06-20261214.json').read_text())
    for model in ('lr', 'tree', 'xgb'):
        assert lock['candidates']['uniform'][model]['params'] == lock['candidates']['balanced'][model]['params']
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / 'contrasts.csv', tuple(contrasts[0]), contrasts)
    write_csv(args.output / 'rank-notes.csv', tuple(ranks[0]), ranks)
    receipt = dict(evidence_commit=E, input_sha256=provenance['artifacts_sha256'],
                   importance_sha256=args.importance_sha256, contrasts=60, importance_keys=690,
                   rank_rows=69, point_ci_checks=684, point_mean_sd_checks=144,
                   table_mean_sd_groups=table_checks, weight_deltas=36, tolerance=1e-12,
                   outside=outside, new_ml_operations=0)
    (args.output / 'claims-checks.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'input_sha256'}, indent=2))


if __name__ == '__main__':
    main()
