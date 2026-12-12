# Preparation stages 1–5 implementation plan

Scope: authorized preparation only; PROPOSAL and PLAN remain the scientific source.
Use Python in a worktree-local .venv, typed CSV interfaces, and a small CLI pipeline.
Candidates in EXPERIMENTAL_DESIGN are proposed, never protocol approval.

- [x] Stage 1: verify original XLS hash; loader and aggregate audit; dictionary and Tables 3/4 inputs.
- [x] Stage 2: populate proposed K01–K13, preserve RQs and required models/metrics; source notes and owner checkpoints.
- [x] Stage 3: schema and synthetic examples, versioned candidate/pilot configs, nonoverwriting manifests.
- [x] Stage 4: tested split/preprocess/train/calibrate/evaluate/explain/stability/report pipeline and role handoff.
- [x] Stage 5: synthetic smoke, real development-only two-resample CPU pilot, recorded outputs and limitations.
- [ ] Verify full suite, inspect tracked artifacts and original hashes, open PR and request coordinator's independent review.

Tests first: wrong schema/hash, ID leakage/alignment, disjoint roles, transform fit scope,
calibrator base immutability, class-1 probability selection, toy metrics, ties/undefined
rank correlation, probability-space SHAP additivity and end-to-end artifact integrity.
Review focus: duplicate profiles, undocumented codes, calibration/refit leakage, SHAP
scale consistency, customer versus run uncertainty, and no final-test evaluation.

Implementation units: src/credit_reliability/{data,preprocessing,split,models,
calibration,evaluation,explainability,stability,schema,reporting,pipeline}.py;
tests/test_contracts.py and tests/test_pipeline.py. Review is coordinated externally;
this worker does not spawn reviewers or merge before that review.
