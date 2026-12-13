import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score


def reliability(y, p, bins=10):
    y, p = np.asarray(y), np.asarray(p,dtype=np.float64)
    if type(bins) is not int or bins<1 or y.ndim!=1 or p.ndim!=1 or len(y) != len(p) or not len(y) or not np.isin(y,[0,1]).all() or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Aligned binary labels and probabilities in [0,1] required')
    indices = np.minimum((p*bins).astype(int),bins-1)
    rows = []
    for b in range(bins):
        mask = indices==b
        rows.append(dict(bin=b,lower=b/bins,upper=(b+1)/bins,n=int(mask.sum()),
            mean_probability=float(p[mask].mean()) if mask.any() else None,
            fraction_default=float(y[mask].mean()) if mask.any() else None))
    return rows


def metrics(y, p, bins=10):
    y,p=np.asarray(y),np.asarray(p,dtype=np.float64)
    rows = reliability(y,p,bins)
    two = len(np.unique(y)) == 2
    return dict(roc_auc=float(roc_auc_score(y,p)) if two else None,
        average_precision=float(average_precision_score(y,p)) if two else None,
        brier=float(np.mean((np.asarray(p)-np.asarray(y))**2)),
        ece=float(sum(r['n']/len(y)*abs(r['mean_probability']-r['fraction_default']) for r in rows if r['n'])))
