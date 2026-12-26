"""§LXXXI: a real compile of the thesis class: a document with long names, wide tables, code and a wide diagram stays
inside its margins, and what cannot fit is named with its section."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import pytest

from adk.benchmarks.tasks import BenchmarkTaskSpec
from adk.tools.building.page_fit import overflows
from adk.tools.building.template_manager import render_template_latex
from adk.tools.building.thesis_publisher import compile_latex_to_pdf

_TECTONIC = (os.name == "nt" and Path("adk/bin/tectonic.exe").exists()) or shutil.which("tectonic")

_CHAPTER = r"""## 1. Wyniki i ich omówienie

### 1.1 Nazwy

Moduł src/evaluation/very_long_package_name/another_long_module_name.py wywołuje AutomaticReplanningControllerFactoryBuilder i zapisuje experiment_results_with_all_settings.csv.

Tabela: Porównanie {#tab:p}

| Podejście | Zalety | Wady | Koszt | Źródło |
|---|---|---|---|---|
| very_long_method_identifier_of_code | nie wymaga dodatkowego strojenia parametrów | ignoruje korelacje | wysoki | brak |

```python
result = run_the_whole_experiment(first_argument=1, second_argument=2, third_argument=3, fourth_argument=4)
```

### 1.2 Wzór

"""


def _overflows(workspace: Path, text: str) -> list[dict]:
    workspace.mkdir()
    (workspace / "thesis.md").write_text(text, encoding="utf-8")
    rows = [f"{m},metric_number_{i}_of_the_experiment,0.12345,0.01,5" for m in ("proposed_method", "baseline_method") for i in range(9)]
    (workspace / "results.csv").write_text("method,metric,value,std_dev,n_runs\n" + "\n".join(rows) + "\n", encoding="utf-8")
    (workspace / "abstract.json").write_text(json.dumps({"pl": "Streszczenie.", "en": "Abstract."}), encoding="utf-8")
    spec = BenchmarkTaskSpec(task_id="x", slug="x", title_pl="Praca", title_en="Thesis", domain="general", prompt="", thesis_type="inzynierska")
    tex = render_template_latex(spec, workspace)
    assert compile_latex_to_pdf(tex, workspace / "thesis.pdf")
    return overflows((workspace / "logs" / "tectonic.log").read_text(encoding="utf-8"), tex.read_text(encoding="utf-8"))


@pytest.mark.skipif(not _TECTONIC, reason="needs tectonic")
def test_a_thesis_stays_inside_its_margins_and_a_formula_that_does_not_is_named(tmp_path: Path) -> None:
    assert _overflows(tmp_path / "fits", _CHAPTER + "$$a = b$$\n") == []
    [place] = _overflows(tmp_path / "formula", _CHAPTER + "\\[ x = " + " + ".join(["\\mathrm{alpha}_{1}"] * 30) + " \\]\n")
    assert place["section"] == "1.2" and int(str(place["mm"])) > 20
