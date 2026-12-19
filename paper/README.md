# Paper: Beyond Discrimination (English LaTeX manuscript)

Working draft of the English paper for the DSAI study. The structure follows the lecturer-approved outline in [PROPOSAL.md](../PROPOSAL.md). Every number comes from the v0.6 main-run evidence.

## Layout

| Path | Content |
|---|---|
| `main.tex` | Preamble, title block (authors and affiliation), section includes |
| `sections/*.tex` | Abstract, §1–§5, declarations (TODO), appendix and supplementary floats |
| `sections/floats_results_*.tex` | Result tables and figures, one file per results subsection |
| `references.bib` | Works from `docs/prereport/v06/source-log.csv`; read scope is in `docs/related_work_matrix.csv` |
| `lncs12/` | Submission version: at most 12 pages including references and appendix. Build with `sh paper/lncs12/build.sh`. It shares numbers, figures and `references.bib` with the full versions |
| `generated/` | Table rows and `\V{...}` number macros produced by `scripts/make_tables.py` (do not edit by hand) |
| `figures/` | English, presentation-only re-renders produced by `scripts/render_figures.py` |

## Template

The paper uses the Springer SVMult 5.4 contribution class (`svmult.cls`, bibliography style `spbasic`). This is a working choice and can be changed. The class is **not** copied into the repository, because its distribution terms were not checked. `build.sh` reads the local template folder through `TEXINPUTS`/`BSTINPUTS` and never modifies it.

## Build

```sh
# optional: SVMULT_DIR="/path/to/Springer LaTeX Template/styles"
sh paper/build.sh          # latexmk -pdf -no-shell-escape → paper/main.pdf (git-ignored)
```

This needs TeX Live with `latexmk`, `pdflatex`, `bibtex`, `tikz`, `booktabs`, `natbib`, `rotating`, `pdflscape` and the Times text fonts. It does not need `siunitx`, `multirow` or `helvet`.

## Regenerating tables and figures (no ML operations)

Run both scripts from the repository root.

```sh
python3 -I paper/scripts/make_tables.py
python3 -I paper/scripts/render_figures.py \
  --curve-grids <run>/report/exports/curve-grids.csv \
  --supplemental-curve-grids <run>/report/exports/supplemental-curve-grids.csv \
  --reliability <run>/evaluation/reliability.csv
```

- `make_tables.py` reads `results/evidence/main-v06-20261216/{final-metrics-ci,cross-weight-deltas,table7,table8,stability-flags}.csv`. Each file is checked against its SHA-256 in `provenance.json`. The script also reads `docs/prereport/v06/contrasts.csv`, checked against a pinned SHA-256, and the post hoc binning check `results/evidence/ece-sensitivity-20261219/per-seed.csv`, written by `ece_sensitivity.py` from saved predictions.
- `render_figures.py` documents the original saved-aggregate render. Its curve-grid and reliability inputs were lost with the original private artifacts and restored by the exact repeat of 2026-12-18 (`results/evidence/main-v06-rerun-20261218/`); apart from the run identifier they are byte-identical to the originals. They stay outside Git.
- Neither script fits, predicts, calibrates, explains, resamples or evaluates anything. Evidence was measured at source commit `8abc721` and published at evidence commit `1fc7077`.

## Conference Version (Springer LNCS, 12-Page Body Target)

`paper/lncs/` holds the shorter version. Its §1–§5 body has a 12-page presentation target; the current readable layout may exceed it, including body floats. References and appendices follow. This target does not establish compliance with an unspecified venue. Both versions reuse the same generated rows and numeric evidence. Experimental setup is in Methodology and Appendix C, and RQ3 spans importance and stability subsections; numbering need not duplicate the outline exactly.

- `lncs/sections/*.tex` hold the shortened prose, rewritten from the long version. `lncs/floats_*.tex` hold the condensed Table 2, Figure 1, Tables 3–4 and the result floats.
- `lncs/appendix.tex` holds A, data description; B, an expanded comparison of the selected credit-scoring studies and preprocessing; C, extended methodology; D, paired contrasts and full importance profiles; E, balanced results; F, full 23-feature SHAP summary plots. Platt and isotonic reliability panels complement the raw panel in the body.
- Build: `sh paper/lncs/build.sh`. It runs pdflatex and bibtex with no shell escape. `llncs.cls` and `splncs04.bst` are read from `LNCS_DIR`, by default `~/Downloads/LaTeX2e+Proceedings+Template+ZIP`; they are not vendored.
- Double-blind: set `\anonymoustrue` in `lncs/main.tex`.
- Figure 4 and the full SHAP plots are read from `figures/shap-*.png`, as in the long version.

## Open items

- Figure 4 and the full SHAP plots were drawn from a separate regeneration of draw 2101, whose arrays equal those of the exact repeat (see the Reproducibility paragraph). The four rendered PNGs are public since 2026-12-18 by owner decision. The SHAP arrays, models and client ID lists stay outside Git.
- Author names, ORCID iDs and the affiliation are filled in and need a final check by the authors. Contributions, funding, competing interests, ethics, code availability and acknowledgements are marked `\todo{...}`. The owner must supply them.

## Saved-Only Presentation Refresh

Use a separate presentation environment with Matplotlib, NumPy and PyMuPDF; do not upgrade the frozen experiment environment. From the repository root:

```sh
python paper/scripts/refresh_presentation.py --output paper/figures --receipt /path/to/local/receipt.json
```

The script verifies retained vector and Table 7/8 input hashes, splits vector panels at checked whitespace gutters, screens text clipping, and compares rendered crop overlays. It also draws earlier versions of the stability and importance plots, which the paper no longer uses. Original figures remain unchanged. Figure 2 keeps ROC/PR panels; the reliability figures (`figures/reliability-*.pdf`) are now drawn per model with clients per bin.

Figure 4 (`figures/shap-top5.png`) shows the top five predictors per model by decreasing mean absolute SHAP value for draw 2101, with feature-name tie-breaks. `figures/shap-full-{lr,tree,xgb}.png` show all 23. Figure 5 (`figures/figure5-stability.pdf`) and the appendix importance figure (`figures/importance-all.pdf`) are drawn from the hash-checked Table 8 and Table 7 CSVs. To redraw them, run `python paper/scripts/render_appendix_figures.py`; add `--reliability <run>/evaluation/reliability.csv` to redraw the reliability figures, and add `--arrays <folder>` (needs `shap` and the saved local arrays) to redraw the full SHAP plots. Neither mode fits a model, predicts or computes SHAP values.

The outline is a reference framework, not a requirement to reproduce every subsection number. Experimental setup is in Methodology, and RQ3 spans importance and stability subsections. The complete RQ list remains in Introduction. A 12-page body is a presentation target; actual PDF length, readable figures and venue rules must be checked independently.
