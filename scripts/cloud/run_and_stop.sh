#!/usr/bin/env bash
# Cloud VM (GCP): run one benchmark task, then power the VM off (adk-save.service pushes the results on the way down).
# Usage (inside tmux): bash scripts/cloud/run_and_stop.sh <task> [more main.py args]
#   ADK_PROVIDER=google ... -> another LLM provider (default: cabbage)
#   NO_SHUTDOWN=1 ...       -> keep the VM running afterwards
set -u
cd "$(dirname "$0")/../.."
task="$1"; shift
log="$HOME/run_${task}_$(date +%Y%m%d_%H%M).log"

.venv/bin/python main.py --provider "${ADK_PROVIDER:-cabbage}" --benchmark-task "$task" "$@" 2>&1 | tee "$log"

[ "${NO_SHUTDOWN:-0}" = "1" ] || sudo shutdown -h now
