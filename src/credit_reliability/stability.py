import numpy as np
from scipy.stats import spearmanr


def importance_flags(a, ks=(5,10)):
    values=np.asarray(list(a.values()),dtype=float)
    if not len(values) or not np.isfinite(values).all() or (values<0).any():
        raise ValueError('Nonnegative finite importance required')
    ordered=sorted(a,key=lambda n:(-a[n],n))
    constant=bool(np.ptp(values)==0)
    result=dict(n_nonzero=int((values>0).sum()),vector_constant=constant,
        spearman_undefined=constant,undefined_reason='constant_importance' if constant else None)
    for k in ks:
        if not 1<=k<=len(ordered): raise ValueError('Invalid Top-k')
        top=ordered[:k]
        zeros=sum(a[n]==0 for n in top)
        cut=a[ordered[k-1]]
        boundary=sum(v==cut for v in values) if k<len(ordered) and cut==a[ordered[k]] else 0
        result.update({f'top_{k}_has_zero':bool(zeros),f'top_{k}_zero_count':int(zeros),
                       f'boundary_tie_count_{k}':int(boundary)})
    return result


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
    for suffix,z in [('a',a),('b',b)]:
        result.update({f'{key}_{suffix}':v for key,v in importance_flags(z,ks).items()})
    for k in ks:
        if k > len(names):
            raise ValueError('Top-k exceeds original feature count')
        s,t = [set(sorted(z,key=lambda n:(-z[n],n))[:k]) for z in (a,b)]
        result[f'jaccard_{k}'] = len(s&t)/len(s|t)
        positive_s={n for n in s if a[n]>0}; positive_t={n for n in t if b[n]>0}
        union=positive_s|positive_t
        result[f'jaccard_positive_{k}']=len(positive_s&positive_t)/len(union) if union else None
        result[f'positive_na_reason_{k}']=None if union else 'both_positive_sets_empty'
    return result
