"""The simulated agents answer with clean code: every number of their reference modules is a named module constant
(§XLI.5 B2, the harness rejects code with magic numbers). The reference sources stay readable as written; this turns
each magic number into `N_<value>` defined after the imports, keeping the layout of the rest."""

from __future__ import annotations

import ast

from adk.hypergraph.oracles import magic_number_nodes


def _name(value: int | float) -> str:
    return "N_" + repr(value).upper().replace(".", "_").replace("-", "_").replace("+", "")


def with_named_numbers(source: str) -> str:
    tree = ast.parse(source)
    nodes = magic_number_nodes(tree)
    if not nodes:
        return source
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))

    def at(lineno: int, byte_col: int) -> int:  # ast columns count UTF-8 bytes
        return offsets[lineno - 1] + len(lines[lineno - 1].encode("utf-8")[:byte_col].decode("utf-8"))

    text = source
    for node in sorted(nodes, key=lambda n: (n.lineno, n.col_offset), reverse=True):
        text = text[: at(node.lineno, node.col_offset)] + _name(node.value) + text[at(node.end_lineno, node.end_col_offset) :]
    values = {repr(n.value): n.value for n in nodes}  # by repr: 100 and 100.0 are equal but are two names
    block = "".join(f"{_name(v)} = {v!r}\n" for v in sorted(values.values(), key=lambda v: (float(v), repr(v))))
    imports_end = max((stmt.end_lineno for stmt in tree.body if isinstance(stmt, (ast.Import, ast.ImportFrom))), default=0)
    out = text.splitlines(keepends=True)
    return "".join(out[:imports_end]) + ("\n" if imports_end else "") + block + "".join(out[imports_end:])
