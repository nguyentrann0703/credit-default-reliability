from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from credit_reliability import batch
from credit_reliability.artifacts import read_json
from credit_reliability.data import FEATURES
from credit_reliability.tuning import candidates
from test_contracts import fixture_frame


@pytest.fixture
def synthetic(monkeypatch):
    frame = fixture_frame(180)
    roles = dict(train=frame.iloc[:100], calibration=frame.iloc[100:130],
                 dev_eval=frame.iloc[130:160], test=frame.iloc[160:])
    cfg = batch.BatchConfig.read('configs/main-v06.json')
    grid = candidates(cfg.spec)
    selection = dict(selection_id='synthetic', branches={
        branch: {model: next(c for c in grid if c['model'] == model
                             and c['weight'] == branch and c['pay'] == 'onehot')
                 for model in ('lr', 'tree', 'xgb')}
        for branch in ('uniform', 'balanced')})
    monkeypatch.setattr(batch, 'verify_source', lambda *args: None)
    monkeypatch.setattr(batch, 'research_panels', lambda *args: (
        roles, roles['train'].iloc[4:], roles['train'].iloc[:4], roles['dev_eval'].iloc[:4]))
    monkeypatch.setattr(batch, 'validate_selection', lambda *args: {})
    return (cfg, frame, selection, 'synthetic'), roles


def authorization(draft, *actions):
    return dict(status='approved', protocol_status='locked', bindings=draft['bindings'],
                actions=list(actions), approved_by='synthetic fixture', approved_at='2026-12-14T00:00:00Z')


def test_main_gates_before_output_fit_or_predict(synthetic, tmp_path, monkeypatch):
    inputs, _ = synthetic
    draft = batch.plan(*inputs, tmp_path/'plan')
    assert draft['status'] == 'pending' and draft['plans']['base_fits'] == 60
    def forbidden(*args, **kwargs):
        raise AssertionError('gate must precede fit, explain or predict')
    monkeypatch.setattr(batch, 'fit_resolved', forbidden)
    monkeypatch.setattr(batch, 'explain_arrays', forbidden)
    monkeypatch.setattr(batch, 'p_default', forbidden)
    wrong = authorization(draft, 'train')
    wrong['bindings'] = dict(wrong['bindings'], config_sha256='wrong')
    for record in (None, draft, wrong, authorization(draft, 'explain')):
        with pytest.raises(ValueError, match='authorization'):
            batch.train(*inputs, tmp_path/'train', authorization=record)
        assert not (tmp_path/'train').exists()
    with pytest.raises(ValueError, match='authorization'):
        batch.explain(*inputs, tmp_path/'shap', tmp_path/'absent')
    with pytest.raises(ValueError, match='authorization'):
        batch.evaluate(*inputs, tmp_path/'eval', tmp_path/'absent', 'test')
    dev = batch.BatchConfig.read('configs/rehearsal-v06.json')
    with pytest.raises(ValueError, match='partition'):
        batch.evaluate(dev, *inputs[1:], tmp_path/'eval', tmp_path/'absent', 'test')


def test_ten_seed_handoff_and_test_scope(synthetic, tmp_path, monkeypatch):
    inputs, roles = synthetic
    counts = dict(fits=0, cal=0, shap=0, test=0)
    original_fit = batch.fit_resolved
    original_cal = batch.fit_calibrators
    from sklearn.pipeline import Pipeline
    original_predict = Pipeline.predict_proba

    def fit(train, candidate, seed, threads):
        counts['fits'] += 1
        assert set(train.ID) <= set(roles['train'].ID.iloc[4:])
        # Use a cheap real estimator for this orchestration test.
        cheap = dict(candidate, model='tree', params=dict(max_depth=2, min_samples_leaf=5))
        return original_fit(train, cheap, seed, threads)

    def cal(model, X, y):
        counts['cal'] += 2
        assert list(X.index) == list(roles['calibration'].index)
        return original_cal(model, X, y)

    def predict(model, X, *args, **kwargs):
        counts['test'] += int(bool(set(X.index) & set(roles['test'].index)))
        return original_predict(model, X, *args, **kwargs)

    def explain_model(raw, B, E, seed, permutations):
        counts['shap'] += 1
        assert set(B.ID) == set(roles['train'].ID.iloc[:4])
        assert set(E.ID) == set(roles['dev_eval'].ID.iloc[:4])
        assert permutations == 10
        p = raw(E[FEATURES])
        phi = np.zeros((len(p), len(FEATURES)))
        phi[:, 0] = p-.5
        return phi, np.full(len(p), .5), 0.

    monkeypatch.setattr(batch, 'fit_resolved', fit)
    monkeypatch.setattr(batch, 'fit_calibrators', cal)
    monkeypatch.setattr(batch, 'explain_arrays', explain_model)
    monkeypatch.setattr(Pipeline, 'predict_proba', predict)
    draft = batch.plan(*inputs, tmp_path/'plan')
    record = authorization(draft, 'train', 'explain', 'evaluate_test')
    train = batch.train(*inputs, tmp_path/'train', authorization=record)
    assert counts == dict(fits=60, cal=120, shap=0, test=0)
    assert train['new_base_fits'] == 60
    repeats = batch.train(*inputs, tmp_path/'train', authorization=record)
    assert repeats == train
    batch.explain(*inputs, tmp_path/'shap', tmp_path/'train', authorization=record)
    assert counts == dict(fits=60, cal=120, shap=30, test=0)
    pairs = pd.read_csv(tmp_path/'shap'/'stability.csv')
    assert pairs.groupby('model').size().to_dict() == dict(lr=45, tree=45, xgb=45)
    with pytest.raises(ValueError, match='model package'):
        batch.evaluate(*inputs, tmp_path/'eval', tmp_path/'train', 'test', authorization=record)
    assert counts['test'] == 0
    record['model_manifest_sha256'] = train['manifest_sha256']
    from credit_reliability.uncertainty_v06 import bootstrap_panels
    monkeypatch.setattr(batch, 'bootstrap_panels', lambda y, p, n: bootstrap_panels(y, p, n=3))
    ev = batch.evaluate(*inputs, tmp_path/'eval', tmp_path/'train', 'test', authorization=record)
    assert ev['test_predict_calls'] == counts['test'] == 180
    assert set(pd.read_csv(tmp_path/'eval'/'predictions.csv').row_id) == set(roles['test'].ID)
    assert len(read_json(tmp_path/'eval'/'conditional-test-bootstrap.json')['panel_order']) == 18
    rep = batch.report(*inputs, tmp_path/'report', tmp_path/'train', tmp_path/'shap', tmp_path/'eval')
    assert rep['test_scored'] and rep['seed_count'] == 10 and counts['test'] == 180
    exports = tmp_path/'report'/'exports'
    assert '45 cặp seed phụ thuộc' in (exports/'report.md').read_text()
    metadata = read_json(exports/'export-provenance.json')
    assert metadata['representative_seed'] == 2101
    assert metadata['evaluation_partition'] == 'test'
    assert metadata['shap_reference_partition'] == 'dev_eval'
    figure5 = (exports/'figure5.svg').read_text()
    assert '10 seeds' in figure5 and 'hai seeds' not in figure5.lower()
    assert 'Supplemental Table 5' in (exports/'supplemental-figure2.svg').read_text()


def test_tampered_package_is_rejected_before_model_load(synthetic, tmp_path, monkeypatch):
    inputs, _ = synthetic
    dev = batch.BatchConfig.read('configs/rehearsal-v06.json')
    inputs = (dev, *inputs[1:])
    root = tmp_path/'train'
    batch.train(*inputs, root)
    monkeypatch.setattr(batch.joblib, 'load', lambda *a: pytest.fail('loaded before integrity check'))
    extra = root/'unexpected'
    extra.touch()
    with pytest.raises(ValueError, match='artifact set'):
        batch.explain(*inputs, tmp_path/'shap', root)
    extra.unlink()
    next(root.glob('fits/*/model.joblib')).write_bytes(b'corrupted')
    with pytest.raises(ValueError, match='artifact hash'):
        batch.explain(*inputs, tmp_path/'shap', root)
