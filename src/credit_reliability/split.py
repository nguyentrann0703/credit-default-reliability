"""Fixed stratified customer roles, shared by every model and resample."""
from sklearn.model_selection import train_test_split
from .data import TARGET, validate
import hashlib
import numpy as np
import pandas as pd


def partition(frame, seed):
    validate(frame)
    development, test = train_test_split(frame, test_size=.2, stratify=frame[TARGET], random_state=seed)
    train, held = train_test_split(development, test_size=.25, stratify=development[TARGET], random_state=seed+1)
    calibration, dev_eval = train_test_split(held, test_size=.5, stratify=held[TARGET], random_state=seed+2)
    return dict(train=train.copy(), calibration=calibration.copy(), dev_eval=dev_eval.copy(), test=test.copy())


def subset(frame, n, seed):
    if n >= len(frame):
        return frame.copy()
    chosen, _ = train_test_split(frame, train_size=n, stratify=frame[TARGET], random_state=seed)
    return chosen.copy()


def id_hash(ids):
    return hashlib.sha256(np.asarray(ids,dtype='<i8').tobytes(order='C')).hexdigest()


def nested(frame, small_n, n, first_seed, extra_seed):
    first = subset(frame,small_n,first_seed)
    extra = subset(frame.loc[~frame.ID.isin(first.ID)],n-small_n,extra_seed)
    return pd.concat([first,extra])


def research_panels(frame, spec):
    roles = partition(frame,spec['split_seed'])
    if {k:len(v) for k,v in roles.items()} != spec['role_sizes']:
        raise ValueError('Official role sizes required')
    panels = {}
    for key in ('B','E'):
        s = spec['ordered_ids'][key]
        panel = nested(roles[s['source']],s['small_n'],s['n'],s['first_seed'],s['extra_seed'])
        if len(panel)!=s['n'] or id_hash(panel.ID)!=s['sha256']:
            raise ValueError(f'{key} ordered IDs checksum mismatch')
        panels[key] = panel.copy()
    pool = roles['train'].loc[~roles['train'].ID.isin(panels['B'].ID)].copy().reset_index(drop=True)
    if len(pool)!=spec['train_pool_n'] or set(pool.ID)&set(panels['B'].ID):
        raise ValueError('Training pool contract failed')
    return roles,pool,panels['B'],panels['E']


def bootstrap(pool, seed):
    if isinstance(seed,bool) or not isinstance(seed,(int,np.integer)):
        raise ValueError('Integer resample seed required')
    rng = np.random.default_rng(seed)
    return pd.concat([g.iloc[rng.integers(len(g),size=len(g))]
                      for _,g in pool.groupby(TARGET,sort=True)]).copy()
