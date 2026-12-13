"""Strict, atomic artifact writes and content-based provenance."""
import hashlib
import importlib.metadata
import json
import platform
import subprocess
from pathlib import Path
import numpy as np
from .data import sha256


def json_value(obj):
    if isinstance(obj,dict): return {str(k):json_value(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple,np.ndarray)): return [json_value(v) for v in obj]
    if isinstance(obj,np.generic): obj=obj.item()
    if isinstance(obj,float) and not np.isfinite(obj):
        raise ValueError('Unexpected nonfinite JSON value; encode documented NA explicitly as None')
    return obj


def canonical(obj):
    return json.dumps(json_value(obj),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)


def object_hash(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def save_json(path, obj):
    path = Path(path)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(json_value(obj),ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    temp.replace(path)


def read_json(path):
    def reject(x): raise ValueError(f'Nonstandard JSON: {x}')
    def unique(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError(f'Duplicate JSON key {k}')
            result[k]=v
        return result
    return json.loads(Path(path).read_text(),parse_constant=reject,object_pairs_hook=unique)


def provenance():
    root = Path(__file__).resolve().parents[2]
    paths = sorted((root/'src').rglob('*.py')) + [root/'requirements.lock',root/'pyproject.toml']
    hashes = {str(p.relative_to(root)):sha256(p) for p in paths}
    return dict(git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),
        git_dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True).strip()),
        source_files=hashes,code_sha256=object_hash(hashes),python=platform.python_version(),
        platform=platform.platform(),versions={p:importlib.metadata.version(p) for p in
        ['numpy','pandas','scipy','scikit-learn','xgboost','shap','joblib','threadpoolctl','xlrd','matplotlib']})
