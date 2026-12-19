"""English, presentation-only re-render of Figures 2, 3, 5 and the importance plot.

Inputs are saved v0.6 aggregates only (curve grids, reliability bins, Table 7,
Table 8, stability flags), each checked against its recorded SHA256. No model
is fitted or scored and no metric, CI or stability value is recomputed.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

EVID = Path('results/evidence/main-v06-20261216')
PINNED = {  # report/manifest.json and evidence provenance.json figure3_input
    'curve': '40382e3f170c384306fba811ac7ce34d44a4e175ba691fa7708ca7603ecfccef',
    'supp_curve': '4385dcc0d1a09be93fcad035e949b421b2d14e0ae3777d5c164df7e3af90314f',
    'reliability': 'd368a52f9aed2f21a5af8068a9d7dec73834fbd3d4dafae095e646a0924a6812',
}
MODELS = ('lr', 'tree', 'xgb')
NAME = dict(lr='LR', tree='Tree', xgb='XGBoost')
COLORS = dict(lr='#0072B2', tree='#D55E00', xgb='#009E73')
STYLES = dict(lr='-', tree='--', xgb='-.')
SEEDS = list(range(2101, 2111))


def rows(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'SHA256 mismatch: {path}')
    return list(csv.DictReader(io.StringIO(data.decode())))


def save(fig, out, stem):
    fig.savefig(out / f'{stem}.pdf', metadata={'CreationDate': None, 'Creator': None})
    plt.close(fig)


def figure2(grid, out, stem, prevalence):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), layout='constrained')
    for m in MODELS:
        curves = {}
        for s in SEEDS:
            part = [r for r in grid if r['model'] == m and int(r['seed']) == s]
            if len(part) != 1001:
                raise ValueError('expected 1001 grid points per seed')
            x = np.array([float(r['grid']) for r in part])
            curves.setdefault('roc', []).append([float(r['roc']) for r in part])
            curves.setdefault('pr', []).append([float(r['pr']) for r in part])
        for ax, key in zip(axes, ('roc', 'pr')):
            for c in curves[key]:
                ax.plot(x, c, color=COLORS[m], lw=.5, alpha=.25)
            ax.plot(x, np.mean(curves[key], axis=0), color=COLORS[m], ls=STYLES[m], lw=1.8,
                    label=f'{NAME[m]} (grid mean of 10 seeds)')
    axes[0].plot([0, 1], [0, 1], color='.5', ls=':', lw=1, label='Chance')
    axes[1].axhline(prevalence, color='.5', ls=':', lw=1, label=f'Test prevalence ({prevalence:.4f})')
    axes[0].set(xlabel='False positive rate', ylabel='True positive rate', title='ROC (raw scores)')
    axes[1].set(xlabel='Recall', ylabel='Precision', title='Precision-recall (raw scores)')
    for ax in axes:
        ax.set(xlim=(0, 1), ylim=(0, 1.01)); ax.grid(alpha=.2); ax.legend(fontsize=8, loc='best')
    save(fig, out, stem)


def figure3(rel, out, stem, branch):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), layout='constrained', sharey=True)
    for v, ax in zip(('raw', 'platt', 'isotonic'), axes):
        for m in MODELS:
            for s in SEEDS:
                g = sorted((r for r in rel if (r['branch'], r['variant'], r['model'], int(r['seed']))
                            == (branch, v, m, s) and int(r['n']) > 0), key=lambda r: int(r['bin']))
                ax.plot([float(r['mean_probability']) for r in g], [float(r['fraction_default']) for r in g],
                        color=COLORS[m], ls=STYLES[m], marker='o', ms=2, lw=.9, alpha=.55)
            ax.plot([], [], color=COLORS[m], ls=STYLES[m], marker='o', ms=3, label=NAME[m])
        ax.plot([0, 1], [0, 1], color='.4', ls=':', lw=1, label='Perfect calibration')
        ax.set(xlim=(0, 1), ylim=(0, 1), title=v.capitalize(), xlabel='Mean predicted probability in bin')
        ax.grid(alpha=.2)
    axes[0].set_ylabel('Observed default fraction in bin')
    axes[0].legend(fontsize=8, loc='upper left')
    save(fig, out, stem)


def importance(t7, out):
    fig, axes = plt.subplots(1, 3, figsize=(12, 6.2), layout='constrained', sharex=True)
    for m, ax in zip(MODELS, axes):
        part = sorted((r for r in t7 if r['model'] == m), key=lambda r: int(r['rank']))
        y = np.arange(len(part))
        ax.barh(y, [float(r['mean']) for r in part], xerr=[float(r['std']) for r in part],
                color=COLORS[m], alpha=.8, error_kw=dict(lw=.8, capsize=1.5))
        ax.set_yticks(y, [r['feature'] for r in part], fontsize=8)
        ax.invert_yaxis(); ax.grid(axis='x', alpha=.2)
        ax.set(title=NAME[m], xlabel='Mean |SHAP| (probability units), mean ± SD over 10 seeds')
    save(fig, out, 'importance')


def figure5(t8, flags, out):
    measures = ['spearman', 'jaccard_5', 'jaccard_positive_5', 'jaccard_10', 'jaccard_positive_10']
    labels = ['Spearman (midranks)', 'Top-5 Jaccard (fixed)', 'Top-5 Jaccard (positive)',
              'Top-10 Jaccard (fixed)', 'Top-10 Jaccard (positive)']
    fig, ax = plt.subplots(figsize=(8.5, 4.4), layout='constrained')
    for k, (m, mk) in enumerate(zip(MODELS, 'os^')):
        vals = [float(next(r for r in t8 if (r['model'], r['measure']) == (m, q))['mean']) for q in measures]
        ys = np.arange(5) + (k - 1) * .22
        ax.scatter(vals, ys, marker=mk, color=COLORS[m], s=45, label=NAME[m], zorder=3)
        for x, yv in zip(vals, ys):
            ax.text(x + .008, yv, f'{x:.3f}', va='center', fontsize=7.5)
    ax.set_yticks(range(5), labels); ax.invert_yaxis()
    ax.set(xlim=(.40, .90), xlabel='Mean over 45 dependent seed pairs (no error bars)')
    ax.grid(axis='x', alpha=.2); ax.legend(loc='lower right', fontsize=8)
    if len(flags) != 30:
        raise ValueError('expected 30 stability flag rows')
    save(fig, out, 'figure5')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--curve-grids', required=True)
    ap.add_argument('--supplemental-curve-grids', required=True)
    ap.add_argument('--reliability', required=True)
    ap.add_argument('--output', type=Path, default=Path('paper/figures'))
    a = ap.parse_args()
    art = json.loads((EVID / 'provenance.json').read_text())['artifacts_sha256']
    t7, t8 = rows(EVID / 'table7.csv', art['table7.csv']), rows(EVID / 'table8.csv', art['table8.csv'])
    flags = rows(EVID / 'stability-flags.csv', art['stability-flags.csv'])
    rel = rows(a.reliability, PINNED['reliability'])
    one = [r for r in rel if (r['branch'], r['variant'], r['model'], r['seed']) == ('uniform', 'raw', 'lr', '2101')]
    prevalence = sum(int(r['n']) * float(r['fraction_default']) for r in one) / sum(int(r['n']) for r in one)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'pdf.fonttype': 42})
    a.output.mkdir(parents=True, exist_ok=True)
    figure2(rows(a.curve_grids, PINNED['curve']), a.output, 'figure2', prevalence)
    figure2(rows(a.supplemental_curve_grids, PINNED['supp_curve']), a.output, 'figureS1', prevalence)
    figure3(rel, a.output, 'figure3', 'uniform')
    figure3(rel, a.output, 'figureS2', 'balanced')
    importance(t7, a.output)
    figure5(t8, flags, a.output)


if __name__ == '__main__':
    main()
