import runpy
import pytest
import numpy as np


def test_verifier_rejects_duplicate_or_nonfinite_json(tmp_path):
    funcs=runpy.run_path('scripts/verify_dev_v06.py')
    for content in ('{"a":1,"a":2}','{"p":NaN}'):
        p=tmp_path/'bad.json';p.write_text(content)
        with pytest.raises(ValueError): funcs['strict'](p)


def test_independent_metrics_handle_tied_scores_and_endpoints():
    funcs=runpy.run_path('scripts/verify_dev_v06.py')
    result=funcs['original_metrics'](np.array([0,1,0,1]),np.array([0.,.5,.5,1.]))
    # AUC 3.5/4, AP=(1+2/3)/2, squared error .5/4;
    # nonempty bins: 0 exact, .5 calibrated, 1 exact.
    np.testing.assert_allclose(result,[.875,5/6,.125,0.],atol=1e-14)
