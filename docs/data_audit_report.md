# Original-byte audit — 2026-12-13

This is a measured dataset audit, not evidence of model performance or a causal analysis.
Reproduce with `PYTHONPATH=src .venv/bin/python -m credit_reliability.audit_cli`.

## Provenance and schema

Official UCI 350 XLS bytes were reused from the coordinator's download, copied to ignored
`data/raw/uci_credit_default.xls`, not downloaded again. SHA256
`30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933`, 5,539,328 bytes.
Loader independently verifies SHA256 before reading sheet `Data`, `header=1` with xlrd.
Exactly 30,000 rows × 25 columns: ID, 23 predictors, `default payment next month`.
All fields numeric integer in the original file; target 1 means default. ID is never X.
Original source/attribution/license: [data manifest](../data/manifest.json),
[UCI](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients).
The source lists CC BY 4.0; code licensing is a separate question, not changed here.

## Measured aggregates

| Check | Result |
|---|---:|
| Missing cells | 0 |
| Duplicate ID rows beyond first | 0 |
| Duplicate complete rows including ID | 0 |
| Duplicate predictor rows beyond first, ignoring ID and target | 56 |
| Duplicate predictor+target rows beyond first, ignoring ID | 35 |
| Predictor profile groups with both labels | 21 |
| Non-default | 23,364 |
| Default | 6,636 (22.12%) |
| AGE min / median / max | 21 / 34 / 79 |
| LIMIT_BAL min / median / max (NTD) | 10,000 / 140,000 / 1,000,000 |

Counts use pandas duplicated with keep-first; they are extra rows, not counts of groups.
Identical predictors need not imply the same person; unique original IDs are preserved.
For candidate split seed 271828, 15 exact predictor profiles occur in both train and test;
8 in train/calibration and 5 in train/dev_eval. See [profile overlap audit](profile_overlap_audit.csv).
This diagnostic sees no test predictions or performance. Retaining profiles limits evaluation
independence; a group-based sensitivity is proposed for owner decision before main.

SEX has codes 1 (11,888) and 2 (18,112). EDUCATION includes 0 (14), 5 (280), 6 (51),
outside source-described 1–4. MARRIAGE includes 0 (54), outside source-described 1–3.
All six PAY status columns include -2 and 0, whose meanings are not specified by the
official variable description read here; do not silently label them paid/no consumption.
Observed PAY range is -2 through 8; not every integer appears in every month.
Detailed counts are in [data_audit.json](data_audit.json) and field definitions in
[data_dictionary.csv](data_dictionary.csv). No unsupported code is relabeled or dropped.

Negative bill entries occur in every month (590–688 per column); the minimum across
bill columns is -339,603 NTD. Largest bill is 1,664,089 NTD (BILL_AMT3), and largest
previous payment is 1,684,259 NTD (PAY_AMT2). Previous payments contain no negatives;
zero payments range from 5,249 to 7,173 customers per month. Bill zeros range from
2,008 to 4,020. These values flag distributional tails and accounting questions, not
proven data errors. No clipping/deletion is applied. Per-column min/1st/25th/median/
75th/99th/max, mean/SD, negative and zero counts: [numeric audit](numeric_audit.csv).
Quantiles use pandas' default linear interpolation; nominal-code means are not interpreted.

## Candidate preprocessing and limitations

[Table 3 input](table3_dataset_characteristics.csv) contains raw measured characteristics;
[Table 4 input](table4_preprocessing_summary.csv) lists **proposed**, not approved,
transformations. The pilot standardizes numeric fields and one-hot encodes three nominal
columns inside each training pipeline. PAY codes remain numerical as a transparent baseline
with questionable spacing; stage 6 should review an encoding sensitivity before main.
Unexpected nonfinite data fail validation rather than silently imputing new evidence.

This historical Taiwanese customer dataset supports a bounded predictive comparison.
The audit cannot establish representative contemporary lending performance, fairness,
temporal validity or causes of default. Repeated profiles and correlated monthly variables
are explicit limitations for random-split evaluation and independent-mask SHAP.
Only aggregate reports are committed; no customer-level row examples are published.
