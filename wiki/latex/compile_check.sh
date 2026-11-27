#!/usr/bin/env bash
# 编译国赛排版样张并做硬检查
set -euo pipefail
export PATH="${HOME}/.TinyTeX/bin/x86_64-linux:${HOME}/.local/bin:${PATH:-}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
mkdir -p build
TEX="${1:-cumcm-layout.tex}"
BASE="$(basename "$TEX" .tex)"

if ! command -v xelatex >/dev/null; then
  echo "ERROR: xelatex not found. Install TinyTeX first." >&2
  exit 1
fi

xelatex -interaction=nonstopmode -output-directory=build "$TEX" >/tmp/"${BASE}-pass1.log"
xelatex -interaction=nonstopmode -output-directory=build "$TEX" >/tmp/"${BASE}-pass2.log"

LOG="build/${BASE}.log"
PDF="build/${BASE}.pdf"
echo "=== compile check: $PDF ==="
if [[ ! -f "$PDF" ]]; then
  echo "FAIL: no pdf"; exit 1
fi
BANG=$(grep -c '^!' "$LOG" || true)
OVER=$(grep -c 'Overfull \\hbox' "$LOG" || true)
UNDEF=$(grep -c 'LaTeX Warning: There were undefined references' "$LOG" || true)
echo "bang_errors=$BANG overfull_hbox=$OVER undefined_refs_flag=$UNDEF"
echo "pdf_bytes=$(wc -c < "$PDF")"
if [[ "$BANG" -gt 0 ]]; then
  echo "FAIL: LaTeX errors"; grep '^!' "$LOG" | head -20; exit 2
fi
if [[ "$OVER" -gt 0 ]]; then
  echo "WARN: overfull boxes (图片/表格可能超出版心)"; grep 'Overfull \\hbox' "$LOG" | head -10
fi
if [[ "$UNDEF" -gt 0 ]]; then
  echo "WARN: undefined references (再编译一次或检查 label)"
fi
echo "OK: clean enough to open $PDF"
