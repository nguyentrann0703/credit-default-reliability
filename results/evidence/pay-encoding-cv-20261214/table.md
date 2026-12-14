# TRAIN-CV thăm dò: one-hot và hybrid

Mean ± SD mẫu (ddof=1), năm fold; hai strata trọng số riêng. Tham số được tune lại trong từng condition, không phải tác động nhân quả thuần của encoding.

| Model | Weight | PAY | Index | Params | ROC-AUC | AP |
|---|---|---|---:|---|---:|---:|
| lr | uniform | onehot | 8 | `{"C": 0.1}` | 0.768086 ± 0.015355 | 0.539888 ± 0.022913 |
| lr | uniform | hybrid | 4 | `{"C": 0.01}` | 0.766755 ± 0.015343 | 0.531712 ± 0.022035 |
| lr | balanced | onehot | 9 | `{"C": 0.1}` | 0.767917 ± 0.015349 | 0.538376 ± 0.023819 |
| lr | balanced | hybrid | 5 | `{"C": 0.01}` | 0.766765 ± 0.015476 | 0.531020 ± 0.022215 |
| tree | uniform | onehot | 32 | `{"max_depth": 4, "min_samples_leaf": 50}` | 0.732841 ± 0.020469 | 0.476398 ± 0.029213 |
| tree | uniform | hybrid | 28 | `{"max_depth": 4, "min_samples_leaf": 20}` | 0.742743 ± 0.018382 | 0.489874 ± 0.022586 |
| tree | balanced | onehot | 33 | `{"max_depth": 4, "min_samples_leaf": 50}` | 0.737380 ± 0.012727 | 0.476559 ± 0.024769 |
| tree | balanced | hybrid | 35 | `{"max_depth": 4, "min_samples_leaf": 50}` | 0.751418 ± 0.016278 | 0.499969 ± 0.023031 |
| xgb | uniform | onehot | 32 | `{"learning_rate": 0.05, "max_depth": 3, "n_estimators": 200}` | 0.780733 ± 0.013559 | 0.552371 ± 0.020895 |
| xgb | uniform | hybrid | 40 | `{"learning_rate": 0.1, "max_depth": 3, "n_estimators": 100}` | 0.780940 ± 0.012531 | 0.553547 ± 0.016352 |
| xgb | balanced | onehot | 33 | `{"learning_rate": 0.05, "max_depth": 3, "n_estimators": 200}` | 0.779742 ± 0.013499 | 0.551245 ± 0.021355 |
| xgb | balanced | hybrid | 41 | `{"learning_rate": 0.1, "max_depth": 3, "n_estimators": 100}` | 0.780948 ± 0.014360 | 0.556117 ± 0.022037 |

Chênh lệch **hybrid − onehot**, matched weight:

| Model | Weight | Δ ROC-AUC | Δ AP |
|---|---|---:|---:|
| lr | uniform | -0.001332 | -0.008176 |
| lr | balanced | -0.001152 | -0.007356 |
| tree | uniform | +0.009902 | +0.013476 |
| tree | balanced | +0.014038 | +0.023410 |
| xgb | uniform | +0.000206 | +0.001175 |
| xgb | balanced | +0.001206 | +0.004873 |

Chỉ mô tả TRAIN-CV có điều kiện theo tuning; folds không độc lập, không CI/t-test hay kết luận test. Không có calibration/SHAP mười seed hybrid; chưa kiểm robustness RQ2/RQ3.

Xem [phương pháp và tái lập](../../../docs/pay_encoding_cv.md), [CSV 12 conditions](conditions.csv), [CSV deltas](deltas.csv), [provenance và SHA256](metadata.json).
