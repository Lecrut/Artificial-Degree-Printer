"""A run whose console is gone (the viewer's server reloaded) goes on: the next print must not raise (9.12)."""

from __future__ import annotations

import io
import sys

from adk.core import console


class _ClosedPipe(io.StringIO):
    def write(self, _text: str) -> int:
        raise OSError(22, "Invalid argument")

    def flush(self) -> None:
        raise BrokenPipeError


def test_a_print_into_a_closed_console_is_dropped(monkeypatch) -> None:
    monkeypatch.setattr(sys, "stdout", _ClosedPipe())
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    console.survive_lost_console()
    print("[PYTANIE DO CZŁOWIEKA] …", flush=True)  # raised OSError [Errno 22] before
    assert sys.stdout.lost is True
    print("again", flush=True)
    sys.stderr.write("still fine")
    assert sys.stderr.getvalue() == "still fine"
