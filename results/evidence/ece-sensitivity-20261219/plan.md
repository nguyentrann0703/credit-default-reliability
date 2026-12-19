# Post hoc calibration sensitivity: plan

Written on 2026-12-19, before any of these values were computed and after the
main test results were known. It is a post hoc check. The primary measure stays
the ECE with 10 equal-width bins.

- Input: `evaluation/predictions.csv` of the exact repeat `main-v06-rerun-20261218-r01`
  (outside Git). No model is fitted, calibrated or explained, and no bootstrap is run.
- ECE with 5, 10, 15 and 20 bins, equal-width and equal-frequency, for all 18
  combinations of weighting, model and calibration variant, averaged over the ten draws.
- Equal-frequency bins use the sample quantiles of the predicted probabilities as
  edges. Equal probabilities always share a bin, so a tree may fill fewer bins.
- Calibration slope and intercept: logistic regression of the outcome on the logit
  of the probability. The intercept is estimated with the slope fixed at 1. Draws
  with a probability of exactly 0 or 1 have no logit; they are counted and left out.
- Check: the 10-bin equal-width values must reproduce the saved main-run ECE.
- Questions: in how many draws is the ECE of the tree below that of LR, XGBoost below
  LR, XGBoost below the tree, and the isotonic tree below the raw tree? Does the
  order of the means change with the binning?
- All results are reported, whichever way they point.
