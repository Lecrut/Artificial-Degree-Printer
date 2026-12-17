#!/usr/bin/env bash
# Cloud VM: commit the run results on the `cloud-runs` branch and push them. `adk-save.service` calls it whenever
# the VM shuts down (stop button, after a run, idle, time limit), and the viewer's „Zapisz wyniki” button
# (POST /api/save) on demand, so the results never stay only on the VM.
# Every attempt is appended to ~/adk_save.log: a failed push at shutdown left no trace before (16.12).
# The push needs GitHub credentials on the VM (scripts/cloud/README.md, „Zapis wyników”).
# Usage: bash scripts/cloud/save_results.sh ["commit name"]   (the button passes the name the author typed)
set -u
message="${1:-benchmarks $(date +%d.%m) (gcp)}"
cd "$(dirname "$0")/../.."
exec > >(tee -a "$HOME/adk_save.log") 2>&1
echo "== $(date -Is) save"
export GIT_TERMINAL_PROMPT=0 # no credentials = a clear error, never a prompt nobody answers

git add adk/workspace/benchmarks adk/workspace/experiments || exit 1
if ! git diff --cached --quiet; then
  # A fresh VM has no git identity: the commit failed there before anything was pushed.
  name=$(git config user.name || echo "adk-vm")
  email=$(git config user.email || echo "adk-vm@users.noreply.github.com")
  git -c user.name="$name" -c user.email="$email" commit -q -m "$message" || exit 1
fi
# Pushed every time, not only after a new commit: commits whose push failed earlier go now.
git push origin HEAD:cloud-runs
