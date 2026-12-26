# Neuro-Symbolic Execution Workflow & State Transitions (ADK 2026/2027)

> **Architektura:** Neuro-Symbolic Closed-Loop Harness (4 Warstwy + Hipergraf Macierzowy)  
> **Silnik:** `NeuroSymbolicOrchestrator` (`adk/orchestrator.py`)  
> **Zasada przewodnia:** Karpathy Simplicity, Surgical Changes, Dynamic Chapter Planning, Deterministic AST/CSV Grounding  

---

## 1. Architektura 4 Warstw i Przepływ Sterowania

```
  ┌────────────────────────────────────────────────────────────────────────┐
  │ WARSTWA 1: PLANOWANIE & REKONESANS (LRM - task_planner)               │
  │ • scout_literature -> background_researcher (stan wiedzy) ->           │
  │   discoverer_researcher (kierunki) -> autor wybiera kierunek           │
  │ • task_planner sam planuje rozdziały: planned_chapters (np. 4-6)       │
  │ • domain_context -> 5-zadaniowy DAG zadań badawczo-inżynierskich (T1..T5│
  └───────────────────────────────────┬────────────────────────────────────┘
                                      │  Kolejka Zadań (task_queue.json)
                                      ▼
  ┌────────────────────────────────────────────────────────────────────────┐
  │ WARSTWA 2: BUDOWANIE RESEARCH-FIRST (SLM/LRM builders)                 │
  │ • T2 (v1): seed_coder (config.py AST)                                  │
  │ • T3 (v2): seed_coder (core.py algorytm i baseline)                    │
  │ • T4 (v3): seed_tester (test_core.py + results.csv + wykresy)          │
  │ • T5 (v4): seed_writer (redakcja rozdziałów wg planned_chapters        │
  │            z kotwicami \ref_ast, \ref_csv, \ref_fig)                   │
  └───────────────────────────────────┬────────────────────────────────────┘
                                      │  Wyniki na węźle hipergrafu
                                      ▼
  ┌────────────────────────────────────────────────────────────────────────┐
  │ WARSTWA 3: WERYFIKACJA KONTRAKTU & SUPERVISION (SML)                   │
  │ • Zadanie pośrednie (is_final_gate=False):                             │
  │     - pytest + ruff, potem code_auditor (moduł po zaliczonych testach) │
  │     - kompilator wskaźników: ignoruje zależności przyszłych TODO       │
  │ • Bramka Końcowa (Gate 3 Defense, is_final_gate=True):                 │
  │     - rygorystyczny audyt wszystkich AST, CSV, mtime, TikZ, fluff      │
  │     - metryki z planu, potem PDF; recenzja + redteam_critic_guard      │
  └──────────────────────────┬──────────────────┬──────────────────────────┘
                             │ PASS             │ FAIL
                             ▼                  ▼
                   Kolejne zadanie       ┌─────────────────────────────────┐
                   lub Gate 3 Obrona     │ PĘTLA REMEDIACJI (W3->W4->W1->W2│
                                         │ • Waga EvoRoute w(v) +0.4       │
                                         │ • W4: Ewolucja / mutacja reguły │
                                         │ • W2: 2 szybkie naprawy autora  │
                                         │ • W3: Re-audyt                  │
                                         │ • dalej: failed → przeplanowanie│
                                         └─────────────────────────────────┘
```

---

## 2. Szczegółowy Opis Faz Przepływu

### Faza 1: Rekonesans Literatury i Dynamiczne Planowanie Rozdziałów (Layer 1)
- **Wyszukiwanie literatury (`scout_literature`):** prace z arXiv (najtrafniejsze i najnowsze), każda raz.
- **Etap 0 (`planning/literature.py`):** `background_researcher` mówi, jaki jest stan wiedzy (podejście, dane, twierdzenia jako numery, ograniczenia) i odsiewa prace spoza tematu, a potem czyta każdą pozostałą w całości (ustalenia i słabe punkty z cytatami, które kod odnajduje w tekście; nieprzeczytana wypada z bibliografii); `discoverer_researcher` proponuje 2–3 kierunki (luka, praca bazowa, propozycja, hipoteza, metryka); autor wybiera kierunek przez viewer, bez autora obowiązuje pierwszy. Zarys musi oprzeć metodę bazową na pracy wybranego kierunku.
- **Dynamiczne planowanie rozdziałów:** Zamiast narzucać sztywne 6 rozdziałów w kodzie Pythona, to **`task_planner` w Warstwie 1** projektuje strukturę pracy (`planned_chapters`) dopasowaną do tematu i typu pracy (np. inżynierska, magisterska, artykuł naukowy).
- **Zapis blueprintu:** Zaplanowana struktura jest utrwalana w `adk/state/academic_blueprint.json` jako `table_of_contents` dla wykonawców Warstwy 2 (`seed_writer`).
- **Kompaktowy prompt planera:** Do agenta `task_planner` trafia wyłącznie zwięzłe `domain_context` (dziedzina, metryki, baselines, sugerowane sekcje), co eliminuje przeciążenie kontekstu i gwarantuje stabilny zwrot DAG zadań `tasks: [T1..T5]`.
- **Punkty kontrolne HITL:** `GATE_1_OUTLINE_APPROVAL` (teza i struktura rozdziałów, po zarysie) oraz `GATE_2_METHODOLOGY_APPROVAL` (interfejsy modułów). Z autorem w przebiegu (`--ask-human`) uwagi autora wracają do zarysu albo do nazwanego modułu, a bramka pyta ponownie; nie zatrzymują przebiegu.
- **Eksportuj i wstrzymaj (w trakcie przebiegu, §LXIII):** przycisk na stronie live; harness kończy bieżące zadanie, daje pracę w LaTeX-u do pobrania i czeka. Autor wgrywa poprawiony LaTeX (przeciągnij i upuść) i dopisuje uwagi albo klika „Kontynuuj bez uwag”. Zmienione podrozdziały wracają do `thesis.md` jako zadania pisarza tylko na te podrozdziały; uwagi rozdziela agent `author_feedback_triage` (tekst albo przeprojektowanie modułu).

### Faza 2: Wykonanie Zadań w Porządku Research-First (Layer 2)
Każde zadanie operuje atomowo na dokładnie jednym węźle hipergrafu z `adk/state/hypergraph_matrix.json`:
1. **Literatura:** w kolejce nie ma zadań badaczy — stan wiedzy i kierunek powstają w planowaniu (etap 0), a rozdział o literaturze pisze `seed_writer` z tego materiału.
2. **Zadanie T2 (Węzeł `v1` — Konfiguracja AST):**
   - Agent: `seed_coder`.
   - Zapisuje stałe, interfejsy i hiperparametry w `config.py`.
3. **Zadanie T3 (Węzeł `v2` — Algorytm Główny):**
   - Agent: `seed_coder`.
   - Implementuje proponowaną metodę i algorytm bazowy w `core.py`.
4. **Zadanie T4 (Węzeł `v3` — Eksperymenty i Pomiary):**
   - Agent: `seed_tester`.
   - Buduje testy `test_core.py`, uruchamia badania porównawcze, zapisuje empiryczne pomiary w `results.csv` oraz generuje wektorowe wykresy w `figures/`.
5. **Zadanie T5 (Węzeł `v4` — Redakcja Pracy):**
   - Agent: `seed_writer`.
   - Redaguje zaplanowane rozdziały pracy w `thesis.md` wg `planned_chapters`, wiążąc twierdzenia twardymi kotwicami neuro-symbolicznymi:
     - `\ref_ast{plik:symbol}` — powiązanie z konkretnym węzłem AST w kodzie Pythona,
     - `\ref_csv{plik:kolumna}` — powiązanie z rzeczywistymi pomiarami w tabeli CSV,
     - `\ref_fig{ścieżka}` — powiązanie z wygenerowanym wykresem lub diagramem TikZ,
     - `\cite{klucz}` — odwołanie do pozycji w `references.bib`.

### Faza 3: Dwuetapowa Weryfikacja Hipergraficzna (Layer 3)
Weryfikacja rozróżnia etap pośredni od obrony końcowej:
- **Zadania pośrednie (`is_final_gate=False`):**
  - Wywołuje `_get_pending_future_files()`: kompilator symboliczny ignoruje błędy braku plików, które są zaplanowane w kolejnych zadaniach o statusie `TODO` (np. brak `config.py` podczas weryfikacji T1 jest oczekiwaną zależnością przyszłą).
- **Bramka Końcowa Obrony Pracy (`is_final_gate=True`):**
  - Bezwzględny audyt kompletności: zero brakujących plików, weryfikacja świeżości mtime plików CSV względem kodu Python, walidacja schematów TikZ, integralności cytowań BibTeX oraz detekcja zakazanego żargonu ("AI fluff").
  - Zarejestrowane metryki: metryka z planu, której nie zmierzono albo która nic nie mierzy, blokuje obronę.
  - `redteam_critic_guard` czyta pracę w rundzie recenzji obok `thesis_reviewer` (§LX), nie na obronie.

### Faza 4: Działaniowa Pętla Remediacji (Layer 3 -> Layer 4 -> Layer 1 -> Layer 2 -> Layer 3)
W przypadku wystąpienia błędu na zadaniu:
1. **Eskalacja trudności (EvoRoute):** Waga węzła hipergrafu $w(v)$ rośnie o $+0.4$, rejestrując zdarzenie w `evolution_history.json`.
2. **Warstwa 4 (Samoewolucja):** `evolution_architect` analizuje usterkę i decyduje o mutacji promptu agenta lub podziale roli na specjalistów.
3. **Szybkie naprawy:** autor winnego pliku dostaje dwa mikrozadania `{task_id}_FIX<k>`, każde z ponownym audytem.
4. **Przeplanowanie:** zadanie, które wciąż pada, oznacza wierzchołek jako `failed`; bierze go `task_planner` z historią błędów (§LX).

### Faza 5: Pętla Naprawcza Bramki Końcowej Gate 3 (W3 -> W1 -> W2 -> W3)
- Jeśli końcowy audyt obrony (`is_final_gate=True`) albo PDF wykaże usterki (np. brakujący symbol AST, niespójność kolumny CSV, błąd LaTeX):
  - System **nie maskuje błędów** ani nie kończy z fałszywym ostrzeżeniem.
  - Uwagi idą tymi samymi drogami co reszta przebiegu (§LX): błąd modułu → wierzchołek `failed` → przeplanowanie; uwaga o rozdziale → zadanie pisarza tego rozdziału; brakujący rozdział → jego zadanie; reszta → jedno zadanie na całą pracę.
  - Kolejka idzie dalej, a potem obrona rusza od nowa.
  - Po zaliczonej obronie i recenzji następuje zapytanie promotora w `GATE_3_DEFENSE_APPROVAL`.
  - Po czterech pokoleniach napraw albo powtórzonym audycie przebieg kończy się z jawną listą braków (`COMPLETED_WITH_GAPS`).

---

## 3. Dynamiczny Routing Modeli (EvoRoute)

| Warstwa | Agenci / Zadanie | Domyślny Model Tier | Typ Modelu Ollama / API |
|---|---|---|---|
| **Warstwa 1** | `task_planner`, `background_researcher`, `discoverer_researcher` | **LRM** (Large Reasoning) | np. `qwen3-coder:latest` / Frontier |
| **Warstwa 2** | `seed_coder`, `seed_tester`, `seed_writer` | **Dynamiczny wg węzła** | $w(v) < 1.5 \to$ SML, $w(v) \ge 1.5 \to$ LRM |
| **Warstwa 3** | `code_auditor` (LRM), `redteam_critic_guard` (SML) | Determinizm Pythona + modele | pytest + ruff + kompilator wskaźników |
| **Warstwa 4** | `evolution_architect`, `prompt_consolidator` | **LRM** | Meta-ewolucja reguł i agentów |
