import numpy as np
from scipy.stats import spearmanr


def compare(a, b, ks=(5,10)):
    if set(a) != set(b) or not a:
        raise ValueError('Feature names must align exactly')
    names = sorted(a)
    x,y = np.array([a[k] for k in names]), np.array([b[k] for k in names])
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Nonfinite importance')
    constant = np.ptp(x)==0 or np.ptp(y)==0
    result = dict(spearman=None if constant else float(spearmanr(x,y).statistic),
        na_reason='constant_importance' if constant else None,
        rank_tie_count_a=len(x)-len(np.unique(x)),rank_tie_count_b=len(y)-len(np.unique(y)),
        zero_count_a=int((x==0).sum()),zero_count_b=int((y==0).sum()))
    for k in ks:
        if k > len(names):
            raise ValueError('Top-k exceeds original feature count')
        s,t = [set(sorted(z,key=lambda n:(-z[n],n))[:k]) for z in (a,b)]
        result[f'jaccard_{k}'] = len(s&t)/len(s|t)
    return result
