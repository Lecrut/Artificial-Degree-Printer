#!/usr/bin/env bash
# Cloud VM: commit the run results on the `cloud-runs` branch and push them. `adk-save.service` calls it whenever
# the VM shuts down (stop button, after a run, idle, time limit), so the results never stay only on the VM.
set -u
cd "$(dirname "$0")/../.."
git add adk/workspace/benchmarks adk/workspace/experiments
git diff --cached --quiet && exit 0
git commit -m "benchmarks $(date +%d.%m) (gcp)" && git push origin HEAD:cloud-runs
