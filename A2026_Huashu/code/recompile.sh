#!/bin/bash
set -e
cd /data/disk/math-modeling/A2026_Huashu/paper
echo "=== Pass 1 ==="
xelatex -interaction=nonstopmode main.tex > compile1.log 2>&1 || true
echo "=== Pass 2 ==="
xelatex -interaction=nonstopmode main.tex > compile2.log 2>&1 || true
echo "=== undefined refs ==="
grep -c "undefined" main.log || true
echo "=== overfull ==="
grep -c "Overfull" main.log || true
ls -lh main.pdf
