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

# Commits whose push failed are folded back into the index: one of them holding a file GitHub refuses blocked every
# later save, since a push sends all of them (21.12: a 159 MB agent_trace.jsonl). Only when origin is behind HEAD.
if git fetch -q origin cloud-runs && git merge-base --is-ancestor FETCH_HEAD HEAD; then
  git reset -q --soft FETCH_HEAD
fi
for results in adk/workspace/benchmarks adk/workspace/experiments adk/workspace/ablation; do
  [ ! -d "$results" ] || git add "$results" || exit 1 # no ablation/ before the first run of the study
done
# GitHub refuses a file over 100 MB and with it the whole push: such a file stays on the VM's disk and goes as
# `<file>.gz` instead (a log of 159 MB packs to a tenth of it); only a file still too large packed is left out.
git diff --cached --name-only -z | while IFS= read -r -d '' f; do
  size=$(git cat-file -s ":$f" 2>/dev/null) || continue # removed files have no blob
  if [ "$size" -gt 100000000 ]; then
    git reset -q -- "$f"
    if gzip -c "$f" > "$f.gz" && [ "$(stat -c %s "$f.gz")" -le 100000000 ]; then
      git rm -q --cached --ignore-unmatch -- "$f" # an older, smaller version of it must not stay beside the .gz
      git add -- "$f.gz"
      echo "SPAKOWANY ($((size / 1000000)) MB > 100 MB; w gicie jako $f.gz, oryginał na dysku VM): $f"
    else
      rm -f "$f.gz"
      echo "POMINIĘTY ($((size / 1000000)) MB > 100 MB nawet spakowany; zostaje na dysku VM): $f"
    fi
  fi
done
# A fresh VM has no git identity: the commit failed there before anything was pushed.
name=$(git config user.name || echo "adk-vm")
email=$(git config user.email || echo "adk-vm@users.noreply.github.com")
if ! git diff --cached --quiet; then
  git -c user.name="$name" -c user.email="$email" commit -q -m "$message" || exit 1
fi
# origin moved on since the VM's last pull (24.12: `main` merged into cloud-runs from the PC): merge it, or the push is
# rejected as non-fast-forward. A conflict is undone, so the commit stays on the VM and the tree stays usable.
if git fetch -q origin cloud-runs && ! git merge-base --is-ancestor FETCH_HEAD HEAD; then
  if ! git -c user.name="$name" -c user.email="$email" merge -q --no-edit FETCH_HEAD; then
    git merge --abort
    exit 1
  fi
fi
# Pushed every time, not only after a new commit: commits whose push failed earlier go now.
git push origin HEAD:cloud-runs
