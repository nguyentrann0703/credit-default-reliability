FEATURES = ['LIMIT_BAL','SEX','EDUCATION','MARRIAGE','AGE','PAY_0','PAY_2','PAY_3','PAY_4','PAY_5','PAY_6',*[f'BILL_AMT{i}' for i in range(1,7)],*[f'PAY_AMT{i}' for i in range(1,7)]]
TARGET = 'default payment next month'

import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

XLS_SHA256 = '30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(frame):
    if list(frame.columns) != ['ID', *FEATURES, TARGET]:
        raise ValueError('Expected original 25-column schema in original order')
    if frame.ID.isna().any() or frame.ID.duplicated().any():
        raise ValueError('Missing or duplicate row ID')
    if not frame[TARGET].isin([0,1]).all():
        raise ValueError('Target must be binary default=1')
    if not all(pd.api.types.is_numeric_dtype(t) for t in frame.dtypes):
        raise ValueError('Expected numeric original fields')
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError('Nonfinite values require a documented amendment')


def load(path):
    if sha256(path) != XLS_SHA256:
        raise ValueError('Original XLS checksum mismatch; never silently substitute bytes')
    frame = pd.read_excel(path, sheet_name='Data', header=1, engine='xlrd')
    validate(frame)
    return frame


def audit(frame):
    groups = frame.groupby(FEATURES, dropna=False)[TARGET].nunique()
    categorical = ['SEX','EDUCATION','MARRIAGE', *FEATURES[5:11]]
    summary = frame[FEATURES].describe(percentiles=[.01,.25,.5,.75,.99]).T
    summary['zero_count'] = frame[FEATURES].eq(0).sum()
    summary['negative_count'] = frame[FEATURES].lt(0).sum()
    return dict(rows=len(frame), columns=len(frame.columns), predictors=len(FEATURES),
        missing_cells=int(frame.isna().sum().sum()), id_duplicate_extra_rows=int(frame.ID.duplicated().sum()),
        full_row_duplicate_extra_rows=int(frame.duplicated().sum()),
        predictor_duplicate_extra_rows=int(frame.duplicated(FEATURES).sum()),
        predictor_label_duplicate_extra_rows=int(frame.duplicated([*FEATURES,TARGET]).sum()),
        conflicting_profile_groups=int((groups>1).sum()),
        class_counts={str(k):int(v) for k,v in frame[TARGET].value_counts().sort_index().items()},
        default_rate=float(frame[TARGET].mean()),
        category_counts={c:{str(k):int(v) for k,v in frame[c].value_counts().sort_index().items()} for c in categorical},
        numeric_summary=summary.reset_index(names='feature').to_dict(orient='records'))
