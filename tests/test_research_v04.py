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
