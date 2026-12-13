import json
import joblib
import numpy as np
import pytest
from credit_reliability import split, preprocessing, calibration, models
from test_contracts import fixture_frame


def test_nested_and_exact_bootstrap_recipe():
    f = fixture_frame(100)
    nested = split.nested(f, 10, 30, 20, 120)
    assert nested.ID.iloc[:10].tolist() == split.subset(f, 10, 20).ID.tolist()
    rng = np.random.default_rng(11)
    expected = np.concatenate([g.ID.to_numpy()[rng.integers(len(g), size=len(g))]
                               for _, g in f.groupby(split.TARGET)])
    draw = split.bootstrap(f, 11)
    np.testing.assert_array_equal(draw.ID, expected)
    assert split.id_hash(draw.ID) == split.id_hash(expected)


def test_grid_and_gates():
    from credit_reliability.config import ResearchConfig
    from credit_reliability.tuning import candidates
    cfg = ResearchConfig.read('configs/dev.json')
    grid = candidates(cfg.spec)
    assert len(grid) == 114 and len(grid)*5 == 570
    assert {m: sum(c['model']==m for c in grid) for m in ('lr','tree','xgb')} == dict(lr=30,tree=36,xgb=48)
    with pytest.raises(ValueError):
        ResearchConfig.from_dict(dict(cfg.to_dict(), mode='main'))
    with pytest.raises(ValueError):
        ResearchConfig.from_dict(dict(cfg.to_dict(), seeds=[2101]))


def test_hybrid_flags_unscaled_and_unknown_pay_diagnostics():
    f = fixture_frame(40)
    for c in preprocessing.PAY:
        f[c] = np.resize([-2,-1,0,1,2],len(f))
    p = preprocessing.make_preprocessor('hybrid').fit(f)
    names = p.get_feature_names_out()
    out = p.transform(f)
    flags = [i for i,n in enumerate(names) if 'flags' in n]
    assert len(flags)==18 and set(np.unique(out[:,flags]))=={0,1}
    q = preprocessing.make_preprocessor('onehot').fit(f)
    bad = f.copy()
    for c in preprocessing.PAY: bad[c]=99
    diag = preprocessing.unknown_diagnostics(q,bad)
    assert all(diag[c]['count']==40 and diag[c]['codes']=={'99':40}
               and diag[c]['all_zero_group'] for c in preprocessing.PAY)


@pytest.mark.parametrize('family',['lr','tree','xgb'])
def test_balanced_weights_and_unweighted_preprocessing(family,monkeypatch):
    f = fixture_frame(40); f[split.TARGET] = [0]*30+[1]*10
    c = dict(model=family, params={},pay='numeric',weight='balanced',index=0)
    p = models.make_candidate(c,31415,1)
    w = models.fit_weights(f[split.TARGET],c['weight'])
    assert w.sum()==pytest.approx(40) and w[-1]==2
    delivered=[]
    estimator=p.named_steps['model']
    original=estimator.fit
    def recorded_fit(X,y,**kwargs):
        delivered.append(kwargs['sample_weight'].copy())
        return original(X,y,**kwargs)
    monkeypatch.setattr(estimator,'fit',recorded_fit)
    models.fit_candidate(p,f,c)
    assert len(delivered)==1
    np.testing.assert_array_equal(delivered[0],w)
    assert p.named_steps['model'].get_params().get('class_weight') is None
    scale=p.named_steps['preprocess'].named_transformers_['numeric'].named_steps['scale']
    np.testing.assert_allclose(scale.mean_,f[preprocessing.NUMERIC].mean())


def test_calibrator_serialization_and_float64(tmp_path):
    f = fixture_frame(60)
    base = models.make_models(1,1)['tree'].fit(f.iloc[:40],f[split.TARGET].iloc[:40])
    fitted = calibration.fit_calibrators(base,f.iloc[40:50],f[split.TARGET].iloc[40:50])
    joblib.dump(fitted,tmp_path/'cal.joblib')
    loaded=joblib.load(tmp_path/'cal.joblib')
    for name in fitted:
        p=fitted[name](f.iloc[50:])
        assert p.dtype==np.float64
        np.testing.assert_allclose(p,loaded[name](f.iloc[50:]),rtol=0,atol=1e-12)
