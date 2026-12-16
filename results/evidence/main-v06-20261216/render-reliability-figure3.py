"""Presentation-only Figure 3 re-render from verified aggregate reliability bins."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

MODELS = ('lr','tree','xgb')
VARIANTS = ('raw','platt','isotonic')
SEEDS = tuple(range(2101,2111))
COLORS = dict(lr='#0072B2',tree='#D55E00',xgb='#009E73')
STYLES = dict(lr='-',tree='--',xgb='-.')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reliability', type=Path, required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if sha(args.reliability)!=args.expected_sha256:
        raise ValueError('Reliability bytes differ from the approved artifact')
    frame=pd.read_csv(args.reliability,float_precision='round_trip')
    if len(frame)!=1800 or set(frame.partition)!={'test'} or set(frame.seed)!=set(SEEDS):
        raise ValueError('Expected test reliability aggregates from the 10-seed run')
    args.output.mkdir(exist_ok=False)
    receipt={}
    for branch,stem,title in (
        ('uniform','figure3','Nhánh chính uniform'),
        ('balanced','supplemental-figure3','Nhánh bổ sung balanced'),
    ):
        fig,axes=plt.subplots(1,3,figsize=(14,5),layout='constrained',sharex=True,sharey=True)
        for variant,ax in zip(VARIANTS,axes,strict=True):
            for model in MODELS:
                part = frame[(frame.branch==branch)&(frame.variant==variant)&(frame.model==model)]
                if len(part)!=100:
                    raise ValueError('Expected ten seeds times ten bins in every model panel')
                for seed,group in part.groupby('seed',sort=True):
                    g=group.sort_values('bin')
                    if g.bin.tolist()!=list(range(10)) or int(g.n.sum())!=6000:
                        raise ValueError('Unexpected reliability bin counts')
                    ax.plot(g.mean_probability,g.fraction_default,
                            color=COLORS[model],ls=STYLES[model],marker='o',ms=2,alpha=.55,lw=1)
            ax.plot([0,1],[0,1],color='.4',ls=':',lw=1)
            ax.set(xlim=(0,1),ylim=(0,1),xlabel='Xác suất dự báo trung bình',title=variant.capitalize())
            ax.grid(alpha=.18)
        axes[0].set_ylabel('Tỷ lệ vỡ nợ quan sát')
        handles=[Line2D([],[],color=COLORS[m],ls=STYLES[m],marker='o',ms=3,label=m.upper()) for m in MODELS]
        handles.append(Line2D([],[],color='.4',ls=':',label='Hiệu chuẩn lý tưởng'))
        axes[-1].legend(handles=handles,loc='upper left',fontsize=8,ncol=2,framealpha=.8)
        fig.suptitle(f'Figure 3 — {title} — 6.000 khách test, 10 seeds\n'
                     'Mỗi đường là một seed. Khoảng K07 rỗng làm ngắt đường.')
        for suffix in ('png','svg'):
            destination=args.output/f'{stem}.{suffix}'
            fig.savefig(destination,dpi=160,facecolor='white')
            receipt[destination.name]=sha(destination)
        plt.close(fig)
    (args.output/'render-receipt.json').write_text(json.dumps(
        dict(input_sha256=sha(args.reliability),script_sha256=sha(Path(__file__)),outputs=receipt,
             scope='presentation_only',plot_points_and_seed_membership_unchanged=True),
        indent=2)+'\n')


if __name__=='__main__':
    main()
