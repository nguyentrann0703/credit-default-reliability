"""Correct Figure 2 only from saved dev predictions; never fit, predict or compute SHAP."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from credit_reliability.reporting import make_figure2


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


def independent_pr(y,p,grid):
    """Threshold counts with ties, independent of sklearn/production curve_grids."""
    order=np.argsort(-p,kind='stable');labels=y[order];prob=p[order]
    ends=np.r_[np.flatnonzero(prob[:-1]!=prob[1:]),len(prob)-1]
    positive=np.cumsum(labels)[ends]
    recall=np.r_[(positive/labels.sum())[::-1],0.]
    precision=np.r_[(positive/(ends+1))[::-1],1.]
    unique=np.unique(recall)
    values=np.array([precision[recall==r].max() for r in unique])
    return values[np.searchsorted(unique,grid,side='left')],recall


def geometry(figure,prediction,grids):
    rows=[]
    for row,branch in enumerate(['main','uniform']):
        lines=figure.axes[2*row+1].lines
        for m,model in enumerate(['lr','tree','xgb']):
            group=prediction[(prediction.branch==branch)&(prediction.model==model)&(prediction.variant=='raw')]
            expected=[];max_error=0.;points=0
            for offset,(seed,g) in enumerate(group.groupby('seed',sort=True)):
                grid=np.linspace(0,1,1001)
                target,recall=independent_pr(g.y_true.to_numpy(),g.p_default.to_numpy(),grid)
                expected.append(target)
                vertices=lines[3*m+offset].get_path().vertices
                a,b=vertices[:-1],vertices[1:]
                horizontal=(a[:,1]==b[:,1])&(a[:,0]!=b[:,0])
                low=np.minimum(a[horizontal,0],b[horizontal,0]);high=np.maximum(a[horizontal,0],b[horizontal,0])
                height=a[horizontal,1];order=np.argsort(high)
                high=high[order];low=low[order];height=height[order]
                valid=(grid>0)&(grid<1)&~np.isclose(grid[:,None],recall[None,:],rtol=0,atol=1e-14).any(axis=1)
                x=grid[valid];idx=np.searchsorted(high,x,side='left')
                assert ((low[idx]<x)&(x<high[idx])).all()
                error=float(np.max(np.abs(height[idx]-target[valid])))
                assert error<1e-12
                max_error=max(max_error,error);points+=len(x)
                csv=grids[(grids.branch==branch)&(grids.model==model)&(grids.seed==seed)]
                np.testing.assert_allclose(csv.pr,target,rtol=0,atol=1e-12)
            mean=lines[3*m+len(expected)]
            np.testing.assert_array_equal(mean.get_xdata(),grid)
            np.testing.assert_allclose(mean.get_ydata(),np.mean(expected,axis=0),rtol=0,atol=1e-12)
            assert (mean.get_ydata()>=np.min(expected,axis=0)-1e-12).all()
            assert (mean.get_ydata()<=np.max(expected,axis=0)+1e-12).all()
            a,b=mean.get_path().vertices[:-1],mean.get_path().vertices[1:]
            horizontal=(a[:,0]!=b[:,0])&(a[:,1]==b[:,1])
            np.testing.assert_allclose(a[horizontal,1],np.mean(expected,axis=0)[1:],rtol=0,atol=1e-12)
            rows.append(dict(branch=branch,model=model,seed_trace_interior_points=points,
                maximum_vertex_error=max_error,mean_grid_points_within_seed_bounds=len(grid)))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dev',type=Path,required=True);parser.add_argument('--cv',type=Path,required=True)
    parser.add_argument('--report-dir',type=Path,required=True)
    args=parser.parse_args()
    def forbid(frame,event,arg):
        if event=='call' and frame.f_code.co_name in ('fit','fit_transform','partial_fit','predict','predict_proba','explain'):
            raise AssertionError('Export-only guard: '+frame.f_code.co_name)
    sys.setprofile(forbid)
    assert not subprocess.check_output(['git','status','--porcelain'],text=True).strip(),'Freeze clean source before export'
    args.report_dir.mkdir(parents=True,exist_ok=False)
    manifest_path=args.dev/'manifest.json'
    manifest=json.loads(manifest_path.read_text())
    assert manifest['test_scored'] is False and manifest['provenance']['git_commit']=='f2728514217a368ff903d6ab45ce99460aeaf47a'
    before={str(p.relative_to(args.dev)):sha(p) for p in args.dev.rglob('*') if p.is_file()}
    cv_before={str(p.relative_to(args.cv)):sha(p) for p in args.cv.rglob('*') if p.is_file()}
    for name,digest in manifest['artifact_sha256'].items(): assert before[name]==digest,name
    for name in ['manifest.json','exports/figure2.png','exports/figure2.svg']:
        shutil.copy2(args.dev/name,args.report_dir/Path(name).name)
    prediction=pd.read_csv(args.dev/'predictions.csv',float_precision='round_trip')
    assert set(prediction.partition)=={'dev_eval'} and set(prediction.seed)=={1101,1102}
    figure,grids=make_figure2(prediction,2)
    grid_bytes=grids.to_csv(index=False,float_format='%.17g').encode()
    assert grid_bytes==(args.dev/'exports/curve-grids.csv').read_bytes(),'Numeric grids must stay byte-identical'
    numerical=geometry(figure,prediction,grids)
    corrected=args.report_dir/'corrected';corrected.mkdir()
    figure.savefig(corrected/'figure2.png',dpi=160,facecolor='white')
    figure.savefig(corrected/'figure2.svg',facecolor='white')
    plt.close(figure)
    source=Path('src/credit_reliability/reporting.py')
    old_source=subprocess.check_output(['git','show','5936dc1cdc4f666b0a1304a54fd83406c9594b5b:'+str(source)])
    record=dict(correction_id='figure2-I1-20261214',scope='development_only',reason='descending recall seed traces require post steps; ascending mean grid retains pre',
        original_measured_source=manifest['provenance']['git_commit'],original_cv_source='1da491c2226c5a5f52ec52ebf947bb7e792e4278',
        exporter_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        old_exporter_sha256=hashlib.sha256(old_source).hexdigest(),new_exporter_sha256=sha(source),
        original_manifest_sha256=before['manifest.json'],new_real_data_fits=0,new_predictions=0,new_shap_computations=0,
        numeric_geometry=numerical,script_sha256=sha(__file__),
        figures={f'exports/{name}':dict(old_sha256=before[f'exports/{name}'],new_sha256=sha(corrected/name)) for name in ['figure2.png','figure2.svg']})
    for name in ['figure2.png','figure2.svg']: shutil.copy2(corrected/name,args.dev/'exports'/name)
    sidecar=args.dev/'corrections'/'figure2-I1.json';sidecar.parent.mkdir(exist_ok=True)
    save(sidecar,record)
    for name,value in record['figures'].items(): manifest['artifact_sha256'][name]=value['new_sha256']
    manifest['artifact_sha256']['corrections/figure2-I1.json']=sha(sidecar)
    manifest['export_corrections']=[dict(path='corrections/figure2-I1.json',sha256=sha(sidecar))]
    save(manifest_path,manifest)
    after={str(p.relative_to(args.dev)):sha(p) for p in args.dev.rglob('*') if p.is_file()}
    changed={name for name in before if before[name]!=after[name]}
    assert changed=={'manifest.json','exports/figure2.png','exports/figure2.svg'}
    assert set(after)-set(before)=={'corrections/figure2-I1.json'}
    assert cv_before=={str(p.relative_to(args.cv)):sha(p) for p in args.cv.rglob('*') if p.is_file()}
    assert manifest['provenance']==json.loads((args.report_dir/'manifest.json').read_text())['provenance']
    audit=dict(status='passed',changed_existing_dev_files=sorted(changed),unchanged_dev_files=len(before)-len(changed),
        unchanged_cv_files=len(cv_before),new_real_data_fits=0,new_predictions=0,new_shap_computations=0,
        unchanged_hashes={name:digest for name,digest in before.items() if name not in changed},cv_hashes=cv_before)
    save(args.report_dir/'immutability.json',audit)
    save(args.report_dir/'correction.json',record)
    sys.setprofile(None)
    print(json.dumps({k:v for k,v in audit.items() if k not in ('unchanged_hashes','cv_hashes')},indent=2))


if __name__=='__main__': main()
