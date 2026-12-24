r"""§LXXIII.2: findings code can repair are repaired before the text is saved, not sent back to the writer."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.building.document_write import apply_text_edits
from adk.tools.building.text_autofix import autofix_text


def _workspace(tmp_path: Path) -> Path:
    (tmp_path / "game").mkdir()
    (tmp_path / "game" / "board.py").write_text("BOARD_SIZE = 3\n\ndef play():\n    pass\n", encoding="utf-8")
    (tmp_path / "parameters.py").write_text("EPISODES = 10\nSEED = 1\n", encoding="utf-8")
    (tmp_path / "other.py").write_text("SEED = 2\n", encoding="utf-8")
    return tmp_path


def test_a_pointer_to_the_wrong_file_moves_to_the_only_file_defining_the_symbol(tmp_path: Path) -> None:
    ws = _workspace(tmp_path)
    text = r"Plansza ma \ref_ast{game/constants.py:BOARD_SIZE} pól, \ref_ast{parameters.py:EPISODES} epizodów."
    fixed, fixes = autofix_text(text, ws)
    assert r"\ref_ast{game/board.py:BOARD_SIZE}" in fixed and r"\ref_ast{parameters.py:EPISODES}" in fixed
    assert fixes == ["pointer game/constants.py:BOARD_SIZE -> game/board.py:BOARD_SIZE"]
    # two files define SEED: the writer has to choose, nothing is guessed
    assert autofix_text(r"\ref_ast{config.py:SEED}", ws) == (r"\ref_ast{config.py:SEED}", [])


def test_doubled_backslashes_and_bare_symbols_are_repaired_math_left_alone(tmp_path: Path) -> None:
    text = r"Współczynnik \\gamma oraz \alpha_{t} \le 1, a w $\beta = 2$ i $$\frac{1}{\epsilon}$$ bez zmian; \left( nie."
    fixed, fixes = autofix_text(text, tmp_path)
    assert fixed == r"Współczynnik $\gamma$ oraz $\alpha_{t}$ $\le$ 1, a w $\beta = 2$ i $$\frac{1}{\epsilon}$$ bez zmian; \left( nie."
    assert fixes[0] == "doubled backslash" and len(fixes) == 4
    table = "a & b \\\\\n\\hline\nx \\\\\\hline"
    assert autofix_text(table, tmp_path) == (table, [])  # a line break of a table is no doubled command


def test_an_edit_that_left_out_its_opening_heading_keeps_it() -> None:
    text = "## 2. Metoda\n\n### 2.1 Agent\n\nStary opis.\n\n### 2.2 Dane\n\nDane.\n"
    edits = [{"find": "### 2.1 Agent\n\nStary opis.", "replace": "Nowy opis agenta."}]
    edited, problems = apply_text_edits(text, edits)
    assert problems == [] and "### 2.1 Agent\n\nNowy opis agenta.\n\n### 2.2 Dane" in edited
    # a heading inside the passage is still the writer's to keep
    inner = [{"find": "Stary opis.\n\n### 2.2 Dane", "replace": "Nowy opis."}]
    assert apply_text_edits(text, inner)[1]
