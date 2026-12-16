"""Reproduce presentation SVGs and their private-path-free hash receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import matplotlib

D = Path('docs/prereport/v06')
E = '1fc7077d3fd658b6b2c0f20989ee8ae7f6e96667'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    commands = []
    for script in ('figure1.py', 'figure5.py'):
        command = ['python3', str(D / script), '--output', '<output>']
        subprocess.run([sys.executable, str(D / script), '--output', str(args.output)], check=True)
        commands.append(' '.join(command))
    inputs = {p: digest(Path(p).read_bytes()) for p in (
        'EXPERIMENTAL_DESIGN.md', 'docs/protocol/lock-v06-20261214.json')}
    for name in ('table8.csv', 'stability-flags.csv'):
        path = 'results/evidence/main-v06-20261216/' + name
        inputs[E + ':' + path] = digest(subprocess.check_output(['git', 'show', E + ':' + path]))
    outputs = {}
    for name in ('figure1.svg', 'figure5.svg'):
        data = (args.output / name).read_bytes()
        for forbidden in (b'/Users/', b'file://', b'private-auth', b'joblib', b'predictions.csv'):
            if forbidden in data:
                raise ValueError('Private marker in SVG')
        outputs[name] = digest(data)
    receipt = dict(python=platform.python_version(), matplotlib=matplotlib.__version__,
                   commands=commands, input_sha256=inputs,
                   script_sha256={name: digest((D / name).read_bytes()) for name in ('figure1.py', 'figure5.py', 'render.py')},
                   output_sha256=outputs, evidence_commit=E, new_ml_operations=0,
                   reproducibility_command='python3 docs/prereport/v06/render.py --output <output>',
                   figure1='locked protocol roles; static diagram',
                   figure5='15 saved means; no CI or SE error bars; frozen heatmap untouched')
    (args.output / 'render-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print('Rendered 2 SVGs and receipt; 0 ML operations')


if __name__ == '__main__':
    main()
