from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from .preprocessing import make_preprocessor


def make_models(seed, threads):
    estimators = {
        'lr': LogisticRegression(C=1, max_iter=1000, solver='lbfgs', random_state=seed),
        'tree': DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, random_state=seed),
        'xgb': XGBClassifier(n_estimators=30, max_depth=2, learning_rate=.1,
            subsample=1, colsample_bytree=1, n_jobs=threads, random_state=seed,
            tree_method='hist', device='cpu', objective='binary:logistic', eval_metric='logloss'),
    }
    return {name: Pipeline([('preprocess', make_preprocessor()), ('model', model)]) for name,model in estimators.items()}
