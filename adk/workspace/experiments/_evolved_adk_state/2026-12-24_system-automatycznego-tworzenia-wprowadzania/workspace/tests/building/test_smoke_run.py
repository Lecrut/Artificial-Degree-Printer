"""§LXXIII.7: the smoke run applies `SMOKE_OVERRIDES`, the full run does not; both are timed in logs/."""

import json

from adk.tools.building.experiment_runner import EXPERIMENT_TIMEOUT_S, SMOKE_TIMEOUT_S, execute_workspace_experiment


def _workspace(tmp_path):
    (tmp_path / "params.py").write_text("N_RUNS: int = 50\nSMOKE_OVERRIDES: dict = {'N_RUNS': 2}\n", encoding="utf-8")
    (tmp_path / "experiment.py").write_text(
        "from params import N_RUNS\n\n\ndef run() -> None:\n    print('runs', N_RUNS)\n"
        "    open('results.csv', 'w').write(f'method,metric,value\\na,runs,{N_RUNS}\\n')\n",
        encoding="utf-8",
    )
    return tmp_path


def test_the_smoke_run_uses_the_overrides_and_the_full_run_the_planned_values(tmp_path):
    ws = _workspace(tmp_path)
    assert execute_workspace_experiment(ws, entrypoint="experiment.py:run", smoke="params")["ok"]
    assert "a,runs,2" in (ws / "results.csv").read_text()
    assert "runs 2" in (ws / "logs" / "experiment_output.log").read_text()  # what it prints, while it runs
    assert execute_workspace_experiment(ws, entrypoint="experiment.py:run")["ok"]
    assert "a,runs,50" in (ws / "results.csv").read_text()
    times = [json.loads(line) for line in (ws / "logs" / "experiment_times.jsonl").read_text().splitlines()]
    assert [(t["mode"], t["limit_s"], t["outcome"]) for t in times] == [
        ("smoke", SMOKE_TIMEOUT_S, "ok"), ("full", EXPERIMENT_TIMEOUT_S, "ok")
    ]
    assert EXPERIMENT_TIMEOUT_S == 300
