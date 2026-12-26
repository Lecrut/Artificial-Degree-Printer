"""Which language a text is in, and which of its words are no word of it, by code: Polish or English only (lingua and
hunspell dictionaries through spylls, no Java, no server).

Three checks of the thesis use it: a clause of the other language inside the prose of a chapter (a model slips from
Polish into English mid-sentence), the language of the abstract, and the words the dictionary does not know (a warning,
never a block). It reads prose, so code, math, TikZ, tables, pointers and quoted titles are cut out first. A single
foreign word inside a sentence is beyond the clause check; the dictionaries find it (`words_of_other_language`)."""

from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from lingua import Language, LanguageDetector, LanguageDetectorBuilder
from spylls.hunspell import Dictionary

MIN_WORDS = 6  # a passage shorter than this is a name or a term, not a language the author slipped into
SURE = 0.9  # confidence of the other language that makes a passage foreign
_LANGUAGES = {"pl": Language.POLISH, "en": Language.ENGLISH}

_CUT = re.compile(
    r"```[\s\S]*?```|`[^`\n]+`|\$\$[\s\S]*?\$\$|(?<!\\)\$[^$\n]+?(?<!\\)\$|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)"
    r"|\\begin\{(?:equation|align|gather|multline|math|displaymath|tikzpicture|tabular|table|lstlisting|verbatim)\*?\}[\s\S]*?"
    r"\\end\{(?:equation|align|gather|multline|math|displaymath|tikzpicture|tabular|table|lstlisting|verbatim)\*?\}"
    r"|\\(?:emph|textit|textsl)\{[^}]*\}|„[^”\n]*”|\"[^\"\n]*\"|«[^»\n]*»"  # a quoted title keeps its own language
    r"|\\(?:cite|ref|eqref|label|pageref|autoref|cref|url|includegraphics|input|include|bibliography)\w*\*?(?:\[[^\]]*\])?\{[^}]*\}"
    r"|\(\S+\.(?:png|pdf|jpe?g|svg)\)"  # the path of a markdown figure
    r"|\\[A-Za-z_]+\*?(?:\[[^\]]*\])?"
)
_SENTENCE = re.compile(r"(?<=[.!?:;])\s+|\n")
_WORD = re.compile(r"[^\W\d_]{2,}")
_SPELLED = re.compile(r"(?<!\w)[^\W\d_]{4,}(?!\w)")  # a whole word of letters: no digits, no underscores
_DICTIONARIES = Path(__file__).resolve().parents[2] / "resources" / "dictionaries"  # pl_PL and en_US (Hunspell), with their licences
_DICTIONARY_NAMES = {"pl": "pl_PL", "en": "en_US"}
TERM_USES = 3  # a word used this often in the thesis is a term of the author, not a slip
_MARKUP = re.compile(r"[{}#*|>~^\\]")


@lru_cache(maxsize=1)
def _detector() -> LanguageDetector:
    return LanguageDetectorBuilder.from_languages(*_LANGUAGES.values()).build()


def _is_other(passage: str, language: str) -> bool:
    other = next(lang for code, lang in _LANGUAGES.items() if code != language)
    return len(_WORD.findall(passage)) >= MIN_WORDS and _detector().compute_language_confidence(passage, other) >= SURE


def prose_of(text: str) -> list[str]:
    """The sentences of `text` that are prose: the words only, no code, math, pointers or markup."""
    cut = _CUT.sub(" ", text)  # whole text first: an environment spans lines
    return [s for s in (" ".join(_MARKUP.sub(" ", raw).split()) for raw in _SENTENCE.split(cut)) if s]


def passages_in_other_language(text: str, language: str) -> list[str]:
    """Passages of the prose of `text` written in the other of the two languages than `language` ("pl" or "en")."""
    found: list[str] = []
    for sentence in prose_of(text):
        if len(_WORD.findall(sentence)) < MIN_WORDS:
            continue
        for part in _detector().detect_multiple_languages_of(sentence):
            passage = sentence[part.start_index: part.end_index].strip()
            if part.language != _LANGUAGES[language] and _is_other(passage, language):
                found.append(passage)
    return found


@lru_cache(maxsize=2)
def _speller(language: str) -> Dictionary:
    name = _DICTIONARY_NAMES[language]
    return Dictionary.from_files(str(_DICTIONARIES / name / name))


def misspelled_words(chapter: str, language: str, corpus: str | None = None) -> list[str]:
    """Words of the prose of `chapter` that the dictionary of `language` does not know: a typo, a glued word, a word of
    another language. No list of exceptions to keep: a word the whole thesis (`corpus`) uses `TERM_USES` times or more is
    the author's term, a typo rarely repeats. Names, acronyms and identifiers (capitals inside, digits) are not read."""
    def words(text: str) -> list[str]:
        return [w for s in prose_of(text) for w in _SPELLED.findall(s) if w[1:].islower()]

    uses = Counter(w.lower() for w in words(corpus if corpus is not None else chapter))
    speller = _speller(language)
    return list(dict.fromkeys(
        w for w in words(chapter) if uses[w.lower()] < TERM_USES and not (speller.lookup(w) or speller.lookup(w.lower()))
    ))


# `(ang. gate)`, `*pipeline*`, `Z-score`: a term given in its language; `\begin{figure}` around a picture that is cut out later
_GLOSS = re.compile(r"\([^()\n]*\)|(?<![\w*])\*[^*\n]+\*(?![\w*])|\\(?:begin|end)\{(?:figure|table)\*?\}(?:\[\w+\])?|(?<![\\{\w])\w+(?:-\w+)+")


def words_of_other_language(chapter: str, language: str, corpus: str) -> list[str]:
    """Words of the prose that the dictionary of `language` does not know and that of the other language does (24.12:
    `however`, `whereas`, `significantly` inside Polish sentences). A term in brackets, italics or a compound and a word the thesis
    uses often are the author's choice."""
    other = _speller(next(code for code in _LANGUAGES if code != language))
    return [w for w in misspelled_words(_GLOSS.sub(" ", chapter), language, corpus) if w.islower() and other.lookup(w)]


def is_in_language(text: str, language: str) -> bool:
    """Whether `text`, read as a whole, is more in `language` than in the other one."""
    return _detector().compute_language_confidence(text, _LANGUAGES[language]) > 0.5
