from copy import deepcopy
from pathlib import Path
import pytest
from credit_reliability.config import ResearchConfig
from credit_reliability.artifacts import read_json,save_json
from credit_reliability.data import load,sha256
from credit_reliability.split import research_panels


@pytest.fixture(scope='module')
def real_inputs():
    cfg=ResearchConfig.read('configs/dev-v06.json')
    raw=Path('data/raw/uci_credit_default.xls')
    if not raw.exists(): raw=Path('/Users/nguyentran0703/Downloads/credit-default-reliability/data/raw/uci_credit_default.xls')
    if not raw.exists(): pytest.skip('local official bytes absent')
    return cfg,research_panels(load(raw),cfg.spec)[1],sha256(raw)


def test_saved_cv_derive_six_subset_winners_without_fit(real_inputs,monkeypatch):
    from credit_reliability.selection_v06 import derive_selection,validate_selection
    import credit_reliability.tuning as t
    def forbidden(*a,**kw): raise AssertionError('no new CV or fit')
    monkeypatch.setattr(t,'run_cv',forbidden);monkeypatch.setattr(t,'fit_resolved',forbidden)
    cfg,pool,source=real_inputs
    s=derive_selection('results/runs/cv-v04-20261214',cfg,pool,source)
    assert [[s['branches'][b][m]['index'] for m in ('lr','tree','xgb')] for b in ('uniform','balanced')]==[[8,32,32],[9,33,33]]
    assert s['new_cv_fits']==0 and s['cv_fits']==570
    assert s['compatibility']['fit_dependencies_byte_equal'] is True
    validate_selection(s,cfg,pool,source)
    bad=deepcopy(s);bad['branches']['uniform']['lr']=s['branches']['balanced']['lr']
    with pytest.raises(ValueError): validate_selection(bad,cfg,pool,source)


@pytest.mark.parametrize('mutation', ['missing','score','hash','context','candidate','summary'])
def test_rejects_corrupt_or_partial_cv_before_fit(real_inputs,tmp_path,mutation):
    from credit_reliability.selection_v06 import derive_selection
    import shutil
    original=Path('results/runs/cv-v04-20261214');cv=tmp_path/'cv'
    shutil.copytree(original,cv)
    f=next((cv/'folds').glob('*.json'))
    if mutation=='missing': f.unlink()
    elif mutation in ('score','hash','candidate'):
        d=read_json(f)
        if mutation=='score': d['scores']['roc_auc']=.99
        if mutation=='hash': d['record_sha256']='bad'
        if mutation=='candidate': d['candidate']['weight']='unknown'
        save_json(f,d)
    elif mutation=='context':
        d=read_json(cv/'context.json');d['provenance']['source_files']['src/credit_reliability/models.py']='bad';save_json(cv/'context.json',d)
    else:
        d=read_json(cv/'candidates.json');d[0]['roc_auc']=.99;save_json(cv/'candidates.json',d)
    cfg,pool,source=real_inputs
    with pytest.raises(ValueError): derive_selection(cv,cfg,pool,source)


def test_dependency_mismatch_and_changed_pool_fail_closed(real_inputs,monkeypatch):
    from credit_reliability import selection_v06 as s
    cfg,pool,source=real_inputs
    bad=pool.copy();bad.iloc[0,1]+=1
    with pytest.raises(ValueError): s.derive_selection('results/runs/cv-v04-20261214',cfg,bad,source)
    original=s.provenance
    def changed():
        p=original();p['source_files']['src/credit_reliability/models.py']='changed';return p
    monkeypatch.setattr(s,'provenance',changed)
    with pytest.raises(ValueError,match='dependency'): s.derive_selection('results/runs/cv-v04-20261214',cfg,pool,source)


def test_cv_fold_recipe_reads_spec_values():
    from sklearn.model_selection import StratifiedKFold
    from credit_reliability.selection_v06 import fold_splitter
    spec={'cv_seed':37,'tuning':{'cv_folds':3,'shuffle':True,'random_state':37}}
    splitter=fold_splitter(spec)
    assert isinstance(splitter,StratifiedKFold)
    assert (splitter.n_splits,splitter.shuffle,splitter.random_state)==(3,True,37)
