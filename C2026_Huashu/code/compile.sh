#!/bin/bash
set -e
export PATH="$HOME/.TinyTeX/bin/x86_64-linux:$PATH"

cd /mnt/data20g/math-modeling/C2026_Huashu/paper
echo "=== Compiling LaTeX (Pass 1) ==="
xelatex -interaction=nonstopmode main.tex > compile1.log 2>&1 || true

echo "=== Compiling LaTeX (Pass 2 for Cross-references) ==="
xelatex -interaction=nonstopmode main.tex > compile2.log 2>&1 || true

echo "=== PDF Generation Status ==="
ls -lh main.pdf
echo "=== Last 20 lines of log ==="
tail -n 20 compile2.log
