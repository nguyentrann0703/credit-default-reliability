"""Preflight, fit, explain, evaluate and report for the sealed v0.6 design."""
import argparse
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from itertools import product
from pathlib import Path
import time
import warnings

import joblib
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from .artifacts import object_hash, provenance, read_json, save_json
from .batch_contract import (
    BatchConfig, artifact_paths, checkpoint_records, digest, finish_checkpoint,
    open_stage, read_checkpoint, read_complete, seal,
)
from .calibration import CalibratedPredictor, fit_calibrators, p_default
from .data import FEATURES, TARGET, XLS_SHA256, load, validate
from .evaluation_v06 import metrics, reliability
from .explainability import explain as explain_arrays
from .models import fit_weights
from .preprocessing import unknown_diagnostics
from .research import estimator_config, stability_tables
from .schema import PREDICTION_COLUMNS
from .selection_v06 import validate_selection
from .split import bootstrap, id_hash, research_panels
from .stability import importance_flags
from .tuning import fit_resolved
from .uncertainty_v06 import bootstrap_panels

MODELS = ('lr', 'tree', 'xgb')
BRANCHES = ('uniform', 'balanced')
VARIANTS = ('raw', 'platt', 'isotonic')
MODEL_FILES = {'model.joblib', 'calibrators.joblib', 'preprocessing.json'}
SHAP_FILES = {'arrays.npz'}
REPO = Path(__file__).resolve().parents[2]
OFFICIAL_CONTENT = '6ef6206c8124e437b95b581f53576c15f35139b28d3c74a9ffb82dd6631e8c27'


@dataclass
class PreparedBatch:
    config: BatchConfig
    roles: dict
    pool: pd.DataFrame
    background: pd.DataFrame
    reference: pd.DataFrame
    selection: dict
    source: dict
    bindings: dict
    compatibility: dict

    def context(self, stage, **upstream):
        return dict(stage=stage, bindings=self.bindings, upstream=upstream,
                    schema_version='batch-v1')

    def model_identities(self, draws):
        return {
            f's{seed}-{model}-{branch}': dict(
                seed=seed, model=model, branch=branch,
                candidate=self.selection['branches'][branch][model],
                draw_sha256=id_hash(draws[seed].ID),
                calibration_sha256=self.bindings['ordered_id_sha256']['calibration'],
                bindings_sha256=object_hash(self.bindings))
            for seed in self.config.seeds for model in MODELS for branch in BRANCHES
        }


def verify_source(frame, source_hash):
    validate(frame)
    if source_hash != XLS_SHA256 or object_hash(frame.to_numpy().tolist()) != OFFICIAL_CONTENT:
        raise ValueError('Official XLS bytes and canonical loaded data required')


def prepare(config, frame, selection, source_hash):
    config = BatchConfig.from_dict(config.to_dict())
    verify_source(frame, source_hash)
    roles, pool, background, reference = research_panels(frame, config.spec)
    compatibility = validate_selection(selection, config.selection_config(), pool, source_hash)
    source = provenance()
    ordered = dict(**roles, pool=pool, B=background, E=reference)
    bindings = dict(
        dataset_sha256=source_hash, dataset_manifest_sha256=digest(REPO/'data/manifest.json'),
        protocol_sha256=digest(REPO/'EXPERIMENTAL_DESIGN.md'),
        spec_sha256=object_hash(config.spec), config_sha256=object_hash(config.to_dict()),
        selection_sha256=object_hash({k: v for k, v in selection.items() if k != 'cv_directory'}),
        selection_id=selection['selection_id'], code_sha256=source['code_sha256'],
        python=source['python'], versions=source['versions'],
        scope=config.mode, seeds=list(config.seeds), representative_seed=config.representative_seed,
        ordered_id_sha256={name: id_hash(part.ID) for name, part in ordered.items()})
    return PreparedBatch(config, roles, pool, background, reference, selection, source,
                         bindings, compatibility)


def validate_authorization(prepared, authorization, action):
    if prepared.config.mode == 'development_only':
        if authorization is not None:
            raise ValueError('Development rehearsal does not accept main authorization')
        return
    if not isinstance(authorization, dict):
        raise ValueError(f'Owner authorization required for {action}')
    actions = authorization.get('actions')
    who = authorization.get('approved_by')
    try:
        approved_at = datetime.fromisoformat(authorization.get('approved_at', ''))
    except (TypeError, ValueError):
        approved_at = None
    if (authorization.get('status') != 'approved' or authorization.get('protocol_status') != 'locked'
            or authorization.get('bindings') != prepared.bindings
            or not isinstance(actions, list) or action not in actions
            or any(a not in ('train', 'explain', 'evaluate_test') for a in actions)
            or not isinstance(who, str) or not who.strip()
            or approved_at is None or approved_at.utcoffset() is None):
        raise ValueError(f'Owner authorization is absent or mismatched for {action}')


def plan(config, frame, selection, source_hash, output):
    p = prepare(config, frame, selection, source_hash)
    seed_count = len(p.config.seeds)
    draft = dict(status='pending', protocol_status='unlocked', bindings=p.bindings,
                 config=p.config.to_dict(), candidates=selection['branches'],
                 scope=p.config.mode, actions_pending=list(('train', 'explain', 'evaluate_test'))
                 if p.config.mode == 'main' else [],
                 plans=dict(base_fits=6*seed_count, calibrator_fits=12*seed_count,
                            shap_runs=3*seed_count, stability_pairs_per_model=seed_count*(seed_count-1)//2,
                            evaluation_partition=p.config.partition),
                 cv_compatibility=p.compatibility, provenance=p.source,
                 new_base_fits=0, new_calibrator_fits=0, new_cv_fits=0, new_shap_runs=0,
                 test_predict_calls=0, test_scored=False)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    save_json(output/'protocol-draft.json', draft)
    return draft


def write_table(path, table):
    table.to_csv(path, index=False, float_format='%.17g')


def warning_rows(caught):
    return [dict(category=w.category.__name__, message=str(w.message)) for w in caught]


def create_model(p, folder, identity, draw):
    candidate = identity['candidate']
    config = p.config
    cal = p.roles['calibration']
    dev = p.roles['dev_eval']
    started = time.perf_counter()
    attempts = []
    base_fits = calibrator_fits = 0
    step = 'base_fit'
    try:
        model, attempts = fit_resolved(draw, candidate, config.spec['model_seed'], config.threads)
        base_fits = 1
        fitted = time.perf_counter()
        step = 'calibration'
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            variants = fit_calibrators(model, cal[FEATURES], cal[TARGET])
        calibrator_fits = 2
        calibrated = time.perf_counter()
        step = 'serialize_reload'
        joblib.dump(model, folder/'model.joblib')
        joblib.dump({name: variants[name].calibrator for name in VARIANTS if name != 'raw'},
                    folder/'calibrators.joblib')
        restored = read_variants(joblib.load(folder/'model.joblib'),
                                 joblib.load(folder/'calibrators.joblib'))
        error = max(float(np.max(np.abs(variants[name](dev[FEATURES])-restored[name](dev[FEATURES]))))
                    for name in VARIANTS)
        if error > 1e-12:
            raise ValueError('Model/calibrator reload equivalence failed')
        pre = model.named_steps['preprocess']
        scale = pre.named_transformers_['numeric'].named_steps['scale']
        save_json(folder/'preprocessing.json', dict(
            transformed_features=pre.get_feature_names_out(),
            numeric_mean=scale.mean_, numeric_var=scale.var_,
            n_samples_seen=int(scale.n_samples_seen_),
            category_columns=next(cols for name, _, cols in pre.transformers_ if name == 'category'),
            categories=pre.named_transformers_['category'].categories_,
            unknown={role: unknown_diagnostics(pre, part) for role, part in
                     dict(B=p.background, E=p.reference, calibration=cal, dev_eval=dev).items()}))
        weights = fit_weights(draw[TARGET], identity['branch'])
        from hashlib import sha256
        return finish_checkpoint(folder, identity, base_fits=base_fits,
            calibrator_fits=calibrator_fits, calibration_weight='uniform_natural_prevalence',
            calibration_n=len(cal), train_n=len(draw), train_unique_ids=int(draw.ID.nunique()),
            class_counts=draw[TARGET].value_counts().to_dict(),
            weight_sha256=sha256(np.asarray(weights,dtype='<f8').tobytes()).hexdigest(),
            weight_sum=float(weights.sum()), attempts=attempts, calibration_warnings=warning_rows(caught),
            fit_seconds=fitted-started, calibration_seconds=calibrated-fitted,
            elapsed_seconds=time.perf_counter()-started, reload_max_error=error,
            reload_partition='dev_eval', parameters=estimator_config(model))
    except Exception as exc:
        save_json(folder/'failure.json', dict(stage=step, error=str(exc), base_fits=base_fits,
                  calibrator_fits=calibrator_fits, calibrator_completion_unknown=step=='calibration',
                  attempts=getattr(exc, 'attempts', attempts), elapsed_seconds=time.perf_counter()-started))
        raise


def read_variants(model, calibrators):
    if set(calibrators) != {'platt', 'isotonic'}:
        raise ValueError('Expected both saved calibrators')
    return {name: CalibratedPredictor(model, name, calibrators.get(name)) for name in VARIANTS}


def train(config, frame, selection, source_hash, output, authorization=None):
    p = prepare(config, frame, selection, source_hash)
    validate_authorization(p, authorization, 'train')
    draws = {seed: bootstrap(p.pool, seed) for seed in p.config.seeds}
    identities = p.model_identities(draws)
    with open_stage(output, p.context('train'), p.source, p.config.threads) as run:
        if run.previous:
            return run.previous
        old = checkpoint_records(run.root, identities, MODEL_FILES)
        records = {}
        for key, identity in identities.items():
            folder = run.root/'fits'/key
            if key not in old:
                folder.mkdir(parents=True)
                record = create_model(p, folder, identity, draws[identity['seed']])
                print(f'{key}: trained and calibrated in {record["elapsed_seconds"]:.2f}s', flush=True)
            else:
                record = old[key]
            records[key] = dict(record, reused=key in old)
        save_json(run.root/'fit-records.json', records)
        save_json(run.root/'ordered-ids-private.json', {
            name: part.ID.to_list() for name, part in
            dict(**p.roles, pool=p.pool, B=p.background, E=p.reference).items()})
        with (run.root/'draws-private.npz').open('wb') as handle:
            np.savez_compressed(handle, **{str(k): v.ID.to_numpy(dtype='<i8') for k, v in draws.items()})
        save_json(run.root/'config.json', p.config.to_dict())
        save_json(run.root/'selection.json', selection)
        return run.finish(scope=p.config.mode, seed_count=len(p.config.seeds),
            primary_base_fits=sum(i['branch']=='uniform' for i in identities.values()),
            supplemental_base_fits=sum(i['branch']=='balanced' for i in identities.values()),
            base_fits=len(records), new_base_fits=len(records)-len(old), reused_base_fits=len(old),
            base_fit_attempts=sum(len(r['attempts']) for r in records.values()),
            new_base_fit_attempts=sum(len(r['attempts']) for r in records.values() if not r['reused']),
            calibrator_fits=2*len(records), new_calibrator_fits=2*(len(records)-len(old)),
            shap_runs=0, test_scored=False, test_predict_calls=0,
            authorization_sha256=object_hash(authorization) if authorization else None)


def model_package(p, models):
    root = Path(models)
    bundle = read_complete(root, p.context('train'))
    draws = {seed: bootstrap(p.pool, seed) for seed in p.config.seeds}
    identities = p.model_identities(draws)
    if {d.name for d in (root/'fits').iterdir() if not d.name.startswith('.')} != set(identities):
        raise ValueError('Model package checkpoint set mismatch')
    with np.load(root/'draws-private.npz', allow_pickle=False) as saved:
        if set(saved.files) != {str(seed) for seed in draws} or any(
                not np.array_equal(saved[str(seed)], draw.ID.to_numpy()) for seed, draw in draws.items()):
            raise ValueError('Model package ordered draw mismatch')
    for name, identity in identities.items():
        read_checkpoint(root/'fits'/name, identity, MODEL_FILES)
    return bundle, identities


def load_joblib(root, name, manifest):
    # Check the bytes actually deserialized, even if a local file changed
    # after the package-wide preflight. Only operator-trusted packages are supported.
    from hashlib import sha256
    content = (Path(root)/name).read_bytes()
    if sha256(content).hexdigest() != manifest['artifacts'][name]:
        raise ValueError('Model artifact hash changed before reload')
    return joblib.load(BytesIO(content))


def explain(config, frame, selection, source_hash, output, models, authorization=None):
    p = prepare(config, frame, selection, source_hash)
    validate_authorization(p, authorization, 'explain')
    bundle, identities = model_package(p, models)
    upstream = bundle['manifest_sha256']
    uniform = {k: dict(v, model_manifest_sha256=upstream) for k, v in identities.items()
               if v['branch'] == 'uniform'}
    context = p.context('explain', models=upstream)
    with open_stage(output, context, p.source, p.config.threads, (models,)) as run:
        if run.previous:
            return run.previous
        old = checkpoint_records(run.root, uniform, SHAP_FILES)
        records = {}
        importance = []
        for key, ident in uniform.items():
            folder = run.root/'fits'/key
            if key in old:
                record = old[key]
            else:
                folder.mkdir(parents=True)
                record = compute_shap(p, folder, ident, models, key, bundle)
                print(f'{key}: explained in {record["elapsed_seconds"]:.2f}s', flush=True)
            records[key] = dict(record, reused=key in old)
            with np.load(folder/'arrays.npz', allow_pickle=False) as arrays:
                imp = np.abs(arrays['phi']).mean(axis=0)
            flags = importance_flags(dict(zip(FEATURES, imp)))
            importance.extend(dict(model=ident['model'], seed=ident['seed'], branch='uniform',
                feature=feature, mean_abs_shap=imp[j], rank=rank, **flags)
                for j, (feature, rank) in enumerate(zip(FEATURES, rankdata(-imp, method='average'))))
        importance = pd.DataFrame(importance)
        pairs, summary = stability_tables(importance)
        write_table(run.root/'importance.csv', importance)
        write_table(run.root/'stability.csv', pairs)
        write_table(run.root/'stability_summary.csv', summary)
        save_json(run.root/'shap-records.json', records)
        return run.finish(scope=p.config.mode, seed_count=len(p.config.seeds),
            base_fits=0, calibrator_fits=0, shap_runs=len(uniform), new_shap_runs=len(uniform)-len(old),
            reused_shap_runs=len(old), shap_attempts=sum(r['shap_attempts'] for r in records.values()),
            nominal_pairs_per_model=len(p.config.seeds)*(len(p.config.seeds)-1)//2,
            test_scored=False, test_predict_calls=0,
            authorization_sha256=object_hash(authorization) if authorization else None)


def compute_shap(p, folder, identity, root, key, bundle):
    started = time.perf_counter()
    attempts = 0
    try:
        model = load_joblib(root, f'fits/{key}/model.joblib', bundle)
        B, E = p.background, p.reference
        spec = p.config.spec
        raw = CalibratedPredictor(model, 'raw')
        attempts = 1
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('once')
            phi, base, _ = explain_arrays(raw, B, E, spec['explainer_seed'], spec['shap']['permutations'])
        probability = raw(E[FEATURES])
        residual = base + phi.sum(axis=1) - probability
        error = float(np.max(np.abs(residual)))
        if (phi.shape != (len(E), len(FEATURES)) or base.shape != (len(E),)
                or not np.isfinite(error) or error > spec['shap']['max_additivity_error']):
            raise ValueError('SHAP shape/finite/additivity mismatch')
        with (folder/'arrays.npz').open('wb') as handle:
            np.savez_compressed(handle, phi=phi, base=base, residuals=residual,
                reference_probability=probability, reference_ids=E.ID.to_numpy(dtype='<i8'),
                reference_X=E[FEATURES].to_numpy(), feature_names=np.array(FEATURES))
        return finish_checkpoint(folder, identity, shap_attempts=attempts, max_additivity_error=error,
            background_n=len(B), reference_n=len(E), permutations=spec['shap']['permutations'],
            variant='raw', class_id=1, output_space='probability',
            warnings=warning_rows(caught), elapsed_seconds=time.perf_counter()-started)
    except Exception as exc:
        save_json(folder/'failure.json', dict(error=str(exc), shap_attempts=attempts,
                  elapsed_seconds=time.perf_counter()-started))
        raise


def validate_batch_predictions(prediction, partition, customers, seed_runs):
    """Verify every saved panel covers the selected customers exactly once."""
    if set(prediction.columns) != {*PREDICTION_COLUMNS, 'branch'} or prediction.isna().any().any():
        raise ValueError('Prediction schema or missing field')
    if not prediction.partition.eq(partition).all():
        raise ValueError('Prediction partition mismatch')
    integer_columns = ('seed', 'row_id', 'class_id', 'y_true')
    if any(not pd.api.types.is_integer_dtype(prediction[field]) for field in integer_columns):
        raise ValueError('Prediction identity and labels must be integers')
    if not prediction.class_id.eq(1).all() or not prediction.run_id.eq(prediction.seed.map(seed_runs)).all():
        raise ValueError('Prediction run, seed or class mismatch')

    panel_keys = ['seed', 'branch', 'model', 'variant']
    if prediction.duplicated([*panel_keys, 'row_id']).any():
        raise ValueError('Duplicate prediction key')
    sizes = prediction.groupby(panel_keys, sort=False, observed=True).size()
    expected = set(product(seed_runs, BRANCHES, MODELS, VARIANTS))
    if set(sizes.index) != expected or not sizes.eq(len(customers)).all():
        raise ValueError('Evaluation panel or row count mismatch')

    truth = customers.set_index('ID')[TARGET]
    # With the unique key and exact panel size, membership implies full coverage.
    if not prediction.y_true.eq(prediction.row_id.map(truth)).all():
        raise ValueError('Customer ID/label alignment mismatch')
    probabilities = prediction.p_default.to_numpy()
    if not np.isfinite(probabilities).all() or not prediction.p_default.between(0, 1).all():
        raise ValueError('Invalid p_default')


def evaluate(config, frame, selection, source_hash, output, models, partition, authorization=None):
    config = BatchConfig.from_dict(config.to_dict())
    if partition != config.partition:
        raise ValueError('Evaluation partition is sealed by batch scope')
    p = prepare(config, frame, selection, source_hash)
    validate_authorization(p, authorization, 'evaluate_test')
    bundle, identities = model_package(p, models)
    upstream = bundle['manifest_sha256']
    if partition == 'test' and authorization.get('model_manifest_sha256') != upstream:
        raise ValueError('Test authorization does not bind this model package')
    context = p.context('evaluate', models=upstream, partition=partition)
    with open_stage(output, context, p.source, p.config.threads, (models,)) as run:
        if run.previous:
            return run.previous
        ensure_unstarted(run)
        frame_eval = p.roles[partition]
        seed_runs = {seed: f'{run.run_id}-s{seed}' for seed in p.config.seeds}
        calls = 0
        try:
            scores, bins, predictions, diagnostics, panels = [], [], [], {}, {}
            y = frame_eval[TARGET].to_numpy()
            X = frame_eval[FEATURES]
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('once')
                for key, identity in identities.items():
                    model = load_joblib(models, f'fits/{key}/model.joblib', bundle)
                    calibrators = load_joblib(models, f'fits/{key}/calibrators.joblib', bundle)
                    diagnostics[key] = unknown_diagnostics(model.named_steps['preprocess'], frame_eval)
                    for variant, predictor in read_variants(model, calibrators).items():
                        calls += 1
                        probabilities = predictor(X)
                        fields = dict(run_id=seed_runs[identity['seed']], model=identity['model'],
                            seed=identity['seed'], variant=variant, partition=partition,
                            branch=identity['branch'])
                        predictions.append(pd.DataFrame(dict(**fields, row_id=frame_eval.ID.to_numpy(),
                            class_id=1, y_true=y, p_default=probabilities)))
                        scores.append(dict(**fields, n=len(y), **metrics(y, probabilities)))
                        bins.extend(dict(**fields, **row) for row in reliability(y, probabilities))
                        label = '/'.join((identity['branch'], identity['model'], variant))
                        panels.setdefault(label, []).append(probabilities)
                prediction = pd.concat(predictions, ignore_index=True)
                validate_batch_predictions(prediction, partition, frame_eval, seed_runs)
                if len(panels) != 18 or any(len(panel) != len(p.config.seeds) for panel in panels.values()):
                    raise ValueError('Incomplete evaluation panel')
                print(f'{partition}: shared 18-panel bootstrap ({p.config.bootstrap_n} draws)', flush=True)
                intervals, draws, meta = bootstrap_panels(y, {k: np.stack(v) for k, v in panels.items()},
                                                          n=p.config.bootstrap_n)
            write_table(run.root/'predictions.csv', prediction)
            scores = pd.DataFrame(scores)
            write_table(run.root/'metrics.csv', scores)
            write_table(run.root/'reliability.csv', pd.DataFrame(bins))
            save_json(run.root/'unknown.json', diagnostics)
            label = '95% CI on test, conditional on fixed fitted models' if partition == 'test' else (
                'development only; conditional on fixed fitted models; not final test CI')
            bootstrap_name = 'conditional-test-bootstrap.json' if partition == 'test' else 'conditional-dev-bootstrap.json'
            save_json(run.root/bootstrap_name, dict(label=label, n=p.config.bootstrap_n, seed=271835,
                seed_units=list(p.config.seeds), percentile_method='linear', intervals=intervals, **meta))
            with (run.root/'bootstrap-statistics.npz').open('wb') as handle:
                np.savez_compressed(handle, **draws)
            deltas = []
            for (model, variant), rows in scores.groupby(['model', 'variant']):
                by_branch = rows.groupby('branch')
                for measure, interval in intervals[f'balanced/{model}/{variant}-uniform/{model}/{variant}'].items():
                    means = by_branch[measure].mean()
                    deltas.append(dict(model=model, variant=variant, measure=measure,
                        delta=float(means['balanced']-means['uniform']), sign='balanced - uniform',
                        partition=partition, seed_count=len(p.config.seeds), **interval))
            write_table(run.root/'cross-weight-deltas.csv', pd.DataFrame(deltas))
            (run.root/'in-progress.json').unlink()
            return run.finish(scope=p.config.mode, seed_count=len(p.config.seeds), partition=partition,
                prediction_rows=len(prediction), base_fits=0, calibrator_fits=0, shap_runs=0,
                prediction_calls=calls, test_predict_calls=calls if partition == 'test' else 0,
                test_scored=partition == 'test', warnings=warning_rows(caught),
                authorization_sha256=object_hash(authorization) if authorization else None)
        except Exception as exc:
            save_json(run.root/'failure.json', dict(error=str(exc), partition=partition,
                      attempted_prediction_calls=calls, test_predict_calls=calls if partition == 'test' else 0))
            raise


def ensure_unstarted(run):
    if set(artifact_paths(run.root)) != {'context.json'}:
        raise ValueError('Incomplete stage output; preserve logs and use a new run ID after diagnosis')
    save_json(run.root/'in-progress.json', dict(status='in_progress'))


def report(config, frame, selection, source_hash, output, models, explanations, evaluation):
    from shutil import copyfile
    from .reporting import export_research

    p = prepare(config, frame, selection, source_hash)
    bundle, _ = model_package(p, models)
    upstream = bundle['manifest_sha256']
    partition = p.config.partition
    exp = read_complete(explanations, p.context('explain', models=upstream))
    ev = read_complete(evaluation, p.context('evaluate', models=upstream, partition=partition))
    context = p.context('report', models=upstream, explanations=exp['manifest_sha256'],
                        evaluation=ev['manifest_sha256'], partition=partition)
    with open_stage(output, context, p.source, p.config.threads, (models, explanations, evaluation)) as run:
        if run.previous:
            return run.previous
        ensure_unstarted(run)
        names = dict(predictions=evaluation, metrics=evaluation, reliability=evaluation,
                     importance=explanations, stability=explanations, stability_summary=explanations)
        tables = {name: pd.read_csv(Path(root)/f'{name}.csv', float_precision='round_trip')
                  for name, root in names.items()}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('once')
            export_research(run.root, tables, p.config, partition=partition,
                            explanation_root=explanations, source_run=run.run_id)
        for name in ('cross-weight-deltas.csv', 'conditional-test-bootstrap.json' if partition == 'test'
                     else 'conditional-dev-bootstrap.json'):
            copyfile(Path(evaluation)/name, run.root/name)
        (run.root/'in-progress.json').unlink()
        return run.finish(scope=p.config.mode, seed_count=len(p.config.seeds), partition=partition,
            base_fits=0, calibrator_fits=0, shap_runs=0, test_predict_calls=0, test_scored=ev['test_scored'],
            warnings=warning_rows(caught), evaluation_test_predict_calls=ev['test_predict_calls'])


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    subparsers = cli.add_subparsers(dest='stage', required=True)
    for stage in ('plan', 'train', 'explain', 'evaluate', 'report'):
        sub = subparsers.add_parser(stage)
        for field in ('config', 'data', 'selection', 'output'):
            sub.add_argument('--'+field, required=True, type=Path)
        sub.add_argument('--cv', type=Path, help='relocate the original CV570 package on this machine')
        if stage in ('train', 'explain', 'evaluate'):
            sub.add_argument('--authorization', type=Path)
        if stage in ('explain', 'evaluate', 'report'):
            sub.add_argument('--models', required=True, type=Path)
        if stage == 'evaluate':
            sub.add_argument('--partition', required=True, choices=('dev_eval', 'test'))
        if stage == 'report':
            sub.add_argument('--explanations', required=True, type=Path)
            sub.add_argument('--evaluation', required=True, type=Path)
    return cli


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        config = BatchConfig.read(args.config)
        selection = read_json(args.selection)
        if args.cv:
            selection['cv_directory'] = str(args.cv.resolve())
        common = (config, load(args.data), selection, digest(args.data), args.output)
        kwargs = {}
        if args.stage in ('train', 'explain', 'evaluate'):
            kwargs['authorization'] = read_json(args.authorization) if args.authorization else None
        for field in ('models', 'partition', 'explanations', 'evaluation'):
            if hasattr(args, field):
                kwargs[field] = getattr(args, field)
        stage_function = dict(plan=plan, train=train, explain=explain, evaluate=evaluate, report=report)[args.stage]
        result = stage_function(*common, **kwargs)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        cli.error(str(exc))
    print({k: result[k] for k in ('status', 'scope', 'test_scored')}, flush=True)


if __name__ == '__main__':
    main()
