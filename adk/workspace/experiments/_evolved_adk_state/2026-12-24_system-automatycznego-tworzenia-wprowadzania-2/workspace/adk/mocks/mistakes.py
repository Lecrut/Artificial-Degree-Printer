"""How a recorded mistake turns a clean answer into the wrong one. A recorded project (`recorded_*.py`) maps each of
its mistakes to one of these; the agents of `recorded.py` apply it to the answer for the mistake's place:

- code and tests: `str -> str` (or `str -> dict` with `code` and `extra_files`, for an answer that writes more),
- the interface of a module (`plan:<file>`): the sketch `dict -> dict`,
- a chapter (`thesis.md#chN`): the writer's answer `dict -> dict` (also an answer of another shape: `files`).

Every change asserts that what it changes is there: a fixture that drifted would otherwise make the mistake vanish
and its test pass for nothing."""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from typing import Any


def _present(text: str, part: str) -> str:
    if part not in text:
        raise ValueError(f"the recorded mistake expects {part!r} in the clean answer")
    return text


# --- code and tests -----------------------------------------------------------------------------------------------

def replace(old: str, new: str) -> Callable[[str], str]:
    return lambda text: _present(text, old).replace(old, new, 1)


def prepend(part: str) -> Callable[[str], str]:
    return lambda text: part + text


def append(part: str) -> Callable[[str], str]:
    return lambda text: text + part


def whole(text: str) -> Callable[[str], str]:
    """The whole answer is the recorded wrong one."""
    return lambda _clean: text


def with_extra_file(path: str, content: str) -> Callable[[str], dict[str, Any]]:
    """The answer writes one more file (a coder's own test of its module)."""
    return lambda code: {"code": code, "extra_files": {path: content}}


def symbol_edit(symbol: str, code: str) -> Callable[[str], dict[str, Any]]:
    """The answer edits one symbol instead of writing the file (`ast_edits`)."""
    return lambda _clean: {"answer": {"ast_edits": [{"symbol": symbol, "code": code}], "summary": f"Edited {symbol}."}}


# --- the interface of a module (the sketch of `plan_module`) --------------------------------------------------------

def _functions(sketch: dict[str, Any]) -> list[dict[str, Any]]:
    return [*sketch.get("functions", []), *(m for c in sketch.get("classes", []) for m in c.get("methods", []))]


def _function(sketch: dict[str, Any], name: str) -> dict[str, Any]:
    # the name as declared, or made private by an earlier mistake (`_run_experiment(`); `__init__` keeps its underscores
    found = next((f for f in _functions(sketch) if f["signature"].startswith((f"{name}(", f"_{name}("))), None)
    if found is None:
        raise ValueError(f"the recorded mistake expects a function {name} in the sketch")
    return found


def private_function(name: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """The promised function comes private (02 of 22.11)."""
    def change(sketch: dict[str, Any]) -> dict[str, Any]:
        sketch = copy.deepcopy(sketch)
        item = _function(sketch, name)
        item["signature"] = f"_{item['signature']}"
        return sketch
    return change


def docstring_adds(name: str, part: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    def change(sketch: dict[str, Any]) -> dict[str, Any]:
        sketch = copy.deepcopy(sketch)
        _function(sketch, name)["docstring"] += part
        return sketch
    return change


def signature_replace(name: str, old: str, new: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    def change(sketch: dict[str, Any]) -> dict[str, Any]:
        sketch = copy.deepcopy(sketch)
        item = _function(sketch, name)
        item["signature"] = _present(item["signature"], old).replace(old, new, 1)
        return sketch
    return change


def imports_add(line: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    def change(sketch: dict[str, Any]) -> dict[str, Any]:
        return {**sketch, "imports": [*sketch.get("imports", []), line]}
    return change


def both(*changes: Callable[[Any], Any]) -> Callable[[Any], Any]:
    def change(value: Any) -> Any:
        for one in changes:
            value = one(value)
        return value
    return change


# --- a chapter (the writer's answer) ------------------------------------------------------------------------------

def chapter_appends(part: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    return lambda answer: {**answer, "section_content": answer["section_content"] + part}


def chapter_prepends(part: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    return lambda answer: {**answer, "section_content": part + answer["section_content"]}


def chapter_titled(title: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """The chapter under a title of the writer's own (`IV. Wyniki` of a paper, 04 of 30.11)."""
    return lambda answer: {**answer, "section_title": title}


def chapter_title_prefixed(prefix: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """The planned title with Markdown heading marks of the writer's own (`### III. Methodology`, 03 of 1.12)."""
    return lambda answer: {**answer, "section_title": prefix + answer["section_title"]}


def whole_document(content: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """The answer replaces the whole thesis (`files`) instead of writing its chapter (03 of 30.11, `Q2_PDF`)."""
    return lambda _answer: {"files": [{"filename": "thesis.md", "content": content}], "summary": "Rewrote the document."}


def chapter_without(field: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """A field of the answer left out (the conclusions without their abstract)."""
    def change(answer: dict[str, Any]) -> dict[str, Any]:
        if field not in answer:
            raise ValueError(f"the recorded mistake expects {field!r} in the clean answer")
        return {k: v for k, v in answer.items() if k != field}
    return change


def broken_json(marker: str) -> Callable[[dict[str, Any]], str]:
    """The raw answer with a slip in its second section (an opening quote left out, the outlines of 22.12): the first
    section, which carries `marker`, was taken for the whole answer."""
    def change(answer: dict[str, Any]) -> str:
        first = {"section_title": answer["section_title"], "section_content": f"{marker} {answer['section_content']}"}
        second = {"section_title": "Druga część", "section_content": "@@"}
        return _present(json.dumps({"sections": [first, second]}, ensure_ascii=False), '"@@"').replace('"@@"', "12 gier")
    return change


def cut_off(marker: str) -> Callable[[dict[str, Any]], str]:
    """The raw answer of a model cut off at its output limit (02 of 4.12: a repair of five sections, 27k characters,
    stopped inside the second; the first section's object was saved as the whole answer, §LVI P1). The first section
    carries `marker`, so a salvaged half shows in the thesis."""
    def change(answer: dict[str, Any]) -> str:
        first = {"section_title": answer["section_title"], "section_content": f"{marker} {answer['section_content']}"}
        whole = json.dumps({"sections": [first, {"section_title": "Druga część", "section_content": answer["section_content"]}]}, ensure_ascii=False)
        return whole[: len(whole) - len(answer["section_content"]) // 2]
    return change
