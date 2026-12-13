"""Frozen base models; explicit common logit-probability score for Platt."""
import numpy as np
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression


def p_default(model, X):
    classes = list(model.classes_)
    if set(classes) != {0,1}:
        raise ValueError('Expected both binary classes')
    p = np.asarray(model.predict_proba(X),dtype=np.float64)[:, classes.index(1)]
    if p.shape!=(len(X),) or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Invalid default probabilities')
    return p


def calibration_score(p):
    return logit(np.clip(p, 1e-6, 1-1e-6)).reshape(-1,1)


def fit_calibrators(base, X, y):
    p = p_default(base, X)
    platt = LogisticRegression(C=1e6, solver='lbfgs', max_iter=1000).fit(calibration_score(p), y)
    isotonic = IsotonicRegression(out_of_bounds='clip', y_min=0, y_max=1).fit(p,y)
    return {name:CalibratedPredictor(base,name,cal) for name,cal in
            [('raw',None),('platt',platt),('isotonic',isotonic)]}


class CalibratedPredictor:
    """Serializable callable adapter preserving the original pilot API."""
    def __init__(self, base, variant, calibrator=None):
        self.base,self.variant,self.calibrator = base,variant,calibrator

    def __call__(self, X):
        p = p_default(self.base,X)
        if self.variant=='platt':
            p = p_default(self.calibrator,calibration_score(p))
        elif self.variant=='isotonic':
            p = np.asarray(self.calibrator.predict(p),dtype=np.float64)
        if not np.isfinite(p).all() or ((p<0)|(p>1)).any():
            raise ValueError('Invalid calibrated probabilities')
        return p
