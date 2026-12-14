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
