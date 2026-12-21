System automatycznego tworzenia i wprowadzania zmian do projektów, prac dyplomowych oraz artykułów naukowych z dziedziny informatyki

Celem pracy jest opracowanie systemu automatyzującego tworzenie i modyfikowanie projektów
informatycznych, obejmujących część praktyczną, kod źródłowy, dokumentację oraz treść pracy dyplomowej
lub artykułu naukowego, z wykorzystaniem współczesnych modeli sztucznej inteligencji (lokalnych lub
chmurowych). System będzie oparty na inżynierii promptów, inżynierii kontekstu oraz harness engineering,
obejmującej zarządzanie stanem i pamięcią, dobór narzędzi, kontrolę przebiegu zadań, obsługę błędów,
weryfikację wyników i rejestrowanie wykonanych operacji.
System powinien działać przy minimalnym udziale użytkownika, pozostawiając mu przede wszystkim
określenie wymagań, przekazywanie uwag oraz zatwierdzanie rezultatów. Poprawność wyników powinna być
sprawdzana za pomocą opracowanych mechanizmów weryfikacji (np. testy jednostkowe czy metryki).
W ramach pracy powstanie modularny, wieloetapowy pipeline łączący modele, źródła wiedzy i narzędzia
wykonawcze za pomocą łańcuchów oraz grafów zadań, co umożliwi planowanie pracy, wyszukiwanie
informacji, generowanie kodu i tekstu, uruchamianie testów, ocenę rezultatów oraz ponawianie wybranych
etapów. System powinien reagować na uwagi (np. promotora czy recenzenta), identyfikować fragmenty
wymagające zmiany, zachowywać spójność między kodem i dokumentacją oraz wprowadzać kontrolowane
poprawki do treści, struktury, formatowania i części praktycznej.
Dodatkowym zadaniem systemu będzie również odpowiednie przygotowanie (wyszukiwanie lub generowanie)
ilustracji, diagramów czy wykresów wraz z opisami i informacją o ich pochodzeniu. Opracowane ilustracje
powinny podlegać kontroli zgodności z treścią.

Materiał autora (jego projekt jest w przestrzeni roboczej; plan buduje na nim, nie pisze go od nowa):
- kod: adk/__init__.py, adk/benchmarks/__init__.py, adk/benchmarks/experiment.py, adk/benchmarks/inputs.py, adk/benchmarks/intake.py, adk/benchmarks/intake_folders.py, adk/benchmarks/llm_logging.py, adk/benchmarks/resume.py, adk/benchmarks/runner.py, adk/benchmarks/tasks.py, adk/core/__init__.py, adk/core/connection.py, adk/core/console.py, adk/core/human.py, adk/core/language.py, adk/core/llm.py, adk/core/llm_trace.py, adk/core/logger.py, adk/core/models.py, adk/core/queue_edits.py, adk/core/workspace_files.py, adk/hypergraph/__init__.py, adk/hypergraph/build.py, adk/hypergraph/existing.py, adk/hypergraph/factors.py, adk/hypergraph/model.py, adk/hypergraph/observe.py, adk/hypergraph/oracles.py, adk/hypergraph/schedule.py, adk/hypergraph/validate.py, adk/main.py, adk/mocks/__init__.py, adk/mocks/agents.py, adk/mocks/code_fixtures.py, adk/mocks/level_rows.py, adk/mocks/mistakes.py, adk/mocks/named_numbers.py, adk/mocks/paper_catalogs.py, adk/mocks/recorded.py, adk/mocks/recorded_anomaly.py, adk/mocks/recorded_pathfinding.py, adk/mocks/recorded_tictactoe.py, adk/mocks/replay.py, adk/mocks/scenarios.py, adk/mocks/staged.py, adk/orchestration/__init__.py, adk/orchestration/agent_texts.py, adk/orchestration/building/__init__.py, adk/orchestration/building/builder.py, adk/orchestration/building/context.py, adk/orchestration/building/document_write.py, adk/orchestration/building/experiment_design.py, adk/orchestration/building/import_hints.py, adk/orchestration/building/interface_view.py, adk/orchestration/building/plan_facts.py, adk/orchestration/building/spec_gate.py, adk/orchestration/building/write_gate.py, adk/orchestration/building/writer_context.py, adk/orchestration/common.py, adk/orchestration/evolution/__init__.py, adk/orchestration/evolution/agent_load.py, adk/orchestration/evolution/critic_evolution.py, adk/orchestration/evolution/evolution.py, adk/orchestration/planning/__init__.py, adk/orchestration/planning/author_files.py, adk/orchestration/planning/change.py, adk/orchestration/planning/existing_code.py, adk/orchestration/planning/interfaces.py, adk/orchestration/planning/literature.py, adk/orchestration/planning/outline.py, adk/orchestration/planning/phase.py, adk/orchestration/planning/sketch.py, adk/orchestration/planning/spec.py, adk/orchestration/planning/stages.py, adk/orchestration/planning/task_templates.py, adk/orchestration/planning/tasks.py, adk/orchestration/recovery/__init__.py, adk/orchestration/recovery/generations.py, adk/orchestration/recovery/implementation_audit.py, adk/orchestration/recovery/redesign.py, adk/orchestration/recovery/redesign_rules.py, adk/orchestration/recovery/repair.py, adk/orchestration/recovery/replan.py, adk/orchestration/recovery/stuck.py, adk/orchestration/run/__init__.py, adk/orchestration/run/author_changes.py, adk/orchestration/run/author_edits.py, adk/orchestration/run/author_import.py, adk/orchestration/run/author_requests.py, adk/orchestration/run/gate_summary.py, adk/orchestration/run/gates.py, adk/orchestration/run/pause.py, adk/orchestration/run/resume.py, adk/orchestration/run/routing.py, adk/orchestration/run/schedule.py, adk/orchestration/run/send_back_scope.py, adk/orchestration/run/snapshots.py, adk/orchestration/verification/__init__.py, adk/orchestration/verification/attribution.py, adk/orchestration/verification/code_audit.py, adk/orchestration/verification/document_audit.py, adk/orchestration/verification/factual_audit.py, adk/orchestration/verification/failure_kinds.py, adk/orchestration/verification/findings.py, adk/orchestration/verification/review_filter.py, adk/orchestration/verification/step.py, adk/orchestration/verification/thesis_checks.py, adk/orchestration/verification/thesis_review.py, adk/orchestration/verification/verdict.py, adk/orchestrator.py, adk/tools/__init__.py, adk/tools/building/__init__.py, adk/tools/building/ast_editor.py, adk/tools/building/author_thesis.py, adk/tools/building/doc_editor.py, adk/tools/building/experiment_runner.py, adk/tools/building/literature_engine.py, adk/tools/building/output_bundle.py, adk/tools/building/paragraphs.py, adk/tools/building/pdf_rescue.py, adk/tools/building/template_manager.py, adk/tools/building/text_autofix.py, adk/tools/building/thesis_layout.py, adk/tools/building/thesis_publisher.py, adk/tools/evolution/__init__.py, adk/tools/evolution/agent_creator.py, adk/tools/evolution/agent_mutator.py, adk/tools/evolution/agent_splitter.py, adk/tools/evolution/sandbox_verifier.py, adk/tools/planning/__init__.py, adk/tools/planning/complexity_router.py, adk/tools/planning/research_recon.py, adk/tools/verification/__init__.py, adk/tools/verification/contract_check.py, adk/tools/verification/document_chars.py, adk/tools/verification/findings.py, adk/tools/verification/hypothesis.py, adk/tools/verification/language_check.py, adk/tools/verification/literal_numbers.py, adk/tools/verification/missing_inputs.py, adk/tools/verification/ref_compiler.py, adk/tools/verification/results_format.py, adk/tools/verification/type_check.py, adk/workspace/config.py, adk/workspace/core.py, ideas/adk/harness_mvp/main.py, ideas/adk/main.py, main.py, presentation/make_gif.py, scripts/agent_loads.py, scripts/analyze_planning_evolution.py, scripts/analyze_run.py, scripts/benchmark_ollama.py, scripts/dead_code.py, scripts/evolution_effect.py, scripts/experiment_times.py, scripts/fabrication.py, scripts/failure_levels.py, scripts/freeze_replay_case.py, scripts/probe_context.py, scripts/progress.py, scripts/prompt_load.py, scripts/redundant_tests.py, scripts/repair_paths.py, scripts/reproduce.py, scripts/review_findings.py, scripts/scorecard.py, scripts/task_timeline.py
- testy: adk/tools/verification/test_runner.py, adk/workspace/test_core.py, proxy_test.py, tests/agents/test_agent_creation_splitting_and_mutation.py, tests/agents/test_agent_load_and_narrow_split.py, tests/agents/test_architect_asks_the_author.py, tests/agents/test_builder_prompt_consistency.py, tests/agents/test_learned_rules_gate.py, tests/agents/test_planner_learning_from_critics.py, tests/agents/test_prompt_consistency.py, tests/building/test_ast_and_document_editing.py, tests/building/test_builder_answers.py, tests/building/test_module_written_by_function.py, tests/building/test_numbered_paragraphs.py, tests/building/test_smoke_run.py, tests/building/test_symbol_edits.py, tests/building/test_what_a_builder_is_shown.py, tests/building/test_write_gate.py, tests/conftest.py, tests/documents/test_chapters_written_by_section.py, tests/documents/test_pdf_rescue.py, tests/documents/test_revision_by_section.py, tests/documents/test_text_autofix.py, tests/documents/test_thesis_end_of_run.py, tests/documents/test_thesis_templates_and_publishing.py, tests/documents/test_thesis_writing_material.py, tests/e2e/test_story_a_clean_run.py, tests/e2e/test_story_a_failed_module_is_redesigned.py, tests/e2e/test_story_a_recorded_run.py, tests/e2e/test_story_a_run_with_repairs.py, tests/e2e/test_story_benchmark_tasks_in_isolation.py, tests/e2e/test_story_resume_from_a_snapshot.py, tests/e2e/test_story_the_author_edits_the_queue.py, tests/e2e/test_story_the_pdf_never_compiles.py, tests/e2e/test_story_the_thesis_is_reviewed.py, tests/hypergraph/test_existing_code_in_h.py, tests/hypergraph/test_figures_in_h.py, tests/hypergraph/test_hypergraph_structure.py, tests/hypergraph/test_readiness_and_staleness.py, tests/hypergraph/test_specification_and_amendments.py, tests/hypergraph/test_stale_conclusions.py, tests/orchestration/test_author_at_the_gates.py, tests/orchestration/test_author_changes.py, tests/orchestration/test_author_files_audit.py, tests/orchestration/test_author_learning.py, tests/orchestration/test_author_requests.py, tests/orchestration/test_author_thesis.py, tests/orchestration/test_benchmark_tasks_and_telemetry.py, tests/orchestration/test_cabbage_provider.py, tests/orchestration/test_console_survives.py, tests/orchestration/test_experiments_with_the_author.py, tests/orchestration/test_intake_folders.py, tests/orchestration/test_model_tier_routing.py, tests/orchestration/test_own_project_intake.py, tests/orchestration/test_pause_and_author_import.py, tests/orchestration/test_resume_keeps_the_topic.py, tests/orchestration/test_state_files_and_target_nodes.py, tests/planning/test_experiment_design.py, tests/planning/test_literature_stage.py, tests/planning/test_module_sketch.py, tests/planning/test_no_executable_examples.py, tests/planning/test_plan_critics_and_frozen_modules.py, tests/planning/test_plan_validation.py, tests/planning/test_planner_inputs_and_recon.py, tests/planning/test_planning_in_stages.py, tests/planning/test_plans_on_existing_code.py, tests/planning/test_thesis_chapters_and_blueprint.py, tests/planning/test_thesis_length_facts.py, tests/replanning/test_failure_arbiter.py, tests/replanning/test_queue_rebuild_and_gaps.py, tests/replanning/test_redesign.py, tests/replanning/test_replan_of_failed_vertices.py, tests/replanning/test_resume.py, tests/replanning/test_rollback_after_redesign.py, tests/replanning/test_stuck_repair.py, tests/replanning/test_test_review_before_module_repair.py, tests/replay/test_replayed_answers.py, tests/repository/test_environment_and_dependencies.py, tests/repository/test_repository_hygiene.py, tests/support/adk_sandbox.py, tests/support/author_review_02.py, tests/support/config_module_source.py, tests/support/failed_vertex_project.py, tests/support/game_project.py, tests/support/orchestrator_sandbox.py, tests/support/phased_orchestrator.py, tests/support/planned_projects.py, tests/support/queue_state.py, tests/support/results_pointer_workspace.py, tests/support/resume_sandbox.py, tests/support/run_loop_fixtures.py, tests/support/sample_research_project.py, tests/support/skeleton_agent.py, tests/support/staged_planning.py, tests/support/tictactoe_interface.py, tests/support/workspace_files.py, tests/verification/test_code_auditor.py, tests/verification/test_contract_checks.py, tests/verification/test_culprit_attribution.py, tests/verification/test_document_control_characters.py, tests/verification/test_false_verified_guards.py, tests/verification/test_findings_and_failure_categories.py, tests/verification/test_found_by_the_recorded_run.py, tests/verification/test_hypothesis_status.py, tests/verification/test_language_check.py, tests/verification/test_language_findings_filter.py, tests/verification/test_missing_inputs_hint.py, tests/verification/test_results_with_settings.py, tests/verification/test_running_tests_and_the_experiment.py, tests/verification/test_symbolic_pointers_and_citations.py, tests/verification/test_verification_scope_and_defense.py, tests/verification/test_whole_thesis_text_problems.py
- dane: .github/workflows/deploy-viewer.yml, adk/state/agent_registry.json, adk/state/evolution_history.json, adk/state/failure_ledger.json, adk/state/hitl_flag.json, adk/state/task_queue.json, adk/state/validation_report.json, adk/workspace/results.csv, scripts/cloud/gateway/package.json, tests/replay/cases/coder_ast_edit_named_after_module/call.json, tests/replay/cases/coder_config_saved/call.json, tests/replay/cases/coder_self_hid_the_real_error/call.json, tests/replay/cases/coder_uses_undefined_constant/call.json, tests/replay/cases/coder_writes_self_the_plan_forgot/call.json, tests/replay/cases/writer_tikz_newline_escape/call.json, viewer/firebase.json, viewer/package.json, viewer/stories/fixtures/hypergraph.json, viewer/stories/fixtures/timeline.json, viewer/tsconfig.json
- własna, niedokończona praca autora (w thesis.md; ma 6 rozdz.): kontynuuj ją i uzupełnij braki, nie pisz od nowa
- punkty wejścia: adk/benchmarks/intake.py, adk/main.py, adk/mocks/code_fixtures.py, ideas/adk/harness_mvp/main.py, ideas/adk/main.py, main.py, scripts/agent_loads.py, scripts/analyze_planning_evolution.py, scripts/analyze_run.py, scripts/benchmark_ollama.py, scripts/dead_code.py, scripts/evolution_effect.py, scripts/experiment_times.py, scripts/fabrication.py, scripts/failure_levels.py, scripts/freeze_replay_case.py, scripts/probe_context.py, scripts/progress.py, scripts/prompt_load.py, scripts/redundant_tests.py, scripts/repair_paths.py, scripts/reproduce.py, scripts/review_findings.py, scripts/scorecard.py, scripts/task_timeline.py
- results the project already has (its own measurements; the thesis describes, analyses and draws these):
  - adk/workspace/results.csv (2 rows; columns: method,episodes,win_rate,draw_rate,loss_rate)
  Do not measure again what they already show: the experiment module loads and aggregates these files into `results.csv` (the declared metrics are computed from them), and the thesis cites that table. Measure anew only what they lack, and only when the topic asks for it.
- paczki, których nie ma w środowisku (nie używaj ich, zastąp zainstalowanymi): coverage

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

The thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):
- Każda sekcja pracy musi wnosić konkretną, merytoryczną treść opisową — praca nie może być pusta ani wypełniaczowa. Unikaj ogólnikowych, pozbawionych substance zdań; każdy akapit musi przekazywać weryfikowalną informację.

The thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):
- Cała dysertacja pisana jest wyłącznie po polsku — żadnych tytułów rozdziałów, sekcji ani fragmentów tekstu po angielsku.
- W tekście dysertacji nie mogą pojawiać się żadne znaki nie należące do alfabetu łacińskiego (w szczególności chińskie, japońskie, koreańskie).
- Hipergraf i samoewolucja (self-evolution) są fundamentalnymi pojęciami projektu — muszą być konsekwentnie i wyraźnie obecne we wszystkich rozdziałach dysertacji, od wstępu po podsumowanie.
- Dysertacja musi być dostarczona jako wygenerowany plik PDF.

The thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):
- Każy rozdział pracy musi zawierać odwołania do istniejących projektów i porównanie z nimi — nie wolno pisać o Propozycji w próżni.
- Nie kontynuować pętli naprawczych, gdy te same błędy powtarzają się — przy martwym punkcie przepisać moduł od nowa lub zaplanować redesign natychmiast.

The thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):
- Nie opisywać skryptów uruchomieniowych benchmarków jako część implementacji ani protokołu — wyniki są już w workspace, wystarczy je opisać i analizować.
- Każde pojęcie z rozdziału metodologicznego (w szczególności graf vs hipergraf) musi mieć rozpisane odwołanie do literatury i wyraźne porównanie.
- Unikać zapętlania się systemu — opis powinien być liniowy: co jest w workspace, jak to analizować, jakie są wyniki.