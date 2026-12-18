"""Post hoc ECE binning check on saved test predictions; no model is fitted.

Reads evaluation/predictions.csv of the exact repeat (kept outside Git) and
writes aggregate values only. See results/evidence/ece-sensitivity-20261219/plan.md.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

BINS = (5, 10, 15, 20)
SAVED = Path('results/evidence/main-v06-20261216/per-seed-metrics.csv')


def ece(y, p, bins, scheme):
    if scheme == 'width':
        inner = np.arange(1, bins) / bins
    else:
        inner = np.unique(np.quantile(p, np.arange(1, bins) / bins))
    index = np.searchsorted(inner, p, side='right')  # equal probabilities share a bin
    gap = np.bincount(index, weights=p - y, minlength=len(inner) + 1)
    return np.abs(gap).sum() / len(y)


def logistic(y, design, offset):
    beta = np.zeros(design.shape[1])
    for _ in range(50):
        mu = 1 / (1 + np.exp(-(offset + design @ beta)))
        step = np.linalg.solve(design.T @ (design * (mu * (1 - mu))[:, None]), design.T @ (y - mu))
        beta += step
        if np.abs(step).max() < 1e-10:
            return beta
    raise ValueError('Calibration regression did not converge')


def slope_intercept(y, p):
    if p.min() <= 0 or p.max() >= 1:
        return np.nan, np.nan
    z, one = np.log(p / (1 - p)), np.ones((len(y), 1))
    return logistic(y, np.column_stack([one, z]), 0)[1], logistic(y, one, z)[0]


def load(path):
    groups = {}
    with path.open(newline='') as stream:
        for r in csv.DictReader(stream):
            key = r['branch'], r['model'], r['variant'], r['seed']
            groups.setdefault(key, []).append((int(r['y_true']), float(r['p_default'])))
    if len(groups) != 180 or any(len(v) != 6000 for v in groups.values()):
        raise ValueError('Expected 180 panels of 6,000 clients')
    return {k: np.array(v).T for k, v in sorted(groups.items())}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--predictions', type=Path, required=True)
    ap.add_argument('--output', type=Path, default=Path('results/evidence/ece-sensitivity-20261219'))
    args = ap.parse_args()
    with SAVED.open(newline='') as stream:
        saved = {(r['branch'], r['model'], r['variant'], r['seed']): float(r['ece'])
                 for r in csv.DictReader(stream)}
    values = {}
    for key, (y, p) in load(args.predictions).items():
        for scheme in ('width', 'frequency'):
            for bins in BINS:
                values[key + (f'ece_{scheme}_{bins}',)] = ece(y, p, bins, scheme)
        if abs(values[key + ('ece_width_10',)] - saved[key]) > 1e-12:
            raise ValueError(f'Saved ECE not reproduced: {key}')
        values[key + ('slope',)], values[key + ('intercept',)] = slope_intercept(y, p)
    with (args.output / 'per-seed.csv').open('w', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(['branch', 'model', 'variant', 'seed', 'measure', 'value'])
        out.writerows([*k, '' if np.isnan(v) else repr(float(v))] for k, v in values.items())


if __name__ == '__main__':
    main()
