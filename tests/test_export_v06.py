import numpy as np
import pandas as pd
from credit_reliability.config import ResearchConfig
from credit_reliability.data import FEATURES
from credit_reliability.evaluation import metrics,reliability
from credit_reliability.research import stability_tables
from credit_reliability.reporting import export_research
from credit_reliability.stability import importance_flags


def test_synthetic_export_tables_and_all_actual_plot_files(tmp_path,monkeypatch):
    from matplotlib.figure import Figure
    plotted=[]
    original_save=Figure.savefig
    def capture(figure,path,*args,**kwargs):
        if str(path).endswith('figure2.png'):
            table = 'Supplemental Table 5' if 'supplemental-' in str(path) else 'Table 5'
            assert figure._suptitle.get_text().endswith(f'AUC/AP chính ở {table}')
            plotted.extend([[line for line in ax.lines] for ax in figure.axes])
        return original_save(figure,path,*args,**kwargs)
    monkeypatch.setattr(Figure,'savefig',capture)
    cfg=ResearchConfig.read('configs/dev-v06.json')
    rng=np.random.default_rng(30)
    preds=[];scores=[];bins=[];imps=[]
    for seed in cfg.seeds:
        for model in ['lr','tree','xgb']:
            phi=rng.normal(size=(12,23))*.001
            for feature, value in [('PAY_6', .25), ('PAY_0', .25), ('BILL_AMT1', 0.), ('AGE', 0.)]:
                phi[:, FEATURES.index(feature)] = value
            folder=tmp_path/'fits'/f's{seed}-{model}-uniform';folder.mkdir(parents=True)
            np.savez(folder/'arrays.npz',phi=phi,base=np.full(12,.5),reference_X=rng.normal(size=(12,23)))
            importance=np.abs(phi).mean(axis=0)
            flags=importance_flags(dict(zip(FEATURES,importance)))
            imps.extend(dict(model=model,seed=seed,feature=f,mean_abs_shap=v,rank=i+1,**flags) for i,(f,v) in enumerate(zip(FEATURES,importance)))
            for branch in ['uniform','balanced']:
                for variant in ['raw','platt','isotonic']:
                    y=np.array([0,1,0,1,0,0])
                    p=np.array([.1,.4,.4,.9,.4,.1] if seed==1101 else [.1,.3,.3,.8,.1,.3])
                    context=dict(model=model,seed=seed,branch=branch,variant=variant)
                    preds.extend(dict(**context,row_id=i,y_true=int(a),p_default=b) for i,(a,b) in enumerate(zip(y,p)))
                    scores.append(dict(**context,**metrics(y,p)))
                    bins.extend(dict(**context,**r) for r in reliability(y,p))
    importance=pd.DataFrame(imps).sort_values('feature', ascending=False)
    pairs,summary=stability_tables(importance)
    export_research(tmp_path,dict(predictions=pd.DataFrame(preds),metrics=pd.DataFrame(scores),
        reliability=pd.DataFrame(bins),importance=importance,stability=pairs,stability_summary=summary),cfg)
    table7=pd.read_csv(tmp_path/'exports'/'table7.csv')
    lr = table7[table7.model == 'lr']
    assert list(lr.head(2)[['feature', 'rank']].itertuples(index=False, name=None)) == [('PAY_0', 1), ('PAY_6', 2)]
    assert list(lr.tail(2)[['feature', 'rank']].itertuples(index=False, name=None)) == [('AGE', 22), ('BILL_AMT1', 23)]
    expected=importance[(importance.model=='lr')&(importance.feature=='AGE')].mean_abs_shap
    row=table7[(table7.model=='lr')&(table7.feature=='AGE')].iloc[0]
    assert np.isclose(row['mean'],expected.mean()) and np.isclose(row['std'],expected.std(ddof=1))
    from PIL import Image
    for name in ['figure2','figure3','figure4-lr','figure4-tree','figure4-xgb','figure5','importance']:
        image=Image.open(tmp_path/'exports'/f'{name}.png')
        assert image.width>=1000 and image.height>=1000
    # Inspect actual Line2D step vertices, not the drawstyle string.
    from credit_reliability.reporting import curve_grids
    for lines in (plotted[1],):
        for start in (0,3,6):
            expected=[]
            for offset,seed in enumerate(cfg.seeds):
                part=pd.DataFrame(preds)
                part=part[(part.branch=='uniform')&(part.model=='lr')&(part.variant=='raw')&(part.seed==seed)]
                curve=curve_grids(part.y_true.to_numpy(),part.p_default.to_numpy())
                expected.append(curve['mean_pr'])
                vertices=lines[start+offset].get_path().vertices
                for i,g in enumerate(curve['grid'][1:-1],start=1):
                    if np.any(np.isclose(g,curve['recall'],rtol=0,atol=1e-14)): continue
                    segments=[a[1] for a,b in zip(vertices[:-1],vertices[1:])
                              if a[1]==b[1] and min(a[0],b[0])<g<max(a[0],b[0])]
                    assert segments and np.allclose(segments,curve['mean_pr'][i],rtol=0,atol=1e-12)
            mean=lines[start+2]
            np.testing.assert_array_equal(mean.get_xdata(),curve['grid'])
            np.testing.assert_allclose(mean.get_ydata(),np.mean(expected,axis=0),rtol=0,atol=1e-12)
            assert np.all(mean.get_ydata()>=np.min(expected,axis=0)-1e-12)
            assert np.all(mean.get_ydata()<=np.max(expected,axis=0)+1e-12)
            vertices=mean.get_path().vertices
            a,b=vertices[:-1],vertices[1:]
            horizontal=(a[:,0]!=b[:,0])&(a[:,1]==b[:,1])
            # Ascending pre-step intervals must use the ordinate at the right grid point.
            np.testing.assert_allclose(a[horizontal,1],np.mean(expected,axis=0)[1:],rtol=0,atol=1e-12)

    assert set(pd.read_csv(tmp_path/'exports'/'table5.csv').branch)=={'uniform'}
    assert set(pd.read_csv(tmp_path/'exports'/'supplemental-table5.csv').branch)=={'balanced'}
    assert set(pd.read_csv(tmp_path/'exports'/'table6.csv').variant)=={'raw','platt','isotonic'}
    assert (tmp_path/'exports'/'supplemental-figure3.png').exists()
