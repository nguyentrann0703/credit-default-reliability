"""Batch evaluation with the half-open reliability bins specified by K07."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def reliability(y, p, bins=10):
    y, p = np.asarray(y), np.asarray(p, dtype=np.float64)
    if (type(bins) is not int or bins < 1 or y.ndim != 1 or p.ndim != 1
            or len(y) != len(p) or not len(y) or not np.isin(y, [0, 1]).all()
            or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any()):
        raise ValueError('Aligned binary labels and probabilities in [0,1] required')
    edges = np.arange(bins + 1, dtype=np.float64) / bins
    indices = np.searchsorted(edges[1:-1], p, side='right')
    rows = []
    for index in range(bins):
        mask = indices == index
        count = int(mask.sum())
        rows.append(dict(bin=index, lower=float(edges[index]), upper=float(edges[index + 1]),
                         n=count, mean_probability=float(p[mask].mean()) if count else None,
                         fraction_default=float(y[mask].mean()) if count else None))
    return rows


def metrics(y, p, bins=10):
    y, p = np.asarray(y), np.asarray(p, dtype=np.float64)
    rows = reliability(y, p, bins)
    two_classes = len(np.unique(y)) == 2
    return dict(
        roc_auc=float(roc_auc_score(y, p)) if two_classes else None,
        average_precision=float(average_precision_score(y, p)) if two_classes else None,
        brier=float(np.mean((p - y) ** 2)),
        ece=float(sum(row['n'] / len(y) * abs(row['mean_probability'] - row['fraction_default'])
                      for row in rows if row['n'])),
    )
