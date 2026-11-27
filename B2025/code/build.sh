#!/bin/bash
cd /mnt/data20g/math-modeling/B2025/paper
xelatex -interaction=nonstopmode main.tex > /dev/null 2>&1
xelatex -interaction=nonstopmode main.tex > /dev/null 2>&1
echo "exit=$?"
grep -c "undefined" main.log
tail -3 main.log | head -2
