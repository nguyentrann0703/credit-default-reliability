"""Conditional customer bootstrap and exploratory leave-one-seed jackknife."""
import itertools
import numpy as np
from .evaluation import metrics

MEASURES=('roc_auc','average_precision','brier','ece')


def bootstrap_metrics(y, panels, n=1000, seed=271835, *, metric_fn=metrics):
    y=np.asarray(y)
    if y.ndim!=1 or set(np.unique(y))!={0,1} or not panels or type(n) is not int or n<1:
        raise ValueError('Two-class customer panel and positive bootstrap count required')
    seeds=None
    for p in panels.values():
        p=np.asarray(p)
        if p.ndim!=2 or p.shape[1]!=len(y) or not p.shape[0] or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
            raise ValueError('Aligned seed x customer probabilities required')
        if seeds is not None and p.shape[0]!=seeds: raise ValueError('Unpaired seed panel')
        seeds=p.shape[0]
    rng=np.random.default_rng(seed)
    classes=[np.flatnonzero(y==c) for c in (0,1)]
    draws={k:np.empty((n,len(MEASURES)),dtype=np.float64) for k in panels}
    for b in range(n):
        ids=np.concatenate([g[rng.integers(len(g),size=len(g))] for g in classes])
        for key,panel in panels.items():
            values=[metric_fn(y[ids],np.asarray(p,dtype=np.float64)[ids]) for p in panel]
            draws[key][b]=[np.mean([v[m] for v in values],dtype=np.float64) for m in MEASURES]
    for a,b in itertools.combinations(panels,2): draws[f'{a}-{b}']=draws[a]-draws[b]
    summaries={key:{m:dict(low=float(np.percentile(values[:,i],2.5,method='linear')),
                            high=float(np.percentile(values[:,i],97.5,method='linear')))
                      for i,m in enumerate(MEASURES)} for key,values in draws.items()}
    return summaries,draws


def jackknife(pairs, seeds, column):
    seeds=list(seeds)
    if len(set(seeds))!=len(seeds) or len(seeds)<1: raise ValueError('Distinct seed units required')
    nominal=len(seeds)*(len(seeds)-1)//2
    values=pairs[column].dropna().to_numpy(dtype=float)
    if not np.isfinite(values).all(): raise ValueError('Invalid stability metric')
    leave=[]; counts=[]
    for seed in seeds:
        v=pairs.loc[(pairs.run_a!=seed)&(pairs.run_b!=seed),column].dropna().to_numpy(dtype=float)
        counts.append(len(v)); leave.append(float(v.mean()) if len(v) else None)
    valid=all(v is not None for v in leave) and len(seeds)>=3
    se=float(np.sqrt((len(seeds)-1)/len(seeds)*np.sum((np.array(leave)-np.mean(leave))**2))) if valid else None
    return dict(mean=float(values.mean()) if len(values) else None,valid_pairs=len(values),
        na_pairs=nominal-len(values),nominal_pairs=nominal,leave_valid_pairs=counts,
        leave_means=leave,jackknife_se=se,
        se_na_reason=None if valid else 'undefined_leave_one_seed_mean',
        interpretation='exploratory conditional on fixed B/E; no stability confidence interval')
