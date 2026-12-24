"""The console of a run is only a view: losing it must not end the run.

The viewer starts `main.py` with its stdout and stderr in pipes. When the viewer's server reloads (an edit in
`viewer/server/` or `viewer/shared/`, a restart) the reading end goes away, and the next `print` raised
`OSError: [Errno 22] Invalid argument` (Windows; `BrokenPipeError` elsewhere): on 9.12 a run waiting on the author's
second interview question died that way. Everything that matters goes to the log files (`events.jsonl`,
`harness_process.log`, `agent_trace.jsonl`); the console only echoes it, so a lost console is dropped and the run
goes on."""

from __future__ import annotations

import sys
from typing import Any, TextIO


class _ForgivingStream:
    """A text stream that stops writing, silently, once its reader is gone."""

    def __init__(self, stream: TextIO) -> None:
        self._stream = stream
        self.lost = False

    def write(self, text: str) -> int:
        if not self.lost:
            try:
                return self._stream.write(text)
            except OSError:  # BrokenPipeError included
                self.lost = True
        return len(text)

    def flush(self) -> None:
        if not self.lost:
            try:
                self._stream.flush()
            except OSError:
                self.lost = True

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)


def survive_lost_console() -> None:
    """Wrap `sys.stdout` and `sys.stderr` (once) so a closed console never raises."""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if stream is not None and not isinstance(stream, _ForgivingStream):
            setattr(sys, name, _ForgivingStream(stream))
