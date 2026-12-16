#!/bin/sh
# Build paper/main.pdf with pdflatex + bibtex, no shell escape.
# SVMULT_DIR must point to the local Springer SVMult "styles" folder (not vendored).
set -eu
cd "$(dirname "$0")"
: "${SVMULT_DIR:=$HOME/Downloads/Springer LaTeX Template/styles}"
[ -f "$SVMULT_DIR/svmult.cls" ] || { echo "svmult.cls not found in $SVMULT_DIR" >&2; exit 1; }
export TEXINPUTS=".:$SVMULT_DIR//:" BSTINPUTS=".:$SVMULT_DIR//:"
latexmk -pdf -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
