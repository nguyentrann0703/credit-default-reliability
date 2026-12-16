"""Deterministic role diagram from locked v0.6 design; no experiment execution."""
import argparse
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="940" viewBox="0 0 1100 940">',
             '<title>Figure 1: v0.6 data roles and three research questions</title>',
             '<desc>Test only enters RQ1/RQ2 evaluation. B128 and E512 enter raw uniform SHAP.</desc>',
             '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#374151"/></marker></defs>',
             '<rect width="1100" height="940" fill="white"/>',
             '<g font-family="Arial,sans-serif" fill="#111827" font-size="15">',
             '<text x="30" y="30" font-size="22">Figure 1 · Locked v0.6 roles and saved run</text>']

    def box(x, y, w, h, lines, fill='#f3f4f6'):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="#6b7280"/>')
        for i, line in enumerate(lines):
            parts.append(f'<text x="{x+w/2}" y="{y+23+i*21}" text-anchor="middle">{escape(line)}</text>')

    def arrow(points):
        parts.append(f'<polyline points="{points}" fill="none" stroke="#374151" stroke-width="1.5" marker-end="url(#a)"/>')

    box(390, 55, 320, 60, ['30,000 rows · stratified fixed split', '23 predictors · target default=1'])
    box(25, 155, 370, 60, ['Train 18,000', 'B128 reserved; remaining pool 17,872'])
    box(425, 155, 210, 60, ['Calibration 3,000', 'calibrator fitting only'])
    box(665, 155, 190, 60, ['dev_eval 3,000', 'E512 fixed subset'])
    box(885, 155, 190, 60, ['Test 6,000', 'evaluation only'])
    for x in (210, 530, 760, 980):
        arrow(f'550,115 550,135 {x},135 {x},155')
    box(25, 255, 145, 60, ['B128 fixed', 'SHAP background'])
    box(200, 255, 195, 60, ['Train pool 17,872', 'B excluded from fit'])
    arrow('100,215 100,255')
    arrow('300,215 300,255')
    box(210, 355, 210, 80, ['Historical TRAIN-CV570', 'pool-only 5-fold CV', 'onehot / weight subsets'])
    box(450, 355, 245, 80, ['10 paired train resamples', 'same draws across families', 'and uniform / balanced'])
    arrow('295,315 295,355')
    arrow('395,285 572,285 572,355')
    box(210, 475, 210, 80, ['6 locked configurations', '3 families × 2 weights', 'selected before main/test'])
    arrow('315,435 315,475')
    box(450, 475, 245, 80, ['60 independent base fits', '30 uniform + 30 balanced', 'train-draw preprocessing'])
    arrow('572,435 572,475')
    arrow('420,515 450,515')
    box(750, 475, 270, 80, ['120 post-hoc calibrators', 'Platt + isotonic per base fit', 'fixed calibration partition'])
    arrow('695,515 750,515')
    arrow('530,215 650,240 725,240 725,455 885,455 885,475')
    box(450, 625, 270, 80, ['18 test panels × 10 seeds', 'raw / Platt / isotonic', 'uniform primary; balanced supplement'], '#e5edf6')
    arrow('572,555 572,625')
    arrow('885,555 885,585 685,585 685,625')
    arrow('980,215 1060,240 1060,665 720,665')
    box(25, 625, 370, 80, ['30 raw uniform SHAP runs', '3 families × 10 train draws', 'probability class 1 · 10 permutations'], '#eaf2e8')
    arrow('450,535 430,535 430,595 210,595 210,625')
    arrow('97,315 15,335 15,605 70,605 70,625')
    arrow('760,215 760,330 180,330 180,580 330,580 330,625')
    box(25, 765, 370, 90, ['RQ3 · global explanation stability', '23 original feature units; fixed B/E', 'mean |SHAP|, ranks, 45 dependent pairs'], '#eaf2e8')
    arrow('210,705 210,765')
    box(430, 765, 290, 90, ['RQ1 · discrimination', 'ROC-AUC / average precision', 'per-seed mean and sample SD'], '#e5edf6')
    box(750, 765, 325, 90, ['RQ2 · probability quality', 'Brier / fixed-bin ECE / reliability', 'raw, Platt, isotonic; no test fitting'], '#e5edf6')
    arrow('560,705 560,765')
    arrow('640,705 640,735 910,735 910,765')
    parts += ['<text x="30" y="895">RQ1/RQ2: 1,000 shared stratified test draws; conditional percentile CI on fitted models.</text>',
              '<text x="30" y="920">RQ3: exploratory jackknife SE in Table 8; no stability CI. Historical CV is not a new run.</text>',
              '</g></svg>']
    return '\n'.join(parts) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    lock = json.loads(Path('docs/protocol/lock-v06-20261214.json').read_text())
    assert lock['protocol_version'] == '0.6'
    assert lock['plans']['base_fits'] == 60 and lock['plans']['calibrator_fits'] == 120
    assert lock['plans']['shap_runs'] == 30
    (args.output / 'figure1.svg').write_text(render())
