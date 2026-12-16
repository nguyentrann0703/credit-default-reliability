from pathlib import Path
import numpy as np
from sklearn.metrics import roc_curve, precision_recall_curve


def curve_grids(y,p):
    fpr,tpr,_=roc_curve(y,p,drop_intermediate=False)
    precision,recall,_=precision_recall_curve(y,p)
    grid=np.linspace(0,1,1001)
    f=np.unique(fpr)
    t=np.array([tpr[fpr==x].max() for x in f])
    r=np.unique(recall)
    q=np.array([precision[recall==x].max() for x in r])
    return dict(grid=grid,mean_roc=np.interp(grid,f,t),
        mean_pr=q[np.minimum(np.searchsorted(r,grid,side='left'),len(r)-1)],
        fpr=fpr,tpr=tpr,recall=recall,precision=precision)


def make_figure2(prediction, seed_count, branches=('main','uniform'), *, table_name='Table 5', label=None):
    """Build ROC/PR from saved probabilities without fitting or exporting other outputs."""
    import matplotlib.pyplot as plt
    import pandas as pd
    label=label or f'PHÁT TRIỂN — {seed_count} seeds; dev_eval; không phải kết quả chính'
    colors={'lr':'#0072B2','tree':'#D55E00','xgb':'#009E73'}
    styles={'lr':'-','tree':'--','xgb':'-.'}
    curve_rows=[]
    with plt.rc_context({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False}):
        fig,axes=plt.subplots(len(branches),2,figsize=(12,10),layout='constrained',squeeze=False)
        for row,branch in enumerate(branches):
            for model in ['lr','tree','xgb']:
                curves=[]
                g=prediction[prediction.branch.eq(branch)&prediction.model.eq(model)&prediction.variant.eq('raw')]
                for seed,part in g.groupby('seed',sort=True):
                    curve=curve_grids(part.y_true.to_numpy(),part.p_default.to_numpy())
                    curves.append(curve)
                    axes[row,0].plot(curve['fpr'],curve['tpr'],color=colors[model],alpha=.22,lw=.9)
                    axes[row,1].step(curve['recall'],curve['precision'],where='post',color=colors[model],alpha=.22,lw=.9)
                    curve_rows.extend(dict(branch=branch,model=model,seed=int(seed),grid=float(x),roc=float(y),pr=float(z))
                        for x,y,z in zip(curve['grid'],curve['mean_roc'],curve['mean_pr']))
                axes[row,0].plot(curves[0]['grid'],np.mean([c['mean_roc'] for c in curves],axis=0),
                    color=colors[model],ls=styles[model],label=f'{model.upper()} (n={len(curves)})')
                axes[row,1].step(curves[0]['grid'],np.mean([c['mean_pr'] for c in curves],axis=0),where='pre',
                    color=colors[model],ls=styles[model],label=f'{model.upper()} (n={len(curves)})')
            axes[row,0].plot([0,1],[0,1],':',color='.5',lw=.7)
            axes[row,0].set(xlabel='Tỷ lệ dương giả',ylabel='Tỷ lệ dương thật',title=f'{branch}: ROC gốc')
            axes[row,1].set(xlabel='Độ bao phủ (Recall)',ylabel='Độ chính xác (Precision)',title=f'{branch}: PR gốc')
            for ax in axes[row]: ax.set_xlim(0,1);ax.set_ylim(0,1.02);ax.legend(loc='lower right')
        fig.suptitle('Figure 2 — '+label+f'\nNét mờ: từng seed; nét đậm: lưới cố định 1001 điểm; AUC/AP chính ở {table_name}')
    return fig,pd.DataFrame(curve_rows)


def export_research(output,tables,config,*,partition='dev_eval',explanation_root=None,source_run=None):
    """Reusable K13 exports, always labeled with actual source/run and seed quantity."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import pandas as pd
    import shap
    from .data import FEATURES
    from .artifacts import save_json
    output=Path(output)
    source_run=output.name if source_run is None else source_run
    destination=output/'exports';destination.mkdir(exist_ok=True)
    seed_count=len(config.seeds)
    v06=config.spec['protocol_version']=='0.6'
    primary='uniform' if v06 else 'main'
    branch_groups=[('',['uniform']),('supplemental-',['balanced'])] if v06 else [('', ['main','uniform'])]
    test_scored=partition=='test'
    scope='main' if test_scored else 'development_only'
    label=(f'CHÍNH — {seed_count} seeds · tập test' if test_scored else
           f'PHÁT TRIỂN — {seed_count} seeds; dev_eval; không phải kết quả chính')
    shap_label=(f'CHÍNH — {seed_count} seeds · tham chiếu E cố định từ dev_eval'
                if test_scored else label)
    colors={'lr':'#0072B2','tree':'#D55E00','xgb':'#009E73'}
    styles={'lr':'-','tree':'--','xgb':'-.'}
    metrics=tables['metrics']
    measures=['roc_auc','average_precision','brier','ece']
    table56=metrics.groupby(['branch','model','variant'],sort=False)[measures].agg(['mean','std','count'])
    table56.columns=['_'.join(k) for k in table56.columns]
    table56=table56.reset_index()
    table56.insert(0,'source_run',source_run);table56.insert(0,'scope',scope)
    for prefix,branches in branch_groups:
        selected=table56[table56.branch.isin(branches)]
        selected.to_csv(destination/f'{prefix}table5.csv',index=False,float_format='%.17g')
        selected.to_csv(destination/f'{prefix}table6.csv',index=False,float_format='%.17g')
    table7=tables['importance'].groupby(['model','feature'],sort=False).mean_abs_shap.agg(['mean','std','count']).reset_index()
    if not v06:
        table7['rank']=table7.groupby('model')['mean'].rank(method='average',ascending=False)
    table7=table7.sort_values(['model','mean','feature'],ascending=[True,False,True])
    if v06:
        table7['rank']=table7.groupby('model',sort=False).cumcount()+1
    table7.insert(0,'source_run',source_run);table7.insert(0,'scope',scope)
    table7.to_csv(destination/'table7.csv',index=False,float_format='%.17g')
    table8=tables['stability_summary'].copy()
    table8.insert(0,'source_run',source_run);table8.insert(0,'scope',scope)
    table8.to_csv(destination/'table8.csv',index=False,float_format='%.17g')
    tables['importance'].drop_duplicates(['model','seed']).drop(columns=['feature','mean_abs_shap','rank']).to_csv(destination/'stability-flags.csv',index=False)
    tables['reliability'].to_csv(destination/'per-seed-reliability.csv',index=False,float_format='%.17g')
    tables['metrics'].to_csv(destination/'per-seed-metrics.csv',index=False,float_format='%.17g')
    def save(fig,name):
        fig.savefig(destination/f'{name}.png',dpi=160,facecolor='white')
        fig.savefig(destination/f'{name}.svg',facecolor='white')
        plt.close(fig)
    with plt.rc_context({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False}):
        for prefix,branches in branch_groups:
            role=('Primary uniform' if prefix=='' else 'Supplemental balanced') if v06 else ''
            fig,curve_rows=make_figure2(tables['predictions'],seed_count,branches,
                table_name='Supplemental Table 5' if prefix else 'Table 5',label=label)
            fig.suptitle(role+' — '+fig._suptitle.get_text())
            save(fig,prefix+'figure2')
            curve_rows.to_csv(destination/f'{prefix}curve-grids.csv',index=False,float_format='%.17g')
            fig,axes=plt.subplots(len(branches),3,figsize=(16,10),layout='constrained',squeeze=False)
            for row,branch in enumerate(branches):
                for col,variant in enumerate(['raw','platt','isotonic']):
                    ax=axes[row,col]
                    for model in ['lr','tree','xgb']:
                        rel=tables['reliability']
                        rel=rel[rel.branch.eq(branch)&rel.model.eq(model)&rel.variant.eq(variant)]
                        for seed,g in rel.groupby('seed',sort=True):
                            # Empty bins stay NaN gaps; count table preserves all ten bins.
                            x=g.mean_probability.to_numpy(dtype=float);y=g.fraction_default.to_numpy(dtype=float)
                            ax.plot(x,y,color=colors[model],ls=styles[model],marker='o',ms=3,
                                    alpha=.65,label=f'{model.upper()} s{seed}')
                    ax.plot([0,1],[0,1],':',color='.4')
                    ax.set(xlim=(0,1),ylim=(0,1),xlabel='Xác suất trung bình trong khoảng',ylabel='Tỷ lệ vỡ nợ quan sát',title=f'{branch} / {variant}')
                    ax.legend(fontsize=8)
            fig.suptitle(role+' — Figure 3 — '+label+'\n10 khoảng K07; khoảng rỗng là ngắt nét; số khách mỗi khoảng ở per-seed-reliability.csv')
            save(fig,prefix+'figure3')
        for model in ['lr','tree','xgb']:
            root=Path(explanation_root) if explanation_root is not None else output
            path=root/'fits'/f's{config.representative_seed}-{model}-{primary}'/'arrays.npz'
            with np.load(path,allow_pickle=False) as arrays:
                explanation=shap.Explanation(values=arrays['phi'],base_values=arrays['base'],
                    data=arrays['reference_X'],feature_names=FEATURES)
            ax=shap.plots.beeswarm(explanation,max_display=23,show=False,plot_size=(10,10),color_bar_label='Giá trị đặc trưng')
            ax.set_xlabel('SHAP trên xác suất vỡ nợ gốc (class 1)')
            ax.set_title(f'Figure 4 — {model.upper()} — seed {config.representative_seed} chọn trước\n'+shap_label,fontsize=10)
            fig=ax.figure;fig.subplots_adjust(top=.91,bottom=.08,left=.24)
            save(fig,f'figure4-{model}')
        fig,axes=plt.subplots(1,3,figsize=(16,8),layout='constrained')
        for ax,model in zip(axes,['lr','tree','xgb']):
            values=table7[table7.model.eq(model)].head(10).iloc[::-1]
            ax.barh(values.feature,values['mean'],xerr=values['std'].fillna(0),color=colors[model],capsize=2)
            ax.set(xlabel='Trung bình seed của mean |SHAP|',title=model.upper(),xlim=(0,None))
        fig.suptitle('Mức quan trọng — '+shap_label+'\nTop 10 từ Table 7; thanh sai số: ±1 SD giữa seeds (ddof=1), không phải CI')
        save(fig,'importance')
        fig,axes=plt.subplots(5,3,figsize=(12,17),layout='constrained')
        measures_stability=['spearman','jaccard_5','jaccard_10','jaccard_positive_5','jaccard_positive_10']
        seeds=list(config.seeds)
        for col,model in enumerate(['lr','tree','xgb']):
            pairs=tables['stability'][tables['stability'].model.eq(model)]
            for row,measure in enumerate(measures_stability):
                ax=axes[row,col];matrix=np.full((len(seeds),len(seeds)),np.nan)
                for pair in pairs.itertuples():
                    i,j=seeds.index(pair.run_a),seeds.index(pair.run_b)
                    matrix[i,j]=matrix[j,i]=getattr(pair,measure) if getattr(pair,measure) is not None else np.nan
                cmap=plt.get_cmap('cividis').copy();cmap.set_bad('#dddddd')
                im=ax.imshow(matrix,vmin=-1 if measure=='spearman' else 0,vmax=1,cmap=cmap)
                for i in range(len(seeds)):
                    for j in range(len(seeds)):
                        ax.text(j,i,'—' if i==j else 'NA' if not np.isfinite(matrix[i,j]) else f'{matrix[i,j]:.2f}',
                            ha='center',va='center',color='black',fontsize=max(5,10-len(seeds)//2))
                ax.set(xticks=range(len(seeds)),xticklabels=seeds,yticks=range(len(seeds)),yticklabels=seeds,
                       title=f'{model.upper()} / {measure}\n{int(pairs[measure].notna().sum())}/{len(pairs)} cặp hợp lệ')
                ax.tick_params(labelsize=8);fig.colorbar(im,ax=ax,shrink=.7)
        se_note=' Hai seeds: SE=NA.' if seed_count==2 else ''
        fig.suptitle('Figure 5 — '+shap_label+'\nCặp dùng chung seeds; không độc lập. Jackknife SE thăm dò ở Table 8.'+se_note)
        save(fig,'figure5')
    descriptions={
        'figure2':'ROC và PR gốc từng seed và trung bình trên lưới; bảng AUC/AP tính riêng từng seed.',
        'figure3':'Reliability từng seed ở 10 khoảng cố định; mọi khoảng rỗng và số khách giữ trong CSV.',
        'figure4':('Beeswarm có dấu trên cùng 512 khách E, dùng seed đại diện đã định trước.'
                   if test_scored else 'Beeswarm có dấu trên cùng 512 khách E; seed diagnostic chọn trước, không chọn seed tốt nhất.'),
        'figure5':'Ma trận đối xứng tất cả cặp seed sẵn có cho Spearman, Top5/10 fixed và positive.',
        'importance':'Mean seed của mean_E absolute SHAP; thanh sai số ±SD ddof1.'}
    save_json(destination/'export-provenance.json',dict(scope=scope,run_id=source_run,
        protocol_version=config.spec['protocol_version'],primary_branch=primary,
        supplemental_branch='balanced' if v06 else 'uniform',
        seed_count=seed_count,seeds=list(config.seeds),representative_seed=config.representative_seed,
        table7_statistic='mean_seed(mean_E(abs(phi))) and sample SD ddof1',
        descriptions=descriptions,test_scored=test_scored,evaluation_partition=partition,shap_reference_partition='dev_eval'))
    phase='thực nghiệm chính' if test_scored else 'tích hợp phát triển'
    purpose=('RQ1 và RQ2 dùng test đã chấm. RQ3 dùng nền B và tham chiếu E cố định, E lấy từ dev_eval.'
             if test_scored else 'Các số phát triển này chỉ kiểm pipeline, không trả lời RQ.')
    inference=('Bootstrap khách test cho khoảng 95% có điều kiện trên các mô hình đã fit. '
               'Mỗi mô hình có 45 cặp seed phụ thuộc và jackknife SE thăm dò có điều kiện trên B/E.'
               if test_scored else 'Hai seed chỉ có một cặp/mô hình: stability mô tả, jackknife SE không xác định. Bootstrap dev chỉ có điều kiện trên mô hình đã fit.')
    lines=[f"# Báo cáo {phase} v{config.spec['protocol_version']}",'',label,'',f'Run: `{source_run}`; seeds {list(config.seeds)}.',
        purpose,
        '','[Table 5](table5.csv), [Table 6](table6.csv), [Table 7](table7.csv), [Table 8](table8.csv).',
        '',inference,'']
    for name in ['figure2','figure3','figure4-lr','figure4-tree','figure4-xgb','importance','figure5']:
        desc=descriptions['figure4' if name.startswith('figure4') else name]
        lines.extend([f'![{desc}]({name}.png)','',desc,''])
    if v06:
        lines.extend(['Primary uniform: Table 5–8, Figure 2–5 và importance; supplemental balanced: bảng/hình riêng dưới đây.',
            '[Supplemental Table 5](supplemental-table5.csv), [Supplemental Table 6](supplemental-table6.csv).','',
            '![Supplemental balanced raw ROC/PR](supplemental-figure2.png)','',
            '![Supplemental balanced raw/Platt/isotonic reliability](supplemental-figure3.png)',''])
    (destination/'report.md').write_text('\n'.join(lines))


def write_report(output, manifest, metrics, stability):
    lines = ['# CPU preparation run — feasibility only','',
        f"Mode: {manifest['mode']}; protocol remains proposed. Final test scored: {manifest['test_scored']}.",
        f"Elapsed: {manifest['elapsed_seconds']:.2f} seconds; peak process RSS: {manifest['max_rss_bytes']} bytes.",
        '','Metrics are development diagnostics, not scientific findings or a model selection result.','',
        '```csv',metrics.to_csv(index=False).strip(),'```','','```csv',stability.to_csv(index=False).strip(),'```','',
        'Two pilot resamples do not meet the ≥5-seed main requirement. Approximate SHAP uses a tiny fixed panel;',
        'additivity alone does not certify convergence. Isotonic may overfit small calibration samples.',
        'Customer rows/predictions/SHAP values and membership IDs are local artifacts; commit aggregates only.','']
    (Path(output)/'report.md').write_text('\n'.join(lines))
