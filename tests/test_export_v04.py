import numpy as np
import pandas as pd
from credit_reliability.config import ResearchConfig
from credit_reliability.data import FEATURES
from credit_reliability.evaluation import metrics,reliability
from credit_reliability.research import stability_tables
from credit_reliability.reporting import export_research
from credit_reliability.stability import importance_flags


def test_synthetic_export_tables_and_all_actual_plot_files(tmp_path):
    cfg=ResearchConfig.read('configs/dev.json')
    rng=np.random.default_rng(30)
    preds=[];scores=[];bins=[];imps=[]
    for seed in cfg.seeds:
        for model in ['lr','tree','xgb']:
            phi=rng.normal(size=(12,23))*.001
            folder=tmp_path/'fits'/f's{seed}-{model}-main';folder.mkdir(parents=True)
            np.savez(folder/'arrays.npz',phi=phi,base=np.full(12,.5),reference_X=rng.normal(size=(12,23)))
            importance=np.abs(phi).mean(axis=0)
            flags=importance_flags(dict(zip(FEATURES,importance)))
            imps.extend(dict(model=model,seed=seed,feature=f,mean_abs_shap=v,rank=i+1,**flags) for i,(f,v) in enumerate(zip(FEATURES,importance)))
            for branch in ['main','uniform']:
                for variant in ['raw','platt','isotonic']:
                    y=np.arange(12)%2;p=np.linspace(.1,.9,12)
                    context=dict(model=model,seed=seed,branch=branch,variant=variant)
                    preds.extend(dict(**context,row_id=i,y_true=int(a),p_default=b) for i,(a,b) in enumerate(zip(y,p)))
                    scores.append(dict(**context,**metrics(y,p)))
                    bins.extend(dict(**context,**r) for r in reliability(y,p))
    importance=pd.DataFrame(imps)
    pairs,summary=stability_tables(importance)
    export_research(tmp_path,dict(predictions=pd.DataFrame(preds),metrics=pd.DataFrame(scores),
        reliability=pd.DataFrame(bins),importance=importance,stability=pairs,stability_summary=summary),cfg)
    table7=pd.read_csv(tmp_path/'exports'/'table7.csv')
    expected=importance[(importance.model=='lr')&(importance.feature=='AGE')].mean_abs_shap
    row=table7[(table7.model=='lr')&(table7.feature=='AGE')].iloc[0]
    assert np.isclose(row['mean'],expected.mean()) and np.isclose(row['std'],expected.std(ddof=1))
    from PIL import Image
    for name in ['figure2','figure3','figure4-lr','figure4-tree','figure4-xgb','figure5','importance']:
        image=Image.open(tmp_path/'exports'/f'{name}.png')
        assert image.width>=1000 and image.height>=1000
