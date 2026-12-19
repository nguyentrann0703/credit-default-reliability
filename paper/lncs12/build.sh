#!/bin/sh
# Build paper/lncs12/main.pdf (Springer LNCS) with pdflatex + bibtex, no shell escape.
# LNCS_DIR must point to the local LNCS template folder holding llncs.cls and splncs04.bst (not vendored).
set -eu
cd "$(dirname "$0")"
: "${LNCS_DIR:=$HOME/Downloads/LaTeX2e+Proceedings+Template+ZIP}"
[ -f "$LNCS_DIR/llncs.cls" ] || { echo "llncs.cls not found in $LNCS_DIR" >&2; exit 1; }
export TEXINPUTS=".:$LNCS_DIR//:" BSTINPUTS=".:$LNCS_DIR//:"
latexmk -pdf -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
