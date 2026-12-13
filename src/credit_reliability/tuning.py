"""K04 train-only grid, atomic per-fold checkpoints, exact deterministic selection."""
import itertools
import time
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits
from .artifacts import save_json, read_json, object_hash, provenance
from .calibration import p_default
from .data import FEATURES, TARGET
from .evaluation import metrics
from .models import make_candidate, fit_candidate
from .preprocessing import unknown_diagnostics
from .split import id_hash


def candidates(spec):
    result=[]
    for model in ('lr','tree','xgb'):
        grid=spec['tuning'][model]
        index=0
        for values in itertools.product(*grid.values()):
            for pay in spec['preprocessing']['pay_order']:
                for weight in spec['weights']['order']:
                    c=dict(model=model,params=dict(zip(grid,values)),pay=pay,weight=weight,index=index)
                    c['candidate_id']=object_hash(c)
                    result.append(c); index+=1
    return result


def simplicity(c):
    p=c['params']
    if c['model']=='lr': return (p['C'],)
    if c['model']=='tree': return (p['max_depth'],-p['min_samples_leaf'])
    return (p['n_estimators'],p['max_depth'],p['learning_rate'])


def select(rows):
    if not rows or len({r['model'] for r in rows})!=1:
        raise ValueError('Select exactly one family at a time')
    if any(not np.isfinite(r[k]) for r in rows for k in ('roc_auc','average_precision')):
        raise ValueError('Invalid candidate score')
    best=max(r['roc_auc'] for r in rows)
    eligible=[r for r in rows if best-r['roc_auc']<=1e-4+1e-15]
    return min(eligible,key=lambda r:(-r['average_precision'],*simplicity(r),
        ['numeric','onehot','hybrid'].index(r['pay']),['uniform','balanced'].index(r['weight']),r['index']))


def fit_resolved(train, candidate, seed, threads):
    """Fresh fit per attempt. Only LR iteration cap changes after convergence warnings."""
    attempts=[]
    last_error=None
    for attempt in range(1,4):
        cap=1000*5**(attempt-1) if candidate['model']=='lr' else 1000
        model=make_candidate(candidate,seed,threads,max_iter=cap)
        start=time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                fit_candidate(model,train,candidate)
                error=None
            except Exception as exc:
                error=f'{type(exc).__name__}: {exc}'
        convergence=any(issubclass(w.category,ConvergenceWarning) for w in caught)
        attempts.append(dict(attempt=attempt,max_iter=cap,elapsed_seconds=time.perf_counter()-start,
            warnings=[dict(category=w.category.__name__,message=str(w.message)) for w in caught],
            error=error,convergence=convergence,
            retry_reason='increase LR iteration cap after convergence' if convergence else error))
        if error is None and not convergence:
            return model,attempts
        last_error=error or 'Unresolved convergence warning'
        if convergence and candidate['model']!='lr': break
    raise FitFailure(last_error,attempts)


class FitFailure(RuntimeError):
    def __init__(self,message,attempts):
        super().__init__(message)
        self.attempts=attempts


def run_cv(pool, config, output, source_hash, retry_failed=False):
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    context=dict(config_id=config.config_id,source_sha256=source_hash,pool_sha256=id_hash(pool.ID),
                 pool_content_sha256=object_hash(pool.to_numpy().tolist()),provenance=provenance())
    # HEAD/documentation may advance later; source bytes, lock and resolved config govern resume.
    identity={k:v for k,v in context.items() if k!='provenance'}
    identity['code_sha256']=context['provenance']['code_sha256']
    identity['versions']=context['provenance']['versions']
    context['cv_id']=object_hash(identity)
    context_path=output/'context.json'
    if context_path.exists():
        previous=read_json(context_path)
        if previous['cv_id']!=context['cv_id']: raise ValueError('Resume source/config/data mismatch')
        context=previous
    else: save_json(context_path,context)
    checkpoint=output/'folds'; checkpoint.mkdir(exist_ok=True)
    folds=list(StratifiedKFold(5,shuffle=True,random_state=57721).split(pool,pool[TARGET]))
    grid=candidates(config.spec)
    records=[]; summaries=[]
    with threadpool_limits(limits=config.threads):
        for candidate in grid:
            scores=[]
            for fold,(tr,va) in enumerate(folds):
                fit_id=object_hash(dict(cv_id=context['cv_id'],candidate_id=candidate['candidate_id'],fold=fold))
                path=checkpoint/f'{fit_id}.json'
                if path.exists():
                    record=read_json(path)
                    if record['fit_id']!=fit_id or record['candidate']!=candidate:
                        raise ValueError('Invalid CV checkpoint identity')
                    if record['status']!='complete' and not retry_failed:
                        raise ValueError(f'Failed checkpoint needs --retry-failed: {path}')
                    if record['status']=='complete' and record['record_sha256']!=object_hash({k:v for k,v in record.items() if k!='record_sha256'}):
                        raise ValueError('CV checkpoint integrity mismatch')
                if not path.exists() or record['status']!='complete':
                    if path.exists():
                        attempts=sorted(checkpoint.glob(f'{fit_id}.failed-*.json'))
                        path.replace(checkpoint/f'{fit_id}.failed-{len(attempts)+1}.json')
                    train,valid=pool.iloc[tr],pool.iloc[va]
                    start=time.perf_counter()
                    record=dict(fit_id=fit_id,cv_id=context['cv_id'],candidate=candidate,fold=fold,
                        train_n=len(tr),validation_n=len(va),train_id_sha256=id_hash(train.ID),
                        validation_id_sha256=id_hash(valid.ID))
                    try:
                        model,attempts=fit_resolved(train,candidate,config.spec['model_seed'],config.threads)
                        p=p_default(model,valid[FEATURES])
                        scale=model.named_steps['preprocess'].named_transformers_['numeric'].named_steps['scale']
                        record.update(status='complete',attempts=attempts,scores=metrics(valid[TARGET],p),
                            unknown=unknown_diagnostics(model.named_steps['preprocess'],valid),
                            preprocess_samples=int(scale.n_samples_seen_),
                            n_iter=getattr(model.named_steps['model'],'n_iter_',None),
                            elapsed_seconds=time.perf_counter()-start)
                    except Exception as exc:
                        record.update(status='failed',error=f'{type(exc).__name__}: {exc}',
                                      attempts=getattr(exc,'attempts',[]))
                        save_json(path,record)
                        raise
                    record['record_sha256']=object_hash(record)
                    save_json(path,record)
                    print(f"CV {len(records)+1}/570 {candidate['model']} {candidate['index']} fold{fold} {record['elapsed_seconds']:.2f}s",flush=True)
                if set(record['scores'])!={'roc_auc','average_precision','brier','ece'} or not all(
                    isinstance(v,(int,float)) and np.isfinite(v) for v in record['scores'].values()):
                    raise ValueError('Invalid checkpoint scores')
                scores.append(record['scores']); records.append(record)
            if len(scores)!=5: raise ValueError('Incomplete candidate')
            summaries.append(dict(candidate,**{k:float(np.mean([r[k] for r in scores])) for k in scores[0]}))
    winners={}; uniform={}
    for family in ('lr','tree','xgb'):
        family_rows=[r for r in summaries if r['model']==family]
        winners[family]=select(family_rows)
        uniform[family]=select([r for r in family_rows if r['weight']=='uniform'])
    result=dict(cv_id=context['cv_id'],cv_fits=len(records),status='complete',test_scored=False,
                winners=winners,uniform=uniform,context=context)
    save_json(output/'selection.json',result)
    save_json(output/'candidates.json',summaries)
    pd.DataFrame([dict(model=r['candidate']['model'],candidate_index=r['candidate']['index'],
        fold=r['fold'],fit_id=r['fit_id'],**r['scores'],elapsed_seconds=r['elapsed_seconds'],
        attempts=len(r['attempts']),warnings=sum(len(a['warnings']) for a in r['attempts'])) for r in records]).to_csv(output/'scores.csv',index=False,float_format='%.17g')
    return result
