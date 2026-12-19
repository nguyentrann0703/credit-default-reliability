# Match criteria, written before the rerun scored the test partition

Reference: results/evidence/main-v06-20261216 (original run).
Values are compared as stored, not after rounding.

1. Bindings hash and the hash of the 1,000 test bootstrap draws are equal.
2. 180 per-seed rows x 4 metrics (720 values): largest absolute difference <= 1e-9.
3. All 171 x 4 bootstrap intervals and 36 weight deltas: <= 1e-9.
4. Mean, SD and rank of SHAP importance (3 x 23): <= 1e-9, ranks identical.
5. Stability means, leave-one-out means, jackknife SEs (15 rows): <= 1e-9; non-zero counts identical.

MATCH: all five hold. MATCH TO REPORTED PRECISION: some value exceeds 1e-9 but every
value printed in the paper (4 decimals) and every rank is unchanged. Otherwise MISMATCH.
With anything but MATCH, both runs are reported. No result is chosen because it is favourable,
and the configuration is not changed. Post hoc analyses follow only after a MATCH.
