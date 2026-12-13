import numpy as np
import pytest
from credit_reliability import tuning
from credit_reliability.config import ResearchConfig
from credit_reliability.artifacts import save_json, read_json
from test_contracts import fixture_frame


def test_selection_auc_band_ap_then_complexity_and_order():
    c=dict(model='lr',params={'C':1},pay='hybrid',weight='balanced',index=2,roc_auc=.8,average_precision=.6)
    a=dict(c,roc_auc=.79995,average_precision=.61)
    assert tuning.select([c,a])==a
    b=dict(a,params={'C':.1})
    assert tuning.select([a,b])==b
    d=dict(b,pay='numeric',weight='uniform')
    assert tuning.select([b,d])==d
    outside=dict(d,roc_auc=.7998,average_precision=.99)
    assert tuning.select([c,outside])==c


def test_cv_resume_integrity_no_duplicate_completed_fits(tmp_path,monkeypatch):
    cfg=ResearchConfig.read('configs/dev.json')
    # A bounded grid exercises the real fold, fit, checkpoint and selection paths.
    grid=[dict(model=m,params=({'C':.1} if m=='lr' else {'max_depth':2,'min_samples_leaf':2} if m=='tree' else {'max_depth':2,'n_estimators':2,'learning_rate':.1}),
               pay='numeric',weight='uniform',index=0,candidate_id=m) for m in ['lr','tree','xgb']]
    monkeypatch.setattr(tuning,'candidates',lambda _:grid)
    calls=[]
    original=tuning.fit_resolved
    def count(train,*args):
        calls.append(len(train)); return original(train,*args)
    monkeypatch.setattr(tuning,'fit_resolved',count)
    f=fixture_frame(100)
    result=tuning.run_cv(f,cfg,tmp_path,'synthetic')
    assert len(calls)==15 and set(calls)=={80} and result['cv_fits']==15
    tuning.run_cv(f,cfg,tmp_path,'synthetic')
    assert len(calls)==15
    with pytest.raises(ValueError,match='mismatch'): tuning.run_cv(f,cfg,tmp_path,'changed')
    checkpoint=next((tmp_path/'folds').glob('*.json'))
    value=read_json(checkpoint); value['scores']['roc_auc']=.999
    save_json(checkpoint,value)
    with pytest.raises(ValueError,match='integrity'): tuning.run_cv(f,cfg,tmp_path,'synthetic')


def test_strict_json_rejects_nan_and_duplicate_keys(tmp_path):
    with pytest.raises(ValueError): save_json(tmp_path/'x.json',dict(p=np.nan))
    (tmp_path/'x.json').write_text('{"a":1,"a":2}')
    with pytest.raises(ValueError): read_json(tmp_path/'x.json')


def test_zero_fit_group_audit_and_original_feature_order():
    from credit_reliability.diagnostic import profile_groups, fold_audit
    f=fixture_frame(100)
    f.loc[1,f.columns[1:-1]]=f.loc[0,f.columns[1:-1]].to_numpy()
    code,h=profile_groups(f)
    other=f.copy();other['ID']+=1000;other.iloc[:,-1]=1-other.iloc[:,-1]
    c2,h2=profile_groups(other)
    np.testing.assert_array_equal(code,c2);assert h==h2 and code[0]==code[1]
    audits,assignment=fold_audit(f)
    assert len(audits)==10 and len(assignment)==200
    assert all(a['shared_groups']==0 for a in audits if a['mode']=='group')


def test_fold_fit_never_sees_validation_and_unknowns_recorded(tmp_path,monkeypatch):
    from sklearn.model_selection import StratifiedKFold
    cfg=ResearchConfig.read('configs/dev.json')
    f=fixture_frame(100)
    grid=[c for c in tuning.candidates(cfg.spec) if c['weight']=='uniform' and c['index']==0]
    monkeypatch.setattr(tuning,'candidates',lambda _:grid)
    original=tuning.fit_resolved
    received=[]
    def record(train,*args):
        received.append(train.ID.to_numpy());return original(train,*args)
    monkeypatch.setattr(tuning,'fit_resolved',record)
    tuning.run_cv(f,cfg,tmp_path,'synthetic')
    folds=list(StratifiedKFold(5,shuffle=True,random_state=57721).split(f,f.iloc[:,-1]))
    for i,ids in enumerate(received):
        tr,va=folds[i%5]
        np.testing.assert_array_equal(ids,f.iloc[tr].ID)
        assert set(ids).isdisjoint(f.iloc[va].ID)


def test_cv_failed_checkpoint_can_recover_without_repeating_success(tmp_path,monkeypatch):
    cfg=ResearchConfig.read('configs/dev.json')
    grid=[c for c in tuning.candidates(cfg.spec) if c['weight']=='uniform' and c['index']==0]
    monkeypatch.setattr(tuning,'candidates',lambda _:grid)
    original=tuning.fit_resolved; calls=[]
    def fail_once(train,*args):
        calls.append(1)
        if len(calls)==3: raise RuntimeError('controlled failure')
        return original(train,*args)
    monkeypatch.setattr(tuning,'fit_resolved',fail_once)
    f=fixture_frame(100)
    with pytest.raises(RuntimeError,match='controlled'): tuning.run_cv(f,cfg,tmp_path,'synthetic')
    with pytest.raises(ValueError,match='retry-failed'): tuning.run_cv(f,cfg,tmp_path,'synthetic')
    result=tuning.run_cv(f,cfg,tmp_path,'synthetic',retry_failed=True)
    assert result['cv_fits']==15 and len(calls)==16


def test_convergence_retry_raises_only_iteration_cap(monkeypatch):
    import warnings
    from sklearn.exceptions import ConvergenceWarning
    original=tuning.fit_candidate
    caps=[]
    def converge(model,train,candidate):
        caps.append(model.named_steps['model'].max_iter)
        result=original(model,train,candidate)
        if len(caps)==1: warnings.warn('controlled convergence',ConvergenceWarning)
        return result
    monkeypatch.setattr(tuning,'fit_candidate',converge)
    candidate=dict(model='lr',params={'C':1},pay='numeric',weight='balanced',index=0)
    _,attempts=tuning.fit_resolved(fixture_frame(100),candidate,31415,1)
    assert caps==[1000,5000] and attempts[0]['convergence'] and not attempts[1]['convergence']
