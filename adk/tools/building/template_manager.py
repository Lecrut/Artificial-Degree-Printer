"""ADK Academic Template Manager.

Manages deterministic LaTeX templates for academic degree theses and scientific papers:
1. 'thesis_plodz': Politechnika Łódzka Praca Dyplomowa (Zarządzenie 6/2025 Rektora PŁ, klasa ThesisPLodz.cls)
2. 'paper_ieee': IEEEtran Scientific Conference / Transaction Paper (klasa IEEEtran.cls)
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Any

from adk.core.language import resolve_language
from adk.core.workspace_files import BLUEPRINT_FILE, RESULTS_FILE, THESIS_FILE, read_csv_rows, read_json_or
from adk.tools.building.diagram import drawn
from adk.tools.building.page_fit import FIT_ENVIRONMENT
from adk.tools.building.thesis_layout import (
    THESIS_LEVELS,
    PAPER_LEVELS,
    _abstract_parts,
    _bibliography,
    _body_headings,
    _strip_front_matter,
    _bracket_citations,
    _chapter_title,
    _escape_latex_prose,
    _figure_block,
    _inline_figures,
    _markdown_tables,
    math_in_heading,
    _placed_figures,
    _results_table,
    _section_marks,
    SECTION_MARK,
    _short_title,
)
from adk.tools.verification.labels import labels_of

if TYPE_CHECKING:
    from adk.benchmarks.tasks import BenchmarkTaskSpec

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / "templates"
SUPPORTED_TEMPLATES = ("thesis_plodz", "paper_ieee")


def resolve_template_name(
    thesis_type: str | None = None,
    requested_template: str | None = None,
) -> str:
    """Resolve active template name deterministically from user request or thesis_type."""
    if requested_template:
        norm = requested_template.strip().lower()
        if norm in SUPPORTED_TEMPLATES:
            return norm
        if any(k in norm for k in ("plodz", "lodz", "politechnika", "inz", "mgr", "magist", "licencj")):
            return "thesis_plodz"
        if any(k in norm for k in ("ieee", "paper", "article", "naukow")):
            return "paper_ieee"

    t_type = (thesis_type or "engineering").strip().lower()
    if t_type in ("paper", "article", "scientific_paper", "naukowy"):
        return "paper_ieee"
    return "thesis_plodz"


def parse_template_flag(flag_val: str | None) -> tuple[str | None, str | None]:
    """Parse CLI --template flag into (template_name, thesis_type) or (None, None) when auto/unset."""
    if not flag_val:
        return None, None
    norm = flag_val.strip().lower()
    if norm in ("auto", "default", ""):
        return None, None
    if norm in ("ask", "pytaj", "interactive"):
        return "ask", "ask"
    if norm in ("ieee", "paper_ieee", "paper", "article", "scientific_paper", "naukowy", "artykul"):
        return "paper_ieee", "paper"
    if norm in ("mgr", "magisterska", "master", "msc", "plodz_mgr", "thesis_plodz_mgr"):
        return "thesis_plodz", "magisterska"
    if norm in ("plodz", "thesis_plodz", "inz", "inzynierska", "engineering", "licencjacka", "dyplomowa"):
        return "thesis_plodz", "inzynierska"
    resolved = resolve_template_name(requested_template=norm)
    return resolved, ("paper" if resolved == "paper_ieee" else "inzynierska")


def prompt_user_for_template(
    context_label: str = "",
    default_template: str = "thesis_plodz",
    default_thesis_type: str = "inzynierska",
) -> tuple[str, str]:
    """Interactively ask the user in the terminal which LaTeX template to use."""
    import os
    import sys

    if os.environ.get("PYTEST_CURRENT_TEST") or not sys.stdin or not sys.stdin.isatty():
        return default_template, default_thesis_type

    header = f" dla zadania '{context_label}'" if context_label else ""
    print("\n" + "=" * 80, flush=True)
    print(f"[WYBÓR SZABLONU DOKUMENTU LATEX{header}]", flush=True)
    print("  1) Praca Inżynierska - Politechnika Łódzka (szablon: thesis_plodz, stopień: inzynierska)", flush=True)
    print("  2) Praca Magisterska - Politechnika Łódzka (szablon: thesis_plodz, stopień: magisterska)", flush=True)
    print("  3) Artykuł Naukowy IEEEtran              (szablon: paper_ieee,   typ: paper)", flush=True)
    default_num = "3" if default_template == "paper_ieee" else ("2" if default_thesis_type == "magisterska" else "1")
    try:
        ans = input(f"Wybierz szablon [1/2/3 lub nazwa, Enter={default_num}]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        ans = ""
    print("=" * 80 + "\n", flush=True)

    if not ans:
        return default_template, default_thesis_type
    if ans in ("1", "inz", "inzynierska", "plodz", "thesis_plodz"):
        return "thesis_plodz", "inzynierska"
    if ans in ("2", "mgr", "magisterska", "master", "msc"):
        return "thesis_plodz", "magisterska"
    if ans in ("3", "ieee", "paper_ieee", "paper", "naukowy", "article"):
        return "paper_ieee", "paper"
    tpl, t_type = parse_template_flag(ans)
    return (tpl or default_template), (t_type or default_thesis_type)


def detect_template_from_prompt(
    user_prompt: str,
    thesis_type: str | None = None,
    requested_template: str | None = None,
) -> dict[str, Any]:
    """Decide which academic template and thesis_type to use from user_prompt, or flag uncertainty so the system asks."""
    if requested_template or thesis_type:
        resolved_tpl = resolve_template_name(thesis_type=thesis_type, requested_template=requested_template)
        resolved_type = (
            thesis_type.strip().lower()
            if thesis_type
            else ("paper" if resolved_tpl == "paper_ieee" else "inzynierska")
        )
        return {
            "thesis_type": resolved_type,
            "template_name": resolved_tpl,
            "is_certain": True,
            "question": None,
        }

    text = (user_prompt or "").strip()
    lower = text.lower()

    # 1. Explicit scientific paper / IEEEtran indicators
    paper_pattern = re.compile(
        r"\b(paper_ieee|ieeetran|ieee\s+paper|ieee\s+conference|scientific\s+paper|conference\s+paper|"
        r"research\s+paper|artyku[łl]\s+naukowy|publikacj[aę]\s+naukow[aą]|"
        r"thesis_type\s*[=:]\s*['\"]?paper|template_name\s*[=:]\s*['\"]?paper_ieee)\b",
        re.IGNORECASE,
    )
    if paper_pattern.search(lower):
        return {
            "thesis_type": "paper",
            "template_name": "paper_ieee",
            "is_certain": True,
            "question": None,
        }

    # 2. Explicit Master's thesis (Praca Magisterska - II stopień) indicators
    msc_pattern = re.compile(
        r"\b(magistersk[aąiej]|master'?s\s+thesis|master\s+thesis|praca\s+magisterska|"
        r"ii\s+stopie[ńn]|thesis_type\s*[=:]\s*['\"]?magisterska)\b",
        re.IGNORECASE,
    )
    if msc_pattern.search(lower):
        return {
            "thesis_type": "magisterska",
            "template_name": "thesis_plodz",
            "is_certain": True,
            "question": None,
        }

    # 3. Explicit Engineering / Bachelor's thesis (Praca Inżynierska - I stopień) or PŁ template indicators
    eng_pattern = re.compile(
        r"\b(in[żz]yniersk[aąiej]|licencjack[aąiej]|engineering\s+thesis|bachelor'?s?\s+thesis|"
        r"praca\s+in[żz]ynierska|praca\s+dyplomowa|thesis_plodz|thesisplodz|politechnik[ai]\s+[łl][óo]dzk[ai]|"
        r"thesis_type\s*[=:]\s*['\"]?inzynierska|template_name\s*[=:]\s*['\"]?thesis_plodz)\b",
        re.IGNORECASE,
    )
    if eng_pattern.search(lower):
        return {
            "thesis_type": "inzynierska",
            "template_name": "thesis_plodz",
            "is_certain": True,
            "question": None,
        }

    # 4. Ambiguous / unspecified template in prompt -> system is uncertain and must ask
    return {
        "thesis_type": "inzynierska",
        "template_name": "thesis_plodz",
        "is_certain": False,
        "question": (
            "Nie określono jednoznacznie szablonu dokumentu w zadaniu. "
            "Którego szablonu LaTeX użyć: 'thesis_plodz' (Praca Dyplomowa PŁ: inzynierska/magisterska) "
            "czy 'paper_ieee' (Artykuł Naukowy IEEEtran)?"
        ),
    }


def copy_template_assets(template_name: str, target_dir: Path) -> list[Path]:
    """Copy all class files (.cls), packages (.sty) and assets from template to target_dir."""
    src_dir = TEMPLATES_DIR / template_name
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Template directory not found: {src_dir}")

    target_dir.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for item in src_dir.iterdir():
        if item.is_file() and item.suffix in (".cls", ".sty", ".png", ".pdf", ".jpg"):
            dest = target_dir / item.name
            shutil.copy2(item, dest)
            copied.append(dest)
    return copied


def _thesis_chapters(workspace_dir: Path) -> list[tuple[str, str]]:
    """The chapters exactly as the agents wrote them: every `## ` section of thesis.md, in order. Nothing is
    filled in from the task spec or from fixtures (2026-11-18: missing chapters of live theses were taken from the
    benchmark spec)."""
    md_file = workspace_dir / THESIS_FILE
    if not md_file.exists():
        return []
    raw_md = md_file.read_text(encoding="utf-8", errors="ignore")
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", raw_md, flags=re.MULTILINE))
    return [
        (m.group(1).strip(), raw_md[m.end() : matches[i + 1].start() if i + 1 < len(matches) else len(raw_md)].strip())
        for i, m in enumerate(matches)
    ]


def _figure_files(workspace_dir: Path) -> list[str]:
    """Figures the experiment produced (`figures/*.pdf|png`, one per name, PDF preferred)."""
    fig_dir = workspace_dir / "figures"
    if not fig_dir.is_dir():
        return []
    by_stem: dict[str, str] = {}
    for p in sorted(fig_dir.iterdir()):
        if p.suffix.lower() in (".pdf", ".png") and (p.stem not in by_stem or p.suffix.lower() == ".pdf"):
            by_stem[p.stem] = f"figures/{p.name}"
    return list(by_stem.values())


def render_template_latex(
    spec: BenchmarkTaskSpec,
    workspace_dir: Path,
    template_name: str | None = None,
    thesis_type: str | None = None,
    abstract: str = "",
) -> Path:
    """Typeset the thesis the agents wrote (thesis.md), the experiment's results table and figures, and the
    bibliography in the workspace, with the chosen template. `abstract` comes from the plan (thesis statement)."""
    chosen_template = resolve_template_name(
        thesis_type=thesis_type or getattr(spec, "thesis_type", None),
        requested_template=template_name or getattr(spec, "template_name", None),
    )
    copy_template_assets(chosen_template, workspace_dir)

    bib_path = workspace_dir / "references.bib"
    if bib_path.exists():
        bib_path.write_text(re.sub(r"(?<!\\)&", r"\\&", bib_path.read_text(encoding="utf-8", errors="ignore")), encoding="utf-8")

    headers, rows = read_csv_rows(workspace_dir / RESULTS_FILE)
    labels = labels_of(workspace_dir)
    blueprint = read_json_or(workspace_dir / BLUEPRINT_FILE, {})
    declared = [str(m) for m in blueprint.get("metrics") or []] if isinstance(blueprint, dict) else []
    shown_figures: set[str] = set()
    chapters = _thesis_chapters(workspace_dir) or [("Rozdział 1", "")]

    language = resolve_language(getattr(spec, "language", ""), thesis_type or getattr(spec, "thesis_type", None))
    class_language = "english" if language == "en" else "polski"  # the class loads babel in it
    results_table_tex = _results_table(rows, english=chosen_template != "thesis_plodz" or language == "en", labels=labels, declared=declared, width="\\textwidth" if chosen_template == "thesis_plodz" else "\\columnwidth") if headers else ""
    bib_text = bib_path.read_text(encoding="utf-8", errors="ignore") if bib_path.exists() else ""
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib_text))

    # Determine which chapter hosts the empirical results CSV table & comparison chart
    results_idx = -1
    for i, (ch_title, _) in enumerate(chapters):
        ch_l = ch_title.lower()
        if any(w in ch_l for w in ("wynik", "ewaluacj", "eksperyment", "badani", "evaluation", "results", "empirical")):
            results_idx = i
            break
    if results_idx == -1:
        results_idx = max(0, len(chapters) - 2) if len(chapters) >= 3 else len(chapters) - 1

    figures = _figure_files(workspace_dir)
    placed = _placed_figures("\n".join(body for _, body in chapters))
    unplaced_figures = [fig for fig in figures if Path(fig).stem not in placed]
    parts = _abstract_parts(workspace_dir, abstract, language)
    esc_abstract_pl, esc_abstract_en = _escape_latex_prose(parts["pl"]), _escape_latex_prose(parts["en"])
    esc_keywords_pl, esc_keywords_en = _escape_latex_prose(parts["keywords_pl"]), _escape_latex_prose(parts["keywords_en"])

    def abstract_part(macro: str, text: str, keywords_macro: str, keywords: str) -> str:
        """An empty part is `\\abstract{}`: the class prints a part only when it is not empty (a blank line would make it one)."""
        return f"\\{macro}{{\n{text}\n}}\n\\{keywords_macro}{{{keywords}}}" if text else f"\\{macro}{{}}\n\\{keywords_macro}{{}}"

    abstract_tex = (
        abstract_part("abstract", esc_abstract_pl, "keywords", esc_keywords_pl) + "\n\n"
        + abstract_part("abstractsecondary", esc_abstract_en, "keywordssecondary", esc_keywords_en)
    )

    t_type = (thesis_type or getattr(spec, "thesis_type", "engineering")).strip().lower()
    if t_type in ("magisterska", "master", "msc"):
        deg_val = "magisterska"
    elif t_type in ("licencjacka", "licencjat", "bachelor", "ba"):
        deg_val = "licencjacka"
    else:
        deg_val = "inzynierska"

    if chosen_template == "thesis_plodz":
        # Politechnika Łódzka ThesisPLodz template with dynamic N chapters
        rendered_chapters: list[str] = []
        for i, (c_title, c_body) in enumerate(chapters):
            esc_t = _escape_latex_prose(math_in_heading(_chapter_title(c_title)))
            body = _inline_figures(_bracket_citations(_body_headings(drawn(_strip_front_matter(c_body), _escape_latex_prose), THESIS_LEVELS), bib_keys), figures, "0.86\\textwidth", shown_figures)
            body = _markdown_tables(body, "\\textwidth", labels)
            esc_b = _section_marks(_escape_latex_prose(body))
            c_parts = [f"{SECTION_MARK}{i + 1}\n\\chapter{{{esc_t}}}\n{esc_b}"]
            if i == results_idx:
                c_parts += [results_table_tex] if results_table_tex else []
                c_parts += [_figure_block(fig, "0.86\\textwidth") for fig in unplaced_figures]
            rendered_chapters.append("\n\n".join(c_parts))
        chapters_body_tex = "\n\n".join(rendered_chapters)

        tex_content = f"""% Szablon Pracy Dyplomowej Politechniki Łódzkiej (Zarządzenie Nr 6/2025 Rektora PŁ)
\\documentclass[W2, {class_language}]{{ThesisPLodz}}
% The class loads TikZ; the writer's diagrams use `below=of` (02 of 30.11: PGF `Unknown function of`, §XLVII H4).
\\usetikzlibrary{{positioning,arrows.meta,shapes.geometric}}

\\authortitle{{inż.}}
\\authorname{{Neuro-Symbolic ADK (Artificial-Degree-Printer)}}
\\studentnumber{{240000}}
\\boldauthorinbib{{ADK, N.-S.}}

\\thesistitle{{{_escape_latex_prose(spec.title_pl)}}}
\\thesisshorttitle{{{_escape_latex_prose(_short_title(spec.title_en))}}}

\\degreename{{{deg_val}}}
\\fieldofstudy{{Sztuczna Inteligencja i Uczenie Maszynowe}}
\\department{{Instytut Informatyki Stosowanej}}

\\supervisor{{dr hab. inż. Promotor Akademicki, prof. PŁ}}
\\bibliographyfile{{references}}

{FIT_ENVIRONMENT}
{abstract_tex}

\\renewcommand{{\\texttt}}[1]{{\\ifmmode\\mathtt{{#1}}\\else{{\\normalfont\\ttfamily #1}}\\fi}}

\\begin{{document}}

{chapters_body_tex}

{_bibliography(chapters_body_tex, "plain")}

\\end{{document}}
"""
    else:
        # IEEEtran Scientific Paper template with dynamic N sections
        rendered_sections: list[str] = []
        for i, (c_title, c_body) in enumerate(chapters):
            esc_t = _escape_latex_prose(math_in_heading(_chapter_title(c_title)))
            body = _inline_figures(_bracket_citations(_body_headings(drawn(_strip_front_matter(c_body), _escape_latex_prose), PAPER_LEVELS), bib_keys), figures, "\\columnwidth", shown_figures)
            esc_b = _section_marks(_escape_latex_prose(_markdown_tables(body, "\\columnwidth", labels)))
            s_parts = [f"{SECTION_MARK}{i + 1}\n\\section{{{esc_t}}}\n{esc_b}"]
            if i == results_idx:
                s_parts += [results_table_tex] if results_table_tex else []
                s_parts += [_figure_block(fig, "\\columnwidth") for fig in unplaced_figures]
            rendered_sections.append("\n\n".join(s_parts))
        sections_body_tex = "\n\n".join(rendered_sections)

        tex_content = f"""% IEEE Scientific Conference Paper Template (IEEEtran)
\\documentclass[conference]{{IEEEtran}}
\\usepackage{{iftex}}
\\ifXeTeX
  \\usepackage{{fontspec}}
\\else
  \\usepackage[utf8]{{inputenc}}
  \\usepackage[T1]{{fontenc}}
\\fi
\\usepackage{{amsmath,amssymb,amsfonts}}
\\usepackage{{booktabs}}
\\usepackage{{graphicx}}
\\usepackage{{tikz}}
\\usetikzlibrary{{positioning,arrows.meta,shapes.geometric}}
\\usepackage[plainpages=false,pdfpagelabels,hidelinks]{{hyperref}}

\\makeatletter
\\def\\ps@IEEEtitlepagestyle{{%
  \\let\\@oddhead\\@empty
  \\let\\@evenhead\\@empty
  \\def\\@oddfoot{{\\normalfont\\footnotesize\\hfil\\thepage\\hfil}}%
  \\def\\@evenfoot{{\\normalfont\\footnotesize\\hfil\\thepage\\hfil}}%
}}
\\def\\ps@plain{{%
  \\let\\@oddhead\\@empty
  \\let\\@evenhead\\@empty
  \\def\\@oddfoot{{\\normalfont\\footnotesize\\hfil\\thepage\\hfil}}%
  \\def\\@evenfoot{{\\normalfont\\footnotesize\\hfil\\thepage\\hfil}}%
}}
\\def\\chapter{{\\@ifstar\\section\\section}}
\\makeatother
\\pagestyle{{plain}}

{FIT_ENVIRONMENT}
\\renewcommand{{\\texttt}}[1]{{\\ifmmode\\mathtt{{#1}}\\else{{\\normalfont\\ttfamily #1}}\\fi}}

\\begin{{document}}

\\title{{{_escape_latex_prose(spec.title_en)}}}

\\author{{\\IEEEauthorblockN{{Neuro-Symbolic ADK Author}}
\\IEEEauthorblockA{{\\textit{{Institute of Applied Computer Science}} \\\\
\\textit{{Lodz University of Technology}} \\\\
Lodz, Poland \\\\
Domain: {_escape_latex_prose(spec.domain)}}}}}

\\maketitle
\\thispagestyle{{plain}}

\\begin{{abstract}}
{esc_abstract_en}
\\end{{abstract}}

\\begin{{IEEEkeywords}}
{esc_keywords_en}
\\end{{IEEEkeywords}}

{sections_body_tex}

{_bibliography(sections_body_tex, "IEEEtran")}

\\end{{document}}
"""

    tex_path = workspace_dir / "thesis.tex"
    tex_path.write_text(tex_content, encoding="utf-8")
    return tex_path
