import numpy as np
import pandas as pd
import pytest
from credit_reliability import stability, evaluation, schema


def test_stability_positive_sets_and_boundary_flags():
    flags=stability.importance_flags(dict(a=1.,b=1.,c=0.),ks=(1,2))
    assert flags['boundary_tie_count_1']==2 and flags['boundary_tie_count_2']==0
    assert flags['n_nonzero']==2 and not flags['top_2_has_zero']
    r=stability.compare(dict(a=0.,b=0.),dict(a=0.,b=0.),ks=(1,))
    assert r['jaccard_positive_1'] is None and r['positive_na_reason_1']=='both_positive_sets_empty'
    assert stability.compare(dict(a=1.,b=0.),dict(a=0.,b=0.),ks=(1,))['jaccard_positive_1']==0


def test_jackknife_recomputes_pairs_not_independent_pair_se():
    from credit_reliability.uncertainty import jackknife
    pairs=pd.DataFrame([dict(run_a=i,run_b=j,value=float(i+j)) for i in range(10) for j in range(i+1,10)])
    got=jackknife(pairs,list(range(10)),'value')
    expected=np.array([np.mean([i+j for i in range(10) for j in range(i+1,10) if s not in (i,j)]) for s in range(10)])
    assert got['valid_pairs']==45 and got['leave_valid_pairs']==[36]*10
    assert got['jackknife_se']==pytest.approx(np.sqrt(9/10*np.sum((expected-expected.mean())**2)))
    small=jackknife(pairs.iloc[:1],[0,1],'value')
    assert small['jackknife_se'] is None


def test_bootstrap_paired_seed_mean_and_differences():
    from credit_reliability.uncertainty import bootstrap_metrics
    y=np.array([0,0,1,1])
    p=np.array([[.1,.4,.3,.9],[.4,.1,.9,.3]],dtype=np.float64)
    rows,draws=bootstrap_metrics(y,{'a':p,'b':p.copy()},n=5,seed=271835)
    assert np.all(draws['a-b']==0)
    rng=np.random.default_rng(271835)
    ids=np.r_[np.flatnonzero(y==0)[rng.integers(2,size=2)],np.flatnonzero(y==1)[rng.integers(2,size=2)]]
    assert draws['a'][0,0]==pytest.approx(np.mean([evaluation.metrics(y[ids],v[ids])['roc_auc'] for v in p]))
    assert rows['a']['roc_auc']['low']==np.percentile(draws['a'][:,0],2.5,method='linear')


def test_prediction_empty_and_invalid_seed_rejected():
    with pytest.raises(ValueError): schema.validate_predictions(pd.DataFrame(columns=schema.PREDICTION_COLUMNS),{})
    r=pd.DataFrame(dict(run_id=['r'],model=['lr'],seed=[1.5],variant=['raw'],row_id=[1],partition=['dev_eval'],class_id=[1],y_true=[0],p_default=[.2]))
    with pytest.raises(ValueError): schema.validate_predictions(r,{1:0})


def test_curves_fixed_grid_ties_and_endpoints():
    from credit_reliability.reporting import curve_grids
    got=curve_grids(np.array([0,1,0,1]),np.array([.1,.5,.5,.9]))
    assert len(got['grid'])==1001 and len(got['fpr'])==4  # three unique probability thresholds plus infinity
    assert got['mean_roc'][0]==.5 and got['mean_roc'][-1]==1
    assert got['mean_pr'][-1]==pytest.approx(2/3)


@pytest.mark.parametrize('y,p',[(np.array([]),np.array([])),(np.array([[0,1]]),np.array([[.1,.9]])),(np.array([0,1]),np.array([np.nan,.9]))])
def test_metrics_reject_invalid_shapes_and_nonfinite(y,p):
    with pytest.raises(ValueError): evaluation.metrics(y,p)
