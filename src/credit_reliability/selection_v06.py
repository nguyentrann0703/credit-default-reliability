"""Zero-fit v0.6 selection from immutable, measured CV570.

The Git evidence at the design base anchors historical context and scores.
All modules transitively used by CV fitting/scoring remain byte-identical;
new config/driver/export modules do not waive a changed fitting dependency.
"""
import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from .artifacts import read_json,object_hash,provenance
from .data import TARGET,sha256
from .split import id_hash
from .tuning import candidates,select

DESIGN_BASE='863cc0617fbda01753a305ed1c914e81614dd7ce'
CV_SOURCE='1da491c2226c5a5f52ec52ebf947bb7e792e4278'
EVIDENCE='results/evidence/pipeline-v04-20261214/'
DEPENDENCIES=[f'src/credit_reliability/{m}.py' for m in
    ('__init__','artifacts','data','split','preprocessing','models','calibration','evaluation','tuning')]+['requirements.lock','pyproject.toml']


def historical(path):
    return subprocess.check_output(['git','show',DESIGN_BASE+':'+path],cwd=Path(__file__).resolve().parents[2])


def fold_splitter(spec):
    tuning=spec['tuning']
    if tuning['random_state']!=spec['cv_seed']:
        raise ValueError('CV seed declarations differ')
    return StratifiedKFold(tuning['cv_folds'],shuffle=tuning['shuffle'],random_state=spec['cv_seed'])


def derive_selection(cv_dir,config,pool,source_hash):
    if config.spec['protocol_version']!='0.6': raise ValueError('v0.6 config required')
    cv=Path(cv_dir).resolve()
    anchor=json.loads(historical(EVIDENCE+'cv-selection.json'))
    context=read_json(cv/'context.json')
    if context!=anchor['context'] or context['provenance']['git_commit']!=CV_SOURCE:
        raise ValueError('Historical context mismatch')
    if read_json(cv/'selection.json')!=anchor: raise ValueError('Historical selection mismatch')
    if (source_hash!=context['source_sha256'] or id_hash(pool.ID)!=context['pool_sha256'] or
        object_hash(pool.to_numpy().tolist())!=context['pool_content_sha256']):
        raise ValueError('Historical data/pool mismatch')
    current=provenance();prior=context['provenance']
    if current['versions']!=prior['versions'] or current['python']!=prior['python']:
        raise ValueError('Historical environment mismatch')
    dependency_hashes={}
    for name in DEPENDENCIES:
        old=prior['source_files'][name];new=current['source_files'][name]
        measured=subprocess.check_output(['git','show',CV_SOURCE+':'+name],cwd=Path(__file__).resolve().parents[2])
        if old!=new or hashlib.sha256(measured).hexdigest()!=old:
            raise ValueError('Changed CV fit/scoring dependency: '+name)
        dependency_hashes[name]=dict(cv_sha256=old,dev_sha256=new)
    for local,tracked in [('candidates.json','cv-candidates.json'),('scores.csv','cv-fold-scores.csv')]:
        if (cv/local).read_bytes()!=historical(EVIDENCE+tracked):
            raise ValueError('Historical scores/summary mismatch')
    summaries=read_json(cv/'candidates.json');grid=candidates(config.spec)
    if len(summaries)!=114 or len(grid)!=114: raise ValueError('Incomplete candidates')
    by_id={r['candidate_id']:r for r in summaries}
    if len(by_id)!=114: raise ValueError('Duplicate candidates')
    scores=pd.read_csv(cv/'scores.csv',float_precision='round_trip').set_index('fit_id')
    paths=list((cv/'folds').glob('*.json'))
    expected_fits=len(grid)*config.spec['tuning']['cv_folds']
    if len(paths)!=expected_fits or len(scores)!=expected_fits or not scores.index.is_unique:
        raise ValueError('Complete CV570 required')
    folds=list(fold_splitter(config.spec).split(pool,pool[TARGET]))
    expected_paths=set()
    for candidate in grid:
        values=[]
        row=by_id.get(candidate['candidate_id'])
        if row is None or any(row[k]!=v for k,v in candidate.items()): raise ValueError('Candidate identity mismatch')
        for fold,(tr,va) in enumerate(folds):
            fit_id=object_hash(dict(cv_id=context['cv_id'],candidate_id=candidate['candidate_id'],fold=fold))
            expected_paths.add(fit_id+'.json');path=cv/'folds'/f'{fit_id}.json'
            if not path.is_file(): raise ValueError('Missing fold checkpoint')
            r=read_json(path)
            if (r.get('record_sha256')!=object_hash({k:v for k,v in r.items() if k!='record_sha256'}) or
                r.get('status')!='complete' or r.get('candidate')!=candidate or r.get('fit_id')!=fit_id or
                r.get('cv_id')!=context['cv_id'] or r.get('fold')!=fold):
                raise ValueError('Invalid checkpoint integrity/identity')
            if (r['train_n']!=len(tr) or r['validation_n']!=len(va) or r['preprocess_samples']!=len(tr) or
                r['train_id_sha256']!=id_hash(pool.iloc[tr].ID) or r['validation_id_sha256']!=id_hash(pool.iloc[va].ID)):
                raise ValueError('Fold/preprocessing mismatch')
            if not r['attempts'] or r['attempts'][-1]['error'] is not None or r['attempts'][-1]['convergence']:
                raise ValueError('Unresolved CV fit')
            expected=scores.loc[fit_id]
            if expected['model']!=candidate['model'] or expected['candidate_index']!=candidate['index'] or expected['fold']!=fold:
                raise ValueError('Score identity mismatch')
            if set(r['scores'])!={'roc_auc','average_precision','brier','ece'} or any(
                type(v) not in (int,float) or not np.isfinite(v) or not 0<=v<=1 or v!=expected[k]
                for k,v in r['scores'].items()): raise ValueError('Invalid checkpoint scores')
            values.append(r['scores'])
        if any(abs(row[k]-np.mean([v[k] for v in values]))>1e-14 for k in values[0]):
            raise ValueError('Candidate aggregate mismatch')
    if {p.name for p in paths}!=expected_paths: raise ValueError('Unexpected checkpoint')
    branches={b:{m:select([r for r in summaries if r['model']==m and r['pay']=='onehot' and r['weight']==b])
        for m in ('lr','tree','xgb')} for b in ('uniform','balanced')}
    result=dict(schema_version='3.0',protocol_version='0.6',status='complete',config_id=config.config_id,
        cv_id=context['cv_id'],cv_fits=expected_fits,new_cv_fits=0,test_scored=False,branches=branches,
        cv_directory=str(cv),context=context,compatibility=dict(design_base=DESIGN_BASE,
        fit_dependencies_byte_equal=True,dependency_hashes=dependency_hashes,
        data_content_checked=True,fold_order_checked=True,historical_grid_checked=True,
        config_change='branch-scoped selection and dev/export semantics; fitting/scoring unchanged',
        current_provenance=current,source_artifacts={n:sha256(cv/n) for n in ('context.json','selection.json','candidates.json','scores.csv')}))
    # Commit/dirty/export-only changes do not alter selection identity.
    identity={k:v for k,v in result.items() if k not in ('compatibility','cv_directory')}
    identity['dependencies']=dependency_hashes
    result['selection_id']=object_hash(identity)
    return result


def validate_selection(selection,config,pool,source_hash):
    expected=derive_selection(selection['cv_directory'],config,pool,source_hash)
    for key in ('schema_version','protocol_version','status','config_id','cv_id','cv_fits','new_cv_fits','test_scored','branches','context','selection_id'):
        if selection.get(key)!=expected[key]: raise ValueError('Selection content/identity mismatch: '+key)
    for key in ('design_base','fit_dependencies_byte_equal','dependency_hashes','source_artifacts'):
        if selection['compatibility'].get(key)!=expected['compatibility'][key]:
            raise ValueError('Selection compatibility mismatch: '+key)
    return expected['compatibility']
