"""Canonical 18-panel shared customer bootstrap with explicit weight contrasts."""
import hashlib
import numpy as np
from .evaluation_v06 import metrics
from .uncertainty import bootstrap_metrics


def bootstrap_panels(y,panels,n=1000,*,metric_fn=metrics):
    ordered=dict(sorted(panels.items()))
    for key in ordered:
        parts=key.split('/')
        if len(parts)!=3 or parts[0] not in ('uniform','balanced') or parts[1] not in ('lr','tree','xgb') or parts[2] not in ('raw','platt','isotonic'):
            raise ValueError('Explicit v0.6 branch/model/variant panel required')
    summaries,draws=bootstrap_metrics(y,ordered,n=n,seed=271835,metric_fn=metric_fn)
    # canonical alphabetical order puts balanced before uniform, so matching
    # cross-weight contrasts are balanced - uniform independent of dict order.
    keys=[f'balanced/{m}/{v}-uniform/{m}/{v}' for m in ('lr','tree','xgb')
          for v in ('raw','platt','isotonic') if f'balanced/{m}/{v}' in panels and f'uniform/{m}/{v}' in panels]
    rng=np.random.default_rng(271835);classes=[np.flatnonzero(np.asarray(y)==c) for c in (0,1)]
    digest=hashlib.sha256()
    for _ in range(n):
        ids=np.concatenate([g[rng.integers(len(g),size=len(g))] for g in classes])
        digest.update(np.asarray(ids,dtype='<i8').tobytes())
    return summaries,draws,dict(panel_order=list(ordered),cross_weight_sign='balanced - uniform',
        cross_weight_keys=keys,customer_draws_sha256=digest.hexdigest(),
        customer_draw_hash_encoding='concatenated ordered positions per draw, <i8 C-order')
