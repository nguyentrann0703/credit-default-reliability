from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from .preprocessing import make_preprocessor
import numpy as np
from sklearn.utils.class_weight import compute_sample_weight
from .data import FEATURES, TARGET


def make_candidate(candidate, seed, threads, max_iter=1000):
    name = candidate['model']
    params = candidate['params']
    estimators = {
        'lr': lambda: LogisticRegression(max_iter=max_iter,solver='lbfgs',random_state=seed,**params),
        'tree': lambda: DecisionTreeClassifier(random_state=seed,**params),
        'xgb': lambda: XGBClassifier(n_jobs=threads,random_state=seed,tree_method='hist',device='cpu',
                      objective='binary:logistic',eval_metric='logloss',scale_pos_weight=1,
                      subsample=1,colsample_bytree=1,**params),
    }
    return Pipeline([('preprocess',make_preprocessor(candidate['pay'])),('model',estimators[name]())])


def fit_weights(y, mode):
    if mode not in ('uniform','balanced') or set(np.unique(y))!={0,1}:
        raise ValueError('Binary labels and uniform/balanced required')
    w = compute_sample_weight('balanced',y) if mode=='balanced' else np.ones(len(y))
    if not np.isclose(w.sum(),len(y)):
        raise ValueError('Sample weight sum mismatch')
    return w


def fit_candidate(model, train, candidate):
    return model.fit(train[FEATURES],train[TARGET],model__sample_weight=fit_weights(train[TARGET],candidate['weight']))


def make_models(seed, threads):
    estimators = {
        'lr': LogisticRegression(C=1, max_iter=1000, solver='lbfgs', random_state=seed),
        'tree': DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, random_state=seed),
        'xgb': XGBClassifier(n_estimators=30, max_depth=2, learning_rate=.1,
            subsample=1, colsample_bytree=1, n_jobs=threads, random_state=seed,
            tree_method='hist', device='cpu', objective='binary:logistic', eval_metric='logloss'),
    }
    return {name: Pipeline([('preprocess', make_preprocessor()), ('model', model)]) for name,model in estimators.items()}
