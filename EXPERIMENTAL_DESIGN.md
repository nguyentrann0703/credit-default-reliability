# Experimental design — candidate v0.1

**Status: PROPOSED for owner review, 2026-12-13. Not locked, preregistered or approved.**
This is the stages 1–5 preparation deliverable. The approved outline in
[PROPOSAL](PROPOSAL.md) remains authoritative. Pilot results check software feasibility;
they cannot establish a winning model, novelty or answers to the RQs. Stage 6 requires
owner review of this document, the audit and amendments before any main experiment.

## Fixed research requirements

1. **RQ1:** How do Logistic Regression, Shallow Decision Tree, and XGBoost compare in terms of predictive discrimination?
2. **RQ2:** Do models with stronger predictive discrimination also provide better-calibrated probabilities, and how do post-hoc calibration techniques affect probability reliability?
3. **RQ3:** How stable are SHAP-based global feature explanations across repeated training samples, and how does explanation stability differ among the evaluated models?

One dataset: UCI Default of Credit Card Clients. Models: Logistic Regression, Shallow
Decision Tree, XGBoost. ROC-AUC/AP; binary Brier/ECE/reliability; raw/Platt/isotonic;
SHAP mean absolute importance/Top-10; Spearman and Top-5/Top-10 Jaccard. Main prediction
evaluation requires at least 5 seeds; stability at least 5, preferably 10. All model
comparisons pair the same customers, roles, train draws, background and reference.

## Concrete candidates K01–K13

Every row below is **proposed**, including values exercised successfully by the pilot.
Sources S1–S7 are recorded with read scope in [source notes](docs/protocol_sources.md).

| Key | Candidate and rationale | Status / evidence |
|---|---|---|
| K01 | Fixed stratified split: 60% train, 10% calibration, 10% development evaluation, 20% final test. This refines the original 60/20/20 direction by assigning separate roles within the 20%. Train-only 3-fold CV selects hyperparameters; calibration fits no model choices. Final test is sealed until stage 6 approval and completed development. | Proposed; S2, S3; pilot tests role isolation. |
| K02 | Outer split seed 271828 (inner role seeds +1,+2); main train-resample seeds 2101–2110, fixed model seed 31415, fixed explainer seed 161803, CV seed 57721. Pilot only 1101/1102. Same seed map across families. Ten train resamples estimate conditional variability; they are not ten independent datasets. | Proposed; requirement ≥5 preserved, ten preferred. |
| K03 | Preserve raw bytes/ID and anomalous codes. Exclude ID/target from X. One-hot SEX/EDUCATION/MARRIAGE without inventing code meanings, unknown categories all-zero and logged by diagnostics; standardize numeric variables, including PAY code baseline. Fit all transforms per CV training fold/per resample only. No deletion, winsorization, SMOTE or class weighting. | Proposed from measured audit; PAY numerical spacing and profile overlap are limitations. |
| K04 | Tune once on fixed train pool excluding background: LR C ∈ {0.1,1,10}; tree (depth,leaf) ∈ {(2,20),(3,20),(4,20),(3,50)}; XGB (depth,rate,trees) ∈ {(2,.05,100),(3,.05,100),(2,.1,100),(2,.05,200)}. Three stratified CV folds, mean ROC-AUC maximum, 33 total CV fits plus 3 selected refits. Freeze selected parameters before resampling; no per-seed tuning. Tie within 1e-4 AUC: higher mean AP, then lower complexity (LR smaller C; tree shallower then larger leaf; XGB fewer trees, shallower depth, smaller rate), then listed order. | Proposed modest CPU budget; no tuning was run in pilot. S3/S5. |
| K05 | Disable XGB early stopping; use finite n_estimators candidates chosen by train-only CV. This avoids a second validation role inside every fold. If early stopping is added later, allocate an inner train-fold holdout, never calibration/dev/test, and amend before use. | Proposed; S5 documents monitoring role. |
| K06 | Keep base model frozen. Platt logistic map on z=logit(clip(p_default,1e-6,1−1e-6)), intercept plus slope, C=1e6 (weak regularization), no class weights; isotonic fits p_default with out_of_bounds=clip. Fit both on calibration only, keep both as reported variants. This explicit score avoids version-dependent CalibratedClassifierCV score defaults. No threshold selection. | Proposed; S2; own mapping tested. Small calibration can overfit isotonic. |
| K07 | ECE=Σ_b n_b/n · |mean(y_b)−mean(p_b)|, ten equal-width bins on [0,1]. Bins left closed/right open, last includes 1; empty bins contribute zero and retain count=0 with NA means. Binary Brier=mean((p−y)²), no extra factor 2. Same rule for every model/variant/run, report bin counts. | Proposed diagnostic definition; S2/S6. ECE depends on binning, Brier also reflects discrimination. |
| K08 | Primary explanation target: fitted **raw base pipeline**, class default=1, scalar probability p_default in [0,1], identity link for all three families. Calibrated pipeline SHAP is outside primary RQ3 candidate; this avoids mixing calibrator changes with training stability. Report raw explanation target explicitly alongside calibration comparisons. | Proposed; common scale required by outline; S4/S7. |
| K09 | Common model-compatible PermutationExplainer applied to predict_proba→class 1 callable for all families, Independent masker on original 23 columns. Candidate main budget five forward/reverse permutations per reference row; pilot one only. Additivity residual ≤1e-5 is an interface check, not convergence evidence. Candidate sensitivity: five versus ten permutations on the same development panel before main approval if cost permits. | Proposed; S4 documents approximate permutations. Uniform callable avoids LR log-odds versus tree raw-margin mismatch. |
| K10 | Fixed train-derived background B: 32 customers selected stratified from initial train, excluded from resampling/tuning pool. Fixed E: 128 from dev_eval, not test or calibration. Save ordered IDs and hashes, use exactly the same B/E for all models/resamples. Pilot B=8 and E=16. Labels used only for stratified selection, not explanation fit. | Proposed; S4; independent masking breaks feature dependence, particularly correlated bills/payments. |
| K11 | Stratified bootstrap of customers within fixed train pool, with replacement and original per-class counts for main. Each seed creates a distinct draw shared by models. Refit preprocess/model only on draw, refit each calibrator on fixed calibration pool. Background/reference fixed, model/explainer seeds fixed. This isolates sample variation while keeping algorithm/explainer randomization controlled. | Proposed design; pilot draws ~1200 customers twice. Conditioning on one split/B/E limits generalization. |
| K12 | Mask original feature units before preprocessing. A nominal column and all its encoded levels move together; do not sum absolute dummy contributions. For feature j, I_j=mean_E |phi_ij|, rank descending with average ties for Spearman. Top-k cuts ties deterministically by ascending original feature name; report tied/zero counts, never jitter. k=5/10 of 23. Constant importance gives Spearman NA with reason; Jaccard remains deterministic but flag uninformative rankings. | Proposed; S7 plus explicit conventions; tested ties/zeros. |
| K13 | Report per-run scores and mean/SD over ten train resamples, conditional on fixed split/tuning/calibration/B/E; no inferential t-interval treating overlapping bootstraps as independent trials. For fixed fitted models, candidate paired stratified customer bootstrap (1000 draws, percentile 95% CI) of final-test predictions for AUC/AP/Brier/ECE and differences, with the same sampled IDs across all conditions. Average per-run metrics within each customer draw for an ensemble-of-runs summary, not pooled pseudo-independent rows. Stability pair means use all run pairs descriptively; uncertainty uses delete-one-run jackknife (recompute pair mean with each run removed), explicitly approximate and conditional, never pair count as independent n. No CI in two-run pilot. | Proposed; distinguish customer sampling uncertainty from training variability. Ten runs make stability intervals tentative; no population-causal inference. |

## Development execution and leakage controls

1. Audit original bytes globally for schema/category/class counts; labels may be read for
   audit/stratification. Save split membership, keep test data out of all fit/selection/SHAP paths.
2. Establish B before CV; exclude its IDs from model train pool. For each CV candidate/fold,
   instantiate a new complete preprocessing+estimator pipeline and fit only fold-train.
   Freeze winning parameters using CV only; dev_eval diagnoses implementation and estimates
   development performance, without choosing a reported scientific winner.
3. Resample train customers; same draw across LR/tree/XGB. Fixed model seeds control model
   randomness. Calibration rows never refit the base estimator or its transformer. Persist
   draw index because bootstrap repeats IDs and row_id alone is not a draw key.
4. For each frozen base, fit Platt and isotonic independently on the fixed calibration set;
   predict all three variants on exactly the same evaluation IDs. Record all four metrics
   for every variant because ties or a negative fitted Platt slope can alter discrimination.
   Plot reliability by p_default, not multiclass maximum confidence.
5. Explain raw base probability on fixed E with fixed B in original feature units. Independent
   masking is an interventional approximation, not a conditional or causal attribution game.
   Record phi/base/additivity residual, signed values locally, mean absolute importance/ranks,
   explainer seed/permutation budget. Sampling error and correlation can affect rankings.
6. Compare ranks per family across training draws. Compare family distributions descriptively;
   three families on one historical dataset do not support general claims about all models.

Exact-profile audit found repeated predictors under distinct IDs and conflicting labels.
The row-stratified candidate retains customers, with cross-role profile overlaps quantified.
This can make evaluation optimistic even without identical IDs; owner should review whether
to require a grouped-profile sensitivity before main. This sensitivity would keep the same
dataset/model/RQs but changes the estimand and must be amended before execution. No profile
is removed based on its target. Negative balances and unusual codes remain observations,
not presumed errors or causes of default.

## What stages 1–5 run, and what remains

The executable CLI accepts only smoke/pilot, at most two resamples, at most four CPU threads,
train≤2000, calibration≤1000, dev_eval≤500, background/reference≤32, ≤2 SHAP permutations.
Pilot config uses 1200/800/240 rows, 8/16 panels, one permutation, six base fits total.
Pilot LR C=1, tree depth=3/leaf=20, XGB depth=2/rate=.1/30 trees are fixed inexpensive
interface configurations, **not tuned winners or main values**. Raw/Platt/isotonic are all run.
Real pilot uses only train/development pools and leaves 6000 final-test customers unscored.

The candidate total main training budget is 33 CV fits, 3 selection refits and 30
resample base fits (66 base fits), plus two calibrators per evaluated base. These counts
are estimates for review, not an authorization to run. Main config is deliberately rejected
by the CLI. Main CV/tuning, ≥5-seed batch, final-test
evaluation, uncertainty estimation, figures/manuscript conclusions and systematic Related
Work remain future work. The source notes are targeted method reading, not the 15–25-paper
review from PLAN Task 2. No PREREGISTRATION file is created.

## Owner checkpoints and amendments

Before stage 6, review K01–K13, profile-group sensitivity, PAY coding assumption, calibration
score definition, fixed-versus-repeated outer splits, main SHAP convergence/cost, and CI estimand.
Approve or amend explicitly; record date, decision owner, rationale, affected config/hash,
and which outputs must rerun. Record approvals in a future amendment; absence of objections
is not approval. Keep holdout sealed if development debugging requires changes.

| Version | Date | Change | Scientific approval |
|---|---|---|---|
| 0.1 | 2026-12-13 | Initial candidates based on original-byte audit and bounded interfaces | Pending owner review |

Implementation and usage: [pipeline guide](docs/pipeline_guide.md).
Delegation interfaces: [handoff](docs/handoff.md). No messages to team members have been sent.
