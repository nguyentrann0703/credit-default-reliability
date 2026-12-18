# Post hoc calibration sensitivity (2026-12-19)

Recomputes calibration measures from the saved test predictions of the exact
repeat `main-v06-rerun-20261218-r01`, as set out in [plan.md](plan.md). The plan was
written before these values were computed, but after the main test results were known.
No model fit, calibration fit, prediction, SHAP run or bootstrap was performed.

- `per-seed.csv`: 180 panels (weighting, model, variant, draw) with eight ECE
  binnings, slope and intercept. Aggregates only; no client-level data. Empty values
  mark draws with a probability of exactly 0 or 1.
- Check: the 10-bin equal-width ECE equals the saved main-run value in all 180 panels
  (tolerance 1e-12).

Results for uniform weights, raw probabilities:

- The tree has a lower mean ECE than LR under all eight binnings (8 to 10 of 10 draws).
- XGBoost has a lower mean ECE than the tree with 5, 10 and 15 equal-width bins; the
  tree is lower in the other five cases.
- The isotonic tree has a lower mean ECE than the raw tree under all eight binnings.
- The slope is 1.007 for XGBoost, 0.969 for LR and 0.951 for the tree, so the slope
  does not favour the tree over LR.

Reproduce (predictions are kept outside Git):

    python paper/scripts/ece_sensitivity.py --predictions <run>/evaluation/predictions.csv
