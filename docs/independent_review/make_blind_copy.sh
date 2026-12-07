#!/usr/bin/env bash
# Build a blind copy of the project for an independent analyst (see README.md in this folder).
# Usage: bash docs/independent_review/make_blind_copy.sh [target_dir]
# Copies the committed HEAD only (uncommitted work is not included), without git history.
set -euo pipefail
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
TARGET="${1:-$ROOT/../final_project_risk_blind}"
if [ -e "$TARGET" ]; then
  echo "Target $TARGET exists; remove it first or pass another path." >&2
  exit 1
fi
mkdir -p "$TARGET"
# Keep: data, code, outputs, brief, rubric, textbook. Drop: the team's design, notes, reviews, paper, agent setup.
git -C "$ROOT" archive HEAD inputs workspace context Makefile .gitignore | tar -x -C "$TARGET"
rm -f "$TARGET/context/USB_ALM_Liquidity.pptx"   # team's earlier deck (framing), not a goal
cp "$ROOT/docs/independent_review/GOALS.md" "$TARGET/GOALS.md"
mkdir -p "$TARGET/docs" "$TARGET/memories" "$TARGET/analysis"   # scripts write tables to docs/; Makefile checks memories/
echo "HEAD $(git -C "$ROOT" rev-parse --short HEAD), built $(date +%F)" > "$TARGET/BUILT_FROM.txt"
echo "Blind copy at $TARGET"
echo "Next: cd $TARGET && uv venv .venv && uv pip install -r workspace/requirements.txt && make test"
