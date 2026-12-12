# Stages 1–5 preparation review evidence

Code commit: 56dd3d0040539933ad651dfee20ff2d22e84d4a7; run from clean worktree; exact code SHA256 30a94f6098e44f9c874333e1e89377b203c93e5302400aefe0b0ea5428a42f88.
Verification: 13 passed in 4.01s; artifact/schema/ID/probability/SHAP/hash checks passed.
Real pilot elapsed 2.576s; peak process RSS 359514112 bytes; zero warnings.
Two resamples × LR/shallow tree/XGBoost × raw/Platt/isotonic; 4320 development predictions, 18 metric rows, 2208 signed phi rows, 138 importance rows, 3 stability pairs.
Final test: 6000 customers unscored. train/calibration/dev_eval subsets=1200/800/240, B=8 E=16, one SHAP permutation, at most four CPU threads.

Audit: 30000 rows, 23 predictors, 6636 defaults (22.12%), zero missing/duplicate IDs/full rows; 56 repeated predictor extra rows, 35 predictor+label extra rows, 21 conflicting-label profiles. All raw values retained.

Candidate K01–K13 remain proposed. Owner review before stage 6: profile-group sensitivity, PAY numeric-code assumption, calibration logit score, fixed outer split/conditional variability, SHAP budget/convergence and CI estimands.
Pilot cannot establish a model winner, SHAP rank convergence or scientific RQ answers. Main CV/tuning, >=5-seed experiment, final-test evaluation, uncertainty estimates and full literature review were not run.

Local customer artifacts: `results/runs/pilot-20261213-03/`. Full local review report is outside the repository. Independent review/merge pending.
