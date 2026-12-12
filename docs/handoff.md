# Team handoff — prepared, not sent

Names have not been supplied. These role assignments are proposals for the coordinator
to confirm; no email, agent dispatch or message has been sent to either member.

| Role | PLAN mapping | Input / dependencies | Output / acceptance |
|---|---|---|---|
| Coordinator / owner | Tasks 1, 2, 3, 10–12 | PROPOSAL, audit, candidate design, independent code/science review | Approve/amend K01–K13 before stage 6; maintain shared dataset/split/config hash; Table 2 literature work, integrated tables and faithful outline. Main batch not started. |
| Member A — models/discrimination/calibration | Tasks 4–7, 10A | Verified XLS manifest; approved future roles/search; pipeline + schemas | Train-fold-safe CV; model fits/parameters/draws; predictions, ROC-AUC/AP/Brier/ECE/reliability by all variants. No test tuning; frozen bases during calibration; complete identical row IDs and actual version/run evidence. |
| Member B — SHAP/stability | Tasks 8–9, 10A | Frozen model pipeline/callable from A; fixed B/E IDs and feature units; proposed SHAP policy for review | Signed phi/base locally; aggregate importance/ranks, Top-10 and pair stability. Class=1 probability; same B/E and original 23 columns; residual checks plus eventual convergence assessment; no pair-independent CI. |
| Coordinator + both members | Tasks 10B–12, after future main authorization | Reviewed artifacts from A/B, at least five main seeds (ten candidate), literature | Recreate tables/figures and run→customer→metric provenance; review scientific claims and uncertainty. No pilot winner claim. |

Interfaces live in [artifacts.json](../schemas/artifacts.json), with explicitly
[synthetic examples](../examples/schema_examples.json). A/B can write analysis consumers
against these before scientific decisions are finalized. Join predictions to labels by
original `row_id`; joins between runs include `model`, `run_id`, `variant`, `class_id`
and `partition`. Never join by CSV row position. `seed` is training sample seed, not
model or explainer seed. Bootstrap membership includes `draw_index` so repeated customer
IDs remain distinguishable. Local manifest gives fixed ordered panels and content hashes.

The pipeline executes fixed pilot configurations, not proposed-main tuning. Member A
must implement and test approved CV/search/final-test writing after stage 6. Member B
must assess SHAP budget/convergence and the approximate uncertainty design before main.
Preserve schema version or explicitly migrate consumers if either interface changes.
