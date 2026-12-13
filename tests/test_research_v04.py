import numpy as np
import pandas as pd
import pytest
from credit_reliability.config import ResearchConfig
from credit_reliability import research
from credit_reliability.artifacts import read_json
from test_contracts import fixture_frame


def test_dev_unit_serialization_artifacts_resume_and_no_test_prediction(tmp_path,monkeypatch):
    cfg=ResearchConfig.read('configs/dev.json')
    f=fixture_frame(180)
    c=dict(model='tree',params=dict(max_depth=2,min_samples_leaf=2),pay='hybrid',weight='balanced',index=0,candidate_id='test')
    train,cal,dev,B,E=f.iloc[:100],f.iloc[100:130],f.iloc[130:160],f.iloc[160:170],f.iloc[130:132]
    record=research.run_fit(train,cal,dev,B,E,c,cfg,tmp_path/'fit',1101,do_shap=True,permutations=1)
    assert record['status']=='complete' and record['calibrator_fits']==2
    assert record['prediction_dtype']=='float64' and record['reload_max_error']<=1e-12
    saved=np.load(tmp_path/'fit'/'arrays.npz')
    assert saved['phi'].shape==(2,23) and len(saved['dev_ids'])==30
    assert set(saved['dev_ids'])==set(dev.ID) and set(saved['dev_ids']).isdisjoint(train.ID)
    calls=[]
    monkeypatch.setattr(research,'fit_resolved',lambda *a: calls.append(a))
    assert research.run_fit(train,cal,dev,B,E,c,cfg,tmp_path/'fit',1101,do_shap=True,permutations=1)==record
    assert calls==[]
    (tmp_path/'fit'/'arrays.npz').write_bytes(b'corrupt')
    with pytest.raises(ValueError,match='hash'): research.run_fit(train,cal,dev,B,E,c,cfg,tmp_path/'fit',1101,do_shap=True,permutations=1)


def test_one_seed_stability_exports_headers():
    from credit_reliability.research import stability_tables
    importance=pd.DataFrame([dict(model='tree',seed=1101,feature=f'x{i}',mean_abs_shap=float(i)) for i in range(23)])
    pairs,summary=stability_tables(importance)
    assert pairs.empty and set(['model','run_a','run_b','spearman','jaccard_positive_10']).issubset(pairs.columns)
    assert summary.iloc[0].nominal_pairs==0 and pd.isna(summary.iloc[0].jackknife_se)


def test_small_driver_integration_assembles_saved_fit_record_without_duplicate_seed(tmp_path,monkeypatch):
    from credit_reliability.tuning import candidates
    from credit_reliability.uncertainty import bootstrap_metrics
    cfg=ResearchConfig.read('configs/dev.json')
    f=fixture_frame(200)
    roles=dict(train=f.iloc[:120],calibration=f.iloc[120:150],dev_eval=f.iloc[150:180],test=f.iloc[180:])
    B=f.iloc[:4];E=roles['dev_eval'].iloc[:2];pool=f.iloc[4:120]
    monkeypatch.setattr(research,'research_panels',lambda frame,spec:(roles,pool,B,E))
    monkeypatch.setattr(research,'check_selection',lambda *args:None)
    monkeypatch.setattr(research,'bootstrap_metrics',lambda y,p,n:bootstrap_metrics(y,p,n=3))
    import credit_reliability.reporting as reporting
    monkeypatch.setattr(reporting,'export_research',lambda *args:None)
    winners={c['model']:c for c in candidates(cfg.spec) if c['index']==0}
    selection=dict(winners=winners,uniform=winners)
    result=research.run_dev(f,cfg,selection,tmp_path,'synthetic')
    assert result['main_base_fits']==6 and result['uniform_additional_base_fits']==0
    prediction=pd.read_csv(tmp_path/'predictions.csv')
    assert set(prediction.row_id)==set(roles['dev_eval'].ID)
    assert set(prediction.row_id).isdisjoint(roles['test'].ID)


def test_selection_source_allows_driver_export_delta_but_rejects_fit_code(monkeypatch):
    from credit_reliability.artifacts import provenance
    from credit_reliability.split import id_hash
    from credit_reliability.tuning import candidates
    from copy import deepcopy
    cfg=ResearchConfig.read('configs/dev.json');pool=fixture_frame(100)
    current=provenance()
    previous=deepcopy(current)
    previous['source_files']['src/credit_reliability/research.py']='prior-driver'
    previous['code_sha256']='prior-whole-package'
    winners={c['model']:c for c in candidates(cfg.spec) if c['index']==0}
    selection=dict(status='complete',cv_fits=570,test_scored=False,winners=winners,uniform=winners,
        context=dict(config_id=cfg.config_id,source_sha256='synthetic',pool_sha256=id_hash(pool.ID),provenance=previous))
    result=research.check_selection(selection,cfg,pool,'synthetic')
    assert list(result)==['src/credit_reliability/research.py']
    previous['source_files']['src/credit_reliability/pipeline.py']='prior-pilot'
    assert set(research.check_selection(selection,cfg,pool,'synthetic'))=={
        'src/credit_reliability/research.py','src/credit_reliability/pipeline.py'}
    previous['source_files']['src/credit_reliability/models.py']='changed-model'
    with pytest.raises(ValueError,match='fit dependency'): research.check_selection(selection,cfg,pool,'synthetic')
