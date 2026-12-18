"""Draw appendix figures from saved results only; nothing is fitted or explained.

importance  three-panel mean |SHAP| figure from the hash-checked table7.csv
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
MODELS = {'lr': ('LR', '#0072B2'), 'tree': ('Tree', '#D55E00'),
          'xgb': ('XGBoost', '#009E73')}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def importance(output):
    expected = json.loads((EVID / 'provenance.json').read_text())['artifacts_sha256']
    if digest(EVID / 'table7.csv') != expected['table7.csv']:
        raise ValueError('Hash mismatch: table7.csv')
    with (EVID / 'table7.csv').open(newline='') as stream:
        table = list(csv.DictReader(stream))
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
    args = parser.parse_args()
    style = {'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'savefig.facecolor': 'white'}
    with plt.rc_context({**style, 'font.size': 7}):
        importance(args.output)
    if args.arrays:
        with plt.rc_context({**style, 'font.size': 9}):
            shap_full(args.output, args.arrays)


if __name__ == '__main__':
    main()
