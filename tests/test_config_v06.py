from copy import deepcopy
import pytest
from credit_reliability.config import ResearchConfig


def test_v06_runs_only_authorized_dev_with_full_budgets():
    cfg=ResearchConfig.read('configs/dev-v06.json')
    assert cfg.spec['protocol_version']=='0.6'
    assert cfg.seeds==(1101,1102) and cfg.bootstrap_n==1000
    assert cfg.spec['branches']['uniform']['shap'] is True
    assert cfg.spec['branches']['balanced']['shap'] is False
    assert ResearchConfig.from_dict(cfg.to_dict()).config_id==cfg.config_id


@pytest.mark.parametrize('field,value', [('mode','main'),('mode','test'),('seeds',[2101]),('seeds',[1101,1101]),('threads',5),('bootstrap_n',999)])
def test_v06_rejects_unauthorized_execution(field,value):
    d=ResearchConfig.read('configs/dev-v06.json').to_dict();d[field]=value
    with pytest.raises(ValueError): ResearchConfig.from_dict(d)


@pytest.mark.parametrize('path,value', [('split_seed',271829),('train_pool_n',17871),('shap.background_n',32),('shap.reference_n',128),('shap.permutations',5),('calibration.platt_C',1),('weights.xgb_scale_pos_weight',2),('branches.balanced.shap',True)])
def test_v06_rejects_scientific_config_mutation(path,value):
    d=deepcopy(ResearchConfig.read('configs/dev-v06.json').to_dict());target=d['spec']
    keys=path.split('.')
    for k in keys[:-1]: target=target[k]
    target[keys[-1]]=value
    with pytest.raises(ValueError): ResearchConfig.from_dict(d)


def test_legacy_cli_cannot_replay_cv_with_v06_config(tmp_path):
    import subprocess,sys,os
    p=subprocess.run([sys.executable,'-m','credit_reliability.research','cv','--config','configs/dev-v06.json',
        '--data',str(tmp_path/'missing.xls'),'--output',str(tmp_path/'run')],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH='src'))
    assert p.returncode!=0 and 'research_v06' in p.stderr and 'FileNotFoundError' not in p.stderr
    assert not (tmp_path/'run').exists()
