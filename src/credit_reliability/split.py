"""Fixed stratified customer roles, shared by every model and resample."""
from sklearn.model_selection import train_test_split
from .data import TARGET, validate


def partition(frame, seed):
    validate(frame)
    development, test = train_test_split(frame, test_size=.2, stratify=frame[TARGET], random_state=seed)
    train, held = train_test_split(development, test_size=.25, stratify=development[TARGET], random_state=seed+1)
    calibration, dev_eval = train_test_split(held, test_size=.5, stratify=held[TARGET], random_state=seed+2)
    return dict(train=train.copy(), calibration=calibration.copy(), dev_eval=dev_eval.copy(), test=test.copy())


def subset(frame, n, seed):
    if n >= len(frame):
        return frame.copy()
    chosen, _ = train_test_split(frame, train_size=n, stratify=frame[TARGET], random_state=seed)
    return chosen.copy()
