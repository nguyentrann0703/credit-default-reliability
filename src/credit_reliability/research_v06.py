"""Authorized v0.6 dev only: zero-fit historical selection, paired independent weights."""
import argparse
import resource
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits,threadpool_info
from .artifacts import read_json,save_json,object_hash,provenance
from .config import ResearchConfig
from .data import FEATURES,TARGET,load,sha256,validate
from .evaluation import metrics,reliability
from .research import run_fit,stability_tables
from .schema import PREDICTION_COLUMNS,validate_predictions
from .selection_v06 import derive_selection,validate_selection
from .split import research_panels,bootstrap,id_hash
from .stability import importance_flags
from .uncertainty_v06 import bootstrap_panels

BRANCHES=('uniform','balanced')
FIT_FILES={'model.joblib','calibrators.joblib','arrays.npz','preprocessing.json'}


def run_files(output):
    return {str(p.relative_to(output)): p for p in output.rglob('*')
            if p.is_file() and p != output/'manifest.json'
            and not any(part.startswith('.') for part in p.relative_to(output).parts)}


def export_v06(*args):
    from .reporting import export_research
    return export_research(*args)


def check_complete(folder):
    path=folder/'complete.json'
    if not path.exists():
        if folder.exists() and any(folder.iterdir()):
            raise ValueError('Incomplete fit folder; preserve failure and use a new run after diagnosis')
        return
    r=read_json(path)
    if r.get('record_sha256')!=object_hash({k:v for k,v in r.items() if k!='record_sha256'}) or r.get('status')!='complete':
        raise ValueError('Fit record integrity mismatch')
    if set(r['artifacts'])!=FIT_FILES: raise ValueError('Incomplete fit artifact list')
    if {p.name for p in folder.iterdir() if not p.name.startswith('.')}!=FIT_FILES|{'complete.json'}:
        raise ValueError('Unexpected fit payload, temporary file or failure record')
    if any(not (folder/n).is_file() or sha256(folder/n)!=d for n,d in r['artifacts'].items()):
        raise ValueError('Fit artifact hash mismatch')


def run_dev(frame,config,selection,output,source_hash):
    # Validate authorization again at the public API, not only the CLI.
    config=ResearchConfig.from_dict(config.to_dict())
    if config.spec['protocol_version']!='0.6': raise ValueError('v0.6 config required')
    validate(frame)
    started=time.perf_counter();roles,pool,B,E=research_panels(frame,config.spec)
    compatibility=validate_selection(selection,config,pool,source_hash)
    output=Path(output)
    initial=dict(schema_version='3.0',mode='development_only',protocol_status='owner_methods_approved_not_locked',
        run_id=output.name,config=config.to_dict(),config_id=config.config_id,selection_id=selection['selection_id'],
        selection_sha256=object_hash(selection),source_sha256=source_hash,provenance=provenance(),test_scored=False,
        selection_source_compatibility=compatibility,B_sha256=id_hash(B.ID),E_sha256=id_hash(E.ID),
        pool_sha256=id_hash(pool.ID),pool_content_sha256=object_hash(pool.to_numpy().tolist()))
    if (output/'context.json').exists():
        old=read_json(output/'context.json')
        for k in ('config_id','selection_sha256','source_sha256','B_sha256','E_sha256','pool_sha256','pool_content_sha256'):
            if old[k]!=initial[k]: raise ValueError('Dev resume context mismatch')
        if any(old['provenance'][k]!=initial['provenance'][k] for k in ('code_sha256','versions','python')):
            raise ValueError('Dev resume source/environment mismatch')
        initial=old
    elif output.exists() and any(output.iterdir()): raise ValueError('Nonempty output without context')
    # Preflight every existing fit before any fit can start.
    for seed in config.seeds:
        for model in ('lr','tree','xgb'):
            for branch in BRANCHES: check_complete(output/'fits'/f's{seed}-{model}-{branch}')
    if (output/'manifest.json').exists():
        previous=read_json(output/'manifest.json')
        if previous.get('manifest_sha256')!=object_hash({k:v for k,v in previous.items() if k!='manifest_sha256'}):
            raise ValueError('Manifest integrity mismatch')
        files=run_files(output)
        if set(files)!=set(previous['artifact_sha256']): raise ValueError('Unexpected run artifact set')
        for name,digest in previous['artifact_sha256'].items():
            if sha256(files[name])!=digest: raise ValueError('Run artifact hash mismatch')
        return previous
    output.mkdir(parents=True,exist_ok=True);save_json(output/'context.json',initial)
    save_json(output/'selection.json',selection)
    save_json(output/'ordered-ids-private.json',dict(**{k:v.ID.tolist() for k,v in roles.items()},B=B.ID.tolist(),E=E.ID.tolist(),train_pool=pool.ID.tolist()))
    memberships=[];records=[];predictions=[];scores=[];bins=[];importance=[];shap_rows=[]
    with threadpool_limits(limits=config.threads):
        pools=threadpool_info()
        for seed in config.seeds:
            train=bootstrap(pool,seed)
            memberships.extend(dict(seed=seed,draw_index=i,row_id=int(v)) for i,v in enumerate(train.ID))
            for model in ('lr','tree','xgb'):
                for branch in BRANCHES:
                    candidate=selection['branches'][branch][model]
                    folder=output/'fits'/f's{seed}-{model}-{branch}'
                    was_complete=(folder/'complete.json').exists()
                    record=run_fit(train,roles['calibration'],roles['dev_eval'],B,E,candidate,config,folder,seed,
                        do_shap=branch=='uniform',permutations=config.spec['shap']['permutations'])
                    # Integrity protects resume metadata, not only payload files.
                    if 'record_sha256' not in record:
                        counts=train[TARGET].value_counts()
                        w=np.array([len(train)/(2*counts[v]) if branch=='balanced' else 1. for v in train[TARGET]],dtype='<f8')
                        import hashlib
                        record.update(weight_sha256=hashlib.sha256(w.tobytes()).hexdigest(),weight_sum=float(w.sum()),
                            class_counts={str(k):int(v) for k,v in counts.items()},calibration_weight='uniform')
                        record['record_sha256']=object_hash(record);save_json(folder/'complete.json',record)
                    records.append(dict(record,model=model,branch=branch,role='primary' if branch=='uniform' else 'supplemental',
                        reused=was_complete,path=str(folder.relative_to(output))))
                    arrays=np.load(folder/'arrays.npz',allow_pickle=False)
                    context=dict(run_id=f'{output.name}-s{seed}',model=model,seed=seed,branch=branch)
                    for variant in ('raw','platt','isotonic'):
                        p=arrays[variant]
                        predictions.extend(dict(**context,variant=variant,row_id=int(i),partition='dev_eval',class_id=1,y_true=int(y),p_default=float(prob))
                            for i,y,prob in zip(arrays['dev_ids'],arrays['y'],p))
                        scores.append(dict(**context,variant=variant,partition='dev_eval',n=len(p),**metrics(arrays['y'],p)))
                        bins.extend(dict(**context,variant=variant,**row) for row in reliability(arrays['y'],p))
                    if branch=='uniform':
                        phi=arrays['phi'];imp=np.mean(np.abs(phi),axis=0);flags=importance_flags(dict(zip(FEATURES,imp)))
                        for j,feature in enumerate(FEATURES):
                            importance.append(dict(**context,feature=feature,mean_abs_shap=float(imp[j]),rank=float(rankdata(-imp,method='average')[j]),**flags))
                            shap_rows.extend(dict(**context,row_id=int(i),feature=feature,phi=float(phi[k,j]),base_value=float(arrays['base'][k]),
                                residual=float(arrays['residuals'][k]),variant='raw',class_id=1,output_space='probability') for k,i in enumerate(arrays['reference_ids']))
    prediction=pd.DataFrame(predictions);truth=dict(zip(roles['dev_eval'].ID,roles['dev_eval'][TARGET]))
    for _,g in prediction.groupby('branch'): validate_predictions(g[PREDICTION_COLUMNS],truth)
    pairs,summary=stability_tables(pd.DataFrame(importance))
    tables=dict(predictions=prediction,metrics=pd.DataFrame(scores),reliability=pd.DataFrame(bins),importance=pd.DataFrame(importance),
        shap_values=pd.DataFrame(shap_rows),stability=pairs,stability_summary=summary,draws=pd.DataFrame(memberships))
    for name,table in tables.items(): table.to_csv(output/f'{name}.csv',index=False,float_format='%.17g')
    save_json(output/'fit-records.json',records)
    panels={}
    for key,g in prediction.groupby(['branch','model','variant'],sort=True):
        panels['/'.join(key)]=np.stack([g[g.seed.eq(seed)].set_index('row_id').loc[roles['dev_eval'].ID,'p_default'].to_numpy(dtype=np.float64) for seed in config.seeds])
    print('DEV v0.6 shared 18-panel bootstrap1000 started',flush=True)
    uncertainty,draws,meta=bootstrap_panels(roles['dev_eval'][TARGET].to_numpy(),panels,n=config.bootstrap_n)
    save_json(output/'conditional-dev-bootstrap.json',dict(label='development only; conditional on fixed fitted models; not final test CI',
        n=config.bootstrap_n,seed=271835,seed_units=list(config.seeds),percentile_method='linear',intervals=uncertainty,**meta))
    with (output/'bootstrap-statistics.npz').open('wb') as handle: np.savez_compressed(handle,**draws)
    export_v06(output,tables,config)
    artifacts={name:sha256(p) for name,p in sorted(run_files(output).items())}
    new_records=[r for r in records if not r['reused']]
    manifest=dict(initial,status='complete',partition_counts={k:len(v) for k,v in roles.items()},train_pool_n=len(pool),
        seed_count=len(config.seeds),seeds=list(config.seeds),primary_base_fits=6,supplemental_base_fits=6,
        base_fit_attempts=sum(len(r['attempts']) for r in records),calibrator_fits=24,shap_runs=6,
        new_base_fits=len(new_records),reused_base_fits=len(records)-len(new_records),
        new_base_fit_attempts=sum(len(r['attempts']) for r in new_records),
        new_calibrator_fits=2*len(new_records),new_shap_runs=sum(r['do_shap'] for r in new_records),
        post_cv_debug_refits=0,new_cv_fits=0,test_predict_calls=0,threadpools=pools,
        max_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        elapsed_seconds=time.perf_counter()-started,artifact_sha256=artifacts)
    manifest['manifest_sha256']=object_hash(manifest);save_json(output/'manifest.json',manifest)
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['select','dev'])
    for name in ('config','data','output'): parser.add_argument('--'+name,required=True)
    parser.add_argument('--cv');parser.add_argument('--selection')
    args=parser.parse_args();cfg=ResearchConfig.read(args.config)
    if cfg.spec['protocol_version']!='0.6': parser.error('v0.6 only')
    source=sha256(args.data)
    if source!='30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933': parser.error('official raw checksum required')
    frame=load(args.data)
    if args.stage=='select':
        if not args.cv: parser.error('select requires --cv; never fits')
        result=derive_selection(args.cv,cfg,research_panels(frame,cfg.spec)[1],source)
        if Path(args.output).exists(): parser.error('selection output must be new')
        Path(args.output).parent.mkdir(parents=True,exist_ok=True);save_json(args.output,result)
    else:
        if not args.selection: parser.error('dev requires --selection; never retunes')
        result=run_dev(frame,cfg,read_json(args.selection),args.output,source)
    print({k:result[k] for k in ('status','test_scored')},flush=True)


if __name__=='__main__': main()
