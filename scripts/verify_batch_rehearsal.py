"""Verify the saved two-seed batch rehearsal without using the batch driver."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

import joblib
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import rankdata
from sklearn.model_selection import train_test_split

from verify_dev_v06 import canonical_hash, ihash, original_metrics, platt_probability, sha, strict


MEASURES = ('roc_auc', 'average_precision', 'brier', 'ece')
MODELS = ('lr', 'tree', 'xgb')
SEEDS = (1101, 1102)
FIGURES = ('figure2', 'supplemental-figure2', 'figure3', 'supplemental-figure3',
           'figure4-lr', 'figure4-tree', 'figure4-xgb', 'importance', 'figure5')
RAW_SHA = '30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933'


class Audit:
    def __init__(self):
        self.checks = 0
        self.errors = dict(metric=0., reload=0., shap_additivity=0.)

    def check(self, condition, label):
        if not condition:
            raise ValueError(label)
        self.checks += 1

    def close(self, left, right, label, error_key=None):
        a, b = np.asarray(left), np.asarray(right)
        self.check(a.shape == b.shape and np.allclose(a, b, rtol=0, atol=1e-12, equal_nan=True), label)
        if error_key:
            self.errors[error_key] = max(self.errors[error_key], float(np.max(np.abs(a-b))))


def read_bundle(audit, path, stage):
    manifest = strict(path/'manifest.json')
    audit.check(manifest['manifest_sha256'] == canonical_hash({
        k: v for k, v in manifest.items() if k != 'manifest_sha256'}), 'manifest integrity')
    audit.check(manifest['context']['stage'] == stage and manifest['status'] == 'complete', 'stage status')
    audit.check(manifest['new_cv_fits'] == manifest['test_predict_calls'] == 0
                and not manifest['test_scored'], 'sealed test and no CV refit')
    audit.check(manifest['scope'] == 'development_only' and manifest['seed_count'] == 2, 'two-seed dev scope')
    audit.check(not manifest['provenance']['git_dirty'], 'clean source at execution')
    audit.check(all(pool['num_threads'] <= 4 for pool in manifest['threadpools']), 'four-thread bound')
    actual = {p.relative_to(path).as_posix(): p for p in path.rglob('*')
              if p.is_file() and p != path/'manifest.json'
              and not any(k.startswith('.') for k in p.relative_to(path).parts)}
    audit.check(actual.keys() == manifest['artifacts'].keys(), 'complete artifact set')
    for name, artifact in actual.items():
        audit.check(sha(artifact) == manifest['artifacts'][name], f'artifact hash: {name}')
    for name, digest in manifest['provenance']['source_files'].items():
        blob = subprocess.check_output(['git', 'show', manifest['provenance']['git_commit']+':'+name])
        audit.check(sha256(blob).hexdigest() == digest, 'measured source bytes')
    return manifest


def roles_at(raw):
    frame = pd.read_excel(raw, sheet_name='Data', header=1, engine='xlrd')
    target = frame.columns[-1]
    development, test = train_test_split(frame, test_size=.2, stratify=frame[target], random_state=271828)
    train, held = train_test_split(development, test_size=.25, stratify=development[target], random_state=271829)
    cal, dev = train_test_split(held, test_size=.5, stratify=held[target], random_state=271830)

    def select(part, n, seed):
        return train_test_split(part, train_size=n, stratify=part[target], random_state=seed)[0]

    def nested(part, small, full, seed, extra_seed):
        first = select(part, small, seed)
        return pd.concat((first, select(part[~part.ID.isin(first.ID)], full-small, extra_seed)))

    B = nested(train, 32, 128, 271833, 271933)
    E = nested(dev, 128, 512, 271834, 271934)
    pool = train[~train.ID.isin(B.ID)]
    return dict(train=train, calibration=cal, dev_eval=dev, test=test, pool=pool, B=B, E=E)


def check_bootstrap(audit, evaluation, y, panels):
    metadata = strict(evaluation/'conditional-dev-bootstrap.json')
    audit.check(metadata['n'] == 1000 and metadata['seed'] == 271835 and metadata['seed_units'] == list(SEEDS),
                'bootstrap settings')
    audit.check(metadata['panel_order'] == sorted(panels) and len(panels) == 18, '18 canonical panels')
    audit.check(metadata['cross_weight_sign'] == 'balanced - uniform', 'paired contrast direction')
    rng = np.random.default_rng(271835)
    classes = [np.flatnonzero(y == c) for c in (0, 1)]
    digest = sha256()
    with np.load(evaluation/'bootstrap-statistics.npz', allow_pickle=False) as data:
        stats = {name: data[name] for name in data.files}
    for iteration in range(1000):
        draw = np.concatenate([ids[rng.integers(len(ids), size=len(ids))] for ids in classes])
        digest.update(np.asarray(draw, dtype='<i8').tobytes())
        for panel, values in panels.items():
            expected = np.mean([original_metrics(y[draw], values[s][draw]) for s in SEEDS], axis=0)
            audit.close(stats[panel][iteration], expected, 'bootstrap metric', 'metric')
    audit.check(digest.hexdigest() == metadata['customer_draws_sha256'], 'shared draw hash')
    for left, right in combinations(sorted(panels), 2):
        audit.check(np.array_equal(stats[f'{left}-{right}'], stats[left]-stats[right]), 'paired draws')
    for key, columns in metadata['intervals'].items():
        for i, measure in enumerate(MEASURES):
            audit.close(list(columns[measure].values()),
                        np.percentile(stats[key][:, i], [2.5, 97.5], method='linear'), 'linear percentiles')


def verify(raw, root):
    audit = Audit()
    audit.check(sha(raw) == RAW_SHA, 'official workbook')
    train_path, shap_path, eval_path, report_path = [root/name for name in ('models','explanations','evaluation','report')]
    train, exp, ev, report = [read_bundle(audit, path, stage) for path, stage in (
        (train_path, 'train'), (shap_path, 'explain'), (eval_path, 'evaluate'), (report_path, 'report'))]
    model_hash = train['manifest_sha256']
    audit.check(exp['context']['upstream'] == dict(models=model_hash), 'A to B linkage')
    audit.check(ev['context']['upstream'] == dict(models=model_hash, partition='dev_eval'), 'A to evaluation linkage')
    audit.check(report['context']['upstream'] == dict(models=model_hash, explanations=exp['manifest_sha256'],
        evaluation=ev['manifest_sha256'], partition='dev_eval'), 'report linkage')
    audit.check((train['base_fits'], train['calibrator_fits'], exp['shap_runs']) == (12,24,6), 'measured budgets')
    audit.check(all(m['base_fits'] == m['calibrator_fits'] == 0 for m in (exp,ev,report)), 'no stage refit')
    parts = roles_at(raw)
    saved_ids = strict(train_path/'ordered-ids-private.json')
    for name, part in parts.items():
        audit.check(saved_ids[name] == part.ID.tolist(), f'ordered {name}')
        audit.check(ihash(part.ID) == train['context']['bindings']['ordered_id_sha256'][name], f'role hash {name}')
    dev, cal, B, E = (parts[k] for k in ('dev_eval','calibration','B','E'))
    features, target = list(dev.columns[1:-1]), dev.columns[-1]
    y = dev[target].to_numpy()
    predictor = pd.read_csv(eval_path/'predictions.csv', float_precision='round_trip')
    audit.check(len(predictor) == 108000 and set(predictor.partition) == {'dev_eval'}
                and set(predictor.row_id).isdisjoint(parts['test'].ID), 'no test customers predicted')
    scores = pd.read_csv(eval_path/'metrics.csv', float_precision='round_trip').set_index(['branch','model','seed','variant'])
    bins = pd.read_csv(eval_path/'reliability.csv', float_precision='round_trip').set_index(
        ['branch','model','seed','variant','bin'])
    training_draws = {}
    with np.load(train_path/'draws-private.npz', allow_pickle=False) as saved:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            draw = pd.concat([rows.iloc[rng.integers(len(rows),size=len(rows))]
                              for _, rows in parts['pool'].groupby(target, sort=True)])
            audit.check(np.array_equal(saved[str(seed)], draw.ID), 'same stratified ordered draw')
            training_draws[seed] = draw
    records = strict(train_path/'fit-records.json')
    expected_shap = {f's{seed}-{model}-uniform' for model in MODELS for seed in SEEDS}
    audit.check({p.name for p in (shap_path/'fits').iterdir()} == expected_shap, 'uniform-only SHAP')
    importance = pd.read_csv(shap_path/'importance.csv', float_precision='round_trip')
    panels = {}
    def forbid(frame, event, arg):
        if event == 'call' and frame.f_code.co_name in ('fit', 'fit_transform', 'partial_fit'):
            raise AssertionError('Verification attempted a fit')
    sys.setprofile(forbid)
    for name, record in records.items():
        ident = record['identity']
        seed, model, branch = (ident[k] for k in ('seed','model','branch'))
        draw = training_draws[seed]
        audit.check(ident['draw_sha256'] == ihash(draw.ID)
                    and ident['calibration_sha256'] == ihash(cal.ID), 'model scope')
        folder = train_path/'fits'/name
        pipeline = joblib.load(folder/'model.joblib')
        calibrators = joblib.load(folder/'calibrators.joblib')
        pre = strict(folder/'preprocessing.json')
        nums = pipeline.named_steps['preprocess'].transformers_[0][2]
        audit.close(pre['numeric_mean'], draw[nums].mean().to_numpy(), 'train-only unweighted scaler')
        audit.check(pre['n_samples_seen'] == len(draw) and 'test' not in pre['unknown'], 'preprocessing scope')
        p = np.asarray(pipeline.predict_proba(dev[features])[:, 1], dtype=np.float64)
        platt = calibrators['platt']
        iso = calibrators['isotonic']
        audit.check(platt.C == 1e6 and iso.out_of_bounds == 'clip', 'calibrator settings')
        variants = dict(raw=p, platt=platt_probability(p, platt.coef_[0,0], platt.intercept_[0]),
                        isotonic=np.interp(p, iso.X_thresholds_, iso.y_thresholds_))
        for variant, probability in variants.items():
            pred = predictor[(predictor.branch==branch)&(predictor.model==model)&
                             (predictor.seed==seed)&(predictor.variant==variant)]
            audit.check(np.array_equal(pred.row_id, dev.ID) and np.array_equal(pred.y_true, y), 'ordered label alignment')
            audit.close(pred.p_default, probability, 'saved model reload', 'reload')
            score = scores.loc[(branch, model, seed, variant), list(MEASURES)]
            audit.close(score.to_numpy(dtype=float), original_metrics(y,pred.p_default), 'independent metric', 'metric')
            pp = pred.p_default.to_numpy()
            for i in range(10):
                mask = (pp >= i/10) & ((pp < (i+1)/10) if i < 9 else (pp <= 1))
                actual = bins.loc[(branch, model, seed, variant, i)]
                audit.check(actual.n == mask.sum(), 'reliability count')
                audit.close([actual.mean_probability, actual.fraction_default],
                            [pp[mask].mean(), y[mask].mean()] if mask.any() else [np.nan, np.nan], 'reliability values')
            panels.setdefault(f'{branch}/{model}/{variant}', {})[seed] = pp
        if branch == 'uniform':
            with np.load(shap_path/'fits'/name/'arrays.npz', allow_pickle=False) as a:
                audit.check(a['phi'].shape == (512,23) and a['feature_names'].tolist() == features, 'original SHAP units')
                audit.check(np.array_equal(a['reference_ids'], E.ID)
                            and np.array_equal(a['reference_X'], E[features]), 'independent E512')
                pb = np.asarray(pipeline.predict_proba(B[features])[:,1], dtype=np.float64)
                pe = np.asarray(pipeline.predict_proba(E[features])[:,1], dtype=np.float64)
                audit.close(a['reference_probability'], pe, 'saved reference probability')
                audit.close(a['base'], np.full(len(E), pb.mean()), 'all B128 contribute')
                residual = a['base'] + a['phi'].sum(axis=1) - pe
                audit.close(residual, a['residuals'], 'stored residual')
                bound = float(np.abs(residual).max())
                audit.check(bound <= 1e-5, 'additivity tolerance')
                audit.errors['shap_additivity'] = max(audit.errors['shap_additivity'], bound)
                actual = importance[(importance.model==model)&(importance.seed==seed)].set_index('feature')
                audit.close(actual.loc[features,'mean_abs_shap'], np.abs(a['phi']).mean(axis=0), 'importance')
    sys.setprofile(None)
    pairs = pd.read_csv(shap_path/'stability.csv').set_index('model')
    summary = pd.read_csv(shap_path/'stability_summary.csv')
    audit.check(len(pairs) == 3 and len(summary) == 15 and summary.jackknife_se.isna().all(), 'stability pair/SE count')
    for model in MODELS:
        vectors = [importance[(importance.model==model)&(importance.seed==seed)]
                   .set_index('feature').mean_abs_shap.to_dict() for seed in SEEDS]
        audit.close(pairs.loc[model,'spearman'], np.corrcoef(*[
            rankdata([v[f] for f in features]) for v in vectors])[0,1], 'Spearman')
        for k in (5,10):
            sets = [set(sorted(v, key=lambda f: (-v[f], f))[:k]) for v in vectors]
            for positive in (False, True):
                a,b = [{f for f in s if not positive or v[f] > 0} for s,v in zip(sets,vectors)]
                measure = 'jaccard_positive' if positive else 'jaccard'
                audit.close(pairs.loc[model,f'{measure}_{k}'], len(a&b)/len(a|b) if a|b else np.nan, measure)
    check_bootstrap(audit, eval_path, y, panels)
    exports = report_path/'exports'
    metadata = strict(exports/'export-provenance.json')
    audit.check(metadata['seed_count'] == 2 and metadata['representative_seed'] == 1101
                and metadata['evaluation_partition'] == 'dev_eval' and not metadata['test_scored'], 'export scope')
    for name in FIGURES:
        with Image.open(exports/f'{name}.png') as im:
            audit.check(im.width >= 1000 and im.height >= 1000, 'readable export dimensions')
    audit.check('Supplemental Table 5' in (exports/'supplemental-figure2.svg').read_text(), 'supplemental title')
    for branch, prefix in (('uniform',''),('balanced','supplemental-')):
        table = pd.read_csv(exports/f'{prefix}table5.csv', float_precision='round_trip')
        audit.check(len(table)==9 and set(table.branch)=={branch} and set(table.roc_auc_count)=={2}, 'export branch and seeds')
        for row in table.itertuples():
            series = scores.loc[(branch,row.model,slice(None),row.variant), list(MEASURES)]
            audit.close([getattr(row,m+'_mean') for m in MEASURES], series.mean(), 'export seed means')
            audit.close([getattr(row,m+'_std') for m in MEASURES], series.std(ddof=1), 'export seed SD')
    return dict(status='verified', assertions=audit.checks, errors=audit.errors,
                source_commit=train['provenance']['git_commit'], test_scored=False, test_predict_calls=0,
                verification_new_fits=0, verification_reload_partitions=['dev_eval','B','E'],
                evaluation_rows=len(predictor), bootstrap_draws=1000, panels=18,
                stage_manifest_sha256={m['context']['stage']:m['manifest_sha256'] for m in (train,exp,ev,report)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('raw', 'run', 'report'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.raw, args.run)
    args.report.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
