#!/usr/bin/env bash
# Rebuild the 50-task panel from pinned public sources.
# Run from anywhere; the script anchors to the repository root.
set -euo pipefail
cd "$(dirname "$0")/../../.."

if [ ! -d .venv-analysis ]; then
  python3 -m venv .venv-analysis
  . .venv-analysis/bin/activate
  pip install -q --upgrade pip
  pip install -q -r analysis/task-screening/requirements.txt
else
  . .venv-analysis/bin/activate
fi

python3 analysis/task-screening/scripts/fetch_sources.py
python3 analysis/task-screening/scripts/analyze_leaderboard.py
python3 analysis/task-screening/scripts/parse_harbor_index.py
python3 analysis/task-screening/scripts/select_panel.py
python3 analysis/task-screening/scripts/build_panel_report.py
echo "see analysis/task-screening/reports/panel-50.md"
