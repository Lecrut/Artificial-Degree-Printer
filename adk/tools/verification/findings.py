"""F3 (§LVII.6): a verification finding as data. Routing (whose fault, whether it waits for a file, whether it is a
pointer) reads the fields; the message is only for display. The wording of a message used to decide its addressee,
so rephrasing a message sent it elsewhere (§LVI.7).

`Finding` is a `str` (its message), so every consumer that handles findings as text keeps working while the
consumers move to the fields one by one; a finding that went through JSON comes back as plain text, and such a
consumer falls back to reading the message."""

from __future__ import annotations

POINTER, TEXT, MISSING_CHAPTER, PDF = "pointer", "text", "missing_chapter", "pdf"


class Finding(str):
    kind: str
    file: str
    chapter: int | None
    section: str
    passage: str
    blocking: bool

    def __new__(
        cls, message: str, *, kind: str, file: str = "", chapter: int | None = None, section: str = "", passage: str = "",
        blocking: bool = True,
    ) -> Finding:
        finding = super().__new__(cls, message)
        finding.kind, finding.file, finding.chapter = kind, file, chapter
        finding.section, finding.passage, finding.blocking = section, passage, blocking
        return finding

    def __getnewargs_ex__(self) -> tuple[tuple[str], dict[str, object]]:  # copy.deepcopy and pickle keep the fields
        fields = self.record()
        message = str(fields.pop("message"))
        return (message,), fields

    def record(self) -> dict[str, object]:
        return {
            "kind": self.kind, "file": self.file, "chapter": self.chapter, "section": self.section,
            "passage": self.passage, "message": str(self), "blocking": self.blocking,
        }


def kind_of(finding: object) -> str | None:
    """The kind of a finding that kept its fields; None for plain text."""
    return finding.kind if isinstance(finding, Finding) else None
