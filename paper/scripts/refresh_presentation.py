"""Saved-only presentation: retained vector panels and hash-checked Table 7/8.

Run at the repository root with --output and --receipt. No model/SHAP imports.
Original figures are retained; derived files have new names. Crop rectangles
split the original whitespace gutters without changing paths, axes or curves.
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
import pymupdf

EVID = Path('results/evidence/main-v06-20261216')
VECTOR_HASHES = {'figure2': '8accfdd524d7e30dcfd23e324c535055d2f31e8dd20b493b86bcd4a063eb345e', 'figure3': 'd2bafe4e459f7975e59625b51f122986a2978f0516ec3c12874f263df2072256', 'figureS1': '784f7b723afd16aabf21325e0f1d77395fa5d8452ea92bb735a6537952c977fb', 'figureS2': 'f38dd55f679b30b4a0c33918ae6a201df4d7a91f5abc666a48fdbfee925952d2'}
MODELS = ('lr', 'tree', 'xgb')
NAMES = ('LR', 'Tree', 'XGBoost')
COLORS = ('#0072B2', '#D55E00', '#009E73')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_csv(name, provenance):
    path = EVID / name
    if digest(path) != provenance['artifacts_sha256'][name]:
        raise ValueError(f'Hash mismatch: {name}')
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def vector_panels(output):
    receipt = []
    for stem, count in (('figure2', 2), ('figure3', 3),
                        ('figureS1', 2), ('figureS2', 3)):
        path = Path('paper/figures') / f'{stem}.pdf'
        if digest(path) != VECTOR_HASHES[stem]:
            raise ValueError(f"Retained vector hash mismatch: {stem}")
        with pymupdf.open(path) as source:
            page = source[0]
            width, height = page.rect.width, page.rect.height
            # Checked gutters lie between the complete tick labels. Shared-y
            # reliability panels have an extra ylabel margin on the first panel.
            edges = (0, 360, 720) if count == 2 else (0, 306, 585, 864)
            if abs(width - edges[-1]) > .01:
                raise ValueError('Unexpected retained vector dimensions')
            for edge in edges[1:-1]:
                if any(w[0] < edge < w[2] for w in page.get_text("words")):
                    raise ValueError("Crop would split a text label")
            for i in range(count):
                clip = pymupdf.Rect(edges[i], 0, edges[i + 1], height)
                target = output / f'{stem}-panel{i + 1}.pdf'
                document = pymupdf.open()
                new = document.new_page(width=clip.width, height=height)
                new.show_pdf_page(new.rect, source, 0, clip=clip)
                document.save(target, no_new_id=True)
                # Compare the displayed crop pixel for pixel at 144 dpi.
                original = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=clip)
                derived = document[0].get_pixmap(matrix=pymupdf.Matrix(2, 2))
                first = np.frombuffer(original.samples, dtype=np.uint8).astype(int)
                second = np.frombuffer(derived.samples, dtype=np.uint8).astype(int)
                delta = np.abs(first - second)
                changed_fraction = float(np.mean(delta != 0))
                # Form embedding can change edge antialiasing by a few levels.
                if changed_fraction > .001 or int(delta.max()) > 16:
                    raise ValueError(f'Crop overlay mismatch: {target}')
                receipt.append(dict(source=str(path), source_sha256=digest(path),
                                    output=str(target), sha256=digest(target),
                                    clip=list(clip), overlay_144dpi=dict(
                                        changed_channel_fraction=changed_fraction,
                                        max_level_delta=int(delta.max()),
                                        source_vector_paths='embedded unchanged')))
                document.close()
    return receipt


def save(fig, target):
    fig.savefig(target, metadata={'CreationDate': None, 'Creator': None})
    plt.close(fig)


def aggregate_plots(output, provenance):
    t7 = checked_csv('table7.csv', provenance)
    t8 = checked_csv('table8.csv', provenance)
    flags = checked_csv('stability-flags.csv', provenance)
    if len(t7) != 69 or len(t8) != 15 or len(flags) != 30:
        raise ValueError('Unexpected aggregate coverage')
    outputs = []
    for model, name, color in zip(MODELS, NAMES, COLORS):
        rows = sorted((r for r in t7 if r['model'] == model), key=lambda r: int(r['rank']))
        if len(rows) != 23 or len({r['feature'] for r in rows}) != 23:
            raise ValueError('Expected 23 unique original features')
        fig, ax = plt.subplots(figsize=(4.8, 6.3), layout='constrained')
        y = np.arange(23)
        ax.barh(y, [float(r['mean']) for r in rows],
                xerr=[float(r['std']) for r in rows], color=color, alpha=.8,
                error_kw={'lw': .8, 'capsize': 2})
        ax.set_yticks(y, [r['feature'] for r in rows])
        ax.invert_yaxis()
        ax.set(title=name, xlabel='Mean |SHAP| in raw probability units\nMean ± SD over 10 training draws')
        ax.grid(axis='x', alpha=.2)
        target = output / f'importance-{model}-readable.pdf'
        save(fig, target)
        outputs.append(target)
    measures = ('spearman', 'jaccard_5', 'jaccard_positive_5',
                'jaccard_10', 'jaccard_positive_10')
    labels = ('Spearman', 'Top-5 fixed', 'Top-5 positive',
              'Top-10 fixed', 'Top-10 positive')
    fig, ax = plt.subplots(figsize=(4.8, 2.55), layout='constrained')
    for i, (model, name, color, marker) in enumerate(zip(MODELS, NAMES, COLORS, 'os^')):
        vals = []
        for measure in measures:
            rows = [r for r in t8 if (r['model'], r['measure']) == (model, measure)]
            if len(rows) != 1:
                raise ValueError('Missing or duplicate stability key')
            vals.append(float(rows[0]['mean']))
        ys = np.arange(5) + (i - 1) * .23
        ax.scatter(vals, ys, color=color, marker=marker, s=28, label=name)
        for x, y in zip(vals, ys):
            ax.text(x + .008, y, f'{x:.3f}', va='center', fontsize=8)
    ax.set_yticks(range(5), labels)
    ax.invert_yaxis()
    ax.set(xlim=(.40, .91), xlabel='Mean over 45 dependent seed pairs')
    ax.grid(axis='x', alpha=.2)
    ax.legend(loc='lower right', fontsize=8)
    target = output / 'figure5-compact-polish.pdf'
    save(fig, target)
    outputs.append(target)
    return [dict(output=str(p), sha256=digest(p)) for p in outputs]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    provenance = json.loads((EVID / 'provenance.json').read_text())
    with plt.rc_context({'font.family': 'DejaVu Sans', 'font.size': 9,
                         'pdf.fonttype': 42, 'savefig.facecolor': 'white'}):
        crops = vector_panels(args.output)
        plots = aggregate_plots(args.output, provenance)
    args.receipt.write_text(json.dumps(dict(script_sha256=digest(__file__),
        inputs={n: digest(EVID / n) for n in ('table7.csv', 'table8.csv', 'stability-flags.csv')},
        vectors=crops, aggregates=plots, new_ml_operations=0), indent=2) + '\n')


if __name__ == '__main__':
    main()
