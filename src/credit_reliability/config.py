"""Explicit development authorization, independent of the sealed research specification."""
from dataclasses import dataclass
from pathlib import Path
from .artifacts import read_json, object_hash


@dataclass(frozen=True)
class ResearchConfig:
    mode: str
    seeds: tuple[int,...]
    threads: int
    spec: dict
    bootstrap_n: int = 1000
    representative_seed: int = 1101

    @classmethod
    def read(cls, path):
        value=read_json(path)
        if 'spec_path' in value:
            spec_path=Path(path).parent/value.pop('spec_path')
            value['spec']=read_json(spec_path)
        return cls.from_dict(value)

    @classmethod
    def from_dict(cls,value):
        cfg=cls(**dict(value,seeds=tuple(value['seeds'])))
        s=cfg.spec
        if cfg.mode!='dev' or not 1<=len(cfg.seeds)<=2 or len(set(cfg.seeds))!=len(cfg.seeds):
            raise ValueError('Main/test closed; dev supports one or two distinct resamples')
        if any(type(seed) is not int or seed not in (1101,1102) for seed in cfg.seeds):
            raise ValueError('Only authorized development seeds 1101/1102')
        if type(cfg.threads) is not int or not 1<=cfg.threads<=4 or cfg.bootstrap_n!=1000:
            raise ValueError('Thread/uncertainty budget mismatch')
        if cfg.representative_seed not in cfg.seeds:
            raise ValueError('Preselected diagnostic representative seed must be present')
        if s.get('protocol_version')=='0.6':
            # Full scientific contract, not just a version switch. Dict key order
            # below also protects historical grid index enumeration.
            if object_hash(s)!='1a5200f34efcfd8c97dc2ffd454c90d8ae6928d4fccc66be1cebf6a2d7b39948' or any(
                list(s['tuning'][m])!=keys for m,keys in
                [('lr',['C']),('tree',['max_depth','min_samples_leaf']),('xgb',['max_depth','learning_rate','n_estimators'])]):
                raise ValueError('Unsupported or altered v0.6 protocol')
            if cfg.seeds!=(1101,1102) or cfg.representative_seed!=1101:
                raise ValueError('v0.6 integration requires both ordered dev seeds')
            return cfg
        checks=[s['protocol_version']=='0.4',s['split_seed']==271828,
            s['inner_split_seeds']==[271829,271830],s['train_pool_n']==17872,
            s['role_sizes']==dict(train=18000,calibration=3000,dev_eval=3000,test=6000),
            s['model_seed']==31415,s['cv_seed']==57721,s['explainer_seed']==161803,
            s['tuning']['cv_folds']==5,s['tuning']['shuffle'] is True,
            s['tuning']['random_state']==57721,s['tuning']['early_stopping'] is False,
            s['tuning']['lr']==dict(C=[.01,.1,1,10,100]),
            s['tuning']['tree']==dict(max_depth=[2,3,4],min_samples_leaf=[20,50]),
            s['tuning']['xgb']==dict(max_depth=[2,3],learning_rate=[.05,.1],n_estimators=[100,200]),
            list(s['tuning']['lr'])==['C'],list(s['tuning']['tree'])==['max_depth','min_samples_leaf'],
            list(s['tuning']['xgb'])==['max_depth','learning_rate','n_estimators'],
            s['preprocessing']['pay_order']==['numeric','onehot','hybrid'],
            s['weights']['order']==['uniform','balanced'],
            s['shap']['background_n']==128,s['shap']['reference_n']==512,s['shap']['permutations']==10,
            {k:s['ordered_ids']['B'][k] for k in ('source','small_n','n','first_seed','extra_seed','sha256')}==
                dict(source='train',small_n=32,n=128,first_seed=271833,extra_seed=271933,sha256='163273b5e1c902739464310794d973c6ecf202cc840c7178bc92f23219092d9b'),
            {k:s['ordered_ids']['E'][k] for k in ('source','small_n','n','first_seed','extra_seed','sha256')}==
                dict(source='dev_eval',small_n=128,n=512,first_seed=271834,extra_seed=271934,sha256='02aa7230f0ddaf367a4258a9e47e91c111fc148b6e5a0b35dff03e2ab31e70a9')]
        if not all(checks): raise ValueError('Unsupported or altered v0.4 protocol')
        return cfg

    def to_dict(self):
        return dict(mode=self.mode,seeds=list(self.seeds),threads=self.threads,spec=self.spec,
                    bootstrap_n=self.bootstrap_n,representative_seed=self.representative_seed)

    @property
    def config_id(self): return object_hash(self.to_dict())
