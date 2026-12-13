import numpy as np
import pandas as pd
import shap
from .data import FEATURES


def explain(predict, background, reference, seed, permutations):
    if len(background)==0 or len(reference)==0 or type(permutations) is not int or permutations<1:
        raise ValueError('Nonempty SHAP panels and positive permutation count required')
    # Mask original features as units; transformations stay inside model callable.
    def call(x):
        return predict(pd.DataFrame(x,columns=FEATURES))
    bg = background[FEATURES].to_numpy()
    ref = reference[FEATURES].to_numpy()
    explainer = shap.PermutationExplainer(call, shap.maskers.Independent(bg,max_samples=len(bg)),
        feature_names=FEATURES, seed=seed, link=shap.links.identity)
    result = explainer(ref, max_evals=permutations*(2*len(FEATURES)+1), silent=True)
    residual = float(np.max(np.abs(result.base_values + result.values.sum(axis=1) - call(ref))))
    if result.values.shape != (len(ref),len(FEATURES)) or result.base_values.shape!=(len(ref),) or not np.isfinite(result.base_values).all() or not np.isfinite(result.values).all() or not np.isfinite(residual) or residual>1e-5:
        raise ValueError('SHAP shape/finite/additivity contract failed')
    return result.values, result.base_values, residual
