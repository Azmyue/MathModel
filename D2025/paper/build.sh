#!/bin/bash
cd /mnt/data20g/math-modeling/D2025/paper
xelatex -interaction=nonstopmode main.tex > pass1.log 2>&1
xelatex -interaction=nonstopmode main.tex > pass2.log 2>&1
echo "exit=$?"
grep -c "LaTeX Error" main.log || true
grep -c "undefined" main.log || true
tail -3 main.log
