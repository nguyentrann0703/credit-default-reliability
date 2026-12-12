from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .data import FEATURES

CATEGORICAL = ['SEX', 'EDUCATION', 'MARRIAGE']
NUMERIC = [c for c in FEATURES if c not in CATEGORICAL]


def make_preprocessor():
    return ColumnTransformer([
        ('numeric', Pipeline([('scale', StandardScaler())]), NUMERIC),
        ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL),
    ], remainder='drop', sparse_threshold=0)


def category_diagnostics(fitted, X):
    categories = fitted.named_transformers_['category'].categories_
    return {name:int((~X[name].isin(known)).sum()) for name,known in zip(CATEGORICAL,categories)}
