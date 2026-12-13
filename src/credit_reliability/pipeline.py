"""Bounded CPU smoke/pilot only. Main mode is intentionally unavailable."""
import argparse
import hashlib
import importlib.metadata
import itertools
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import time
import warnings

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits, threadpool_info
from .data import FEATURES, TARGET, load, sha256
from .split import partition, subset
from .models import make_models
from .preprocessing import category_diagnostics
from .calibration import fit_calibrators, p_default
from .evaluation import metrics, reliability
from .explainability import explain
from .stability import compare
from .schema import validate_predictions, PREDICTION_COLUMNS
from .reporting import write_report


def run(frame, config, output, source_hash):
    if config['mode'] not in ('smoke','pilot') or not 1<=config['threads']<=4 or not 1<=len(config['seeds'])<=2:
        raise ValueError('Only smoke/pilot with at most 2 resamples and 4 threads authorized')
    caps = {'train_n':2000,'calibration_n':1000,'eval_n':500,'background_n':32,'reference_n':32,'shap_permutations':2}
    if any(not 1<=config[k]<=v for k,v in caps.items()) or len(set(config['seeds'])) != len(config['seeds']):
        raise ValueError('Preparation resource cap exceeded or repeated seeds')
    output = Path(output)
    output.mkdir(parents=True,exist_ok=False)
    started = time.perf_counter()
    roles = partition(frame,config['split_seed'])
    cal = subset(roles['calibration'],config['calibration_n'],config['split_seed']+3)
    evaluation = subset(roles['dev_eval'],config['eval_n'],config['split_seed']+4)
    background = subset(roles['train'],config['background_n'],config['split_seed']+5)
    reference = subset(evaluation,config['reference_n'],config['split_seed']+6)
    # One fixed training pool excludes background; background is train-derived,
    # independent of reference, calibration and final test.
    train_pool = roles['train'][~roles['train'].ID.isin(background.ID)]
    preds, scores, bins, phis, importance, timings, memberships, fit_records, warning_rows = [],[],[],[],[],[],[],[],[]
    for name, part in roles.items():
        for row in part.itertuples():
            memberships.append(dict(run_id='partition',seed=config['split_seed'],row_id=int(row.ID),partition=name,draw_index=0))
    by_model = {m:{} for m in ('lr','tree','xgb')}
    with threadpool_limits(limits=config['threads']):
        pools = threadpool_info()
        for seed in config['seeds']:
            run_id = f'{output.name}-s{seed}'
            # Stratified bootstrap within each class. Paired across models.
            rng = np.random.default_rng(seed)
            chunks = [g.iloc[rng.integers(0,len(g),size=n)] for _,g in train_pool.groupby(TARGET)
                      for n in [int(round(config['train_n']*len(g)/len(train_pool)))]]
            train = pd.concat(chunks)
            for draw, row_id in enumerate(train.ID):
                memberships.append(dict(run_id=run_id,seed=seed,row_id=int(row_id),partition='train_draw',draw_index=draw))
            for name, model in make_models(config['model_seed'],config['threads']).items():
                tick = time.perf_counter()
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter('always')
                    model.fit(train[FEATURES],train[TARGET])
                    fitted = time.perf_counter()
                    variants = fit_calibrators(model,cal[FEATURES],cal[TARGET])
                    calibrated = time.perf_counter()
                    context = dict(run_id=run_id,model=name,seed=seed)
                    for variant, predict in variants.items():
                        prob = predict(evaluation[FEATURES])
                        scores.append(dict(**context,variant=variant,partition='dev_eval',class_id=1,n=len(evaluation),**metrics(evaluation[TARGET],prob)))
                        for row_id,y,p in zip(evaluation.ID,evaluation[TARGET],prob):
                            preds.append(dict(**context,variant=variant,row_id=int(row_id),partition='dev_eval',class_id=1,y_true=int(y),p_default=float(p)))
                        bins.extend(dict(**context,variant=variant,partition='dev_eval',**row) for row in reliability(evaluation[TARGET],prob))
                    phi, base, residual = explain(lambda x:p_default(model,x),background,reference,
                        config['explainer_seed'],config['shap_permutations'])
                    imp = np.abs(phi).mean(axis=0)
                    ranks = rankdata(-imp,method='average')
                    by_model[name][run_id] = dict(zip(FEATURES,imp))
                    for j,feature in enumerate(FEATURES):
                        importance.append(dict(**context,variant='raw',class_id=1,output_space='probability',feature=feature,mean_abs_shap=float(imp[j]),rank=float(ranks[j])))
                        for i,row_id in enumerate(reference.ID):
                            phis.append(dict(**context,variant='raw',class_id=1,row_id=int(row_id),feature=feature,phi=float(phi[i,j]),base_value=float(base[i]),output_space='probability'))
                    parameters = {k:(str(v) if isinstance(v,float) and not np.isfinite(v) else v)
                                  for k,v in model.named_steps['model'].get_params().items()}
                    fit_records.append(dict(**context,parameters=parameters,
                        train_rows=len(train),train_unique_ids=int(train.ID.nunique()),
                        calibration_rows=len(cal),evaluation_rows=len(evaluation),
                        transformed_features=model.named_steps['preprocess'].get_feature_names_out().tolist(),
                        unknown_category_counts={role:category_diagnostics(model.named_steps['preprocess'],part[FEATURES])
                            for role,part in dict(calibration=cal,dev_eval=evaluation,reference=reference).items()},
                        shap_additivity_max_residual=residual))
                    timings.append(dict(**context,fit_seconds=fitted-tick,calibration_seconds=calibrated-fitted,
                        total_seconds=time.perf_counter()-tick,shap_additivity_max_residual=residual))
                    warning_rows.extend(dict(**context,category=w.category.__name__,message=str(w.message)) for w in caught)
    pred_frame = pd.DataFrame(preds)[PREDICTION_COLUMNS]
    validate_predictions(pred_frame,dict(zip(evaluation.ID,evaluation[TARGET])))
    pairs = [dict(model=model,run_a=a,run_b=b,variant='raw',class_id=1,output_space='probability',
                  **compare(runs[a],runs[b])) for model,runs in by_model.items() for a,b in itertools.combinations(runs,2)]
    tables = dict(predictions=pred_frame,metrics=pd.DataFrame(scores),reliability=pd.DataFrame(bins),
        shap_values=pd.DataFrame(phis),importance=pd.DataFrame(importance),stability=pd.DataFrame(pairs),
        timings=pd.DataFrame(timings),splits=pd.DataFrame(memberships))
    # Keep the v1 pilot CSV contract; enriched K12 fields belong to research v2.
    legacy_stability_columns=['model','run_a','run_b','variant','class_id','output_space',
        'spearman','na_reason','rank_tie_count_a','rank_tie_count_b','zero_count_a','zero_count_b',
        'jaccard_5','jaccard_10']
    tables['stability']=pd.DataFrame(pairs,columns=legacy_stability_columns)
    for name,table in tables.items():
        table.to_csv(output/f'{name}.csv',index=False)
    (output/'warnings.json').write_text(json.dumps(warning_rows,indent=2)+'\n')
    (output/'fit_records.json').write_text(json.dumps(fit_records,indent=2,allow_nan=False)+'\n')
    (output/'config.json').write_text(json.dumps(config,sort_keys=True,indent=2)+'\n')
    try:
        commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        dirty = bool(subprocess.check_output(['git','status','--porcelain'],text=True).strip())
    except subprocess.CalledProcessError:
        commit,dirty = 'unavailable',True
    versions = {p:importlib.metadata.version(p) for p in ('numpy','pandas','scipy','scikit-learn','xgboost','shap','xlrd','numba','psutil','threadpoolctl')}
    code_hash = hashlib.sha256(b''.join(p.read_bytes() for p in sorted(Path(__file__).parent.glob('*.py')))).hexdigest()
    manifest = dict(schema_version='1.0',status='complete',mode=config['mode'],protocol_status='proposed',
        protocol_version=config['protocol_version'],config_sha256=sha256(output/'config.json'),
        source_sha256=source_hash,git_commit=commit,git_dirty=dirty,code_sha256=code_hash,
        python=platform.python_version(),platform=platform.platform(),versions=versions,
        threads=config['threads'],threadpools=pools,elapsed_seconds=time.perf_counter()-started,
        max_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if platform.system()=='Darwin' else 1024),
        test_scored=False,test_role='sealed; labels used only for audit/stratification',
        partition_counts={k:len(v) for k,v in roles.items()},
        reference_ids=[int(x) for x in reference.ID],background_ids=[int(x) for x in background.ID],
        calibration_ids=[int(x) for x in cal.ID],evaluation_ids=[int(x) for x in evaluation.ID],
        warnings_count=len(warning_rows),fit_records='fit_records.json',
        artifact_sha256={p.name:sha256(p) for p in sorted(output.iterdir()) if p.is_file()})
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    write_report(output,manifest,pd.DataFrame(scores),pd.DataFrame(pairs))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--data',default='data/raw/uci_credit_default.xls')
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    result = run(load(args.data),config,args.output,sha256(args.data))
    print(json.dumps({k:result[k] for k in ('status','mode','elapsed_seconds','warnings_count','test_scored')}))


if __name__ == '__main__':
    main()
