import numpy as np

PREDICTION_COLUMNS = ['run_id','model','seed','variant','row_id','partition','class_id','y_true','p_default']


def validate_predictions(frame, truth):
    if frame.empty or not truth or list(frame.columns) != PREDICTION_COLUMNS or frame.isna().any().any():
        raise ValueError('Prediction schema or missing field')
    for col in ('seed','row_id','class_id','y_true'):
        values=frame[col].to_numpy()
        if not np.issubdtype(values.dtype,np.number) or np.issubdtype(values.dtype,np.bool_) or not np.isfinite(values).all() or (values!=np.floor(values)).any():
            raise ValueError(f'Integer {col} required')
    if not frame.y_true.isin([0,1]).all() or (frame.seed<0).any():
        raise ValueError('Invalid seed/label')
    if frame.groupby('run_id').seed.nunique().gt(1).any():
        raise ValueError('Run must map to a single resample seed')
    if frame.duplicated(['run_id','model','variant','row_id','partition','class_id']).any():
        raise ValueError('Duplicate prediction key')
    if not frame.class_id.eq(1).all() or not frame.variant.isin(['raw','platt','isotonic']).all():
        raise ValueError('Unknown class or variant')
    if not frame.model.isin(['lr','tree','xgb']).all() or not frame.partition.eq('dev_eval').all():
        raise ValueError('Preparation accepts dev_eval predictions only')
    p = frame.p_default.to_numpy()
    if not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Invalid p_default')
    for row in frame.itertuples():
        if row.row_id not in truth or truth[row.row_id] != row.y_true:
            raise ValueError('Customer ID/label alignment mismatch')
    for _,group in frame.groupby(['run_id','model','variant','partition','class_id']):
        if set(group.row_id) != set(truth):
            raise ValueError('Incomplete evaluation customer panel')
