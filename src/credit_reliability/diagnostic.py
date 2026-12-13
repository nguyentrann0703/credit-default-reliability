"""No-fit diagnostic audit using the same v0.4 pool and original X1–X23 units.

Historical measured 30-fit evidence is immutable; this entrypoint audits splits only.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from .data import FEATURES, TARGET, load, sha256
from .split import id_hash, research_panels
from .config import ResearchConfig
from .artifacts import save_json, provenance


def profile_groups(frame):
    tuples=[tuple(v) for v in frame[FEATURES].to_numpy()]
    codes,unique=pd.factorize(pd.Series(tuples),sort=False)
    hashes=[id_hash(v) for v in unique]
    if len(set(hashes))!=len(unique): raise ValueError('Profile hash collision')
    return codes,hashes


def fold_audit(pool):
    codes,hashes=profile_groups(pool)
    audits=[]; assignments=[]
    for mode,splitter in [('row',StratifiedKFold(5,shuffle=True,random_state=57721)),
                          ('group',StratifiedGroupKFold(5,shuffle=True,random_state=57721))]:
        iterator=splitter.split(pool,pool[TARGET],groups=codes) if mode=='group' else splitter.split(pool,pool[TARGET])
        seen=[]
        for fold,(tr,va) in enumerate(iterator):
            shared=np.intersect1d(codes[tr],codes[va])
            if mode=='group' and len(shared): raise ValueError('Group leakage')
            seen.extend(va)
            audits.append(dict(mode=mode,fold=fold,train_n=len(tr),validation_n=len(va),
                train_positive=int(pool.iloc[tr][TARGET].sum()),validation_positive=int(pool.iloc[va][TARGET].sum()),
                shared_groups=len(shared),affected_train_rows=int(np.isin(codes[tr],shared).sum()),
                affected_validation_rows=int(np.isin(codes[va],shared).sum()),
                train_id_sha256=id_hash(pool.iloc[tr].ID),validation_id_sha256=id_hash(pool.iloc[va].ID)))
            assignments.extend(dict(mode=mode,fold=fold,row_id=int(pool.iloc[i].ID),
                                    pool_index=int(i),group_code=int(codes[i]),group_hash=hashes[codes[i]]) for i in va)
        if sorted(seen)!=list(range(len(pool))): raise ValueError('Incomplete OOF partition')
    return audits,assignments


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',required=True);parser.add_argument('--data',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    cfg=ResearchConfig.read(args.config)
    _,pool,B,E=research_panels(load(args.data),cfg.spec)
    audits,assignments=fold_audit(pool)
    out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(audits).to_csv(out/'fold-audit.csv',index=False)
    pd.DataFrame(assignments).to_csv(out/'assignments-private.csv',index=False)
    save_json(out/'manifest.json',dict(mode='development_split_audit_only',new_fits=0,new_predictions=0,
        pool_n=len(pool),pool_sha256=id_hash(pool.ID),B_sha256=id_hash(B.ID),E_sha256=id_hash(E.ID),
        source_sha256=sha256(args.data),provenance=provenance(),test_scored=False))


if __name__=='__main__': main()
