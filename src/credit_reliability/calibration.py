"""Frozen base models; explicit common logit-probability score for Platt."""
import numpy as np
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression


def p_default(model, X):
    classes = list(model.classes_)
    if set(classes) != {0,1}:
        raise ValueError('Expected both binary classes')
    p = np.asarray(model.predict_proba(X))[:, classes.index(1)]
    if not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Invalid default probabilities')
    return p


def calibration_score(p):
    return logit(np.clip(p, 1e-6, 1-1e-6)).reshape(-1,1)


def fit_calibrators(base, X, y):
    p = p_default(base, X)
    platt = LogisticRegression(C=1e6, solver='lbfgs', max_iter=1000).fit(calibration_score(p), y)
    isotonic = IsotonicRegression(out_of_bounds='clip', y_min=0, y_max=1).fit(p,y)
    return dict(raw=lambda x:p_default(base,x),
        platt=lambda x:p_default(platt,calibration_score(p_default(base,x))),
        isotonic=lambda x:isotonic.predict(p_default(base,x)))
