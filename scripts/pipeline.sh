#!/usr/bin/env bash
# Run the analysis pipeline for one phase, in order. Every step is resumable, so re-running is safe.
#   bash scripts/pipeline.sh pilot
#   bash scripts/pipeline.sh main
set -euo pipefail
PHASE="${1:?usage: pipeline.sh <phase>}"
cd "$(dirname "$0")/.."

echo "== 1/5 translate (zh -> en) =="
python3 scripts/translate.py --phase "$PHASE"
echo "== 2/5 dedup: product =="
python3 scripts/dedup.py --phase "$PHASE" --task product
echo "== 3/5 dedup: science =="
python3 scripts/dedup.py --phase "$PHASE" --task science
echo "== 4/5 blind pair workbook =="
python3 scripts/export_label_pairs.py --phase "$PHASE"
echo "== 5/5 value judge (English representation, then originals) =="
python3 scripts/value_judge.py --phase "$PHASE" --rep en
python3 scripts/value_judge.py --phase "$PHASE" --rep orig
echo "done: outputs in data/processed/ (label ${PHASE}_label_pairs.xlsx blind; do not open the _key.csv)"
