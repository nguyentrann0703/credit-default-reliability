import json
import numpy as np
import pytest
from credit_reliability import pipeline, explainability
from test_contracts import api, fixture_frame


def test_probability_shap_additivity_and_original_feature_units():
    explain = api(explainability, 'explain')
    f = fixture_frame(12)
    def predict(x):
        return 1 / (1+np.exp(-np.asarray(x)[:,0]/10))
    values, base, residual = explain(predict, f.iloc[:4], f.iloc[4:6], seed=7, permutations=1)
    assert values.shape == (2,23)
    assert residual < 1e-6
    assert np.abs(values[:,1:]).max() < 1e-6


@pytest.mark.parametrize('seeds',[[11],[11,12]])
def test_synthetic_pipeline_produces_nine_variants_without_test_predictions(tmp_path,seeds):
    run = api(pipeline, 'run')
    cfg = dict(mode='smoke',protocol_version='0.1-proposed',split_seed=41,seeds=seeds,
        model_seed=31,explainer_seed=51,train_n=120,calibration_n=40,eval_n=20,
        background_n=4,reference_n=2,shap_permutations=1,threads=2)
    result = run(fixture_frame(240), cfg, tmp_path/'run', source_hash='synthetic')
    assert result['status'] == 'complete' and result['test_scored'] is False
    import pandas as pd
    pred = pd.read_csv(tmp_path/'run'/'predictions.csv')
    assert len(pred) == len(seeds)*3*3*20
    assert set(pred.partition) == {'dev_eval'}
    assert set(pred.variant) == {'raw','platt','isotonic'}
    stability = pd.read_csv(tmp_path/'run'/'stability.csv')
    assert list(stability.columns)==['model','run_a','run_b','variant','class_id','output_space',
        'spearman','na_reason','rank_tie_count_a','rank_tie_count_b','zero_count_a','zero_count_b',
        'jaccard_5','jaccard_10']
    manifest = json.loads((tmp_path/'run'/'manifest.json').read_text())
    assert manifest['reference_ids'] and manifest['background_ids']
    assert len(manifest['artifact_sha256']) >= 6
    def reject_constant(value):
        raise ValueError(f'Nonstandard JSON constant: {value}')
    json.loads((tmp_path/'run'/'fit_records.json').read_text(),parse_constant=reject_constant)
    memberships = pd.read_csv(tmp_path/'run'/'splits.csv')
    roles = memberships[memberships.run_id.eq('partition')]
    test_ids = set(roles[roles.partition.eq('test')].row_id)
    train_ids = set(memberships[memberships.partition.eq('train_draw')].row_id)
    assert test_ids.isdisjoint(train_ids | set(pred.row_id) | set(manifest['reference_ids']) | set(manifest['background_ids']) | set(manifest['calibration_ids']))
    assert train_ids.isdisjoint(manifest['calibration_ids'])
    assert set(manifest['reference_ids']).issubset(manifest['evaluation_ids'])
    import pytest
    with pytest.raises(FileExistsError):
        run(fixture_frame(240),cfg,tmp_path/'run',source_hash='synthetic')
    with pytest.raises(ValueError):
        run(fixture_frame(240),dict(cfg,mode='main'),tmp_path/'main',source_hash='synthetic')
