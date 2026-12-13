from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.preprocessing import FunctionTransformer
import numpy as np
from .data import FEATURES

CATEGORICAL = ['SEX', 'EDUCATION', 'MARRIAGE']
NUMERIC = [c for c in FEATURES if c not in CATEGORICAL]
PAY = ['PAY_0','PAY_2','PAY_3','PAY_4','PAY_5','PAY_6']


def positive_pay(x):
    return np.maximum(np.asarray(x),0)


def pay_flags(x):
    return np.concatenate([(np.asarray(x)==code).astype(float) for code in (-2,-1,0)],axis=1)


def flag_names(transformer, names):
    return np.array([f'{name}_eq_{code}' for code in (-2,-1,0) for name in names],dtype=object)


def make_preprocessor(pay='numeric'):
    if pay not in ('numeric','onehot','hybrid'):
        raise ValueError('Unknown PAY encoding')
    numeric = NUMERIC if pay=='numeric' else [c for c in NUMERIC if c not in PAY]
    categorical = CATEGORICAL + (PAY if pay=='onehot' else [])
    transformers = [
        ('numeric', Pipeline([('scale', StandardScaler())]), numeric),
        ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical),
    ]
    if pay=='hybrid':
        transformers.extend([
            ('pay_positive',Pipeline([('positive',FunctionTransformer(positive_pay,feature_names_out='one-to-one')),
                                      ('scale',StandardScaler())]),PAY),
            ('pay_flags',FunctionTransformer(pay_flags,feature_names_out=flag_names),PAY)])
    return ColumnTransformer(transformers, remainder='drop', sparse_threshold=0)


def category_diagnostics(fitted, X):
    return {c:r['count'] for c,r in unknown_diagnostics(fitted,X).items()}


def unknown_diagnostics(fitted, X):
    categories = fitted.named_transformers_['category'].categories_
    columns = next(cols for name,_,cols in fitted.transformers_ if name=='category')
    result = {}
    for name,known in zip(columns,categories):
        unknown = X.loc[~X[name].isin(known),name]
        result[name] = dict(count=len(unknown),rate=len(unknown)/len(X) if len(X) else 0.,
                            codes={str(k):int(v) for k,v in unknown.value_counts().items()},
                            all_zero_group=bool(len(unknown)))
    return result
