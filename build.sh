#!/usr/bin/env bash
# Rebuild resume.pdf + portfolio.html from data.json.
# Requires: reportlab (only for the resume builder).
#   pip install reportlab        # system / mac
#   # or in a venv:
#   python3 -m venv .venv && source .venv/bin/activate && pip install reportlab
set -euo pipefail

cd "$(dirname "$0")"

PY="${PY:-python3}"
$PY build_resume.py  --data data.json --out Christian_Audio_Engineer_Resume.pdf
$PY build_portfolio.py --data data.json --out index.html

echo
echo "Done. To preview locally:"
echo "  open index.html         # macOS"
echo "  xdg-open index.html     # Linux"
echo "  python3 -m http.server 8000  # then visit http://localhost:8000"
echo
echo "To use a venv for reportlab:"
echo "  PY=.venv/bin/python ./build.sh"