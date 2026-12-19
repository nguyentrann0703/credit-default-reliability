"""Draw figures from saved results only; nothing is fitted or explained.

stability   Figure 5 from the hash-checked table8.csv
importance  three-panel mean |SHAP| figure from the hash-checked table7.csv
reliability per-model reliability diagrams with clients per bin, from the
            hash-checked bins of the main run (--reliability, kept outside Git)
shap        full 23-feature summary plots from the saved draw-2101 arrays
            (--arrays, kept outside Git; needs the shap package for plotting)
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

EVID = Path('results/evidence/main-v06-20261216')
RELIABILITY_SHA = 'd368a52f9aed2f21a5af8068a9d7dec73834fbd3d4dafae095e646a0924a6812'
RERUN_ID, MAIN_ID = b'main-v06-rerun-20261218-r01/', b'main-v06-20261216-r01/'
MODELS = {'lr': ('LR', '#0072B2'), 'tree': ('Tree', '#D55E00'),
          'xgb': ('XGBoost', '#009E73')}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_rows(name):
    expected = json.loads((EVID / 'provenance.json').read_text())['artifacts_sha256']
    if digest(EVID / name) != expected[name]:
        raise ValueError(f'Hash mismatch: {name}')
    with (EVID / name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def stability(output):
    rows = {(r['model'], r['measure']): r for r in checked_rows('table8.csv')}
    mean = {k: float(r['mean']) for k, r in rows.items()}
    se = {k: float(r['jackknife_se']) for k, r in rows.items()}
    # The positive variant differs from the fixed one only for the tree at k=10,
    # so it gets one hollow marker instead of two duplicate rows.
    differs = [(m, k) for m in MODELS for k in (5, 10)
               if mean[m, f'jaccard_{k}'] != mean[m, f'jaccard_positive_{k}']]
    if differs != [('tree', 10)]:
        raise ValueError('Unexpected positive-variant differences')
    measures = ('spearman', 'jaccard_5', 'jaccard_10')
    fig, ax = plt.subplots(figsize=(4.8, 2.1), layout='constrained')
    style = {'linestyle': 'none', 'markersize': 5.5, 'elinewidth': .9, 'capsize': 2, 'zorder': 3}
    for (model, (name, color)), marker, shift in zip(MODELS.items(), 'os^', (-.2, 0, .2)):
        ax.errorbar([mean[model, k] for k in measures], [i + shift for i in range(3)],
                    xerr=[se[model, k] for k in measures],
                    color=color, marker=marker, label=name, **style)
    key = 'tree', 'jaccard_positive_10'
    ax.errorbar(mean[key], 2.32, xerr=se[key], marker='s', color=MODELS['tree'][1],
                markerfacecolor='white', label='Tree, positive only', **style)
    ax.set_yticks(range(3), ['Spearman', 'Top-5 Jaccard', 'Top-10 Jaccard'])
    ax.set_ylim(2.55, -.45)
    ax.set(xlim=(.3, .95), xlabel='Mean agreement over 45 pairs of draws')
    ax.grid(alpha=.25)
    fig.legend(loc='outside upper center', ncols=4, frameon=False,
               handletextpad=.2, columnspacing=1.2)
    fig.savefig(output / 'figure5-stability.pdf',
                metadata={'CreationDate': None, 'Creator': None})
    plt.close(fig)


def importance(output):
    table = checked_rows('table7.csv')
    fig, axes = plt.subplots(1, 3, figsize=(4.8, 4.5), layout='constrained')
    for ax, (model, (name, color)) in zip(axes, MODELS.items()):
        rows = sorted((r for r in table if r['model'] == model),
                      key=lambda r: int(r['rank']))
        if len({r['feature'] for r in rows}) != 23 or len(rows) != 23:
            raise ValueError('Expected 23 unique features')
        ax.barh(range(23), [float(r['mean']) for r in rows],
                xerr=[float(r['std']) for r in rows], color=color, alpha=.8,
                error_kw={'lw': .7, 'capsize': 1.5})
        ax.set_yticks(range(23), [r['feature'] for r in rows])
        ax.invert_yaxis()
        ax.set_xlim(-.012, .096)
        ax.set_xticks([0, .04, .08])
        ax.set_title(name, fontsize=9)
        ax.grid(axis='x', alpha=.2)
    fig.supxlabel('Mean |SHAP| (probability units)', fontsize=8)
    fig.savefig(output / 'importance-all.pdf',
                metadata={'CreationDate': None, 'Creator': None})
    plt.close(fig)


def reliability(output, path):
    # The rerun differs from the main run only in the run identifier of each row.
    data = path.read_bytes().replace(RERUN_ID, MAIN_ID)
    if hashlib.sha256(data).hexdigest() != RELIABILITY_SHA:
        raise ValueError('Reliability bins differ from the main run')
    bins = {}
    for r in csv.DictReader(data.decode().splitlines()):
        bins.setdefault((r['branch'], r['variant'], r['model']), {}).setdefault(r['seed'], []).append(
            (float(r['mean_probability'] or 'nan'), float(r['fraction_default'] or 'nan'), int(r['n'])))
    for branch in ('uniform', 'balanced'):
        for stem, variants in (('raw', ['raw']), ('calibrated', ['platt', 'isotonic'])):
            fig, axes = plt.subplots(2 * len(variants), 3, figsize=(4.8, 2.5 * len(variants)), sharex=True,
                                     sharey='row', layout='constrained', height_ratios=[3, 1] * len(variants))
            for i, variant in enumerate(variants):
                for j, (model, (name, color)) in enumerate(MODELS.items()):
                    draws = np.array(list(bins[branch, variant, model].values()))
                    if draws.shape != (10, 10, 3) or (draws[..., 2].sum(axis=1) != 6000).any():
                        raise ValueError('Expected ten draws, ten bins and 6,000 clients')
                    top, low = axes[2 * i, j], axes[2 * i + 1, j]
                    for d in draws:
                        d = d[d[:, 2] > 0]
                        top.plot(d[:, 0], d[:, 1], color=color, marker='o', ms=1.6, lw=.7, alpha=.5)
                    top.plot([0, 1], [0, 1], color='.4', ls=':', lw=.9)
                    top.set(xlim=(0, 1), ylim=(0, 1), yticks=[0, .5, 1],
                            title=name if len(variants) == 1 else f'{name}, {variant.capitalize()}')
                    low.bar(np.arange(10) / 10 + .05, draws[..., 2].mean(axis=0), width=.09, color=color, alpha=.8)
                    low.set(yscale='log', ylim=(1, 6000), yticks=[10, 1000])
                    low.set_xticks([0, .5, 1], ['0', '0.5', '1'])
                    top.grid(alpha=.2)
                axes[2 * i, 0].set_ylabel('Observed default rate')
                axes[2 * i + 1, 0].set_ylabel('Clients')
            fig.supxlabel('Mean predicted probability in bin', fontsize=7)
            fig.savefig(output / f'reliability-{branch}-{stem}.pdf', metadata={'CreationDate': None, 'Creator': None})
            plt.close(fig)


def shap_full(output, arrays):
    import shap
    for model, (name, _) in MODELS.items():
        with np.load(arrays / f'{model}-shap-private.npz', allow_pickle=False) as a:
            phi, base, data = a['phi'], a['base'], a['reference_X']
            names = list(a['feature_names'])
        if phi.shape != (512, 23) or data.shape != phi.shape:
            raise ValueError('Unexpected array shape')
        order = sorted(range(23), key=lambda j: (-np.abs(phi[:, j]).mean(), names[j]))
        values = shap.Explanation(values=phi[:, order], base_values=base,
                                  data=data[:, order],
                                  feature_names=[names[j] for j in order])
        np.random.seed(161803)  # vertical jitter of the dots only
        ax = shap.plots.beeswarm(values, max_display=23, order=np.arange(23),
                                 show=False, plot_size=(4.8, 6.6), s=5, alpha=.7,
                                 color_bar_label='Feature value / code')
        ax.set_xlim(-.32, .52)
        ax.set_title(name, fontsize=10, pad=4)
        ax.set_xlabel('SHAP contribution to raw class-1 probability', fontsize=8)
        ax.tick_params(axis='y', labelsize=9)
        ax.tick_params(axis='x', labelsize=8)
        ax.figure.subplots_adjust(left=.27, right=.83, bottom=.09, top=.95)
        ax.figure.savefig(output / f'shap-full-{model}.png', dpi=300)
        plt.close(ax.figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('paper/figures'))
    parser.add_argument('--arrays', type=Path, help='folder with the saved SHAP arrays')
    parser.add_argument('--reliability', type=Path, help='evaluation/reliability.csv of the rerun')
    args = parser.parse_args()
    style = {'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'savefig.facecolor': 'white'}
    with plt.rc_context({**style, 'font.size': 8}):
        stability(args.output)
    with plt.rc_context({**style, 'font.size': 7}):
        importance(args.output)
        if args.reliability:
            reliability(args.output, args.reliability)
    if args.arrays:
        with plt.rc_context({**style, 'font.size': 9}):
            shap_full(args.output, args.arrays)


if __name__ == '__main__':
    main()
