import numpy as np
import pytest


def test_shared_draws_canonical_order_and_explicit_crossweight_sign():
    from credit_reliability.uncertainty_v06 import bootstrap_panels
    y=np.array([0,0,1,1])
    uniform=np.array([[.1,.2,.6,.8],[.2,.3,.7,.9]])
    balanced=np.array([[.5,.6,.8,.9],[.4,.6,.8,.95]])
    p={'uniform/lr/raw':uniform,'balanced/lr/raw':balanced}
    first,draws,meta=bootstrap_panels(y,p,n=4)
    second,reversed_draws,meta2=bootstrap_panels(y,dict(reversed(list(p.items()))),n=4)
    assert first==second and meta==meta2
    assert meta['panel_order']==['balanced/lr/raw','uniform/lr/raw']
    assert meta['cross_weight_sign']=='balanced - uniform'
    key='balanced/lr/raw-uniform/lr/raw'
    np.testing.assert_array_equal(draws[key],draws['balanced/lr/raw']-draws['uniform/lr/raw'])
    for k in draws: np.testing.assert_array_equal(draws[k],reversed_draws[k])
    assert len(meta['customer_draws_sha256'])==64


def test_invalid_panels_fail_before_bootstrap():
    from credit_reliability.uncertainty_v06 import bootstrap_panels
    for key,p in [('main/lr/raw',np.array([[.1,.8]])),('uniform/lr/raw',np.array([[float('nan'),.8]]))]:
        with pytest.raises(ValueError): bootstrap_panels([0,1],{key:p},n=2)


def exact_bin_masks(p, bins):
    return [
        (p >= index / bins) & ((p < (index + 1) / bins) if index < bins - 1 else (p <= 1))
        for index in range(bins)
    ]


def exact_ece(y, p, bins):
    return sum(
        mask.mean() * abs(p[mask].mean() - y[mask].mean())
        for mask in exact_bin_masks(p, bins) if mask.any()
    )


@pytest.mark.parametrize('bins', [1, 10])
def test_main_reliability_uses_exact_bin_edges(bins):
    from credit_reliability.batch import metrics, reliability

    thresholds = np.arange(1, 10) / 10
    p = np.concatenate(([0, np.nextafter(0., 1.)], np.nextafter(thresholds, 0.),
                        thresholds, np.nextafter(thresholds, 1.), [np.nextafter(1., 0.), 1]))
    y = np.arange(len(p)) % 2
    for row, mask in zip(reliability(y, p, bins), exact_bin_masks(p, bins), strict=True):
        assert row['n'] == mask.sum()
        assert row['mean_probability'] == pytest.approx(p[mask].mean())
        assert row['fraction_default'] == pytest.approx(y[mask].mean())
    assert metrics(y, p, bins)['ece'] == pytest.approx(exact_ece(y, p, bins))


def test_main_bootstrap_uses_the_same_exact_ece_boundaries():
    from credit_reliability.batch import bootstrap_panels
    from credit_reliability.uncertainty import MEASURES

    y = np.array([0, 1, 1, 1])
    p = np.array([np.nextafter(.9, 0.), .9, 1., 0.])
    name = 'uniform/lr/raw'
    _, draws, _ = bootstrap_panels(y, {name: p[None, :]}, n=8)
    rng = np.random.default_rng(271835)
    expected = []
    for _ in range(8):
        rng.integers(1, size=1)
        ids = np.concatenate(([0], 1 + rng.integers(3, size=3)))
        expected.append(exact_ece(y[ids], p[ids], 10))
    np.testing.assert_allclose(draws[name][:, MEASURES.index('ece')], expected, rtol=0, atol=1e-15)


def test_spearman_keeps_average_ranks_for_ties():
    from credit_reliability.stability import compare

    names = tuple('abcdefghij')
    a = dict(zip(names, [1., 1., 0., 0., 2., 3., 4., 5., 6., 7.]))
    b = dict(zip(names, [1., 0., 1., 0., 2., 3., 4., 5., 6., 7.]))
    rank_a = [3.5, 3.5, 1.5, 1.5, 5, 6, 7, 8, 9, 10]
    rank_b = [3.5, 1.5, 3.5, 1.5, 5, 6, 7, 8, 9, 10]
    assert compare(a, b)['spearman'] == pytest.approx(np.corrcoef(rank_a, rank_b)[0, 1])
