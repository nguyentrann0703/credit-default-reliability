"""v0.4 train-only selection and full-size development integration; final test stays sealed."""
import argparse
import itertools
import time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits, threadpool_info
from .artifacts import read_json, save_json, object_hash, provenance
from .calibration import fit_calibrators, p_default
from .config import ResearchConfig
from .data import FEATURES, TARGET, load, sha256
from .evaluation import metrics, reliability
from .explainability import explain
from .preprocessing import unknown_diagnostics
from .schema import PREDICTION_COLUMNS, validate_predictions
from .split import research_panels, bootstrap, id_hash
from .stability import compare, importance_flags
from .tuning import candidates, fit_resolved, run_cv
from .uncertainty import bootstrap_metrics, jackknife, MEASURES

STABILITY_MEASURES=['spearman','jaccard_5','jaccard_10','jaccard_positive_5','jaccard_positive_10']


def estimator_config(model):
    # Only XGBoost's documented missing sentinel is encoded as a string.
    params=model.named_steps['model'].get_params().copy()
    if 'missing' in params and isinstance(params['missing'],float) and np.isnan(params['missing']):
        params['missing']='nan'
    return params


def run_fit(train,cal,dev,B,E,candidate,config,output,seed,do_shap=True,permutations=10):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    sets=[set(x.ID) for x in (train,cal,dev,B)]
    if any(sets[i]&sets[j] for i in range(4) for j in range(i+1,4)) or not set(E.ID)<=sets[2]:
        raise ValueError('Training/calibration/dev/background roles must be disjoint; E subset dev')
    identity=dict(candidate=candidate,config_id=config.config_id,seed=seed,
        train_hash=id_hash(train.ID),calibration_hash=id_hash(cal.ID),dev_hash=id_hash(dev.ID),
        B_hash=id_hash(B.ID),E_hash=id_hash(E.ID),do_shap=do_shap,permutations=permutations,
        data_content_hash=object_hash([x.to_numpy().tolist() for x in (train,cal,dev,B,E)]),
        code_sha256=provenance()['code_sha256'])
    fit_id=object_hash(identity)
    if (output/'complete.json').exists():
        record=read_json(output/'complete.json')
        if record['fit_id']!=fit_id: raise ValueError('Fit resume identity mismatch')
        for name,digest in record['artifacts'].items():
            if sha256(output/name)!=digest: raise ValueError('Fit artifact hash mismatch')
        return record
    start=time.perf_counter()
    attempts=[];completed_base=0;completed_calibrators=0;shap_attempts=0;stage='base_fit'
    try:
        model,attempts=fit_resolved(train,candidate,config.spec['model_seed'],config.threads)
        completed_base=1;stage='calibration'
        fitted=time.perf_counter()
        variants=fit_calibrators(model,cal[FEATURES],cal[TARGET])
        completed_calibrators=2;stage='prediction_serialization_reload'
        calibrated=time.perf_counter()
        probabilities={name:predict(dev[FEATURES]) for name,predict in variants.items()}
        model_path=output/'model.joblib'
        joblib.dump(model,output/'model.tmp.joblib');(output/'model.tmp.joblib').replace(model_path)
        joblib.dump(variants,output/'calibrators.tmp.joblib')
        (output/'calibrators.tmp.joblib').replace(output/'calibrators.joblib')
        loaded_model=joblib.load(model_path)
        loaded=joblib.load(output/'calibrators.joblib')
        reload_error=float(np.max(np.abs(p_default(model,dev[FEATURES])-p_default(loaded_model,dev[FEATURES]))))
        for name,p in probabilities.items():
            error=float(np.max(np.abs(p-loaded[name](dev[FEATURES]))))
            reload_error=max(reload_error,error)
            np.testing.assert_allclose(p,loaded[name](dev[FEATURES]),rtol=0,atol=1e-12)
        if reload_error>1e-12: raise ValueError('Reload equivalence failed')
        shap_start=time.perf_counter()
        if do_shap:
            stage='shap';shap_attempts=1
            phi,base,residual=explain(variants['raw'],B,E,config.spec['explainer_seed'],permutations)
            reference_probability=p_default(model,E[FEATURES])
            residuals=base+phi.sum(axis=1)-reference_probability
            if not np.isfinite(base).all() or base.shape!=(len(E),) or not np.isfinite(residuals).all():
                raise ValueError('SHAP base/residual contract failed')
        else:
            phi=np.empty((0,len(FEATURES)));base=np.empty(0);residuals=np.empty(0);reference_probability=np.empty(0);residual=None
        stage='artifact_write'
        arrays=dict(dev_ids=dev.ID.to_numpy(dtype=np.int64),y=dev[TARGET].to_numpy(dtype=np.int64),
            **probabilities,reference_ids=E.ID.to_numpy(dtype=np.int64),reference_X=E[FEATURES].to_numpy(),
            feature_names=np.array(FEATURES),phi=phi,base=base,residuals=residuals,reference_probability=reference_probability)
        with (output/'arrays.tmp.npz').open('wb') as handle: np.savez_compressed(handle,**arrays)
        (output/'arrays.tmp.npz').replace(output/'arrays.npz')
        pre=model.named_steps['preprocess']
        scale=pre.named_transformers_['numeric'].named_steps['scale']
        save_json(output/'preprocessing.json',dict(transformed_features=pre.get_feature_names_out().tolist(),
            numeric_mean=scale.mean_,numeric_var=scale.var_,n_samples_seen=int(scale.n_samples_seen_),
            category_columns=next(cols for name,_,cols in pre.transformers_ if name=='category'),
            categories=pre.named_transformers_['category'].categories_,
            unknown={role:unknown_diagnostics(pre,part) for role,part in dict(B=B,E=E,calibration=cal,dev_eval=dev).items()}))
        record=dict(identity,fit_id=fit_id,status='complete',test_scored=False,
            base_fits=1,calibrator_fits=2,attempts=attempts,parameters=estimator_config(model),
            prediction_dtype='float64',reload_max_error=reload_error,shap_max_residual=residual,
            shap_seconds=time.perf_counter()-shap_start,fit_seconds=fitted-start,
            calibration_seconds=calibrated-fitted,elapsed_seconds=time.perf_counter()-start,
            train_n=len(train),train_unique_ids=int(train.ID.nunique()),calibration_n=len(cal),dev_n=len(dev),
            artifacts={p.name:sha256(p) for p in [model_path,output/'calibrators.joblib',output/'arrays.npz',output/'preprocessing.json']})
        save_json(output/'complete.json',record)
        print(f"DEV {candidate['model']} seed{seed} {candidate['weight']} SHAP={do_shap} {record['elapsed_seconds']:.2f}s",flush=True)
        return record
    except Exception as exc:
        save_json(output/'failure.json',dict(fit_id=fit_id,status='failed',error=f'{type(exc).__name__}: {exc}',
            attempts=getattr(exc,'attempts',attempts),completed_base_fits=completed_base,
            completed_calibrator_fits=completed_calibrators,shap_attempts=shap_attempts,
            stage=stage,test_scored=False,calibrator_completion_unknown=stage=='calibration'))
        raise


def stability_tables(importance):
    pair_rows=[];summaries=[]
    for model,rows in importance.groupby('model',sort=False):
        runs={int(seed):dict(zip(g.feature,g.mean_abs_shap)) for seed,g in rows.groupby('seed',sort=True)}
        template=dict(model=model,run_a=0,run_b=1,**compare(next(iter(runs.values())),next(iter(runs.values()))))
        pairs=pd.DataFrame([dict(model=model,run_a=a,run_b=b,**compare(runs[a],runs[b]))
                            for a,b in itertools.combinations(runs,2)],columns=list(template))
        pair_rows.append(pairs)
        for measure in STABILITY_MEASURES:
            summary=jackknife(pairs,list(runs),measure)
            summaries.append(dict(model=model,measure=measure,seed_count=len(runs),**summary))
    return pd.concat(pair_rows,ignore_index=True),pd.DataFrame(summaries)


def check_selection(selection,config,pool,source_hash):
    if selection['status']!='complete' or selection['cv_fits']!=570 or selection['test_scored'] is not False:
        raise ValueError('Complete CV570 selection required')
    context=selection['context']
    if context['config_id']!=config.config_id or context['source_sha256']!=source_hash or context['pool_sha256']!=id_hash(pool.ID):
        raise ValueError('Selection config/data mismatch')
    old_source=context['provenance']['source_files']
    current=provenance()
    new_source=current['source_files']
    if set(old_source)!=set(new_source) or context['provenance']['versions']!=current['versions']:
        raise ValueError('Selection source/environment structure differs')
    # These modules orchestrate dev/export/legacy pilot; tuning.py imports none.
    # All fit/scoring/split/config/serialization dependencies must remain byte-identical.
    non_cv_modules={'src/credit_reliability/research.py','src/credit_reliability/reporting.py',
                    'src/credit_reliability/pipeline.py'}
    deltas={name:dict(cv_sha256=old_source[name],dev_sha256=new_source[name])
            for name in old_source if old_source[name]!=new_source[name]}
    if set(deltas)-non_cv_modules:
        raise ValueError('Selection fit dependency changed; do not retune silently')
    allowed={c['candidate_id']:c for c in candidates(config.spec)}
    for branch in ('winners','uniform'):
        if set(selection[branch])!={'lr','tree','xgb'}: raise ValueError('Missing family winner')
        for model,c in selection[branch].items():
            original=allowed.get(c['candidate_id'])
            if original is None or any(c[k]!=v for k,v in original.items()) or c['model']!=model:
                raise ValueError('Selection is outside fixed CV candidates')
            if branch=='uniform' and c['weight']!='uniform': raise ValueError('Supplement must be uniform')
    return deltas


def run_dev(frame,config,selection,output,source_hash):
    started=time.perf_counter()
    roles,pool,B,E=research_panels(frame,config.spec)
    source_compatibility=check_selection(selection,config,pool,source_hash)
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    initial=dict(schema_version='2.0',mode='development_only',protocol_status='owner_methods_approved_not_locked',
        run_id=output.name,config=config.to_dict(),config_id=config.config_id,selection_sha256=object_hash(selection),
        source_sha256=source_hash,provenance=provenance(),test_scored=False,
        selection_source_compatibility=source_compatibility,
        B_sha256=id_hash(B.ID),E_sha256=id_hash(E.ID),pool_sha256=id_hash(pool.ID))
    if (output/'context.json').exists():
        old=read_json(output/'context.json')
        for key in ('config_id','selection_sha256','source_sha256','B_sha256','E_sha256','pool_sha256'):
            if old[key]!=initial[key]: raise ValueError('Dev resume context mismatch')
        if old['provenance']['code_sha256']!=initial['provenance']['code_sha256']: raise ValueError('Dev resume source mismatch')
        initial=old
    else: save_json(output/'context.json',initial)
    save_json(output/'selection.json',selection)
    save_json(output/'ordered-ids-private.json',dict(**{k:v.ID.tolist() for k,v in roles.items()},
        B=B.ID.tolist(),E=E.ID.tolist(),train_pool=pool.ID.tolist()))
    memberships=[];records=[];predictions=[];scores=[];bins=[];importance=[];shap_rows=[]
    cv_refits=[]
    with threadpool_limits(limits=config.threads):
        pools=threadpool_info()
        for model,candidate in selection['winners'].items():
            folder=output/'full-pool-refits'/model;folder.mkdir(parents=True,exist_ok=True)
            if (folder/'complete.json').exists():
                refit=read_json(folder/'complete.json')
                if sha256(folder/'model.joblib')!=refit['model_sha256']: raise ValueError('Refit hash mismatch')
            else:
                fitted,attempts=fit_resolved(pool,candidate,config.spec['model_seed'],config.threads)
                joblib.dump(fitted,folder/'model.joblib')
                refit=dict(model=model,candidate=candidate,purpose='full_train_pool_debug_only',train_n=len(pool),
                    train_hash=id_hash(pool.ID),attempts=attempts,base_fits=1,calibrator_fits=0,
                    model_sha256=sha256(folder/'model.joblib'),parameters=estimator_config(fitted),test_scored=False)
                save_json(folder/'complete.json',refit)
            cv_refits.append(refit)
        for seed in config.seeds:
            train=bootstrap(pool,seed)
            memberships.extend(dict(seed=seed,draw_index=i,row_id=int(v)) for i,v in enumerate(train.ID))
            for model in ('lr','tree','xgb'):
                candidate=selection['winners'][model]
                main_folder=output/'fits'/f's{seed}-{model}-main'
                main_record=run_fit(train,roles['calibration'],roles['dev_eval'],B,E,candidate,config,main_folder,seed)
                uniform=selection['uniform'][model]
                reuse=candidate['candidate_id']==uniform['candidate_id']
                branches=[('main',main_folder,main_record,False)]
                if reuse:
                    branches.append(('uniform',main_folder,main_record,True))
                else:
                    folder=output/'fits'/f's{seed}-{model}-uniform'
                    record=run_fit(train,roles['calibration'],roles['dev_eval'],B,E,uniform,config,folder,seed,do_shap=False)
                    branches.append(('uniform',folder,record,False))
                for branch,folder,record,reused in branches:
                    records.append(dict(record,model=model,branch=branch,reused=reused,path=str(folder.relative_to(output))))
                    arrays=np.load(folder/'arrays.npz',allow_pickle=False)
                    context=dict(run_id=f'{output.name}-s{seed}',model=model,seed=seed,branch=branch)
                    for variant in ('raw','platt','isotonic'):
                        p=arrays[variant]
                        predictions.extend(dict(**context,variant=variant,row_id=int(i),partition='dev_eval',class_id=1,y_true=int(y),p_default=float(prob))
                            for i,y,prob in zip(arrays['dev_ids'],arrays['y'],p))
                        scores.append(dict(**context,variant=variant,partition='dev_eval',n=len(p),**metrics(arrays['y'],p)))
                        bins.extend(dict(**context,variant=variant,**row) for row in reliability(arrays['y'],p))
                    if branch=='main':
                        phi=arrays['phi'];imp=np.mean(np.abs(phi),axis=0)
                        flags=importance_flags(dict(zip(FEATURES,imp)))
                        for j,feature in enumerate(FEATURES):
                            importance.append(dict(**context,feature=feature,mean_abs_shap=float(imp[j]),
                                rank=float(rankdata(-imp,method='average')[j]),**flags))
                            shap_rows.extend(dict(**context,row_id=int(i),feature=feature,phi=float(phi[k,j]),
                                base_value=float(arrays['base'][k]),residual=float(arrays['residuals'][k]),
                                variant='raw',class_id=1,output_space='probability') for k,i in enumerate(arrays['reference_ids']))
    prediction=pd.DataFrame(predictions)
    truth=dict(zip(roles['dev_eval'].ID,roles['dev_eval'][TARGET]))
    for _,g in prediction.groupby('branch'): validate_predictions(g[PREDICTION_COLUMNS],truth)
    pairs,summary=stability_tables(pd.DataFrame(importance))
    tables=dict(predictions=prediction,metrics=pd.DataFrame(scores),reliability=pd.DataFrame(bins),
        importance=pd.DataFrame(importance),shap_values=pd.DataFrame(shap_rows),
        stability=pairs,stability_summary=summary,draws=pd.DataFrame(memberships))
    for name,table in tables.items(): table.to_csv(output/f'{name}.csv',index=False,float_format='%.17g')
    save_json(output/'fit-records.json',records)
    # Customer uncertainty on dev only; no input path or predictions from final test.
    panels={}
    for key,g in prediction.groupby(['branch','model','variant'],sort=False):
        panels['/'.join(key)]=np.stack([g[g.seed.eq(seed)].set_index('row_id').loc[roles['dev_eval'].ID,'p_default'].to_numpy(dtype=np.float64) for seed in config.seeds])
    print('DEV conditional customer bootstrap 1000 started',flush=True)
    uncertainty,bootstrap_draws=bootstrap_metrics(roles['dev_eval'][TARGET].to_numpy(),panels,n=config.bootstrap_n)
    save_json(output/'conditional-dev-bootstrap.json',dict(label='development only; conditional on fixed fitted models; not final test CI',
        n=config.bootstrap_n,seed=271835,seed_units=list(config.seeds),percentile_method='linear',intervals=uncertainty))
    with (output/'bootstrap-statistics.npz').open('wb') as handle: np.savez_compressed(handle,**bootstrap_draws)
    from .reporting import export_research
    export_research(output,tables,config)
    artifacts={str(p.relative_to(output)):sha256(p) for p in sorted(output.rglob('*')) if p.is_file() and p.name!='manifest.json' and not p.name.startswith('.')}
    manifest=dict(initial,status='complete',partition_counts={k:len(v) for k,v in roles.items()},
        train_pool_n=len(pool),seed_count=len(config.seeds),seeds=list(config.seeds),
        main_base_fits=sum(r['branch']=='main' for r in records),
        uniform_additional_base_fits=sum(r['branch']=='uniform' and not r['reused'] for r in records),
        post_cv_debug_refits=len(cv_refits),calibrator_fits=2*sum(not r['reused'] for r in records),
        shap_runs=sum(r['branch']=='main' for r in records),test_predict_calls=0,
        threadpools=pools,elapsed_seconds=time.perf_counter()-started,artifact_sha256=artifacts)
    save_json(output/'manifest.json',manifest)
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['cv','dev'])
    parser.add_argument('--config',required=True);parser.add_argument('--data',required=True)
    parser.add_argument('--output',required=True);parser.add_argument('--selection')
    parser.add_argument('--retry-failed',action='store_true',help='Archive failed CV records, retry only failed folds; completed folds are reused')
    args=parser.parse_args();cfg=ResearchConfig.read(args.config)
    if cfg.spec['protocol_version']!='0.4':
        parser.error('Use research_v06 select/dev for v0.6; legacy CV replay is closed for this config')
    frame=load(args.data);source_hash=sha256(args.data)
    if args.stage=='cv':
        _,pool,_,_=research_panels(frame,cfg.spec)
        result=run_cv(pool,cfg,args.output,source_hash,retry_failed=args.retry_failed)
    else:
        if not args.selection: parser.error('dev requires --selection; never retunes')
        result=run_dev(frame,cfg,read_json(args.selection),args.output,source_hash)
    print({k:result[k] for k in ('status','test_scored')},flush=True)


if __name__=='__main__': main()
