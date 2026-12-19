System automatycznego tworzenia i wprowadzania zmian do projektów, prac dyplomowych oraz artykułów naukowych z dziedziny informatyki

Celem pracy jest opracowanie systemu automatyzującego tworzenie i modyfikowanie projektów informatycznych, obejmujących część praktyczną, kod źródłowy, dokumentację oraz treść pracy dyplomowej lub artykułu naukowego, z wykorzystaniem współczesnych modeli sztucznej inteligencji (lokalnych lub chmurowych). System będzie oparty na inżynierii promptów, inżynierii kontekstu oraz harness engineering, obejmującej zarządzanie stanem i pamięcią, dobór narzędzi, kontrolę przebiegu zadań, obsługę błędów, weryfikację wyników i rejestrowanie wykonanych operacji. 

System powinien działać przy minimalnym udziale użytkownika, pozostawiając mu przede wszystkim określenie wymagań, przekazywanie uwag oraz zatwierdzanie rezultatów. Poprawność wyników powinna być sprawdzana za pomocą opracowanych mechanizmów weryfikacji (np. testy jednostkowe czy metryki).

W ramach pracy powstanie modularny, wieloetapowy pipeline łączący modele, źródła wiedzy i narzędzia wykonawcze za pomocą łańcuchów oraz grafów zadań, co umożliwi planowanie pracy, wyszukiwanie informacji, generowanie kodu i tekstu, uruchamianie testów, ocenę rezultatów oraz ponawianie wybranych etapów. System powinien reagować na uwagi (np. promotora czy recenzenta), identyfikować fragmenty wymagające zmiany, zachowywać spójność między kodem i dokumentacją oraz wprowadzać kontrolowane poprawki do treści, struktury, formatowania i części praktycznej.

Dodatkowym zadaniem systemu będzie również odpowiednie przygotowanie (wyszukiwanie lub generowanie) ilustracji, diagramów czy wykresów wraz z opisami i informacją o ich pochodzeniu. Opracowane ilustracje powinny podlegać kontroli zgodności z treścią.

Materiał autora (jego projekt jest w przestrzeni roboczej; plan buduje na nim, nie pisze go od nowa):
- kod: adk/__init__.py, adk/benchmarks/__init__.py, adk/benchmarks/experiment.py, adk/benchmarks/inputs.py, adk/benchmarks/intake.py, adk/benchmarks/llm_logging.py, adk/benchmarks/resume.py, adk/benchmarks/runner.py, adk/benchmarks/tasks.py
- testy: brak
- dane: .github/workflows/deploy-viewer.yml
- punkty wejścia: adk/benchmarks/intake.py

--- notatka autora: .agents/rules/karpathy-guidelines.md ---
# Andrej Karpathy Coding Guidelines

Follow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.

---

## 1. Think Before Coding
- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.
- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.
- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.

---

## 2. Simplicity First
- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.
- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.
- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.

---

## 3. Surgical Changes
- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.
- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.
- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.

---

## 4. Goal-Driven Execution
- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).
- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.
- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.

--- notatka autora: AGENTS.md ---
# Andrej Karpathy Coding Guidelines

Follow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.

---

## 1. Think Before Coding
- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.
- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.
- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.

---

## 2. Simplicity First
- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.
- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.
- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.

---

## 3. Surgical Changes
- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.
- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.
- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.

---

## 4. Goal-Driven Execution
- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).
- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.
- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.

--- notatka autora: CLAUDE.md ---
# Andrej Karpathy Coding Guidelines (Claude Code Instructions)

Follow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.

---

## 1. Think Before Coding
- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.
- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.
- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.

---

## 2. Simplicity First
- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.
- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.
- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.

---

## 3. Surgical Changes
- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.
- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.
- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.

---

## 4. Goal-Driven Execution
- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).
- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.
- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.

--- notatka autora: CODEBASE_MAP.md ---
# CODEBASE_MAP — skrót dla agenta (stan 2026-11-23)

Cel: znaleźć właściwe miejsce bez przeszukiwania repo. Szczegóły decyzji: `audit_repairs.md` (indeks na górze, sekcje §II–§XI; hipergraf: §VII.12, realizacja §VII.13; plan i krytyk: §VIII; porządki: §IX; **jeden hipergraf: §X**; mocki i logowanie: §X.6; łatki planu: §X.7; **naprawy po benchmarku 18.11 (stopnie uwag, przeplanowanie): §XI; komunikacja krytyk ↔ planista po 19.11: §XII; wymuszona architektura i sprzeczne prompty: §XIII (`tests/agents/test_prompt_consistency.py`); benchmarki 20.11, przeredagowane teksty benchmarków i otwarte naprawy U1–U10: §XV; budowa po 21.11: §XV.12; **planowanie etapami: §XVI**; **człowiek w pętli, własna praca: §LIV**; **praca za krótka — podrozdziały w planie, writer po podrozdziale, `openany`: §LV**; audyt XII, krytycy widzą stuby, Gate 3: §XVII; ewolucja po krytyku: §XVIII; **doctesty wyłączone — plan nie niesie przykładów wykonywalnych: §XIX**; **diagnoza benchmarków 22.11, historia błędów i akta przeplanowania: §XX**; fałszywy `verified` (guardy `TEST_NO_ASSERTIONS`/`FUNCTION_NEVER_RETURNS`), przeplanowanie z `dependencies`, `force_ready`, cofnięcie `verified → stale`: §XXI; przyczyny porażek 01/02, wspólny przegląd testu `TEST_REVIEW` po porażce lub zmianie σ, `SPEC_AMEND_SKIPPED`, plan U2 etap 2/U4b: §XXII**). **wznawianie przebiegu ze stanu (`main.py --benchmark-task N --resume-from <folder>`, `adk/benchmarks/resume.py`, `orchestration/run/resume.py`, przycisk w viewerze): §XXV**. `adk_architecture.txt` i `documentation/` są **sprzed listopada** — nie ufać im co do szczegółów.

## Zasady, których nie łamać
- Teksty dla modelu tylko w `orchestration/agent_texts.py` (po angielsku); pliki rdzenia ≤ 400 linii.
- `.env` — **nie czytać i nie edytować bez zgody użytkownika**. Modele: SML (mały, główny) / LRM (duży, pomocniczy); oba tiery zostają, ale od 26.11 `HARNESS_FORCE_TIER` (domyślnie `LRM`) kieruje wszystkie wywołania na LRM, aż harness zostanie zamknięty (§XXXIII).
- D1: brak instalacji pakietów w trakcie przebiegu. D2: importy z jednego źródła prawdy (`specification[...]["import"]`, `available_packages`), żadnego auto-wstawiania. D3: kto diagnozuje, ten nie edytuje (weryfikacja tylko zgłasza; brak `ruff --fix`).
- Ewolucja działa **w trakcie** przebiegu, ale tylko na wzorzec (≥2 zadania, ta sama kategoria) i z regułami „When…, …, because…”.
- Logi: od 2026-11-15 każde zadanie benchmarku loguje na żywo do `<piaskownica>/workspace/logs/` → kopia w `adk/workspace/benchmarks/<zadanie>/logs/` (`harness_process.log`, `agent_trace.jsonl`, `llm_interactions.*`). Globalne `adk/logs/` (~2 GB, stare przebiegi) — **nigdy nie czytać w całości**. Analiza: `scripts/analyze_run.py --logs <folder> --date …`.
- Weryfikacja: szybko po każdej zmianie `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider -m "not slow"` (~30 s; 22 testy `slow` wskazuje `_SLOW` w `tests/conftest.py`), pełna przed commitem `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider` (~2,5 min) + `.venv/Scripts/python.exe -m ruff check adk tests main.py scripts`. Testy mają nie dotykać `adk/logs/` ani `adk/state/` (conftest + fikstury).
- `adk/state/` w repo = zasiew: dane ma tylko `agent_registry.json`, pliki przebiegu są puste (`core/models.RUNTIME_STATE_EMPTY`, `reset_runtime_state`). Piaskownica benchmarku i scenariusz `main.py` startują od pustych form.

## Hipergraf = jedyny zapis struktury projektu (od 2026-11-18, Audyt VIII §X)
`state/hypergraph.json` (`adk/hypergraph/`) to **jedyny** plik grafu; starej macierzy (`hypergraph_matrix.json`, `n1…`, role `v1..v5`) już nie ma. Macierz incydencji (z rolami) liczy viewer (`viewer/shared/utils/incidence.ts`).
- **Wierzchołki** = zaplanowane artefakty, id = ścieżka (rozdział: `thesis.md#chN`; zaplanowany podrozdział: `thesis.md#chN.k`, rodzaj `section`, rola `S` w worku N rozdziału, `sections_of` — własny stan i historia, zadania zostają na rozdziale, §LVIII.4); `state`, `last_writer`, `history` (ostatnie werdykty i odrzucone odpowiedzi), `failures` (licznik do eskalacji modelu), `files` (pliki pomocnicze modułu). Stany: `spec` → `stub` → treść (`impl` kod, `written` test, `drafted` rozdział) → `verified`; `stale` (wyniki z nieaktualnego kodu), `failed` (zadanie wyczerpało naprawy, czeka na przeplanowanie).
- **Worki**: I (moduł: P producent / C używający / T testy; σ = symbole, `uses`, pakiety; zachowanie opisuje docstring słowami, bez `>>>`), R (`R:run`: punkt wejścia P, **każdy moduł, który uruchamia** C, zadeklarowany moduł wykresów `plots` C, `results.csv` O — jawny kontrakt w promptach), N (rozdział X + to, co cytuje C). `Edge.observed` = członkowie dopisani z obserwacji.
- **Plan wyznacza minimum, obserwacja rozszerza** (`observe.diff` + `observe.absorbable` → `spec_gate._absorb`): wolno dodać publiczny symbol, parametr z wartością domyślną, import zaplanowanego modułu (bez cyklu), plik pomocniczy importowany przez moduł, test zaplanowanego modułu; nie wolno złamać obietnicy (`API_MISSING`, `API_KIND`, `API_SIGNATURE` niezgodna z wywołującymi, `IMPORT_OUTSIDE_SPEC`, `TEST_OUTSIDE_SPEC`, `IMPORT_CYCLE`, `FILE_OUTSIDE_PLAN` dla pliku, którego nikt nie importuje). Wskaźniki pisarza → członkowie N (`spec_gate._record_citations`).
- **Wszystko liczone z H:** cel zadania (`routing._resolve_target_node` → (wierzchołek, plik)), zakres weryfikacji (`verification.step._task_scope`: pliki + `files` + `tests_of`), winny (`tested_module`, `last_writer`), `done_when` (`tested_by`), kontekst agenta (`context._context_for`: koder/tester — σ swojego worka i używanych modułów, `tested_by`, `experiment`, `previous_attempts`; pisarz — `chapter`, `planned_chapters`, `may_cite`), cel naprawy pochodnego artefaktu (`routing._repa

Decisions of the thesis author (answers to questions before planning; follow them):
- Jakiego typu model LLM ma być wykorzystywany w systemie? -> Oba — architektura abstrakcyjna z konfiguracją
- Jakiego typu zadanie ma być demonstracyjnym przypadkiem użytecznym (end-to-end demo w eksperymencie)? -> Generowanie i ewolucja prostego projektu (CLI / biblioteka) z kodem, testami i dokumentacją
- Jaki język ma być użyty w pracy dyplomowej? -> Polski
- Jakie są kryteria sukcesu / ewaluacji systemu w eksperymencie dyplomowym? -> ale ty masz wyniki i wszystko, bo to jest folder adk/benchmarks
- Jakiego formatu ma być generowana dokumentacja / treść pracy (obok kodu)? -> to jest generowane automatycznie, nie przejrzałeś kodu
- Jakie biblioteki / frameworki Python są już używane w istniejącym kodzie i powinny być kontynuowane? -> wszystko jest już podane w pliku requirements.txt
- W eksperymencie dyplomowym — jaki baseline porównawczy jest już przygotowany w `adk/benchmarks/` i jaki jest główny cel porównania? -> Istniejące benchmarki ADK (np. taski z `tasks.py`) już definiują baseline (np. pipeline bez harness engineering) — praca porównuje pełny system vs. uproszczone warianty (ablation study)
- Które aspekty pracy mają być najmocniej podkreślone w rozdziale teoretycznym / przeglądzie literatury? -> po pierwsze struktura grafowa (hipergraf), potem samoewolucja a na koniec prompt eng
- Jakiego typu weryfikacja wyników ma być opisana i zaimplementowana w ramach pracy dyplomowej? -> Testy jednostkowe + metryki jakości tekstu (np. zgodność ze specyfikacją, spójność kod-dokumentacja, ocena LLM)
- Jakiego typu ilustracje ma generować system i w jakim formacie? -> Diagramy (Mermaid/PlantUML) + wykresy (matplotlib) + ilustracje AI-generowane (DALL-E/Stable Diffusion)
- Czy system ma obsługiwać tryb interaktywny (człowiek w pętli — zatwierdzanie/korekta na każdym etapie), czy wyłącznie autonomiczne wykonanie end-to-end z opcjonalnym wstrzymaniem po błędzie? -> Oba trypy: interaktywny (krok po kroku) i autonomiczny (pełny przebieg z punktem kontrolnym)
- Jakie benchmarki z `adk/benchmarks/tasks.py` mają być użyte w eksperymencie porównawczym (pełny system vs. ablacje)? -> Wyłącznie istniejące taski z tasks.py (bez dodawania nowych)
- Czy w pracy ma zostać zaimplementowana jakaś nowa funkcjonalność (a jeśli tak, to przede wszystkim jaka), czy praca ma się skupić na poprawieniu istniejącego kodu (testy, quality, dokumentacja) oraz opisaniu i zewaluowaniu tego, co już jest? -> Wyłącznie opis i ewaluacja istniejącego systemu, bez zmian w kodzie
- Jakie wymagania formalne narzucił promotor (np. minimalna liczba stron, struktura rozdziałów, wymagane elementy jak analiza ryzyka, harmonogram prac, kosztorys, albo konkretny szablon)? -> Brak szczególnych wymagań — standardowy układ: wstęp, przegląd literatury, analiza wymagań, projekt, implementacja, testy/ewaluacja, wnioski
- W rozdziale ewaluacyjnym — jakie wyniki z istniejących benchmarków (z `adk/benchmarks/`) mają być zaprezentowane? Wybierz metryki i aspekty, które chcesz widzieć w pracy: -> Jakość generowanego tekstu (ocena LLM, metryki zgodności); Jakość generowanego kodu (przechodzalność testów, pokrycie)
- Czy praca ma zawierać ablacje (opis wariantów uproszczonych systemu do porównania z pełnym pipeline'em, np. bez hipergrafu, bez samoewolucji, bez harness engineering), czy wyłącznie opis i ewaluacja pełnego systemu? -> Tylko opis ablacji (bez uruchamiania — na podstawie istniejących logów/danych z benchmarków)
- Czy istnieją już zapisane wyniki benchmarków (logi, agent_trace.jsonl, llm_interactions, results.csv) które mają posłużyć jako dane do rozdziału ewaluacyjnego, czy wyniki mają być wygenerowane w ramach pracy? -> Istnieją — wyniki z dotychczasowych przebiegów benchmarków (z adk/logs/ lub workspace/benchmarks/)
- Czy w pracy ma powstać własny komponent/prototype nowej funkcjonalności (nawet minimalny), czy praca jest wyłącznie analityczno-opisowa (reverse engineering istniejącego systemu + ewaluacja)? -> Wyłącznie analityczno-opisowa — brak nowego kodu (tylko istniejący system + analiza + ewaluacja)