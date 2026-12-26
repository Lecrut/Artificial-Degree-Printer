from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def _strip_duplicate_leading_heading(content: str, section_title: str) -> str:
    """Remove a leading Markdown or LaTeX section heading if it duplicates section_title."""
    cleaned = content.strip()
    md_prefix = re.compile(rf"^##+\s+{re.escape(section_title)}\s*\n+", re.IGNORECASE)
    tex_prefix = re.compile(rf"^\\(?:sub)*section\{{{re.escape(section_title)}\}}\s*\n+", re.IGNORECASE)
    cleaned = md_prefix.sub("", cleaned, count=1)
    cleaned = tex_prefix.sub("", cleaned, count=1)
    chapter_num = _extract_canonical_chapter_num(section_title)
    if chapter_num is not None:
        cleaned = re.sub(
            rf"^##+\s+(?:rozdzia[łl]|chapter)\s+{chapter_num}\b[^\n]*\n+",
            "",
            cleaned,
            count=1,
            flags=re.IGNORECASE,
        )
    return cleaned.strip()


_ROMAN_TO_INT = {
    "i": 1,
    "ii": 2,
    "iii": 3,
    "iv": 4,
    "v": 5,
    "vi": 6,
    "vii": 7,
    "viii": 8,
}


def _extract_canonical_chapter_num(title: str) -> int | None:
    """Extract canonical chapter index (1..8) from Polish/English chapter or IEEE section headers."""
    m_num = re.search(r"(?:rozdzia[łl]u?|chapter)\s+(\d+)(?!\.\d)", title, re.IGNORECASE)
    if m_num:
        return int(m_num.group(1))
    m_rom = re.search(r"\bsection\s+(i{1,3}|iv|vi{0,3})\b", title, re.IGNORECASE)
    if m_rom:
        return _ROMAN_TO_INT.get(m_rom.group(1).lower())
    m_lead = re.match(r"^(?:##\s+)?(\d+)(?:[\.:\s]|$)(?!\d)", title.strip())
    if m_lead:
        return int(m_lead.group(1))
    # §XLVII H11: `IV. Eksperymenty i wyniki` (04 of 30.11) was no chapter, so chapter 5 was sorted before it.
    m_rom_lead = re.match(r"^(?:##\s+)?(i{1,3}|iv|vi{0,3}|ix|x)[.:)]\s", title.strip(), re.IGNORECASE)
    if m_rom_lead:
        return _ROMAN_TO_INT.get(m_rom_lead.group(1).lower())
    return None


def _extract_subsection_nums(title: str) -> tuple[int, str] | None:
    """If title represents a numbered subsection (e.g. '3.2 Formalizm' or 'Rozdział 3.2: ...'), return (chapter_num, '3.2')."""
    m_sub = re.search(
        r"^(?:###+\s*)?(?:podrozdzia[łl]u?|rozdzia[łl]u?|sekcj[ai]|subsection|section)?\s*(\d+)\.(\d+)\b",
        title.strip(),
        re.IGNORECASE,
    )
    if m_sub:
        ch_num = int(m_sub.group(1))
        sub_id = f"{m_sub.group(1)}.{m_sub.group(2)}"
        return ch_num, sub_id
    # §XLVII H11: `IV.1 Protokół` of a paper is a part of chapter 4, not a chapter of its own (04 of 30.11).
    m_rom = re.match(r"^(?:###+\s*)?(i{1,3}|iv|vi{0,3}|ix|x)\.(\d+)\b", title.strip(), re.IGNORECASE)
    if m_rom and (ch_rom := _ROMAN_TO_INT.get(m_rom.group(1).lower())):
        return ch_rom, f"{m_rom.group(1)}.{m_rom.group(2)}"
    return None


def _sort_markdown_chapters(text: str) -> str:
    """Ensure chapters with canonical numbering (Rozdział 1..6, Chapter 1..6, or Section I..VI) appear in ascending order."""
    matches = list(re.finditer(r"(^##\s+[^\n]+)", text, flags=re.MULTILINE))
    if not matches:
        return text
    preamble = text[:matches[0].start()]
    sections: list[tuple[int, int, str]] = []
    has_numbered_chapters = False
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        header = m.group(1).strip()
        body = text[start:end].strip()
        ch_num = _extract_canonical_chapter_num(header)
        if ch_num is not None:
            has_numbered_chapters = True
        else:
            ch_num = 900 + i
        sections.append((ch_num, i, body))

    if not has_numbered_chapters:
        return text

    sections.sort(key=lambda s: (s[0], s[1]))
    res = preamble.strip()
    if res:
        res += "\n\n"
    res += "\n\n".join(s[2] for s in sections) + "\n"
    return res


_NUMBERED_SECTION = re.compile(r"^###\s+[^\n\d]*(\d+)\.(\d+)\b[^\n]*$", re.MULTILINE)


def _chapter_parts(text: str) -> list[str]:
    """The text cut before every `## ` heading (what precedes the first one is the first part)."""
    return re.split(r"(?=^##\s)", text, flags=re.MULTILINE)


def sort_sections(text: str) -> str:
    """Every chapter with its numbered sections (`### N.k`) in ascending order: one written again after the others was
    appended, and the thesis of 24.12 read 4.3, 4.4, 4.5, 4.1, 4.2 while the PDF numbered them anew."""
    parts = []
    for part in _chapter_parts(text):
        heads = list(_NUMBERED_SECTION.finditer(part))
        order = [(int(m.group(1)), int(m.group(2))) for m in heads]
        if order != sorted(order):
            ends = [m.start() for m in heads[1:]] + [len(part)]
            blocks = sorted(zip(order, (part[m.start(): end].strip() for m, end in zip(heads, ends, strict=True)), strict=True), key=lambda b: b[0])
            part = part[: heads[0].start()] + "\n\n".join(b for _, b in blocks) + "\n\n"
        parts.append(part)
    return "".join(parts)


def repeated_sections(text: str) -> list[str]:
    """Numbers (`1.1`) of the sections a chapter holds more than once."""
    found: list[str] = []
    for part in _chapter_parts(text):
        numbers = [f"{m.group(1)}.{m.group(2)}" for m in _NUMBERED_SECTION.finditer(part)]
        found += [n for n in dict.fromkeys(numbers) if numbers.count(n) > 1]
    return found


def split_section_title(title: str, body: str) -> tuple[str, str]:
    """A title of several lines (`Rozdział 2: …\\n### 2.2 …`) is the chapter heading plus the first lines of the body.
    2026-11-20 (02): the discoverer's `### 2.2` inside the title replaced the whole chapter 2 written by T2."""
    first, *rest = [line for line in str(title).strip().splitlines() if line.strip()] or [""]
    return first.strip(), "\n".join(rest + [body]) if rest else body


def _demote_embedded_h2(body: str) -> str:
    """A section body must not contain ## headings. Those become extra chapters on the next edit."""
    return re.sub(r"^##(?=\s)", "###", body, flags=re.MULTILINE)


# A numbered section `### N.k` ends at the next numbered section or chapter, not at any `###`: an unnumbered
# `### Przestrzeń akcji` inside 3.1 ended it there, so each rewrite of 3.1 left the old tail below the new text
# (01 of 12.12: chapter 3 grew to 51 headings, every section two or three times, and its writers' `find` failed).
_SECTION_END = r"(?=^##\s|^###\s+\d+\.\d+\b|\Z)"


def _demote_unnumbered_h3(body: str) -> str:
    """An unnumbered `###` inside a section is its sub-heading: `####`."""
    return re.sub(r"^###(?=\s+(?!\d+\.\d+\b))", "####", body, flags=re.MULTILINE)


def section_span(text: str, part: str) -> tuple[int, int] | None:
    """Where chapter `N` or section `N.k` stands in a thesis.md (its heading included); None when it has no heading."""
    chapter, _, k = part.partition(".")
    for i, cm in enumerate(heads := list(re.finditer(r"^##\s+([^\n]+)$", text, flags=re.MULTILINE))):
        if str(_extract_canonical_chapter_num(cm.group(1))) != chapter:
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        if not k:
            return cm.start(), end
        sub = re.compile(rf"^###\s+[^\n]*\b{re.escape(part)}\b[^\n]*$(.*?){_SECTION_END}", re.MULTILINE | re.DOTALL)
        m = sub.search(text, cm.start(), end)
        return (m.start(), m.end()) if m else None
    return None


def _single_backslash_commands(body: str) -> str:
    """A JSON escape that survived (two backslashes before `pi` or `mathbb`) is not LaTeX. Two backslashes followed
    by a space or a newline (a line break) stay."""
    return re.sub(r"\\{2,}(?=[A-Za-z])", lambda _: "\\", body)


def _merge_or_replace_chapter_body(existing_body: str, new_body: str) -> str:
    """Merge numbered subsections (`### N.k`) into `existing_body` when `new_body` edits only a subset of them,
    and protect existing subsections when `new_body` is only a short chapter lead-in without any `###` heading."""
    trimmed = new_body.strip()
    new_subs = list(re.finditer(r"^###\s+([^\n]+)", trimmed, flags=re.MULTILINE))
    ex_subs = list(re.finditer(r"^###\s+([^\n]+)", existing_body.strip(), flags=re.MULTILINE))
    if not ex_subs:
        return trimmed
    if not new_subs:
        ex_sub_text = existing_body.strip()[ex_subs[0].start() :]
        if len(trimmed.split()) * 2 < len(ex_sub_text.split()):
            return f"{trimmed}\n\n{ex_sub_text}".strip()
        return trimmed
    ex_ids = {m.group(1) for sub in ex_subs if (m := re.search(r"\b(\d+\.\d+)\b", sub.group(1)))}
    new_blocks: list[tuple[str, str]] = []
    for i, sub in enumerate(new_subs):
        m_id = re.search(r"\b(\d+\.\d+)\b", sub.group(1))
        if not m_id:
            return trimmed
        end = new_subs[i + 1].start() if i + 1 < len(new_subs) else len(trimmed)
        new_blocks.append((m_id.group(1), trimmed[sub.start() : end].strip()))
    if len(new_blocks) == 1 or (ex_ids and {sid for sid, _ in new_blocks} < ex_ids):
        merged = existing_body.strip()
        lead = trimmed[: new_subs[0].start()].strip()
        if lead:
            first_ex = re.search(r"^###\s+", merged, flags=re.MULTILINE)
            merged = f"{lead}\n\n{merged[first_ex.start():]}" if first_ex else lead
        for sub_id, block in new_blocks:
            sub_pat = re.compile(
                rf"(^###\s+[^\n]*\b{re.escape(sub_id)}\b[^\n]*$)(.*?){_SECTION_END}",
                re.MULTILINE | re.DOTALL,
            )
            if sub_pat.search(merged):
                merged = sub_pat.sub(lambda _, b=block: b + "\n\n", merged, count=1).strip()
            else:
                merged = merged.strip() + "\n\n" + block
        return merged.strip()
    return trimmed


def edit_document_section(
    file_path: str | Path,
    section_title: str,
    new_content: str,
) -> dict[str, Any]:
    """Edit a single chapter or subsection in a .md or .tex file without overwriting unrelated sections."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix not in (".md", ".tex"):
        return {
            "status": "error",
            "file": str(path),
            "error": f"Unsupported document format '{suffix}'. Expected .md or .tex.",
        }

    normalized_body = _strip_duplicate_leading_heading(new_content, section_title)
    if suffix == ".md":
        normalized_body = _single_backslash_commands(_demote_embedded_h2(normalized_body))
    sub_info = _extract_subsection_nums(section_title) if suffix == ".md" else None

    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        if suffix == ".tex":
            initial = f"\\subsection{{{section_title}}}\n{normalized_body}\n"
        elif sub_info is not None:
            ch_num, _ = sub_info
            clean_sub_title = re.sub(r"^###+\s*", "", section_title.strip())
            initial = f"## Rozdział {ch_num}\n\n### {clean_sub_title}\n{normalized_body}\n"
        else:
            initial = f"## {section_title}\n{normalized_body}\n"
        path.write_text(initial, encoding="utf-8")
        return {
            "status": "ok",
            "file": str(path),
            "section_title": section_title,
            "action": "created",
        }

    existing = path.read_text(encoding="utf-8")

    if suffix == ".md":
        if sub_info is not None:
            ch_num, sub_id = sub_info
            clean_sub_title = re.sub(r"^###+\s*", "", section_title.strip())
            sub_block = f"### {clean_sub_title}\n{_demote_unnumbered_h3(normalized_body)}"
            # Find parent chapter ## Rozdział ch_num
            ch_matches = list(re.finditer(r"^##\s+([^\n]+)$", existing, flags=re.MULTILINE))
            target_ch_span: tuple[int, int, str] | None = None
            for i, cm in enumerate(ch_matches):
                if _extract_canonical_chapter_num(cm.group(1)) == ch_num:
                    c_start = cm.start()
                    c_end = ch_matches[i + 1].start() if i + 1 < len(ch_matches) else len(existing)
                    target_ch_span = (c_start, c_end, existing[c_start:c_end])
                    break
            if target_ch_span is not None:
                c_start, c_end, ch_text = target_ch_span
                sub_pat = re.compile(
                    rf"(^###\s+[^\n]*\b{re.escape(sub_id)}\b[^\n]*$)(.*?){_SECTION_END}",
                    re.MULTILINE | re.DOTALL,
                )
                if sub_pat.search(ch_text):
                    new_ch_text = sub_pat.sub(lambda _: f"{sub_block}\n\n", ch_text, count=1)
                    action = "replaced"
                else:
                    new_ch_text = ch_text.rstrip() + f"\n\n{sub_block}\n\n"
                    action = "appended"
                updated = existing[:c_start] + new_ch_text + existing[c_end:]
            else:
                sep = "\n" if existing.endswith("\n") else "\n\n"
                updated = f"{existing}{sep}## Rozdział {ch_num}\n\n{sub_block}\n"
                action = "appended"
            updated = _sort_markdown_chapters(updated)
        else:
            exact_pattern = re.compile(
                rf"(^##\s+{re.escape(section_title)}\s*$)(.*?)(?=^##\s+|\Z)",
                re.MULTILINE | re.DOTALL,
            )
            target_ch_num = _extract_canonical_chapter_num(section_title)
            if exact_pattern.search(existing):
                updated = exact_pattern.sub(
                    lambda m: f"{m.group(1)}\n{_merge_or_replace_chapter_body(m.group(2), normalized_body)}\n\n",
                    existing,
                    count=1,
                )
                action = "replaced"
            elif target_ch_num is not None:
                # Match existing chapter with the same canonical chapter number (e.g. Rozdział 2 or Section III)
                ch_matches = list(re.finditer(r"^##\s+([^\n]+)$", existing, flags=re.MULTILINE))
                matched_span: tuple[int, int, str] | None = None
                for i, cm in enumerate(ch_matches):
                    if _extract_canonical_chapter_num(cm.group(1)) == target_ch_num:
                        c_start = cm.end()
                        c_end = ch_matches[i + 1].start() if i + 1 < len(ch_matches) else len(existing)
                        matched_span = (cm.start(), c_end, existing[c_start:c_end])
                        break
                if matched_span is not None:
                    h_start, c_end, old_body = matched_span
                    merged_body = _merge_or_replace_chapter_body(old_body, normalized_body)
                    updated = existing[:h_start] + f"## {section_title}\n{merged_body}\n\n" + existing[c_end:]
                    action = "replaced"
                else:
                    sep = "\n" if existing.endswith("\n") else "\n\n"
                    updated = f"{existing}{sep}## {section_title}\n{normalized_body}\n"
                    action = "appended"
            else:
                sep = "\n" if existing.endswith("\n") else "\n\n"
                updated = f"{existing}{sep}## {section_title}\n{normalized_body}\n"
                action = "appended"
            updated = _sort_markdown_chapters(updated)
    else:
        pattern = re.compile(
            rf"(\\(?:sub)*section\{{{re.escape(section_title)}\}})(.*?)(?=\\(?:sub)*section\{{|\Z)",
            re.DOTALL,
        )
        if pattern.search(existing):
            updated = pattern.sub(
                lambda m: f"{m.group(1)}\n{normalized_body}\n\n",
                existing,
                count=1,
            )
            action = "replaced"
        else:
            sep = "\n" if existing.endswith("\n") else "\n\n"
            updated = f"{existing}{sep}\\subsection{{{section_title}}}\n{normalized_body}\n"
            action = "appended"

    path.write_text(updated, encoding="utf-8")
    return {
        "status": "ok",
        "file": str(path),
        "section_title": section_title,
        "action": action,
    }

