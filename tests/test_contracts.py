import numpy as np
import pandas as pd
import pytest
from credit_reliability import data, split, preprocessing, calibration, evaluation, stability, schema
from sklearn.linear_model import LogisticRegression


def api(module, name):
    assert hasattr(module, name), f"Missing required behavior: {module.__name__}.{name}"
    return getattr(module, name)


def fixture_frame(n=100):
    rng = np.random.default_rng(12)
    frame = pd.DataFrame(rng.normal(size=(n, 23)), columns=data.FEATURES)
    frame['ID'] = np.arange(1, n+1)
    frame[data.TARGET] = np.arange(n) % 2
    return frame[['ID', *data.FEATURES, data.TARGET]]


def test_loader_schema_rejects_target_in_predictors_and_duplicate_id():
    validate = api(data, 'validate')
    f = fixture_frame()
    validate(f)
    with pytest.raises(ValueError):
        validate(f.rename(columns={data.TARGET: 'wrong'}))
    f.loc[1, 'ID'] = f.loc[0, 'ID']
    with pytest.raises(ValueError):
        validate(f)


def test_loader_rejects_changed_bytes_before_excel_parsing(tmp_path):
    path = tmp_path/'changed.xls'
    path.write_bytes(b'untrusted source replacement')
    with pytest.raises(ValueError, match='checksum'):
        data.load(path)


def test_audit_distinguishes_same_profiles_and_conflicting_labels():
    audit = api(data, 'audit')
    f = fixture_frame(10)
    f.loc[1, data.FEATURES] = f.loc[0, data.FEATURES].values
    f.loc[2, data.FEATURES] = f.loc[0, data.FEATURES].values
    r = audit(f)
    assert r['predictor_duplicate_extra_rows'] == 2
    assert r['predictor_label_duplicate_extra_rows'] == 1
    assert r['conflicting_profile_groups'] == 1


def test_split_has_disjoint_customer_roles_and_preserves_all_ids():
    partition = api(split, 'partition')
    f = fixture_frame()
    parts = partition(f, 41)
    assert {k: len(v) for k,v in parts.items()} == {'train':60,'calibration':10,'dev_eval':10,'test':20}
    assert len(set.union(*(set(v.ID) for v in parts.values()))) == 100
    for a, x in parts.items():
        for b, y in parts.items():
            if a != b:
                assert set(x.ID).isdisjoint(y.ID)


def test_preprocessing_is_fitted_on_train_and_preserves_feature_groups():
    make = api(preprocessing, 'make_preprocessor')
    f = fixture_frame(20)
    f.loc[:, ['SEX','EDUCATION','MARRIAGE']] = 1
    p = make()
    p.fit(f[data.FEATURES])
    before = p.named_transformers_['numeric'].named_steps['scale'].mean_.copy()
    other = f[data.FEATURES].copy()
    other['LIMIT_BAL'] = 1e12
    other['EDUCATION'] = 99
    out = p.transform(other)
    assert np.array_equal(before, p.named_transformers_['numeric'].named_steps['scale'].mean_)
    assert np.isfinite(out).all()


def test_unseen_nominal_codes_are_counted_without_fitting_evaluation():
    diagnose = api(preprocessing, 'category_diagnostics')
    f = fixture_frame(10)
    f.loc[:, ['SEX','EDUCATION','MARRIAGE']] = 1
    p = preprocessing.make_preprocessor().fit(f[data.FEATURES])
    other = f.copy(); other['EDUCATION'] = 99
    assert diagnose(p, other[data.FEATURES]) == {'SEX':0,'EDUCATION':10,'MARRIAGE':0}


def test_probability_selects_class_one_even_when_class_order_reversed():
    prob = api(calibration, 'p_default')
    class Reverse:
        classes_ = np.array([1,0])
        def predict_proba(self, X):
            return np.tile([.8,.2], (len(X),1))
    assert prob(Reverse(), np.zeros((3,2))).tolist() == [.8,.8,.8]


def test_calibrators_never_refit_base_and_emit_valid_probabilities():
    fit = api(calibration, 'fit_calibrators')
    rng = np.random.default_rng(9)
    X = rng.normal(size=(100, 2)); y = (X[:,0] > 0).astype(int)
    model = LogisticRegression().fit(X[:60],y[:60])
    coef = model.coef_.copy()
    variants = fit(model, X[60:80], y[60:80])
    assert set(variants) == {'raw','platt','isotonic'}
    assert np.array_equal(model.coef_, coef)
    for pred in variants.values():
        p = pred(X[80:])
        assert len(p) == 20 and np.isfinite(p).all() and ((p>=0)&(p<=1)).all()


def test_binary_brier_and_ece_include_one_boundary_and_empty_bins():
    metrics = api(evaluation, 'metrics')
    r = metrics(np.array([0,1]), np.array([0.,1.]), bins=10)
    assert r['brier'] == 0 and r['ece'] == 0 and r['roc_auc'] == 1 and r['average_precision'] == 1
    r = metrics(np.array([0,1]), np.array([.25,.75]), bins=2)
    assert r['brier'] == .0625 and r['ece'] == .25
    with pytest.raises(ValueError):
        metrics(np.array([0,1]), np.array([-.1,1.]))


def test_stability_ties_use_average_rank_and_deterministic_top_k():
    compare = api(stability, 'compare')
    r = compare({'b':1.,'a':1.,'c':0.}, {'a':1.,'b':1.,'c':0.}, ks=(1,2))
    assert r['spearman'] == 1 and r['jaccard_1'] == 1 and r['jaccard_2'] == 1
    assert r['rank_tie_count_a'] == 1
    assert r['zero_count_a'] == 1 and r['zero_count_b'] == 1
    z = compare({'a':0.,'b':0.}, {'a':0.,'b':0.}, ks=(1,))
    assert z['spearman'] is None and z['na_reason'] == 'constant_importance'


def test_prediction_schema_catches_duplicate_keys_wrong_ids_and_invalid_probability():
    check = api(schema, 'validate_predictions')
    r = pd.DataFrame(dict(run_id=['r','r'],model=['lr','lr'],seed=[1,1],variant=['raw','raw'],
        row_id=[10,11],partition=['dev_eval','dev_eval'],class_id=[1,1],y_true=[0,1],p_default=[.2,.8]))
    check(r, {10:0,11:1})
    for bad in [pd.concat([r,r]),r.assign(row_id=[11,10]),r.assign(p_default=[2.,.1])]:
        with pytest.raises(ValueError):
            check(bad, {10:0,11:1})
