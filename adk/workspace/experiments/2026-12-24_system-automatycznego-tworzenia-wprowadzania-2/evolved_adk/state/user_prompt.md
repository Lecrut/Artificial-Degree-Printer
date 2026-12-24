System automatycznego tworzenia i wprowadzania zmian do projektów, prac dyplomowych oraz artykułów naukowych z dziedziny informatyki

Celem pracy jest opracowanie systemu automatyzującego tworzenie i modyfikowanie projektów informatycznych, obejmujących część praktyczną, kod źródłowy, dokumentację oraz treść pracy dyplomowej lub artykułu naukowego, z wykorzystaniem współczesnych modeli sztucznej inteligencji (lokalnych lub chmurowych). System będzie oparty na inżynierii promptów, inżynierii kontekstu oraz harness engineering, obejmującej zarządzanie stanem i pamięcią, dobór narzędzi, kontrolę przebiegu zadań, obsługę błędów, weryfikację wyników i rejestrowanie wykonanych operacji.
System powinien działać przy minimalnym udziale użytkownika, pozostawiając mu przede wszystkim określenie wymagań, przekazywanie uwag oraz zatwierdzanie rezultatów. Poprawność wyników powinna być sprawdzana za pomocą opracowanych mechanizmów weryfikacji (np. testy jednostkowe czy metryki).
W ramach pracy powstanie modularny, wieloetapowy pipeline łączący modele, źródła wiedzy i narzędzia wykonawcze za pomocą łańcuchów oraz grafów zadań, co umożliwi planowanie pracy, wyszukiwanie informacji, generowanie kodu i tekstu, uruchamianie testów, ocenę rezultatów oraz ponawianie wybranych etapów. System powinien reagować na uwagi (np. promotora czy recenzenta), identyfikować fragmenty wymagające zmiany, zachowywać spójność między kodem i dokumentacją oraz wprowadzać kontrolowane poprawki do treści, struktury, formatowania i części praktycznej.
Dodatkowym zadaniem systemu będzie również odpowiednie przygotowanie (wyszukiwanie lub generowanie) ilustracji, diagramów czy wykresów wraz z opisami i informacją o ich pochodzeniu. Opracowane ilustracje powinny podlegać kontroli zgodności z treścią.

Materiał autora (jego projekt jest w przestrzeni roboczej; plan buduje na nim, nie pisze go od nowa):
- struktura projektu (folder: ile plików kodu, testów, danych, notatek, innych; czym jest, z jego README albo docstringu pakietu):
  ./ .gitattributes, .gitignore, AGENTS.md, CLAUDE.md, CODEBASE_MAP.md, adk_architecture.txt, audit_repairs.md, gemini-code-1792501985121.txt, main.py, proxy_test.py, pytest.ini, ruff.toml
  .agents/ (notatki 1)
    rules/ (notatki 1)
  .cursor/ (inne 1)
    rules/ (inne 1)
  .github/ (dane 1)
    workflows/ (dane 1)
  adk/ (kod 224, testy 33, dane 264, notatki 5, inne 511): Neuro-Symbolic Harness (ADK) root package.
    agents/ (notatki 5)
    benchmarks/ (kod 9): Benchmark reference tasks and Python templates for the Neuro-Symbolic Harness.
    cache/ (inne 2)
    core/ (kod 12): Core infrastructure for the Neuro-Symbolic Harness (LLM connection, logging, and typed state contracts).
    hypergraph/ (kod 9): The project hypergraph — the single record of the project: what it must contain and what it holds (Audit VI
    logs/ (dane 1)
    mocks/ (kod 15): Offline simulation of the agents and of the literature search, kept apart from the harness.
    orchestration/ (kod 65): Parts of the Neuro-Symbolic orchestrator, one module per responsibility (see adk/orchestrator.py).
    resources/ (inne 3)
    state/ (dane 6)
    templates/ (inne 2)
    tools/ (kod 33, testy 1): Deterministic neuro-symbolic tools grouped by architectural domain (planning, building, verification, evolution).
    workspace/ (kod 79, testy 32, dane 257, inne 504)
  documentation/ (notatki 83): ADK Documentation Index (Artificial Degree Printer 2026/2027)
    scientific_papers/ (notatki 52): 📂 Baza Wiedzy Artykułów Naukowych (Scientific Papers Knowledge Base)
    technologies/ (notatki 17): 🛠️ 2026/2027 SOTA Technology Knowledge Base — ADK Stack
  ideas/ (kod 2, notatki 1, inne 5)
    adk/ (kod 2, notatki 1, inne 5): Samoewoluujący Harness w Praktyce (MVP)
  presentation/ (kod 1, notatki 1, inne 1)
  scripts/ (kod 20, dane 1, notatki 1, inne 6)
    cloud/ (dane 1, notatki 1, inne 6): Maszyna w chmurze (GCP) i viewer za logowaniem
  tests/ (testy 112, dane 6, notatki 1, inne 6): Testy
    agents/ (testy 7)
    building/ (testy 8)
    documents/ (testy 7)
    e2e/ (testy 9)
    hypergraph/ (testy 6)
    orchestration/ (testy 18)
    planning/ (testy 11)
    replanning/ (testy 8)
    replay/ (testy 1, dane 6, inne 6)
    repository/ (testy 2)
    support/ (testy 17)
    verification/ (testy 17)
  viewer/ (dane 5, notatki 1, inne 378)
    .storybook/ (inne 2)
    app/ (inne 204)
    public/ (inne 3)
    scripts/ (inne 2)
    server/ (inne 62)
    shared/ (inne 91)
    stories/ (dane 2, inne 7)
    tests/ (inne 2)
- what the author says the folders are (the nearest named folder decides):
  - results, measured already: read and compare them, never measure them again; code in them is not the project's: adk/logs/, adk/workspace/benchmarks/
  - earlier runs: old outputs, their code is not the project's: adk/workspace/experiments/
- punkty wejścia: main.py, scripts/agent_loads.py, scripts/analyze_planning_evolution.py, scripts/analyze_run.py, scripts/benchmark_ollama.py, scripts/dead_code.py, scripts/evolution_effect.py, scripts/experiment_times.py, scripts/fabrication.py, scripts/failure_levels.py, scripts/freeze_replay_case.py, scripts/probe_context.py, scripts/progress.py, scripts/prompt_load.py, scripts/redundant_tests.py, scripts/repair_paths.py, scripts/reproduce.py, scripts/resources.py, scripts/review_findings.py, scripts/scorecard.py, scripts/task_timeline.py, adk/benchmarks/intake.py, adk/mocks/code_fixtures.py, ideas/adk/main.py, adk/tools/verification/contract_check.py, ideas/adk/harness_mvp/main.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/main.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania/code/main.py, adk/workspace/experiments/2026-12-21_system-automatycznego-tworzenia-wprowadzania-2/code/main.py, adk/workspace/experiments/2026-12-21_system-automatycznego-tworzenia-wprowadzania/code/main.py, adk/workspace/experiments/2026-12-22_system-automatycznego-tworzenia-wprowadzania/code/main.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/adk/main.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/agent_loads.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/analyze_planning_evolution.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/analyze_run.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/benchmark_ollama.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/dead_code.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/evolution_effect.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/experiment_times.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/fabrication.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/failure_levels.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/freeze_replay_case.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/probe_context.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/progress.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/prompt_load.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/redundant_tests.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/repair_paths.py, adk/workspace/experiments/2026-12-20_system-automatycznego-tworzenia-wprowadzania-2/code/scripts/reproduce.py
- results the project already has (its own measurements; the thesis describes, analyses and draws these):
  - adk/logs/llm_interactions.jsonl (33 records)
  - adk/workspace/benchmarks/benchmark_summary.json (83 MB)
  - adk/workspace/benchmarks/01_rl_tictactoe/abstract.json (object; keys: pl, en, keywords_pl, keywords_en)
  - adk/workspace/benchmarks/01_rl_tictactoe/academic_blueprint.json (object; keys: thesis_title, thesis_statement, baseline_comparison, baseline_source, parameters, metrics, hypothesis, planned_chapters, entrypoint, plots, interfaces, literature_recon, research_direction, thesis_type, template_name)
  - adk/workspace/benchmarks/01_rl_tictactoe/literature.json (list of 6)
  - adk/workspace/benchmarks/02_ml_anomaly_detection/abstract.json (object; keys: pl, en, keywords_pl, keywords_en)
  - adk/workspace/benchmarks/02_ml_anomaly_detection/academic_blueprint.json (object; keys: thesis_title, thesis_statement, parameters, baseline_comparison, baseline_source, metrics, hypothesis, planned_chapters, entrypoint, plots, interfaces, literature_recon, research_direction, thesis_type, template_name)
  - adk/workspace/benchmarks/02_ml_anomaly_detection/literature.json (list of 18)
  - adk/workspace/benchmarks/02_ml_anomaly_detection/literature_review.json (object; keys: state_of_the_art, directions, direction)
  - adk/workspace/benchmarks/03_graph_pathfinding/academic_blueprint.json (object; keys: thesis_title, thesis_statement, baseline_comparison, baseline_source, parameters, metrics, hypothesis, planned_chapters, entrypoint, plots, interfaces, literature_recon, thesis_type, template_name, template_certain)
  - adk/workspace/benchmarks/04_federated_learning/abstract.json (object; keys: pl, en, keywords_pl, keywords_en)
  - adk/workspace/benchmarks/04_federated_learning/academic_blueprint.json (object; keys: thesis_title, thesis_statement, baseline_comparison, baseline_source, parameters, metrics, hypothesis, planned_chapters, entrypoint, plots, interfaces, literature_recon, research_direction, thesis_type, template_name)
  - ... and 65 more
  Do not measure again what they already show: the experiment module loads and aggregates these files into `results.csv` (the declared metrics are computed from them), and the thesis cites that table. Measure anew only what they lack, and only when the topic asks for it.
- paczki, których nie ma w środowisku (nie używaj ich, zastąp zainstalowanymi): academic_blueprint, coverage, strategies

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
- **Wszystko liczone z H:** cel zadania (`routing._resolve_target_node` → (wierzchołek, plik)), zakres weryfikacji (`verification.step._task_scope`: pliki + `files` + `tests_of`), winny (`tested_module`, `last_writer`), `done_when` (`tested_by`), kontekst agenta (`context._context_for`: koder/tester — σ swojego worka i używanych modułów, `tested_by`, `experiment`, `previous_attempts`; pisarz — `chapter`, `planned_chapters`, `may_cite`), cel naprawy pochodnego artefaktu (`routing._repair_target`), świeżość wyników (`oracles.run_fingerprint` po członkach R).
- **Etap 0: stan wiedzy i kierunek (§LIX, od 2026-12-06):** `planning/phase.py` → `tools/planning/research_recon.scout_literature` (karty z arXiv) → `planning/literature.LiteratureStageMixin._literature_stage`: `planning/background_researcher.md` (stan wiedzy: `approach`, `evaluated_on`, `reported` = id twierdzeń, `limits`; `off_topic` znika z `references.bib`; do 2 dodatkowych zapytań → `more_papers` i drugie czytanie z `previous_review`), `planning/discoverer_researcher.md` (2–3 kierunki: `gap`, `builds_on`, `proposal`, `hypothesis`, `metric`), wybór autora przez `gates._ask_author` (bez autora pierwszy kierunek). Kod sprawdza klucze i id (`reviewed`, `directions_of`). Szkic dostaje `state_of_the_art` i `research_direction`; `outline_violations(..., direction_key)` wymaga `baseline_source` = `builds_on` (`texts.outline_not_the_direction`). Zapis: `literature.json`, `literature_review.json` (`REVIEW_FILE`: stan wiedzy, kierunki, wybrany), `blueprint.research_direction`; pisarz wstępu i rozdziału literatury dostaje to przez `writer_context._review_view`. W kolejce nie ma zadań badaczy ani wierzchołków `research`.
- **Planowanie etapami (§XVI, od 2026-11-21):** `planning.stages._staged_plan` rozwija jeden plan w czterech etapach, nigdy od zera:
  1. **szkic** (`plan_outline.md`) — moduły (`file`, `purpose`, `depends_on`, `provides`), `entrypoint`, `plots`, metryki, rozdziały; sprawdzany kodem (`planning.outline.outline_violations`: ścieżki, zależności bez cykli, obietnice entrypointu i wykresów, eksperyment sięga każdego modułu poza wykresami, metryki i rozdziały przy pracy pisemnej), potem krytykiem `outline_critic_guard.md`;
  2. **interfejsy moduł po module**, zależności najpierw, entrypoint na końcu (`plan_module.md`) — autor widzi zaakceptowane interfejsy zależności (same `...` w ciałach) i odbiorców i zwraca **szkic JSON** bez pola na ciało funkcji (§XXIX D5: `planning.sketch.sketch_to_source` składa z niego interfejs; pierwszą odpowiedź pisze SML, każdą poprawkę L