"""Emit LaTeX tables and number macros from hash-checked v0.6 aggregates.

Presentation only: reads saved aggregate CSVs, performs no fitting,
prediction, calibration, SHAP, bootstrap or evaluation.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

EVID = Path('results/evidence/main-v06-20261216')
PRE = Path('docs/prereport/v06')
CV = Path('results/evidence/pipeline-v04-20261214')
BINNING = Path('results/evidence/ece-sensitivity-20261219/per-seed.csv')
PINNED = {BINNING: '80f2d4904a8d1470a20655029de7a80e5137663a9f5c3aeadab59f32333d071f',
          PRE / 'contrasts.csv': '74904b4b772517c85d124f74fd35463427eb9f1ff0ff296b2b842f0999f99b6b',
          CV / 'cv-candidates.json': 'aedd248cf688036d2c185355a364960d1426e7329dbec4bcab83dc0200cef639',
          CV / 'cv-fold-scores.csv': 'f76256e3a6103bfad0b3acaaae37e85c36bf279a777154d28cef89efb53157ef'}
MODELS = ('lr', 'tree', 'xgb')
NAME = dict(lr='LR', tree='Tree', xgb='XGBoost')
VARIANTS = ('raw', 'platt', 'isotonic')
VNAME = dict(raw='Raw', platt='Platt', isotonic='Isotonic')
METRICS = ('roc_auc', 'average_precision', 'brier', 'ece')
MEASURES = ('spearman', 'jaccard_5', 'jaccard_positive_5', 'jaccard_10', 'jaccard_positive_10')
PAIRS = (('xgb', 'lr'), ('xgb', 'tree'), ('lr', 'tree'))


def read(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'SHA256 mismatch: {path}')
    return json.loads(data) if path.suffix == '.json' else list(csv.DictReader(io.StringIO(data.decode())))


def f4(x):
    text = f'{float(x):.4f}'
    return '0.0000' if text == '-0.0000' else text.replace('-', '$-$')


def sgn(x):
    x = float(x)
    if f'{abs(x):.4f}' == '0.0000':
        return '0.0000'  # rounds to zero: no sign shown
    return ('$+$' if x >= 0 else '$-$') + f'{abs(x):.4f}'


def ci(lo, hi):
    return f'[{f4(lo)}, {f4(hi)}]'


def stack(d, lo, hi):
    return r'\begin{tabular}[t]{@{}c@{}}' + sgn(d) + r'\\{' + ci(lo, hi) + r'}\end{tabular}'


def load():
    art = json.loads((EVID / 'provenance.json').read_text())['artifacts_sha256']
    names = ('final-metrics-ci.csv', 'cross-weight-deltas.csv', 'table7.csv', 'table8.csv',
             'stability-flags.csv')
    d = {n: read(EVID / n, art[n]) for n in names}
    d['contrasts'] = read(PRE / 'contrasts.csv', PINNED[PRE / 'contrasts.csv'])
    d['cv'], d['folds'] = (read(CV / n, PINNED[CV / n]) for n in ('cv-candidates.json', 'cv-fold-scores.csv'))
    d['binning'] = {}
    for r in read(BINNING, PINNED[BINNING]):
        key = r['branch'], r['model'], r['variant'], r['measure']
        d['binning'].setdefault(key, []).append(float(r['value'] or 'nan'))
    return d


def jackknife(leave):
    centre = sum(leave) / len(leave)
    return math.sqrt((len(leave) - 1) / len(leave) * sum((x - centre) ** 2 for x in leave))


def stability_diffs(d):
    """Paired leave-one-draw-out jackknife of between-model stability differences."""
    idx = {(r['model'], r['measure']): r for r in d['table8.csv']}
    leave = {k: json.loads(r['leave_means']) for k, r in idx.items()}
    for k, values in leave.items():
        if len(values) != 10 or abs(jackknife(values) - float(idx[k]['jackknife_se'])) > 1e-9:
            raise ValueError(f'saved jackknife SE not reproduced: {k}')
        if abs(sum(values) / 10 - float(idx[k]['mean'])) > 1e-9:
            raise ValueError(f'leave-one-out means disagree with the saved mean: {k}')
    out = {}
    for a, b in PAIRS:
        for k in MEASURES:
            diff = [x - y for x, y in zip(leave[a, k], leave[b, k])]
            out[a, b, k] = sum(diff) / 10, jackknife(diff)
    return out


def stability_diff_table(d):
    diffs = stability_diffs(d)
    if any(diffs[a, b, 'jaccard_5'] != diffs[a, b, 'jaccard_positive_5'] for a, b in PAIRS):
        raise ValueError('top-5 variants differ; show both columns')
    shown = [k for k in MEASURES if k != 'jaccard_positive_5']
    return '\n'.join(
        ' & '.join([f'{NAME[a]} $-$ {NAME[b]}'] + [f'{sgn(diffs[a, b, k][0])} ({f4(diffs[a, b, k][1])})'
                                                  for k in shown]) + r' \\'
        for a, b in PAIRS)


def ece_interval_table(d, pairs):
    """Post hoc: basic bootstrap interval (2 * estimate - percentiles) beside the percentile one."""
    idx = {(r['left'], r['right']): r for r in d['contrasts'] if r['metric'] == 'ece'}
    rows = []
    for label, left, right in pairs:
        delta, lo, hi = (float(idx[left, right][k]) for k in ('delta', 'low', 'high'))
        rows.append(f'{label} & {sgn(delta)} & {ci(lo, hi)} & {ci(2 * delta - hi, 2 * delta - lo)} ' + r'\\')
    return '\n'.join(rows)


def binning_table(d):
    """Post hoc, uniform weights: ECE under other binnings, then calibration slope and intercept."""
    shown = [f'ece_{s}_{n}' for s in ('width', 'frequency') for n in (5, 10, 15, 20)] + ['slope', 'intercept']
    rows = []
    for measure in shown:
        v = [d['binning']['uniform', m, c, measure]
             for m, c in (('lr', 'raw'), ('tree', 'raw'), ('xgb', 'raw'), ('tree', 'isotonic'))]
        ideal = 1 if measure == 'slope' else 0
        closer = lambda a, b: str(sum(abs(x - ideal) < abs(y - ideal) for x, y in zip(a, b, strict=True)))
        scheme, _, n = measure[4:].partition('_')
        label = f'ECE, {n} equal-{scheme} bins' if n else measure.capitalize()
        rows.append(' & '.join([label] + [f4(sum(x) / 10) for x in v] + [closer(v[1], v[0]), closer(v[2], v[0]),
                                closer(v[2], v[1]), closer(v[3], v[1])]) + r' \\')
    return '\n'.join(rows)


def encoding_table(d):
    """Training-pool CV, uniform weights: best mean AUC per family and repayment-code encoding."""
    rows = []
    for pay, label in (('numeric', 'Numeric'), ('hybrid', 'Hybrid'), ('onehot', 'One-hot (used here)')):
        best = {m: max((c for c in d['cv'] if (c['pay'], c['weight'], c['model']) == (pay, 'uniform', m)),
                       key=lambda c: c['roc_auc']) for m in MODELS}
        fold = {m: {r['fold']: float(r['roc_auc']) for r in d['folds']
                    if r['model'] == m and int(r['candidate_index']) == best[m]['index']} for m in MODELS}
        if any(len(v) != 5 or abs(sum(v.values()) / 5 - best[m]['roc_auc']) > 1e-9 for m, v in fold.items()):
            raise ValueError(f'fold scores disagree with the saved CV mean: {pay}')
        wins = sum(fold['lr'][k] > fold['tree'][k] for k in fold['lr'])
        cells = [label] + [f4(best[m]['roc_auc']) for m in MODELS]
        cells += [sgn(best['lr']['roc_auc'] - best['tree']['roc_auc']), f'{wins} of 5']
        rows.append(' & '.join(cells) + r' \\')
    return '\n'.join(rows)


def macros(d):
    out = []
    put = lambda k, v: out.append(f'\\expandafter\\def\\csname v:{k}\\endcsname{{{v}}}')
    for r in d['final-metrics-ci.csv']:
        k = f"{r['branch']}/{r['model']}/{r['variant']}/{r['metric']}"
        put(k + ':mean', f4(r['mean'])); put(k + ':sd', f4(r['sd']))
        put(k + ':lo', f4(r['ci95_low'])); put(k + ':hi', f4(r['ci95_high']))
    for r in d['contrasts']:
        k = f"{r['left']}-{r['right']}/{r['metric']}"
        put(k + ':d', sgn(r['delta'])); put(k + ':ci', ci(r['low'], r['high']))
    for r in d['cross-weight-deltas.csv']:
        k = f"w/{r['model']}/{r['variant']}/{r['measure']}"
        put(k + ':d', sgn(r['delta'])); put(k + ':ci', ci(r['low'], r['high']))
    for r in d['table8.csv']:
        put(f"s/{r['model']}/{r['measure']}:mean", f4(r['mean']))
        put(f"s/{r['model']}/{r['measure']}:se", f4(r['jackknife_se']))
    for r in d['table7.csv']:
        put(f"f/{r['model']}/{r['feature']}:mean", f4(r['mean']))
        put(f"f/{r['model']}/{r['feature']}:rank", r['rank'])
    for (a, b, k), (diff, se) in stability_diffs(d).items():
        put(f'sd/{a}-{b}/{k}:d', sgn(diff)); put(f'sd/{a}-{b}/{k}:se', f4(se))
    return out


def metric_table(d, branch, metrics):
    idx = {(r['branch'], r['model'], r['variant'], r['metric']): r for r in d['final-metrics-ci.csv']}
    rows = []
    for m in MODELS:
        for i, v in enumerate(VARIANTS):
            cells = [NAME[m] if i == 0 else '', VNAME[v]]
            for metric in metrics:
                r = idx[(branch, m, v, metric)]
                if int(r['seeds']) != 10:
                    raise ValueError('expected 10 seeds')
                cells += [f"{f4(r['mean'])} ({f4(r['sd'])})", ci(r['ci95_low'], r['ci95_high'])]
            rows.append(' & '.join(cells) + r' \\')
        rows.append(r'\addlinespace' if m != MODELS[-1] else '')
    return '\n'.join(rows)


def short_metrics(d):
    """Discrimination and calibration in one table (12-page version, uniform weights)."""
    idx = {(r['model'], r['variant'], r['metric']): r for r in d['final-metrics-ci.csv'] if r['branch'] == 'uniform'}
    rows = []
    for m in MODELS:
        for i, v in enumerate(VARIANTS):
            cells = [NAME[m] if i == 0 else '', VNAME[v]]
            cells += [f"{f4(idx[m, v, k]['mean'])} ({f4(idx[m, v, k]['sd'])})" for k in METRICS]
            cells.append(ci(idx[m, v, 'ece']['ci95_low'], idx[m, v, 'ece']['ci95_high']))
            rows.append(' & '.join(cells) + r' \\')
        rows.append(r'\addlinespace' if m != MODELS[-1] else '')
    return '\n'.join(rows)


def short_shap(d):
    """Top five features, then stability, with one column per model (12-page version)."""
    top = {(r['model'], int(r['rank'])): r for r in d['table7.csv']}
    stab = {(r['model'], r['measure']): r for r in d['table8.csv']}
    name = lambda r: r['feature'].replace('_', r'\_')
    rows = [' & '.join([f'Rank {i}'] + [rf"\texttt{{{name(top[m, i])}}} {f4(top[m, i]['mean'])}" for m in MODELS])
            + r' \\' for i in range(1, 6)] + [r'\midrule']
    for k, label in (('spearman', 'Spearman correlation'), ('jaccard_5', 'Top-5 Jaccard'),
                     ('jaccard_10', 'Top-10 Jaccard'), ('jaccard_positive_10', 'Top-10 Jaccard, positive only')):
        cells = [f"{f4(stab[m, k]['mean'])} ({f4(stab[m, k]['jackknife_se'])})" for m in MODELS]
        rows.append(' & '.join([label] + cells) + r' \\')
    nz = {m: [int(r['n_nonzero']) for r in d['stability-flags.csv'] if r['model'] == m] for m in MODELS}
    rows.append(' & '.join(['Non-zero features per draw'] + [f'{min(v)}--{max(v)}' for v in nz.values()]) + r' \\')
    return '\n'.join(rows)


def contrast_table(d, scope, pairs):
    idx = {(r['scope'], r['left'], r['right'], r['metric']): r for r in d['contrasts']}
    rows = []
    for label, left, right in pairs:
        cells = [label]
        for metric in METRICS:
            r = idx.get((scope, left, right, metric))
            cells.append('--' if r is None else stack(r['delta'], r['low'], r['high']))
        rows.append(' & '.join(cells) + r' \\[2pt]')
    return '\n'.join(rows)


def weight_table(d):
    idx = {(r['model'], r['variant'], r['measure']): r for r in d['cross-weight-deltas.csv']}
    if len(idx) != 36:
        raise ValueError('expected 36 weight deltas')
    rows = []
    for m in MODELS:
        for v in VARIANTS:
            cells = [f'{NAME[m]} {VNAME[v]}']
            cells += [stack(idx[(m, v, k)]['delta'], idx[(m, v, k)]['low'], idx[(m, v, k)]['high'])
                      for k in METRICS]
            rows.append(' & '.join(cells) + r' \\[2pt]')
    return '\n'.join(rows)


def table7(d):
    by = {m: sorted((r for r in d['table7.csv'] if r['model'] == m), key=lambda r: int(r['rank']))
          for m in MODELS}
    if any(len(v) != 23 for v in by.values()):
        raise ValueError('expected 23 features per model')
    esc = lambda s: s.replace('_', r'\_')
    rows = []
    for i in range(10):
        cells = [str(i + 1)]
        for m in MODELS:
            r = by[m][i]
            cells += [r'\texttt{' + esc(r['feature']) + '}', f"{f4(r['mean'])} ({f4(r['std'])})"]
        rows.append(' & '.join(cells) + r' \\')
    return '\n'.join(rows)


def table8(d):
    idx = {(r['model'], r['measure']): r for r in d['table8.csv']}
    rows = []
    for m in MODELS:
        cells = [NAME[m]]
        for k in MEASURES:
            r = idx[(m, k)]
            if (r['valid_pairs'], r['na_pairs']) != ('45', '0'):
                raise ValueError('expected 45 valid pairs')
            cells.append(f"{f4(r['mean'])} ({f4(r['jackknife_se'])})")
        flags = [r for r in d['stability-flags.csv'] if r['model'] == m]
        nz = [int(r['n_nonzero']) for r in flags]
        cells.append(f'{min(nz)}--{max(nz)}')
        rows.append(' & '.join(cells) + r' \\')
    return '\n'.join(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, default=Path('paper/generated'))
    out = ap.parse_args().output
    d = load()
    pair = lambda b, a, c: (f'{NAME[a]} $-$ {NAME[c]}', f'{b}/{a}/raw', f'{b}/{c}/raw')
    cal = lambda b: [(f'{NAME[m]} {VNAME[v]} $-$ Raw', f'{b}/{m}/{v}', f'{b}/{m}/raw')
                     for m in MODELS for v in VARIANTS[1:]]
    files = {
        'macros.tex': '\n'.join(macros(d)),
        'table5-rows.tex': metric_table(d, 'uniform', METRICS[:2]),
        'table6-rows.tex': metric_table(d, 'uniform', METRICS[2:]),
        'tableS1-rows.tex': metric_table(d, 'balanced', METRICS[:2]),
        'tableS2-rows.tex': metric_table(d, 'balanced', METRICS[2:]),
        'contrast-models-rows.tex': contrast_table(d, 'primary', [pair('uniform', 'xgb', 'lr'),
                                                                 pair('uniform', 'xgb', 'tree'),
                                                                 pair('uniform', 'lr', 'tree')]),
        'contrast-cal-rows.tex': contrast_table(d, 'primary', cal('uniform')),
        'contrast-cal-balanced-rows.tex': contrast_table(d, 'supplement', cal('balanced')),
        'weight-deltas-rows.tex': weight_table(d),
        'table7-rows.tex': table7(d),
        'table8-rows.tex': table8(d),
        'stability-diff-rows.tex': stability_diff_table(d),
        'ece-interval-rows.tex': ece_interval_table(d, [pair('uniform', a, b) for a, b in PAIRS]
                                                    + [cal('uniform')[3]]),
        'encoding-rows.tex': encoding_table(d),
        'binning-rows.tex': binning_table(d),
        'short-metrics-rows.tex': short_metrics(d),
        'short-shap-rows.tex': short_shap(d),
    }
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text('% Generated by paper/scripts/make_tables.py; do not edit.\n' + text.rstrip() + '\n')


if __name__ == '__main__':
    main()
