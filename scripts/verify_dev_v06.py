"""Independent v0.6 verifier: no training; saved model reload on dev/E only.

Run from repository root; --report writes safe counts/hashes/error bounds only.
"""
import argparse
import hashlib
import itertools
import json
import sys
import subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.model_selection import train_test_split, StratifiedKFold


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ihash(ids): return hashlib.sha256(np.asarray(ids,dtype='<i8').tobytes()).hexdigest()


def strict(path):
    def reject(value): raise ValueError(value)
    def unique(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(path).read_text(),parse_constant=reject,object_pairs_hook=unique)


def original_metrics(y,p):
    y=np.asarray(y);p=np.asarray(p,dtype=np.float64)
    assert y.shape==p.shape and y.ndim==1 and np.isfinite(p).all()
    assert set(np.unique(y))=={0,1} and ((0<=p)&(p<=1)).all()
    n1=int(y.sum());n0=len(y)-n1
    auc=(rankdata(p,method='average')[y==1].sum()-n1*(n1+1)/2)/(n0*n1)
    order=np.argsort(-p,kind='stable');z=y[order];v=p[order]
    cumulative=np.cumsum(z)
    ends=np.r_[np.flatnonzero(v[:-1]!=v[1:]),len(v)-1]
    recall=cumulative[ends]/n1
    precision=cumulative[ends]/(ends+1)
    ap=np.sum(np.diff(np.r_[0,recall])*precision)
    # Select bins through explicit inequalities, independent of production floor indexing.
    ece=0.
    for i in range(10):
        mask=(p>=i/10)&((p<(i+1)/10) if i<9 else (p<=1))
        if mask.any(): ece+=mask.sum()/len(y)*abs(p[mask].mean()-y[mask].mean())
    return np.array([auc,ap,np.mean((p-y)**2),ece],dtype=np.float64)


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def platt_probability(p,coefficient,intercept):
    from scipy.special import expit
    clipped=np.clip(np.asarray(p,dtype=np.float64),1e-6,1-1e-6)
    return expit(np.log(clipped/(1-clipped))*coefficient+intercept)


def main():
    import joblib
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('raw','cv','dev','report'): parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args();assertions=0
    def check(condition,message):
        nonlocal assertions
        if not condition: raise AssertionError(message)
        assertions+=1
    def forbid(frame,event,arg):
        if event=='call' and frame.f_code.co_name in ('fit','fit_transform','partial_fit'):
            raise AssertionError('No training in independent verifier: '+frame.f_code.co_name)
    sys.setprofile(forbid)
    manifest=strict(args.dev/'manifest.json');config=manifest['config'];spec=config['spec']
    check(manifest['manifest_sha256']==canonical_hash({k:v for k,v in manifest.items() if k!='manifest_sha256'}),'manifest self hash')
    check(manifest['schema_version']=='3.0' and spec['protocol_version']=='0.6','v0.6 schema')
    check(manifest['config_id']==canonical_hash(config),'resolved config hash')
    check(spec['branches']==dict(uniform=dict(role='primary',pay='onehot',weight='uniform',shap=True),
        balanced=dict(role='supplemental',pay='onehot',weight='balanced',shap=False)),'branch semantics')
    raw=pd.read_excel(args.raw,sheet_name='Data',header=1,engine='xlrd');features=list(raw.columns[1:-1]);target=raw.columns[-1]
    check(sha(args.raw)=='30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933','raw checksum')
    development,test=train_test_split(raw,test_size=.2,stratify=raw[target],random_state=271828)
    train,held=train_test_split(development,test_size=.25,stratify=development[target],random_state=271829)
    cal,dev=train_test_split(held,test_size=.5,stratify=held[target],random_state=271830)
    def sub(f,n,s): return train_test_split(f,train_size=n,stratify=f[target],random_state=s)[0]
    def nested(f,n1,n2,s1,s2):
        first=sub(f,n1,s1)
        return pd.concat([first,sub(f[~f.ID.isin(first.ID)],n2-n1,s2)])
    B=nested(train,32,128,271833,271933);E=nested(dev,128,512,271834,271934)
    pool=train[~train.ID.isin(B.ID)].reset_index(drop=True)
    ids=strict(args.dev/'ordered-ids-private.json')
    for name,part in dict(train=train,calibration=cal,dev_eval=dev,test=test,B=B,E=E,train_pool=pool).items():
        check(ids[name]==part.ID.tolist(),'ordered '+name)
    check(len(pool)==17872 and len(cal)==3000 and len(dev)==3000 and len(test)==6000,'full role sizes')
    check(ihash(B.ID)==manifest['B_sha256'] and ihash(E.ID)==manifest['E_sha256'] and ihash(pool.ID)==manifest['pool_sha256'],'panel hashes')
    check(manifest['test_scored'] is False and manifest['test_predict_calls']==0,'test stays sealed')
    check(manifest['provenance']['git_dirty'] is False,'clean executed source')
    check(manifest['seeds']==[1101,1102] and manifest['new_cv_fits']==0,'authorized dev, zero new CV')
    actual_files={str(p.relative_to(args.dev)) for p in args.dev.rglob('*') if p.is_file() and p.name!='manifest.json' and not p.name.startswith('.')}
    check(actual_files==set(manifest['artifact_sha256']),'manifest covers all scientific files')
    for name,digest in manifest['artifact_sha256'].items(): check(sha(args.dev/name)==digest,'artifact '+name)
    for name,digest in manifest['provenance']['source_files'].items():
        blob=subprocess.check_output(['git','show',manifest['provenance']['git_commit']+':'+name])
        check(hashlib.sha256(blob).hexdigest()==digest,'executed source '+name)
    selection=strict(args.dev/'selection.json');cv_context=strict(args.cv/'context.json')
    check(selection['context']==cv_context and selection['cv_id']==cv_context['cv_id'],'historical context')
    check(selection['selection_id']==manifest['selection_id'] and canonical_hash(selection)==manifest['selection_sha256'],'selection binding')
    check(cv_context['provenance']['git_commit']=='1da491c2226c5a5f52ec52ebf947bb7e792e4278','CV measured source')
    check(selection['compatibility']['fit_dependencies_byte_equal'] is True,'CV dependency compatibility')
    for name,pair in selection['compatibility']['dependency_hashes'].items():
        old=subprocess.check_output(['git','show',cv_context['provenance']['git_commit']+':'+name])
        new=subprocess.check_output(['git','show',manifest['provenance']['git_commit']+':'+name])
        check(old==new and hashlib.sha256(old).hexdigest()==pair['cv_sha256']==pair['dev_sha256'],'actual dependency bytes '+name)
    checkpoints=[strict(p) for p in (args.cv/'folds').glob('*.json')]
    check(len(checkpoints)==570 and len({r['fit_id'] for r in checkpoints})==570,'CV570 unique fits')
    folds=list(StratifiedKFold(5,shuffle=True,random_state=57721).split(pool,pool[target]))
    for r in checkpoints:
        tr,va=folds[r['fold']]
        check(r['record_sha256']==canonical_hash({k:v for k,v in r.items() if k!='record_sha256'}),'CV checkpoint hash')
        check(r['train_id_sha256']==ihash(pool.iloc[tr].ID) and r['validation_id_sha256']==ihash(pool.iloc[va].ID),'fold ordered members')
        check(r['preprocess_samples']==len(tr) and r['status']=='complete' and r['attempts'][-1]['error'] is None and not r['attempts'][-1]['convergence'],'fold preprocessing and complete fit')
    candidates=strict(args.cv/'candidates.json')
    check(len(candidates)==114,'historical grid114')
    def choose(rows):
        best=max(r['roc_auc'] for r in rows)
        eligible=[r for r in rows if best-r['roc_auc']<=.0001+1e-15]
        def order(r):
            p=r['params'];simple=([p['C']] if r['model']=='lr' else [p['max_depth'],-p['min_samples_leaf']] if r['model']=='tree' else [p['n_estimators'],p['max_depth'],p['learning_rate']])
            return (-r['average_precision'],*simple,r['index'])
        return min(eligible,key=order)
    for c in candidates:
        rows=[r for r in checkpoints if r['candidate']['candidate_id']==c['candidate_id']]
        check(len(rows)==5,'all five folds')
        for m in ('roc_auc','average_precision','brier','ece'):
            check(abs(c[m]-np.mean([r['scores'][m] for r in rows]))<1e-14,'candidate means')
    for branch in ('uniform','balanced'):
        for model in ('lr','tree','xgb'):
            c=selection['branches'][branch][model]
            check(c==choose([r for r in candidates if r['model']==model and r['pay']=='onehot' and r['weight']==branch]),'subset K04 '+branch+'/'+model)
    draws_csv=pd.read_csv(args.dev/'draws.csv');training={}
    for seed in (1101,1102):
        rng=np.random.default_rng(seed)
        draw=pd.concat([g.iloc[rng.integers(len(g),size=len(g))] for _,g in pool.groupby(target,sort=True)])
        actual=draws_csv[draws_csv.seed.eq(seed)]
        check(actual.row_id.tolist()==draw.ID.tolist() and actual.draw_index.tolist()==list(range(17872)),'ordered paired training draw')
        training[seed]=draw
    records=strict(args.dev/'fit-records.json')
    check(len(records)==12 and len({r['fit_id'] for r in records})==12 and all(not r['reused'] for r in records),'12 independent fits')
    check([manifest[k] for k in ('primary_base_fits','supplemental_base_fits','calibrator_fits','shap_runs','post_cv_debug_refits')]==[6,6,24,6,0],'actual budgets')
    check(manifest['base_fit_attempts']==sum(len(r['attempts']) for r in records),'attempt count')
    metric_csv=pd.read_csv(args.dev/'metrics.csv',float_precision='round_trip')
    rel_csv=pd.read_csv(args.dev/'reliability.csv',float_precision='round_trip')
    prediction=pd.read_csv(args.dev/'predictions.csv',float_precision='round_trip')
    check(len(prediction)==108000 and len(metric_csv)==36 and len(rel_csv)==360,'prediction/metric/bin counts')
    check(not prediction.duplicated(['branch','model','seed','variant','row_id']).any(),'unique prediction keys')
    check(set(prediction.partition)=={'dev_eval'} and set(test.ID).isdisjoint(prediction.row_id),'no test predictions')
    maximum_error=0.;maximum_additivity=0.;maximum_reload=0.;importance=[];panels={}
    for r in records:
        folder=args.dev/r['path'];a=np.load(folder/'arrays.npz',allow_pickle=False)
        seed,model,branch=r['seed'],r['model'],r['branch'];draw=training[seed]
        saved_record=strict(folder/'complete.json')
        check(saved_record['record_sha256']==canonical_hash({k:v for k,v in saved_record.items() if k!='record_sha256'}),'fit metadata hash')
        check(r['candidate']==selection['branches'][branch][model] and r['candidate']['pay']=='onehot' and r['candidate']['weight']==branch,'fit selection')
        check(r['train_hash']==ihash(draw.ID) and r['calibration_hash']==ihash(cal.ID) and r['dev_hash']==ihash(dev.ID),'paired train/cal/dev IDs')
        check(a['dev_ids'].tolist()==dev.ID.tolist() and a['y'].tolist()==dev[target].tolist(),'stored dev panel')
        counts=draw[target].value_counts();w=np.array([len(draw)/(2*counts[v]) if branch=='balanced' else 1. for v in draw[target]],dtype='<f8')
        check(hashlib.sha256(w.tobytes()).hexdigest()==r['weight_sha256'] and abs(w.sum()-len(draw))<1e-8,'training weight formula')
        check(r['calibration_weight']=='uniform' and r['calibration_n']==3000,'natural calibration')
        loaded=joblib.load(folder/'model.joblib');variants=joblib.load(folder/'calibrators.joblib')
        estimator=loaded.named_steps['model'];params=estimator.get_params()
        check(params.get('class_weight') is None and (model!='xgb' or params['scale_pos_weight']==1),'no double weights')
        pre=loaded.named_steps['preprocess'];scale=pre.named_transformers_['numeric'].named_steps['scale']
        cols=next(cols for name,_,cols in pre.transformers_ if name=='numeric')
        check(scale.n_samples_seen_==17872 and np.allclose(scale.mean_,draw[cols].mean(),atol=1e-10,rtol=1e-12),'draw-only unweighted scale')
        cat_cols=next(cols for name,_,cols in pre.transformers_ if name=='category')
        check(set(['PAY_0','PAY_2','PAY_3','PAY_4','PAY_5','PAY_6']).issubset(cat_cols),'six PAY onehot')
        for col,levels in zip(cat_cols,pre.named_transformers_['category'].categories_):
            check(np.array_equal(levels,np.unique(draw[col])),'draw-only onehot levels')
        base=np.asarray(loaded.predict_proba(dev[features]),dtype=np.float64)[:,list(loaded.classes_).index(1)]
        platt=variants['platt'].calibrator;iso=variants['isotonic'].calibrator
        check(variants['platt'].base is variants['isotonic'].base and platt is not iso,'calibrator identity within fit')
        check(platt.C==1e6 and platt.class_weight is None and iso.out_of_bounds=='clip','calibrator specification')
        independently_calibrated=dict(raw=base,platt=platt_probability(base,platt.coef_[0,0],platt.intercept_[0]),
            isotonic=np.interp(base,iso.X_thresholds_,iso.y_thresholds_))
        for variant in ('raw','platt','isotonic'):
            prob=a[variant];check(prob.dtype==np.float64 and np.isfinite(prob).all(),'finite float64')
            error=float(np.max(np.abs(prob-independently_calibrated[variant])))
            maximum_reload=max(maximum_reload,error);check(error<1e-12,'independent reload '+variant)
            check(np.max(np.abs(prob-variants[variant](dev[features])))<1e-12,'serialized adapter equivalence')
            expected=original_metrics(a['y'],prob)
            row=metric_csv[(metric_csv.seed==seed)&(metric_csv.model==model)&(metric_csv.branch==branch)&(metric_csv.variant==variant)]
            check(len(row)==1,'unique metric panel')
            error=float(np.max(np.abs(expected-row.iloc[0][['roc_auc','average_precision','brier','ece']].to_numpy(dtype=float))))
            maximum_error=max(maximum_error,error);check(error<1e-12,'independent metric')
            panel=prediction[(prediction.seed==seed)&(prediction.model==model)&(prediction.branch==branch)&(prediction.variant==variant)]
            check(panel.row_id.tolist()==dev.ID.tolist() and np.array_equal(panel.p_default,prob),'CSV roundtrip')
            panels.setdefault('/'.join([branch,model,variant]),{})[seed]=prob
            rel=rel_csv[(rel_csv.seed==seed)&(rel_csv.model==model)&(rel_csv.branch==branch)&(rel_csv.variant==variant)]
            for i in range(10):
                mask=(prob>=i/10)&((prob<(i+1)/10) if i<9 else (prob<=1))
                binrow=rel[rel.bin.eq(i)].iloc[0]
                check(binrow.n==int(mask.sum()),'reliability bin count')
                check((np.isnan(binrow.mean_probability) and np.isnan(binrow.fraction_default)) if not mask.any() else
                    abs(binrow.mean_probability-prob[mask].mean())<1e-12 and abs(binrow.fraction_default-a['y'][mask].mean())<1e-12,'reliability values/NA')
        if branch=='uniform':
            check(r['do_shap'] is True and r['permutations']==10 and a['phi'].shape==(512,23),'primary SHAP budget')
            check(a['reference_ids'].tolist()==E.ID.tolist() and a['feature_names'].tolist()==features,'fixed original SHAP units')
            check(np.array_equal(a['reference_X'],E[features].to_numpy()),'reference feature order')
            check(np.max(np.abs(loaded.predict_proba(E[features])[:,1]-a['reference_probability']))<1e-12,'reference reload')
            check(np.max(np.abs(a['base']-np.asarray(loaded.predict_proba(B[features]),dtype=np.float64)[:,1].mean()))<1e-12,'SHAP base uses all B128')
            residual=a['base']+a['phi'].sum(axis=1)-a['reference_probability']
            maximum_additivity=max(maximum_additivity,float(np.max(np.abs(residual))))
            check(np.isfinite(a['phi']).all() and np.max(np.abs(residual))<=1e-5 and np.array_equal(residual,a['residuals']),'SHAP additivity')
            for feature,value in zip(features,np.abs(a['phi']).mean(axis=0)): importance.append(dict(model=model,seed=seed,feature=feature,value=value))
        else: check(r['do_shap'] is False and a['phi'].shape==(0,23) and len(a['base'])==0,'balanced no SHAP')
    imp=pd.DataFrame(importance);imp_csv=pd.read_csv(args.dev/'importance.csv',float_precision='round_trip')
    shap_csv=pd.read_csv(args.dev/'shap_values.csv',float_precision='round_trip')
    check(len(shap_csv)==70656 and set(shap_csv.branch)=={'uniform'} and set(shap_csv.variant)=={'raw'} and
        set(shap_csv.output_space)=={'probability'} and set(shap_csv.class_id)=={1},'signed SHAP CSV scope/count')
    check(not shap_csv.duplicated(['model','seed','row_id','feature']).any() and set(test.ID).isdisjoint(shap_csv.row_id),'unique SHAP key/no test')
    for r in records:
        if r['branch']!='uniform': continue
        a=np.load(args.dev/r['path']/'arrays.npz',allow_pickle=False)
        g=shap_csv[shap_csv.model.eq(r['model'])&shap_csv.seed.eq(r['seed'])]
        for j,feature in enumerate(features):
            part=g[g.feature.eq(feature)]
            check(part.row_id.tolist()==E.ID.tolist() and np.array_equal(part.phi,a['phi'][:,j]) and
                np.array_equal(part.base_value,a['base']) and np.array_equal(part.residual,a['residuals']),'signed SHAP roundtrip')
    check(len(imp_csv)==138 and set(imp_csv.branch)=={'uniform'},'primary-only importance')
    for row in imp_csv.itertuples():
        value=imp[(imp.model==row.model)&(imp.seed==row.seed)&(imp.feature==row.feature)].value.iloc[0]
        check(abs(value-row.mean_abs_shap)<1e-14,'importance from signed phi')
    for (model,seed),g in imp_csv.groupby(['model','seed']):
        values=g.set_index('feature').mean_abs_shap.to_dict();order=sorted(values,key=lambda f:(-values[f],f))
        first=g.iloc[0]
        check(first.n_nonzero==sum(v>0 for v in values.values()) and first.vector_constant==(len(set(values.values()))==1),'importance zero/constant flags')
        for k in (5,10):
            zeros=sum(values[f]==0 for f in order[:k]);cut=values[order[k-1]]
            tied=sum(v==cut for v in values.values()) if cut==values[order[k]] else 0
            check(first[f'top_{k}_zero_count']==zeros and first[f'boundary_tie_count_{k}']==tied,'importance boundary/zero flags')
    table7=pd.read_csv(args.dev/'exports'/'table7.csv',float_precision='round_trip')
    for row in table7.itertuples():
        v=imp[(imp.model==row.model)&(imp.feature==row.feature)].value
        check(abs(row.mean-v.mean())<1e-14 and abs(row.std-v.std(ddof=1))<1e-14,'table7 seed statistic')
    pairs=pd.read_csv(args.dev/'stability.csv');summary=pd.read_csv(args.dev/'stability_summary.csv')
    check(len(pairs)==3 and len(summary)==15 and summary.jackknife_se.isna().all(),'R2 descriptive stability, jackknife NA')
    for model in ('lr','tree','xgb'):
        vectors=[imp[(imp.model==model)&(imp.seed==s)].set_index('feature').value.to_dict() for s in (1101,1102)]
        a,b=[np.array([v[f] for f in features]) for v in vectors]
        expected={'spearman':float(np.corrcoef(rankdata(a),rankdata(b))[0,1])}
        for k in (5,10):
            sa,sb=[set(sorted(v,key=lambda f:(-v[f],f))[:k]) for v in vectors]
            expected['jaccard_'+str(k)]=len(sa&sb)/len(sa|sb)
            sa={f for f in sa if vectors[0][f]>0};sb={f for f in sb if vectors[1][f]>0}
            expected['jaccard_positive_'+str(k)]=len(sa&sb)/len(sa|sb) if sa|sb else np.nan
        for measure,value in expected.items():
            observed=pairs[pairs.model.eq(model)].iloc[0][measure]
            check(np.isclose(observed,value,atol=1e-12,equal_nan=True),'independent stability '+measure)
            observed_summary=summary[summary.model.eq(model)&summary.measure.eq(measure)].iloc[0]
            check(np.isclose(observed_summary['mean'],value,atol=1e-12,equal_nan=True),'stability summary')
    saved=np.load(args.dev/'bootstrap-statistics.npz',allow_pickle=False);uncertainty=strict(args.dev/'conditional-dev-bootstrap.json')
    check(uncertainty['n']==1000 and uncertainty['seed']==271835 and uncertainty['seed_units']==[1101,1102],'bootstrap recipe')
    check(uncertainty['panel_order']==sorted(panels) and len(panels)==18 and uncertainty['cross_weight_sign']=='balanced - uniform','canonical panels/delta sign')
    rng=np.random.default_rng(271835);labels=dev[target].to_numpy();classes=[np.flatnonzero(labels==c) for c in (0,1)];digest=hashlib.sha256()
    for iteration in range(1000):
        sampled=np.concatenate([g[rng.integers(len(g),size=len(g))] for g in classes]);digest.update(np.asarray(sampled,dtype='<i8').tobytes())
        for key,seed_panels in panels.items():
            value=np.mean([original_metrics(labels[sampled],seed_panels[s][sampled]) for s in (1101,1102)],axis=0)
            error=float(np.max(np.abs(value-saved[key][iteration])));maximum_error=max(maximum_error,error)
            check(error<1e-12,'independent shared bootstrap statistic')
        if iteration%200==0: print('verified bootstrap',iteration,flush=True)
    check(digest.hexdigest()==uncertainty['customer_draws_sha256'],'shared customer draw bytes')
    expected_keys=set(panels)
    for left,right in itertools.combinations(sorted(panels),2):
        expected_keys.add(f'{left}-{right}')
        check(np.array_equal(saved[f'{left}-{right}'],saved[left]-saved[right]),'paired delta')
    check(set(saved.files)==expected_keys==set(uncertainty['intervals']),'all intervals and deltas')
    for key,intervals in uncertainty['intervals'].items():
        for i,measure in enumerate(('roc_auc','average_precision','brier','ece')):
            check(intervals[measure]['low']==np.percentile(saved[key][:,i],2.5,method='linear') and
                intervals[measure]['high']==np.percentile(saved[key][:,i],97.5,method='linear'),'linear percentiles')
    for branch,prefix in [('uniform',''),('balanced','supplemental-')]:
        for table in ('table5','table6'):
            t=pd.read_csv(args.dev/'exports'/f'{prefix}{table}.csv')
            check(len(t)==9 and set(t.branch)=={branch} and set(t.variant)=={'raw','platt','isotonic'},'export branch/variants')
            for row in t.itertuples():
                g=metric_csv[(metric_csv.branch==branch)&(metric_csv.model==row.model)&(metric_csv.variant==row.variant)]
                for measure in ('roc_auc','average_precision','brier','ece'):
                    check(abs(getattr(row,measure+'_mean')-g[measure].mean())<1e-12 and
                        abs(getattr(row,measure+'_std')-g[measure].std(ddof=1))<1e-12,'export per-seed mean/SD')
    from PIL import Image
    for name in ('figure2','figure3','supplemental-figure2','supplemental-figure3','figure4-lr','figure4-tree','figure4-xgb','importance','figure5'):
        im=Image.open(args.dev/'exports'/f'{name}.png');check(im.width>=1000 and im.height>=1000,'figure dimensions')
    attempts=[a for r in records for a in r['attempts']]
    report=dict(status='verified',scope='development_only',assertions=assertions,verification_new_fits=0,
        verification_predictions='trusted saved model/calibrator reload on dev/E only',
        raw_sha256=sha(args.raw),cv_id=selection['cv_id'],selection_id=selection['selection_id'],config_id=manifest['config_id'],
        cv_fits_historical=570,new_cv_fits=0,development_seeds=[1101,1102],base_fits=12,calibrator_fits=24,shap_runs=6,
        base_fit_attempts=len(attempts),failed_base_attempts=sum(a['error'] is not None for a in attempts),
        warnings=sum(len(a['warnings']) for a in attempts),retries=len(attempts)-12,post_cv_debug_refits=0,
        dev_predictions=len(prediction),bootstrap_panels=18,bootstrap_draws=1000,
        maximum_metric_error=maximum_error,maximum_shap_additivity_residual=maximum_additivity,
        maximum_independent_reload_error=maximum_reload,test_scored=False,test_predict_calls=0,
        source_commit=manifest['provenance']['git_commit'],verifier_sha256=sha(__file__),
        verifier_source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        limits='two development seeds only; fixed model conditional bootstrap; no main/test results; no independent SHAP convergence claim')
    sys.setprofile(None);args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
