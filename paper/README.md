# Paper: Beyond Discrimination (English LaTeX manuscript)

Working draft of the English paper for the DSAI study. The structure follows the lecturer-approved outline in [PROPOSAL.md](../PROPOSAL.md). Every number comes from the v0.6 main-run evidence.

## Layout

| Path | Content |
|---|---|
| `main.tex` | Preamble, title block (authors and affiliations are TODO), section includes |
| `sections/*.tex` | Abstract, §1–§5, declarations (TODO), appendix and supplementary floats |
| `sections/floats_results.tex` | Tables 5–8, contrast tables, Figures 2–5 and the importance figure |
| `references.bib` | Works from `docs/prereport/v06/source-log.csv`; read scope is in `docs/related_work_matrix.csv` |
| `generated/` | Table rows and `\V{...}` number macros produced by `scripts/make_tables.py` (do not edit by hand) |
| `figures/` | English, presentation-only re-renders produced by `scripts/render_figures.py` |

## Template

The paper uses the Springer SVMult 5.4 contribution class (`svmult.cls`, bibliography style `spmpsci`). This is a working choice and can be changed. The class is **not** copied into the repository, because its distribution terms were not checked. `build.sh` reads the local template folder through `TEXINPUTS`/`BSTINPUTS` and never modifies it.

## Build

```sh
# optional: SVMULT_DIR="/path/to/Springer LaTeX Template/styles"
sh paper/build.sh          # latexmk -pdf -no-shell-escape → paper/main.pdf (git-ignored)
```

This needs TeX Live with `latexmk`, `pdflatex`, `bibtex`, `tikz`, `booktabs`, `natbib`, `rotating` and `mathptmx`. It does not need `siunitx`, `multirow` or `helvet`.

## Regenerating tables and figures (no ML operations)

Run both scripts from the repository root.

```sh
python3 -I paper/scripts/make_tables.py
python3 -I paper/scripts/render_figures.py \
  --curve-grids <run>/report/exports/curve-grids.csv \
  --supplemental-curve-grids <run>/report/exports/supplemental-curve-grids.csv \
  --reliability <run>/evaluation/reliability.csv
```

- `make_tables.py` reads `results/evidence/main-v06-20261216/{final-metrics-ci,cross-weight-deltas,table7,table8,stability-flags}.csv`. Each file is checked against its SHA-256 in `provenance.json`. The script also reads `docs/prereport/v06/contrasts.csv`, checked against a pinned SHA-256.
- `render_figures.py` reads saved aggregates only. The curve grids are checked against the hashes in `report/manifest.json` and the reliability bins against `figure3_input` in `provenance.json`. Table 7, Table 8 and the stability flags are checked against `provenance.json`. The curve grids and reliability bins live in the private run folder `main-v06-20261216-r01`, outside Git. Point the arguments at that local copy.
- Neither script fits, predicts, calibrates, explains, resamples or evaluates anything. Evidence was measured at source commit `8abc721` and published at evidence commit `1fc7077`.

## Conference version (Springer LNCS, body ≤ 12 pages)

`paper/lncs/` holds the conference version. Its body (§1–§5) is limited to 12 pages; references and the appendix come after it. The version follows the same outline (§1.1–§5.4, Tables 2–8, Figures 1–5) and reuses `generated/`, `figures/`, `references.bib` and the `\V{...}` macros, so every number comes from the same hash-checked evidence.

- `lncs/sections/*.tex` hold the shortened prose, rewritten from the long version. `lncs/floats_*.tex` hold the condensed Table 2, Figure 1, Tables 3–4 and the result floats.
- `lncs/appendix.tex` holds the moved detail: A, the data description; B, the full Table 2 and Table 4; C, extended methodology; D, the paired contrasts and the full importance profile; E, the class-balanced branch; F, the enlarged Figure 4.
- Build: `sh paper/lncs/build.sh`. It runs pdflatex and bibtex with no shell escape. `llncs.cls` and `splncs04.bst` are read from `LNCS_DIR`, by default `~/Downloads/LaTeX2e+Proceedings+Template+ZIP`; they are not vendored.
- Double-blind: set `\anonymoustrue` in `lncs/main.tex`.
- Figure 4 is taken from git-ignored `paper/local/` when present, as in the long version.

## Open items

- Figure 4 (signed SHAP beeswarm plots) is a labelled placeholder. The rendered plots are private run exports showing per-client attributions. Insert them only with the owner's explicit permission, and keep local copies under `paper/local/`, which is git-ignored.
- Authors, affiliations, ORCID iDs, contributions, funding, competing interests, ethics, code availability and acknowledgements are marked `\todo{...}`. The owner must supply them.
