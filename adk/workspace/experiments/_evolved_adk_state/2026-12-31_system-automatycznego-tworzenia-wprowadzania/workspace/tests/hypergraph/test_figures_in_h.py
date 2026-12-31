"""Figures as vertices of H (§LXXI): each figure the plots module drew is an O member of its I bag, so a note on a
figure reaches the module that draws it, not the writer who places it (01 of 13.12: "the figures look strange" went to
the writer of chapter 4)."""

from __future__ import annotations

from adk.hypergraph.model import Hypergraph
from adk.orchestration.run.pause import on_drawing_module
from tests.support.sample_research_project import _h


def _with_plots() -> tuple[Hypergraph, str]:
    h, _ = _h()
    plots = next(v for v, x in sorted(h.vertices.items()) if x.kind == "code")
    h.edges["R:run"].spec["plots"] = f"{plots}:plot"
    return h, plots


def test_drawn_figures_become_vertices_of_the_drawing_module_and_go_when_no_longer_drawn():
    h, plots = _with_plots()
    assert h.set_figures(plots, ["figures/a.png", "figures/b.png"]) is True
    assert h.figures() == {"figures/a.png": plots, "figures/b.png": plots}
    assert h.edges[f"I:{plots}"].members["figures/a.png"] == "O" and h.vertices["figures/a.png"].kind == "figure"
    assert h.output_producer("figures/b.png") == plots
    assert h.set_figures(plots, ["figures/a.png", "figures/b.png"]) is False  # nothing changed: H is not saved again
    assert h.set_figures(plots, ["figures/a.png"]) is True
    assert "figures/b.png" not in h.vertices and "figures/b.png" not in h.edges[f"I:{plots}"].members
    # The results file is still produced by the experiment, the figure kind survives a round trip.
    assert h.output_producer("results.csv") == h.entry()
    assert Hypergraph.from_dict(h.to_dict()).figures() == {"figures/a.png": plots}


def test_a_finding_on_a_figure_goes_to_the_module_that_draws_it():
    found = [{"type": "code_bug", "where": "figures/a.png", "problem": "poziome linie"},
             {"type": "edit_section", "where": "thesis.md#ch4", "problem": "x"}]
    routed = on_drawing_module(found, {"figures/a.png": "src/plots.py"})
    assert routed[0]["where"] == "src/plots.py" and "figures/a.png" in routed[0]["problem"] and "poziome linie" in routed[0]["problem"]
    assert routed[1] == found[1]
