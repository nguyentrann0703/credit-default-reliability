"""Render 15 frozen stability means; no error bars and no new stability estimate."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

E = '1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667'
PREFIX = 'results/evidence/main-v06-20261216/'
MEASURES = ['spearman', 'jaccard_5', 'jaccard_positive_5', 'jaccard_10', 'jaccard_positive_10']


def load(name):
    read = lambda f: subprocess.check_output(['git', 'show', E + ':' + PREFIX + f])
    data = read(name)
    expected = json.loads(read('provenance.json'))['artifacts_sha256'][name]
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('SHA256 mismatch: ' + name)
    return list(csv.DictReader(io.StringIO(data.decode())))


def validate(rows, flags):
    keys = [(r['model'], r['measure']) for r in rows]
    if len(keys) != 15 or set(keys) != {(m, k) for m in ('lr', 'tree', 'xgb') for k in MEASURES}:
        raise ValueError('Exactly 15 unique means required')
    for r in rows:
        assert int(r['valid_pairs']) == 45 and int(r['na_pairs']) == 0
        assert json.loads(r['leave_valid_pairs']) == [36] * 10
        assert -1 <= float(r['mean']) <= 1
    assert len(flags) == 30 and len({(r['model'], r['seed']) for r in flags}) == 30
    tree = [r for r in flags if r['model'] == 'tree']
    assert min(int(r['n_nonzero']) for r in tree) == 7
    assert max(int(r['n_nonzero']) for r in tree) == 12
    assert sum(r['top_10_has_zero'] == 'True' for r in tree) == 5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    rows, flags = load('table8.csv'), load('stability-flags.csv')
    validate(rows, flags)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'svg.hashsalt': 'prereport-v06'})
    fig, ax = plt.subplots(figsize=(10, 5.8))
    markers = {'lr': 'o', 'tree': 's', 'xgb': '^'}
    offsets = {'lr': -.20, 'tree': 0, 'xgb': .20}
    colors = {'lr': '#222222', 'tree': '#777777', 'xgb': '#000000'}
    for model in ('lr', 'tree', 'xgb'):
        values = [float(next(r for r in rows if r['model'] == model and r['measure'] == k)['mean']) for k in MEASURES]
        ys = [i + offsets[model] for i in range(5)]
        ax.scatter(values, ys, marker=markers[model], color=colors[model], s=52, label=model.upper())
        for x, y in zip(values, ys):
            ax.text(x + .013, y, f'{x:.4f}', va='center', fontsize=9)
    ax.set_yticks(range(5), ['Spearman (midranks)', 'Top-5 fixed', 'Top-5 positive (>0)', 'Top-10 fixed', 'Top-10 positive (>0)'])
    ax.invert_yaxis()
    ax.set_xlim(.40, .91)
    ax.set_xlabel('Mean over 45 dependent seed pairs (valid 45; NA 0 for all rows)')
    ax.grid(axis='x', alpha=.2)
    ax.set_axisbelow(True)
    ax.legend(loc='lower right', bbox_to_anchor=(1, 1.015), frameon=False, ncol=3)
    fig.suptitle('Figure 5 · Raw uniform global SHAP stability', fontsize=16, x=.04, ha='left')
    fig.text(.04, .88, 'Fixed B128/E512 · 23 original features · 10 permutations · class-1 probability', fontsize=11)
    fig.text(.04, .07, 'Tree: 7–12 nonzero features; 5/10 seeds have zeros in fixed Top-10.', fontsize=10)
    fig.text(.04, .025, 'Means only; no error bars. Exploratory leave-one-seed jackknife SE is in Table 8 (not 95% CI).', fontsize=10)
    fig.subplots_adjust(left=.25, right=.97, top=.78, bottom=.21)
    args.output.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output / 'figure5.svg', metadata={'Date': None, 'Creator': 'prereport v06 presentation'})
    svg = args.output / 'figure5.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines()) + '\n')
    plt.close(fig)


if __name__ == '__main__':
    main()
