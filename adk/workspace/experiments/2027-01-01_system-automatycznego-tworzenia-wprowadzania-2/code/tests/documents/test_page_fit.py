r"""§LXXXI: nothing of a document stands outside its margins, and what still does is named with its place."""

from __future__ import annotations

from adk.tools.building.page_fit import BREAK, FIT_ENVIRONMENT, fitted, overflows

_HEAD = "\\documentclass{ThesisPLodz}\n" + FIT_ENVIRONMENT + "\\begin{document}\n"


def test_a_long_name_may_break_and_a_label_or_a_formula_stays() -> None:
    body = "Moduł src/evaluation/metrics.py i mean\\_absolute\\_error, krótki a\\_b. \\ref{fig:a_very_long_label_here} $x_{very_long_index_name}$"
    tex = fitted(_HEAD + body)
    assert f"src/{BREAK}evaluation/{BREAK}metrics.{BREAK}py" in tex and f"mean\\_{BREAK}absolute\\_{BREAK}error" in tex
    assert "krótki a\\_b." in tex and "\\ref{fig:a_very_long_label_here}" in tex and "$x_{very_long_index_name}$" in tex


def test_code_is_wrapped_and_a_table_is_scaled_and_a_second_pass_changes_nothing() -> None:
    body = (
        "\\begin{verbatim}\n    call(" + "argument, " * 20 + ")\nshort\n\\end{verbatim}\n"
        "\\begin{tabular}{ll}\na & b \\\\\n\\end{tabular}\n\\begin{tikzpicture}\n\\node{very\\_long\\_name\\_here};\n\\end{tikzpicture}\nAutoReplanningController\\_module\n"
    )
    once = fitted(_HEAD + body)
    code = once[once.index("\\begin{verbatim}"): once.index("\\end{verbatim}")]
    assert max(map(len, code.split("\n"))) <= 74 and code.count("argument,") == 20 and "\nshort\n" in code
    assert once.count("\\begin{fitwidth}") - _HEAD.count("\\begin{fitwidth}") == 2
    assert fitted(once) == once
    assert fitted("\\begin{document}\n" + body) == "\\begin{document}\n" + body  # not one of our templates


def test_an_overflow_is_named_with_its_section_and_a_hairline_is_not() -> None:
    tex = "x\n%% adk:3.2\nTekst\n\nSzeroka tabela\nkoniec\n"
    log = "warning: thesis.tex:5: Overfull \\hbox (40.0pt too wide) in paragraph\nwarning: thesis.tex:3: Overfull \\hbox (1.2pt too wide)\n"
    assert overflows(log, tex) == [{"chapter": "3", "section": "3.2", "mm": 14, "text": "Szeroka tabela"}]
