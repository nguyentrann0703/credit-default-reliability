import numpy as np
import pandas as pd
import pytest
from credit_reliability.config import ResearchConfig
from credit_reliability.tuning import candidates
from test_contracts import fixture_frame


def test_two_branch_driver_fits_independently_and_never_predicts_test(tmp_path,monkeypatch):
    from credit_reliability import research_v06 as r
    from credit_reliability.uncertainty_v06 import bootstrap_panels
    cfg=ResearchConfig.read('configs/dev-v06.json');f=fixture_frame(240)
    roles=dict(train=f.iloc[:140],calibration=f.iloc[140:180],dev_eval=f.iloc[180:220],test=f.iloc[220:])
    B=f.iloc[:4];E=roles['dev_eval'].iloc[:2];pool=f.iloc[4:140]
    monkeypatch.setattr(r,'research_panels',lambda *a:(roles,pool,B,E))
    monkeypatch.setattr(r,'validate_selection',lambda *a:{})
    monkeypatch.setattr(r,'bootstrap_panels',lambda y,p,n:bootstrap_panels(y,p,n=3))
    monkeypatch.setattr(r,'export_v06',lambda *a:None)
    # Real fitting/calibration; only expensive SHAP uses the existing permutation
    # algorithm with one permutation on a two-customer synthetic reference.
    import credit_reliability.research as legacy
    original=legacy.explain
    monkeypatch.setattr(legacy,'explain',lambda raw,B,E,seed,perms:original(raw,B,E,seed,1))
    grid=candidates(cfg.spec)
    branches={b:{} for b in ('uniform','balanced')}
    for b in branches:
        for m in ('lr','tree','xgb'):
            branches[b][m]=next(c for c in grid if c['model']==m and c['pay']=='onehot' and c['weight']==b)
    selection=dict(branches=branches,selection_id='synthetic')
    from sklearn.pipeline import Pipeline
    predict=Pipeline.predict_proba
    def guard(self,X,*a,**kw):
        assert set(X.index).isdisjoint(roles['test'].index)
        return predict(self,X,*a,**kw)
    monkeypatch.setattr(Pipeline,'predict_proba',guard)
    result=r.run_dev(f,cfg,selection,tmp_path/'run','synthetic')
    assert (result['primary_base_fits'],result['supplemental_base_fits'],result['calibrator_fits'],result['shap_runs'],result['post_cv_debug_refits'])==(6,6,24,6,0)
    assert result['test_predict_calls']==0
    from credit_reliability.artifacts import read_json
    records=read_json(tmp_path/'run'/'fit-records.json')
    assert len({x['fit_id'] for x in records})==12
    for seed in cfg.seeds:
        records_s=[x for x in records if x['seed']==seed]
        assert len({x['train_hash'] for x in records_s})==1
        assert len({x['calibration_hash'] for x in records_s})==1
        assert len({x['dev_hash'] for x in records_s})==1
    preds=pd.read_csv(tmp_path/'run'/'predictions.csv')
    assert len(preds)==2*3*2*3*40 and set(preds.branch)=={'uniform','balanced'}
    assert set(preds.row_id).isdisjoint(roles['test'].ID)
    assert set(pd.read_csv(tmp_path/'run'/'importance.csv').branch)=={'uniform'}
    for record in records:
        a=np.load(tmp_path/'run'/record['path']/'arrays.npz')
        assert a['phi'].shape==((2,23) if record['branch']=='uniform' else (0,23))
    # Completed run reuse must not fit again, and corrupt metadata must fail
    # before any other folder can be trained.
    def forbidden(*a,**kw): raise AssertionError('unexpected repeated fit')
    monkeypatch.setattr(legacy,'fit_resolved',forbidden)
    r.run_dev(f,cfg,selection,tmp_path/'run','synthetic')
    extra=tmp_path/'run'/'extra.txt'
    extra.touch()
    with pytest.raises(ValueError,match='artifact set'):
        r.run_dev(f,cfg,selection,tmp_path/'run','synthetic')
    extra.unlink()
    # Simulate an interruption just before the final bundle manifest.
    (tmp_path/'run'/'manifest.json').unlink()
    resumed=r.run_dev(f,cfg,selection,tmp_path/'run','synthetic')
    assert resumed['new_base_fits']==0 and resumed['reused_base_fits']==12
    assert resumed['base_fit_attempts']==result['base_fit_attempts']
    assert all(row['reused'] for row in read_json(tmp_path/'run'/'fit-records.json'))
    path=tmp_path/'run'/records[-1]['path']/'complete.json'
    d=read_json(path);d['candidate']['weight']='uniform'
    from credit_reliability.artifacts import save_json
    save_json(path,d)
    with pytest.raises(ValueError): r.run_dev(f,cfg,selection,tmp_path/'run','synthetic')


def test_malformed_config_and_selection_fail_before_fit(tmp_path):
    from credit_reliability import research_v06 as r
    cfg=ResearchConfig.read('configs/dev.json')
    with pytest.raises(ValueError): r.run_dev(fixture_frame(100),cfg,{},tmp_path,'bad')


def test_failure_after_calibration_preserves_completed_fit_counts(tmp_path,monkeypatch):
    from credit_reliability import research as r
    from credit_reliability.artifacts import read_json
    cfg=ResearchConfig.read('configs/dev-v06.json');f=fixture_frame(180)
    c=next(c for c in candidates(cfg.spec) if c['model']=='tree' and c['pay']=='onehot' and c['weight']=='uniform')
    def fail(*a,**kw): raise RuntimeError('controlled SHAP failure')
    monkeypatch.setattr(r,'explain',fail)
    with pytest.raises(RuntimeError,match='controlled'):
        r.run_fit(f.iloc[:100],f.iloc[100:130],f.iloc[130:160],f.iloc[160:170],f.iloc[130:132],c,cfg,tmp_path,1101)
    d=read_json(tmp_path/'failure.json')
    assert d['completed_base_fits']==1 and d['completed_calibrator_fits']==2
    assert d['shap_attempts']==1 and len(d['attempts'])==1
    assert d['stage']=='shap' and not d['test_scored']


@pytest.mark.parametrize('extra',['model.tmp.joblib','failure.json'])
def test_resume_rejects_leftover_failure_or_temporary_payload(tmp_path,extra):
    from credit_reliability.research_v06 import check_complete,FIT_FILES
    from credit_reliability.artifacts import object_hash,save_json
    from credit_reliability.data import sha256
    for name in FIT_FILES: (tmp_path/name).write_bytes(b'fixture')
    record=dict(status='complete',artifacts={n:sha256(tmp_path/n) for n in FIT_FILES})
    record['record_sha256']=object_hash(record);save_json(tmp_path/'complete.json',record)
    check_complete(tmp_path)
    (tmp_path/extra).write_bytes(b'leftover')
    with pytest.raises(ValueError): check_complete(tmp_path)
