# Run preparation tools locally

Tested on macOS arm64 with Python **3.11.15**, worktree-local `.venv`. No other Python/OS
combination has been tested. `pyproject.toml` declares minimum Python 3.11; this is not
a claim that every newer version is verified. `requirements.lock` freezes the actual
environment, including transitive dependencies. No global install is needed.

```sh
uv venv --python 3.11.15 .venv
uv pip install --python .venv/bin/python -r requirements.lock
PYTHONPATH=src .venv/bin/python -m credit_reliability.audit_cli
.venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m credit_reliability.pipeline --config configs/pilot.json --output results/runs/pilot-unique-name
```

Obtain the official XLS using the URL in [data manifest](../data/manifest.json), extract
the named member and place it at `data/raw/uci_credit_default.xls`. Loader requires the
recorded SHA256. Do not add the XLS/archive or `.venv` to Git. This preparation reused
verified local bytes; it did not redownload. Raw bytes are never modified by these tools.

The pilot CLI enforces small preparation caps and rejects main mode. A fresh output
directory is required (existing paths fail); output files never silently overwrite a run.
`configs/experiment.json` is a machine-readable **proposed main** specification, not an
executable batch. Use no config containing a host-specific absolute path in Git.
The data argument can reference an external local cache when needed.

Modules separate loading/audit, preprocessing, splitting, baseline training, calibration,
metrics, explanation, stability and reporting. Per-model sklearn pipelines learn numeric
scales/category vocabulary only during model.fit on a train draw. Platt and isotonic use
only frozen-model predictions on calibration. SHAP masks original columns before the
fitted transformation, so encoded feature groups remain a single explanation unit.
All families use `p_default`, a common independent background and fixed reference panel.

Artifacts: customer predictions, bootstrap memberships and signed SHAP CSVs remain in
ignored `results/runs/<run>/`; aggregate metrics, reliability bins, importance/ranks,
stability, fit metadata, timing, warnings and manifest are generated alongside them.
The local manifest stores config/code/source/artifact hashes, exact versions, Git commit
plus dirty state, roles and panel IDs, timings and process peak RSS. RSS is process-level
high-water memory, not a per-model allocation measurement. Threadpoolctl limits CPU pools
Nonfinite estimator configuration sentinels (XGBoost's default missing=`nan`) are encoded
as strings in strict JSON metadata; prediction/SHAP nonfinite values fail validation.
to ≤4; XGB also has n_jobs≤4 and CPU hist/device parameters. SHAP stays sequential.

The manifest's paths are relative to its run directory. Its hash map intentionally covers
CSV/config/fit/warnings files; report and manifest are generated last and are not recursive
hash inputs. A separate sanitized evidence summary can commit hashes and aggregate counts
without customer IDs. Recreate the human-readable run report from the CSVs and manifest
with `credit_reliability.reporting.write_report`; no notebook/server/dashboard is required.

Interpretation and remaining work: [candidate design](../EXPERIMENTAL_DESIGN.md),
[audit](data_audit_report.md), [handoff](handoff.md). Pilot values cannot populate final
Tables 5–8 as scientific results. Table 3 raw facts and Table 4 proposed preprocessing
inputs have separate committed CSVs. The protected outline/PDF and simulated concept HTML
are never edited or populated with real pilot scores.
