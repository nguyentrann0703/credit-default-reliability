"""Vector version of the top-five SHAP figure, from the saved draw-2101 arrays.

Reads the three private arrays (kept outside Git); nothing is fitted, predicted
or explained, and no value is printed. Needs shap and matplotlib.

    python paper/scripts/render_shap_top5.py --arrays <folder> --output paper/figures
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import shap
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

MODELS = (('lr', 'LR'), ('tree', 'Tree'), ('xgb', 'XGBoost'))


def draw(arrays, output):
    fig, axes = plt.subplots(3, 1, figsize=(4.8, 4.1), sharex=True)
    for ax, (model, title) in zip(axes, MODELS):
        with np.load(arrays / f'{model}-shap-private.npz', allow_pickle=False) as a:
            phi, base, data = a['phi'], a['base'], a['reference_X']
            names = [str(n) for n in a['feature_names']]
        if phi.shape != (512, 23) or data.shape != phi.shape:
            raise ValueError('Unexpected array shape')
        top = sorted(range(23), key=lambda j: (-np.abs(phi[:, j]).mean(), names[j]))[:5]
        values = shap.Explanation(values=phi[:, top], base_values=base,
                                  data=data[:, top],
                                  feature_names=[names[j] for j in top])
        np.random.seed(161803)  # vertical jitter of the dots only
        shap.plots.beeswarm(values, max_display=5, order=np.arange(5), show=False,
                            ax=ax, s=5, alpha=.7, color_bar=False, plot_size=None)
        for collection in ax.collections:
            collection.set_rasterized(False)  # keep every dot as a vector mark
        ax.set_title(title, loc='left', fontsize=9, pad=3)
        ax.set_xlim(-.32, .52)
        ax.tick_params(axis='y', labelsize=8)
        ax.set_xlabel('')  # shap adds its own label; one shared label below
        ax.tick_params(axis='x', labelsize=8, labelbottom=ax is axes[-1])
    axes[-1].set_xlabel('SHAP contribution to raw class-1 probability', fontsize=8)
    fig.subplots_adjust(left=.25, right=.84, bottom=.13, top=.96, hspace=.42)
    cax = fig.add_axes([.90, .22, .025, .56])
    bar = fig.colorbar(ScalarMappable(Normalize(0, 1), cmap=shap.plots.colors.red_blue),
                       cax=cax, ticks=[0, 1])
    bar.ax.set_yticklabels(['Low', 'High'], fontsize=8)
    bar.set_label('Feature value / code', fontsize=8, labelpad=-8)
    bar.solids.set_rasterized(False)
    bar.outline.set_linewidth(.8)
    for ext in ('pdf', 'svg'):
        fig.savefig(output / f'shap-top5.{ext}', bbox_inches='tight', pad_inches=.03, metadata={'Creator': None, 'Date': None}
                    if ext == 'svg' else {'CreationDate': None, 'Creator': None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arrays', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path('paper/figures'))
    args = parser.parse_args()
    with plt.rc_context({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42,
                         'svg.fonttype': 'path', 'savefig.facecolor': 'white'}):
        draw(args.arrays, args.output)


if __name__ == '__main__':
    main()
