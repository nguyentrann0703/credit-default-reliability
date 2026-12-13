"""Independent no-fit verifier: reconstruct raw roles/splits, inspect saved OOF."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.model_selection import train_test_split, StratifiedKFold, StratifiedGroupKFold

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ih(v): return hashlib.sha256(np.array(v,dtype='<i8').tobytes()).hexdigest()
def strict(p):
    def reject(s): raise ValueError(s)
    def pairs(items):
        d={}
        for k,v in items:
            assert k not in d
            d[k]=v
        return d
    return json.loads(Path(p).read_text(),parse_constant=reject,object_pairs_hook=pairs)

def measure(y,p):
    assert p.dtype==np.dtype('float64')
    assert np.isfinite(p).all() and np.all((0<=p)&(p<=1))
    n1=int(y.sum()); n0=len(y)-n1
    auc=(rankdata(p)[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
    order=np.argsort(-p,kind='stable'); yy=y[order]; pp=p[order]
    ends=np.r_[np.flatnonzero(pp[:-1]!=pp[1:]),len(pp)-1]
    tp=np.cumsum(yy)[ends]; precision=tp/(ends+1)
    ap=np.sum(np.diff(np.r_[0,tp])/n1*precision)
    ece=0.
    for b in range(10):
        # Exact repo boundary convention: multiplication then integer binning.
        take=(p*10>=b)&((p*10<b+1) if b<9 else (p<=1))
        if take.any(): ece+=take.sum()/len(y)*abs(p[take].mean()-y[take].mean())
    return dict(roc_auc=float(auc),average_precision=float(ap),brier=float(np.dot(p-y,p-y)/len(y)),ece=float(ece))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--repo',type=Path,required=True)
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--runner',type=Path,help='Exact runner that generated config.runner_sha256; defaults to OUT/runner.py if present, otherwise sibling runner.py')
    parser.add_argument('--original-manifest',type=Path,help='Optional historical manifest, for an explicit correction audit record')
    a=parser.parse_args(); out=a.out
    checks=[]
    def check(label,condition):
        assert condition,label
        checks.append(label)
    cfg=strict(out/'config.json'); spec=strict(a.repo/'configs/experiment.json')
    check('official XLS SHA',sha(a.raw)==cfg['raw_sha256']=='30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933')
    for rel,h in cfg['source_hashes'].items(): check('unchanged source '+rel,sha(a.repo/rel)==h)
    check('unchanged declarative config',sha(a.repo/'configs/experiment.json')==cfg['config_sha256'])
    runner_path=a.runner or (out/'runner.py' if (out/'runner.py').exists() else Path(__file__).with_name('runner.py'))
    check('executed runner hash',sha(runner_path)==cfg['runner_sha256'])
    # Independent allowlist: no runner imports, directory enumeration or OS metadata.
    scientific={'config.json','roles-private.json','pool-private.csv','assignments-private.csv',
        'predictions-private.csv','fold-audit.csv','fold-metrics.csv','fold-summary.csv',
        'aggregate-oof.csv','deltas.csv','timings.json'}
    scientific.update(f'preprocess-{mode}-{model}-{fold}.json' for mode in ['row','group'] for model in ['lr','tree','xgb'] for fold in range(5))
    manifest={name:h for name,h in strict(out/'artifact-hashes.json').items() if not name.startswith('.')}
    check('manifest has exactly scientific outputs',set(manifest)==scientific)
    for name,h in manifest.items(): check('artifact hash '+name,sha(out/name)==h)
    for name in scientific:
        if name.endswith('.json'): strict(out/name)
    correction=None
    if a.original_manifest:
        old=strict(a.original_manifest)
        check('manifest correction preserves scientific hashes',all(old.get(name)==h for name,h in manifest.items()))
        correction=dict(original_manifest_sha256=sha(a.original_manifest),corrected_manifest_sha256=sha(out/'artifact-hashes.json'),removed_non_scientific_entries=sorted(set(old)-set(manifest)),measured_files_changed=False)
    df=pd.read_excel(a.raw,sheet_name='Data',header=1,engine='xlrd')
    features=list(df.columns[1:-1]); target=df.columns[-1]
    dev,test=train_test_split(df,test_size=.2,stratify=df[target],random_state=271828)
    train,held=train_test_split(dev,test_size=.25,stratify=dev[target],random_state=271829)
    cal,eval_=train_test_split(held,test_size=.5,stratify=held[target],random_state=271830)
    first,_=train_test_split(train,train_size=32,stratify=train[target],random_state=271833)
    remain=train.loc[~train.ID.isin(first.ID)]
    extra,_=train_test_split(remain,train_size=96,stratify=remain[target],random_state=271933)
    B=pd.concat([first,extra]); pool=train.loc[~train.ID.isin(B.ID)].reset_index(drop=True)
    check('nested B128 hash',ih(B.ID)==spec['ordered_ids']['B']['sha256']==cfg['B_sha256'])
    check('pool order/hash/size',len(pool)==17872 and ih(pool.ID)==cfg['pool_sha256'])
    roles=strict(out/'roles-private.json')
    for key,value in [('train',train),('calibration',cal),('dev_eval',eval_),('test',test),('B',B)]: check('role order '+key,roles[key]==value.ID.tolist())
    excluded=set(cal.ID)|set(eval_.ID)|set(test.ID)|set(B.ID)
    check('pool excludes calibration dev test B (E subset dev)',not set(pool.ID)&excluded)
    # Own dictionary factorization in first appearance order, no runner imports.
    mapping={}; code=[]; hashes=[]
    for vals in pool[features].itertuples(index=False,name=None):
        if vals not in mapping:
            mapping[vals]=len(mapping); hashes.append(ih(vals))
        code.append(mapping[vals])
    code=np.array(code,dtype=np.int64)
    check('17850 unique tuple groups no hash collisions',len(mapping)==len(set(hashes))==17850)
    check('22 duplicate groups 44 rows 6 mixed groups',int((pd.Series(code).value_counts()>1).sum())==22 and int((pool.assign(g=code).groupby('g')[target].nunique()>1).sum())==6)
    private=pd.read_csv(out/'pool-private.csv',float_precision='round_trip')
    check('private pool preserves all raw rows',private[['ID',*features,target]].equals(pool[['ID',*features,target]]))
    check('integer codes and canonical hashes',np.array_equal(private.group_code,code) and private.group_hash.tolist()==[hashes[c] for c in code])
    assignments=pd.read_csv(out/'assignments-private.csv')
    audit=pd.read_csv(out/'fold-audit.csv')
    predictions=pd.read_csv(out/'predictions-private.csv',float_precision='round_trip',dtype={'p_default':np.float64})
    check('OOF count/uniqueness',len(predictions)==17872*6 and not predictions.duplicated(['mode','model','row_id']).any())
    check('prediction IDs no excluded role',not set(predictions.row_id)&excluded)
    folds=pd.read_csv(out/'fold-metrics.csv',float_precision='round_trip')
    summary=pd.read_csv(out/'fold-summary.csv',float_precision='round_trip')
    oof=pd.read_csv(out/'aggregate-oof.csv',float_precision='round_trip')
    deltas=pd.read_csv(out/'deltas.csv',float_precision='round_trip')
    max_error=0.
    def close(actual,expected,label):
        nonlocal max_error
        err=abs(float(actual)-float(expected)); max_error=max(max_error,err)
        check(label,err<1e-12)
    recomputed=[]
    for mode,splitter in [('row',StratifiedKFold(5,shuffle=True,random_state=57721)),('group',StratifiedGroupKFold(5,shuffle=True,random_state=57721))]:
        splits=splitter.split(pool[features],pool[target],groups=code) if mode=='group' else splitter.split(pool[features],pool[target])
        seen=[]
        for fold,(tr,va) in enumerate(splits):
            seen.extend(va.tolist())
            record=audit.loc[(audit['mode']==mode)&(audit.fold==fold)].iloc[0]
            ass=assignments.loc[(assignments['mode']==mode)&(assignments.fold==fold)]
            check(f'fold assignment {mode}/{fold}',ass.row_id.tolist()==pool.iloc[va].ID.tolist() and ass.pool_index.tolist()==va.tolist() and np.array_equal(ass.group_code,code[va]) and ass.group_hash.tolist()==[hashes[c] for c in code[va]])
            shared=set(code[tr])&set(code[va])
            if mode=='group': check(f'group disjoint {fold}',not shared)
            expected=dict(train_n=len(tr),validation_n=len(va),train_positive=int(pool.iloc[tr][target].sum()),validation_positive=int(pool.iloc[va][target].sum()),train_groups=len(set(code[tr])),validation_groups=len(set(code[va])),shared_groups=len(shared),affected_train_rows=int(np.isin(code[tr],list(shared)).sum()),affected_validation_rows=int(np.isin(code[va],list(shared)).sum()),train_id_sha256=ih(pool.iloc[tr].ID),validation_id_sha256=ih(pool.iloc[va].ID))
            for k,v in expected.items(): check(f'audit {mode}/{fold}/{k}',record[k]==v)
            for model in ['lr','tree','xgb']:
                g=predictions.loc[(predictions['mode']==mode)&(predictions.model==model)&(predictions.fold==fold)]
                check(f'heldout class1 aligned {mode}/{model}/{fold}',g.row_id.tolist()==pool.iloc[va].ID.tolist() and g.y.tolist()==pool.iloc[va][target].tolist() and not set(g.row_id)&set(pool.iloc[tr].ID))
                values=measure(g.y.to_numpy(),g.p_default.to_numpy())
                saved=folds.loc[(folds['mode']==mode)&(folds.model==model)&(folds.fold==fold)].iloc[0]
                for k,v in values.items(): close(saved[k],v,f'fold metric {mode}/{model}/{fold}/{k}')
                recomputed.append(dict(mode=mode,model=model,fold=fold,**values))
                pre=strict(out/f'preprocess-{mode}-{model}-{fold}.json')
                numeric=[c for c in features if c not in ['SEX','EDUCATION','MARRIAGE']]
                check(f'preprocessor fold only {mode}/{model}/{fold}',pre['n_samples_seen']==len(tr) and pre['train_id_sha256']==ih(pool.iloc[tr].ID) and pre['numeric_columns']==numeric and np.allclose(pre['mean'],pool.iloc[tr][numeric].mean(),atol=1e-9,rtol=1e-13) and np.allclose(pre['variance'],pool.iloc[tr][numeric].var(ddof=0),atol=1e-9,rtol=1e-13) and all(pre['categories'][c]==sorted(pool.iloc[tr][c].unique().tolist()) for c in ['SEX','EDUCATION','MARRIAGE']))
        check(f'every ID once heldout {mode}',sorted(seen)==list(range(17872)))
    r=pd.DataFrame(recomputed)
    for mode in ['row','group']:
        for model in ['lr','tree','xgb']:
            foldr=r.loc[(r['mode']==mode)&(r.model==model)]
            sr=summary.loc[(summary['mode']==mode)&(summary.model==model)].iloc[0]
            pr=predictions.loc[(predictions['mode']==mode)&(predictions.model==model)]
            check(f'full OOF pool {mode}/{model}',len(pr)==17872 and set(pr.row_id)==set(pool.ID))
            ov=measure(pr.y.to_numpy(),pr.p_default.to_numpy())
            oo=oof.loc[(oof['mode']==mode)&(oof.model==model)].iloc[0]
            for k,v in ov.items():
                close(sr[k+'_mean'],foldr[k].mean(),f'mean {mode}/{model}/{k}')
                close(sr[k+'_sd'],foldr[k].std(ddof=1),f'SD {mode}/{model}/{k}')
                close(oo[k],v,f'OOF {mode}/{model}/{k}')
    for _,d in deltas.iterrows():
        table=summary if d.estimand=='mean_fold' else oof; suffix='_mean' if d.estimand=='mean_fold' else ''
        sub=table.loc[table.model==d.model].set_index('mode')
        for k in ['roc_auc','average_precision','brier','ece']: close(d[k],sub.loc['group',k+suffix]-sub.loc['row',k+suffix],f'delta {d.model}/{d.estimand}/{k}')
    logs=[json.loads(line) for line in (out/'fit-log.jsonl').read_text().splitlines()]
    begins=[l for l in logs if l['status']=='started']; done=[l for l in logs if l['status']=='completed']
    check('exactly 30 attempts/completions no retry',len(begins)==len(done)==30 and all(l['attempt']==1 for l in logs) and cfg['completed_fits']==30 and cfg['retries']==cfg['failed_fits']==0)
    check('all expected fit keys',len({(l['mode'],l['model'],l['fold']) for l in done})==30)
    check('all saved probabilities float64 class1',all(l['probability_dtype']=='float64' and l['classes']==[0,1] for l in done))
    check('warning accounting',sum(len(l['warnings']) for l in done)==cfg['warnings'])
    check('actual estimator params matched',cfg['actual_params']==spec['duplicate_profile_diagnostic']['estimator_params_benchmark'])
    check('threads <=4',all(t['num_threads']<=4 for t in cfg['threadpools']))
    result=dict(status='passed',checks_passed=len(checks),checks=checks,max_metric_absolute_error=max_error,completed_fits=30,retries=0,warnings=cfg['warnings'],test_scoring=False,verifier_sha256=sha(__file__),independence='No runner or repository metric/split/group functions imported; raw XLS and saved artifacts reconstructed; AUC ranks/AP threshold sums/Brier dot product/ECE explicit bins.',limitations='No refit/replay of fitted probabilities; preprocessing statistics and no-leak identity checks verify saved evidence plus source inspection.')
    result.update(executed_runner_sha256=sha(runner_path),current_sibling_runner_sha256=sha(Path(__file__).with_name('runner.py')) if Path(__file__).with_name('runner.py').exists() else None,artifact_manifest_sha256=sha(out/'artifact-hashes.json'),fit_log_sha256=sha(out/'fit-log.jsonl'),manifest_correction=correction,new_fits=0,new_predictions=0)
    (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
