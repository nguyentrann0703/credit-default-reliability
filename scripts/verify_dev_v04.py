"""Independent saved-artifact verifier: no training or new predictions, no production metric code.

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
    return json.loads(Path(path).read_text(),parse_constant=reject)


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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,required=True);parser.add_argument('--cv',type=Path,required=True)
    parser.add_argument('--dev',type=Path,required=True);parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    assertions=0
    def check(condition,message):
        nonlocal assertions
        assert condition,message
        assertions+=1
    def forbid(frame,event,arg):
        if event=='call' and frame.f_code.co_name in ('fit','fit_transform','partial_fit','predict','predict_proba'):
            raise AssertionError('Verifier is saved-artifact only: '+frame.f_code.co_name)
    sys.setprofile(forbid)
    manifest=strict(args.dev/'manifest.json')
    spec=manifest['config']['spec']
    raw=pd.read_excel(args.raw,sheet_name='Data',header=1,engine='xlrd')
    features=list(raw.columns[1:-1]);target=raw.columns[-1]
    check(len(features)==23 and sha(args.raw)=='30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933','source bytes')
    dev,test=train_test_split(raw,test_size=.2,stratify=raw[target],random_state=271828)
    train,held=train_test_split(dev,test_size=.25,stratify=dev[target],random_state=271829)
    cal,dev=train_test_split(held,test_size=.5,stratify=held[target],random_state=271830)
    def sub(f,n,s): return train_test_split(f,train_size=n,stratify=f[target],random_state=s)[0]
    def nested(f,n1,n2,s1,s2):
        first=sub(f,n1,s1)
        return pd.concat([first,sub(f[~f.ID.isin(first.ID)],n2-n1,s2)])
    B=nested(train,32,128,271833,271933);E=nested(dev,128,512,271834,271934)
    pool=train[~train.ID.isin(B.ID)].reset_index(drop=True)
    ids=strict(args.dev/'ordered-ids-private.json')
    for name,part in dict(train=train,calibration=cal,dev_eval=dev,test=test,B=B,E=E,train_pool=pool).items():
        check(ids[name]==part.ID.tolist(),f'ordered {name}')
    check(len(pool)==17872 and ihash(B.ID)==spec['ordered_ids']['B']['sha256'] and ihash(E.ID)==spec['ordered_ids']['E']['sha256'],'panels/pool')
    check(manifest['test_scored'] is False and manifest['test_predict_calls']==0,'test sealed')
    check(manifest['provenance']['git_dirty'] is False,'source frozen clean')
    for name,digest in manifest['artifact_sha256'].items():
        check(sha(args.dev/name)==digest,f'artifact hash {name}')
    for name,digest in manifest['provenance']['source_files'].items():
        # Verify the immutable executed commit, even after unrelated pilot/docs fixes.
        source_bytes=subprocess.check_output(['git','show',manifest['provenance']['git_commit']+':'+name])
        check(hashlib.sha256(source_bytes).hexdigest()==digest,f'executed code bytes {name}')
    selection=strict(args.cv/'selection.json')
    checkpoints=[strict(p) for p in (args.cv/'folds').glob('*.json') if '.failed-' not in p.name]
    check(len(checkpoints)==570,'CV budget')
    check(len({r['fit_id'] for r in checkpoints})==570,'unique fit IDs')
    check(all(r['status']=='complete' for r in checkpoints),'all folds complete')
    folds=list(StratifiedKFold(5,shuffle=True,random_state=57721).split(pool,pool[target]))
    for r in checkpoints:
        tr,va=folds[r['fold']]
        check(r['train_id_sha256']==ihash(pool.iloc[tr].ID) and r['validation_id_sha256']==ihash(pool.iloc[va].ID),'CV fold recipe')
        check(r['preprocess_samples']==len(tr),'fold-only preprocessor')
        check(not r['attempts'][-1]['convergence'] and r['attempts'][-1]['error'] is None,'resolved fit')
    candidate_rows=strict(args.cv/'candidates.json')
    check(len(candidate_rows)==114,'114 candidates')
    def choose(rows):
        best=max(r['roc_auc'] for r in rows)
        eligible=[r for r in rows if best-r['roc_auc']<=.0001+1e-15]
        def order(r):
            p=r['params']
            simple=([p['C']] if r['model']=='lr' else [p['max_depth'],-p['min_samples_leaf']] if r['model']=='tree' else [p['n_estimators'],p['max_depth'],p['learning_rate']])
            return (-r['average_precision'],*simple,['numeric','onehot','hybrid'].index(r['pay']),['uniform','balanced'].index(r['weight']),r['index'])
        return sorted(eligible,key=order)[0]
    for r in candidate_rows:
        folds_r=[z for z in checkpoints if z['candidate']['candidate_id']==r['candidate_id']]
        check(len(folds_r)==5,'complete candidate folds')
        for m in ('roc_auc','average_precision','brier','ece'):
            check(abs(r[m]-np.mean([z['scores'][m] for z in folds_r]))<1e-14,'candidate fold means')
    for branch in ['winners','uniform']:
        for model in ['lr','tree','xgb']:
            rows=[r for r in candidate_rows if r['model']==model and (branch=='winners' or r['weight']=='uniform')]
            check(choose(rows)==selection[branch][model],'K04 selection '+branch+' '+model)
    draws=pd.read_csv(args.dev/'draws.csv')
    for seed in manifest['seeds']:
        rng=np.random.default_rng(seed)
        draw=pd.concat([g.iloc[rng.integers(len(g),size=len(g))] for _,g in pool.groupby(target,sort=True)])
        actual=draws[draws.seed.eq(seed)]
        check(np.array_equal(actual.row_id,draw.ID) and np.array_equal(actual.draw_index,np.arange(17872)),'shared stratified bootstrap')
    records=strict(args.dev/'fit-records.json')
    check(manifest['main_base_fits']==6 and manifest['uniform_additional_base_fits']==4 and manifest['calibrator_fits']==20,'actual fit counts')
    metrics_csv=pd.read_csv(args.dev/'metrics.csv',float_precision='round_trip')
    prediction=pd.read_csv(args.dev/'predictions.csv',float_precision='round_trip')
    check(len(prediction)==108000 and set(prediction.partition)=={'dev_eval'},'all dev predictions')
    check(set(test.ID).isdisjoint(prediction.row_id),'no test predictions')
    maximum_error=0.;maximum_additivity=0.;importance=[];panels={}
    for record in records:
        path=args.dev/record['path'];a=np.load(path/'arrays.npz',allow_pickle=False)
        seed,model,branch=record['seed'],record['model'],record['branch']
        check(a['dev_ids'].tolist()==dev.ID.tolist() and a['y'].tolist()==dev[target].tolist(),'customer alignment')
        check(record['reload_max_error']<=1e-12 and record['prediction_dtype']=='float64','reload/float64')
        for variant in ['raw','platt','isotonic']:
            prob=a[variant];check(prob.dtype==np.float64,'stored float64')
            expected=original_metrics(a['y'],prob)
            row=metrics_csv[(metrics_csv.seed==seed)&(metrics_csv.model==model)&(metrics_csv.branch==branch)&(metrics_csv.variant==variant)].iloc[0]
            error=float(np.max(np.abs(expected-row[['roc_auc','average_precision','brier','ece']].to_numpy(dtype=float))))
            maximum_error=max(maximum_error,error);check(error<1e-12,'independent metric')
            panel=prediction[(prediction.seed==seed)&(prediction.model==model)&(prediction.branch==branch)&(prediction.variant==variant)]
            check(panel.row_id.tolist()==dev.ID.tolist() and np.array_equal(panel.p_default,prob),'CSV exact float64 roundtrip')
            panels.setdefault('/'.join([branch,model,variant]),{})[seed]=prob
        if branch=='main':
            check(a['reference_ids'].tolist()==E.ID.tolist() and a['feature_names'].tolist()==features,'SHAP original panel/units')
            check(a['phi'].shape==(512,23) and np.isfinite(a['phi']).all() and np.isfinite(a['base']).all(),'full SHAP shape')
            residual=a['base']+a['phi'].sum(axis=1)-a['reference_probability']
            maximum_additivity=max(maximum_additivity,float(np.max(np.abs(residual))))
            check(np.max(np.abs(residual))<=1e-5 and np.array_equal(residual,a['residuals']),'SHAP additivity')
            for feature,value in zip(features,np.abs(a['phi']).mean(axis=0)):
                importance.append(dict(model=model,seed=seed,feature=feature,value=value))
    imp=pd.DataFrame(importance)
    table7=pd.read_csv(args.dev/'exports'/'table7.csv',float_precision='round_trip')
    for row in table7.itertuples():
        v=imp[(imp.model==row.model)&(imp.feature==row.feature)].value
        check(abs(row.mean-v.mean())<1e-14 and abs(row.std-v.std(ddof=1))<1e-14,'table7 seed mean and SD')
    table8=pd.read_csv(args.dev/'exports'/'table8.csv')
    check(table8.jackknife_se.isna().all() and table8.valid_pairs.eq(1).all(),'R2 descriptive; jackknife NA')
    saved=np.load(args.dev/'bootstrap-statistics.npz',allow_pickle=False)
    uncertainty=strict(args.dev/'conditional-dev-bootstrap.json')
    check(uncertainty['n']==1000 and uncertainty['seed']==271835 and uncertainty['seed_units']==[1101,1102],'uncertainty recipe')
    rng=np.random.default_rng(271835);labels=dev[target].to_numpy();classes=[np.flatnonzero(labels==c) for c in [0,1]]
    # Independently verify every shared draw and per-seed statistic, including ties.
    for b in range(1000):
        sampled=np.r_[tuple(g[rng.integers(len(g),size=len(g))] for g in classes)]
        for key,seed_panels in panels.items():
            value=np.mean([original_metrics(labels[sampled],seed_panels[s][sampled]) for s in [1101,1102]],axis=0)
            error=float(np.max(np.abs(value-saved[key][b])))
            maximum_error=max(maximum_error,error);check(error<1e-12,'independent bootstrap per-seed statistic')
    for key,intervals in uncertainty['intervals'].items():
        for i,measure in enumerate(['roc_auc','average_precision','brier','ece']):
            check(intervals[measure]['low']==np.percentile(saved[key][:,i],2.5,method='linear') and
                  intervals[measure]['high']==np.percentile(saved[key][:,i],97.5,method='linear'),'1000 linear percentiles')
    for left,right in itertools.combinations(panels,2):
        check(np.array_equal(saved[f'{left}-{right}'],saved[left]-saved[right]),'paired differences')
    for name in ['figure2','figure3','figure4-lr','figure4-tree','figure4-xgb','importance','figure5']:
        from PIL import Image
        image=Image.open(args.dev/'exports'/f'{name}.png')
        check(image.width>=1000 and image.height>=1000,'figure pixels')
    report=dict(status='verified',scope='development_only',new_fits=0,new_predictions=0,assertions=assertions,
        raw_sha256=sha(args.raw),B_sha256=ihash(B.ID),E_sha256=ihash(E.ID),pool_sha256=ihash(pool.ID),
        cv_fits=570,cv_attempts=sum(len(r['attempts']) for r in checkpoints),
        cv_warnings=sum(len(a['warnings']) for r in checkpoints for a in r['attempts']),
        cv_fit_seconds=sum(r['elapsed_seconds'] for r in checkpoints),
        dev_predictions=len(prediction),main_seed_count=0,development_seed_count=2,
        maximum_metric_error=maximum_error,maximum_shap_additivity_residual=maximum_additivity,
        test_scored=False,source_commit=manifest['provenance']['git_commit'],
        verifier_sha256=sha(__file__),limits='all1000 customer draws independently verified; model reload verified by driver and regression tests; no main/test evaluation')
    sys.setprofile(None)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
