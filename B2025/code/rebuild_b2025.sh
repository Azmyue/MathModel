#!/bin/bash
cd /mnt/data20g/math-modeling/B2025/paper || exit 1
export PATH="/mnt/data20g/math-modeling/bin:$PATH"
echo "=== xelatex pass 1 ==="
xelatex -interaction=nonstopmode main.tex > /tmp/b2025_p1.log 2>&1
e1=$?
echo "pass1 exit=$e1"
echo "=== xelatex pass 2 ==="
xelatex -interaction=nonstopmode main.tex > /tmp/b2025_p2.log 2>&1
e2=$?
echo "pass2 exit=$e2"
grep -c "undefined" /tmp/b2025_p2.log | xargs echo "undefined refs:"
tail -3 /tmp/b2025_p2.log
