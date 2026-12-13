"""Bounded v0.4 diagnostic. Run only with explicit authorization for 30 fits."""
import argparse
import hashlib
import importlib.metadata
import json
import platform
import resource
import subprocess
import sys
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def idhash(ids):
    return hashlib.sha256(np.asarray(ids,dtype='<i8').tobytes()).hexdigest()

def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)): return [clean(v) for v in x]
    if isinstance(x,(float,np.floating)) and np.isnan(x): return 'nan'
    if isinstance(x,np.generic): return x.item()
    return x

def save(path,obj):
    Path(path).write_text(json.dumps(clean(obj),ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def groups(frame,features):
    tuples = [tuple(v) for v in frame[features].to_numpy()]
    codes, unique = pd.factorize(pd.Series(tuples),sort=False)
    hashes = [idhash(t) for t in unique]
    assert len(set(hashes))==len(unique)
    return codes,hashes

def checked_probability(p,n):
    p=np.asarray(p,dtype=np.float64)
    if p.shape!=(n,) or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Class1 probability must be finite, aligned and in [0,1]')
    return p

def scientific_artifact_names():
    """Explicit measured outputs; exclude OS files, scripts and operational logs."""
    return ['config.json','roles-private.json','pool-private.csv',
        'assignments-private.csv','predictions-private.csv','fold-audit.csv',
        'fold-metrics.csv','fold-summary.csv','aggregate-oof.csv','deltas.csv',
        'timings.json',*[f'preprocess-{mode}-{model}-{fold}.json'
            for mode in ['row','group'] for model in ['lr','tree','xgb'] for fold in range(5)]]

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--repo',type=Path,required=True)
    a.add_argument('--raw',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True)
    args=a.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    assert not (args.out/'fit-log.jsonl').exists(), 'Refuse accidental repeat fits'
    sys.path.insert(0,str(args.repo/'src'))
    from credit_reliability.data import load, FEATURES, TARGET
    from credit_reliability.split import partition, subset
    from credit_reliability.models import make_models
    from credit_reliability.preprocessing import NUMERIC, CATEGORICAL
    from credit_reliability.evaluation import metrics
    from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
    from threadpoolctl import threadpool_limits, threadpool_info
    start=time.perf_counter()
    config=json.loads((args.repo/'configs/experiment.json').read_text())
    spec=config['duplicate_profile_diagnostic']
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=args.repo,text=True).strip()
    assert head=='6717e76157cba08014c8f0b5d4723f5e9f1b01ee'
    assert subprocess.check_output(['git','status','--porcelain'],cwd=args.repo,text=True)==''
    frame=load(args.raw)
    roles=partition(frame,271828)
    small=subset(roles['train'],32,271833)
    extra=subset(roles['train'].loc[~roles['train'].ID.isin(small.ID)],96,271933)
    B=pd.concat([small,extra])
    assert idhash(B.ID)==config['ordered_ids']['B']['sha256']
    pool=roles['train'].loc[~roles['train'].ID.isin(B.ID)].copy().reset_index(drop=True)
    assert len(pool)==17872
    excluded=set(B.ID)
    for role in ['calibration','dev_eval','test']: excluded.update(roles[role].ID)
    assert not (set(pool.ID)&excluded)
    codes,hashes=groups(pool,FEATURES)
    changed=pool.copy()
    changed['ID']+=100000
    changed[TARGET]=1-changed[TARGET]
    c,h=groups(changed,FEATURES)
    assert np.array_equal(c,codes) and h==hashes
    mapping=pool[['ID',TARGET,*FEATURES]].copy()
    mapping['group_code']=codes
    mapping['group_hash']=[hashes[c] for c in codes]
    mapping.to_csv(args.out/'pool-private.csv',index=False)
    save(args.out/'roles-private.json',{**{k:v.ID.tolist() for k,v in roles.items()},'B':B.ID.tolist()})
    fold_rows=[]; assignments=[]; split_cache={}
    for mode,splitter in [('row',StratifiedKFold(5,shuffle=True,random_state=57721)),('group',StratifiedGroupKFold(5,shuffle=True,random_state=57721))]:
        split_cache[mode]=list(splitter.split(pool[FEATURES],pool[TARGET],groups=codes)) if mode=='group' else list(splitter.split(pool[FEATURES],pool[TARGET]))
        seen=[]
        for fold,(tr,va) in enumerate(split_cache[mode]):
            assert not set(tr)&set(va)
            seen.extend(va)
            shared=np.intersect1d(codes[tr],codes[va])
            if mode=='group': assert len(shared)==0
            fold_rows.append(dict(mode=mode,fold=fold,train_n=len(tr),validation_n=len(va),train_positive=int(pool.iloc[tr][TARGET].sum()),validation_positive=int(pool.iloc[va][TARGET].sum()),train_groups=len(set(codes[tr])),validation_groups=len(set(codes[va])),shared_groups=len(shared),affected_train_rows=int(np.isin(codes[tr],shared).sum()),affected_validation_rows=int(np.isin(codes[va],shared).sum()),train_id_sha256=idhash(pool.iloc[tr].ID),validation_id_sha256=idhash(pool.iloc[va].ID)))
            assignments.extend(dict(mode=mode,fold=fold,pool_index=int(i),row_id=int(pool.iloc[i].ID),group_code=int(codes[i]),group_hash=hashes[codes[i]]) for i in va)
        assert sorted(seen)==list(range(len(pool)))
    pd.DataFrame(assignments).to_csv(args.out/'assignments-private.csv',index=False)
    pd.DataFrame(fold_rows).to_csv(args.out/'fold-audit.csv',index=False)
    size=pd.Series(codes).value_counts()
    mixed=pool.assign(group_code=codes).groupby('group_code')[TARGET].nunique()
    provenance=dict(run_id='group-diagnostic-20261214',start_utc=datetime.now(timezone.utc).isoformat(),source_head=head,source_dirty=False,raw_sha256=digest(args.raw),B_sha256=idhash(B.ID),pool_sha256=idhash(pool.ID),pool_n=len(pool),groups=len(hashes),duplicate_groups=int((size>1).sum()),duplicate_rows=int(size[size>1].sum()),mixed_label_groups=int((mixed>1).sum()),runner_sha256=digest(__file__),config_sha256=digest(args.repo/'configs/experiment.json'),source_hashes={str(p.relative_to(args.repo)):digest(p) for p in sorted((args.repo/'src').rglob('*.py'))},versions={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','xgboost','threadpoolctl','xlrd','psutil']},python=sys.version,platform=platform.platform(),machine=platform.machine(),thread_limit=4,fit_budget=30,calibrator_fits=0,shap_fits=0,actual_params={},spec=spec)
    save(args.out/'config.json',provenance)
    scores=[]; preds=[]; logs=[]
    with threadpool_limits(limits=4):
        provenance['threadpools']=threadpool_info()
        assert all(t['num_threads']<=4 for t in provenance['threadpools'])
        for mode in ['row','group']:
            for model in ['lr','tree','xgb']:
                for fold,(tr,va) in enumerate(split_cache[mode]):
                    pipe=make_models(31415,4)[model]
                    params=dict(spec['estimator_params_benchmark'][model])
                    if model=='xgb': params['missing']=np.nan
                    pipe.named_steps['model'].set_params(**params)
                    actual=clean(pipe.named_steps['model'].get_params())
                    assert actual==spec['estimator_params_benchmark'][model]
                    provenance['actual_params'][model]=actual
                    train=pool.iloc[tr]; valid=pool.iloc[va]
                    entry=dict(mode=mode,model=model,fold=fold,attempt=1,status='started',start_utc=datetime.now(timezone.utc).isoformat())
                    with (args.out/'fit-log.jsonl').open('a') as f: f.write(json.dumps(entry)+'\n')
                    t=time.perf_counter()
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter('always')
                        pipe.fit(train[FEATURES],train[TARGET])
                        classes=pipe.named_steps['model'].classes_
                        assert list(classes)==[0,1]
                        p=checked_probability(pipe.predict_proba(valid[FEATURES])[:,list(classes).index(1)],len(va))
                    elapsed=time.perf_counter()-t
                    pre=pipe.named_steps['preprocess']
                    scale=pre.named_transformers_['numeric'].named_steps['scale']
                    np.testing.assert_allclose(scale.mean_,train[NUMERIC].mean().to_numpy(),atol=1e-9,rtol=1e-13)
                    cats=pre.named_transformers_['category'].categories_
                    for col,values in zip(CATEGORICAL,cats): np.testing.assert_array_equal(values,np.sort(train[col].unique()))
                    save(args.out/f'preprocess-{mode}-{model}-{fold}.json',dict(n_samples_seen=int(scale.n_samples_seen_),numeric_columns=NUMERIC,mean=scale.mean_,variance=scale.var_,categories=dict(zip(CATEGORICAL,cats)),train_id_sha256=idhash(train.ID)))
                    scores.append(dict(mode=mode,model=model,fold=fold,**metrics(valid[TARGET].to_numpy(),p)))
                    preds.extend(dict(mode=mode,model=model,fold=fold,row_id=int(i),y=int(y),p_default=float(prob)) for i,y,prob in zip(valid.ID,valid[TARGET],p))
                    entry.update(status='completed',elapsed_seconds=elapsed,probability_dtype=str(p.dtype),classes=classes.tolist(),warnings=[dict(category=w.category.__name__,message=str(w.message)) for w in caught])
                    logs.append(entry)
                    with (args.out/'fit-log.jsonl').open('a') as f: f.write(json.dumps(entry)+'\n')
                    print(f'{len(logs)}/30 {mode} {model} fold{fold} {elapsed:.3f}s warnings={len(caught)}',flush=True)
    assert len(logs)==30
    prediction=pd.DataFrame(preds)
    assert not prediction.duplicated(['mode','model','row_id']).any()
    for _,g in prediction.groupby(['mode','model']): assert set(g.row_id)==set(pool.ID) and len(g)==17872
    prediction.to_csv(args.out/'predictions-private.csv',index=False,float_format='%.17g')
    pd.DataFrame(scores).to_csv(args.out/'fold-metrics.csv',index=False,float_format='%.17g')
    measures=['roc_auc','average_precision','brier','ece']
    summaries=[]; oof=[]
    for (mode,model),g in pd.DataFrame(scores).groupby(['mode','model'],sort=False):
        summaries.append(dict(mode=mode,model=model,**{f'{m}_{s}':float(g[m].mean() if s=='mean' else g[m].std(ddof=1)) for m in measures for s in ['mean','sd']}))
    for (mode,model),g in prediction.groupby(['mode','model'],sort=False): oof.append(dict(mode=mode,model=model,**metrics(g.y.to_numpy(),g.p_default.to_numpy(dtype=np.float64))))
    pd.DataFrame(summaries).to_csv(args.out/'fold-summary.csv',index=False,float_format='%.17g')
    pd.DataFrame(oof).to_csv(args.out/'aggregate-oof.csv',index=False,float_format='%.17g')
    deltas=[]
    for model in ['lr','tree','xgb']:
        for kind,rows,suffix in [('mean_fold',summaries,'_mean'),('aggregate_oof',oof,'')]:
            r={x['mode']:x for x in rows if x['model']==model}
            deltas.append(dict(model=model,estimand=kind,**{m:r['group'][m+suffix]-r['row'][m+suffix] for m in measures}))
    pd.DataFrame(deltas).to_csv(args.out/'deltas.csv',index=False,float_format='%.17g')
    provenance.update(completed_fits=len(logs),failed_fits=0,retries=0,warnings=sum(len(l['warnings']) for l in logs),fit_predict_seconds=sum(l['elapsed_seconds'] for l in logs),runner_seconds=time.perf_counter()-start,max_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,finish_utc=datetime.now(timezone.utc).isoformat())
    save(args.out/'timings.json',logs)
    save(args.out/'config.json',provenance)
    save(args.out/'artifact-hashes.json',{name:digest(args.out/name) for name in sorted(scientific_artifact_names())})

if __name__=='__main__': main()
