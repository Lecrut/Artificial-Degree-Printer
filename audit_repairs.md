# Audyty i Plany Napraw ADK — dziennik

Dokument narastający. Każdy audyt dopisywany jest jako nowa, datowana sekcja; starszych wpisów nie nadpisujemy — służą do sprawdzenia, czy ustalenia zostały wdrożone i czy nowa awaria jest faktycznie nowa, czy to nawrót.

| data | wpis | zakres | stan ustaleń |
|---|---|---|---|
| 2026-11-08 | **Audyt I** | benchmarki 01 i 02: fiksacja na monolicie `core.py`, struktura pętli faili, ziarnistość zadań, crash XeTeX | wchłonięty przez późniejsze audyty (stan 2026-11-15: szybka pętla składniowa §5.4 = R7 zrobione; rotacja logów §6.4 — otwarte, §V #22) |
| 2026-11-11 | **Audyt II + plan napraw** | post-mortem 01 (3 h zegara, jeden błąd F841), dług techniczny `orchestrator.py`, błędy warstwy 4 (ewolucja) | **zrobione** (§II.11); P11 „naprawiane narzędziem” odwrócone decyzją D3 (2026-11-15, §VI.8) |
| 2026-11-11 | **Realizacja planu → §II.11** | wdrożenie fal 0–5 na `main`, bez commitów | zrobione z odstępstwami opisanymi w §II.11; 106/106 testów, ruff czysty |
| 2026-11-11 | **Uwaga recenzenta → §II.2.3, P1, P8** | niezmiennik: każdy plik musi mieć węzeł i przyporządkowaną hiperkrawędź | przyjęta; ujawniła, że `hypergraph_sync` wyklucza 100% workspace'u sandboxa — P1 przepisane, dodane P8 i Q5 |
| 2026-11-12 | **Audyt III** | post-mortem drugiego przebiegu 01 po §II.12–II.13: crash na `TimeoutExpired`, dryf API między modułami, weryfikacja całego workspace'u, błędne przypisanie winy w W4 | stan 2026-11-15: R1–R5, R7 zrobione, R6 jako logowanie (Q12 rozstrzygnięte danymi, §VI.5), R10 częściowo; **otwarte R8, R9, R11, R12, R13** (§V etap 3) |
| 2026-11-12 | **Plan falami → §III.9, fala 1 → §III.10** | szkielet modułów jako kluczowe zadanie, kontrakt API między zadaniami, timeouty, edycje symboli, krótszy raport, testy w kontekście naprawy | fala 1 wdrożona i zmierzona (§IV.3); fala 2 wdrożona jako etapy 0–2 §V; fala 3 (prompty od nowa, właściciel pliku) — otwarta |
| 2026-11-13 | **Audyt IV** | trzeci przebieg 01 (po fali 1), w trakcie: harness generuje fałszywe porażki i odrzuca poprawne odpowiedzi, weryfikacja całego workspace'u, 52% czasu LLM na ścieżce porażki | stan 2026-11-15: S1–S7 zrobione (§V realizacja); S8 częściowo (deduplikacja, ruff zwięzły — zrobione; rotacja logów, UTF-8 w logu — otwarte) |
| 2026-11-14 | **Audyt IV → §IV.5–IV.6** | stan końcowy przebiegu (1/20 DONE, 3 pliki trwale nieparsowalne), ranking napraw, dyskusja: ewolucja, drabinka weryfikacji L0–L2, budżet kontekstu z hipergrafu | ranking przyjęty do dyskusji; kierunek: hipergraf wyznacza kontekst, zakres weryfikacji i odpowiedzialność |
| 2026-11-14 | **Korekta §IV.6.3 + ranking §IV.7** | ewolucja zostaje w trakcie przebiegu (wymóg); projekt A–E dla uniwersalnych reguł; ranking napraw z naciskiem na skrócenie przebiegu | obowiązujący ranking: §IV.7 |
| 2026-11-14 | **§IV.8 dobór modelu i przeładowania, §IV.9 fale równoległe** | 83% czasu LLM na LRM; 102 przełączenia modelu = przeładowania (~16 min); projekt równoległych fal | `OLLAMA_NUM_PARALLEL=1` wdrożone; „jeden model dla obu tierów” **odrzucone** (sprzeczne z celem: mały model główny, duży pomocniczy) — cofnięte w `.env` przez użytkownika; router tieru zrobiony (§V #11); współrezydencja W1 gotowa w kodzie, nieustawiona (`HARNESS_OLLAMA_LRM_NUM_GPU`); fale — otwarte |
| 2026-11-14 | **Zbiorcza lista otwartych pozycji → §V** | wszystko, co z Audytów I–IV pozostaje do zrobienia, w etapach 0–4 według pilności i wpływu | etapy 0–2 wdrożone poza #10 (pomiar małego modelu) i częścią #14 (kształty odpowiedzi per rola); etapy 3–4 otwarte |
| 2026-11-14 | **Audyt V — przebieg benchmarków 01–03 po etapach 0–2 → §VI** | pierwszy pomiar nowego kodu: 01 i 02 zakończone z listą braków, 03 urwane; 77 napraw po asercjach wysłanych do testera (błąd wprowadzony w etapie 1) | wszystkie 12 pozycji §VI.6 i decyzje D1–D3 wdrożone (§VI.8, 156/156); otwarte: przyczyna urwania 03 (diagnostyka `LLM_CALL_START` + limit zegarowy dodane) |
| 2026-11-15 | **Przyczyny u podstaw → §VI.12** | przebieg 01 po §VI.11a (4 przebudowy, koniec z brakami): szkielet bez API z planu i z błędnymi ciałami, tester bez sygnatur testowanego modułu (`exports` z krawędzi importów), prompty testera/planera, pętla napraw (U1–U10) | U1–U6, U8–U10 wdrożone (§VI.12a, 178/178), U7 otwarte; teksty dla modelu po angielsku w `agent_texts.py`, rdzeń ≤ 400 linii; bez pomiaru na żywo |
| 2026-11-16 | **Audyt VI — przebieg 01 i 02, błąd u podstaw hipergrafu → §VII** | 01 i 02 kończą się 4 przebudowami bez `results.csv`: punkt wejścia zablokowany po porażce `SKELETON` (blokada po pliku), plan zamrażany bez wykonania, `ast_editor` po cichu dopisuje i nadpisuje, kontrakt podąża za kodem, naprawy bez pamięci (X1–X6); diagnoza: nigdzie nie ma zapisanej intencji — hipergraf, kontrakt i `exports` są wyprowadzane z bieżących plików; pierwotne H=(V,E,Φ) zdegenerowało, bo worki nie miały σ, były za grube i bez porządku (L1–L3) | **projekt D4** (σ, worki I/R/N/S, porządek, H vs H_obs, harmonogram ze stanu) **wdrożony: A0–A10 (§VII.13, 215/215)**, bez przebiegu na żywo; ścieżka bez `interfaces` (mocki) zostaje po staremu; dalsze przyczyny T1–T3 (brak specyfikacji zachowania, harness jako maszyna napraw, brak werdyktów w logach) w §VII.10; **lista poprawek A0–A11 z priorytetami i nakładem: §VII.11**; obecna implementacja hipergrafu do przepisania (H1–H8, §VII.4a); **pełna specyfikacja hipergrafu — rdzeń harnessu: §VII.12** |
| 2026-11-18 | **Audyt VII — pierwszy przebieg na żywo po D4 (01, 02 z 2026-11-17) → §VIII** | 01: `COMPLETED_WITH_GAPS` po 4 przebudowach — plan przeszedł walidację, ale był niewykonalny: doctesty planera niespełnialne (51/89 werdyktów FAIL, Y1), punkt wejścia `config.py` nie używa modułów planu (83× `DATA_FAILED`, Y2), krytyk planu nie widzi `interfaces`, a jego odrzucenie jest zamieniane na PASS (Y3); 02: `CRASHED` — `stub_source` usuwa `self.x = …` z `__init__`, bramka σ odrzuca stuby harnessu | **B1–B3, B5, B6 wdrożone 2026-11-18 (§IX.9, 215/215)**, bez przebiegu na żywo; otwarte B4, B7, B8 |
| 2026-11-18 | **Audyt VIII — nieużywane i przestarzałe elementy → §IX** | martwych funkcji prawie brak; dług to kod poprzednich iteracji wykonywany obok D4: stara `hypergraph_matrix.json` nadal nadaje id, cel, kontekst i zakres weryfikacji (15 modułów); rozdziały mapowane regexem i reguła „6 rozdziałów” sprzeczna z planem; przełączniki demo mocków na żywo (wymuszony `AGENT_CREATED` w 02, atrapa wykresu); trzy kopie przebiegu (piaskownica → `benchmarks/<slug>` → lustro w korzeniu, publikacja uruchamia eksperyment drugi raz); mocki 26% kodu, importowane przez publikator | **C2, C3 wdrożone; C1, C4, C5, C6 częściowo (§IX.9)**; lustro `benchmarks/` usunięte; otwarte: rdzeń C1 (id `n*`, zakres, `last_writer` ze starej macierzy), reszta C4, C7, C8 |
| 2026-11-18 | **Jeden hipergraf + kontrolowana zmiana planu → §X** | stara macierz i jej narzędzia usunięte; H jedynym zapisem struktury (cel, zakres, winny, kontekst agenta liczone z H); zasada „obietnic nie wolno złamać, rozszerzać wolno” z rejestrowaniem rozszerzeń w H; R obejmuje wszystkie moduły eksperymentu; cytowania jako członkowie N; ocena interfejsu przez planera po powtórzonym błędzie σ (B4) | **wdrożone (211/211)**, bez przebiegu na żywo; otwarte: odcisk dla każdego worka, rodzaj `config`, C4, B7, B8, C7, C8 |
| 2026-11-19 | **Audyt IX — benchmarki 19.11: plan odrzucany, naprawy bez skutku → §XII** | 02 i 03 `PLAN_REJECTED` (krytyk co rundę znajduje nowe blokady — skutki własnych lokalnych poprawek), 01: 0 skutecznych napraw (zły test obwinia kod, sprzeczny komunikat dla pisarza, odrzucenia formatu), crash na `TimeoutExpired` w ewolucji | P1–P3 (komunikacja krytyk ↔ planista) zatwierdzone; R1–R4 (naprawy, crash) — diagnoza, do decyzji |
| 2026-11-19 | **Audyt X — wymuszona architektura i sprzeczne instrukcje → §XIII** | harness narzuca `results.csv`, `plot_results.py`, moduł config, 6 rozdziałów; zaszyte profile benchmarków w `research_recon`; 9 sprzeczności prompt↔prompt i prompt↔kod (krytyk blokuje to, co harness dopisuje sam; „change only that” vs „Change together”; dwa formaty łatki `tasks`) | P1 (prompty) — w realizacji; P2–P4 do decyzji |
| 2026-11-19 | **Szanse planu i napraw — krytyczna ocena → §XIV** | krytyk dalej blokuje zgadywaniem wyników doctestów (sprawdzanych potem przez harness); naprawy kręcą się na złym teście (R1) i powtarzają identyczny błąd | Q1 (kategoria `doctest` = ostrzeżenie), Q2 (winny = niezweryfikowany z pary test/moduł), Q3 (stop przy identycznym błędzie) — w realizacji |
| 2026-11-21 | **Audyt XI — benchmarki 20.11: 3/4 `PLAN_REJECTED`, 02 bez końca → §XV** | planista ślepy (brak `available_packages`, brak kodu workspace w 03); fałszywe blokady (`g(n)` jako nazwa API, „entrypoint musi się nazywać `run_experiment`/`main`”); komunikat doctestu bez symbolu; partial fallback rozdziela zależne zmiany; błąd `plots.py` naprawiany w entrypoincie; ewolucja na kategorii `generic`; AMEND pod literówkę testera; publisher/metryki pomijają `src/`; stuby nadpisują istniejące pliki | prompty = karty tematu od promotora, kod startowy 03 oczyszczony (§XV.4, §XV.6); **U1–U10 wdrożone + torch/gymnasium/statsmodels/sympy (§XV.7)**; sprzeczności kod↔prompt↔zadanie K1–K7 usunięte, kontrakt `results.csv` egzekwowany kodem, mocki na kontrakcie (§XV.8); podziały `thesis_publisher`/`common`/`plan_spec` (§XV.9); 21.11: CRASHED/odrzucenia przez błędy harnessu (§XV.11); 21.11 po południu **3/3 plany przeszły**, budowa: zmyślone cytowania psujące kolejne sekcje, brakujące importy, nienazwane stuby, porównanie liczb w doctestach, fałszywe `TEST_OUTSIDE_SPEC` (§XV.12); otwarte: K8, E5, błędne liczby w doctestach planu |
| 2026-11-21 | **Planowanie etapami (decyzja użytkownika) → §XVI** | planowanie jednym wywołaniem: 13–31 min LRM na plan, krytyk co rundę przesuwa poprzeczkę, łatka jednego wielkiego planu psuje inne części, planista ręcznie pisze zadania (źródło fałszywych blokad) | szkic → interfejsy moduł po module (każdy etap z własnym krytykiem) → zadania wyprowadzane kodem → fuzja z krytykiem głównym; uwaga otwiera ponownie tylko wskazaną część; budżety i jedna eskalacja; stara pętla łatek usunięta; mocki, testy i viewer na etapach |
| 2026-11-22 | **Audyt XII — pierwsze przebiegi na żywo po §XVI (01, 02 z 21.11; 03) → §XVII** | 01 i 02 `COMPLETED_WITH_GAPS`: planowanie 42–57% czasu (krytycy na drobiazgach), 21–23/30 porażek `02` to niemożliwe doctesty z planu (`<RSADetector object>`, błędy arytmetyczne LLM), pętla `DOCTEST_DISCARDS_RETURN` vs `check_behaviour`, błąd atrybucji `Incomplete thesis` → `figures.py` w `_defend` (`01`) | diagnoza potwierdzona w kodzie i logach; plan napraw §XVII.3 **otwarty** |
| 2026-11-22 | **Ewolucja po krytyku planowania → §XVIII** | blokada krytyka planu liczy się jako porażka autora planu; reguły do promptów `plan_outline`/`plan_module` | wdrożone (§XVIII); przebiegi 22.11 → §XVII.5 |
| 2026-11-22 | **Doctesty wyłączone (decyzja użytkownika) → §XIX** | plan nie niesie przykładów wykonywalnych (`>>>`); zachowanie opisują docstringi słowami | wdrożone |
| 2026-11-22 | **Diagnoza benchmarków 22.11 (01, 02, 03) → §XX** | `REPLAN_EXHAUSTED`: historia błędów ucinana do 500 zn. (pasek pytesta zjadał asercje), dossier bez kodu sąsiada, `module_drops_existing` bez sygnatur | wdrożone (`_essence`, `counterpart_files`, `uncovered`); otwarte (a)–(c) w §XX |
| 2026-11-23 | **Audyt XIII — benchmarki 22.11 v2 (01, 02) → §XXI** | fałszywy `verified` (test bez asercji, funkcja bez `return`), przeplanowanie bez kodu zależności, test czekający na moduł, który pada przez ten test | wdrożone (guardy `TEST_NO_ASSERTIONS`/`FUNCTION_NEVER_RETURNS`, `force_ready`, `dependencies`, cofnięcie `verified → stale`, przegląd testu); niepotwierdzone na żywo |
| 2026-11-23 | **Przyczyny porażek 01 i 02 i plan U1–U5 → §XXII** | planista nie zmienia struktury plików (kod ją zamraża), wina z najgłębszej ramki, zmiana σ bez przeglądu testów, typ zwracany niesprawdzany | wdrożone U1+U3 (wspólny `TEST_REVIEW`), U2 etap 1 (`SPEC_AMEND_SKIPPED`), U4a, U5; **wstrzymane** U4b i U2 etap 2 |
| 2026-11-23 | **Nowy 01: jedna reguła sąsiedztwa i interfejs w kontekście agentów → §XXIII** | błąd na granicy dwóch plików z winnym sąsiadem (`trainer.py` → `agent_qlearn.py`, test innego modułu); tester i koder nie widzieli typów i docstringów interfejsu | wdrożone (`dependents`, przegląd testów innych modułów, „called from”, `interface` w kontekście); niepotwierdzone na żywo |
| 2026-11-24 | **Audyt XIV — przebieg 01 (`COMPLETED_WITH_GAPS`): błąd prozy niszczy dane, PDF `\\`, rzymskie rozdziały → §XXIV** | kod przeszedł (`T1`–`T11`), po czym `remediation_planner` dla `\ref_csv` bez `:value` skierował naprawę na `experiment.py` (`info['turn']` vs `current_player` → `DATA_FAILED`), co zablokowało `thesis.md`; niezależnie: `\\pi` z JSON-a wywala XeTeX, `factual_audit.py` nie widzi `Rozdział I/VI` | **wdrożone** (§XXIV, 343/343); w przebiegu 24.11 v2 naprawiło PDF i wskaźniki w `01`, ale ujawniło, że zmiana limitu trafiła w `recovery.py`, którego faza budowy nie używa |
| 2026-11-24 | **Wznawianie ze stanu i migawek → §XXV** | wznawianie przebiegu z `_evolved_adk_state`, folderu wyników, commita lub migawki `.zip` po każdym zadaniu (`--resume-from`, przycisk w viewerze) | **wdrożone** (§XXV, 348/348 + viewer) |
| 2026-11-24 | **Audyt XV — przebieg 24.11 v2 (`01`, `02`): kolizje martwego kodu, gilotyna `reopened`, wspólny proces `plots`, zatrucie rozdziałów → §XXVI** | 01 i 02 `COMPLETED_WITH_GAPS`: limit zmieniony w `recovery.py` (poza ścieżką budowy) zamiast w `fragment_replan.py`; `reopened` zmniejsza `verified` i natychmiast odpala stop (`01` o 1 linię od końca); `Q3`+`O7` obcina naprawy `.py` do 1 próby; crash `figures.py` kasuje sukces `experiment.py`/`results.csv`; `pending_files` przepuszcza `<file>:<method>` w `#ch1` i obwinia `#ch3`; `_known_citations_only` przepuszcza `\cite{}` przed `.bib`, a gołe `\mathbf` kładzie XeTeX | diagnoza potwierdzona w kodzie i logach + inwentaryzacja martwego kodu (`recovery.py`, `repair.py`, `plan_healing.py`); trzon napraw wdrożony w §XXVII |
| 2026-11-24 | **Przegląd czasu i pełny pakiet napraw po 24.11 v2 → §XXVII** | 01: 26 z 45 min to planowanie (krytyk fuzji FAIL ×3 → `ACCEPTED_OVER_CRITIC`), w `R2_2` brak `self.current_player = next_player` w `environment.py` + błędna sekwencja remisu `[0..8]` w `test_environment.py`; 02: 15 min na 4 timeouty `experiment.py` bez stosu wywołań + zatrucie `#ch1` placeholderem `<file>:<method>`, śmieciowe `\cite{}` i gołe `\mathbf` | **wdrożone 7 poprawek** (stos `faulthandler` przy timeoucie, przegląd `failed` testu, bez skrótu `Q3` dla wierzchołków `H`, postęp = „kiedykolwiek zweryfikowane” i 3 rundy, ścisły filtr `pending_files`, czyszczenie `\cite{}` także bez `.bib`, guard na gołe makra matematyczne poza `$...$`); niepotwierdzone na żywo |
| 2026-11-25 | **Audyt XVI — przebieg 25.11 (`01`, `02`, commit `4278406`): końcówka i przeplanowanie nie zmieniają przyczyny porażki; sprzątanie martwego kodu → §XXVIII** | 01 i 02 `COMPLETED_WITH_GAPS` (`PRZEPLANOWANIE BEZ POSTEPU`): przeplanowanie zmienia interfejs tego samego pliku w kolejnych rundach, choć błąd jest w uruchomieniu; rozdziały bez wyników padają na `\ref_csv`; rozdziały wynikowe stoją przez cały przebieg; Gate 3 w 01 trwa 18 min, a jego jedyna naprawa testu jest odrzucana przez `TEST_INVALID_ON_STUBS` | diagnoza z logów; **wdrożone tylko usunięcie `plan_healing.py` i drobnego martwego kodu**; naprawy P6–P10 do zrobienia (kolejność w §XXVIII.4); **przeplanowanie jest z konstrukcji lokalne, bez kroku w tył (P11, §XXVIII.5)**; propozycje: drabina zakresu i raport słowny o stanie projektu z prawem przebudowy kolejki (§XXVIII.6, do decyzji); zakładka „Przepływ” w viewerze (§XXVIII.7); **projekt przeprojektowania na audycie implementacji (`implementation_audit.json` + `implementation_auditor` + `plan_outline` w trybie rewizji), **wdrożone, bez przebiegu na żywo (§XXVIII.8, §XXVIII.9)** |
| 2026-11-25 | **Audyt XVII — `plan_module` piszący pełne implementacje i monopol LRM (79%–100% czasu) → §XXIX** | `plan_module` zwraca pełny kod funkcji w `"source"` (kasowany potem na dysku do stubów, ale wyciekający do `dependencies`, `seed_tester` i `spec_from_stub`); LRM zjada 79% czasu w 01 i 02 (sztywne `LRM` w całym planowaniu i `redteam_critic_guard`, nieodwracalny licznik `Vertex.failures` nabijany nawet udanym `BUILDING_RETRY`, brak rozróżnienia napraw mechanicznych) | **decyzje D5–D6 zatwierdzone; plan wdrożenia rozpisany w §XXIX.4 (do realizacji)** |
| 2026-11-25 | **Audyt XVIII — przebieg 25.11 (`01`, `02`) po „better replanning”: konstrukcyjne wady przeprojektowania, atrybucja błędnego testu, odrzucenia `ast_editor` i zatrucie planu w `02` → §XXX** | 01 (63,7 min, 77% LRM): `REDESIGN_FALLBACK` 4/4 (wadliwy szablon JSON w `plan_outline.md`, halucynacje `implementation_auditor` 4B + ucięte błędy, przedwczesny start po fali 0; wdrożone `settled_decisions` psuje `keep`), 6 rund na `q_learning_agent.py` przez `ValueError` w ramce testu, 15× `BUILDER_ANSWER_REJECTED`; 02 (10,8 min, 92% LRM): `PLAN_REJECTED` (krytyk każe klasę wbrew `provides`, `AGENT_MUTATED` utrwala nakaz klas w `plan_module.md`, ślepa eskalacja bez uwagi krytyka) | **wdrożone: P2 (`VERDICT.findings`) oraz częściowe P1 (`settled_decisions` — wymaga korekty dla `keep`); plan napraw P1–P9 w §XXX.3** |
| 2026-11-26 | **Audyt XIX — przebieg 01 z 25.11 wieczorem (125 min, po §XXX): błąd testu naprawiany przez kodera, projektant bez pamięci rund, krytycy w przeprojektowaniu, stare testy po przeprojektowaniu → §XXXI** | zadania `D1_1`, `R4_1`, `D2_1` padają na `tests/test_game.py -- IMPORT_OUTSIDE_SPEC` mimo dwóch przeprojektowań; naprawy testu idą do `seed_coder` i są odrzucane (6×); projektant w rundzie 1 wybiera napisy, w rundzie 2 tablice numpy; przeprojektowanie nr 2 (21 min) kończy się `REDESIGN_FALLBACK` po drugim cyklu krytyków; 62% czasu LLM to planowanie | **P1, P2, P5 wdrożone z testami (P3 i P4 świadomie nie, §XXXI), bez przebiegu na żywo** |
| 2026-11-26 | **Audyt XX — przebieg 01 z 26.11 rano (33 min, `COMPLETED_WITH_GAPS`): porzucone zadanie po winie testu, znak sterujący w rozdziale → §XXXII** | `R2_1` (eksperyment) padło z winą `tests/test_environment.py`, test naprawiono (`R2_2`), a `experiment.py` został `impl` bez zadania; w `thesis.md` backspace z `$ar{r}$` w JSON-ie zatrzymał PDF (`invalid character`), trzy generacje `Q*_PDF` bez zmiany | **P1, P2 wdrożone z testami (§XXXII), bez przebiegu na żywo** |
| 2026-11-26 | **Decyzja XXI — tylko duży model (`HARNESS_FORCE_TIER`, domyślnie `LRM`); limit rozmiaru pliku wdrożony i wycofany → §XXXIII** | `experiment.py` = 47% kodu projektu, przeplanowania zawsze w nim kończą; użytkownik: najpierw domknąć harness na dużym modelu, plik nie może mieć połowy kodu | **duży model wdrożony z testami; limit rozmiaru wycofany, zastąpiony modularnością zarysu (§XXXIV)** |
| 2026-11-26 | **Decyzja XXII — modularność zarysu zamiast limitu: krytyk i autor szukają układu warstwowego, bez twardego limitu → §XXXIV** | graf 01 to gwiazda: `experiment.py` zależy od 4 modułów, które nigdzie się nie spotykają, więc całe łączenie ląduje w nim (240 z 509 linii); limit „4 połączeń” by go nie zmienił | **wdrożone z testami: `structure_facts`, uwaga krytyka zarysu (jednorazowa), wskazówka w `plan_outline.md`; bez przebiegu na żywo** |
| 2026-11-26 | **Przegląd XXIII — co jest naprawione po przebiegu 01 z 26.11 i miękkie wytyczne dla testera (tablice numpy, importy) i autora modułu (zwykłe typy) → §XXXV** | tester 4B: `assert array == value` → `ValueError` (×4), `NameError: gym`; interfejs naśladujący `gym.Box`; brak nowszego przebiegu, więc §XXXII–§XXXIV niesprawdzone | **wdrożone: prompty `seed_tester.md`, `plan_module.md` + 2 testy; zakleszczenie `config`↔`figures` nadal otwarte** |
| 2026-11-27 | **Przegląd XXIV — przebieg 01 z 26.11 wieczorem: poprawny test obwiniany 7 rund, rozdział z odwołaniem do zniknętego symbolu niewidoczny dla naprawy, brak podpowiedzi `typing` → §XXXVI** | `environment.py` nie ustawiał `_terminated`, a `verified` znaczyło tylko „kompiluje się”; 9 napraw tezy bez rozdziału 3; F821 `Dict`/`List`/`Any` ×3 | **wdrożone: `_suspect_test` symetrycznie, odwołanie w ustaleniu `ref_compiler`, `TYPING_NAMES` + 3 testy; reszta obserwacji bez zmian** |
| 2026-11-27 | **Audyt XXV — pogłębiona analiza przerwanego przebiegu 01 z 26.11 wieczorem (piaskownica): sabotaż redesignu nr 2, pętla `experiment`↔`evaluator`, porwanie napraw `D1_10`, wojna promptów Gymnasium, luki w §XXXVI.2 i ciała w `task_planner` → §XXXVII** | redesign nr 2 mieli przez 23 min działające `verified` moduły (`implementation_audit` pokazuje stare błędy, `redesign_rules` puszcza puste `change`, `earlier_rounds` zachęca do kopiowania Rundy 1); ping-pong `R3_1`↔`R4_1` + przedwczesny `results.csv=verified`; `D1_10` traci 3/3 napraw na `trainer.py` i `failed` test; krytycy + `plan_evolution` mutują `plan_module.md` pod Gymnasium wbrew §XXXV.2; dziura w `_document_context` i brak `stale` rozdziałów po redesignie; pełne ciała i łamanie `TEST_OUTSIDE_SPEC` z `task_planner` | **wdrożone 2026-11-27 (§XXXIX.1, wszystkie 7 punktów; bez przebiegu na żywo)** |
| 2026-11-27 | **Audyt XXVI — przegląd promptów i payloadów wszystkich 14 agentów na danych z żywego przebiegu + skan bezsprzecznego martwego kodu i jawnych sprzeczności (`P6` / `§XXXVIII.6`) → §XXXVIII** | `task_planner` 89k zn. (>40k duplikatów i historii `state.tasks`); `evolution_architect` 2×13,2k tego samego tekstu i brak wglądu w mutowany prompt; przechodnie `dependencies` w `plan_module` (pułapka `USES_UNDECLARED`); pisarze dostają same klucze BibTeX (145 zn., zero tytułów/abstraktów) i brak `thesis_statement`, za to pakiety Pythona i zakazane `may_cite`; `seed_coder` traci własny `interface` po nadpisaniu stuba; 9 z 14 agentów poza `test_prompt_consistency.py`; martwy kod i sprzeczności (`document_chars.py` poza `BUILTIN_VERIFICATION_MODULES`, `print_summary.py`, `TaskItem`, `use_docker`, `csv_content`/`plot_script`/`bibtex_entries`, W4, `remediation_planner.md`, `_reset_volatile_state`) | **wdrożone 2026-11-27 P1–P6 w całości (§XXXIX.2, §XXXIX.4); bez przebiegu na żywo** |
| 2026-11-28 | **Audyt XXVII — benchmarki 27.11 (01, 02, 03; LRM) → §XL** | 02 prawdziwy sukces; 03 fałszywy `COMPLETED`: `run_experiment` bez obliczeń i zapisu, `DATA_PRODUCED` i `results.csv = verified` bez pliku, rozdział wyników zmyślony; 01 `COMPLETED_WITH_GAPS` po 5 przeplanowaniach i 2 przeprojektowaniach (atrybucja do `unittest/mock.py` i do importera zamiast sąsiada za planem, nieczytelne `DATA_FAILED`) | **wdrożone z testami: brak `results.csv` po udanym uruchomieniu = `DATA_FAILED` (§XL.2), trzy poprawki atrybucji i logu (§XL.3); `adk/orchestration/` w 6 podfolderach, martwy kod usunięty (§XL.5); bez przebiegu na żywo** |
| 2026-11-28 | **Jakość tekstu pracy → §XLI** | 02: 2800 słów, 0 tabel, wnioski sprzeczne z wynikami; pisarz nie widzi wartości, kodu (tylko nazwy), literatury (tylko tytuły); planista planuje bez literatury; skład PDF: nagłówki, streszczenie, `[klucz]`, liczby | **wdrożone z testami: D, ewolucja, B1–B4, A, C (§XLI.4–§XLI.10); bez przebiegu na żywo; E zależy od przebiegu** |
| 2026-11-28 | **Benchmarki 02 i 03 po §XLI → §XLII** | oba z brakami; zakaz magicznych liczb dusił wykresy (41 odrzuceń), wklejony LaTeX przewrócił PDF, źle skierowana naprawa, ślepa naprawa PDF, testy przepuściły metodę ze zerami, strażnik zer tylko przy entrypoincie, czerwony zespół ignorowany, parafrazy reguł | **wdrożone z testami 8 napraw (§XLII.4) + rozdział z wynikami wraca przy zmianie wniosku (§XLII.5); bez przebiegu na żywo** |
| 2026-11-30 | **Benchmarki 01–03 z 29.11 → §XLIII** | 01 i 02 „przeplanowanie bez postępu”, 03 urwane; docstring planu nazywał niezadeklarowane stałe, stary kod po przeprojektowaniu liczony jako `impl`, pusty `results.csv` zweryfikowany, zera czytane z odrzuconego pliku | **wdrożone z testami 4 naprawy (§XLIII.2) + 4 z listy otwartych (§XLIII.4); bez przebiegu na żywo** |
| 2026-11-30 | **Mocki z nagranego przebiegu → §XLIV** | scenariusz 03 odpowiada projektem i 27 błędami agentów z 27.–29.11; każdy błąd ma dowód złapania w e2e; mock znalazł 11 błędów harnessu | **wdrożone z testami (539/539, ruff czysty, viewer 42/42)** |
| 2026-11-30 | **Nagrane 01 i 02, naprawa rozdziału → §XLV** | otwarte z §XLIV.3: naprawa rozdziału jako zadanie rozdziału; nagrane projekty 01 i 02 (02 z przeprojektowaniem i REDESIGN_RESET); mock znalazł 4 kolejne błędy harnessu | **wdrożone z testami (594/594, ruff czysty, viewer 42/42)** |
| 2026-11-30 | **Audyt XXVIII — przebieg 01–03 na `cabbage` (`qwen3.8:27b`), błędy harnessu vs prompty → §XLVI** | 01 i 03 `PLAN_REJECTED` przez brak cudzysłowów `str` w `sketch.py`; 02 przeszło kod i Gate 3 w 19. min, po czym przez 79 min niszczyło się w recenzji (`TYPED_PROJECT_NUMBER` na `^2` i `F1 = 2*P*R/(P+R)` w `$...$`, `REDESIGN` kodu od błędu rozdziału, ślepy `_document_context` na `#chN`, recenzent uciekający do Gemini i odrzucający rok 2026) | **wdrożone przed audytem: `call_cabbage` NDJSON, `sketch.py` dla `str`, provider w `thesis_reviewer` (598/598); plan H1–H4 + P1–P4 otwarty (§XLVI.5)** |
| 2026-12-01 | **Audyt XXIX — przebieg 01–04 z 30.11 wieczorem (`cabbage`, `qwen3.8:27b`, commit `91a0066`) → §XLVII** | kod dochodzi do końca w 4/4 (pytest PASS, `results.csv`, wykresy); 01 `COMPLETED`, 02–04 padają na końcówce: lokalizator błędu PDF nie działa w trakcie przebiegu → naprawy PDF ślepe, jedna nadpisała całą pracę 03; TikZ bez `positioning` w szablonie PŁ; `\mu` poza `$`; `results.comparisons` 351 tys. zn. → przekroczone okno 64k; ostrzeżenia Gate 3 zamieniane w zadania dla pisarza; przeładowane ładunki audytorów i pisarza | **diagnoza H1–H15, P1–P7, Q1–Q8 (§XLVII.5); wdrożone bezsprzeczne: H1, H2, H4, H6 (część), H7, H8, H11, H12, H13, P1, Q1, Q2, Q4, Q6–Q8 (§XLVII.6, 610/610); podział plików i mocki: §XLVIII (614/614); podział agentów po rolach, bramka reguł, strażnik `adk/agents`: §XLIX (617/617); schemat metody: §L (618/618); H10 przez hipergraf: §LI (620/620); wyniki z `setting` (H9): §LII (624/624)** |
| 2026-12-01 | **Audyt XXX — przebieg 01–03 z 1.12 (`cabbage`, `qwen3.8:27b`, commit `d1ed402`) → §LIII** | 3/3 `COMPLETED_WITH_GAPS`, PDF 01 i 02; 01: przeprojektowanie zgubiło przeciwnika (eksperyment `keep`), naprawy metryki zdegenerowanej kierowane do `figures.py`; 02: porównanie 0 ± 0 jako „ensemble > zscore”, kontrola zer pomijała wyniki bez `n_runs`, rozdziały `stale` opublikowane po zatrzymaniu; 03: fałszywy `TYPED_PROJECT_NUMBER` („8-connected” = `SEEDS`), tytuły spoza planu jako nowe rozdziały (15 rozdziałów, `\section{\subsection{…}}`), ostrzeżenie TeX zgłaszane jako błąd | **wdrożone: S1–S10 + 7 nowych nagranych błędów w mockach (§LIII.2–4, 638/638); otwarte: §LIII.5** |
| 2026-12-02 | **Człowiek w pętli i własna praca z viewera → §LIV** | prośba użytkownika: wklejony temat pracy, agent sam decyduje, czy dopytać (pytania z opcjami), bramki promotora przez viewer, checkbox „pytaj użytkownika” w panelu uruchamiania, zakładka Pytania na żywo | **wdrożone: kanał `core/human.py`, agent `topic_interviewer`, `--experiment`/`--ask-human`, viewer (§LIV.2, 643/643); otwarte: §LIV.3** |
| 2026-12-03 | **Praca za krótka: puste strony i rozdział pisany podrozdziałami → §LV** | zgłoszenie użytkownika: ~4 tys. słów na 23–39 stronach, połowa pustych | **wdrożone: `openany` i jedna pusta strona, `sections` w planie, writer po podrozdziale; otwarte: §LV.4** |
| 2026-12-04 | **Audyt wznowionego przebiegu 02 z 4.12 (`COMPLETED_WITH_GAPS`) → §LVI** | ucięta naprawa rozdziału zapisana jako jeden podrozdział, błąd całego dokumentu obciąża każdy rozdział, budżet zjadany przez recenzję, pusta pula literatury po wznowieniu, recenzja bez zbieżności | **wdrożone W1–W8 (W8 w wersji okrojonej), mocki 4.12; otwarte: §LVI.8** |
| 2026-12-04 | **Audyt XXXI — przebieg 01–03 z 4.12 (`cabbage`, `qwen3.8:27b`, commit `e0a2f65`) → §LVII** | 03 `PASS` (13 przeplanowań); 01 `COMPLETED_WITH_GAPS` (10 luk): plan zapisał metody klasy bez `self`, bramka `API_SIGNATURE` egzekwowała zepsuty plan (15× odrzucony poprawny kod), `SPEC_KEPT` odwrócił winę; 02 `COMPLETED_WITH_GAPS` (1 luka): `\n` z JSON-a w węzłach TikZ, naprawy `*_PDF` z werdyktem PASS bez kompilacji | **wdrożone 2026-12-05 (§LVII.9): G1–G4, E1, E4, F1, F2, F3 (krok 1), F5, F6, F8, F9, dług techniczny z §LVII.7; F4 i F7 do sprawdzenia; mocki z nagrań (§LVII.8)** |
| 2026-12-06 | **Audyt XXXII — przebieg 01–04 z 5.12 (`cabbage`, `qwen3.8:27b`, pierwszy po §LVII.9) → §LVIII** | 4/4 `COMPLETED_WITH_GAPS`; 02 zatrzymane przez fałszywe `MAGIC_NUMBER` (`d[2]`); 01: plan z `epsilon` jako atrybutem i metodą; 04: FedAvg dodaje pełne wagi jak różnice (strata 11.4, wariancja 1e-30), recenzent to widzi, ale nie ma drogi do kodu; F6 nierozstrzygnięte przez nazwy metod | **wdrożone 2026-12-06 (§LVIII.5): H1, H2, H4, podrozdziały jako wierzchołki H; H3 odłożone** |
| 2026-12-06 | **Przegląd XXXIII — treść promptów agentów → §LIX** | badacze nie szukają (robi to kod) i dublują pisarza; `code_auditor` sprawdza to, co kod, a semantycznych błędów nikt nie łapie przed recenzją; `symbolic_auditor`, `remediation_planner`, `sota_researcher` martwe lub przestarzałe; czerwony zespół sprzeczny z recenzentem; HITL architekta nie dociera do viewera | **wdrożone (§LIX.3)** |
| 2026-12-06 | **Przegląd XXXIV — drogi naprawy → §LX** | pięć dróg naprawy (szybka, przeplanowanie, zadania recenzji, cykl naprawy, kolejka z audytu); dwie ostatnie zgadują cel z tekstu uwag: obrona 01 z 5.12 naprawiała cały `thesis.md` jednym wywołaniem (`ANSWER_CUT_OFF`), `Q1_PDF` w 04 celował w całą pracę przy błędzie w rozdziale 2 | **wdrożone (§LX.3)** |
| 2026-12-08 | **Audyt XXXV — przebieg 8.12 → §LXI** | 01: zły test (plansza „remisu” już wygrana), znaleziska pytesta bez wartości `assert`; 02: zakleszczenie audytora kodu z `IMPORT_OUTSIDE_SPEC`; 03: błąd TikZ wskazany przy złej linii | wartości `assert` w znaleziskach wdrożone (§LXI.2); 02 i 03 otwarte (§LXI.3) |
| 2026-12-10 | **Audyt XXXVI — przebieg 9.12 (01, 02) i przegląd użycia hipergrafu → §LXVI** | 01: zakleszczenie `test_fits_code` (ustalenie o teście do kodera, test czeka na moduł), otwarte ustalenia audytora przeżywają zmianę planu; 02: pisarz obwiniany o nieaktualny `results.csv`; przegląd: interfejs w blueprincie i σ w H rozjechane, kolejka zadań obok H, rozdział zadania z opisu, powody `stale` tylko w pamięci | poprawki 1–3 (§LXVI.2) i H1–H4 wdrożone, H5 zmienione (§LXVI.5); rejestr recenzenta i akta przeplanowania bez całej pracy (§LXVI.6); mocki nowego przepływu, audyt testu z modułem (§LXVI.7); rozdziały po kodzie, filtr odesłań (§LXVI.8); otwarte: pomiar `VERTEX_WITHOUT_TASK`, długi prompt kodera |
| 2026-12-10 | **Audyt XXXVII — przebieg 10.12 (01–04, `qwen4:35b`) → §LXVII** | wszystkie trzy `PRZEPLANOWANIE BEZ POSTEPU`: porażki, których nikt nie może naprawić (sprzeczny plan 01 przepuszczony przez krytyka modułu jako `blocking: false`, zły test obciąża kodera, niejednoznaczny kształt wyniku); fałszywe `TYPED_PROJECT_NUMBER`/`LITERATURE_NUMBER`; `may_cite` z każdym wierszem CSV; 04: `UnicodeEncodeError` w `_run_tool`; `CONTEXT_OVERFLOW` na cabbage to fałszywy alarm (pomiar); ewolucja: 1 z 14 reguł trzyma, uczy się złej winy, `HARNESS_BUG_REPORTED` bez odbiorcy, w historii żaden nowy agent nie okazał się pomocny (§LXVII.8) | **otwarte — do dyskusji o sposobach naprawy** |
---

# Audyt I — 2026-11-08: Logi benchmarkowe 01 i 02, fiksacja na monolicie "core.py", struktura pętli błędów i ziarnistość zadań

**Data audytu:** 2026-11-08  
**Środowisko:** ADK (Artificial-Degree-Printer) / Ollama (`qwen3.6:35b` jako LRM i SML)  
**Analizowane artefakty i logi:**
- `adk/workspace/benchmarks/01_rl_tictactoe/logs/llm_interactions.jsonl` oraz `llm_interactions.md` (68 kroków)
- `adk/workspace/benchmarks/01_rl_tictactoe/logs/experiment.log`
- `adk/workspace/benchmarks/01_rl_tictactoe/logs/tectonic.log` (932 linie)
- `adk/workspace/benchmarks/02_ml_anomaly_detection/logs/llm_interactions.jsonl` oraz `llm_interactions.md` (74 kroki)
- `adk/workspace/benchmarks/02_ml_anomaly_detection/logs/experiment.log`
- `adk/workspace/benchmarks/02_ml_anomaly_detection/logs/tectonic.log`
- `adk/workspace/benchmarks/02_ml_anomaly_detection/evolved_adk/state/` (`hitl_flag.json`, `factual_audit.json`, `task_queue.json`, `failure_ledger.json`)
- `adk/logs/harness_process.log` (705 MB)
- `adk/logs/agent_trace.jsonl` (524 MB)
- Kod źródłowy: `adk/orchestrator.py`, `adk/tools/building/experiment_runner.py`, `adk/tools/verification/test_runner.py`, `adk/tools/evolution/agent_mutator.py`, `adk/state/hypergraph_matrix.json`, `adk/agents/planning/task_planner.md`, `adk/agents/planning/remediation_planner.md`, `adk/agents/building/seed_coder.md`, `adk/agents/building/seed_tester.md`, `adk/agents/building/seed_writer.md`.

---

## 1. Podsumowanie Wykonawcze (Dlaczego to się majestatycznie wywala?)

Zadania benchmarkowe **01 (`01_rl_tictactoe`)** oraz **02 (`02_ml_anomaly_detection`)** nie dotarły do pomyślnego końca z powiązanych architektonicznie przyczyn obejmujących: błędy parsowania, fiksację na pojedynczym pliku, **wadliwą strukturę i limity pętli faili (retry loops)**, **zbyt dużą ziarnistość zadań (brak podzadań T1.1, T1.2...)**, a także **zaburzenia kolejności planowania i awarie silnika kompilacji LaTeX (XeTeX)**:

1. **Zadanie 01 wywaliło się na twardym `SyntaxError`, błędzie w wykresach i krytycznym crashu XeTeX w Tectonic:**
   - **Bug parsowania/materializacji JSON:** W kroku 67 agent `seed_coder` zwrócił kod źródłowy z dosłownymi znakami `\n` wewnątrz JSON-a (ciąg znaków `\` + `n` na pojedynczej linii o długości 9372 znaków). Metoda `_materialize_workspace_artifact` zapisała ten ciąg bez un-escape'owania bezpośrednio do `core.py`. Rezultat: `SyntaxError: unexpected character after line continuation character` w linii 1 pliku `core.py`.
   - **Brak `results.csv`:** Ze względu na SyntaxError w `core.py` i błąd w `plot_results.py`, funkcja `train_and_evaluate()` nigdy nie przeszła. Plik `results.csv` w ogóle nie powstał.
   - **Crash silnika XeTeX w Tectonic:** W tekście pracy dyplomowej model umieścił łamanie linii `\\` bezpośrednio przed nawiasem cytowania (`\\[watkins1992qlearning]`). Dla silnika TeX sekwencja `\\[...` to opcjonalny odstęp pionowy (np. `\\[10pt]`). Silnik próbował sparsować słowo `watkins` jako liczbę z jednostką długości i wywalił się z błędem unrecoverable: `! Missing number, treated as zero. <to be read again> w`. W efekcie **`thesis.pdf` w ogóle nie został wygenerowany**.

2. **Zadanie 02 wpadło w permanentny Deadlock Remediacyjny i zatrzymało się w bramce `GATE_QUEUE_REBUILD_EXHAUSTED` (HITL_PAUSED):**
   - **Zaburzona kolejność planowania (Out-of-Order Planning):** Planer zaplanował napisanie testów `test_core.py` w kroku T4, **zanim jeszcze powstał plik `core.py`** (planowany na T5)! Weryfikator natychmiast odpalił pytesta, co rzuciło `ModuleNotFoundError: No module named 'core'`.
   - **Paniczny hack testera:** Tester próbował to obejść dodając `sys.path.insert(0, ...)` przed importami, co wprowadziło naruszenie `ruff E402 Module level import not at top of file`. Dodatkowo zdublował definicję `generate_comparison_plot` (`ruff F811`).
   - **Krytyczny błąd routingu w orkiestratorze (`_tasks_from_audit`):**  
     Gdy weryfikator zgłosił błędy `E402` i `F811` z `test_core.py`, orkiestrator **na sztywno przypisał winę do węzła `v2` (`core.py`) i agenta `seed_coder`**!
   - Przez kolejne 50 kroków (kroki 20–74) system zmuszał `seed_coder` do nieustannego poprawiania `core.py`. Plik `test_core.py` (węzeł `v5`) **nigdy nie został skierowany do naprawy**!

3. **Główna patologia pętli faili: Zagłodzenie kolejki (Pipeline Starvation) i Gilotyna Sygnatur:**
   - W kolejce naprawczej orkiestrator tworzył zadania `[Q_CODE, Q_TESTS]`. Zadanie `Q_CODE` miało naprawiać kod, a `Q_TESTS` testy.
   - Jednak weryfikacja odpala się **natychmiast po `Q_CODE`**. Ponieważ `Q_TESTS` jeszcze nie ruszyło, `test_core.py` był zepsuty, więc `Q_CODE` natychmiast oblewało weryfikację 3 razy.
   - Po 3 próbach orkiestrator **przerywał całą kolejkę (`break`)**. W efekcie zadanie `Q_TESTS` **NIGDY NIE ZOSTAŁO WYKONANE** (w logach 02 odnotowano dokładnie 0 wywołań `Q_TESTS`!).
   - Następnie warunek `signature == last_signature` gasił proces już przy pierwszej przebudowie (`generation == 1`), krzycząc: *"AUDYT PLIKOW SIE NIE ZMIENIL. KOLEJNA PRZEBUDOWA KOLEJKI NIC NIE DA"*.

4. **Problem Zbyt Dużych Zadań (Monolithic Tasks vs Micro-Steps):**
   - Planer operuje wyłącznie na płaskiej liście zadań `T1..TN`.
   - Pojedyncze zadanie kodowania (np. T4) wymaga wygenerowania całego algorytmu, pętli uczenia, ewaluacji i serializacji CSV w jednym kroku (ponad 300 linii kodu).
   - Generowanie tak dużych bloków kodu w pojedynczej odpowiedzi JSON przekracza możliwości stabilnej generacji modeli 35B (powodując ucięcia, błędy składni `\n` i rozjazdy sygnatur).
   - Brak hierarchicznego podziału (`T1 -> T1.1, T1.2, T1.3`) uniemożliwia cząstkową, atomową weryfikację i zmusza orkiestrator do podejścia *"wszystko albo nic"*.

5. **Fiksacja na monolicie `core.py` uniemożliwiająca stosowanie frameworków:**
   - Całe ADK zakłada, że świat to 5 plików: `config.py`, `core.py`, `results.csv`, `thesis.md`, `test_core.py`.
   - Runner eksperymentu twardo szuka `core.train_and_evaluate`.
   - To wyklucza modularność wymaganą przez frameworki (PyTorch, Gymnasium, Scikit-learn Pipelines, HuggingFace), które dzielą kod na modele, datasety, pętle treningowe i konfiguratory, a także wymagają inicjalizacji środowiska przed importem modułów (co natychmiast rozbija się o linter `ruff E402`).

---

## 2. Szczegółowy Audyt Zadania 01: `01_rl_tictactoe`

### 2.1. Przebieg z logów krok po kroku
- **Kroki 1–4 (Inicjalizacja i Plan):** `task_planner` poprawnie podzielił zadanie na 9 kroków. `seed_coder` utworzył wstępny `config.py` (stałe `ALPHA`, `GAMMA`, `EPSILON`, `EPISODES`).
- **Kroki 5–25 (Kryzys weryfikacji symbolicznej i "Placeholder Pollution"):**
  - `seed_writer` zaczął pisać Rozdział 2 w `thesis.md`.
  - W promptach i przykładach dla `seed_writer` znajdowały się szablony `\ref_ast{file:symbol}` oraz `\ref_ast{config.py:...}`. Model bezmyślnie skopiował te placeholdery do tekstu.
  - Kompilator symboliczny zgłosił serię twardych błędów: `File 'file' does not exist` oraz `Symbol '...' not found in config.py`.
  - Warstwa 4 przeprowadzała nieustanne mutacje promptu `background_researcher` i `seed_writer`, zamiast najpierw zapewnić istnienie kodu i danych.
- **Kroki 26–35 (Implementacja `core.py` i rozjazd kontraktów):**
  - Koder napisał `core.py`, po czym tester napisał `test_core.py`.
  - W kroku 30 pojawił się błąd: `AssertionError: assert 'D' is None in test_check_winner_empty_board`. Tester zakładał, że `check_winner` dla planszy pustej zwraca `None`, podczas gdy funkcja zwracała `'D'` (Draw) lub rzucała wyjątek formatu wejścia.
  - W kroku 34: `train_and_evaluate()` nie przyjmował wymaganego przez testera argumentu `csv_out_path`.
- **Kroki 36–66 (Pętla nieskutecznych remediacji kodera):**
  - Przez 30 kroków koder na zmianę naprawiał sygnatury `check_winner` (obsługa listy płaskiej 9-elementowej vs listy 2D 3x3).
  - W międzyczasie w `plot_results.py` pojawił się błąd lintera `ruff`: `F841 Local variable bars1 is assigned to but never used in plot_results.py:25:5`.
  - Orkiestrator przy błędach `plot_results.py` i `test_core.py` zlecał zadanie naprawcze agentowi `seed_coder` na plik `core.py`.
- **Krok 67 (Śmiertelny strzał — błąd eskejpowania w modelu i materializatorze):**
  - Agent `seed_coder` (LRM: `qwen3.6:35b`) w odpowiedzi JSON zwrócił pole `source_code`. Model, zamiast wysłać wieloliniowy ciąg znaków z rzeczywistymi znakami LF (`\n`), wyemitował literały backslash-n (`\\n`):
    ```json
    {
      "source_code": "\"\"\"\\nCore logic for Tic-Tac-Toe Q-Learning Agent.\\n\\nThis module implements..."
    }
    ```
  - Po sparsowaniu przez `json.loads` ciąg ten miał `Count of actual newlines: 0`, a `Count of slash-n: 234`! Całość stanowiła jedną gigantyczną linię tekstu o długości 9372 znaków.
  - Metoda `_materialize_workspace_artifact` w `adk/orchestrator.py:298` zapisała ten surowy string bezpośrednio do dysku:
    ```python
    full_file_path.write_text(source_code, encoding="utf-8")
    ```
- **Krok 68 (Awaria składniowa, błąd matplotlib i brak PDF):**
  - Linter i kompilator `py_compile` natychmiast zgłosiły:
    ```
    SyntaxError: unexpected character after line continuation character
      File "D:\studia-local\Artificial-Degree-Printer\adk\workspace\benchmarks\_evolved_adk_state\workspace\core.py", line 1
        """\nCore logic for Tic-Tac-Toe Q-Learning Agent.\n\n...
    ```
  - W pliku `experiment.log` odnotowano błąd: `TypeError: only 0-dimensional arrays can be converted to Python scalars` w `plot_results.py`.
  - W pliku `tectonic.log` odnotowano awarię XeTeX: `! Missing number, treated as zero` na linii `\\[watkins1992qlearning]`.
  - Pliki `results.csv` oraz `thesis.pdf` w ogóle nie powstały. Zadanie 01 zostało przerwane w stanie trwałej awarii.

---

## 3. Szczegółowy Audyt Zadania 02: `02_ml_anomaly_detection`

### 3.1. Przebieg z logów krok po kroku
- **Kroki 1–14 (Planowanie i Przedwczesne Testy):**  
  Planer zaplanował 16 zadań. Powołano dynamicznego agenta `anomaly_ml_specialist`.  
  **Kluczowy błąd kolejności:** Planer zaplanował zadanie T4 (`seed_tester` pisze `test_core.py`) **przed** zadaniem T5 (`seed_coder` pisze `core.py`)!
- **Krok 15–16 (Crash importu i paniczny hack w `test_core.py`):**
  - Agent `seed_tester` wygenerował `test_core.py` z instrukcją `import core`.
  - Ponieważ `core.py` jeszcze nie istniał, weryfikator natychmiast zgłosił: `ModuleNotFoundError: No module named 'core' in test_core.py:12`.
  - Tester, próbując to naprawić w kroku 19, dodał `sys.path.insert(0, str(current_dir))` przed importami.
  - Wywołało to trwałe naruszenie lintera: `ruff E402 Module level import not at top of file`. Dodatkowo tester przez pomyłkę wkleił funkcję `generate_comparison_plot` dwukrotnie (`ruff F811`).
- **Kroki 17–74 (Piekielna pętla błędnego targetowania):**
  - W `adk/orchestrator.py:1017` raport błędu obwinia bieżące zadanie (`core.py` / `seed_coder`).
  - W `adk/orchestrator.py:1916` orkiestrator generuje zadanie naprawcze:
    ```python
    tasks.append({
        "task_id": f"{prefix}_CODE",
        "description": f"Napraw kod tak, żeby pytest przeszedł. Stan faktyczny: {detail}",
        "target_node": "v2",  # NA SZTYWNO WĘZEŁ v2 (core.py)!
        "assigned_agent": "seed_coder",
    })
    ```
  - `seed_coder` jest wywoływany w kółko (kroki 20, 26, 31, 35, 41, 47, 51, 57, 63, 69, 73). Za każdym razem koder zmienia coś w `core.py`.
  - Po każdej zmianie w `core.py` weryfikator `run_isolated_tests` skanuje cały workspace i **znowu natrafia na nietknięty plik `test_core.py` z błędami `E402` i `F811`**!
  - W kroku 74 następuje wyczerpanie 3 generacji kolejki. Ponieważ plik `test_core.py` nie był edytowany, sygnatura błędów była identyczna: `signature == last_signature`.
  - Stan procesu przechodzi w `HITL_PAUSED` w bramce `GATE_QUEUE_REBUILD_EXHAUSTED`. Zadanie 02 kończy się twardym zawieszeniem.

---

## 4. Dlaczego system jest zafixowany na plikach `core.py` i uniemożliwia korzystanie z frameworków?

To jest sedno obserwacji użytkownika: *"dalej system jest zafixowany na plikach core itd co uniemożliwia mu korzystanie z frameworków, mega dziwne"*.

Oto gdzie dokładnie leży ten problem w architekturze ADK:

### 4.1. Statyczna topologia hipergrafu (`adk/state/hypergraph_matrix.json`)
W pliku stanu węzły hipergrafu nie są dynamiczne — są zahardkodowane na stałe:
```json
"nodes": {
  "v1": { "path": "config.py" },
  "v2": { "path": "core.py" },
  "v3": { "path": "results.csv" },
  "v4": { "path": "thesis.md" },
  "v5": { "path": "test_core.py" },
  "v6": { "path": "thesis.compiled.md" }
}
```
Każde narzędzie ADK zakłada, że świat składa się dokładnie z tych 6 wierzchołków.

### 4.2. Wymuszenie 1-węzłowych zadań w promptach Planera i Remediatora
- W `adk/agents/planning/task_planner.md`:
  > *"Every task must target strictly **one hypergraph node** (`target_node`) from `state/hypergraph_matrix.json` (`v1`: config, `v2`: core, `v3`: results, `v4`: thesis, `v5`: test_core)."*
- W `adk/agents/planning/remediation_planner.md`:
  > *"The `target_node` of any scheduled surgical task MUST be either the exact `failed_node` from the payload or a valid node in `hypergraph_matrix` (`v1`, `v2`, `v3`, `v4`, `v5`)."*

Gdyby model chciał zaprojektować czysty projekt z podziałem na pakiety (np. `src/models/dqn.py`, `src/environments/tictactoe_env.py`, `src/train.py`), planista nie ma jak przypisać im węzłów, ponieważ orkiestrator odrzuci zadania nietrafiające w `v1..v5`.

### 4.3. Monolityczny runner eksperymentów (`adk/tools/building/experiment_runner.py`)
Zajrzyjmy do kodu uruchamiającego eksperymenty:
```python
# experiment_runner.py:15-20
try:
    import core
    fn = getattr(core, "train_and_evaluate", None)
    if fn is None:
        notes.append("core.py has no train_and_evaluate")
        code = 1
...
core_file = workspace / "core.py"
if not core_file.exists():
    core_file = workspace / "code" / "core.py"
if not core_file.exists():
    return {"ok": True, "skipped": True, "error": ""}
```
Runner eksperymentu **wprost wymaga, aby w pliku `core.py` istniała funkcja o nazwie `train_and_evaluate`**.  
Jeśli eksperyment korzysta z frameworka (np. PyTorch Lightning z `Trainer.fit()`, skryptu `main.py`, CLI opartego o `argparse` czy pipeline'u Scikit-learn zapisanego w osobnym module), ADK w ogóle go nie uruchomi, chyba że zostanie on sztucznie opakowany w monolit `core.train_and_evaluate`.

### 4.4. Sztywne mapowanie błędów w `orchestrator.py`
- W `_refresh_experiment_after_code(node_id)`:
  ```python
  if str(self.provider).strip().lower() == "mock" or node_id not in {"v2", "v3"}:
      return
  core = self.workspace_dir / "core.py"
  ```
  Odpalenie eksperymentu następuje tylko i wyłącznie przy dotknięciu `v2` lub `v3`.
- W `_tasks_from_audit`:
  ```python
  if audit.get("pytest_status") != "PASS" or audit.get("pytest_errors"):
      tasks.append({
          "task_id": f"{prefix}_CODE",
          "description": f"Napraw kod tak, żeby pytest przeszedł...",
          "target_node": "v2",  # ZAWSZE v2
          "assigned_agent": "seed_coder",
      })
  ```
  Każdy błąd w repozytorium jest automatycznie kierowany do `core.py`.

### 4.5. Sztywny kompilator referencji symbolicznych (`ref_compiler.py`)
W pracy dyplomowej (`thesis.md`) kompilator weryfikuje wskaźniki `\ref_ast{config.py:CONST}` oraz `\ref_ast{core.py:FUNC}`. Jeśli stałe lub funkcje zostaną wyniesione do frameworka lub innych plików modułowych, kompilator referencji zgłasza błąd i blokuje zatwierdzenie pracy dyplomowej (Gate 3).

### 4.6. Dlaczego to całkowicie zabija frameworki (PyTorch, Gymnasium, Scikit-learn, Ray, HF)?

1. **Wymuszenie monolitu vs modularność frameworków:**
   Frameworki ML/RL opierają się na separacji odpowiedzialności:
   - Definicja środowiska / datasetu (`env.py` / `dataset.py`)
   - Architektura modelu / sieci neuronowej (`models.py`)
   - Polityka eksploracji i bufor powtórek (`replay_buffer.py`)
   - Pętla treningowa i logowanie (`trainer.py`)
   - Konfiguracja hiperparametrów (`config.yaml` / Hydra)
   Zmuszanie modelu LLM do upchnięcia całego ekosystemu PyTorch/Gymnasium w jednym pliku `core.py` powoduje gigantyczne, niestabilne pliki, w których model gubi kontekst, miesza zmienne globalne i generuje ucięty lub podwójnie eskejpowany kod (jak w kroku 67 zadania 01).

2. **Konflikt z linterem `ruff E402` przy inicjalizacji frameworków:**
   Frameworki głębokiego uczenia i obliczeń naukowych wymagają konfiguracji środowiska **przed** importem modułów ciężkich (np. `os.environ["CUDA_VISIBLE_DEVICES"] = ""`, `os.environ["MPLCONFIGDIR"] = ...`, `sys.path.insert(...)`, `warnings.filterwarnings(...)`).
   Linter `ruff` w `test_runner.py` odpala się z flagą `--select E,F`, która natychmiast oznacza każdą taką instrukcję przed importem jako błąd `E402 Module level import not at top of file`. W połączeniu ze ślepą remediacją orkiestratora, **każdy projekt używający frameworka z taką konfiguracją natychmiast wpada w pętlę śmierci**.

3. **Restrykcyjny timeout 30 sekund w `test_runner.py`:**
   W `adk/tools/verification/test_runner.py`:
   ```python
   proc = subprocess.run([sys.executable, "-m", "pytest", ...], timeout=30)
   ```
   Frameworki ML/RL (np. trenowanie małej sieci PyTorch czy 1000 epizodów w Gymnasium) potrzebują czasu na inicjalizację tensorów i obliczenia. 30-sekundowy sztywny timeout zmusza agenta do unikania frameworków i pisania naiwnych, zabawkowych implementacji w czystym Pythonie na listach i słownikach.

4. **Narzędzia importów przekazują tylko nielogiczne strzępki:**
   `import_sync.py` wyciąga z kodu jedynie surowe nazwy funkcji, nie przekazując typów obiektów frameworka (np. `torch.Tensor`, `DataLoader`, `gym.Space`). Tester próbuje testować metody mockując je prostymi listami, co prowadzi do permanentnych `TypeError` / `AssertionError`.

---

## 5. Głęboka Diagnoza Pętli Błędów: Czy jest za mało pętli faili?

Użytkownik postawił słuszne pytanie: *"nie wiem czy na przykład nie ma za małej ilości pętli faili"*.

Odpowiedź brzmi: **TAK, w architekturze ADK pętle faili są zarówno źle skonstruowane, jak i mają drastycznie za ciasne, sztuczne limity, a brakuje kluczowych lokalnych pętli samonaprawczych**.

Oto 6 kluczowych defektów pętli faili w obecnym kodzie:

### 5.1. Katastrofalne Zagłodzenie Kolejki (Pipeline Starvation)
W `adk/orchestrator.py` (linie 2770–2795) mamy kod:
```python
if report["status"] != "PASS":
    task["status"] = "FAILED"
    write_json_state(self.task_queue_path, tasks)
    print(f"  [KOLEJKA PRZERWANA] Zadanie {t_id} nie zostało naprawione w {task_retries} próbach. Reszta tej kolejki nie rusza.")
    exhausted_report = report
    break
```
**Mechanizm katastrofy:**
1. W kolejce zaplanowane są zadania współzależne: np. `T2` (kod w `core.py`) oraz `T3` (testy w `test_core.py`).
2. Albo w nowej kolejce z audytu: `Q1_CODE` (naprawa kodu) i `Q1_TESTS` (naprawa testów).
3. Gdy `Q1_CODE` się wykona, orkiestrator **natychmiast odpala pełną weryfikację całego workspace**.
4. Ponieważ `Q1_TESTS` jeszcze nie wystartowało, testy są zepsute. Weryfikacja zgłasza `FAIL`.
5. Zadanie `Q1_CODE` podejmuje 3 próby naprawy. Wszystkie 3 zawodzą, bo błąd tkwi w pliku testu!
6. Po 3 próbach orkiestrator wykonuje **`break`**!
7. **Skutek:** Zadanie `Q1_TESTS` zostaje **zabite przed uruchomieniem**!
8. W logach zadania 02 sprawdziliśmy wystąpienia: zadania `Q1_TESTS`, `Q2_TESTS`, `Q3_TESTS` **nie uruchomiły się ani razu** (dokładnie 0 wywołań w całym logu)! Cała kolejka była przerywana w zarodku.

### 5.2. Gilotyna Sygnatury o Zerowej Tolerancji (`signature == last_signature`)
W `adk/orchestrator.py` (linie 2040–2055):
```python
if signature == last_signature or generation >= 3:
    if signature == last_signature:
        reason = "AUDYT PLIKOW SIE NIE ZMIENIL. KOLEJNA PRZEBUDOWA KOLEJKI NIC NIE DA."
    else:
        reason = "WYCZERPANO TRZY PRZEBUDOWY KOLEJKI. STAN PRACY NADAL JEST ZLY."
    self._shout_problem_stop(reason)
    return {"stop": {"status": "HITL_PAUSED", ...}}
```
- Orkiestrator porównuje skrót błędu `signature` z `last_signature`.
- Jeśli w wyniku błędnego przypisania (kierowanie naprawy do `core.py` zamiast `test_core.py`) linter nadal wyrzuca ten sam błąd w teście, to już **przy pierwszej przebudowie (`generation == 1`)** sygnatura jest identyczna.
- System nie daje modelowi 3 generacji! Kapituluje **natychmiast**, traktując to jako nierozwiązywalny problem!

### 5.3. Sztywny limit 3 prób per-task (`effective_max_retries = 3`)
- `effective_max_retries` wynosi sztywno 3.
- Dla modeli open-source (np. `qwen3.6:35b` na Ollamie) 3 próby w zadaniu inżynierskim to za mało:
  - Próba 1: model poprawia algorytm, ale zapomina o eksporcie zmiennej.
  - Próba 2: eksportuje zmienną, ale pojawia się błąd lintera w nowej linijce.
  - Próba 3: poprawia linter, ale asercja testu ma inny próg tolerancji float.
  - **Koniec!** Całe zadanie pada, a cała 16-zadaniowa kolejka ląduje w koszu.
- Zamiast dynamicznego budżetu prób (np. kontynuacja dopóki liczba błędów spada), limit 3 działa jak sztywny wyłącznik bezpieczeństwa ucinający proces.

### 5.4. Brak Lokalnej Pętli Syntaktycznej (In-Agent Fast Loop)
W obecnym kodzie nie ma pętli szybkiego feedbacku na poziomie agenta:
- Gdy agent generuje zepsuty JSON lub kod z literałami `\n` (jak w kroku 67 zadania 01), orkiestrator nie robi prostej 1-sekundowej pętli:  
  `ast.parse(code) -> SyntaxError -> zwróć natychmiast agentowi do poprawki`.
- Zamiast tego zepsuty kod jest materializowany na dysku, odpalany jest cały ciężki pipeline Warstwy 3 (pytest + ruff + referencje), zadanie oblewa weryfikację, a Warstwa 4 zużywa cenny globalny krok na mutację prompta!
- Błąd składniowy, który powinien być naprawiony w 2 sekundy w pamięci, zużywa globalny budżet retries orkiestratora.

### 5.5. Brak Deterministycznej Pętli Samonaprawy Lintera (`ruff --fix`)
- Naruszenia takie jak `E402` (import nie na górze), `F841` (nieużywana zmienna), `F811` (podwójna definicja) to błędy czysto mechaniczne.
- Angażowanie w nie 35-miliardowego modelu LLM (czas odpowiedzi 40–60 sekund) to marnotrawstwo czasu i budżetu retries. Model często w odpowiedzi na błąd lintera psuje coś w logice biznesowej.
- Brakuje deterministycznej pętli narzędziowej: przed oddaniem kodu do weryfikacji orkiestrator powinien uruchomić `ruff check --fix` lub `autopep8`.

### 5.6. Zatruwanie Promptu w Pętli Ewolucyjnej (Prompt Poisoning w Layer 4)
- Za każdym razem, gdy zadanie nie przechodzi weryfikacji, Warstwa 4 wywołuje `MUTATE_AGENT` ([`agent_mutator.py`](file:///d:/studia-local/Artificial-Degree-Printer/adk/tools/evolution/agent_mutator.py)).
- Narzędzie dopisuje tekst nowej reguły do pliku `.md` agenta.
- W logach zadania 01 ta sama reguła została dopisana wielokrotnie pod rząd:
  ```markdown
  - **RULE**: [01_rl_tictactoe cycle #1] Enforce exact AST exports, seed=42 reproducibility...
  - **RULE**: [01_rl_tictactoe cycle #2] Enforce exact AST exports, seed=42 reproducibility...
  - **RULE**: [01_rl_tictactoe cycle #3] Enforce exact AST exports, seed=42 reproducibility...
  ```
- Im więcej pętli faili przechodzi system, **tym głupszy staje się agent**, ponieważ jego prompt systemowy zostaje zapchany powtarzającymi się, sprzecznymi regułami, co spycha model w halucynacje i błędy formatowania JSON.

---

## 6. Dodatkowe Ukryte Patologie Odkryte w Logach

Poza wyżej wymienionymi problemami, szczegółowa analiza logów ujawniła kolejne krytyczne zjawiska:

### 6.1. Crash Silnika XeTeX przez Cytowania po Łamaniu Linii (`\\[cite]`)
W `adk/workspace/benchmarks/01_rl_tictactoe/logs/tectonic.log` odnaleziono przyczynę braku pliku `thesis.pdf`:
```text
! Missing number, treated as zero.
<to be read again>
w
l.155 ...ns1989learning}, \\[watkins1992qlearning]
, oraz wczesne prace Rumme...
error: the XeTeX engine had an unrecoverable error
```
W standardzie LaTeX sekwencja `\\[...` oznacza opcjonalny wymiar odstępu pionowego (np. `\\[5pt]`). Gdy model umieścił cytowanie `[watkins1992qlearning]` w nowej linii po `\\`, parser TeX potraktował `watkins` jako jednostkę miary i uległ twardej awarii. Narzędzie `thesis_publisher.py` powinno sanitizować sekwencje `\\[` zamieniając je na `\\ \relax[` lub `\\ \cite{...}`.

### 6.2. Zaburzona Kolejność Planowania (Out-of-Order Planning)
W zadaniu 02 planer wyznaczył zadanie testów (`test_core.py`) ZANIM powstał plik `core.py`. Wywołało to kaskadę fałszywych błędów `ModuleNotFoundError`, panicznych hacków `sys.path.insert` i w konsekwencji trwały deadlock lintera `E402`. Planista musi wymuszać kolejność topologiczną: Konfiguracja AST $\rightarrow$ Kod Algorytmu $\rightarrow$ Testy Jednostkowe $\rightarrow$ Eksperyment $\rightarrow$ Rozdziały Pracy.

### 6.3. Zanieczyszczenie Szablonami Promptów ("Placeholder Pollution")
W promptach agenta `seed_writer` znajdowały się instrukcje z przykładami w stylu:
`\ref_ast{file:symbol}` oraz `\ref_ast{config.py:...}`. Model dosłownie kopiował słowo `file` i kropki `...` do treści pracy, wywołując po 15 błędów walidacji symbolicznej w każdym kroku (`File 'file' does not exist`).

### 6.4. Niekontrolowana Eksplozja Plików Logów (Brak Rotacji)
Plik `harness_process.log` urósł do **705 MB**, a `agent_trace.jsonl` do **524 MB** (łącznie ponad 1,2 GB tekstu!).  
Wynika to z faktu, że orkiestrator przy każdym zapytaniu doklejał do jednego pliku pełne zrzuty JSON o wielkości setek kilobajtów bez żadnej rotacji (`RotatingFileHandler`). Na systemie Windows powoduje to znaczne spowolnienie operacji I/O przy dopisywaniu do 700-megabajtowego pliku.

---

## 7. Diagnoza Ziarnistości Zadań: Płaska Kolejka 1D vs Hierarchiczna Dekompozycja (WBS: T1 -> T1.1, T1.2, T1.3)

Użytkownik postawił niezwykle trafną hipotezę architektoniczną:
> *"według mnie może być też taki problem że mamy zbyt duże zadania, może planer powinien umieć rozplanować je na mniejsze np. T1 -> T1.1 T1.2 T1.3 Itd"*

Analiza logów potwierdza to zjawisko w 100%. W obecnym ADK planer operuje na **płaskiej liście 1D (`tasks: [T1, T2, ..., TN]`)**, a orkiestrator iteruje po niej sekwencyjnie. Zadania są zbyt obszerne ("monolityczne"), co generuje następujące krytyczne patologie:

### 7.1. Przekroczenie Okna Stabilnej Generacji JSON (Cognitive Overload)
Gdy model otrzymuje zadanie typu:
> *"T4: Implementacja algorytmu tablicowego Q-Learning w train_and_evaluate w core.py, serializacja wyników do results.csv, obsługa nagród i sprawdzania wygranej"*

Model w jednym wywołaniu musi wygenerować:
1. Klasę/struktury reprezentacji planszy i stanu gry.
2. Logikę sprawdzania wygranej (`check_winner`).
3. Algorytm aktualizacji tablicy Q ($\alpha, \gamma, \epsilon$).
4. Strategię eksploracji/eksploatacji przeciwko losowemu przeciwnikowi.
5. Pętlę ewaluacji mierzącą wskaźniki `win_rate`, `draw_rate`, `loss_rate`.
6. Zapis do pliku CSV z nagłówkiem.

Dla modelu 35B wygenerowanie 300+ linii kodu w poprawnym JSON-ie to granica stabilności tokenów. To właśnie w tym momencie w kroku 67 Zadania 01 model poddał się i wypluł ciąg 9372 znaków z literałami `\n` w jednej linii!

### 7.2. Zjawisko "Collateral Damage" (Niszczenie działającego kodu przy naprawie)
W architekturze monolitycznej każde zadanie naprawcze (`T_FIX`) przekazuje agentowi cały plik `core.py`.
- W kroku 30 zadania 01 funkcja `check_winner` działała niemal poprawnie, a jedynym problemem był brakujący parametr w `train_and_evaluate`.
- Ponieważ koder musiał przepisać całe zadanie naraz, naprawiając `train_and_evaluate` **zepsuł `check_winner`**, zmieniając oczekiwany typ wejścia z listy 2D na 1D!
- Przez kolejne 20 kroków koder kręcił się w kółko, psując jedną funkcję podczas naprawiania drugiej.

### 7.3. Halucynacje w Rozdziałach Pracy (Dokumentacyjny "All-or-Nothing")
Gdy `seed_writer` dostaje zadanie "Napisz Rozdział 2 (Stan Wiedzy)" obejmujące wstęp teoretyczny, analizę 6 prac, tabelę SOTA i wskaźniki AST/CSV:
- Model nie jest w stanie utrzymać w pamięci roboczej szczegółowych stałych z `config.py` i kolumn z `results.csv`.
- Zaczyna halucynować wskaźniki i bezmyślnie kopiuje przykłady z promptu (`\ref_ast{file:symbol}`).
- Gdyby zadanie było rozbite na podzadania:
  - `T2.1`: Teoretyczne podstawy Q-learningu (Bellman, Watkins)
  - `T2.2`: Przegląd algorytmów w grach o sumie zerowej (Minimax, TD)
  - `T2.3`: Tabela porównawcza SOTA z formalnymi cytowaniami `\cite{...}`  
  Każde podzadanie miałoby ~250 słów, zero halucynacji i czysty, zwarty kontekst.

### 7.4. Jak powinna wyglądać Hierarchiczna Dekompozycja (WBS / Subtask DAG)?
Zamiast płaskiej tablicy `[T1, T2, ...]`, planer powinien wspierać strukturę drzewiastą z podzadaniami:
```json
{
  "tasks": [
    {
      "task_id": "T2",
      "title": "Rdzeń Algorytmu Q-Learning (core.py)",
      "target_node": "v2",
      "subtasks": [
        {
          "subtask_id": "T2.1",
          "description": "Zdefiniuj reprezentację planszy i funkcję check_winner(board)",
          "target_symbol": "check_winner",
          "assigned_agent": "seed_coder"
        },
        {
          "subtask_id": "T2.2",
          "description": "Zaimplementuj klasę TabularQLearningAgent z metodami choose_action i update_q",
          "target_symbol": "TabularQLearningAgent",
          "assigned_agent": "seed_coder"
        },
        {
          "subtask_id": "T2.3",
          "description": "Zaimplementuj train_and_evaluate(csv_out_path, seed) z zapisem metryk do results.csv",
          "target_symbol": "train_and_evaluate",
          "assigned_agent": "seed_coder"
        }
      ]
    }
  ]
}
```
**Korzyści:**
1. **Mikro-weryfikacja (Fast Gating):** Po wykonaniu `T2.1` orkiestrator weryfikuje samą funkcję `check_winner`. Jeśli przechodzi — zostaje zamrożona (`status: DONE`).
2. **Brak regresji:** Gdy `T2.3` (trening) ma błąd, pętla naprawcza naprawia **wyłącznie `T2.3`**, nie dotykając ani jednej linii z `T2.1` i `T2.2`!
3. **Prawdziwy AST-level editing:** Narzędzie `edit_ast_node` działa precyzyjnie tylko wtedy, gdy zadanie dotyczy konkretnego symbolu (funkcji/klasy), a nie całego 500-liniowego modułu.

---

## 8. Zestawienie Porównawcze Wszystkich Awarii

| Cecha / Mechanizm | Zadanie 01 (`01_rl_tictactoe`) | Zadanie 02 (`02_ml_anomaly_detection`) | Wpływ na Frameworki |
|---|---|---|---|
| **Liczba wykonanych kroków** | 68 kroków | 74 kroki | N/A |
| **Status końcowy** | FAILED (SyntaxError w `core.py` + Crash XeTeX) | HITL_PAUSED (`GATE_QUEUE_REBUILD_EXHAUSTED`) | Całkowita blokada pipeline'u |
| **Błąd krytyczny** | Model wygenerował literały `\n` w JSON; zapisano 9372-znakową 1 linię do `core.py` | Błąd lintera w `test_core.py` (`E402`, `F811`) nigdy nie naprawiany | Nie można zainicjalizować środowiska frameworka |
| **Ziarnistość zadań** | Zbyt duże zadanie T4 (cały RL naraz) $\rightarrow$ ucięcie JSON i błąd `\n` | Zbyt duże zadanie T6-T9 z wymieszanymi detektorami i ewaluacją | Niemożność modułowej konstrukcji warstw sieci |
| **Błąd orkiestracji** | Brak un-escape'owania stringów kodu w `_materialize_workspace_artifact` | Błędne targetowanie: błąd w `test_core.py` kierowany do `seed_coder` na `core.py` | `core.py` staje się "kozłem ofiarnym" każdego błędu |
| **Defekt pętli faili** | Brak lokalnej pętli składniowej (SyntaxError zużył globalną próbę) | **Zagłodzenie kolejki:** `Q_CODE` zabiło całą kolejkę, `Q_TESTS` nigdy nie ruszyło (0 uruchomień) | Uniemożliwia wieloetapowe debugowanie pipeline'u |
| **Awarie dokumentu/PDF** | Crash XeTeX w Tectonic: `! Missing number` na `\\[watkins1992qlearning]`; brak PDF | Wygenerowano PDF, ale stan procesu to `HITL_PAUSED` | Blokada publikacji pracy |
| **Błędy planowania** | Halucynacja placeholderów `\ref_ast{file:symbol}` z promptu | Planer zlecił testy (`test_core.py`) przed kodem (`core.py`) | Zmusza model do hackowania `sys.path` |
| **Fiksacja plikowa** | Oczekiwanie `check_winner` i `train_and_evaluate` w `core.py` | Oczekiwanie `generate_biosignal_dataset` i `train_and_evaluate` w `core.py` | Niemożność użycia klas, pipeline'ów i modułów frameworka |

---

## 9. Wymagane Działania Naprawcze (Kompleksowy Plan Refaktoryzacji)

### 1. Wdrożenie Hierarchicznej Dekompozycji Zadań (Subtask WBS: T1 -> T1.1, T1.2, T1.3)
W `adk/agents/planning/task_planner.md` oraz `adk/orchestrator.py`:
- Rozbudować schemat zadań o pole `subtasks`. Każde złożone zadanie implementacyjne na węzłach `v2` (kod) i `v4` (dokumentacja) musi być podzielone na 2–4 atomowe podzadania.
- Orkiestrator wykonuje i weryfikuje podzadania cząstkowo. Zaliczone podzadanie jest zamrażane. Awaria w `T1.3` nie niszczy kodu z `T1.1`.

### 2. Naprawa Zagłodzenia Kolejki (Pipeline Starvation) w Orkiestratorze
W `adk/orchestrator.py`:
- Gdy zadanie w fali (`T_i`) nie przechodzi weryfikacji, orkiestrator **nie może natychmiast przerywać całej kolejki (`break`)**, jeśli w kolejce czekają zadania z tej samej grupy logicznej (np. `Q_TESTS` po `Q_CODE`).
- Należy umożliwić wykonanie powiązanych zadań (krawędzi hipergrafu $E_4 = \{v_2, v_5\}$) i dopiero po zakończeniu pary kod-test odpalić pełną weryfikację.

### 3. Usunięcie Gilotyny `signature == last_signature`
W `adk/orchestrator.py:2042`:
- Znieść natychmiastowe przerywanie przy identycznej sygnaturze błędu w pierwszej generacji. Jeśli sygnatura jest identyczna, system powinien:
  1. Zmienić cel zadania (np. przekierować winę na testy, a nie kod).
  2. Zwiększyć temperaturę / zmienić model na LRM.
  3. Dać przynajmniej 3 pełne generacje kolejki przed zatrzymaniem HITL.

### 4. Wprowadzenie Wielopoziomowych Pętli Naprawczych (Tiered Retry Loops)
Zamiast jednej globalnej, płaskiej pętli:
- **Poziom 0 (In-Agent Fast Loop):** Walidacja `ast.parse()` natychmiast po wygenerowaniu kodu w pamięci. Jeśli składnia jest błędna (np. literały `\n`), materializator sam to naprawia (un-escape) lub prosi ten sam model o korektę w szybkiej mikro-pętli (do 3 prób bez ruszania kolejki).
- **Poziom 1 (Deterministyczna auto-korekta):** Uruchomienie `ruff check --fix` oraz `autopep8` przed odpaleniem weryfikatora. Błędy formatowania importów i nieużywane zmienne zostaną naprawione w ułamku sekundy bez angażowania LLM.
- **Poziom 2 (Zwiększony budżet semantyczny):** Zwiększenie `effective_max_retries` z 3 do 5 dla zadań implementacyjnych kodera i testera.

### 5. Precyzyjne targetowanie węzłów przy błędach lintera i testów
W `_run_verification_step` oraz `_tasks_from_audit`:
- Orkiestrator **nie może** na sztywno przypisywać każdego błędu do `v2` (`core.py`).
- Należy parsować nazwy plików bezpośrednio ze stderr:
  - Błąd z `test_core.py` $\rightarrow$ `target_node = "v5"`, agent: `seed_tester`.
  - Błąd z `plot_results.py` $\rightarrow$ `target_node = "v3"`, agent: `seed_tester`.
  - Błąd z `config.py` $\rightarrow$ `target_node = "v1"`, agent: `seed_coder`.
  - Dopiero błąd z `core.py` kierować do `v2`.

### 6. Złagodzenie reguł lintera dla testów i frameworków
W `adk/tools/verification/test_runner.py`:
- Dodać flagę `--ignore E501,F401,E402` dla skryptów testowych i eksperymentów, co pozwoli na niezbędne ustawianie zmiennych środowiskowych, seedów i `sys.path` przed importem bibliotek frameworka.

### 7. Sanitizacja Składni LaTeX dla Cytowań (`\\[cite]` Fix)
W `adk/tools/building/thesis_publisher.py`:
- Zaimplementować regex zamieniający `\\\[` na `\\\\ \\relax[` przed przekazaniem źródła do Tectonic/XeTeX, aby silnik nie traktował kluczy cytowań jako wymiarów odstępu pionowego.

### 8. Wymuszenie Ścisłej Kolejności Topologicznej w Planerze
W `adk/agents/planning/task_planner.md`:
- Dodać twardą regułę Dependency Graph: zadania testów jednostkowych (`test_core.py`) **muszą zawsze następować po** implementacji testowanego modułu (`core.py`), nigdy przed nim.

### 9. Zniesienie sztywnej topologii `v1..v5` i fiksacji na `core.py`
- Zezwolić w hipergrafie na węzły podkatalogowe (np. `src/model.py`, `src/environment.py`, `src/train.py`).
- W `experiment_runner.py`: zamiast sztywnego `getattr(core, "train_and_evaluate")`, sprawdzać uniwersalne punkty wejścia:
  1. `core.train_and_evaluate()` (dla kompatybilności wstecznej)
  2. `main.py` / `train.py` / `run_experiment.py`
  3. Wywołanie CLI modułu (`python -m src.train` lub zdefiniowany w configu entrypoint).
- Zaktualizować prompty `task_planner.md` oraz `seed_coder.md`, usuwając wymóg zamykania wszystkiego w `core.py` i promując modularną architekturę frameworkową.

---
---

# Audyt II — 2026-11-11: Post-mortem przebiegu 01, dług techniczny `orchestrator.py` i błędy warstwy ewolucji

**Data audytu:** 2026-11-11
**Zakres:** post-mortem przebiegu `01_rl_tictactoe` (2026-11-11, 11:48–14:48 UTC) + dług techniczny `adk/orchestrator.py` + błędy warstwy 4 (ewolucja)
**Status:** szkic do recenzji — **nie wdrożono żadnej zmiany w kodzie**

**Jak komentować:** każda pozycja ma stabilny identyfikator (`P1`…`P15`, `D1`…`D6`, `E1`…`E7`, `Q1`…`Q11`). Odnoś uwagi do identyfikatora, np. „P4 — nie zgadzam się, bo…". Pozycje są rozłączne; kolejność wdrożenia jest w §II.6, nie w numeracji. Uwagi recenzenta wplatam w treść z adnotacją i datą, zamiast dopisywać je na końcu — żeby plan dawał się czytać liniowo.

**Rozstrzygnięte decyzje: §II.10.** Pytania w §II.8 zostają jako zapis, skąd wzięła się decyzja.

**Źródła dowodów:**
- `adk/workspace/benchmarks/01_rl_tictactoe/logs/llm_interactions.jsonl` (318 wywołań, 14,7 MB)
- `adk/workspace/benchmarks/01_rl_tictactoe/evolved_adk/state/` (`hitl_flag.json`, `validation_report.json`, `task_queue.json`, `failure_ledger.json`, `hypergraph_matrix.json`)
- `adk/workspace/benchmarks/01_rl_tictactoe/logs/experiment.log`, `thesis/thesis.compiled.md`, `results/results.csv`
- `adk/orchestrator.py`, `adk/core/llm.py`, `adk/core/connection.py`, `adk/tools/evolution/*`, `adk/tools/verification/ref_compiler.py`, `adk/tools/building/doc_editor.py`
- `ruff check adk/orchestrator.py --select F841,F401,C901,PLR0912,PLR0915,BLE001`
- **Audyt I** z 2026-11-08 (wyżej w tym dokumencie) — patrz §II.1.1

---

## II.1. Podsumowanie

Przebieg `01_rl_tictactoe` trwał dokładnie 3h 00m (11:48:46 → 14:48:00 UTC), wykonał 318 wywołań LLM (1 835 575 tokenów promptu, 205 465 completion, 10 729 s czystej inferencji) i zakończył się bramką `GATE_QUEUE_REBUILD_EXHAUSTED` w generacji 4, bez `thesis.pdf`.

**189 z 318 wywołań (59%) i 7 603 z 10 729 s inferencji (71%) poszło na jeden błąd lintera** — Ruff F841, „local variable assigned but never used", w `plot_results.py`, kolejno dla zmiennych `width` → `bars` → `plot_df`.

Przyczyną nie był model. Przyczyną było to, że **plik wymagający naprawy nie miał adresu w systemie**. We wszystkich 58 wywołaniach buildera niosących ten błąd `target_file` wynosił:

```
core.py       36 x
test_core.py  16 x
results.csv    5 x
thesis.md      1 x
plot_results.py  0 x   <-- ani razu
```

Agent dostawał diagnostykę z pliku A i polecenie edycji pliku B. Pętla bezpieczeństwa tego nie wykryła, bo sygnatura błędu to dosłowny tekst — a zmiana nazwy nieużywanej zmiennej zmienia tekst, więc system za każdym razem widział „nowy" błąd i „postęp".

### II.1.1. To jest nawrót ustalenia z Audytu I, nie nowy błąd

Audyt I (§1 pkt 2, §3.1, §9 pkt 5) opisuje tę samą awarię w zadaniu 02: błędy `E402`/`F811` z `test_core.py` zostały przez `_tasks_from_audit` przypisane do węzła `v2` (`core.py`) i agenta `seed_coder`, po czym system przez ~50 kroków kazał poprawiać `core.py`, a `test_core.py` nigdy nie trafił do naprawy. Zalecenie z §9 pkt 5 („Precyzyjne targetowanie węzłów przy błędach lintera i testów") nie zostało wdrożone.

Różni się tylko plik (`test_core.py` → `plot_results.py`). Mechanizm, funkcja i linia są te same. **Wniosek dla priorytetów: dopóki P1 nie zostanie zrobione, każdy kolejny przebieg będzie generował następny wariant tej samej trzygodzinnej pętli.**

Uwaga do §9 pkt 5 Audytu I: zalecenie było sformułowane jako mapowanie plików na stałe węzły (`plot_results.py -> v3`, `test_core.py -> v5`). To jest **za mało** — `plot_results.py` nie ma własnego węzła, a `v3` to `results.csv`, więc poprawka nadal nie miałaby gdzie wylądować (patrz §II.2 pkt 5). Dlatego P1 idzie dalej: znosi `vN` zamiast dokładać mapowania.

---

## II.2. Diagnoza: łańcuch przyczynowy przebiegu 01

Dowody w kolejności wykonania:

1. **Routing po podciągu.** `orchestrator.py:1983` `_tasks_from_audit`: `plot_fault = any("plot" in err.lower() for err in py_errs)` → zadanie z `"target_node": "v3"`, `assigned_agent: "seed_tester"`.
2. **Brak węzła dla pliku.** `hypergraph_matrix.json` zawiera wyłącznie: `v1 config.py`, `v2 core.py`, `v3 results.csv`, `v4 thesis.md`, `v5 test_core.py`, `v6 thesis.compiled.md`. **`plot_results.py` nie ma węzła**, mimo że jest lintowany i blokuje przebieg.
3. **Twarda whitelista.** `orchestrator.py:1471`: `if node_id not in ("v1","v2","v3","v4","v5")` → remapowanie po słowach kluczowych, gdzie `"plot_results.py" in hint_text` → **v3**. Druga kopia tej whitelisty inline: `:2805`.
4. **Cel zapisu wynika z węzła.** `_resolve_target_node("v3")` → `results.csv`; fallback końcowy to `:1401` `return "v1", "config.py"`.
5. **Poprawka nie ma gdzie wylądować.** `orchestrator.py:334`: `source_code` jest zapisywany tylko `if node_path.endswith(".py")`. Na węźle v3 zwrócony moduł jest **po cichu porzucany** — policzalnie 5 odpowiedzi (kroki 45, 51, 53, 199, 224 w jsonl; 235 s inferencji). Poprawka mogła wejść wyłącznie kluczem `plot_script` (`:363`) — trafiło się to 4 razy na 58.
6. **Bezpiecznik oszukany.** `orchestrator.py:72` `_issue_signature` = dosłowne porównanie posortowanego tekstu; `:2692` maskuje cyfry (`re.sub(r"\d+","#")`), ale nie identyfikatory. `width` != `bars` != `plot_df` → trzy „różne" błędy.
7. **Wyczerpanie zamiast diagnozy.** `:2160`: `if (signature == last_signature and generation >= 2) or generation >= 4` → twardy limit zatrzymał przebieg jako HITL, nie jako sukces.

Dla porządku wobec Audytu I: limit generacji został od 2026-11-08 poluzowany (`generation >= 4` plus warunek powtórzonej sygnatury dopiero od `generation >= 2`), więc „gilotyna sygnatury" z §5.2 już nie gasi procesu w pierwszej przebudowie. Problem przeniósł się o poziom niżej — sygnatura jest teraz zbyt czuła, zamiast zbyt surowej (patrz P3).

### II.2.1. Pętla weryfikacji oszukuje samą siebie (osobna awaria)

`doc_editor.py:127` przy każdym zapisie dokumentu wywołuje `strip_dangling_symbolic_tags`, które **usuwa** każdy nierozwiązywalny `\ref_csv`/`\ref_ast` (`ref_compiler.py:113-145`) i zwraca licznik, którego nikt nie sprawdza.

`seed_writer` emitował `\ref_csv{results.csv:win_rate}` (format szeroki, zgodnie z przykładami w promptach i fixturach), a `core.py` zapisuje format długi: `metric,mean,std_dev`. `_lookup_csv_value` wymagałby `results.csv:win_rate:mean`. Wszystkie wskaźniki zostały wycięte, zostały zdania w `thesis/thesis.compiled.md` (linie 117, 194, 249):

> „agent osiąga odsetek zwycięstw na poziomie ."
> „wskaźnik wygranych na poziomie  oraz remisów na poziomie . Niewielki odsetek porażek ()"

`symbolic_auditor` zgłosił `PASS` z `symbolic_errors: []`, bo nie zostało nic do walidacji. **Naprawą nierozwiązywalnego wskaźnika jest jego usunięcie, co zamienia błąd w cichy PASS.** Jedyny komponent, który to zauważył, to `redteam_critic_guard` — i jego ustalenia nie mogły stać się zadaniem (patrz P6).

Jest to następstwo „Placeholder Pollution" z Audytu I §6.3, ale z odwrotnym skutkiem: wtedy nierozwiązywalne wskaźniki **zgłaszały** błędy walidacji, teraz są **po cichu wycinane**. Lekarstwo z 11-08 zadziałało jako tłumik objawu.

**Dlaczego pisarz w ogóle sięgnął po wskaźniki z przykładów promptu — ustalone dopiero w §II.2.4 (e):** lista `available_ast_symbols`, która miała go od tego uwolnić, zawierała nazwy plików zamiast symboli, a `available_csv_columns` klucze słownika zamiast kolumn. Nie miał ani jednego legalnego symbolu do zacytowania. Właściwa przyczyna tej sekcji jest więc dwulinijkowym błędem dereferencji w `orchestrator.py:695-696`, nie niedbalstwem modelu.

Dla porządku: `results/results.csv` to `win_rate 0.57988`, `draw_rate 0.12640`, `loss_rate 0.29372`. 29% porażek z losowym przeciwnikiem w kółko i krzyżyk to agent niedouczony, a tekst mówi „wysoką skuteczność". Błąd merytoryczny przeszedł przez wszystkie bramki poza tą bez prawa działania.

### II.2.2. Zarzut o ucinane prompty — rozdzielenie warstw

| warstwa | stan | dowód |
|---|---|---|
| wyświetlanie w konsoli | **ucięte do 25 linii** promptu i 25 odpowiedzi | `llm.py:671-680` |
| transport / kontekst modelu | **nie ucięte** — max prompt 20 239 tok. przy `num_ctx=32768`, 0 wywołań nad limitem, max completion 3 549 przy `num_predict=8192`, 0 błędów parsowania JSON na 318 | `connection.py:262`, telemetria jsonl |
| treść wkładana do promptu | **ucięta przed zbudowaniem promptu** — to jest realny problem | wykaz w P7 |

Odnotowanie wobec Audytu I §2.1 (krok 67): błąd literałów `\n` w `source_code` **nie wystąpił** w przebiegu 11-11 — 0 błędów parsowania JSON na 318 wywołań. `_normalize_raw_code` w `_materialize_workspace_artifact` działa.

### II.2.3. Dlaczego pliku nie było w hipergrafie: automat istnieje i jest martwy

**Dopisane po uwadze recenzenta (2026-11-11): „każdy plik musi być w hipergrafie i musi mieć przyporządkowaną hiperkrawędź".** Uwaga jest słuszna, a weryfikacja pokazała coś gorszego niż brak mechanizmu.

`adk/tools/building/hypergraph_sync.py` **już robi dokładnie to, czego wymaga ten niezmiennik**:
- skanuje `workspace/` rekurencyjnie (`w_dir.rglob("*")`),
- dla każdego pliku bez węzła tworzy węzeł: `if rel not in path_to_node: new_id = f"v{_next_index(nodes)}"`,
- wyprowadza krawędzie dynamicznie z importów AST, `\ref_ast`/`\ref_csv`/`\ref_fig`, `\includegraphics` oraz `\cite{...}` → `.bib`,
- przebudowuje macierz incydencji i przelicza `degree`.

Jest wołany na **każdym** kroku buildera: `orchestrator.py:740` `sync_hypergraph_matrix(self.workspace_dir, self.matrix_path)`.

Mimo tego w przebiegu 01 macierz pozostała zamrożona na zasianych `v1..v6`. Przyczyna to błąd zakresu ścieżki:

```python
EXCLUDED_WORKSPACE_PARTS = {"benchmarks", "__pycache__", ".git", ".venv", ".pytest_cache", ".ruff_cache"}
...
if (not file_path.is_file() or file_path.name == ".gitkeep"
        or any(part in EXCLUDED_WORKSPACE_PARTS for part in file_path.parts)):
    continue
```

`file_path` pochodzi z `rglob`, więc `.parts` to ścieżka **absolutna**. Sandbox benchmarku leży w `adk/workspace/benchmarks/_evolved_adk_state/workspace/`, czyli `benchmarks` jest jednym z jej segmentów. Skutek — sprawdzone empirycznie na realnym katalogu:

```
WYKLUCZONY  config.py
WYKLUCZONY  core.py
WYKLUCZONY  plot_results.py
WYKLUCZONY  references.bib
WYKLUCZONY  results.csv
WYKLUCZONY  test_core.py
WYKLUCZONY  thesis.md
WYKLUCZONY  thesis.compiled.md
WYKLUCZONY  figures/comparison_chart.pdf
WYKLUCZONY  figures/comparison_chart.png
WYKLUCZONY  logs/experiment.log
(16/16 plików — żaden nie przechodzi filtra)
```

**Podczas każdego przebiegu benchmarkowego synchronizacja hipergrafu wyklucza 100% workspace'u.** Pętla przycinająca istniejące węzły operuje natomiast na ścieżkach relatywnych (`meta.get("path")` = `config.py`), więc zasiane `v1..v6` przeżywają. Efekt netto: graf, który nigdy się nie rozszerza i nigdy nie jest przycinany — zamrożony świat 6 wierzchołków. Filtr miał wykluczać katalog `benchmarks` **wewnątrz** workspace'u produkcyjnego, a wyklucza cały workspace sandboxa.

Drugie naruszenie niezmiennika jest **celowe w kodzie**, nie przypadkowe:

```python
# A hyperedge couples at least two files; single-member edges ... only inflated d(v)
edges = {e_id: members for e_id, members in edges.items() if len(set(members)) >= 2}
```

Plik bez partnera sprzężenia nie dostaje żadnej krawędzi i kończy z `degree = 0`. Nie jest to hipoteza — sierota istnieje już w **zasianej** macierzy `adk/state/hypergraph_matrix.json` i przeszła do 01:

```
v6  thesis.compiled.md   degree = 0,  wiersz macierzy: wszystkie zera,  w żadnej krawędzi
```

Konsekwencje `degree = 0` są konkretne i mierzalne:
- `complexity_router.select_model_tier`: `LRM` tylko gdy `degree >= 2 or weight > 1.5` — sierota zawsze trafia na tani model SML, niezależnie od realnej trudności pliku,
- `blast_radius.calculate_blast_radius`: zwraca `affected_nodes: [sam_siebie]` — weryfikacja jest ślepa na sprzężenia tego pliku,
- `contract_check` (brama kontraktu hiperkrawędzi) nie ma czego sprawdzać, bo nie ma krawędzi.

Odwrotny kierunek niezmiennika jest łamany również: `complexity_router.escalate_node_weight` dla nieznanego ID **tworzy węzeł z wymyśloną ścieżką** — `nodes.setdefault(node_id, {"path": f"{node_id}.py", ...})`. Zhalucynowane `v7` materializuje w macierzy węzeł o ścieżce `v7.py`, czyli pliku, który nie istnieje.

Wniosek: niezmiennik trzeba zapisać **dwukierunkowo** (każdy plik w zakresie ma węzeł **i** każdy węzeł wskazuje istniejący plik), a „krawędź dla każdego węzła" wymaga typowania węzłów — bez tego wymuszona krawędź będzie szumem. Patrz przepisane P1 i nowe P8.

### II.2.4. Hiperparametry: podyktowane w prompcie, zakopane w sygnaturach, a „uziemienie" pisarza zwraca śmieci

**Dopisane po uwadze recenzenta (2026-11-11): „zmienne np. lr, epoch itd. są też gdzieś na sztywno zaszyte, też je trzeba oswobodzić".** Potwierdzone w czterech niezależnych miejscach, które razem tworzą kompletny łańcuch przyczynowy dziur w pracy z §II.2.1.

**(a) Wartości są dyktowane w prompcie zadania, nie wybierane przez agenta.**
`adk/mocks/code_fixtures.py:9` (`TICTACTOE_BENCHMARK_PROMPT`, trafia do plannera jako `user_prompt`):

> „1) in config.py define learning hyperparameters **ALPHA = 0.2, GAMMA = 0.95, EPSILON = 0.1, and EPISODES = 500**"

Wyprodukowany `code/config.py` odtwarza to co do znaku, z typowaniem `Final`. Agent nie miał swobody ani w nazwach, ani w wartościach, ani w liczbie parametrów. Te same cztery symbole są dodatkowo zaszyte jako fixture AST (`TICTACTOE_CONFIG_AST_NODES`, `code_fixtures.py:17-21`) i jako `expected_symbols` w `tasks.py:136`.

**(b) Podyktowana wartość czyni podyktowane kryterium akceptacji nieosiągalnym.**
`tasks.py:138`: `acceptance_criteria={"min_win_rate_proposed": 0.70, "deterministic_seed": 42}` — przy jednocześnie podyktowanym `EPISODES = 500`. Wynik przebiegu: `win_rate 0.57988`, `loss_rate 0.29372`. Tablicowy Q-learning na planszy 3×3 ma ~5478 osiągalnych stanów; 500 epizodów odwiedza ich ułamek. **Specyfikacja benchmarku wymaga ≥0,70 i równocześnie narzuca budżet, przy którym to jest nieosiągalne.** Nie jest to porażka modelu — to sprzeczność w zadaniu.

**(c) Kryteria akceptacji nie są w ogóle sprawdzane.**
`expected_symbols`, `expected_csv_columns` i `acceptance_criteria` są zadeklarowane (`tasks.py:82-84`) i przypisane w czterech specyfikacjach (`:136-139`, `:180-182`, `:226-229`, `:268-271`) — i **nigdzie nieczytane**. Żadnego odczytu w `adk/`, `main.py` ani w runnerze. Skutek: `win_rate 0.58 < 0.70` nikogo nie zatrzymało, a `benchmark_summary.json` raportuje `COMPLETED`. Jedynym komponentem, który zauważył problem merytoryczny, był `redteam_critic_guard` — bez prawa utworzenia zadania (P6). Trzy martwe pola, patrz D6.

**(d) Dwa najważniejsze pokrętła nie są nigdzie zadeklarowane — są domyślnymi argumentami funkcji.**
`code/core.py:133`:
```python
def train_and_evaluate(csv_out_path: str = 'results.csv', n_runs: int = 50, seed: int = 42) -> dict[str, float]:
    ...
    random.seed(seed + run)        # :157
```
Liczba powtórzeń eksperymentu (`n_runs = 50`) i ziarno (`seed = 42`) nie istnieją w `config.py` — `grep -c SEED code/config.py` → **0**. Nie da się więc na nie wskazać przez `\ref_ast{config.py:...}`, mimo że `seed_writer.md:49` podaje dokładnie taki przykład (`\ref_ast{config.py:SEED}`), a `research_recon.py:69,118,393` wpisuje `seed=42` wprost do tekstu metodologii. Praca twierdzi coś o determinizmie, czego nie może udowodnić wskaźnikiem.

**(e) Mechanizm „uziemienia", który miał uwolnić pisarza od przykładów z promptu, zwraca śmieci.**
To jest właściwa przyczyna dziur z §II.2.1. Realna zawartość `grounded_hypergraph_state` z ostatniego z 36 wywołań `seed_writer` w przebiegu 01:

```
available_ast_symbols = ['config.py', 'core.py']        <-- NAZWY PLIKÓW, nie symbole
available_csv_columns = ['columns', 'row_selectors']    <-- KLUCZE SŁOWNIKA, nie kolumny
```

Oba pola są dereferencjowane o jeden poziom za wysoko (`orchestrator.py:695-696`):
```python
"available_ast_symbols": list(exports_info.get("exports", {}).keys()),
"available_csv_columns": list(exports_info.get("csv_schemas", {}).get("results.csv", [])),
```
`exports` jest mapą **plik → {functions, classes, variables, signatures}**, więc `.keys()` daje nazwy plików. Analogicznie `csv_schemas["results.csv"]` jest słownikiem `{columns: [...], row_selectors: [...]}`, więc `list(...)` daje jego klucze.

Poprawne dane były w tym samym ładunku, o jeden poziom głębiej:
```
exports['config.py']['variables'] = ['ALPHA', 'GAMMA', 'EPSILON', 'EPISODES']
exports['core.py']['signatures']['train_and_evaluate']
    = "def train_and_evaluate(csv_out_path: str='results.csv', n_runs: int=50, seed: int=42) -> dict[str, float]"
```

Prompt `seed_writer.md:43-44` nakazuje: *„For `\ref_ast{file:symbol}`: select ONLY symbols present in `available_ast_symbols`"*. Lista zawierała nazwy plików, więc **nie istniał ani jeden legalny symbol do zacytowania**. Pisarz zrobił jedyną rzecz, jaka mu została: skopiował wskaźniki z przykładów w prompcie (`\ref_csv{results.csv:win_rate}`, format szeroki) — które nie pasują do formatu długiego produkowanego przez `core.py`. Dalej już wiadomo: wskaźnik nierozwiązywalny → `strip_dangling_symbolic_tags` go usuwa → dziura w zdaniu → `symbolic_auditor` PASS.

To domyka też ustalenie redteamu „tekst w Rozdziale 6 błędnie twierdzi, że brak jest powtórzeń eksperymentu". Pisarz **dostał** sygnaturę z `n_runs=50` w `exports`, ale nie miał żadnego legalnego sposobu, by się do niej odwołać — `n_runs` nie jest symbolem modułu. Napisał więc, że powtórzeń nie ma.

**(f) Harness wstrzykuje własne wartości do wywołania eksperymentu.**
`adk/tools/building/experiment_runner.py`, w snippecie uruchamiającym:
```python
if p_name in {"csv_out_path", "csw_path", "path", "out_path", "output_path", "output_csv"}:
    kwargs[p_name] = "results.csv"
elif p_name in {"seed", "random_seed", "random_state"}:
    kwargs[p_name] = 42
```
Runner **sam podaje ziarno 42 i nazwę pliku wynikowego**, dopasowując je po nazwie parametru. To kolejne zaszyte pokrętło, tym razem po stronie uruchamiania: nawet gdyby system zadeklarował ziarno w konfiguracji, harness nadpisze je własną stałą w momencie wywołania. Razem z `research_recon.py`, który wpisuje `seed=42` do tekstu metodologii, daje to trzy niezależne miejsca twierdzące to samo o ziarnie — i żadne z nich nie jest kodem systemu.

**Sprostowanie do Audytu I §4.3:** tamto ustalenie („runner wprost wymaga, aby w `core.py` istniała funkcja `train_and_evaluate`") jest **nieaktualne**. Runner próbuje dziś modułów `["core","main","train","run_experiment","pipeline","model"]` i funkcji `["train_and_evaluate","run_experiment","run_benchmark","evaluate","train","main","run"]`, czyli monolit `core.train_and_evaluate` nie jest już wymagany. Zostały dwa realne ograniczenia: lista jest **płaska**, więc `src/models/train.py` nie zostanie znaleziony (brak importu pakietowego i przeszukania podkatalogów), oraz opisane wyżej wstrzykiwanie wartości. Ma to bezpośredni wpływ na P2: samo dopuszczenie wielu małych plików nie wystarczy, jeśli eksperyment nie potrafi ich uruchomić z podkatalogu.

**Pełny łańcuch (siedem ogniw, każde osobno trywialne):**
1. wartości hiperparametrów podyktowane w prompcie →
2. dwa kluczowe pokrętła zakopane w domyślnych argumentach, nie zadeklarowane →
3. `available_ast_symbols` i `available_csv_columns` dereferencjowane o poziom za wysoko →
4. pisarz nie ma legalnych symboli, kopiuje wskaźniki z przykładów promptu →
5. przykłady zakładają format szeroki CSV, kod produkuje długi →
6. wskaźniki nierozwiązywalne, po cichu wycinane →
7. audytor symboliczny PASS, redteam łapie, P6 gubi ustalenie.

Punkt 3 to **dwie linie kodu**.

### II.2.5. Narzucanie sięga głębiej: metryki, baseline'y i spis treści pochodzą z katalogu `if`-ów

**Dopisane po doprecyzowaniu recenzenta (2026-11-11): „walidacja i znaczniki mają zostać, ale nie możemy narzucać, że ma być liczba epok i parę innych wskaźników — niech system sam decyduje, jakie wskaźniki mają być".**

Weryfikacja pokazała, że narzucone są nie tylko hiperparametry, ale cała operacjonalizacja badania. `adk/tools/planning/research_recon.py:19` `_detect_domain_profile` to **deterministyczny router po podciągach**, bez LLM i bez bramki na providera:

```python
def _detect_domain_profile(topic_or_task_id: str) -> dict[str, Any]:
    q = (topic_or_task_id or "").lower()
    if any(k in q for k in ("04_federated", "federated", "fedprox", "fedavg", "dirichlet", "straggler")): ...
    if any(k in q for k in ("03_graph", "pathfinding", "octile", "dijkstra", "a*")): ...
    if any(k in q for k in ("02_ml", "anomaly", "biosignal", "hrv", "spo2", "isolation")): ...
    return { ... }   # <-- FALLBACK BEZ WARUNKU
```

Dla każdego z czterech profili zaszyte są na stałe: `standard_metrics`, `canonical_baselines`, `standard_datasets` **oraz `common_structural_patterns`, czyli struktura rozdziałów pracy**. Dane te idą do blueprintu (`orchestrator.py:2249-2250`, `:2406-2407`) i do ładunku każdego buildera (`:722-723`).

Potwierdzenie z przebiegu 01 — `academic_blueprint.json` i realny ładunek `seed_coder`:

```
task_key           = 01_rl_tictactoe
domain             = Reinforcement Learning & Finite Markov Decision Processes
standard_metrics   = ['win_rate', 'draw_rate', 'loss_rate']
canonical_baselines = ['Uniformly Random Legal Move Policy ...', 'Exhaustive Minimax / Alpha-Beta Pruning ...', 'On-Policy SARSA ...']
```

Agent nie wybrał tych trzech metryk. Zostały mu podane, zanim cokolwiek przeczytał o zadaniu. To samo dotyczy baseline'u: praca została zmuszona porównywać się z polityką losową, a potem redteam słusznie zarzucił, że porównanie z losowym przeciwnikiem nie dowodzi optymalności — zarzut wobec decyzji, której agent nie podjął.

**Najgroźniejszy jest fallback.** Ostatni `return` nie ma warunku, więc **dowolny temat, który nie trafi w trzy zestawy słów kluczowych, zostaje po cichu uznany za pracę o Q-learningu w kółko i krzyżyk**: z metrykami `win_rate/draw_rate/loss_rate`, z baseline'em Minimax/SARSA/MENACE, ze spisem treści wymagającym dowodu operatora kontrakcji Bellmana i studium ablacyjnego parametrów `ALPHA, GAMMA, EPSILON, EPISODES`. Nowy temat badawczy nie dostaje komunikatu „nie znam tej domeny" — dostaje cudzą metodologię.

To jest dokładnie ta sama klasa błędu co routing plików po podciągach z §II.2 pkt 1 i to samo pokrewieństwo: `if "plot" in err` → `v3`, `if "dijkstra" in q` → metryki ścieżkowania. W obu przypadkach decyzję merytoryczną podejmuje `in` na stringu, a w obu fallback kieruje na jeden uprzywilejowany obiekt (`v1/config.py` i `01_rl_tictactoe`).

---

---

## II.3. Plan naprawy — rdzeń (P1–P10; P11–P15 w §II.10)

### P1. Niezmiennik hipergrafu: każdy plik ma węzeł, każdy węzeł ma krawędź, każdy węzeł ma plik

**Niezmiennik (sformułowanie recenzenta, przyjęte jako wymóg architektoniczny):**

> 1. Każdy plik w zakresie workspace'u **ma węzeł** w hipergrafie.
> 2. Każdy węzeł **ma co najmniej jedną hiperkrawędź** (`degree >= 1`).
> 3. Każdy węzeł **wskazuje istniejący plik** (kierunek odwrotny do pkt 1).

Stan dzisiejszy łamie wszystkie trzy punkty: (1) przez błąd zakresu ścieżki w `hypergraph_sync` — 100% plików sandboxa wykluczone; (2) przez celowy filtr `len(set(members)) >= 2`, który zostawia sieroty z `degree = 0` (`v6 thesis.compiled.md`); (3) przez `escalate_node_weight`, który dla nieznanego ID tworzy węzeł o wymyślonej ścieżce `v7.py`. Dowody: §II.2.3.

**To zmienia charakter P1 w stosunku do pierwszej wersji planu.** Nie trzeba budować dynamicznego hipergrafu — on jest napisany i wołany na każdym kroku buildera (`orchestrator.py:740`). Trzeba naprawić jego zakres i dołożyć egzekwowanie niezmiennika. Jest to znacznie tańsze, niż zakładałem, i jednocześnie pilniejsze: dopóki sync jest martwy, **żadna** poprawka w routingu nie pomoże, bo graf nie ma z czego się uczyć.

**Zmiana:**
1. **Zakres ścieżki w `hypergraph_sync.py`** — filtr `EXCLUDED_WORKSPACE_PARTS` musi działać na ścieżce **relatywnej** do `w_dir` (`file_path.relative_to(w_dir).parts`), nie na absolutnej. Dziś `benchmarks` w ścieżce nadrzędnej sandboxa wyklucza cały workspace. **To jedna linia i odblokowuje automatyczne tworzenie węzłów.**
2. **Egzekwowanie niezmiennika** w `sync_hypergraph_matrix`: po przebudowie macierzy węzeł o `degree == 0` jest **błędem walidacji**, nie stanem dopuszczalnym (szczegóły i typowanie w P8). Węzeł wskazujący nieistniejący plik jest usuwany, a nie zachowywany.
3. **Usunąć tworzenie węzłów-widm** w `complexity_router.escalate_node_weight` — nieznane ID to błąd wywołania, nie powód do wymyślenia ścieżki `f"{node_id}.py"`.
4. **Ścieżka jako tożsamość**: węzeł identyfikowany ścieżką relatywną; `vN` zostaje najwyżej aliasem wyświetlanym w logach. Usunąć obie kopie whitelisty `("v1".."v5")` (`:1471`, `:2805`).
5. **`_resolve_target_node` bez fallbacku „zgadnij węzeł"** — brak węzła dla ścieżki oznacza **utworzenie węzła** (po pkt 1 dzieje się to samo przy najbliższym syncu), nigdy podmianę celu na `v1`/`config.py`.
6. **`_tasks_from_audit` przestaje routować po podciągu** — diagnostyka Ruff/pytest zawiera ścieżkę i linię (`plot_results.py:17:9`); parsować ścieżkę z komunikatu.
7. **Zdjąć wymóg `target_node ∈ v1..v5` z promptów** `task_planner.md` i `remediation_planner.md` (cytaty w Audycie I §4.2).

**Kryteria weryfikacji (wszystkie muszą przejść):**
- po dowolnym kroku buildera w sandboxie benchmarku: `nodes` zawiera wpis dla każdego pliku w zakresie, a `set(paths(nodes))` równa się zbiorowi plików w zakresie (bijekcja),
- nie istnieje węzeł z `degree == 0`,
- nie istnieje węzeł o ścieżce, której nie ma na dysku,
- audyt z błędem w pliku nieobecnym w grafie tworzy zadanie, którego `target_file` równa się ścieżce z komunikatu błędu,
- `plot_results.py` ma własny węzeł i krawędź do `results.csv` (relacja „produkuje", patrz P8) — a nie jest routowany na `v3`.

**Rozmiar:** pkt 1 to jedna linia; pkt 2–3 małe; pkt 4–7 średnie. **Ryzyko:** średnie — zmienia format `hypergraph_matrix.json` i rozsadza dotychczasowe `degree` (patrz P8 i Q2).

**Uwaga o skutku ubocznym pkt 1:** po odblokowaniu syncu liczba węzłów skoczy z 6 do kilkunastu i `degree` wielu plików wzrośnie. Ponieważ `select_model_tier` przełącza na LRM przy `degree >= 2`, część zadań przeskoczy na droższy model. To jest poprawne zachowanie (plik faktycznie jest sprzężony), ale trzeba to zmierzyć względem linii bazowej z §II.7, a nie odkryć przypadkiem.

### P2. Włączyć istniejący, nieużywany mechanizm `files`

**Problem:** pliki są tworzone z zamkniętej listy nazw zamiast powstawać automatycznie.

**Dowód:** `orchestrator.py:287-319` **już** obsługuje `files: [{filename, content}]` — zapisuje dowolną ścieżkę, tworzy katalogi nadrzędne, ma zabezpieczenie przed path traversal (`str(f_dest).startswith(workspace)`). Jednocześnie `grep -l '"files"' adk/agents/**/*.md` → **brak**. W całym przebiegu 01 agenci zwrócili `ast_edits`, `source_code`, `test_code`, `csv_content`, `plot_script` — `files` ani razu.

**Zmiana:** udokumentować `files` jako **preferowany** kształt wyjścia w promptach builderów; usunąć bramkę `node_path.endswith(".py")` z `:334`; zachęcić w promptach do wielu małych plików zamiast monolitu.

**To jest tańsze wdrożenie §9 pkt 9 z Audytu I** („zezwolić na węzły podkatalogowe, np. `src/model.py`") — mechanizm zapisu wielu plików w podkatalogach jest już napisany i przetestowany ścieżką path-traversal guard, brakuje tylko promptów i zdjęcia bramki.

**Kryterium weryfikacji:** builder, który zwróci `files` z trzema plikami, w tym jednym nowym nieobecnym w hipergrafie, powoduje powstanie trzech plików i trzech węzłów.

**Rozmiar:** mały w kodzie, średni w promptach. **Ryzyko:** niskie.

**Uwaga:** P2 bez P1 da pliki, których nie da się potem naprawić. Robić razem.

### P3. Sygnatura błędu = `(plik, kod reguły, lokalizacja)` + zbiór widzianych

**Problem:** dwa niezależne defekty bezpiecznika.

**Dowód:** `:72` dosłowny tekst; `:2692` maskuje tylko cyfry; `run_evolution = ... evo_signature != last_evo_signature` porównuje **wyłącznie z poprzednią** sygnaturą, więc oscylacja A→B→A→B przechodzi za każdym razem.

**Zmiana:** sygnatura normalizowana do `plot_results.py:F841` (ścieżka + kod reguły; dla pytest: ścieżka + typ wyjątku + nazwa testu); `seen: set[str]` zamiast `last_evo_signature`; drugie wystąpienie tej samej sygnatury = eskalacja, trzecie = stop z diagnozą wskazującą plik.

**Relacja do Audytu I §5.2:** tam problemem była gilotyna („identyczna sygnatura w generacji 1 = koniec"). Poluzowanie limitów załatwiło tamten objaw, ale sygnatura została dosłowna, więc teraz nie rozpoznaje powtórzenia. P3 naprawia samą definicję sygnatury, nie limit.

**Kryterium weryfikacji:** test — sekwencja F841 na `width`, `bars`, `plot_df` w tym samym pliku daje **jedną** sygnaturę i przerywa pętlę po 2 cyklach, nie po 4 generacjach.

**Rozmiar:** ~15–25 linii. **Ryzyko:** niskie.

**To jest pozycja z największym zwrotem w całym planie — sama odbiera 71% czasu przebiegu.**

### P4. Walidacja schematu wyjścia agenta zamiast zgadywania 45 aliasów

**Problem:** `_materialize_workspace_artifact` zgaduje **45 różnych nazw kluczy** (`content` x14, `title` x9, `text` x6, `code` x6, `body` x5, `section_content`, `markdown`, `artifact`, `action_code`, `payload`…). Complexity 78, 240 instrukcji, 69 gałęzi w jednej funkcji. I mimo tego gubi poprawne wyjście (§II.2 pkt 5).

**Zmiana:** jeden zadeklarowany schemat na rolę agenta; odpowiedź niezgodna ze schematem to **błąd walidacji z komunikatem zwrotnym do agenta**, nie zagadka do rozwiązania parserem. Aliasy zostawić wyłącznie tam, gdzie telemetria potwierdza użycie (`ast_edits`, `source_code`, `test_code`, `csv_content`, `plot_script`, `sections`, `files`).

**Kryterium weryfikacji:** `_materialize_workspace_artifact` schodzi poniżej 120 LOC i complexity 15; żadna odpowiedź zgodna ze schematem nie jest porzucana po cichu.

**Rozmiar:** duży (−~200 LOC). **Ryzyko:** średnie — wymaga równoległej aktualizacji promptów.

### P5. Zero cichych porzuceń

**Problem:** trzy niezależne miejsca, w których system gubi informację bez śladu.

| miejsce | obecnie | docelowo |
|---|---|---|
| `orchestrator.py:334` | agent zwrócił kod, nic nie zapisano, brak logu | jeśli odpowiedź zawiera treść i `materialized_any == False` → błąd zadania |
| `ref_compiler.py:113` | usuwa wskaźnik, zwraca licznik, nikt nie czyta | `removed > 0` → błąd walidacji symbolicznej, nigdy cichy PASS |
| `orchestrator.py:2679` | `except Exception: print(ostrzeżenie)` w szybkiej naprawie kontraktu, bez zapisu | zapis do `remediation_errors`, jak poprawnie robi `:2893` |

**Kryterium weryfikacji:** nie istnieje ścieżka, w której `thesis.md` ma dziurę po wyciętym wskaźniku, a `symbolic_auditor` zwraca `PASS`.

**Rozmiar:** mały. **Ryzyko:** niskie. Uwaga: po tej zmianie przebiegi, które dziś „przechodzą", zaczną jawnie failować — to jest cel, nie regresja.

### P6. Ustalenia krytyków wchodzą do kolejki albo dostają jawny WONTFIX

**Problem:** `_tasks_from_audit` zamienia na pracę tylko 4 klasy wyzwalaczy: błędy pytest, brakujące rozdziały, błędy symboliczne i `trigger_issues` **wyłącznie gdy tekst zawiera pdf/tectonic/latex** (`:2074`).

**Dowód:** 5 merytorycznych ustaleń `redteam_critic_guard` z `validation_report.json` (brak liczb w zdaniach, 12,6% remisów opisane jako „wysoki odsetek", rozdział 6 twierdzący brak powtórzeń, gdy `core.py` robi 50) wygenerowało **zero zadań**. Zapisano je do `failure_ledger.json` i kontekstu HITL, po czym porzucono. `redteam_critic_guard` spalił 24 wywołania / 1 675 s na ustalenia bez odbiorcy.

**Zmiana:** każde ustalenie dostaje ID i albo zadanie, albo jawną decyzję `WONTFIX` z uzasadnieniem w raporcie. Brak trzeciej możliwości.

**Kryterium weryfikacji:** suma (zadania + WONTFIX) == liczba ustaleń w `validation_report.json` dla każdego cyklu.

**Rozmiar:** mały. **Ryzyko:** niskie.

### P7. Przestać ucinać treść wkładaną do promptu

**Problem:** ustalenia są przycinane, zanim agent je zobaczy, więc nie wiadomo, co jest nie tak.

**Dowód:**
```
experiment_err[:4000]        orchestrator.py:854
issues_summary[:800]         orchestrator.py:2651   <-- 5 ustaleń redteamu przekracza 800 znaków
defense_issues[:800]         orchestrator.py:2999
trigger_text[:1500]          orchestrator.py:2082
symbolic_errors[:12]         orchestrator.py:1906
target_excerpt[:1500]        orchestrator.py:655
re.sub(r"\d+","#", i)[:300]  orchestrator.py:2692   <-- dodatkowo psuje sygnaturę (P3)
```

**Zmiana:** limity wyrażone w tokenach i liczone względem realnego budżetu (max prompt w przebiegu 01 to 20 239 tok. przy `num_ctx=32768` — jest zapas ~12 tys. tokenów); przy przekroczeniu budżetu **wybór**, które ustalenia wysłać, a nie ucięcie w połowie zdania; w logu zawsze `pokazano N z M ustaleń`.

**Osobno (konsola):** cięcie 25 linii w `llm.py:671-680` zostaje, ale jako konfigurowalne (`HARNESS_VERBOSE_PROMPT_LINES`), bo pełne prompty i tak są w `llm_interactions.jsonl`.

**Kryterium weryfikacji:** żadne ustalenie nie dociera do agenta przycięte w środku zdania; log drukuje stosunek pokazanych do znalezionych.

**Rozmiar:** mały. **Ryzyko:** niskie.

### P8. Typowanie węzłów: `authored` vs `derived`, i krawędź „produkuje"

**Dlaczego to jest warunek wykonalności P1 pkt 2.** Wymóg „każdy węzeł ma krawędź" da się spełnić na dwa sposoby i jeden z nich jest szkodliwy:

- **źle:** sierotę dowiązać do krawędzi zbiorczej („wszystko z wszystkim"). Wtedy `blast_radius` każdego pliku obejmuje cały projekt, `select_model_tier` zawsze zwraca LRM, a `contract_check` sprawdza relacje, których nie ma. Odtwarzamy „kozła ofiarnego `core.py`" z Audytu I §4.4 w nowej formie — tylko że teraz każdy plik jest kozłem.
- **dobrze:** uznać, że sierota nie jest plikiem bez relacji, lecz plikiem, którego relacji **nie umiemy jeszcze wyrazić**. `thesis.compiled.md` nie jest niezależny od `thesis.md` — on z niego *powstaje*. `comparison_chart.png` powstaje z `plot_results.py`. `results.csv` powstaje z `core.py`. Brakuje nam typu krawędzi, nie krawędzi.

**Zmiana:**
1. **Typ węzła** w `nodes[v]`: `"kind": "authored" | "derived"`.
   - `authored` — źródło prawdy, agent może i ma prawo edytować: `.py`, `.md`, `.tex`, `.bib`.
   - `derived` — artefakt wytworzony przez uruchomienie kodu, agent **nigdy** nie edytuje go bezpośrednio: `results.csv`, `figures/*.png|pdf`, `thesis.compiled.md`, `thesis.pdf`, `logs/*`.
2. **Nowy typ krawędzi `produces`** w `edge_meta`: `{"kind": "produces", "producer": "<węzeł authored>"}`. Wyprowadzana deterministycznie, bez LLM:
   - zapis do pliku w kodzie (`csv_out_path`, `savefig`, `to_csv`, `write_text`) → krawędź `producer -> artefakt`,
   - kompilacja `thesis.md -> thesis.compiled.md -> thesis.tex -> thesis.pdf` → łańcuch krawędzi z `thesis_publisher`,
   - fallback, gdy producenta nie da się wyprowadzić statycznie: artefakt dziedziczy producenta po tym, który go nadpisał w `_materialize_workspace_artifact` (ta informacja jest już dostępna w miejscu zapisu).
3. **Zakaz kierowania zadania na węzeł `derived`.** To jest jednocześnie naprawa osobnego błędu z przebiegu 01: zadanie `Q4_PLOT_FIX` miało `target_node: v3` = `results.csv`, czyli **agent został wysłany do ręcznej edycji pliku wynikowego**. Poprawny cel to producent (`core.py` lub `plot_results.py`), a `results.csv` ma zostać zregenerowany przez uruchomienie kodu. Dziś `validation_report.json` z 01 zawiera dosłownie `"failed_file": "results.csv"` — i to jest bezsensowny cel naprawy.
4. **Zakres plików w niezmienniku.** Nie każdy bajt na dysku ma być węzłem. Poza zakresem: `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, vendorowane klasy LaTeX (`IEEEtran.cls`, `ThesisPLodz.cls` — 276 KB i 12 KB cudzego kodu), pliki tymczasowe. W zakresie: wszystko, co agent wytworzył lub co wchodzi do pracy. Zakres musi być **jawną listą regułową w jednym miejscu**, nie zbiorem `in`-ów rozsianym po narzędziach.
5. **Sierota = błąd planowania, nie stan.** Węzeł `authored` o `degree == 0` po syncu oznacza plik, którego nic nie importuje, nic nie cytuje i który nic nie produkuje. To pytanie „po co ten plik istnieje?" i powinno trafić do walidacji jako blokujące, a nie zostać przemilczane jako `degree: 0`.

**Kryteria weryfikacji:**
- każdy węzeł ma `kind` i `degree >= 1`,
- `thesis.compiled.md` ma krawędź `produces` od `thesis.md` (dziś: sierota w zasianej macierzy),
- `plot_results.py` ma krawędź do `figures/comparison_chart.png` i do `results.csv`,
- żadne zadanie w `task_queue.json` nie ma `target_node` typu `derived`,
- `validation_report.json` nigdy nie wskazuje `failed_file` typu `derived` jako celu naprawy.

**Rozmiar:** średni — dotyka `hypergraph_sync.py`, `complexity_router.py`, `_tasks_from_audit`, `_materialize_workspace_artifact`. **Ryzyko:** średnie. **Zależność:** wymaga P1 pkt 1 (bez odblokowania syncu nie ma czego typować).

**Pytanie otwarte przeniesione do Q5.**

### P9. Rozdzielić walidację formy od narzucania treści

**Doprecyzowane po uwadze recenzenta:** znaczniki symboliczne i walidacja **zostają i mają być mocniejsze**. Znika natomiast jakiekolwiek narzucanie, *jakie* parametry i *jakie* wskaźniki mają istnieć. To dwie różne rzeczy, dziś pomieszane w jednym mechanizmie.

| | **kontrakt formy — ZOSTAJE, wzmocnić** | **kontrakt treści — USUNĄĆ** |
|---|---|---|
| parametry | każdy parametr wpływający na wynik jest zadeklarowanym symbolem modułu | *że* ma istnieć `EPISODES` / `ALPHA` / liczba epok |
| metryki | każda liczba w pracy pochodzi z rozwiązywalnego wskaźnika do pliku | *które* metryki mają być mierzone |
| spójność | zadeklarowane = użyte = zmierzone = zacytowane | nazwy symboli i kolumn |
| baseline | porównanie jest opisane i uzasadnione w pracy | *z czym* trzeba się porównać |

**Niezmiennik (kontrakt formy):**

> 1. Każdy parametr wpływający na wynik eksperymentu jest **zadeklarowany jako symbol modułu** w pliku konfiguracyjnym — nigdy jako domyślny argument funkcji ani literał w ciele kodu.
> 2. Każda liczba i każde twierdzenie ilościowe w pracy wskazuje **symbol lub kolumnę odczytaną z pliku** — nigdy skopiowaną z przykładu w prompcie. Liczba wskaźników wyciętych jako nierozwiązywalne musi być **zero** (por. P5).
> 3. **Domknięcie:** każdy zadeklarowany parametr jest przez kod używany, każda kolumna w CSV jest przez kod produkowana, każda wyprodukowana metryka jest w pracy zacytowana albo jawnie wymieniona jako niewykorzystana. Żadnej konfiguracji-sieroty, żadnej metryki-sieroty.
> 4. **Zbiór parametrów i zbiór metryk należą do systemu.** Harness nie zna ich nazw, liczby ani znaczenia — sprawdza wyłącznie punkty 1–3 i 5.
> 5. **Prerejestracja:** system deklaruje w `academic_blueprint.json` swój zestaw metryk, baseline'ów i kryterium sukcesu **przed** uruchomieniem eksperymentów. Harness porównuje deklarację z tym, co faktycznie zmierzono i opisano; zmiana po zobaczeniu wyników jest dozwolona, ale musi być odnotowana i uzasadniona w pracy.

Punkt 5 jest ceną punktu 4. Jeśli system wybiera metryki sam i może je wybrać *po* zobaczeniu wyników, to zawsze „osiągnie sukces", bo dobierze metrykę pod wynik. Prerejestracja znosi to bez narzucania nazw: wolność w doborze, obowiązek zadeklarowania z góry. Jest to standardowa praktyka naukowa, a nie dodatkowe obciążenie — i jednocześnie systemowa odpowiedź na „AI fluff", który dziś wykrywa ręcznie redteam.

**Dowód obecnego stanu:** §II.2.4 (a)–(e), §II.2.5.

**Zmiana — pkt 1 jest techniczny i natychmiastowy, pkt 2–7 to zdejmowanie narzuceń:**
1. **Naprawić `available_ast_symbols` i `available_csv_columns`** (`orchestrator.py:695-696`) — dereferencja o poziom niżej. Symbole: płaska lista `{plik}:{symbol}` z `exports[plik]["variables"|"functions"|"classes"]`. Kolumny: `csv_schemas[plik]["columns"]` i `["row_selectors"]`, dla **każdego** CSV w grafie, nie tylko dla twardo wpisanego `"results.csv"`. **Dwie linie — i bez nich kontrakt formy jest niewykonalny, bo pisarz nie ma skąd wziąć prawdziwych nazw.**
2. **Usunąć z promptów zadań dyktowane wartości i nazwy** (`code_fixtures.py:9`, `tasks.py`). Zamiast „define ALPHA = 0.2, GAMMA = 0.95, EPSILON = 0.1, EPISODES = 500" — opis celu badania i zjawiska, bez listy parametrów. Dobór zestawu parametrów jest częścią zadania inżynierskiego, nie jego warunkiem wstępnym.
3. **Usunąć z promptów zadań dyktowane wskaźniki** — `\ref_ast{config.py:EPISODES}` i `\ref_csv{results.csv:win_rate}` w treści zadania wymuszają nazwy symboli i format CSV. Zadanie mówi, *co* ma być udokumentowane, nigdy *jakim identyfikatorem*.
4. **Wymusić deklarację: żaden parametr liczbowy w domyślnym argumencie.** Reguła deterministyczna, bez LLM: AST pliku, każdy `arg.default` typu `Constant(int|float)` w funkcji publicznej to błąd kontraktu z komunikatem „przenieś do pliku konfiguracyjnego i wskaż symbolem". Wyłapuje `n_runs=50` i `seed=42` z `core.py:133`. **To jest kontrakt formy — nie mówi, jakie parametry mają być, tylko gdzie mają być zadeklarowane.**
5. **Dodać kontrolę domknięcia** (pkt 3 niezmiennika): symbol w konfiguracji nieużywany przez kod → ostrzeżenie; kolumna w CSV niezacytowana w pracy → ostrzeżenie; twierdzenie ilościowe bez wskaźnika → błąd. Deterministycznie, AST plus regex, bez LLM.
6. **Usunąć `expected_symbols`, `expected_csv_columns` i `acceptance_criteria`** z `tasks.py` (dziś martwe, patrz D6). Nie zamieniać ich na „kontrakt ról" ani na bramę punktową — jedno i drugie byłoby narzucaniem treści innymi słowami. Kryterium zaliczenia to kontrakt formy z tego punktu planu, a nie próg liczbowy wpisany przez nas (rozstrzygnięte w Q6).
7. **Usunąć zaszyte `seed=42` z tekstu metodologii** (`research_recon.py:69,118,393`) — twierdzenie o determinizmie musi pochodzić ze wskaźnika do kodu, nie ze stałej w harnessie.

**Kryteria weryfikacji:**
- `available_ast_symbols` zawiera `config.py:ALPHA` … `core.py:train_and_evaluate`, a nie `['config.py','core.py']`,
- `available_csv_columns` zawiera realne kolumny, a nie `['columns','row_selectors']`,
- licznik wskaźników wyciętych przez `strip_dangling_symbolic_tags` = 0,
- brak liczbowych domyślnych argumentów w funkcjach publicznych; `n_runs` i `seed` są symbolami pliku konfiguracyjnego,
- **dwa przebiegi tego samego zadania mogą zadeklarować różne zestawy parametrów i różne metryki, i oba przechodzą walidację** — to jest właściwy test tej zmiany,
- `academic_blueprint.json` zawiera prerejestrację (metryki, baseline'y, kryterium) zapisaną przed pierwszym uruchomieniem eksperymentu, a raport końcowy porównuje ją z wynikiem.

**Rozmiar:** pkt 1 dwie linie; pkt 4–5 ~60 linii nowych kontroli; pkt 2–3, 6–7 to edycje promptów, fixtur i specyfikacji. **Ryzyko:** średnie — zmienia charakter benchmarków z „odtwórz podaną konfigurację" na „zaprojektuj badanie pod cel", co jest trudniejsze i może obniżyć zdawalność, zanim ją podniesie. **Zależność:** pkt 1 niezależny; pkt 2–3, 6 wymagają rozstrzygnięcia Q6; pkt 6 powiązany z P10.

### P10. Profil domeny nie może być katalogiem `if`-ów z domyślnym kółko i krzyżyk

**Problem:** `research_recon._detect_domain_profile` narzuca metryki, baseline'y, zbiory danych **i strukturę rozdziałów** na podstawie dopasowania podciągu, a nierozpoznany temat dostaje po cichu profil `01_rl_tictactoe`. Dowód i konsekwencje: §II.2.5.

**Zmiana:**
1. **`standard_metrics` i `canonical_baselines` przestają być wejściem, a stają się wyjściem** — proponuje je `background_researcher`/`sota_researcher` na podstawie przeczytanej literatury, a `academic_blueprint.json` zapisuje je jako prerejestrację (P9 pkt 5). Harness nie wie z góry, czym jest `f1_score` ani `win_rate`.
2. **Katalog zostaje wyłącznie jako fixture trybu `mock`**, jawnie oznaczony i nieosiągalny dla providera `ollama`/`gemini`. Dziś nie ma żadnej bramki na provider.
3. **Fallback bez warunku znika.** Brak rozpoznanej domeny to stan legalny: profil pusty, a planner i badacz mają go wypełnić. Nigdy cudza metodologia w zastępstwie.
4. **`common_structural_patterns` (spis treści) wyprowadzany z typu dokumentu i wymagań uczelni lub wydawcy, nie z domeny tematu.** Liczba i rola rozdziałów pracy inżynierskiej jest własnością szablonu; ich *treść* należy do tematu.

**Kryterium weryfikacji:** prompt na temat, którego nie ma w katalogu (np. „kompresja modeli językowych metodą destylacji"), nie generuje blueprintu z `domain: Reinforcement Learning` ani z metrykami `win_rate/draw_rate/loss_rate`; `standard_metrics` w blueprincie pochodzi z wywołania badacza, a nie ze stałej.

**Rozmiar:** średni — `research_recon.py` ma 465 linii, z czego ~110 to sam katalog. **Ryzyko:** średnie — po usunięciu katalogu jakość spisu treści zaczyna zależeć od badacza literatury, a nie od gotowej odpowiedzi; to jest intencja, ale obniży powtarzalność benchmarków (patrz Q6).

---

## II.4. Dług techniczny `orchestrator.py` (D1–D6)

Plik: **3200 linii**. Pięć funkcji = **2354 linie = 74% pliku**:

```
run()                             L2192   1009 LOC   C901 83, 400 instrukcji, 90 gałęzi
_normalize_and_heal_task_plan()   L1403    478 LOC   C901 52, 167 instrukcji, 55 gałęzi
_materialize_workspace_artifact() L262     356 LOC   C901 78, 240 instrukcji, 69 gałęzi
_run_verification_step()          L802     272 LOC   C901 38, 119 instrukcji, 40 gałęzi
_run_evolution_step()             L1088    239 LOC   C901 40, 116 instrukcji, 38 gałęzi
```

Zagnieżdżenie do poziomu 11; 1113 linii na poziomie 5 lub głębiej.

### D1. `run()` to maszyna stanów przebrana za funkcję

Trzy niemal identyczne bloki 13-linijkowe wołają `_rebuild_queue` (`:2968`, `:3132`, `:3151`) — niespójnie, raz `'stop'`, raz `"stop"`. Dwie pętle naprawcze (`while retry` 2619-2922, `while defense` 2995-3124) robią to samo w innej kolejności.

**Zmiana:** `_handle_rebuild(report, gen, sig) -> tasks | Stop` (−~26 LOC); wspólny `_repair_cycle(task, report)` (−~120 LOC); wyjęcie fazy planowania 2192-2560 do `_plan_phase()`.

**Kryterium:** `run()` < 500 LOC, complexity < 25; zachowanie bez zmian (te same bramki, te same statusy wyjściowe).

### D2. Martwy kod `updated_pending_tasks` + latentny bug `t_id`

Blok `:2775-2822` (~47 LOC + warunkowe wywołanie `task_critic_guard`) obsługuje klucz, o który **żaden prompt nie prosi**:

```
remediation_planner: 48 wywołań -> z updated_pending_tasks: 0 -> z surgical_tasks: 48
grep updated_pending_tasks adk/agents/planning/remediation_planner.md -> brak
```

W tym martwym kodzie siedzi błąd przesłonięcia zmiennej:

```python
t_id = str(task.get("task_id", f"T{idx + 1}"))   # :2574  — bieżące zadanie
...
t_id = str(pending_t.get("task_id", ""))         # :2786  — nadpisuje zewnętrzne t_id
```

`t_id` jest potem używane w `:2902`, `:2927`, `:2947` oraz — w następnej iteracji `while` — w `:2654` (`remediation_directive`: „w zadaniu {t_id}") i `:2665` (`task_id: f"{t_id}_CONTRACT_FIX"`). Po wejściu w tę gałąź log twierdzi „ZADANIE X ZATWIERDZONE" o zadaniu, którego nie weryfikowano, a **prompt naprawczy nazywa agentowi złe zadanie** — ta sama klasa błędu co P1.

**W przebiegu 01 nie wystrzeliło (0/48) — jest latentne.** Dopisanie `updated_pending_tasks` do promptu plannera uzbroi je natychmiast.

**Zmiana:** usunąć gałąź (−47 LOC). Jeśli funkcja jest potrzebna, zaimplementować ją od nowa po P1, z własną zmienną.

### D3. „Healing" to cichy override

`_normalize_and_heal_task_plan` (478 LOC) nie leczy planu, lecz dosnapowuje decyzje LLM do whitelisty — bez logowania, że decyzja agenta została nadpisana. Dwie kopie tej samej whitelisty (`:1471`, `:2805`).

**Zmiana:** znika razem z P1. Każde nadpisanie decyzji agenta musi zostawiać wpis w logu: `decyzja agenta X -> nadpisana na Y, powód Z`.

### D4. Sprzątanie z ruffa

```
F401 adk/orchestrator.py:42   iter_workspace_python_files — nieużywany import
F841 adk/orchestrator.py:629  matrix_data — przypisana, nieużywana
F841 adk/orchestrator.py:818  node_meta   — przypisana, nieużywana
BLE001 x7 (groźny: :2679, patrz P5)
```

Plik, który przez 3 godziny i 7 603 s inferencji egzekwował F841 na wygenerowanym kodzie, sam ma dwa F841. **Linter musi obowiązywać kod systemu, nie tylko kod produkowany przez system** — dopisać `adk/` do tej samej bramki CI co workspace.

### D5. Wspólny workspace między benchmarkami

`orchestrator.py:108` `self.workspace_dir = self.adk_root / "workspace"` i `runner.py:203` `sandbox_root = bench_out_root / "_evolved_adk_state"` są **wspólne dla wszystkich zadań**.

**Dowód:** `_evolved_adk_state/workspace/` zawiera dziś dane benchmarku 02 (`precision/recall/f1_score/false_alarm_rate` w `plot_results.py`, `thesis.md` skrócony do 2143 B). Artefakty 01 zostały nadpisane przez kolejne zadanie. Dodatkowo `_workspace_module_stems()` skanuje ten wspólny katalog, więc plik z 02 może zamaskować brakującą paczkę w 01.

**Zmiana:** sandbox per zadanie: `_evolved_adk_state/<task_id>/workspace`.

**Kryterium:** po przebiegu obu benchmarków artefakty 01 są nietknięte.

### D6. Trzy martwe pola kontraktu w `benchmarks/tasks.py`

`expected_symbols`, `expected_csv_columns` i `acceptance_criteria` są zadeklarowane (`:82-84`) i wypełnione w czterech specyfikacjach zadań (`:136-139`, `:180-182`, `:226-229`, `:268-271`) — i **nigdy nieczytane**. Nie ma ani jednego odczytu w `adk/`, `main.py` ani w runnerze. Benchmark deklaruje warunki zaliczenia i ich nie ocenia.

Koszt tego w przebiegu 01 jest konkretny: `acceptance_criteria={"min_win_rate_proposed": 0.70}` wobec faktycznego `win_rate 0.57988` → kryterium niespełnione, a `benchmark_summary.json` raportuje `COMPLETED`. Mamy zadeklarowaną poprzeczkę, ustawioną nieosiągalnie przez podyktowany `EPISODES = 500` (§II.2.4 b), i nigdy niesprawdzoną.

**Zmiana (rozstrzygnięta, patrz Q6 i §II.10): usunąć wszystkie trzy pola.** Nie wpinamy ich w raport — to byłoby wymaganie od systemu liczb wymyślonych przez nas. Benchmark nie porównuje przebiegów i nie punktuje wyniku merytorycznego; jego kryterium to przejście całej ścieżki i wewnętrzna spójność pracy (kontrakt formy z P9).

Wycofuję własną wcześniejszą rekomendację „wpiąć w raport jako PASS/FAIL" — wynikała z błędnego założenia, że benchmark jest instrumentem pomiarowym.

**Kryterium:** `tasks.py` nie zawiera ani jednego progu liczbowego dotyczącego wyniku merytorycznego; `benchmark_summary.json` raportuje przejście ścieżki i wyniki kontraktu formy, nie ocenę metryk badania.

**Łącznie D1–D4: około −600 linii z 3200, bez utraty funkcji. D6 to 3 usunięte pola plus ich użycia w czterech specyfikacjach.**

---

## II.5. Błędy warstwy ewolucji (E1–E7)

### Co działa — nie ruszać

Zatruwanie promptu opisane w Audycie I §5.6 **zostało opanowane**. Konsolidacja trzyma rozrost w ryzach — po 32 wpisach porażek i 6 kompakcjach:

```
seed_coder   3825 -> 5314 B  (+39%)
seed_tester  3708 -> 5411 B  (+46%)
seed_writer 10096 -> 10761 B (+7%)
```

`DEFAULT_COMPACTION_THRESHOLD = 4` i `prompt_consolidator` robią robotę; powtórzone `- **RULE**:` z 11-08 nie występują. Blokada mutacji agentów typu `guard` (`"guard" in path.stem` → `rejected`) też jest słuszna: krytyk, którego można zmutować, przestaje być krytykiem. **Żadna pozycja poniżej nie dotyczy tych dwóch mechanizmów.**

### E1. Pranie decyzji

`:1136-1150`: gdy `action == "INSTALL_DEPENDENCY"`, a `pkg_name` wyjdzie pusty lub trafi w moduł z workspace, `if` nie zwraca — kontrola **spada na dno funkcji, do MUTATE_AGENT**. Zwracany słownik mówi `"action": "MUTATE_AGENT"`, więc wywołujący i `evolution_history.json` zapisują mutację jako podjętą decyzję. To samo dla każdej nierozpoznanej akcji — nie ma gałęzi `else`.

**Zmiana:** jawne `else: return {"action": "UNKNOWN", "requested": action}` + zapis do historii. Decyzja architekta nigdy nie zamienia się po cichu w inną decyzję.

### E2. Reguła-wypełniacz

`:1304`: `raw_rule = decision_out.get("rule", "Always preserve AST signature compatibility and symbolic pointer validity.")`. Gdy model nie poda reguły, do promptu trafia na stałe generyczne zdanie o zerowej treści informacyjnej (jest w ledgerze 01). Mutacja bez informacji to czysty koszt tokenów do końca przebiegu.

**Zmiana:** brak reguły = brak mutacji. Zamiast wypełniacza — zapis `MUTATION_SKIPPED_NO_RULE`.

### E3. Reguły nieuogólnialne

`suggested_rule` przekazywany architektowi to `remediation_directive` — tekst *incydentu* („Poprzednio nie zadziałało: …; Zrób to: w zadaniu T1 na węźle v1 …"), a `_run_evolution_step` mapuje `suggested_rule` → `rule`, gdy model nie da swojej. Efekt w `failure_ledger.json`:

```
3x "Unikaj niezgodności sygnatur wykrytych w zadaniu T1"
1x "Preserve strict AST, CSV and symbolic reference parity in task T1 (v1)."
1x "Preserve strict AST, CSV and symbolic reference parity in task T3 (v3)."
```

Agent dostał **trwałą** regułę o zadaniu `T1`, które nigdy więcej nie zaistnieje.

**Zmiana:** filtr odrzucający reguły pasujące do `\b(T\d+|v\d+|Q\d+|zadani\w*|task \w?\d)\b`. Reguła zawierająca ID zadania, numer węzła lub numer cyklu nie jest regułą, jest notatką.

**Kryterium:** żaden `injected_rule` w ledgerze nie zawiera identyfikatora zadania ani węzła.

### E4. Bezpiecznik ewolucji widzi tylko jeden krok w tył

Patrz **P3** — ta sama poprawka obsługuje oba miejsca (`:72` i `:2692`). Efekt w 01: 26 wywołań architekta na jedną nieużywaną zmienną.

### E5. Nadpisywanie wyboru architekta

`:1282-1285`:

```python
if target_mut_agent in ("seed_coder", "unknown", "") and failed_agent != "seed_coder":
    target_mut_agent = failed_agent
```

Jeśli architekt słusznie wskaże `task_planner`, a `failed_agent` to `seed_writer`, planner nigdy nie zostanie zmutowany. Warstwa 4 ma prawo wskazać winnego i heurystyka jej to prawo odbiera.

**Zmiana:** zaufać wskazaniu architekta, gdy wskazany agent istnieje w rejestrze i jest aktywny; heurystykę zostawić tylko dla wskazań nierozstrzygalnych, z wpisem do logu.

### E6. To, co zawiodło, nie jest promptem — **najgłębszy błąd**

System potrafi ewoluować **wyłącznie prompty**. W przebiegu 01 winowajcą był `_tasks_from_audit` — zwykły Python routujący po podciągach. Nie ma go w `agent_registry.json`, nie ma pliku `.md`, nie da się go zmutować ani podzielić. Architekt ewolucji, nie mogąc dotknąć przyczyny, 26 razy mutował prompty agentów, którzy nie mieli z nią nic wspólnego — i wpisał „strictly eliminate unused local variables (Ruff F841)" jako INVARIANT w Cycle 1 **i** Cycle 2 `seed_coder.md`. System uczył się objawu, bo przyczyna była poza jego zasięgiem.

To wyjaśnia, dlaczego ustalenia Audytu I przetrwały trzy dni: warstwa 4 nie ma mechanizmu, którym mogłaby zgłosić „błąd jest w harnessie, nie we mnie".

**Zmiana:** nowa akcja warstwy 4 — `REPORT_HARNESS_BUG(file, line, reason)`, która zatrzymuje przebieg i wskazuje plik źródłowy, zamiast degradować do MUTATE_AGENT. Przesłanka do jej użycia: ta sama sygnatura (P3) powtarza się po mutacji promptu, czyli mutacja nie ma wpływu na defekt.

**Kryterium:** przebieg, w którym ten sam błąd przeżywa 2 mutacje promptu, kończy się raportem o błędzie harnessu, nie bramką `QUEUE_REBUILD_EXHAUSTED`.

### E7. `pip install` z nazwy podanej przez LLM

`dependency_manager.py` wykonuje `uv pip install <nazwa>` do **żywego `.venv` projektu**, z jedynym zabezpieczeniem `re.sub(r"[^a-zA-Z0-9_\-\.\=\<\>\~\!]", "", ...)` (przepuszcza specyfikatory wersji). Do tego `:1152-1160` odpala „proactive self-healing" **przy każdym** kroku ewolucji, przed sprawdzeniem decyzji, bez `importlib.util.find_spec` — 26 kroków ewolucji to do 26 wywołań instalatora. Filtr modułów lokalnych działa, ale skanuje wspólny workspace (patrz D5).

**Ryzyko:** zhalucynowana nazwa modułu staje się instalacją z PyPI. Typosquatting na literówce modelu jest realny, nie teoretyczny.

**Decyzja (2026-11-11):** docelowo system miał chodzić w Dockerze, ale do czasu, gdy to powstanie, **instalacja do projektowego `.venv` zostaje**. Izolowane środowisko i allowlista są **odłożone**, nie odrzucone.

**Zmiana w zakresie tej iteracji — same rzeczy, które są czystym zyskiem bez Dockera:**
1. `importlib.util.find_spec` przed instalacją — jeśli moduł już się importuje, nie wołamy instalatora. Dziś nie ma tego sprawdzenia, więc 26 kroków ewolucji to do 26 wywołań `uv pip install` dla tej samej paczki.
2. **Usunąć proaktywną pętlę** (`orchestrator.py:1152-1160`), która instaluje przy każdym kroku ewolucji, przed sprawdzeniem decyzji architekta. Instalacja wyłącznie na jawną decyzję `INSTALL_DEPENDENCY`.
3. Zapisywać każdą instalację do `evolution_history.json` z nazwą paczki i wynikiem — żeby po przebiegu było widać, co system dociągnął do środowiska.

**Ryzyko rezydualne, przyjęte świadomie:** nazwa paczki pochodzi od modelu i trafia do `.venv` projektu. Punkty 1–2 redukują liczbę okazji, ale nie usuwają klasy ryzyka. Zamknie je dopiero izolacja środowiska.

---

## II.6. Kolejność wdrożenia

Kolejność wynika ze stosunku zwrotu do ryzyka, nie z numeracji.

Każda pozycja ma kryterium sprawdzalne **testem**, bo uruchamianie benchmarku nie jest moją częścią (Q10). Przebieg na modelu odpala recenzent po zakończeniu prac.

**Etap 0 — trzy linie, które odblokowują wszystko inne**
1. **P1 pkt 1** — zakres ścieżki w `hypergraph_sync.py` (filtr na ścieżce relatywnej, nie absolutnej). Dopóki sync wyklucza 100% workspace'u sandboxa, graf nie rośnie, a każda poprawka w routingu operuje na zamrożonych 6 węzłach.
   **Sprawdzalne testem:** workspace założony pod ścieżką zawierającą segment `benchmarks` dostaje węzły dla wszystkich plików. Wzrost liczby węzłów i rozkład `degree` to asercja w teście, nie obserwacja w logu.
2. **P9 pkt 1** — dereferencja `available_ast_symbols` i `available_csv_columns` (`orchestrator.py:695-696`). Dwie linie, które usuwają ogniwa 3–6 łańcucha z §II.2.4. Niezależne od wszystkiego innego.
3. **P1 — czyszczenie zasiewu** `adk/state/hypergraph_matrix.json` do pustych węzłów (konsekwencja Q2, §II.10). Bez tego każdy nowy przebieg startuje od sześciu zahardkodowanych węzłów mimo naprawionego syncu.

**Etap 1 — zatrzymać krwawienie (małe zmiany, duży efekt)**
4. **P3** — sygnatura + `seen`. ~15–25 linii, odbiera 71% czasu przebiegu.
5. **P11** — `ruff --fix` przed audytem, rozdział błędów blokujących od mechanicznych. Razem z P3 domyka pierwotną patologię przebiegu 01.
6. **P5** — zero cichych porzuceń. Po tym awarie są widoczne, zamiast udawać sukces.
7. **D4** — konfiguracja lintera obowiązująca także `adk/` (bez CI, Q11) plus trzy znalezione usterki.
8. **D6** — usunąć trzy martwe pola kontraktu z `tasks.py`.

**Etap 2 — usunąć przyczynę (rdzeń)**
9. **P1 pkt 2–7 + P8 + P2 razem** — niezmiennik hipergrafu, typowanie węzłów i adresowalność plików. Jedno przedsięwzięcie: P8 bez P1 nie ma czego typować, P2 bez P1 tworzy pliki, których nie da się naprawić, a P1 pkt 2 bez P8 wymusza krawędzie będące szumem.
10. **P14** — entrypoint deklarowany w planie, wołany bez argumentów. **Warunek sensu P2**: bez tego agent tworzy wiele małych plików, których eksperyment nie odpali.
11. **P9 pkt 4–5** — zakaz liczbowych domyślnych argumentów i kontrola domknięcia; `n_runs` i `seed` jako symbole konfiguracji.
12. **P12** — stała schema tidy CSV i selektor złożony we wskaźnikach.
13. **D5** — sandbox per zadanie.
14. **D2** — usunięcie martwego kodu i latentnego buga `t_id`.

**Etap 3 — dowożenie zamiast zawieszania**
15. **P15** — praca z jawnymi dziurami zamiast `HITL_PAUSED`, usunięcie `break` zabijającego kolejkę. Po tym etapie przebieg zawsze kończy się artefaktem.
16. **P6, P7** — ustalenia krytyków jako zadania albo WONTFIX; limity treści liczone w tokenach.

**Etap 4 — odchudzenie i higiena decyzji**
17. **P4** — schemat wyjścia agenta (−~200 LOC).
18. **P13** — mock jako test zachowania; fixtury chudną **dopiero po** powstaniu odpowiadających im asercji w testach.
19. **D1 + D3** — refaktor `run()` i usunięcie whitelisty (−~150 LOC).
20. **E1, E2, E3, E5** — higiena decyzji ewolucyjnych (~20–40 linii łącznie).
21. **E7** — `find_spec`, usunięcie proaktywnej pętli instalatora, zapis do historii.

**Etap 5 — zdjęcie narzuceń**
22. **P9 pkt 2–3, 6–7 + P10** — zdjęcie dyktowanych wartości, wskaźników, metryk, baseline'ów i profilu domeny. Na końcu, bo zmienia charakter zadań benchmarkowych i najtrudniej to odkręcić.
23. **E6** — `REPORT_HARNESS_BUG`. Ma sens tylko wtedy, gdy P3 poprawnie rozpoznaje powtórzenie.

**Bramka między etapami:** `pytest` zielony plus testy zachowania z mockiem (P13) dla pozycji danego etapu. §II.7 jest **instrukcją dla przebiegu recenzenta** — czego szukać w logach i z czym porównać — nie moim krokiem.

**Pozycje z Audytu I pozostające otwarte i nieobjęte tym planem:** hierarchiczna dekompozycja zadań (§7, WBS `T1 -> T1.1`), lokalna pętla składniowa (§5.4), sanitizacja `\\[cite]` dla XeTeX (§6.1), rotacja logów (§6.4), złagodzenie lintera dla testów (§9 pkt 6). Nie wygasły — po prostu nie mam dla nich świeżych dowodów z przebiegu 11-11 (patrz §II.9).

**Pozycja z Audytu I wciągnięta do zakresu po decyzji Q9:** zagłodzenie kolejki (§5.1) — `break` zabijający resztę kolejki jest usuwany w P15 pkt 3, bo bez tego nie da się dowieźć pracy z dziurami.

**Pozycja z Audytu I częściowo zrealizowana:** uniwersalne punkty wejścia eksperymentu (§9 pkt 9) — odkrywanie entrypointu już istnieje, zostało ograniczenie do płaskiej listy modułów i wstrzykiwanie `seed=42` oraz `"results.csv"`, patrz §II.2.4 (f). Domknięcie tego jest warunkiem sensu P2 i czeka na decyzję o sposobie deklarowania entrypointu.

---

## II.7. Linia bazowa do porównań (przebieg z 2026-11-11)

| metryka | wartość |
|---|---|
| czas zegarowy | 3h 00m (11:48:46 → 14:48:00 UTC) |
| wywołania LLM | 318 (`qwen3.6:35b` x221, `gemma4:e2b` x97) |
| tokeny | 1 835 575 prompt / 205 465 completion |
| czysta inferencja | 10 729 s (~99% zegara) |
| udział jednego błędu F841 | 189/318 wywołań (59%), 7 603/10 729 s (71%) |
| wpisy w `failure_ledger` | 32, kompakcje 6, cykle architektury 3 |
| stan końcowy | `GATE_QUEUE_REBUILD_EXHAUSTED`, generacja 4, `validation_report: FAIL` |
| `thesis.pdf` | **nie powstał** |
| dziury w tekście po wyciętych wskaźnikach | 3 (`thesis.compiled.md`: 117, 194, 249) |

Rozkład czasu po agentach (sekundy): `seed_coder` 2794,6 · `seed_writer` 1928,5 · `redteam_critic_guard` 1675,1 · `remediation_planner` 1270,5 · `seed_tester` 1260,7 · `evolution_architect` 704,1 · `code_auditor` 666,4 · `symbolic_auditor` 175,9 · `task_planner` 104,7 · `background_researcher` 71,0 · `prompt_consolidator` 68,5 · `task_critic_guard` 8,9.

**Do czego ta tabela służy:** wyłącznie jako diagnostyka dla nas na czas naprawiania harnessu — żeby po wdrożeniu P3 dało się sprawdzić, czy te 71% czasu faktycznie wróciło do pracy merytorycznej. Nie jest to kryterium zaliczenia benchmarku ani tabela porównawcza przebiegów (Q6).

**Sygnał, że etap 2 zadziałał:** ta sama sygnatura błędu nie pojawia się więcej niż 2 razy, a żaden pojedynczy defekt lintera nie zajmuje więcej niż 1% czasu przebiegu (P11).

---

## II.8. Pytania — zapis, skąd wzięły się decyzje (Q1–Q6; Q7–Q11 w §II.10)

**Q1. Czy błąd lintera (Ruff F841, E402, F811) ma prawo blokować przebieg?**
Dziś ma — i to kosztowało 7 603 s modelu 35B na usunięcie jednego przypisania. Opcje: (a) rozdzielić wyzwalacze blokujące (pytest, kompilacja, brakujące rozdziały) od kosmetycznych, (b) uruchamiać `ruff --fix` deterministycznie przed audytem (= §5.5 i §9 pkt 4 z Audytu I, nadal niewdrożone), (c) zostawić jak jest. **Rekomendacja: (b) + (a).** Nie wpisałem tego jako pozycji planu, bo to zmiana polityki, nie błąd.

**Q2. Migracja czy regeneracja stanu przy P1?**
`hypergraph_matrix.json` zmienia format (ścieżka zamiast `vN`). Pisać migrację istniejących stanów, czy przyjąć, że stany benchmarkowe generuje się od zera? Druga opcja jest prostsza i zgodna z CLAUDE.md §2.

**Q3. Format `results.csv`: długi czy szeroki?**
Źródło rozjazdu z §II.2.1. `core.py` generuje długi (`metric,mean,std_dev`), a prompty i fixtury mają zahardkodowane przykłady szerokiego (`\ref_csv{results.csv:proposed:accuracy}`). Trzeba wybrać jeden i poprawić drugą stronę. Format szeroki lepiej pasuje do porównań baseline/proposed w pracy.

**Q4. Czy warstwa 4 ma prawo instalować paczki (E7)?**
Opcje: (a) tak, ale do izolowanego env i z allowlisty, (b) nie — brak modułu to błąd kontraktu, nie powód do instalacji, (c) tylko za potwierdzeniem człowieka. **Rekomendacja: (b) dla modułów workspace, (a) dla paczek zewnętrznych.**

**Q5. Co dokładnie wchodzi w zakres niezmiennika „każdy plik ma węzeł" (P1, P8)?**
Niezmiennik wymaga jawnej granicy, bo literalne „każdy plik" wciąga `__pycache__/*.pyc`, `logs/experiment.log` i vendorowane `IEEEtran.cls` (276 KB cudzego kodu), co rozdmuchuje `blast_radius` i wypycha routing na LRM. Moja propozycja w P8 pkt 4: w zakresie wszystko, co agent wytworzył lub co wchodzi do pracy; poza zakresem cache'e, pliki tymczasowe i kod vendorowany. Do rozstrzygnięcia:
- **(a)** czy `logs/*.log` i `figures/*.png` mają być węzłami `derived` (wtedy są widoczne dla `blast_radius` i wiadomo, co je wyprodukowało), czy poza zakresem (wtedy graf jest mniejszy, ale produkcja artefaktów nie jest w nim zapisana)? Skłaniam się do `derived` dla `figures/` i poza zakresem dla `logs/`.
- **(b)** czy plik vendorowany (`*.cls`) ma być węzłem `authored` tylko do odczytu, czy ma go w grafie nie być? Skłaniam się do drugiego — agent nigdy go nie edytuje, a 276 KB w kontekście to czysty koszt.
- **(c)** czy `degree == 0` dla węzła `authored` ma blokować przebieg (P8 pkt 5), czy tylko generować ostrzeżenie w pierwszej iteracji wdrożenia? Blokada jest zgodna z twoim niezmiennikiem, ale na starcie może wywalać przebiegi na plikach pomocniczych, które faktycznie nikogo nie importują.

**Q6. Jak mierzyć benchmark, skoro system sam wybiera metryki — ROZSTRZYGNIĘTE, pytanie było źle postawione.**

Założyłem, że benchmark jest instrumentem pomiarowym, który porównuje przebiegi między sobą, i z tego założenia wyprowadziłem całą konstrukcję „dwóch tablic wyników". Recenzent to odrzucił i ma rację:

> „benchmark przecież na razie analizuje logi i nie ma to żadnego znaczenia, nie robimy kopii kolejnych przebiegów benchmarków do porównania, celem jest przejście systemu i wygenerowanie sensownej pracy. Nie możemy wymagać, żeby system pisał wymyślone przez nas liczby."

Nie archiwizujemy przebiegów i nie porównujemy ich liczbowo. Cel benchmarku jest binarny: **system przechodzi od początku do końca i wychodzi z tego sensowna praca.** Nie ma więc problemu „wspólnej miary" do rozwiązania, bo nie ma czego porównywać.

**Konsekwencja — kryterium zaliczenia to kontrakt formy z P9, i nic poza tym:**
- wszystkie bramki przeszły, przebieg nie zawisł w HITL,
- `thesis.pdf` powstał,
- każda liczba w pracy ma rozwiązywalny wskaźnik do pliku (zero wyciętych wskaźników),
- zadeklarowane = użyte = zmierzone = zacytowane (domknięcie),
- brak sprzeczności między kodem a tekstem.

To są wyłącznie własności **wewnętrznej spójności**. Żadna z nich nie wymaga, by system trafił w liczbę wymyśloną przez nas. Praca, w której agent uzyskał `win_rate = 0.58` i uczciwie to opisał jako niepełną konwergencję, **zalicza**. Praca z `win_rate = 0.95` i zdaniem „osiągnięto wysoką skuteczność" bez wskaźnika — **nie zalicza**.

**`acceptance_criteria`, `expected_symbols` i `expected_csv_columns` wylatują z `tasks.py`** (D6). Nie wpinamy ich w raport, jak proponowałem wcześniej — usuwamy, bo wymagają od systemu naszych liczb.

**Metryki procesowe z §II.7** (cykle, czas, wywołania, wycięte wskaźniki) zostają, ale jako **diagnostyka dla nas na czas naprawiania harnessu** — po to, żeby wiedzieć, czy P3 faktycznie odebrał te 71% czasu. Nie są kryterium zaliczenia benchmarku i nie trafiają do żadnej tabeli porównawczej.

**Prerejestracja (P9 pkt 5) zostaje**, ale z innego powodu niż pierwotnie zakładałem: nie żeby oceniać ambicję deklaracji, lecz żeby praca była spójna — metryki wybrane na etapie planu nie mogą być po cichu podmienione po zobaczeniu wyników, bo wtedy rozdział 5 opisuje inne badanie niż rozdział 3. To kontrakt spójności, nie brama punktowa.

---

## II.9. Czego Audyt II nie obejmuje

- Jakości merytorycznej generowanych prac (dobór metod, baseline Minimax, liczba epizodów) — osobny temat, poza mechaniką harnessu.
- Awarii kompilacji LaTeX/XeTeX z Audytu I §6.1; w przebiegu z 2026-11-11 do kompilacji w ogóle nie doszło, więc nie ma świeżych dowodów. Zalecenie §9 pkt 7 stoi niezweryfikowane.
- Ziarnistości zadań i hierarchicznej dekompozycji z Audytu I §7 — diagnoza się nie zmieniła, ale przebieg 11-11 przerwał się przed fazą, w której ma to znaczenie.
- Benchmarku `02_ml_anomaly_detection` — jego artefakty są dziś pomieszane z 01 przez wspólny sandbox (D5), więc analiza 02 ma sens dopiero po tej poprawce.
- Rotacji logów (Audyt I §6.4) — `llm_interactions.jsonl` dla 01 to 14,7 MB, więc w tym przebiegu nie był to problem.
- Zmian w doborze modeli i w `num_ctx` — telemetria pokazuje zapas (max 20 239 tok. przy limicie 32 768), więc nie ma tu problemu do rozwiązania.

---

## II.10. Decyzje rozstrzygnięte (2026-11-11)

| # | pytanie | decyzja | skutek dla planu |
|---|---|---|---|
| **Q1** | czy lint blokuje przebieg | **rozdzielić wyzwalacze blokujące od kosmetycznych + `ruff --fix` deterministycznie przed audytem** | nowa pozycja P11; `_tasks_from_audit` przestaje tworzyć zadania LLM dla błędów mechanicznych |
| **Q2** | migracja czy regeneracja stanu | **regeneracja — nowy przebieg buduje graf od zera** | brak migratora; **ale zasiany `adk/state/hypergraph_matrix.json` trzeba wyczyścić**, patrz niżej |
| **Q3** | format `results.csv` | **tidy (długi) o stałej schemie, decyzja wykonawcza** | P9/P12; wymaga rozszerzenia `_lookup_csv_value` o selektor złożony |
| **Q4** | czy warstwa 4 instaluje paczki | **zostaje instalacja do projektowego `.venv`; Docker odłożony** | E7 zawężone do: `find_spec` przed instalacją, usunięcie proaktywnej pętli, zapis do historii. Izolacja i allowlista odłożone |
| **Q5** | zakres niezmiennika „każdy plik" | **w zakresie: wszystko, co agent wytworzył, co powstało z jego skryptów i co wchodzi do pracy. Poza zakresem: logi, `.venv`, cache, pliki vendorowane. Węzeł bez krawędzi na początku tylko OSTRZEGA** | P1 pkt 2 i P8 pkt 4–5 — ostrzeżenie, nie blokada, w pierwszej iteracji |
| **Q6** | jak mierzyć benchmark | **pytanie było źle postawione. Benchmark nie porównuje przebiegów — celem jest przejście systemu i sensowna praca. Żadnych progów liczbowych od nas** | kryterium zaliczenia = kontrakt formy z P9; `acceptance_criteria`, `expected_symbols`, `expected_csv_columns` **usunięte** (D6); metryki procesowe z §II.7 zostają jako diagnostyka naprawy, nie ocena |
| **Q6b** | kiedy system wybiera metryki | **na etapie planu — prerejestracja w `academic_blueprint.json`** | potwierdza P9 pkt 5 i P10 pkt 1 |
| **—** | CI | **na razie nie dodajemy** | D4 zawężone do konfiguracji lintera, bez workflow |
| **Q7** | tryb mock: pełna wierność czy smoke test | **mock sprawdza w teście, czy system zachowuje się poprawnie** — nie udaje realistycznej pracy | nowa pozycja **P13**; fixtury przestają być drugim źródłem prawdy, asercje przenoszą się do `tests/` |
| **Q8** | jak harness znajduje entrypoint eksperymentu | **system deklaruje go w planie** (wariant b) | nowa pozycja **P14**; koniec wstrzykiwania `seed=42` i `"results.csv"` przez runner |
| **Q9** | co po wyczerpaniu budżetu napraw | **praca z dziurami**, nie zawieszenie w HITL | nowa pozycja **P15**; wciąga do zakresu zagłodzenie kolejki z Audytu I §5.1 |
| **Q10** | kto uruchamia benchmark | **recenzent, po zakończeniu prac** | weryfikacja z mojej strony kończy się na testach; §II.6 i §II.7 to instrukcja dla przebiegu recenzenta, nie dla mnie |
| **Q11** | gałąź i commity | **praca na `main`, bez commitów** | brak gałęzi, brak historii pośredniej; całość do przeglądu jako zmiany w drzewie roboczym |

### Konsekwencja Q2, którą trzeba dopisać do zakresu prac

„Graf przegeneruje się od nowa" jest prawdą tylko po usunięciu zasiewu. `benchmarks/runner.py:41-42`:

```python
if not (sandbox_root / "state").exists():
    shutil.copytree(base_adk_root / "state", sandbox_root / "state")
```

Sandbox dostaje kopię `adk/state/`, a tam leży `hypergraph_matrix.json` z gotowymi `v1..v6` i `E1..E4`. Bez zmiany tego pliku każdy nowy przebieg startuje od sześciu zahardkodowanych węzłów i starego schematu `vN` — niezależnie od tego, że sync po naprawie P1 pkt 1 potrafiłby je zbudować sam.

**Do zrobienia razem z P1:** zasiany `hypergraph_matrix.json` schodzi do `{"nodes": {}, "edges": {}, "matrix": {}, "edge_meta": {}}`. Graf powstaje wyłącznie z tego, co faktycznie leży w workspace. Dodatkowo `if not exists` oznacza, że bez `--reset` stan przeżywa między przebiegami — co po D5 (sandbox per zadanie) przestanie mieć znaczenie, ale do tego czasu jest źródłem mylących pomiarów.

### Q1 → nowa pozycja P11

**P11. Błędy mechaniczne naprawiamy narzędziem, nie modelem.**
Wyzwalacze dzielą się na dwie klasy: **blokujące** (pytest, kompilacja Pythona, kompilacja LaTeX, brakujące rozdziały, nierozwiązywalne wskaźniki) i **mechaniczne** (`F841`, `F401`, `E402`, `E501`, `F811` — wszystko, co `ruff --fix` potrafi naprawić deterministycznie).
Mechaniczne są naprawiane przed audytem, bez udziału LLM, a ich pozostałość po `--fix` jest odnotowywana jako ostrzeżenie, nie jako zadanie naprawcze. Dziś `_tasks_from_audit` nie zna tej różnicy i to kosztowało 7 603 s modelu 35B na usunięcie trzech przypisań.
**Kryterium:** żaden błąd z klasy mechanicznej nie generuje zadania dla agenta; udział czasu przebiegu przypisany do błędów lintera < 1%.
**Rozmiar:** mały — wywołanie `ruff --fix` w `test_runner.py` plus klasyfikacja w `_tasks_from_audit`.

### Q3 → decyzja wykonawcza: tidy, i dlaczego nie szeroki

Wybieram **format tidy (długi) o stałej schemie**:

```csv
method,metric,value,std_dev,n_runs
proposed,win_rate,0.57988,0.02062,50
baseline,win_rate,0.33100,0.01840,50
```

Uzasadnienie wprost z P9: skoro **system sam decyduje, jakie metryki mierzy**, to format szeroki jest z nim niekompatybilny — w formacie szerokim każda metryka jest kolumną, więc zbiór kolumn zmienia się co zadanie, a wszystko, co czyta CSV (walidator, wskaźniki, kontrola domknięcia), musiałoby znać nazwy kolumn z góry. To jest dokładnie to narzucanie treści, które usuwamy. Tidy rozdziela te dwie rzeczy: **schema jest stała i należy do harnessu, zbiór metryk jest zmienny i należy do systemu**.

Koszt decyzji: `_lookup_csv_value` obsługuje dziś tylko jeden selektor wiersza (`plik:wiersz:kolumna`), a tidy wymaga dwóch (`method` + `metric`). Trzeba rozszerzyć resolver o selektor złożony, np. `\ref_csv{results.csv:proposed+win_rate:value}`. To ~20 linii w `ref_compiler.py` i jest to **jedyny** dodatkowy koszt tej decyzji. Zapisane jako P12.

**P12. Stała schema CSV + selektor złożony we wskaźnikach.**
Harness wymaga wyłącznie obecności kolumn `method, metric, value` (plus opcjonalne `std_dev, n_runs`) — nigdy konkretnych wartości w kolumnie `metric`. `_lookup_csv_value` dostaje selektor wieloskładnikowy. `available_csv_columns` (P9 pkt 1) zwraca wtedy stałą schemę **oraz listę dostępnych par `method+metric` odczytaną z pliku** — czyli pisarz widzi realne metryki, nie ich narzuconą listę.
**Kryterium:** praca może zacytować dowolną metrykę, którą system wymyślił, bez zmiany kodu harnessu.

---
### Q7 → nowa pozycja P13

**P13. Mock sprawdza zachowanie systemu, nie udaje pracy dyplomowej.**

**Problem:** `adk/mocks/` to 4550 linii, z czego `code_fixtures.py` ma 120 odwołań do zahardkodowanych nazw plików i metryk. Te fixtury **dyktują** `ALPHA = 0.2 … EPISODES = 500`, nazwy kolumn CSV i treść rozdziałów. Po uwolnieniu nazw i metryk w ścieżce produkcyjnej (P9, P10, P12) stałyby się drugim, sprzecznym źródłem prawdy: produkcja pozwala na dowolne metryki, a mock twierdzi, że metryki to `win_rate/draw_rate/loss_rate`.

**Zmiana:** mock przestaje być generatorem realistycznej pracy, a staje się **deterministycznym stubem do asercji na zachowaniu orkiestratora**. Pytania, na które ma odpowiadać test z mockiem:
- czy przy błędzie w pliku X zadanie naprawcze poszło na plik X, a nie na inny,
- czy pętla naprawcza odpaliła i czy przerwała się po drugim wystąpieniu tej samej sygnatury (P3),
- czy odpowiedź agenta w danym kształcie została zmaterializowana, a odpowiedź niezgodna ze schematem dała błąd (P4, P5),
- czy węzeł powstał dla nowego pliku i czy dostał krawędź (P1, P8),
- czy ustalenie krytyka stało się zadaniem albo jawnym WONTFIX (P6),
- czy po wyczerpaniu budżetu powstała praca z jawną listą braków (P15).

Czego mock **nie** ma już robić: udawać sensownej treści naukowej, trzymać nazwy hiperparametrów, trzymać listy metryk, trzymać gotowych rozdziałów. Realizm treści nie jest testowalny mockiem — do tego służy przebieg na modelu.

**Skutek dla kodu:** `code_fixtures.py` i `thesis_mock_expander.py` chudną do minimum potrzebnego, by pipeline przeszedł; asercje przenoszą się do `tests/`. Szacunkowo kilkaset linii fixtur do usunięcia, ale **dopiero po** tym, jak odpowiadające im asercje powstaną w testach — nie odwrotnie.

**Kryterium:** żadna nazwa hiperparametru ani metryki nie występuje w `adk/mocks/` inaczej niż jako obojętna wartość przykładowa; każde zachowanie z listy wyżej ma test.

### Q8 → nowa pozycja P14

**P14. Entrypoint eksperymentu deklarowany w planie, wołany bez argumentów.**

**Problem:** §II.2.4 (f). Runner zgaduje moduł i funkcję z płaskich list, nie wchodzi do podkatalogów (`src/models/train.py` jest nieosiągalny, co unieważnia P2), a do wywołania **wstrzykuje własne wartości**: `seed = 42` i `csv_out_path = "results.csv"`, dopasowane po nazwie parametru.

**Zmiana:**
1. `academic_blueprint.json` zyskuje pole `entrypoint`, deklarowane na etapie planu obok prerejestracji metryk (P9 pkt 5): `"entrypoint": "src/train.py:main"`. Runner importuje po ścieżce, więc podkatalogi i pakiety działają.
2. **Entrypoint jest wołany bez argumentów.** Ziarno, liczba powtórzeń i ścieżka wyjścia są symbolami w pliku konfiguracyjnym (P9 pkt 1 i 4) i funkcja czyta je sama. Harness uruchamia, nie konfiguruje.
3. Zgadywanie po konwencji zostaje wyłącznie jako fallback dla przebiegów bez deklaracji, z ostrzeżeniem w logu — i **bez wstrzykiwania wartości**.
4. Brak deklaracji i brak trafienia konwencją to jawny błąd „nie wiem, jak uruchomić eksperyment", nie ciche `skipped`.

**Kryterium:** projekt rozbity na `src/` z entrypointem w podkatalogu uruchamia się poprawnie; w całym `experiment_runner.py` nie ma żadnej wstrzykiwanej stałej (`42`, `"results.csv"`); ziarno w pracy pochodzi ze wskaźnika do konfiguracji.

**Zależność:** warunek sensu P2 — bez tego agent może tworzyć wiele małych plików, ale eksperyment ich nie odpali.

### Q9 → nowa pozycja P15

**P15. Wyczerpanie budżetu kończy się pracą z jawnymi dziurami, nie zawieszeniem.**

**Problem:** dziś wyczerpanie przebudów kolejki ustawia `GATE_QUEUE_REBUILD_EXHAUSTED` i zawiesza przebieg w HITL. Z przebiegu 01 został stan `HITL_PAUSED`, **zero `thesis.pdf`** i 3 godziny pracy modelu bez artefaktu. Dodatkowo `orchestrator.py` przy nieudanym zadaniu robi `break` na całej kolejce, więc zadania czekające za nim nie startują — zagłodzenie kolejki opisane w Audycie I §5.1 (tam: `Q_TESTS` nie uruchomiło się ani razu).

**Zmiana:**
1. Wyczerpanie budżetu **nie zawiesza przebiegu**. System dokańcza to, co da się dokończyć, kompiluje PDF i kończy ze statusem `COMPLETED_WITH_GAPS`.
2. **Braki są jawne, nie ukryte.** Praca dostaje sekcję „Braki i ograniczenia realizacji" wygenerowaną z danych, nie z LLM: lista nierozwiązanych zadań, nierozwiązywalnych wskaźników, niezweryfikowanych twierdzeń i nieprzeprowadzonych eksperymentów. Raport maszynowy w `validation_report.json` z tą samą listą.
3. **Usunąć `break` zabijający kolejkę** (Audyt I §5.1). Zadanie, które nie przeszło, zostaje oznaczone jako `FAILED` i przebieg **idzie dalej** do zadań, które od niego nie zależą — zależności są dziś znane z hiperkrawędzi, więc da się to policzyć zamiast zgadywać.
4. Budżet prób na zadanie zostaje **3** — nie podnoszę go. Po P3 i P11 próby nie są marnowane na jedną usterkę lintera, a po pkt 3 wyczerpanie jednego zadania nie zabija reszty pracy. Gdyby się okazało, że to za mało, podniesienie do 5 jest zmianą jednej stałej. *(Decyzja wykonawcza moja — do nadpisania.)*
5. HITL zostaje tam, gdzie ma sens: bramki promotorskie 1–3 przy włączonym `--hitl`. Nie jako skutek wyczerpania budżetu.

**Dlaczego to jest spójne z P5:** P5 usuwa ciche gubienie informacji; P15 jest tą samą zasadą zastosowaną do końca przebiegu. Praca z udokumentowaną dziurą jest uczciwa i użyteczna. Praca, która wygląda na kompletną, a ma wycięte wskaźniki, jest gorsza niż brak pracy. Zawieszenie bez artefaktu nie daje żadnego z tych dwóch.

**Kryterium:** przebieg, w którym jedno zadanie jest nienaprawialne, kończy się istniejącym `thesis.pdf`, statusem `COMPLETED_WITH_GAPS` i listą braków, w której to zadanie jest wymienione; żadne zadanie niezależne od niego nie zostało pominięte.

### Q10, Q11 → tryb pracy

- **Uruchamianie benchmarku nie jest moją częścią.** Moja weryfikacja kończy się na `pytest` i na testach zachowania z mockiem (P13). Przebieg na Ollamie odpala recenzent po zakończeniu prac. W praktyce znaczy to, że **każda pozycja planu musi mieć kryterium sprawdzalne testem**, a nie „widać w logu po przebiegu" — co i tak jest zdrowsze.
- §II.6 i §II.7 należy czytać jako **instrukcję dla przebiegu recenzenta**: czego szukać w logach i z czym porównać, nie jako moje kroki.
- Praca na `main`, **bez commitów**. Całość do przeglądu jako zmiany w drzewie roboczym. Konsekwencja: zmiany muszą być czytelne w `git diff` bez podziału na commity, więc trzymam pozycje planu rozdzielnie w czasie i nie mieszam refaktoru z poprawkami zachowania.

---

## II.11. Realizacja (2026-11-11)

Wdrożone na `main`, bez commitów. Weryfikacja: `pytest` **110 zielonych** (było 70; +40 nowych testów), także przy zablokowanej sieci (zero prób połączenia), `ruff check adk tests main.py` czysty, zasiew `adk/state/hypergraph_matrix.json` nietknięty po pełnym przebiegu testów. Benchmarku na modelu nie uruchamiałem (Q10).

### Stan pozycji

| poz. | stan | co dokładnie |
|---|---|---|
| **P1** | zrobione (A domknięte w drugiej turze) | zasiew pusty; identyfikatory węzłów nieprzezroczyste (`n1, n2…`); `v1..v5` tylko jako aliasy ról na wejściu; rolę gra plik stworzony przez system (np. zadeklarowany punkt wejścia = `core`); filtr ścieżki w `hypergraph_sync` na ścieżce względnej; `ensure_node` dla nieznanych plików; `_resolve_target_node` bez fallbacku `config.py`; biała lista `v1..v5` usunięta; `_tasks_from_audit` routuje po ścieżce z diagnostyki; prompty planera bez zamkniętej listy węzłów |
| **P2** | zrobione, z odstępstwem B | `files` udokumentowane w promptach koder/tester jako preferowane |
| **P3** | zrobione | sygnatura = odciski `plik:reguła`; `seen` zamiast `last` dla audytu i ewolucji |
| **P4** | zrobione | materializer 109 linii zamiast ~310; 10 kształtów zmierzonych na 392 prawdziwych wywołaniach; niezgodna odpowiedź → `MaterializationError` z listą dozwolonych pól |
| **P5** | zrobione | brak cichego wycinania wskaźników (`doc_editor`); błąd przy niezapisanej odpowiedzi; awaria szybkiej naprawy zapisywana |
| **P6** | zrobione | ustalenia krytyka → zadanie dla pliku, który nazywają, albo zbiorcze zadanie pisarza z identyfikatorami `[K1]…`; nienaprawione trafiają do listy braków |
| **P7** | zrobione | `_fit_items` / `_clip_log`: całe ustalenia + „pokazano N z M"; budżet 6000 znaków |
| **P8** | zrobione, z odstępstwem C | `kind: authored/derived`, krawędzie `produces`, zakres (logi, cache, `.venv`, `*.cls` poza), sieroty jako ostrzeżenia; zadania z audytu nie celują w węzeł `derived` |
| **P9** | zrobione, z odstępstwem D | dereferencja `available_ast_symbols`/`available_csv_columns`/`available_csv_rows`; prompty zadań bez dyktowanych plików, wartości, metryk i wskaźników; kontrola parametrów punktu wejścia; ostrzeżenia domknięcia; `seed=42` usunięty z tekstu metodologii |
| **P10** | zrobione (E rozstrzygnięte w drugiej turze) | fallback na kółko i krzyżyk usunięty w profilu domeny **i** w katalogu literatury; w trybie live harness nie podaje metryk, baseline'ów ani struktury rozdziałów |
| **P11** | zrobione | `ruff --fix` (+ `--unsafe-fixes` dla F841) przed audytem; blokują tylko `E9,F63,F7,F82`; reszta jako `lint_warnings` |
| **P12** | zrobione | selektor `metoda+metryka` w `_lookup_csv_value`; wiersze tidy w `import_sync`; prompty opisują schemat `method,metric,value` |
| **P13** | zrobione (F domknięte w drugiej turze) | testy zachowania dopisane; gałąź „mock fallback” (wstrzykiwała treść kółka i krzyżyk do każdego zadania w trybie mock) usunięta z orkiestratora — kod produkcyjny nie importuje fixtur; strażnik niezapisanej odpowiedzi działa też dla mocków; martwa fixtura `PATHFINDING_PROMPT` usunięta |
| **P14** | zrobione | `entrypoint` w blueprincie (walidowany), import po ścieżce, wołanie bez argumentów, brak wstrzykiwania `seed=42`/`results.csv`; fixtury czytają `config.RESULTS_PATH`/`config.SEED` |
| **P15** | zrobione | `COMPLETED_WITH_GAPS` zamiast `HITL_PAUSED`; sekcja „Braki i ograniczenia realizacji" z danych; `break` zastąpiony blokowaniem zadań tylko na tym samym pliku |
| **D1** | zrobione (G domknięte w drugiej turze) | `run()` ma 117 linii i złożoność 15 (było 1009 i 83); `_plan_phase`, `_RunState`, `_execute_task`, `_repair_task`, `_next_generation`, `_defend`; **wspólny `_repair_cycle`** dla naprawy zadania i obrony Gate 3 |
| **D2** | zrobione | gałąź `updated_pending_tasks` usunięta razem z bugiem `t_id`, także z mocków |
| **D3** | zrobione | nadpisanie węzła planera logowane jako `PLAN_OVERRIDE` |
| **D4** | zrobione | `ruff.toml`; usterki F401/F841 w `adk/` usunięte (5 miejsc); CI nie dodane (Q11) |
| **D5** | zrobione (H rozstrzygnięte w drugiej turze) | osobny sandbox na zadanie: `_evolved_adk_state/<task_id>/` ze świeżym stanem, agentami, rejestrem i historią ewolucji |
| **D6** | zrobione | trzy martwe pola usunięte ze specyfikacji |
| **E1** | zrobione | `INSTALL_DEPENDENCY_SKIPPED` i `UNKNOWN` zamiast spadania do mutacji |
| **E2** | zrobione | brak reguły = brak mutacji |
| **E3** | zrobione | `suggested_rule` nie staje się regułą; filtr reguł z `T1`, `v3`, `Q4`, `cycle #`; mocki poprawione |
| **E5** | zrobione | wybór architekta respektowany, nadpisanie logowane jako `EVOLUTION_OVERRIDE` |
| **E6** | zrobione | akcja `REPORT_HARNESS_BUG` w prompcie architekta i w kodzie; deterministycznie: trzecie wystąpienie tego samego błędu tego samego agenta przerywa naprawy zadania z diagnozą |
| **E7** | zrobione | `find_spec` przed instalacją; proaktywna pętla usunięta |

### Odstępstwa od planu — do recenzji

**A. [DOMKNIĘTE w drugiej turze — patrz wiersz P1]** ~~Zasiane węzły `v1..v6` zostały.~~ Pierwotny opis: `orchestrator.py` ma ~100 miejsc nadających znaczenie numerom (`v4` = praca, `v2` = kod), a testy odwołują się do nich ~100 razy. Wyczyszczenie zasiewu do zera (Etap 0 pkt 3) rozsypałoby te role. Zrobione zamiast tego: zasiane węzły są **domyślnymi kotwicami ról**, ale nie ograniczają — każdy inny plik dostaje własny węzeł i jest adresowalny po ścieżce. Pełne zniesienie ról to osobna, duża zmiana.

**B. Bramka `.py` dla `source_code` została.** Plan kazał ją zdjąć. Po naprawie routingu bramka jest poprawnym zabezpieczeniem (kod nie ląduje w CSV ani w pracy); defektem było kierowanie zadania na zły plik i cisza. Oba usunięte (P1, P5).

**C. Producent artefaktu wykrywany heurystycznie.** Literał nazwy pliku albo odwołanie do zadeklarowanej stałej ścieżki w module, z pierwszeństwem dla wywołań zapisujących (`to_csv`, `savefig`, `open(..., "w")`). Deklaracja ścieżki w konfiguracji nie jest produkcją. Pośrednie przekazanie przez zmienną nie jest wykrywane — wtedy producent zostaje pusty, a krawędzie powstają do wszystkich kandydatów.

**D. Zakaz liczbowych domyślnych argumentów egzekwowany tylko dla punktu wejścia.** Plan mówił o wszystkich funkcjach publicznych. Punkt wejścia jest wołany bez argumentów, więc tylko tam literał domyślny **jest** ustawieniem eksperymentu; w zwykłych funkcjach to normalny Python. Kontrola domknięcia (parametr zadeklarowany i nieużyty) zostaje ostrzeżeniem.

**E. Katalog literatury zostaje dla rozpoznanych tematów.** Plan kazał zostawić katalog wyłącznie w trybie mock. Zrobione: w trybie live katalog podaje **tylko cytowania**, bez metryk, baseline'ów i struktury rozdziałów; nierozpoznany temat nie dostaje niczego. Usunięcie zweryfikowanych cytowań zwiększyłoby ryzyko zmyślonych referencji, a zarzut dotyczył narzucania metodologii, nie literatury.

**F. [DOMKNIĘTE w drugiej turze — patrz wiersz P13]** ~~Fixtury mocków nie odchudzone.~~ Pierwotny opis: Zgodnie z P13 chudną dopiero po powstaniu odpowiadających im asercji. Asercje na zachowanie są; odchudzenie 4,5 tys. linii fixtur to osobna praca bez zysku dla przebiegu na modelu.

**G. [DOMKNIĘTE w drugiej turze — patrz wiersz D1]** ~~Wspólny `_repair_cycle` niezrobiony.~~ Pierwotny opis: Unifikacja dwóch pętli naprawczych w 1000-liniowym `run()` bez możliwości sprawdzenia na modelu niesie największe ryzyko regresji przy najmniejszym zysku funkcjonalnym. `run()` ma po zmianach 3256 linii pliku (było 3200) — dodane mechanizmy P15/E6 zjadły oszczędność z D2 i materializera.

**H. D5 zrobione inaczej niż w planie.** Diagnoza z §II.4 D5 była częściowo błędna: runner **już** czyścił workspace przed każdym zadaniem i kopiował artefakty do katalogu zadania; w sandboxie widać po prostu ostatnie zadanie. Między zadaniami przeciekał tylko **hipergraf**. Naprawione resetem hipergrafu przy starcie zadania; wspólne pozostają agenci, rejestr i historia ewolucji, żeby samoewolucja dalej kumulowała się między zadaniami.

### Druga tura (2026-11-11): A, F, G domknięte

- **Kolizja aliasu z identyfikatorem.** Przy pustym zasiewie nowe węzły dostawałyby `v1, v2…` w kolejności odkrycia, więc alias `v4` (praca) trafiałby w przypadkowy plik — ten sam typ błędu, który naprawiamy. Stąd prefiks `n` dla identyfikatorów i aliasy rozwiązywane do pliku roli. Test: `test_role_alias_never_collides_with_a_discovered_node`.
- **Kontrakt test↔moduł zależał od zasiewu.** Działał dzięki zasianej krawędzi `E4`. Teraz `_run_verification_step` synchronizuje graf z workspace przed weryfikacją, więc kontrakt wynika z importów, nie z zasiewu.
- **Gałąź „mock fallback” była martwa.** Po jej usunięciu wszystkie testy przeszły bez zmian — ukrywała tylko niepełne odpowiedzi mocków.
- Pozostają odstępstwa **B, C, D, E, H** — świadome decyzje projektowe opisane wyżej; B i E czekają na decyzję recenzenta.

### Decyzje recenzenta po drugiej turze (2026-11-11)

| odstępstwo | decyzja | stan |
|---|---|---|
| **B** bramka `.py` | **zostaje** | bez zmian |
| **D** liczbowe argumenty domyślne | **tylko punkt wejścia** | bez zmian |
| **E** literatura w trybie live | **„szukać artykułów tylko na arXiv, przez co cytowania będą na pewno pewne”** | wdrożone, niżej |
| **H** sandbox | **osobny sandbox na zadanie** | wdrożone, niżej |

**E — literatura wyłącznie z arXiv (tryb live).**
- `literature_engine.search_arxiv_only`: tylko API arXiv (bez OpenAlex i bez katalogu offline), zapytanie z pytania badawczego zadania, stopniowo poszerzane; niedostępny arXiv daje pustą listę, **nie** zastępstwo.
- Każdy rekord niesie identyfikator arXiv; BibTeX ma `eprint`, `archivePrefix = {arXiv}` i `url`, więc każde cytowanie da się sprawdzić.
- Bibliografię zakłada harness: podczas planowania zapisuje `references.bib` z rekordów arXiv. Runner zasiewa katalog offline już tylko w trybie mock.
- Wpisy BibTeX napisane przez model, których klucza nie ma wśród zweryfikowanych, są odrzucane (`UNVERIFIED_CITATIONS_DROPPED`); `\cite{}` spoza zbioru i tak oblewa audyt cytowań.
- Prompty badaczy: „cytuj tylko klucze z `available_citation_keys`, nie wymyślaj referencji” zamiast „każde `\cite{}` musi mieć wpis BibTeX w `bibtex_entries`”.
- Tryb mock bez zmian (katalog offline), więc testy nie dotykają sieci.

**H — osobny sandbox na zadanie.** `_evolved_adk_state/<task_id>/` powstaje od zera dla każdego zadania (stan, agenci, rejestr, historia ewolucji, narzędzia, workspace). Konsekwencja przyjęta świadomie: ewolucja promptów agentów nie przenosi się już między zadaniami pakietu.

### Zmiany zachowania, które zobaczysz w przebiegu

- Przebiegi kończą się `COMPLETED_WITH_GAPS` z listą braków zamiast `HITL_PAUSED` bez PDF.
- Błędy lintera typu F841 znikają przed audytem i nie generują zadań.
- Hipergraf startuje pusty i rośnie z plików (identyfikatory `n1, n2…`); liczba węzłów wzrośnie z 6 do kilkunastu; `select_model_tier` przełącza na LRM przy `degree >= 2`, więc część zadań pójdzie na droższy model.
- Wskaźnik nierozwiązywalny nie znika z tekstu, tylko oblewa audyt symboliczny — wcześniej „przechodzące" przebiegi mogą jawnie failować.
- Odpowiedź agenta w kształcie spoza schematu dostaje błąd z listą dozwolonych pól.
- Trzecie wystąpienie tego samego błędu tego samego agenta przerywa naprawy zadania z wpisem `HARNESS_BUG_REPORTED`.

### Znalezione przy okazji, nienaprawione (poza zakresem)

- `orchestrator.py` (komunikat o niespójności wskaźników symbolicznych) i `thesis_publisher.py:182`: tekst zawiera `\ref_ast` z **pojedynczym** ukośnikiem w zwykłym literale Pythona, więc `\r` jest interpretowane jako znak powrotu karetki — komunikat zawiera CR + `ef_ast` zamiast `\ref_ast`. Trafia do treści komunikatów i promptów.
- Testy w `test_architectural_phases.py` pisały do prawdziwego `adk/state/hypergraph_matrix.json` (fixture nie przekierowywała `matrix_path`). **Naprawione**, bo nowy sync zmieniał zasiew przy każdym uruchomieniu testów.

### Trzecia tura (2026-11-11): uniwersalne prompty i deklaracja metryk

- **Prompty agentów bez kierunku.** 13 plików w `adk/agents/`: zero nazw plików, metryk, hiperparametrów i `seed=42`; przykłady wyłącznie jako `<...>`. Usunięte przykłady z jednej dziedziny (Sutton & Barto, Bellman, FedProx) i nastawienie wniosków („udowodnij wyższość”, „dlaczego nasze podejście wygrywa”) — badacze ustalają lukę, eksperyment rozstrzyga wynik. Zostały tylko kontrakty harnessu: `thesis.md`, `test_*.py`, `plot_results.py:generate_plots`, schemat `method,metric,value`.
- **Niezgodność naprawiona przy okazji:** forma B pisarza zwracała `thesis_content`, którego nie ma w schemacie materializera — teraz `sections`.
- **Prerejestracja metryk domknięta.** Zadeklarowane `academic_blueprint.metrics` były czytane tylko przy budowaniu ładunku agentów. Teraz `_declared_vs_measured_metrics` porównuje deklarację z kolumną `metric` plików wyników (ostrzeżenie w raporcie), a redteam dostaje `declared_metrics` i te ustalenia.
- Weryfikacja: 111/111 testów offline, ruff czysty.


## II.12. Podział i odchudzenie orkiestratora (2026-11-12)

Realizacja §3 Audytu II („odchudzić `orchestrator.py`”). Zachowanie bez zmian, poza jedną zamierzoną poprawką opisaną niżej.

- **Podział na moduły.** `adk/orchestrator.py` 3276 → 610 linii: zostały `__init__`, pętla `run`, wykonanie i naprawa zadania oraz obrona. Reszta to mixiny w nowym pakiecie `adk/orchestration/`, po jednym na odpowiedzialność: `planning` (W1), `building` (W2), `verification` (W3), `evolution` (W4), `recovery` (kolejka z audytu, „praca z dziurami”), `routing` (role, pliki docelowe, agenci), `gates` (bramki promotora, historia ewolucji); wspólne funkcje i stałe w `common.py`. `adk.orchestrator` nadal eksportuje te same nazwy, więc importy z zewnątrz działają bez zmian.
- **Jedno miejsce wywołania modelu.** Każdy moduł woła model przez `self._call_agent`; testy dalej podmieniają `adk.orchestrator.call_agent`.
- **`_normalize_and_heal_task_plan` 484 → ~70 linii** plus trzy metody (`_clean_task`, `_full_pipeline`, `_insert_missing_chapters`) i tabele danych (`_PIPELINE_INTRO`, `_PIPELINE_CHAPTERS`, `_MISSING_CHAPTER`, `_CHAPTER_WORDS`) zamiast powtarzanych literałów słownikowych.
- **Zamierzona zmiana:** opisy zadań w zapasowym potoku (gdy planista nie zwrócił żadnego zadania) wymieniały na sztywno `config.py`, `core.py`, `test_core.py`, `results.csv`. Teraz wymieniają plik, który faktycznie pełni daną rolę (`_role_file`). Miało to znaczenie, bo `_resolve_target_node` szuka nazw plików w opisie zadania, więc wpisana na sztywno nazwa mogła skierować zadanie do niewłaściwego pliku. Kiedy w workspace nie ma jeszcze plików, opisy są identyczne jak wcześniej.
- **Weryfikacja:** migawka 641 scenariuszy (pusty, pełny, niepełny i „dziwny” plan; podzadania; nieznane węzły; typy pracy; z dokumentacją i bez; mock i ollama; z istniejącymi plikami i bez) przed zmianą i po niej. Różnią się tylko przypadki „pusty plan + istniejące pliki”, czyli dokładnie zamierzona zmiana. 111/111 testów offline (brak prób połączeń sieciowych), ruff czysty (także `ARG`), zasiew hipergrafu pozostał pusty.
- **Świadomie bez zmian:** `_plan_phase` (~340 linii, liniowa sekwencja: rekonesans → planista → refleksja → mutacja W4 → szablon → blueprint → bramki) oraz identyfikatory zadań potoku dla pracy magisterskiej (`T1, T2_BG, T2_DISC, T4…`: brakuje `T3`, ale to nieszkodliwe i nie było częścią tego zadania).

## II.13. Pierwszy przebieg po zmianach: `NameError: Tuple` w T3 (2026-11-12)

**Objaw.** W `01_rl_tictactoe` weryfikacja T3 (`run_experiment.py`) zgłosiła F821 `Tuple` i `RESULTS_DIR`, a po naprawie F821 `setup_experiment`.

**Diagnoza.** Pętla naprawy zadziałała zgodnie z projektem: ewolucja dopisała regułę, a koder dodał importy. Przyczyną były jednak trzy usterki harnessu:

1. **Kolejność kolejki.** Planista nie dał zadania na wyniki, więc leczenie planu je dopisało i przesortowało całą kolejkę według sztywnych ról (`config=1, core=2, inne=3`). Zadeklarowany punkt wejścia `run_experiment.py` ma rolę `core`, więc trafił przed `envs/tictactoe_env.py`, `agents/q_agent.py` i `agents/random_agent.py`. Koder pisał skrypt eksperymentu, zanim istniały moduły, które ten skrypt importuje. To pozostałość po świecie pięciu stałych plików.
2. **Koder nie znał punktu wejścia.** `seed_coder.md` każe użyć `academic_blueprint.entrypoint`, ale tego pola nie było w danych dla agenta budującego. Blueprint deklarował `run_experiment.py:main`, a koder napisał `run_experiment()`, więc `experiment.log`: „nie wskazuje funkcji”.
3. **Brudny stan startowy sandboxa.** „Świeży” sandbox kopiował `adk/state` z repozytorium, a tam są śledzone w git `failure_ledger.json` (porażki z zadania o Dijkstrze, węzły v1/v3), `evolution_history.json` (248 KB) i `hitl_flag.json` z zatwierdzonymi bramkami. Do promptów to nie trafiało, ale zaśmiecało dziennik przebiegu.

**Naprawa.**
- `_normalize_and_heal_task_plan`: bez sortowania według ról. Badania idą na początek, a reszta zachowuje kolejność planisty, bo tylko on wie, który moduł co importuje. Dopisane zadania na config i core idą na początek, na wyniki i pracę na koniec. Nowa reguła `_entrypoint_after_modules`: zadania na zadeklarowany punkt wejścia są budowane po ostatnim innym module `.py` (poza testami).
- `building.py`: ładunek agenta budującego zawiera `academic_blueprint.entrypoint`.
- `runner.py`: w nowym sandboxie pliki przebiegu (`failure_ledger`, `evolution_history`, `task_queue`, `validation_report`, `hitl_flag`) startują puste. Z repozytorium kopiowane są tylko rejestr agentów i zasiew hipergrafu.
- Testy regresyjne: `test_healing_keeps_planner_order_and_builds_entrypoint_after_its_modules`, `test_benchmark_sandbox_starts_with_empty_run_logs`. Razem 113/113 offline, ruff czysty.

**Zauważone, nienaprawione.** Reguły dopisane przez ewolucję w tym przebiegu wymieniają nazwy z jednego incydentu (`Tuple`, `RESULTS_DIR`, `setup_experiment`). Filtr `_NON_GENERAL_RULE` łapie tylko identyfikatory zadań, węzłów i cykli. Do decyzji, czy ewolucja w ogóle powinna reagować na pojedynczy błąd F821, skoro wystarcza zwykła naprawa.

---

# Audyt III — 2026-11-12: Drugi przebieg 01 po §II.12–II.13 — crash na `TimeoutExpired`, dryf API, weryfikacja całego workspace'u

**Data audytu:** 2026-11-12
**Środowisko:** ADK / Ollama `qwen3.6:35b` (LRM i SML), `num_ctx=32768`, `num_predict=8192`, tryb nieinteraktywny (`interactive_gates=False`)
**Przebieg:** `01_rl_tictactoe`, start 15:54:48 UTC, ostatni wpis w logu 18:57:42 UTC, brak `ORCHESTRATOR_DONE`
**Analizowane artefakty:**
- `adk/workspace/benchmarks/_evolved_adk_state/01_rl_tictactoe/state/` — `task_queue.json`, `validation_report.json`, `factual_audit.json`, `hitl_flag.json`, `evolution_history.json` (75 zdarzeń), `failure_ledger.json` (28 wpisów, 1 MB), `hypergraph_matrix.json`, `academic_blueprint.json`
- `.../01_rl_tictactoe/workspace/` — kod, testy, `thesis.md`, `results/experiment_results.csv`, `logs/experiment.log`
- `adk/logs/harness_process.log` — wycinek przebiegu od linii 15 757 366 (57 137 linii, 11,8 MB)
- `adk/logs/agent_trace.jsonl` — 218 wywołań modelu z tego przebiegu (pełne prompty, surowe odpowiedzi, `elapsed_ms`)
- kod: `adk/orchestrator.py`, `adk/orchestration/{verification,building,routing,common,evolution}.py`, `adk/tools/verification/test_runner.py`, `adk/tools/building/{import_sync,experiment_runner}.py`, `adk/core/connection.py`, `adk/benchmarks/runner.py`

**Metoda:** oś czasu z nagłówków logu; statystyki wywołań, rozmiarów promptów i zapisów plików z `agent_trace.jsonl` (skrypty jednorazowe, poza repozytorium); `ast.parse` każdej wersji pliku `.py` zwróconej przez model (przed normalizacją materializera i po niej); odtworzenie awarii na kopii workspace'u.

---

## III.1. Podsumowanie

Przebieg nie zakończył się żadnym artefaktem: `experiment_results.csv` ma tylko nagłówek, `thesis.md` ma rozdziały 1–3, PDF nie powstał. Przebieg nie skończył się żadnym statusem. Proces orkiestratora padł na nieprzechwyconym wyjątku `subprocess.TimeoutExpired` w weryfikacji (§III.2.1). Do tego momentu 2 h 45 min z 3 h 03 min poszło na pętle naprawcze zadań T8–T14, w których koder i tester na zmianę przepisywali sobie nawzajem API.

| miara | wartość |
|---|---|
| czas zegara | 15:54:48 → ~18:58:12 UTC (crash ~30 s po ostatnim wpisie) = **3 h 03 min** |
| wywołania modelu | **218**, łącznie **166 min** inferencji + 2 timeouty dostawcy po 5 min (17:16, 17:34; nie ma ich w trace) |
| kolejka generacji 0 | 14 zadań (T1–T13 od planisty, T14 dopisane przez leczenie planu) |
| wynik generacji 0 | **DONE:** T1–T7 · **FAILED:** T8, T9, T10, T11, T12, T14 · **nie wystartowało:** T13 (rozdział 4) |
| generacja 1 (`Q1_*`) | crash przy pierwszej weryfikacji po naprawie `Q1_FIX1` |
| cykle naprawcze | 34 wywołania `remediation_planner`, 31 wywołań `evolution_architect` |
| decyzje W4 | 28× `MUTATE_AGENT`, 1× `HITL` (auto-bypass), 1× `update_file` (→ `UNKNOWN_ACTION`), 1× pusta; **0× `CREATE_TOOL`** |
| wersje `.py` zwrócone przez model | **158**, z czego **27 (17%) nieparsowalnych już w surowej odpowiedzi** |
| zapisy `environment.py` / `agent.py` / `trainer.py` | **18 / 18 / 11** zapisów → **5 / 8 / 5** różnych publicznych API |
| wywołania buildera zapisujące pliki inne niż docelowy | **24 z 92** (koder 17, tester 7); koder przepisał pliki testów **15 razy** |
| `code_auditor` (SML) | 43 wywołania, 12,9 min; werdykt i tak nadpisywany deterministycznie; 13 promptów szacunkowo > `num_ctx` |

**Najważniejsze wnioski, w kolejności wagi:**

1. **Brak artefaktu to skutek jednej usterki harnessu.** `run_isolated_tests` nie łapie `TimeoutExpired`, a nad orkiestratorem nie ma żadnej obsługi wyjątków. Wystarczy jeden zapętlony test wygenerowany przez model, żeby zabić cały benchmark bez statusu i bez `COMPLETED_WITH_GAPS` z P15 (§III.2.1). Odtworzone na kopii workspace'u.
2. **Pętla trwała, bo nie ma jednego źródła prawdy o API modułów, a tester go nie widzi.** Eksport symboli pomija metody klas (`signatures: {}` dla klas). Routing kieruje zadania testera na moduł zamiast na plik testu. Obaj builderzy mogą przepisać dowolny plik. W efekcie `QLearningAgent` przeszedł 8 różnych interfejsów (§III.2.2).
3. **Weryfikacja nie jest zawężona do hiperkrawędzi.** Każde zadanie, także zadanie pisarza, uruchamia cały pytest i importuje wszystkie moduły. Po pierwszym nieudanym zadaniu (T8) każde następne startowało już z porażką. Sygnatura błędu jest przez to niestabilna, więc bezpiecznik `seen_evo` z P3 prawie nie działa (§III.2.3).
4. **Warstwa 4 karze złego agenta.** Winny jest agent przypisany do zadania, a nie autor pliku, w którym jest błąd. Stąd 5 mutacji `seed_coder` o wcięciach dekoratorów w `test_trainer.py`, który pisał `seed_tester`, i reguła o testach Pythona w prompcie `seed_writer`. To nowa postać „kozła ofiarnego" z Audytu I §4.4 (§III.2.4).
5. **Nawroty z Audytu II:** harness nadal narzuca 6 rozdziałów przy planie na 4 (P10 pkt 4). Nadal istnieje węzeł-widmo `results.csv` i zadanie skierowane na węzeł `derived` (P1 pkt 3, P8 pkt 3, P14). Szybka pętla składniowa w agencie (Audyt I §5.4) nadal nie istnieje (§III.2.5–III.2.7).

---

## III.2. Diagnoza

### III.2.1. Bezpośrednia przyczyna: nieprzechwycony `TimeoutExpired` w weryfikacji

**Łańcuch zdarzeń (log + trace):**

| UTC | zdarzenie |
|---|---|
| 18:38:16 | `seed_tester` (T14_FIX_3) zapisuje `test_trainer_validation.py` z testem `test_train_calls_agent_update` |
| 18:39 – 18:54 | każda weryfikacja kończy się **błędem kolekcji** pytest: `test_run_experiment.py` ma niezamknięty f-string, więc pytest przerywa przed uruchomieniem jakiegokolwiek testu (`Interrupted: 1 error during collection`) |
| 18:56:29 | `seed_tester` (Q1_FIX1) naprawia f-string |
| 18:57:30 | `seed_coder` (Q1_FIX2) naprawia `plot_results.py` |
| 18:57:42 | `[VERIFICATION] Weryfikacja zadania Q1_FIX1` — ostatnia linia logu |
| ~18:58:12 | po 30 s `subprocess.run(..., timeout=30)` rzuca `TimeoutExpired`; proces kończy się bez wpisu |

**Zapętlony test** (`workspace/test_trainer_validation.py:57-58`):

```python
env.reset.return_value = (0, False)       # state, done
env.step.return_value = (0, True, 0.0)    # state, done, reward
```

`Trainer.train` rozpakowuje `next_state, reward, done = self.environment.step(action)` (`workspace/trainer.py:65`), więc `done = 0.0`, a `while not done:` (`trainer.py:58`) nie kończy się nigdy (`get_available_actions` z `MagicMock` jest zawsze prawdziwe). Test zakłada kolejność `(state, done, reward)`, a API ma `(state, reward, done)`. To jeden z objawów §III.2.2.

**Dlaczego to zabija proces:**
- `adk/tools/verification/test_runner.py:119-126`: `subprocess.run([... "pytest" ...], timeout=30)` bez `try/except subprocess.TimeoutExpired`. To samo dotyczy importu modułów (`:73-80`, `timeout=15`), walidatorów (`:176-181`) i gałęzi Dockera (`:100`). Jedyne miejsca w `adk/`, które łapią `TimeoutExpired`, to `experiment_runner.py:146` i `dependency_manager.py:58`.
- Wołający też nie łapie: `verification.py:102` (weryfikacja zadania), `verification.py:354` (`_audit_factual_state`), `orchestrator.py:276` (`_execute_task`). W `run()` nie ma `try` (`orchestrator.py:152-220`). W `benchmarks/runner.py:316` `orch.run(...)` też nie jest owinięte.
- Konsekwencja: P15 („przebieg zawsze kończy się artefaktem") nie obejmuje wyjątków. Mechanizm `COMPLETED_WITH_GAPS` jest nieosiągalny, gdy błąd przychodzi z narzędzia, a nie z agenta.

**Odtworzenie:** kopia workspace'u w katalogu tymczasowym, `run_isolated_tests(kopia)` → `RAISED TimeoutExpired 32 s`. Ręcznie: `pytest test_trainer_validation.py` wisi na trzecim teście (`..` i brak dalszego wyniku).

**Maskowanie:** od 18:39 do 18:56 zapętlony test istniał, ale nie wykonywał się, bo pytest padał wcześniej na błędzie kolekcji w innym pliku. Naprawienie jednego błędu odsłoniło drugi, groźniejszy. To bezpośredni skutek uruchamiania całego zestawu testów przy każdej weryfikacji (§III.2.3).

**Wskazówka do naprawy:** pytest 9.1.1 w `.venv` ma wbudowane `faulthandler_timeout` i `faulthandler_exit_on_timeout` (bez wtyczki; `pytest-timeout` nie jest zainstalowany). `-o faulthandler_timeout=20 -o faulthandler_exit_on_timeout=true` kończy pytest ze zrzutem stosu wskazującym zawieszony test. Daje to agentowi konkretną informację zamiast samego „timeout".

### III.2.2. Przyczyna pętli: API modułów nie ma jednego źródła prawdy, a tester go nie widzi

**(a) Eksport symboli pomija metody klas.** `adk/tools/building/import_sync.py:61-77` iteruje tylko po `tree.body`. Funkcje modułu dostają sygnaturę, a klasa dostaje wyłącznie nazwę i docstring. Ładunek `seed_tester` przy T8 (16:14:49) miał w `exports` dla `agent.py` tylko `"classes": ["QLearningAgent"]` i `"signatures": {}`. Tester pisał `test_agent.py`, nie mając ani źródła, ani sygnatur metod `QLearningAgent`. Dodatkowo przy `SyntaxError` eksport pliku jest pusty (`:51-53`), więc po zepsuciu modułu nikt nie widzi już jego API.

**(b) Routing kieruje zadanie testera na moduł.** `adk/orchestration/routing.py:185-191`: gdy `target_node` nie jest jeszcze węzłem, resolver szuka nazwy znanego pliku **jako podciągu opisu zadania**. `"environment.py"` jest podciągiem `"test_environment.py"`, więc zadanie trafia w istniejący węzeł modułu, zanim krok 4 (`:193-196`) zdąży utworzyć węzeł dla nowego pliku testu:

| zadanie | `target_node` od planisty | rozwiązane na |
|---|---|---|
| T8 | `test_environment.py` | `n7` `environment.py` |
| T9 | `test_trainer.py` | `n9` `trainer.py` |
| T11 | `results/run_output.txt` | `n14` `run_experiment.py` (nazwa z opisu) |

Skutek: tester dostaje w `existing_content` źródło modułu zamiast testu, weryfikacja liczy się dla węzła modułu, a porażka jest przypisywana do pliku modułu.

**(c) Trzy różne API dla jednego agenta Q-learning.** Planista w opisie T5 podyktował `learn(state, action, reward, next_state)` i `select_action(state, is_training)`. Koder najpierw tak zrobił (T5_FIX_1, 16:10), a potem przy naprawie środowiska przepisał `agent.py` na `choose_action`/`update` (T8_FIX_1, 16:19). Tester, bez wglądu w żadną z tych wersji, wymyślił trzecią: `QLearningAgent(alpha=…)`, `get_action`, `learn(…, max_q_next)` (`hitl_flag.json`, raport T8).

**(d) Każdy builder może przepisać każdy plik.** P2 zachęca do kształtu `files`, ale nie ogranicza zakresu. 24 z 92 wywołań buildera zapisały pliki inne niż docelowy. `seed_coder` zapisał pliki testów 15 razy (`test_environment.py` 5, `test_trainer.py` 4, `test_agent.py` 3, `test_trainer_validation.py`, `test_run_experiment.py`, `test_evaluator.py` po 1). Zadania T10 i T11 przepisały jednym wywołaniem po 7 modułów. Koder dopasowuje testy do kodu, a tester dopasowuje kod do testów.

**Dryf API — wersje parsowalne, kolejne różne interfejsy publiczne:**

```
agent.py  (18 zapisów, 8 interfejsów)
16:10 T5_FIX_1   __init__(state_size,action_size,learning_rate,discount_factor,epsilon,n_epochs) learn select_action
16:19 T8_FIX_1   __init__(state_size,…,epsilon) get_q_value choose_action update(…,done) train(n_episodes,env)
16:25 T8_FIX_2   __init__(alpha,gamma,epsilon) get_q_value get_action learn(…,done,max_q_next)
17:21 T9_FIX_1   __init__(learning_rate,discount_factor,epsilon) choose_action get_action update
17:26 T10        __init__(state_size,…) get_action(state) update(state,action,reward,next_state)
17:46 T10_FIX_6  … get_q_values choose_action learn(…,is_terminal)
17:52 T10_FIX_2  … get_action choose_action choose_action_impl get_q_values learn
18:04 T11        … get_q_values choose_action update(…,next_available_actions)

environment.py (18 zapisów, 5 interfejsów): step(action) ↔ step(action,player); get_valid_actions() ↔ get_available_actions(board|state);
                is_terminal/check_winner/has_available_moves pojawiają się i znikają
trainer.py (11 zapisów, 5 interfejsów): Trainer(env,…) ↔ Trainer(agent,environment,…) ↔ Trainer(agent,n_episodes,environment)
```

Stan końcowy pokazuje skutek: `evaluator.py:82` woła `environment._check_winner()`, którego nie ma w żadnej z ostatnich wersji `environment.py`. To jest błąd eksperymentu z `logs/experiment.log`.

**To samo zauważył system i zapytał o to.** Pytanie HITL z 16:31 („…czy wolny przebieg `CREATE_TOOL` dla deterministycznej walidacji API agenta i środowiska przed kolejnym generowaniem kodu?") trafnie nazywa przyczynę. Auto-bypass (`orchestrator.py:435-450`) kontynuował jednak mutowanie promptów.

### III.2.3. Weryfikacja obejmuje cały workspace, nie hiperkrawędź zadania

Docstring `_run_verification_step` mówi o „Edge-Scoped Layer 3 verification", ale:
- `run_isolated_tests` (`test_runner.py:61-83, 114-130`) importuje **każdy** moduł i uruchamia **każdy** `test_*.py` przy każdym zadaniu;
- `verification.py:281-285`: dowolny błąd z tej puli ustawia `code_audit = FAIL`, także dla zadania dokumentacyjnego. Pominięcie audytu kodu dla `is_doc_scope` (`:131-137`) jest kilka linii dalej nadpisywane przez wynik deterministyczny;
- `verification.py:328`: `failed_file = node_path`, czyli plik zadania, a nie plik, w którym jest błąd.

**Skutki w przebiegu:**
- Od T8 każde kolejne zadanie zaczynało od porażki odziedziczonej. Pierwsza weryfikacja T10 (`run_experiment.py`) miała 30 nieudanych testów i ~20 błędów kolekcji niezwiązanych z tym plikiem. Weryfikacja T8 (`environment.py`) o 16:40 oblała m.in. na błędzie składni w `plot_results.py`.
- **T12 (pisarz, rozdział 3) oblał przez `IndentationError` w `test_trainer.py`.** Naprawy poszły do `test_trainer.py`, potem zadziałało `HARNESS_BUG_REPORTED` i T12 został `FAILED`. Reguła blokowania zadań na tym samym pliku (`orchestrator.py:296-304`) zablokowała wtedy **T13 (rozdział 4)**: w logu nie ma wpisu `[BUILDING] Zadanie T13`, a po T12 od razu startuje T14. Rozdział 4 nie powstał przez błąd wcięcia w pliku testu.
- Sygnatura błędu (`common.py:58-86`) to zbiór odcisków `plik:reguła` **wszystkich** ustaleń w workspace. Każda zmiana gdziekolwiek, choćby inny zestaw nieudanych testów, bo odcisk pytest zawiera nazwę testu i słowo po ` - `, daje nową sygnaturę. `seen_evo` z P3 zablokował W4 tylko w 3 z 34 cykli, a eskalacja do `REPORT_HARNESS_BUG` zadziałała raz.

### III.2.4. Warstwa 4 przypisuje winę agentowi zadania, nie autorowi błędu

`orchestrator.py:336`: `failed_agent = task["assigned_agent"]`. Klucz ewolucji to `(failed_agent, sygnatura)`, a mutacja trafia do tego agenta.

| zadanie (agent) | plik z błędem (autor) | mutacja |
|---|---|---|
| T10, T11 (`seed_coder`, `run_experiment.py`) | `test_trainer.py` (`seed_tester`) | 5× `seed_coder`: „decorators … @patch … indentation" |
| T12 (`seed_writer`, `thesis.md`) | `test_trainer.py` (`seed_tester`) | `seed_writer`: „When generating Python test code, ensure strict indentation…" |
| T8 (`seed_tester`, rozwiązane na `environment.py`) | `agent.py`, `environment.py` (`seed_coder`) | `seed_tester`: reguły o sygnaturach `__init__` |

Pozostałe obserwacje W4:
- **Reguły to banały składniowe albo opis API, który powinien być danymi.** Z 28 reguł 15 mówi „zamykaj stringi / pilnuj wcięć / nawiasów / dwukropków". 11 każe „trzymać się rzeczywistych sygnatur" (`__init__`, `step`, `reset`), których agent nie dostaje (§III.2.2 a). 2 dotyczą importów i formatu odpowiedzi. Błąd składni nadal pojawiał się w 17% odpowiedzi do końca przebiegu. Prompty urosły: `seed_coder` 3877 → 6335 B (+63%), `seed_tester` 2669 → 4358 B (+63%), `seed_writer` 7115 → 7598 B.
- **Błędy składni pochodzą z modelu, nie z materializera.** Sprawdzone na wszystkich 158 wersjach: heurystyka `_normalize_raw_code` (`building.py:43-49`) nie uruchomiła się ani razu, a 27 plików było nieparsowalnych już w surowej odpowiedzi. Przykłady: `def reset(self) -> Tuple[…] |` zamiast `:` (`environment.py`, 15:57), plik zaczynający się od `"""import numpy as np` (`agent.py`, 16:04), `f\"Unexpected header: {header}\n` bez cudzysłowu zamykającego (surowy JSON, 18:52). Wyklucza to powtórkę błędu `\n` z Audytu I.
- **Rola architekta myli się z rolą kodera.** Jedna odpowiedź `evolution_architect` to gotowy plik (`"action": "update_file"`, pełny `run_experiment.py`). E1 zadziałało poprawnie (`UNKNOWN_ACTION`, nic nie zapisano).
- **Parser `files_in_error` w `_report_harness_bug`** (`evolution.py:299`) bierze tekst przed pierwszym `:` z odcisku zastępczego. Dla ruffowego `invalid-syntax` (bez kodu reguły `_RUFF_FINDING` go nie łapie) daje to „plik" `"Ruff lint failure"`.

### III.2.5. Nawrót P10 pkt 4: harness narzuca 6 rozdziałów

Planista zaplanował **4** rozdziały (`[PLANNING_RECON_TOC] … (4 rozdzialow, typ=inzynierska)`, `academic_blueprint.planned_chapters` ma 4 pozycje). Harness liczy jednak braki na sztywno względem 6:
- `verification.py:198`: `missing_ch = [i for i in range(1, 7) …]` i komunikat „Wymagane jest pełne 6 rozdziałów";
- `verification.py:372`: `chapters_missing = [n for n in range(1, 7) …]` w audycie faktów;
- skutek: kolejka generacji 1 zawiera `Q1_CH5` i `Q1_CH6` dla rozdziałów, których nie ma w planie.

Mapa słów kluczowych na numery rozdziałów (`verification.py:183-194`: „metodologia" → 5, „system" → 3 itd.) to ten sam katalog `if`-ów, który P10 miało usunąć z profilu domeny.

### III.2.6. Nawrót P1 pkt 3 / P8 pkt 3 / P14: pozostałości `results.csv`

Punkt wejścia zapisuje `results/experiment_results.csv` (węzeł `n15`). Harness wciąż zakłada `results.csv` w korzeniu:
- `common.py:165`: rola `results` → `"results.csv"`; leczenie planu dopisało T14 na ten plik;
- `hypergraph_matrix.json`: **węzeł-widmo `n22` `results.csv`** (`kind: derived`, `degree 4`, `weight 3.0`), a pliku nie ma na dysku. Łamie to P1 pkt 3, a zadanie T14 skierowane na węzeł `derived` łamie P8 pkt 3;
- `verification.py:380`: audyt faktów czyta `workspace/results.csv`, więc `csv_columns` jest zawsze puste;
- `experiment_runner.py:133-135` kasuje `results.csv` przed uruchomieniem; `building.py:82` ma domyślną nazwę `results.csv` dla `csv_content`.

### III.2.7. Limity modelu bez kontroli

- **Ucięta odpowiedź pisarza.** T12 (18:13:47): 24 360 znaków JSON urwane w środku bloku TikZ. Zadziałał limit `num_predict=8192` (`connection.py:263`), wynik się nie sparsował, a odpowiedź była pusta. Dyrektywa „dla rozdziału 3 użyj INLINE TikZ" w `grounded_hypergraph_state` zwiększa długość odpowiedzi właśnie w tym rozdziale. Harness nie sprawdza `done_reason == "length"`.
- **Przepełnienie kontekstu.** Szacunek przy 3,5 znaku na token: 13 z 43 promptów `code_auditor` przekracza `num_ctx=32768` (maks. 290 tys. znaków), do tego 2 prompty `remediation_planner` (181 tys.) i 2 `evolution_architect` (180 tys.). Ollama ucina wtedy początek promptu bez błędu. `prompt_eval_count` nie jest zapisywany w trace, więc nie da się tego potwierdzić post factum.
- **`code_auditor` (LLM) nie ma wpływu na wynik.** Werdykt jest nadpisywany wynikiem pytest/ruff (`verification.py:281-294`): FAIL przy błędach, PASS bez nich. Odpowiedzi: 26 FAIL, 4 PASS, 13 bez werdyktu. To 12,9 min inferencji bez wpływu na decyzję.
- **Eksperyment po każdej zmianie kodu.** `_refresh_experiment_after_code` (`building.py:300-314`) uruchamia pełny eksperyment (tu: 100 000 epizodów × 3 ziarna, limit 180 s) po każdym zapisie `.py`, także po zapisie testu.

### III.2.8. Jakość treści: twierdzenia bez pokrycia w pracy

`thesis.md:125` twierdzi, że „przed uruchomieniem głównego eksperymentu przeprowadzono walidację jednostkową… zweryfikowany w testach `\ref_ast{test_environment.py:TestEnvironmentSetup}`". Te testy w chwili zapisu i na końcu przebiegu **nie przechodzą** (3 z 7 w `test_environment.py`). Wskaźnik `\ref_ast` sprawdza tylko istnienie symbolu, a nie to, że test przechodzi. To luka kontraktu formy z P9. Do tego zmienność plików testów unieważnia wskaźniki: `Q1_REFS` dotyczy `TestTrainerTrainOutput`, które zniknęło przy kolejnym przepisaniu `test_trainer_validation.py`.

---

## III.3. Co zadziałało — nie ruszać

- **§II.13:** sandbox startuje z pustymi plikami stanu (historia ewolucji zawiera tylko 75 zdarzeń tego przebiegu); punkt wejścia jest budowany po modułach (T10 po T3–T9); `academic_blueprint.entrypoint` jest w ładunku buildera.
- **P15 (częściowo):** nieudane zadanie blokuje tylko zadania na tym samym pliku, więc kolejka szła dalej (T9…T14). Generacja 1 została zbudowana z audytu faktów.
- **P11:** zero zadań naprawczych z błędów mechanicznych lintera; blokowały tylko `invalid-syntax` i `F821`.
- **P5:** odpowiedź w złym kształcie dała jawny `MaterializationError` (T10_FIX_1_ENV), a nie ciche porzucenie.
- **E1, E2, E6:** `UNKNOWN_ACTION`, `MUTATION_SKIPPED_NO_RULE` i `HARNESS_BUG_REPORTED` wystąpiły i zostały zapisane.
- **Planowanie:** prerejestracja metryk i punktu wejścia w blueprincie; `references.bib` z arXiv; rozdziały 1–3 z wskaźnikami `\ref_ast` do `config.py`.
- **Część kodu jest poprawna:** `test_agent.py` 10/10, `test_run_experiment.py` 2/2, wszystkie pliki `.py` w stanie końcowym się kompilują.

---

## III.4. Mapa nawrotów

| ustalenie wcześniejsze | stan w tym przebiegu |
|---|---|
| Audyt I §4.4 — kozioł ofiarny `core.py` | **nawrót w nowej postaci:** kozłem jest agent zadania (§III.2.4) i węzeł zadania (`failed_file = node_path`) |
| Audyt I §5.4 — brak szybkiej pętli składniowej w agencie | **nie wdrożone;** 27/158 nieparsowalnych odpowiedzi idzie przez pełną pętlę W3 → W4 → W1 → W2 |
| P3 / E4 — sygnatura + `seen` | wdrożone, ale **nieskuteczne** przy weryfikacji całego workspace'u (3/34 pominięć) |
| P1 pkt 3 — węzeł bez pliku | **nawrót:** `n22 results.csv` |
| P8 pkt 3 — zakaz zadań na węzłach `derived` | **nawrót:** T14 na `n22` (zadanie dopisane przez leczenie planu, nie z audytu) |
| P10 pkt 4 — liczba rozdziałów z szablonu, nie z harnessu | **nie domknięte:** `range(1, 7)` w dwóch miejscach |
| P14 — koniec wstrzykiwania `results.csv` | **pozostałości** w 4 miejscach (§III.2.6) |
| P15 — przebieg zawsze kończy się artefaktem | **nie obejmuje wyjątków narzędzi** (§III.2.1) |
| E6 — `REPORT_HARNESS_BUG` | działa, ale z błędem parsowania pliku i rzadko się uruchamia |

---

## III.5. Plan naprawy (R1–R13)

### R1. Timeout narzędzia to wynik weryfikacji, nie wyjątek — **najpilniejsze**
1. `test_runner.py`: każde `subprocess.run` (import, pytest, ruff, walidatory, Docker) w `try/except subprocess.TimeoutExpired` → błąd w `errors` z nazwą pliku/polecenia i statusem `FAIL`.
2. Pytest z `-o faulthandler_timeout=<N> -o faulthandler_exit_on_timeout=true` (wbudowane w pytest 9.1.1), żeby błąd wskazywał zawieszony test i linię, a nie tylko „przekroczono 30 s".
3. `benchmarks/runner.py:316`: `try/except Exception` wokół `orch.run` → status `CRASHED` z tracebackiem w `benchmark_summary.json` i w logu, zamiast cichego końca procesu.

**Kryterium (test):** workspace z testem `while True: pass` → `run_isolated_tests` zwraca `FAIL` z nazwą testu i nie rzuca wyjątku; przebieg mock z takim testem kończy się `COMPLETED_WITH_GAPS`.
**Rozmiar:** mały. **Ryzyko:** niskie.

### R2. Eksport API klas
`import_sync.extract_hyperedge_exports`: dla każdej klasy publicznej sygnatury jej metod publicznych i `__init__` (`ast.unparse(args)` + typ zwracany), np. `"QLearningAgent.choose_action": "def choose_action(self, state, available_actions) -> int"`. Przy `SyntaxError` zostawić ostatni znany eksport i oznaczyć go jako nieaktualny, zamiast zwracać pustą listę.
**Kryterium:** ładunek testera dla modułu z klasą zawiera sygnatury wszystkich metod publicznych.
**Rozmiar:** ~20 linii. **Ryzyko:** niskie; zwiększa ładunek o kilkaset znaków.

### R3. Routing bez dopasowania podciągu
`routing.py:181-191`: najpierw krok 4 (jawna ścieżka z `target_node`/`target_file`, która wygląda na plik workspace → nowy węzeł), dopiero potem heurystyka z opisu. W heurystyce nazwa pliku dopasowywana z granicą tokenu (`(?<![\w/.-])environment\.py\b`), żeby `test_environment.py` nie pasowało do `environment.py`. Zadanie bez pliku docelowego (`results/run_output.txt`, czyli „uruchom eksperyment") nie jest zadaniem buildera.
**Kryterium (test):** zadanie z `target_node="test_environment.py"` i opisem wymieniającym oba pliki trafia na nowy węzeł `test_environment.py`.
**Rozmiar:** mały. **Ryzyko:** niskie.

### R4. Weryfikacja zawężona do hiperkrawędzi zadania
1. Pytest tylko dla testów sprzężonych z węzłem docelowym (aktywne krawędzie) i dla plików zapisanych w tym kroku; import tylko tych modułów. Pełny zestaw zostaje w `_audit_factual_state`, w kontroli stanu po kolejce i przy Gate 3.
2. Zadanie dokumentacyjne (`is_doc_scope`) nie oblewa na błędach kodu. Weryfikuje wskaźniki i strukturę, a stan kodu raportuje jako ostrzeżenie.
3. `failed_file` i węzeł naprawy z diagnostyki (`_workspace_paths_in`), nie z `node_path`.

**Kryterium (test):** zepsuty `test_b.py` niesprzężony z `a.py` nie oblewa zadania na `a.py`; zadanie pisarza przechodzi mimo zepsutego testu.
**Rozmiar:** średni. **Ryzyko:** średnie. Błędy niesprzężone wyjdą dopiero w audycie stanu, więc to on musi tworzyć dla nich zadania (to już robi).
**Zależność:** wymaga R3, bo bez poprawnych węzłów testów nie ma poprawnych krawędzi.

### R5. Wina przypisywana autorowi pliku w błędzie
Materializer zapisuje w węźle `last_writer` (agent i zadanie). W `_repair_task` agentem ewolucji jest `last_writer` pliku wskazanego przez diagnostykę, a nie `task.assigned_agent`. Gdy plików z błędem jest kilka, po jednym kluczu ewolucji na autora.
**Kryterium (test):** błąd w `test_x.py` zapisanym przez `seed_tester`, wykryty w zadaniu `seed_coder`, nie mutuje `seed_coder`.
**Rozmiar:** mały–średni. **Ryzyko:** niskie.

### R6. Zakres zapisu buildera
Uprawnienia zapisu według roli: `seed_coder` nie zapisuje `test_*.py`, `seed_tester` zapisuje tylko `test_*.py` (i ewentualnie fixtury testowe). Zapis spoza uprawnień to `MaterializationError` z wyjaśnieniem, kogo poprosić o zmianę. Plik spoza celu i jego bezpośrednich sąsiadów w grafie: zapis dozwolony, ale logowany jako `OFF_TARGET_WRITE`.
**Kryterium:** w przebiegu nie ma zapisu testu przez kodera ani modułu przez testera.
**Rozmiar:** mały. **Ryzyko:** średnie, bo zmienia charakter P2. Decyzja w **Q12**.

### R7. Szybka pętla składniowa w agencie (Audyt I §5.4)
W materializerze `ast.parse` każdego `.py` przed zapisem. Przy `SyntaxError` jedno natychmiastowe ponowienie tego samego agenta z komunikatem (`plik:linia: błąd` + 3 linie kontekstu), bez W4 i W1, i bez zapisu wersji nieparsowalnej. Błąd składni po ponowieniu idzie zwykłą ścieżką, ale nie generuje reguły W4, bo reguły „zamykaj stringi" nie zmieniły częstości błędu (§III.2.4).
**Kryterium:** w `failure_ledger.json` nie ma reguł o składni Pythona; nieparsowalny plik nigdy nie trafia na dysk.
**Rozmiar:** mały. **Ryzyko:** niskie; koszt to jedno dodatkowe wywołanie w ~17% kroków zamiast pełnego cyklu.

### R8. Liczba i rola rozdziałów z blueprintu
`verification.py:183-210` i `:372`: wymagane rozdziały = `academic_blueprint.planned_chapters` (numery i tytuły), a brak blueprintu oznacza brak wymogu liczby. Usunąć mapę słów kluczowych na numery i rozpoznawać rozdział po numerze z nagłówka.
**Kryterium (test):** plan na 4 rozdziały z kompletnymi 4 rozdziałami przechodzi Gate 3; kolejka nie zawiera zadań na rozdziały 5–6.
**Rozmiar:** mały. **Ryzyko:** niskie.

### R9. Koniec `results.csv` w harnessie
Rola `results` rozwiązywana z grafu (węzły `derived` z krawędzią `produces` od punktu wejścia), nie stałą z `common.py:165`. Audyt faktów czyta wszystkie CSV `derived`. `experiment_runner` nie kasuje plików po nazwie. Leczenie planu nie dopisuje zadań na węzły `derived`, bo wynik powstaje z uruchomienia, nie z edycji. `ensure_node` nie tworzy węzła `derived` dla pliku, którego nie ma.
**Kryterium (test):** projekt zapisujący `out/metrics.csv` ma `csv_columns` w audycie, a w grafie nie ma węzła bez pliku.
**Rozmiar:** średni. **Ryzyko:** niskie.

### R10. Limity modelu jawnie
1. Przed wywołaniem: szacowany rozmiar promptu względem `num_ctx` → przy przekroczeniu wybór ustaleń (`_fit_items`), a nie ciche ucięcie przez Ollamę. Zapisywać `prompt_eval_count`/`eval_count`/`done_reason` w `agent_trace.jsonl`.
2. `done_reason == "length"` → jawny błąd „odpowiedź ucięta" i ponowienie z mniejszym zakresem (np. jedna sekcja rozdziału), a nie pusta odpowiedź.
3. `code_auditor` wołany tylko wtedy, gdy pytest i ruff przechodzą (jedyny przypadek, w którym może wnieść coś ponad wynik deterministyczny), albo wcale.

**Kryterium:** w trace żadne wywołanie nie przekracza `num_ctx`; brak pustych odpowiedzi bez przyczyny.
**Rozmiar:** mały–średni. **Ryzyko:** niskie.

### R11. Auto-bypass HITL nie może wybierać pętli, którą pytanie kwestionuje
W trybie nieinteraktywnym propozycja HITL architekta jest zapisywana razem z wariantami. Jeśli jeden z wariantów to deterministyczne narzędzie, które harness ma (po R2 i R4: walidacja API przez kontrakt test↔moduł), zostaje wybrany ten wariant. W pozostałych przypadkach zadanie kończy się `HARNESS_BUG`/luką w pracy zamiast kolejnych mutacji. Decyzja w **Q14**.
**Rozmiar:** mały. **Ryzyko:** niskie.

### R12. Drobne
- `evolution.py:299`: `files_in_error` z `_workspace_paths_in`, nie z tekstu przed `:`.
- `_issue_fingerprints`: ruffowe `invalid-syntax` (bez kodu) jako `plik:invalid-syntax`; odcisk pytest bez słowa po ` - ` (to treść asercji, nie typ wyjątku).
- `_refresh_experiment_after_code`: nie uruchamiać eksperymentu po zapisie pliku testu.

### R13. Kontrakt formy: testy jako dowód
Wskaźnik do symbolu w pliku `test_*.py` w pracy jest rozwiązywalny tylko wtedy, gdy ten test przechodzi w ostatnim audycie. W przeciwnym razie jest to błąd symboliczny „twierdzenie o weryfikacji bez pokrycia".
**Rozmiar:** mały. **Ryzyko:** niskie; przebiegi z nieprzechodzącymi testami jawnie oblewają audyt pracy.

---

## III.6. Kolejność

1. **R1**: bez tego żaden następny przebieg nie musi się zakończyć.
2. **R3 → R2 → R4 → R5**: usuwają przyczynę pętli (brak źródła prawdy o API, weryfikacja globalna, zła wina). R3 przed R4, bo R4 opiera się na poprawnych węzłach testów.
3. **R7, R6**: ograniczają koszt błędów modelu i ping-pong kodera z testerem.
4. **R8, R9**: domknięcie P10 pkt 4 i P14.
5. **R10–R13**.

## III.7. Pytania do recenzenta

| # | pytanie | domyślnie, jeśli bez decyzji |
|---|---|---|
| **Q12** | R6: twardy zakaz zapisu (koder ↛ testy, tester ↛ moduły) czy tylko logowanie `OFF_TARGET_WRITE`? | twardy zakaz według roli, logowanie dla pozostałych plików |
| **Q13** | R4: pełny pytest tylko w audycie stanu i przy Gate 3 — akceptowalne, że błąd niesprzężony wyjdzie później? | tak |
| **Q14** | R11: w trybie nieinteraktywnym propozycja HITL architekta ma wybierać wariant deterministyczny czy kończyć naprawy zadania? | wariant deterministyczny, jeśli istnieje; inaczej koniec napraw z wpisem do luk |

## III.8. Linia bazowa do porównań (przebieg z 2026-11-12)

Metryki procesowe do porównania w następnym przebiegu (diagnostyka naprawy, nie ocena benchmarku — Q6):

| miara | 2026-11-12 |
|---|---|
| zakończenie przebiegu | crash, brak statusu |
| zadania DONE w generacji 0 | 7 / 14 |
| czas inferencji / zegara | 166 min / 183 min |
| cykle naprawcze (`remediation_planner`) | 34 |
| mutacje promptów | 28 |
| odpowiedzi `.py` nieparsowalne | 27 / 158 (17%) |
| różne API `agent.py` | 8 |
| zapisy builderów poza plikiem docelowym | 24 / 92 |
| prompty > `num_ctx` (szacunek) | 17 / 218 |

---

## III.9. Plan wdrożenia falami (2026-11-12)

**Założenie przyjęte w dyskusji:** zmiany przyrostowe, na istniejących mechanizmach harnessu, każda z liczbą do porównania z linią bazową z §III.8. Następna fala rusza dopiero wtedy, gdy przebieg po poprzedniej potwierdzi albo obali obawę, którą ma usuwać.

### Dodatkowe pomiary, na których opiera się plan

| co | wartość w przebiegu z 2026-11-12 |
|---|---|
| jedyny kanał między zadaniami | opis zadania, średnio ~380 znaków prozy |
| ładunek kodera: źródło edytowanego pliku / eksporty (same nazwy klas) / reszta | 31% / 11% / 25% (+33% prompt systemowy) |
| naprawy kodera, w których ładunek zawierał źródło jakiegokolwiek testu | **6 z 48** |
| wejście `remediation_planner` / `evolution_architect` | ~46 tys. znaków, z czego **87–90%** to `error_report` + ten sam tekst powtórzony w `remediation_directive` / `suggested_rule` |
| kształt odpowiedzi builderów | `files` (całe pliki) 60/92, `test_code` 28/92, `ast_edits` **3/92** |
| mediana wyjścia kodera | 6 tys. znaków, 56 s; ~9 s na 1 tys. znaków (~30 tokenów/s) |
| udział docstringów i komentarzy w plikach | 30–50%; komentarze to myślenie na głos („Wait, …", „Let's assume …"), przy `think: False` |
| prompt `seed_coder.md:18` | „docstrings: explain the algorithm, its complexity and the mathematical formulation" |

### Decyzje z dyskusji

- **Szkielet jest kluczowym zadaniem praktycznie każdej pracy.** Po researchu powstaje szkielet modułów, który kolejne zadania uzupełniają.
- **`think` zostaje wyłączone.** Przy ~30 tokenach/s blok myślenia o długości 1–2 tys. tokenów to 35–70 s dodatkowo na każde wywołanie (2–4 h na przebieg o skali z 2026-11-12). Projektowanie odbywa się raz, w zadaniu szkieletu o krótkim wyjściu. Pole `plan` w odpowiedzi też odpada.
- **Strażnik kontraktu odrzuca nieuzasadnioną zmianę sygnatury.** Agent zachowuje prawo zmiany API, ale musi ją nazwać (`contract_change` z uzasadnieniem).

### Fala 1 — wdrażana teraz

| # | zmiana | na czym się opiera | miara (linia bazowa) |
|---|---|---|---|
| 1.1 | **Timeout narzędzia = FAIL z nazwą zawieszonego testu**, nie wyjątek; `try` wokół `orch.run` w runnerze → status `CRASHED` z tracebackiem | R1; `faulthandler_timeout` z pytesta 9.1.1 | przebieg kończy się statusem (crash, brak statusu) |
| 1.2 | **Zadanie `SKELETON` po researchu**: wszystkie moduły planu z publicznymi sygnaturami, jednozdaniowym docstringiem i ciałami `raise NotImplementedError`; zadania modułów uzupełniają ciała | prompt planera („Increment 1 — interfaces"), leczenie planu jak `_entrypoint_after_modules` | różne API `agent.py` (8), DONE w gen. 0 (7/14) |
| 1.3 | **Eksport metod klas** do `exports.signatures` (`Klasa.metoda`) | R2; `import_sync.py` | j.w.; tester widzi sygnatury |
| 1.4 | **Strażnik kontraktu**: po szkielecie publiczne sygnatury modułów to kontrakt; zapis, który je zmienia lub usuwa bez `contract_change: {reason}`, jest odrzucany `MaterializationError` z różnicą sygnatur; nowe symbole wolno dodawać | `MaterializationError` (P5) | wersje API; zdarzenia `CONTRACT_CHANGED` |
| 1.5 | **Naprawy jako edycje symboli, krótkie docstringi**: istniejący plik zmieniany przez `ast_edits` (także metod: `Klasa.metoda`), `files` dla nowych plików; docstring = jedno zdanie + argumenty | `ast_edits` już w materializerze | mediana wyjścia kodera (6 tys. znaków / 56 s), udział `ast_edits` (3/92) |
| 1.6 | **Krótszy raport błędu**: pytest `--tb=short`; dyrektywa naprawcza i `suggested_rule` bez powtórzenia listy błędów | flaga pytesta, jedno pole | wejście planera i architekta (~46 tys. znaków) |
| 1.7 | **Źródło nieprzechodzących testów w ładunku naprawy** (funkcje testowe z ostatniego raportu) | regex `_PYTEST_FINDING` + `ast` | naprawy kodera z testem w kontekście (6/48) |

### Fala 2 — warunkowa, po pomiarze fali 1

| zmiana | uruchamiamy, jeśli w przebiegu po fali 1… |
|---|---|
| **R4** weryfikacja zawężona do sąsiadów pliku; zadanie pisarza nie oblewa na błędach kodu | zadania nadal oblewają na błędach w plikach, których nie dotyczą, albo rozdział jest blokowany przez test |
| **R5** wina przypisywana autorowi pliku w błędzie (`last_writer` w węźle) | ewolucja nadal mutuje agenta, który nie pisał pliku z błędem |
| **R3** routing bez dopasowania podciągu | zadanie na `test_X.py` nadal trafia na `X.py` (po 1.2 częściej będą to zadania uzupełniania, ryzyko maleje, ale nie znika) |
| **R7** szybka pętla składniowa w agencie | udział nieparsowalnych odpowiedzi nadal > ~5% (po 1.5 odpowiedzi są krótsze, więc powinien spaść) |
| **R8** liczba rozdziałów z blueprintu; **R9** koniec `results.csv` w harnessie | zawsze. To nawroty z Audytu II, ale nie blokują pomiaru fali 1, więc idą osobno |
| `code_auditor` (LLM) tylko przy zielonym pytest / usunięty; eksperyment na kamieniach milowych zamiast po każdym zapisie `.py` | czas weryfikacji i eksperymentu > ~15% zegara |

### Fala 3 — po fali 2

- **Prompty od nowa** (planer naprawczy, architekt i pisarz częściowo poprawieni już w fali 1, §III.10 pkt 1.8; reszta: `task_planner`, badacze, audytorzy, ton wszystkich): rola i cel → co agent dostaje → krótki przykład dobrej odpowiedzi → format. Zakazy tylko tam, gdzie harness je egzekwuje, podane jako fakt. Prawo agenta do propozycji: nowy moduł, zmiana kontraktu, zgłoszenie do właściciela pliku.
- **Polityka ewolucji:** reguła dopiero przy wzorcu (ten sam rodzaj błędu u tego samego agenta w ≥ 2 różnych zadaniach), z datą ważności. Usuwana, jeśli częstość błędu nie spadła.
- **Właściciel pliku** (twardo albo miękko, Q12) i zgłoszenia `issue` zamiast przepisywania cudzych plików.
- **R10, R11, R12, R13** z §III.5.

### Kryterium sukcesu fali 1 (następny przebieg 01)

Przebieg kończy się statusem. `agent.py` ma ≤ 2 publiczne API (szkielet + ewentualna jawna zmiana). DONE w generacji 0 > 7/14. Mediana wyjścia kodera przy naprawach < 3 tys. znaków. Wejście planera naprawczego < 20 tys. znaków. Naprawy z testem w kontekście ≥ 80%.

---

## III.10. Realizacja fali 1 (2026-11-12)

Wdrożone na `main`, bez commitów. Weryfikacja: `pytest tests` **125/125** (było 113; +12 nowych w `tests/test_wave1_contract.py`, 2 istniejące testy dostosowane do nowego zadania), `ruff check adk tests main.py` czysty, w tym `ARG`. Benchmarku na modelu nie uruchamiałem. Kontrole na danych z przebiegu z 2026-11-12 opisane przy pozycjach.

### Co zostało zmienione

**1.1 Timeout jako ustalenie, nie wyjątek**
- `adk/tools/verification/test_runner.py`: nowa funkcja `_run_tool`. Każde wywołanie podprocesu (import modułu, pytest, ruff, walidatory, Docker) zamienia `TimeoutExpired` na wpis w `errors` (ruff: w `lint_warnings`, nieblokujący), zamiast rzucać.
- Pytest dostaje `-o faulthandler_timeout=20 -o faulthandler_exit_on_timeout=true`, a jego limit zewnętrzny wzrósł z 30 s do 120 s (ostatnia linia obrony, bo pojedynczy test i tak jest przerywany po 20 s). `_condense_hang` zostawia ze zrzutu stosu tylko ramki z plików workspace'u.
- `adk/benchmarks/runner.py`: `orch.run` w `try/except`. Wyjątek → status `CRASHED`, wpis `ORCHESTRATOR_CRASHED` z tracebackiem w logu, pole `orchestrator_error` w podsumowaniu, a dalsza część runnera (kopia artefaktów, publikacja) wykonuje się normalnie.
- **Kontrola na danych:** kopia workspace'u z 2026-11-12 → `run_isolated_tests` zwraca `FAIL` po 23 s z komunikatem „test zawiesił się… `test_trainer_validation.py`, line 64 in `test_train_calls_agent_update` → `trainer.py`, line 61 in `train`" (wcześniej: `TimeoutExpired` po 32 s i koniec procesu).

**1.2 Zadanie `SKELETON`**
- `adk/orchestration/planning.py`: `_skeleton_first` w leczeniu planu (tryb `multi_cycle_waves`). Gdy plan ma ≥ 2 moduły kodu (`.py`, nie `test_*`), przed pierwszym zadaniem kodu staje zadanie `SKELETON` (`seed_coder`) z listą wszystkich modułów planu i punktem wejścia w opisie. Szkielet zgłoszony przez planistę (id `SKELETON` albo słowa „szkielet/skeleton/stub" w opisie) jest zachowywany, przesuwany na to miejsce i uzupełniany o listę modułów. Aliasy ról (`v1`…`v5`) są rozwiązywane na pliki.
- `adk/agents/planning/task_planner.md`: przyrost 1 kończy się jednym zadaniem szkieletu; przyrost 2 to uzupełnianie modułów szkieletu i testy pisane wobec jego sygnatur.
- `adk/agents/building/seed_coder.md`: nowa sekcja „Skeleton first, then fill in". **Usunięta sprzeczność:** prompt zakazywał stubów (`No Placeholders`), a szkielet ich wymaga. Teraz zakaz obowiązuje poza szkieletem.

**1.3 Eksport metod klas**
- `adk/tools/building/import_sync.py`: `class_method_signatures`. `exports[plik].signatures` zawiera `Klasa.__init__` i każdą publiczną metodę z typami i typem zwracanym. Builder i tester widzą API klasy, a nie tylko jej nazwę.

**1.4 Strażnik kontraktu**
- `adk/tools/verification/contract_check.py`: `public_api` (funkcje, klasy, `Klasa.metoda` → nazwy parametrów; typy i wartości domyślne nie są częścią kontraktu), `is_contract_module` (kod, nie testy), `interface_contract_breaches`.
- `adk/orchestration/building.py`:
  - Odpowiedź buildera jest stosowana **atomowo**: `_materialize_workspace_artifact` zapamiętuje stan każdego pliku, którego dotyka, i przy `MaterializationError` przywraca wszystkie.
  - Po zadaniu szkieletu (i jego naprawach, id `SKELETON…`) publiczne API modułów kodu trafia do `state/interface_contract.json` (zdarzenie `CONTRACT_ESTABLISHED`).
  - Każdy późniejszy zapis, który usuwa lub zmienia zakontraktowaną sygnaturę bez `contract_change: {reason}`, jest odrzucany z listą różnic. Z uzasadnieniem zapis przechodzi, kontrakt się aktualizuje i powstaje zdarzenie `CONTRACT_CHANGED`. Nowe symbole dołączają do kontraktu bez formalności.
- Bez pliku kontraktu (brak szkieletu) strażnik nie działa, więc zachowanie dla projektów jednomodułowych jest bez zmian.
- `adk/orchestration/common.py`: `contract_change` w `_METADATA_KEYS`; `is_skeleton_task`, `SKELETON_TASK_ID`. `adk/orchestrator.py`: naprawy zadania szkieletu dostają prefiks `SKELETON_`, bo mogą jeszcze kształtować interfejs.

**1.5 Edycje symboli i krótkie docstringi**
- `adk/tools/building/ast_editor.py`: `edit_ast_node` obsługuje `Klasa.metoda`. Podmienia albo dopisuje metodę wewnątrz klasy; brak klasy lub brak `def metoda` w kodzie edycji daje błąd `TARGET_NOT_FOUND`. Wcześniej taka edycja zostałaby dopisana jako funkcja modułu.
- `adk/orchestration/building.py`: odrzucona edycja (`SYNTAX_GUARD_REJECTED`, `TARGET_NOT_FOUND`) to `MaterializationError` dla agenta i cofnięcie całej odpowiedzi. **Wcześniej była cicho pomijana**, a odpowiedź liczyła się jako zapisana (luka P5).
- Prompty: koder i tester zmieniają istniejący plik przez `ast_edits` (`files` dla nowych plików i szkieletu); docstring to jedno zdanie (+ argumenty i wartość zwracana), rozumowanie w `summary`, nie w komentarzach; tester pisze testy wyłącznie wobec `exports.signatures`, jeden plik testów na moduł, test musi się szybko kończyć (pętle z mockami mają osiągalny koniec). Każdy zgłasza w `summary` niezgodność z plikiem drugiej roli, zamiast go przepisywać.

**1.6 Krótszy raport błędu**
- Pytest z `--tb=short`.
- `adk/orchestrator.py`, `_repair_task`: `remediation_directive` (trafia do planera jako dyrektywa i do architekta jako `suggested_rule`) nie powtarza już listy ustaleń, tylko wskazuje zadanie, węzeł i raport. Ustalenia płyną raz, w raporcie. Opis zadania zapasowego (gdy planista nie zwróci zadań) nadal zawiera ustalenia, bo to on trafia do buildera.

**1.7 Źródło nieprzechodzących testów w naprawie**
- `adk/orchestrator.py`: każde zadanie naprawcze (`_repair_cycle`, szybka naprawa kontraktu) dostaje `repair_of`.
- `adk/orchestration/building.py`: `_failing_test_sources` czyta ostatni `validation_report.json`, wyciąga linie `FAILED/ERROR plik::Klasa::test - komunikat` i dodaje do ładunku buildera `failing_tests: {plik::Klasa::test: {error, source}}`: do 6 testów, do 6 tys. znaków, źródło funkcji testowej przez `ast.get_source_segment`. Nie dotyczy pisarza ani badaczy.

**1.8 Prompty spójne z falą 1 (dopisane po dyskusji, 2026-11-12)**

Pełna przebudowa promptów zostaje w fali 3, żeby nie zaciemnić pomiaru. Poprawione teraz zostały tylko trzy prompty, które były **sprzeczne z falą 1** albo niosły czysty szum:
- `adk/agents/planning/remediation_planner.md`: kontrakt rozstrzyga spór test↔moduł (test odbiega od sygnatury → naprawia tester; kod nie robi tego, co obiecuje sygnatura → naprawia koder); zakaz wymyślania nowych nazw metod i sygnatur w opisie zadania (w przebiegu z 2026-11-12 planner dyktował API prozą, a ze strażnikiem takie zlecenia byłyby odrzucane); zmiana interfejsu tylko jawnie, z zadaniami dla użytkowników modułu; jeden właściciel pliku; obsługa zawieszonego testu. Kod: `_repair_cycle` przekazuje plannerowi `interface_contract` (wcześniej planner nie widział żadnych sygnatur).
- `adk/agents/evolution/evolution_architect.md`: reguła ma sens tylko wtedy, gdy zmienia zachowanie, które agent kontroluje, a harness go nie egzekwuje. Nie są warte reguły: składnia Pythona (strażnik składni), „używaj prawdziwych sygnatur" (dane + kontrakt), nazwy z jednego incydentu; brak informacji po stronie agenta → `REPORT_HARNESS_BUG`, powtarzalna kontrola → `CREATE_TOOL`. W przebiegu z 2026-11-12 15 z 28 reguł dotyczyło składni, a 11 sygnatur.
- `adk/agents/building/seed_writer.md` (7115 → 6189 B): usunięte 1,9 KB o klasach LaTeX (`ThesisPLodz`, `IEEEtran`, „ABSOLUTE BAN"). Pisarz zwraca sekcje Markdown, a szablon nakłada `thesis_publisher`, więc zostało jedno zdanie „nie pisz preambuły". „Kanon 6 rozdziałów" zastąpiony rozdziałami z `table_of_contents` planu. Dodane: limit długości odpowiedzi (~20 tys. znaków; dzisiejsza odpowiedź uciekła przy 24 tys.) i mały diagram; twierdzenie „zweryfikowano/przeszło" tylko wtedy, gdy ładunek to pokazuje (por. §III.2.8).
- `adk/orchestration/building.py`: dyrektywa w ładunku każdego buildera „dla Rozdziału 3 użyj INLINE TikZ" (numer rozdziału na sztywno, trafiała też do kodera i testera) zastąpiona ogólną: diagram rysuj inline zamiast odwoływać się do nieistniejącego pliku.

### Testy dodane (`tests/test_wave1_contract.py`)

Zawieszony test → `FAIL` z nazwą testu i pliku, bez wyjątku · sygnatury metod w eksporcie · edycja `Klasa.metoda` i błąd przy braku klasy · szkielet ustanawia kontrakt tylko dla modułów kodu · nieuzasadniona zmiana sygnatury odrzucona i plik przywrócony · zmiana z uzasadnieniem przyjęta i zapisana jako `CONTRACT_CHANGED` · uzupełnianie ciał i dodawanie metod bez formalności · odrzucona edycja cofa całą odpowiedź (także nowy plik z `files`) · leczenie wstawia szkielet ze wszystkimi modułami przed pierwszym zadaniem kodu · szkielet planisty zachowany i przesunięty · ładunek naprawy zawiera źródło nieprzechodzącego testu · wyjątek orkiestratora daje status `CRASHED` z komunikatem.

Dostosowane: `test_healing_keeps_planner_order_and_builds_entrypoint_after_its_modules` (kolejność liczona bez zadania szkieletu, które też celuje w punkt wejścia) i `test_elastic_task_count_preserves_custom_8_or_16_tasks_and_heals_missing_chapters` (liczba zadań planisty bez szkieletu + asercja, że szkielet jest dokładnie jeden).

### Zmiany zachowania, które zobaczysz w przebiegu

- W kolejce pojawi się zadanie `SKELETON` przed pierwszym modułem; w `state/` plik `interface_contract.json`; w historii `CONTRACT_ESTABLISHED`, ewentualnie `CONTRACT_CHANGED` z uzasadnieniem.
- Odpowiedź, która cicho zmienia API, wraca do agenta jako błąd z różnicą sygnatur; w logu jako wyjątek budowania zadania.
- Zawieszony test daje porażkę z nazwą testu, a nie koniec procesu.
- Pliki zmieniane przez `ast_edits` są renderowane przez `ast.unparse`: **komentarze w takim pliku znikają**, formatowanie się normalizuje, docstringi zostają. Przy 30–50% komentarzy myślenia na głos to raczej zysk, ale to skutek uboczny, nie decyzja.

### Znalezione przy okazji, nienaprawione

- **Testy piszą do śledzonego `adk/state/evolution_history.json`**: 943 zdarzenia w HEAD, 1363 po dzisiejszych uruchomieniach testów (same `WEIGHT_ESCALATED`). Fixture `_setup_test_orchestrator` przekierowuje `matrix_path` i inne pliki stanu, ale nie `evolution_history_path`. Problem istniał przed falą 1 (plik był zmodyfikowany już na początku sesji).
- W trybie mock wymuszona porażka (`simulate_first_attempt_fail`) trafia w pierwsze zadanie roli `config`, a tym jest teraz często szkielet. W przebiegu mock 01 kontrakt był przez to ustanawiany kilka razy (naprawy `SKELETON_…`). W przebiegu live wymuszonych porażek nie ma.
- `_defend` (Gate 3) nadal powtarza ustalenia w dyrektywie. Poza zakresem 1.6, bo to inna pętla i występuje rzadziej.
- Szkielet bez zadeklarowanego punktu wejścia celuje w pierwszy moduł listy (często `config.py`); weryfikacja i tak obejmuje cały workspace, więc to tylko etykieta węzła.

### Co zmierzyć w następnym przebiegu 01 (porównanie z §III.8)

| miara | skąd | cel fali 1 |
|---|---|---|
| status zakończenia | `benchmark_summary.json` → `orchestrator_status` | dowolny status (nie crash bez statusu) |
| różne publiczne API `agent.py` (lub odpowiednika) | wersje z `agent_trace.jsonl`, `public_api` | ≤ 2 |
| `CONTRACT_CHANGED` i odrzucenia strażnika | `evolution_history.json`, log (`Zapis odrzucony`) | jawne, z uzasadnieniem; liczba odrzuceń do oceny, czy strażnik nie dokłada cykli |
| DONE w generacji 0 | `task_queue.json` / log | > 7/14 |
| mediana wyjścia kodera przy naprawach; udział `ast_edits` | `agent_trace.jsonl` | < 3 tys. znaków; > 3/92 |
| średnie wejście `remediation_planner` / `evolution_architect` | `agent_trace.jsonl` | < 20 tys. znaków |
| naprawy z `failing_tests` w ładunku | `agent_trace.jsonl` | ≥ 80% napraw po porażce pytesta |

Jeśli po przebiegu obawy z fali 2 się potwierdzą (porażki z cudzych plików, zła wina w W4, routing testów na moduły), uruchamiamy odpowiadające pozycje z tabeli fali 2.

---

# Audyt IV — 2026-11-13: Trzeci przebieg 01 po fali 1 — fałszywe porażki z harnessu, zakleszczenie edycji symboli, nieatomowa weryfikacja

**Data audytu:** 2026-11-13
**Przebieg:** `01_rl_tictactoe`, start 11:07:42 UTC (`ORCHESTRATOR_START`, `enable_layer4=True, include_docs=True, multi_cycle_waves=True`), modele (Ollama): LRM `qwen3.6:35b` (MoE, Q4_K_M, 22 GB), SML `gemma4:e2b` (7,2 GB); GPU RTX 5070 Laptop 8 GB VRAM, 64 GB RAM. *(Korekta 2026-11-14: pierwotnie błędnie podano `qwen3-coder:latest`.)* Audyt robiony **w trakcie przebiegu**; przebieg nie został przerwany.
**Analizowane artefakty:**
- `adk/logs/agent_trace.jsonl` (850 MB, 36 802 rekordy; analizowane rekordy od 11:07 UTC)
- `adk/logs/harness_process.log` (1 GB; bieżący przebieg od linii 16 264 265)
- kod: `adk/tools/verification/test_runner.py`, `adk/tools/building/ast_editor.py`, `adk/orchestration/building.py`

---

## IV.1. Podsumowanie

Teza wyjściowa („ładujemy za dużo do modeli”) potwierdza się tylko częściowo. Kontekst rośnie i jest zaśmiecony powtórzeniami, ale **pojedyncze wywołania nie są duże** (2–45 tys. znaków, ≤ ~10 tys. tokenów). Czas zjada **liczba wywołań**: harness sam produkuje porażki, odrzuca poprawne odpowiedzi modelu, a każda porażka uruchamia szeregowo 3–4 kolejne wywołania LLM (audytor → architekt ewolucji → planer naprawczy → koder).

- Po 1 h 40 min zegara (stan na 12:47 UTC): **203 wywołania LLM, 95 min czystej inferencji**. DONE: T1, SKELETON, T2, T3. T7 w 35. cyklu naprawczym. O 13:09 UTC przebieg doszedł do T9 i nadal krąży w naprawach.
- **~50 min (52% czasu LLM) to ścieżka porażki**: `remediation_planner` 22,5 min, `evolution_architect` 17,4 min, `code_auditor` 9,8 min.
- Co najmniej trzy z tych porażek wywołał harness, nie model (IV.2.1–IV.2.3). Czwarta przyczyna jest architektoniczna (IV.2.4): weryfikacja nie jest zawężona do węzła hipergrafu, więc wcześniejszy błąd w dowolnym pliku oblewa każde kolejne zadanie.

### Statystyki per agent (11:07–12:47 UTC)

| agent | wywołania | czas [min] | śr. czas [s] | prompt systemowy [tys. zn.] | śr. ładunek [tys. zn.] | max ładunek [tys. zn.] | śr. odpowiedź [tys. zn.] |
|---|---|---|---|---|---|---|---|
| seed_coder | 86 | 41,2 | 28,8 | 7,2 | 7,5 | 14,1 | 2,46 |
| remediation_planner | 34 | 22,5 | 39,6 | 3,9 | 16,7 | 31,6 | 2,47 |
| evolution_architect | 30 | 17,4 | 34,8 | 4,5 | 14,7 | 28,5 | 0,80 |
| code_auditor | 41 | 9,8 | 14,4 | 1,5 | 24,7 | 45,6 | 2,35 |
| task_planner | 1 | 2,0 | 119,3 | 8,5 | 2,4 | 2,4 | 7,34 |
| prompt_consolidator | 7 | 1,5 | 12,7 | 4,2 | 8,6 | 10,5 | 0,63 |
| background_researcher, task_critic_guard, seed_tester, symbolic_auditor | po 1 | 0,7 łącznie | — | — | — | — | — |

Największe pola ładunku (średnio na wywołanie): `code_auditor.test_report` 11,2 tys., `code_auditor.code_files` 10,9 tys., `remediation_planner.error_report` 12,9 tys., `evolution_architect.validation_report` 13,5 tys., `seed_coder.existing_content` 3,2 tys.

---

## IV.2. Diagnoza

### IV.2.1. Fałszywe błędy importu w `test_runner` (bug harnessu)

`adk/tools/verification/test_runner.py:100-116` dla każdego pliku `.py` wykonuje `python -c "import {py_f.stem}"` z `PYTHONPATH=workspace`. Moduły w podkatalogach (`src/run_experiment.py`) są importowane jako `import run_experiment`, więc zawsze dają `ModuleNotFoundError: No module named 'run_experiment'`. `src/__init__.py` daje `import __init__`. **Poprawny kod zawsze oblewa.**

Skutek w logu: SKELETON (11:10–11:20) i T2 (11:20–11:30) to ok. 20 minut, w których planer naprawczy diagnozuje „zepsutą strukturę pakietu”, a koder ją „naprawia”. Struktura była poprawna. Kolejne przepisania `run_experiment.py` wprowadziły realne błędy (F821 `seed`, a później niedomknięty string w linii 143).

### IV.2.2. Zakleszczenie edycji symboli w `ast_editor` (bug harnessu)

Dwa niezależne problemy, które razem dają pętlę bez wyjścia:

1. `adk/tools/building/ast_editor.py:31-41`: snippet jest parsowany bez `textwrap.dedent`. Metoda zwrócona naturalnie, z wcięciem klasy (`"    def reset(self) -> None: ..."`), daje `SyntaxError in new_code: unexpected indent` i edycja jest odrzucana.
2. `ast_editor.py:84-92`: jeśli istniejący plik ma `SyntaxError`, każda edycja AST jest odrzucana (`Existing file has SyntaxError`). Fala 1 (pkt 1.5) ustawiła `ast_edits` jako kanał napraw istniejących plików. **Plik z błędem składni nie może więc zostać naprawiony kanałem, którym naprawia się pliki.**

Przebieg zdarzeń dla `src/tictoc_game.py`:
- 12:28:41: koder (kanał `files`) zapisuje plik z uszkodzonym docstringiem `"""Resets the game board to initial state."""` + osobna linia `"""`. **Ten błąd pochodzi od modelu**: sprawdzono `parsed_output`, nie ma tam literalnych `\n` ani `\"`, więc `_normalize_raw_code` nie jest winny.
- 12:31:56, 12:40:00, 12:42:53: koder zwraca **poprawne** `TicTacToeGame.reset` jako `ast_edits`. Wszystkie trzy odrzucone (`unexpected indent`), a w kolejnych cyklach dodatkowo `Existing file has SyntaxError`.
- Analogicznie `src/run_experiment.py` (string w linii 143) i `src/tictoc_env.py` (niedomknięty nawias w linii 18).

### IV.2.3. Za ostra walidacja kształtu odpowiedzi w `_apply_builder_output` (bug harnessu)

`adk/orchestration/building.py:163-168` i `:255-262`:
- **Pusty plik nie może zostać zapisany.** `_normalize_raw_code("")` zwraca `None`, więc `files: [{filename: "src/__init__.py", content: ""}]` daje `MaterializationError: pola ['files'] nie pasują…`. Pusty `__init__.py` jest poprawny i typowy (SKELETON_FIX_1, 11:19).
- **Płaskie `{filename, content}` bez opakowania w `files` jest odrzucane** (SKELETON, 11:10 i 11:12). Normalizacja to jedna linia; zamiast niej mamy dwa pełne cykle naprawcze (koder + architekt + planer) tylko po to, żeby powiedzieć modelowi o opakowaniu.

### IV.2.4. Weryfikacja nie jest atomowa (architektura) — nawrót R4 z Audytu III

`run_isolated_tests` kompiluje, importuje i lintuje **cały workspace**, niezależnie od `target_node`. Inni audytorzy mają `SKIPPED_OUT_OF_EDGE_SCOPE`, test_runner hipergrafu nie używa.
- T2 (`config.py`, n10) oblewa przez `src/run_experiment.py` i `src/__init__.py`.
- T3 (`requirements.txt`, n11) oblewa przez składnię `config.py`.
- T7 (`src/q_learner.py`, n15) oblewa przez `run_experiment.py`, `tictoc_env.py` i `tictoc_game.py`. Planer naprawczy sam to diagnozuje: „Although task T7 targeted q_learner.py, the verification failure was triggered by … upstream dependencies”.

To unieważnia główną obietnicę harnessu (atomowe zadania, powiązania regulowane hipergrafem): każdy błąd w dowolnym węźle blokuje wszystkie kolejne zadania, a planer generuje rosnącą liczbę `_FIX_n` na cudzych węzłach. **Warunek uruchomienia R4 z §III.9 („zadania nadal oblewają na błędach w plikach, których nie dotyczą”) jest spełniony.**

### IV.2.5. Kosztowna ścieżka porażki

Każda porażka weryfikacji uruchamia szeregowo `code_auditor` (LLM czytający deterministyczne wyjście py_compile/ruff/pytest), `evolution_architect` (mutacja promptu) i `remediation_planner`, a dopiero potem kodera. Przy 15–55 s na wywołanie lokalnego modelu daje to ok. 1,5–2 min narzutu na porażkę, zanim koder w ogóle zobaczy błąd. Dla błędów deterministycznych (składnia, import, ruff) komunikat narzędzia jest już wystarczającą instrukcją naprawy.

Ewolucja reaguje na fałszywe porażki: 35 decyzji `MUTATE_AGENT` (stan na ~13:10 UTC), a prompt systemowy `seed_coder` urósł z 5 296 do 8 479 znaków (+60%). Reguły dopisywane są m.in. w reakcji na błędy z IV.2.1–IV.2.3. To nawrót „Prompt Poisoning” z Audytu I §5.6 oraz problemu z polityki ewolucji (fala 3).

### IV.2.6. Śmieci w kontekście

- `validation_report` dla `evolution_architect` (12:44:11) zawiera ten sam `SyntaxError in tictoc_game.py` ok. 25 razy. Raporty kumulują się między cyklami bez deduplikacji.
- Pełne wyjście ruff (z ramkami ASCII i kontekstem) trafia raz do `issues` i drugi raz do `warnings`. `code_auditor.test_report` ma stale ok. 17,8–19 tys. znaków, a `issues` 10–12 pozycji, z czego 9–11 unikalnych.
- Fala 1 pkt 1.6 („krótszy raport”) skróciła pytesta (`--tb=short`), ale nie objęła ruff ani akumulacji między cyklami.

### IV.2.7. Logi bez rotacji

`harness_process.log` ma 1 GB, a `agent_trace.jsonl` 850 MB. Każde wywołanie jest zapisywane w całości w obu plikach. Nawrót Audytu I §6.4. Dodatkowo polskie znaki w `harness_process.log` są zapisywane w złym kodowaniu (np. `ZWRĂ“CONO`, czyli UTF-8 czytane jako cp1250).

---

## IV.3. Pomiar względem kryteriów fali 1 (§III.10)

Stan na ~13:10 UTC, przebieg trwa.

| miara | cel fali 1 | 2026-11-12 | 2026-11-13 |
|---|---|---|---|
| status zakończenia | dowolny status | crash | przebieg trwa, brak crashu do 13:10 |
| DONE w generacji 0 | > 7/14 | 7/14 | 4 zadania (T1, SKELETON, T2, T3) po 1 h 40 min; nie do porównania przed końcem |
| mediana wyjścia kodera | < 3 tys. znaków | ~6 tys. | **2,2 tys.** ✔ |
| udział `ast_edits` w odpowiedziach kodera | > 3/92 | 3/92 | **84/115** ✔ (ale zob. IV.2.2: znaczna część odrzucona przez harness) |
| śr. wejście `remediation_planner` | < 20 tys. znaków | ~46 tys. | 21,9 tys. (max 35,6 tys.) — blisko celu |
| śr. wejście `evolution_architect` | < 20 tys. znaków | ~46 tys. | 20,1 tys. (max 33,1 tys.) — blisko celu |
| cykle naprawcze | — | 34 | 34 do 12:47 UTC (przebieg trwa) |
| mutacje promptów | — | 28 | 35 do ~13:10 UTC |

Wniosek: fala 1 zrobiła to, co miała (krótsze odpowiedzi, edycje symboli, mniejszy raport), ale **przeniosła wąskie gardło**. Edycje symboli stały się głównym kanałem, a `ast_editor` nie jest na to gotowy (IV.2.2). Nieatomowa weryfikacja (IV.2.4) pozostała najważniejszym źródłem kaskadowych porażek.

---

## IV.4. Plan naprawy (S1–S8)

| id | zmiana | miejsce | uzasadnienie | weryfikacja |
|---|---|---|---|---|
| **S1** | Import sprawdzany po ścieżce z kropkami względem workspace'u (`src/run_experiment.py` → `import src.run_experiment`); `__init__.py` jako import pakietu, nie `import __init__` | `test_runner.py:100-116` | IV.2.1, wszystkie porażki SKELETON/T2 | test: workspace z `src/__init__.py` + `src/a.py` przechodzi sanity check |
| **S2** | `textwrap.dedent` snippetu przed `ast.parse`; wstawiana metoda dostaje wcięcie klasy | `ast_editor.py:31-41` | IV.2.2 pkt 1 | test: `Klasa.metoda` z wcięciem 4 spacji jest przyjmowane |
| **S3** | Przy `Existing file has SyntaxError` fallback: przyjąć pełny plik (`files`) dla tego pliku albo podmienić symbol tekstowo po zakresie linii; komunikat dla agenta mówi wprost „plik jest nieparsowalny, zwróć cały plik w `files`” | `ast_editor.py:84-92`, `building.py` | IV.2.2 pkt 2, zakleszczenie | test: plik z SyntaxError da się naprawić jedną odpowiedzią |
| **S4** | Akceptacja pustej treści w `files` (pusty `__init__.py`) i normalizacja płaskiego `{filename, content}` do `files: [...]` | `building.py:145-168` | IV.2.3 | testy materializera |
| **S5** (= **R4**) | Weryfikacja zawężona do `target_node` i węzłów na jego hiperkrawędziach; błędy w pozostałych plikach idą do `warnings`, nie do FAIL | `test_runner.py`, `orchestration/` | IV.2.4 | test: zadanie na `config.py` przechodzi mimo SyntaxError w niezwiązanym `src/x.py` |
| **S6** | Szybka ścieżka dla błędów deterministycznych (składnia, import, ruff): od razu z powrotem do tego samego kodera z komunikatem narzędzia, bez `code_auditor`, `evolution_architect` i `remediation_planner`; pełna ścieżka dopiero po N nieudanych próbach. Pokrywa się z R7 i z pozycją fali 2 o `code_auditor` | `orchestration/building.py`, `orchestrator.py` | IV.2.5 | udział czasu ścieżki porażki < 25% (teraz 52%) |
| **S7** | Ewolucja promptów nie częściej niż raz na N porażek tego samego rodzaju u tego samego agenta i nigdy w reakcji na porażkę z S1–S4. Realizacja polityki z fali 3 | `evolution_architect`, `agent_mutator` | IV.2.5 | prompt `seed_coder` nie rośnie > 20% w przebiegu |
| **S8** | Deduplikacja `issues` między cyklami; ruff w formacie zwięzłym (`--output-format concise`), bez powtórzenia w `warnings`; rotacja logów i zapis w UTF-8 | `test_runner.py`, raport walidacji, logger | IV.2.6, IV.2.7 | `validation_report` < 8 tys. znaków; brak powtórzeń |

### Kolejność

1. **S1–S4** razem: kilkanaście linii kodu, usuwają porażki wytwarzane przez harness. Bez nich pomiar kolejnych zmian jest zaszumiony.
2. **S5** (R4): przywraca sens atomowych zadań i hipergrafu.
3. **S6, S8**: tańsza ścieżka porażki i czystszy kontekst.
4. **S7**: po S1–S5, żeby ewolucja uczyła się na prawdziwych błędach modelu.

### Uwaga o oczekiwaniach

Nawet po S1–S8 harness z lokalnym `qwen3.6:35b` (15–55 s na wywołanie) będzie wolniejszy niż jeden mocny model robiący całość w kilku wywołaniach. Architektura atomowych zadań ma przewagę dopiero wtedy, gdy typowe zadanie przechodzi w 1–2 wywołaniach. Teraz przechodzi w kilkunastu, głównie przez IV.2.1–IV.2.4.

### Co zmierzyć w następnym przebiegu 01 (porównanie z IV.3)

| miara | cel |
|---|---|
| porażki z `No module named` dla plików w `src/` | 0 |
| odrzucenia `unexpected indent` / `Existing file has SyntaxError` | 0 / każde kończy się fallbackiem S3 |
| zadania oblane wyłącznie przez błędy w plikach spoza hiperkrawędzi | 0 |
| udział czasu LLM na ścieżce porażki | < 25% |
| wywołania LLM na zadanie DONE | < 4 |
| wzrost promptu `seed_coder` w przebiegu | < 20% |

---

## IV.5. Stan końcowy przebiegu i ranking napraw (2026-11-14)

### Stan końcowy

- Przebieg urwał się 2026-11-13 o 13:11 UTC (ok. 2 h zegara) **bez statusu**. Nie powstał nowy `benchmark_summary.json` (ostatni z 2026-11-08). Nie ustalono, czy przerwano go ręcznie, czy proces padł.
- `task_queue.json`: **1/20 DONE** (T1, research). SKELETON i T2–T9: FAILED. T12: BLOCKED. Reszta: TODO.
- Trwale nieparsowalne: `src/run_experiment.py`, `src/tictoc_env.py`, `src/tictoc_game.py`.
- `src/q_learner.py`, `src/baseline_player.py`, `src/training_loop.py` **kompilują się poprawnie, a ich zadania (T7, T8, T9) są FAILED**. Oblały wyłącznie przez cudze pliki (IV.2.4).
- Dwa moduły konfiguracji: T4 miało cel n10 (`config.py`), a powstał też `tictoc_config.py` (nawrót R3).
- Dryf API: `tictoc_env.py` importuje `TicTacToe`, a w `tictoc_game.py` klasa nazywa się `TicTacToeGame`. Strażnik kontraktu tego nie wykrył, bo z nieparsowalnego pliku nie da się odczytać API.
- `src/__init__.py` robi `from . import tictoc_game, tictoc_env`. Po naprawie S1 jeden zepsuty plik i tak położy import każdego modułu `src.*`, więc S5 musi to uwzględnić (L1 w §IV.6.2).

### Ranking

| # | naprawa | dlaczego tak wysoko | z czego wynika (logi) |
|---|---|---|---|
| 1 | **S3 + R7**: `ast.parse` przed każdym zapisem `.py` i natychmiastowe ponowienie u tego samego agenta; dla już zepsutego pliku przyjęcie całego pliku w `files` | jedyny błąd, który robi szkodę **nieodwracalną**: plik zostaje zamknięty na zawsze | 12:28 model zapisał uszkodzony docstring kanałem `files` (R7 niewdrożone); od tej chwili każde `ast_edits` daje `Existing file has SyntaxError`; 3 pliki zepsute do końca |
| 2 | **S2**: `textwrap.dedent` snippetu | kilka linii; bez tego nr 1 nie działa dla metod klas | 12:31, 12:40, 12:42: poprawne `TicTacToeGame.reset` odrzucone z `unexpected indent` |
| 3 | **S1**: import po ścieżce z kropkami | to on uruchomił kaskadę na starcie | SKELETON i T2 (ok. 20 min) to „naprawy” poprawnej struktury pakietu; przepisania `run_experiment.py` wprowadziły realne błędy, które dotrwały do końca |
| 4 | **S5 (= R4)**: weryfikacja zawężona do węzła i hiperkrawędzi | główny powód wyniku 1/20; bez tego atomowe zadania nie mają sensu | T7–T9 z poprawnymi plikami FAILED; T2 oblane przez `src/`, T3 przez `config.py`. Warunek uruchomienia R4 z §III.9 spełniony. Średnia zmiana, dlatego po 1–3 |
| 5 | **S4**: puste pliki i płaskie `{filename, content}` | mała zmiana, usuwa porażki wywołane wyłącznie przez harness | dwa pełne cykle naprawcze po to, żeby powiedzieć modelowi o opakowaniu; pusty `__init__.py` w ogóle niezapisywalny |
| 6 | **S6**: szybka ścieżka dla błędów deterministycznych | największa dźwignia czasu dla porażek prawdziwych | 52% czasu LLM na ścieżce porażki; po 1–5 porażek będzie mniej, więc zysk spada |
| 7 | **R3 + kontrakt** | dryf API i duplikaty modułów | `tictoc_config.py` obok `config.py`; `TicTacToe` vs `TicTacToeGame` |
| 8 | **S7, S8** | koszt i szum, nie przyczyna porażek; stroić ewolucję dopiero, gdy uczy się na prawdziwych błędach | 35 mutacji, +60% promptu kodera, ten sam błąd ok. 25× w raporcie, 1,9 GB logów |
| — | **R1 pkt 3**: status przy przerwaniu (`INTERRUPTED` na `KeyboardInterrupt`, `CRASHED` na wyjątek) | jeśli proces padł sam, pilne na równi z nr 1 | brak `benchmark_summary.json` z tego przebiegu |

Punkty 1, 2, 3 i 5 to błędy harnessu, a nie modelu: kilkadziesiąt linii, większość porażek. Punkt 4 to brakująca część architektury, a 6–8 to koszt.

---

## IV.6. Dyskusja: co naprawdę jest problemem (2026-11-14)

### IV.6.1. Główny problem: granica między odpowiedzią modelu a zaakceptowanym stanem

Nie „walidacja kodu” w wąskim sensie, tylko trzy elementy tej granicy:
1. **Bramka zapisu** (`_apply_builder_output`, `ast_editor`): przepuszcza nieparsowalny plik, a odrzuca poprawną metodę i pusty `__init__.py`.
2. **Zakres weryfikacji** (`test_runner`): fałszywe importy, cały workspace zamiast węzła.
3. **Reakcja na porażkę**: trzy kolejne LLM-y, mutacja promptu, `_FIX_n` na cudzych węzłach. Każda porażka, także fałszywa, kosztuje minuty i trwale zmienia prompty.

Czego logi **nie** pokazują jako głównej przyczyny: rozmiaru kontekstu (skutek pętli, nie przyczyna), planowania (20 sensownych zadań w rozsądnej kolejności) ani koncepcji atomowych zadań (nieprzetestowana, bo weryfikacja globalna ją unieważnia). Model realnie produkuje błędy (docstring, zabłąkany cudzysłów, zła nazwa klasy), ale harness zamiast je lokalnie wyłapać, **wzmacnia** je w kaskadę.

### IV.6.2. Logiczne kryterium „zadanie zrobione”: drabinka L0–L2

Obecne kryterium („cały workspace zielony”) z definicji kłóci się z atomowością. Proponowane kryterium: każdy szczebel deterministyczny, każdy dotyczy **tylko węzła zadania**.

| szczebel | co sprawdza | kiedy | przy porażce |
|---|---|---|---|
| **L0** | plik się parsuje (`ast.parse`) | przed zapisem | ten sam agent z linią błędu; nic nie trafia na dysk |
| **L1** | publiczne API pliku zgodne z kontraktem; importy z sąsiadów **statycznie** zgodne z ich kontraktem (bez wykonywania kodu) | po zapisie | ten sam agent z różnicą sygnatur |
| **L2** | testy sprzężone z węzłem na hiperkrawędziach | po zapisie | ten sam agent z wynikiem testu |
| **DONE** | L0–L2 zielone | | |
| **kamień milowy** | pełny pytest, uruchomienie eksperymentu | po fali zadań / przed pracą (audyt stanu, Gate 3) | błędy mapowane po tracebacku na węzły → zadania dla ich właścicieli |

- **L1 zastępuje „zaimportuj wszystko”.** Import jest kruchy, bo jeden zepsuty sąsiad (albo `__init__.py` importujący rodzeństwo) kładzie wszystkich. Kontrola statyczna złapałaby `TicTacToe` vs `TicTacToeGame` bez uruchamiania czegokolwiek.
- Porażka L0–L2: do tego samego agenta, z komunikatem narzędzia, maks. 2 razy; potem jeden raz planer naprawczy. Ewolucja nie reaguje na pojedynczą porażkę, tylko na wzorzec (IV.6.3 A).
- `code_auditor` (LLM czytający wyniki narzędzi) przy tej drabince nie ma roli w pętli.

**Czy pomysł jest spalony?** Nie, spalona jest implementacja bramki. Dla projektu na ~10 plików jeden mocny model w pętli „napisz → testy → popraw” wygra zawsze. Hipergraf i atomowe zadania mają przewagę przy słabym lokalnym modelu, który nie udźwignie całości, i przy projekcie, który nie mieści się w kontekście. To jest przypadek ADK, ale przewaga istnieje tylko przy rozliczaniu zadań atomowo, a przebieg z 2026-11-13 tego nie testował.

### IV.6.3. Ewolucja promptów: stan faktyczny i docelowy

**Stan faktyczny (kod i przebieg z 2026-11-13):**
- Kod ma `CREATE_AGENT` i `SPLIT_AGENT` (`orchestration/evolution.py:129-187`), ale architekt praktycznie zawsze wybiera `MUTATE_AGENT` (dopisz regułę).
- „Konsolidacja” (`agent_mutator.py:39-143`) nie przepisuje promptu. Zbija 4 reguły w jeden `INVARIANT` i **dokleja go na końcu**. Ewoluowany `seed_coder.md`: 9 inwariantów + 9 pustych linii `CONSOLIDATED_EPOCH`, 94 linie / 8,9 tys. znaków (bazowy: 73 / 5,3 tys.).
- Inwarianty z cykli 4, 5, 7, 8 i 9 to w istocie to samo „pisz bezbłędną składnię” (reguła, która według §III.2.4 nie zmienia częstości błędów).
- **Część reguł to wyuczone obejścia bugów harnessu**: cykl 1 (opakowanie w `files`, bug S4), cykl 6 („manipulacja `sys.path`”, bug S1). Ewolucja nie naprawi błędu harnessu promptem, więc uczy model złych nawyków.
- Największą część promptu kodera stanowi lista **10 dozwolonych kształtów odpowiedzi**, wspólna dla wszystkich builderów. Koder potrzebuje dwóch (`files`, `ast_edits`). Zawężenie kształtów per rola to prostsza redukcja niż dzielenie agentów.
- Każdy benchmark startuje od promptów z `adk/agents/` (`runner.py:255-259`, `reset=True`); ewoluowane prompty trafiają do archiwum `evolved_adk/` benchmarku. To zgodne z wymogiem: **ewolucja działa w trakcie przebiegu** i tam musi być skuteczna.
- Prompty architekta i konsolidatora **już zakazują** reguł o składni i reguł nazywających pojedynczy plik lub symbol. Model złamał oba zakazy. Wniosek: **zakaz w prompcie to prośba**; uniwersalność trzeba zabezpieczyć wejściem architekta, bramką w kodzie i sposobem konsolidacji.

> Korekta 2026-11-14: wcześniejsza wersja tej sekcji proponowała przeniesienie ewolucji do kroku między przebiegami. Odrzucone — ewolucja w trakcie przebiegu jest wymogiem projektu. Poniżej obowiązujący kierunek.

**Wymóg treści:** reguła ewolucji ma opisywać **metodę pracy** agenta, uniwersalną dla dowolnego projektu, a nie objaw konkretnego błędu. Nie: „unikaj importu `re`”. Tak: „gdy [klasa sytuacji], [sposób działania], bo [zasada]”.

**Docelowy projekt (A–E):**

**A. Wejście architekta: wzorzec, nie incydent** (najważniejsze). Z jednego `validation_report` naturalnie wychodzi reguła pod ten incydent, niezależnie od promptu.
- Ewolucja odpala się dopiero, gdy **ta sama kategoria błędu powtórzy się u tego samego agenta w ≥ 2 różnych zadaniach lub węzłach** w bieżącym przebiegu.
- Architekt dostaje zestawienie: kategoria, liczba wystąpień, 2–3 skrócone przykłady z **różnych** plików. Wspólny mianownik przykładów z różnymi nazwami musi być ogólny, więc uniwersalność wynika ze struktury wejścia.

**B. Bramka w kodzie przed zapisaniem reguły** (`agent_mutator`). Reguła odrzucana deterministycznie, jeśli:
1. zawiera konkretne identyfikatory: nazwy plików i symboli z workspace'u lub kontraktu, nazwy modułów i bibliotek, kody błędów (`F821`, `SyntaxError`), numery linii, id zadań i węzłów (sprawdzenie względem tabeli symboli projektu i wzorców);
2. dotyczy kategorii egzekwowanej przez harness (składnia, kształt odpowiedzi, rozwiązywanie importów) — dla nich ewolucja w ogóle się nie odpala, decyduje klasyfikacja raportu w kodzie, nie LLM;
3. porażkę spowodował harness (ścieżka `REPORT_HARNESS_BUG`; harness musi oznaczać własne porażki — w przebiegu z 2026-11-13 wszystkie z S1–S4);
4. jest semantycznym duplikatem istniejącej reguły (inwarianty 4, 5, 7, 8, 9 z przebiegu).

**C. Konsolidacja jako przepisanie, nie doklejanie.** Konsolidator dostaje **całą sekcję wyuczoną** (inwarianty + nowe reguły) i zwraca **całą nową sekcję**, która zastępuje starą. Budżet sekcji w kodzie, np. ≤ 6 punktów i ≤ 1,2 tys. znaków. Linie `CONSOLIDATED_EPOCH` przenoszone do `evolution_history.json`.

**D. Skuteczność w trakcie przebiegu.** Każda reguła ma kategorię błędu i cykl powstania. Jeśli po N kolejnych zadaniach agenta częstość tej kategorii nie spadła, konsolidacja ją usuwa. (Przebieg z 2026-11-13 miał 35 cykli — danych wystarczy.)

**E. Forma reguły: metoda, nie objaw.** Pary zła/dobra w promptach architekta i konsolidatora:

| zła (objaw, pod błąd) | dobra (metoda, uniwersalna) |
|---|---|
| „Nie używaj `import re` w config.py” | „Gdy moduł ma być konfiguracją, ograniczaj go do deklaracji wartości; logika należy do modułów, które z niej korzystają, bo konfiguracja jest importowana wszędzie i każda jej zależność się rozlewa.” |
| „Klasa nazywa się TicTacToeGame, nie TicTacToe” | „Gdy używasz symbolu z innego modułu, bierz nazwę i sygnaturę z kontraktu w ładunku, a nie wnioskuj z nazwy pliku, bo kontrakt jest jedynym źródłem prawdy o API sąsiadów.” |
| „Zamykaj potrójne cudzysłowy w docstringach” | brak reguły: składnię egzekwuje harness (B2) |
| „Używaj prefiksu `src.` w importach” | brak reguły: porażka harnessu (B3) |

B, C i D działają w kodzie, niezależnie od posłuszeństwa modelu. A i E kształtują treść. Skutek uboczny A: ewolucja odpala się rzadziej (na wzorzec), co jest zaletą — 35 mutacji z przebiegu dało 2–3 użyteczne myśli i ok. 17 min czasu architekta.

### IV.6.4. Kontekst: budżet wyznaczany z hipergrafu

Skala z przebiegu: największe wejście to ok. 45 tys. znaków (≈ 11 tys. tokenów) przy `num_ctx = 32768` (`core/connection.py:262`). Okno się nie przepełnia. Problemem jest **udział szumu**: ten sam błąd ok. 25×, ruff z ramkami ASCII dwa razy, kod wszystkich plików dla audytora, raport o cudzych plikach.

Zasada: agent dostaje tylko to, co leży na jego hiperkrawędziach.
- **zadanie** i **treść własnego węzła** (dla rozdziału: ten rozdział + spis treści — już częściowo działa),
- **sygnatury sąsiadów z kontraktu, nie ich kod** (setki znaków zamiast tysięcy),
- **błędy tylko jego węzła**: zdeduplikowane, format zwięzły, twardy limit (np. 20 linii),
- **twardy budżet per rola** (np. koder ≤ 6 tys. tokenów); przy przekroczeniu harness obcina według priorytetu, zamiast pozwolić Ollamie po cichu uciąć początek.

`code_auditor` wypada z pętli (zastępuje go L0–L2), a `evolution_architect` odpala się tylko na wzorzec (IV.6.3 A) i dostaje zestawienie zamiast pełnego raportu. To ok. 27 min z 95 min czasu LLM przebiegu i dwa największe wejścia.

### IV.6.5. Wspólny wniosek

Hipergraf powinien wyznaczać trzy rzeczy: **kontekst** agenta, **zakres weryfikacji** zadania i **odpowiedzialność** za błąd (właściciel węzła). Obecnie nie wyznacza żadnej z nich: weryfikacja patrzy na cały workspace, kontekst jest sklejany z raportów globalnych, a wina trafia do agenta bieżącego zadania. Następny krok: rozpisać to jako jeden spójny plan zamiast łatania S1–S8 osobno. S1–S4 zostają jako natychmiastowe poprawki błędów, niezależne od planu.

---

## IV.7. Ranking napraw z naciskiem na skrócenie przebiegu (2026-11-14)

Zastępuje ranking z §IV.5 (ta sama treść napraw, dołożony wymiar czasu i projekt ewolucji z §IV.6.3).

### Skąd bierze się czas (przebieg z 2026-11-13, 11:07–12:47 UTC)

| składnik | czas LLM | uwaga |
|---|---|---|
| koder (seed_coder) | 41 min / 86 wywołań | ~7 nominalnych zadań; reszta to naprawy, w dużej części fałszywych porażek |
| planer naprawczy | 22,5 min / 34 | ~40 s na porażkę |
| architekt ewolucji | 17,4 min / 30 | ~35 s na porażkę |
| code_auditor | 9,8 min / 41 | czyta deterministyczne wyniki narzędzi |
| reszta | ~4 min | planowanie, research |

Jedna porażka kosztuje ok. 1,5 min narzutu (audytor + architekt + planer), zanim koder zobaczy błąd. Run jest długi, bo porażek jest dużo (w dużej części wytwarza je harness), każda jest droga, a jedno zadanie może krążyć bez limitu (T7: 35. cykl).

### Ranking

| # | naprawa | jakość | czas | z czego wynika |
|---|---|---|---|---|
| 1 | **L0: `ast.parse` przed zapisem + ponowienie u tego samego agenta; zepsuty istniejący plik przyjmuje cały plik** (S3 + R7) | usuwa szkodę nieodwracalną | koniec pętli na zakleszczonych plikach (od 12:28 do końca) | IV.2.2 |
| 2 | **`dedent` snippetu** (S2) | poprawne edycje metod przestają być odrzucane | każde odrzucenie = pełny cykl ~2 min | IV.2.2 |
| 3 | **import po ścieżce z kropkami** (S1) | koniec fałszywych porażek | ~20 min na starcie przebiegu | IV.2.1 |
| 4 | **puste pliki i płaskie `{filename, content}`** (S4) | j.w. | 2–3 cykle | IV.2.3 |
| 5 | **Weryfikacja węzła: L1 (statyczny kontrakt) + L2 (testy na hiperkrawędziach); pełny zestaw tylko na kamieniach milowych** (S5 = R4, §IV.6.2) | atomowość; 1/20 DONE przy poprawnych T7–T9 | brak kaskady `_FIX_n` na cudzych węzłach | IV.2.4, IV.5 |
| 6 | **Szybka ścieżka + limit na zadanie**: porażka L0–L2 → ten sam agent z komunikatem narzędzia (maks. 2×) → raz planer naprawczy → zadanie odkładane jako luka, kolejka idzie dalej. `code_auditor` poza pętlą. `ruff --fix` przed raportem (Audyt I §5.5) | brak nieskończonych pętli na jednym zadaniu | z ~1,5 min do ~0,5 min narzutu na porażkę; ~10 min audytora mniej | IV.2.5, T7 |
| 7 | **Ewolucja w trakcie przebiegu według A–E** (§IV.6.3): wyzwalanie na wzorzec, bramka treści w kodzie, konsolidacja jako przepisanie w budżecie, usuwanie nieskutecznych reguł | reguły uniwersalne; prompt nie puchnie | z ~30 do kilku wywołań architekta (~15 min mniej); krótszy prompt kodera przy każdym wywołaniu | IV.2.5, IV.6.3 |
| 8 | **Budżet kontekstu z hipergrafu** (§IV.6.4) + deduplikacja i zwięzły ruff (S8); kształty odpowiedzi zawężone per rola | mniej szumu | krótszy prefill lokalnego modelu przy każdym wywołaniu (wejścia planera i architekta do ~20 tys. znaków, audytora do 45 tys.) | IV.2.6 |
| 9 | **Routing i kontrakt** (R3) | koniec duplikatów modułów i dryfu nazw | mniej napraw po fakcie | IV.5 |
| 10 | **Status przy przerwaniu, rotacja logów, UTF-8** (R1 pkt 3, IV.2.7) | diagnozowalność | — | IV.5, IV.2.7 |
| później | **Równoległe budowanie niezależnych węzłów** (hipergraf wskazuje niezależność; wymaga `OLLAMA_NUM_PARALLEL` i pamięci GPU) | — | potencjalnie największy zysk zegarowy, ale dopiero po 1–6 | pomysł do pomiaru |

### Oczekiwany efekt (szacunek, do weryfikacji pomiarem)

Po 1–4 znikają porażki wytwarzane przez harness. Po 5 porażka jednego pliku nie oblewa innych zadań. Po 6 każda prawdziwa porażka kosztuje ok. 1/3 obecnego narzutu i ma limit. W przebiegu z 2026-11-13 ok. 50 z 95 min LLM przypadało na ścieżkę porażki; cel to < 25% czasu i < 4 wywołania LLM na zadanie DONE (§IV.4, tabela pomiarów).

---

## IV.8. Dobór modelu i przeładowania modeli (2026-11-14)

### Sprzęt i modele

GPU RTX 5070 Laptop **8 GB VRAM**, 64 GB RAM. LRM `qwen3.6:35b` (MoE `qwen35moe`, 35,5B, Q4_K_M, 22 GB), SML `gemma4:e2b` (7,2 GB). qwen nie mieści się na GPU: 80–86% działa na CPU, ratuje go mała liczba aktywnych parametrów MoE.

### Udział tierów (cały przebieg z 2026-11-13, 263 wywołania)

| model | wywołania | czas LLM | role |
|---|---|---|---|
| `qwen3.6:35b` (LRM) | 188 | **103 min (83%)** | koder (97/117), planer naprawczy, architekt, konsolidator, planer |
| `gemma4:e2b` (SML) | 75 | 20 min | audytorzy, 20 wywołań kodera |

Dlaczego prawie zawsze LRM:
1. `tools/planning/complexity_router.py:34`: LRM, gdy `degree >= 2` lub `weight > 1.5`. W projekcie z kodem, testami i pracą prawie każdy moduł ma ≥ 2 hiperkrawędzie. Każda porażka podbija wagę (`escalate_node_weight`), więc węzeł po porażce zostaje na LRM do końca przebiegu.
2. Planer naprawczy i architekt mają LRM na sztywno (`orchestrator.py:516`, `orchestration/evolution.py:64`), także dla trywialnych napraw („usuń cudzysłów w linii 143”).

### Przeładowania (zmierzone)

- W przebiegu **102 przełączenia modelu** na 263 wywołania (cykl: koder LRM → audytor SML → architekt LRM).
- Mediana po przełączeniu: koder LRM 47 s vs 27 s bez przełączenia; audytor SML 13 s vs 8 s.
- Pomiar 2026-11-14 (naprzemienne wywołania z opcjami harnessu, `load_duration` z Ollamy): **każde przełączenie = pełne przeładowanie**: qwen 12–21 s, gemma ~6 s. Szacunek dla przebiegu: **~16 min samego ładowania**.
- Przyczyna (log serwera Ollamy, `common_params_fit_impl`): qwen zajmuje całą wolną VRAM (~4,9 GB, 38 warstw ekspertów przelewa się do RAM). Gemma nie mieści się obok, więc scheduler wyrzuca qwen. `OLLAMA_MAX_LOADED_MODELS=2` tego nie zmienia: Ollama trzyma razem tylko modele, które się mieszczą.
- `OLLAMA_NUM_PARALLEL=4` (zmienna użytkownika Windows) rezerwowało cache kontekstu na 4 sloty × 32k przy szeregowym harnessie. Po zmianie na 1: qwen 22 GB zamiast 24 GB, udział GPU 20% zamiast 14%.

### Sprawdzone warianty

| wariant | wynik |
|---|---|
| `MAX_LOADED_MODELS=2`, `NUM_PARALLEL=1` | przeładowania nadal (brak miejsca w VRAM) |
| gemma tylko na CPU (`num_gpu: 0`) | oba modele zostają załadowane, ale gemma przetwarza prompt 9,6 tys. tokenów w **28 s** — wolniej niż obecna ścieżka |
| **jeden model (qwen) dla obu tierów** | brak przełączeń; załadowany qwen przetwarza ten sam prompt 9 tys. tokenów w **11,8 s** (prefill ~850 tok/s, generowanie ~48 tok/s), czyli szybciej niż gemma + dwa przeładowania (~27 s) |

### Zasada projektowa (korekta 2026-11-14)

**Mały model wykonuje pracę, duży tylko czasem pomaga.** To cel harnessu. Dwa tiery zostają. Przebieg z 2026-11-13 robił odwrotnie (83% czasu na LRM), a problem przeładowań trzeba rozwiązać w ramach tej zasady, nie przez przejście na duży model.

> Odrzucone 2026-11-14: wariant „jeden model (qwen) dla obu tierów” z tabeli wyżej. Był najszybszy w pomiarze, ale omija cel harnessu. Zmiana została wprowadzona w `.env` (`HARNESS_OLLAMA_SML_MODEL=qwen3.6:35b`, linia z `gemma4:e2b` zakomentowana) bez zgody użytkownika; **cofnięte przez użytkownika** 2026-11-14 (SML ustawiony przez użytkownika na `qwen3.5:4b`, zob. §VI.1).

### Wdrożone (2026-11-14)

- Zmienne użytkownika Windows: `OLLAMA_NUM_PARALLEL=1` (było 4), `OLLAMA_MAX_LOADED_MODELS=2`; Ollama zrestartowana, log serwera potwierdza obie wartości. Ustawienie serwera, niezależne od wyboru modeli; zwalnia VRAM (qwen: udział GPU 20% zamiast 14%), który przyda się małemu modelowi.

### Kierunek: dwa modele bez przeładowań

**W1. Współrezydencja: mały na GPU, duży stale w RAM na CPU.** `gemma4:e2b` dostaje GPU, `qwen3.6:35b` ładowany z `num_gpu: 0` (opcja w zapytaniu dla tieru LRM). 64 GB RAM mieści oba modele, więc scheduler nie wyrzuca żadnego. Duży jest wolniejszy, ale wołany rzadko. Wariant odwrotny (gemma na CPU) potwierdził, że model z `num_gpu: 0` zostaje załadowany obok drugiego. **Do zmierzenia:** czas wywołania qwen w całości na CPU (prompt ~9 tys. tokenów) i czy gemma mieści się w całości w GPU przy `num_ctx` 32k / 16k.

**W2. Rzadkie i grupowane wywołania dużego.** Przy kilku–kilkunastu wywołaniach LRM na przebieg przeładowania (~20 s każde) przestają mieć znaczenie. Problemem nie jest przełączanie, tylko 102 przełączenia. W2 wynika z routera (niżej) i z fal (§IV.9: wywołania LRM grupowane na granicy fali).

W1 i W2 się uzupełniają: W2 jest potrzebne zawsze, W1 usuwa resztkowy koszt przełączeń.

### Router tieru według rodzaju pracy (zastępuje kryterium stopnia węzła)

| praca | tier |
|---|---|
| kodowanie, testy, pisanie, naprawy, audytorzy | **SML (domyślnie)** |
| planowanie (raz na przebieg) | LRM |
| zadanie, na którym SML oblał 2 razy z rzędu | LRM, **jednorazowa eskalacja** tej próby |
| ewolucja (po §IV.6.3 A odpalana na wzorzec, rzadko) | LRM |

- Porażka nie podbija tieru węzła na stałe (dziś `escalate_node_weight` + `weight > 1.5` trzyma węzeł na LRM do końca przebiegu).
- Planer naprawczy i architekt przestają mieć LRM na sztywno (`orchestrator.py:516`, `orchestration/evolution.py:64`): planer naprawczy na SML, LRM tylko przy eskalacji.

### Otwarte

- **Jakość małego modelu staje się parametrem krytycznym systemu.** `gemma4:e2b` jest bardzo mały. Do przetestowania: najmocniejszy model mieszczący się w całości w 8 GB (wraz z cache kontekstu), porównany z gemmą na naprawach i zadaniach modułów z przebiegu z 2026-11-13 (odsetek przyjętych odpowiedzi, liczba prób do DONE).
- `num_ctx` 32k → 16k po wdrożeniu budżetu kontekstu (§IV.6.4): mniejszy cache, więcej miejsca na GPU dla małego modelu.
- Pomiar w następnym przebiegu: udział wywołań i czasu LRM (cel: mniejszość wywołań), liczba wywołań z `load_duration` > 1 s, mediana czasu wywołania per rola, liczba eskalacji SML → LRM.

---

## IV.9. Fale równoległe (2026-11-14, projekt)

Obecnie wykonanie jest w pełni szeregowe (brak współbieżności w kodzie; `multi_cycle_waves` dotyczy przyrostów planu, nie równoległości).

### Projekt: generowanie równolegle, zatwierdzanie szeregowo

1. **Fala** = zadania z zależnościami DONE, których węzły docelowe nie są sprzężone w hipergrafie. Przykład z przebiegu z 2026-11-13: po SKELETON `tictoc_game`, `q_learner`, `baseline_player`, `training_loop` zależą tylko od kontraktu.
2. **Generowanie równoległe**: 2 zapytania naraz do tego samego modelu, bez zapisów.
3. **Zatwierdzanie szeregowe w głównym wątku**: materializacja + walidacja węzła (L0–L2) po kolei; stan JSON ma jednego pisarza, bez blokad.
4. **Porażki** wracają w następnej fali jako naprawy, razem z nowymi zadaniami.
5. **Ewolucja na granicy fal**: nadal w trakcie przebiegu, w punkcie bez zapytań w locie; naturalne miejsce na wykrycie wzorca w ≥ 2 zadaniach (§IV.6.3 A).

Zmiana w kodzie: średnia. `_execute_builder_step` rozdzielone na „wygeneruj” (czyste wywołanie LLM) i „zatwierdź” (zapis + walidacja); pula wątków tylko na generowanie.

### Warunki wstępne

- **S5 (weryfikacja węzła)**: przy walidacji globalnej jedna porażka oblewa całą falę.
- **Zakres zapisu ograniczony do węzła docelowego** (R6): zadanie nie zapisuje pliku innego zadania z fali.
- **Zmiana kontraktu w fali** unieważnia zależne zadania z tej fali → następna fala.
- **Jeden model na falę** (§IV.8).
- `OLLAMA_NUM_PARALLEL=2` i `num_ctx` 16k, żeby cache dwóch slotów zmieścił się w pamięci.

### Oczekiwany zysk (do zmierzenia przed wdrożeniem)

Przy qwen w większości na CPU dwa zapytania mogą dzielić odczyt wag przy generowaniu, ale w MoE różne tokeny trafiają w różnych ekspertów, a prefill jest ograniczony obliczeniami. Szacunek **1,2–1,7× na zegarze** dla fali dwóch zadań. Pomiar: dwa równoczesne zapytania z promptami z przebiegu z 2026-11-13 vs sekwencyjnie.

### Miejsce w kolejności

Po §IV.7 pkt 1–6 i §IV.8. Równoległość mnoży to, co jest: przy 52% czasu na pętlach po fałszywych porażkach przyspieszyłaby pętle. Niezależnie od zysku czasowego granica fali porządkuje ewolucję i grupowanie napraw, więc warto ją zaplanować w projekcie wcześnie.

---

# §V. Zbiorcza lista otwartych pozycji (2026-11-14)

Stan: Audyt II (P1–P15, D1–D6, E1–E7) zrobiony w całości; z Audytu III zrobiona fala 1 (R1 bez pkt 3 dla przerwania, R2). Audyt I wchłonięty przez późniejsze pozycje. Poniżej wszystko, co otwarte. Wpływ to szacunek z przebiegu z 2026-11-13, nie pomiar.

### Etap 0 — błędy harnessu (małe zmiany, największy wpływ na liczbę DONE)

| # | co | wpływ | źródło |
|---|---|---|---|
| 1 | `ast.parse` przed zapisem `.py`, natychmiastowe ponowienie u tego samego agenta; zepsuty plik można nadpisać w całości | bardzo duży: jedyna szkoda nieodwracalna (3 pliki zablokowane na zawsze) | S3 + R7, I §5.4 |
| 2 | `dedent` kodu w edycjach symboli | duży: 3 poprawne poprawki odrzucone, każda = cykl ~2 min | S2 |
| 3 | test importu jako `src.x`, nie `x` | duży: ~20 min fałszywych porażek na starcie + przepisania, które wprowadziły prawdziwe błędy | S1 |
| 4 | puste pliki i płaskie `{filename, content}` akceptowane | średni: 2–3 zbędne cykle | S4 |
| 5 | status przy przerwaniu (`KeyboardInterrupt` to nie `Exception`) | diagnostyka: brak `benchmark_summary.json` z przebiegu | R1 pkt 3 |

### Etap 1 — weryfikacja atomowa (największy wpływ na wynik przebiegu)

| # | co | wpływ | źródło |
|---|---|---|---|
| 6 | routing bez dopasowania podciągów, jeden węzeł na plik | średni: `config.py`/`tictoc_config.py`, testy na modułach | R3 |
| 7 | weryfikacja tylko węzła zadania (L0 parsowanie, L1 statyczny kontrakt, L2 testy na hiperkrawędziach); pełny zestaw na kamieniach milowych | największy pojedynczy: 1/20 DONE przy poprawnych T7–T9 | S5 = R4, §IV.6.2 |
| 8 | wina przypisywana autorowi pliku z błędem (`last_writer`) | średni: ewolucja przestaje uczyć niewinnego agenta | R5 |
| 9 | zakres zapisu: agent zapisuje tylko swój węzeł (koder ≠ testy, tester ≠ moduły) | średni; warunek dla fal | R6, Q12 |

**Po etapie 1: przebieg 01 i pomiar**, bo etapy 0–1 zmieniają, które porażki w ogóle istnieją.

### Etap 2 — czas przebiegu

| # | co | wpływ | źródło |
|---|---|---|---|
| 10 | test jakości małego modelu na naprawach i modułach z przebiegu (`gemma4:e2b` vs najmocniejszy model mieszczący się w 8 GB) | warunek dla 11 | §IV.8 |
| 11 | router tieru: domyślnie SML; LRM przy planowaniu, eskalacji po 2 porażkach, ewolucji; bez trwałego podbijania wagi; współrezydencja (SML na GPU, LRM na CPU) | bardzo duży czasowo: 83% czasu na LRM; SML 8–13 s vs LRM 27–40 s; −102 przeładowania (~16 min) | §IV.8 W1, W2 |
| 12 | szybka ścieżka + limit na zadanie: porażka → ten sam agent z komunikatem narzędzia (maks. 2×) → raz planer → luka; `code_auditor` poza pętlą | duży: narzut na porażkę 1,5 → 0,5 min; koniec pętli typu T7/35 cykli; −10 min audytora | S6, R10 pkt 3 |
| 13 | ewolucja w trakcie przebiegu według A–E | duży: −15 min architekta; prompt kodera nie rośnie; reguły uniwersalne | S7, §IV.6.3 |
| 14 | budżet kontekstu z hipergrafu; ruff zwięzły; deduplikacja; kształty odpowiedzi per rola; kontrola `num_ctx` i `done_reason` | średni: krótszy prefill; więcej VRAM dla SML | S8, §IV.6.4, R10 pkt 1–2 |

### Etap 3 — domknięcia i jakość treści

| # | co | źródło |
|---|---|---|
| 15 | liczba rozdziałów z blueprintu, nie `range(1, 7)` | R8 |
| 16 | koniec `results.csv` zaszytego w harnessie | R9 |
| 17 | wskaźnik do testu w pracy rozwiązywalny tylko, gdy test przechodzi | R13 |
| 18 | auto-bypass HITL: narzędzie deterministyczne albo luka | R11 |
| 19 | drobne: `files_in_error`, odciski `invalid-syntax`, bez eksperymentu po zapisie testu | R12 |
| 20 | `\ref_ast` z pojedynczym ukośnikiem w literale (`\r`) — sprawdzić, czy nadal jest | II.11 |
| 21 | testy piszą do śledzonego `adk/state/evolution_history.json` | III.10 |
| 22 | rotacja logów (1,9 GB), zapis UTF-8 | IV.2.7, I §6.4 |

### Etap 4 — po pomiarach

| # | co | źródło |
|---|---|---|
| 23 | fale równoległe (wymagają 7, 9, 11); zmierzyć zysk przed wdrożeniem | §IV.9 |
| 24 | prompty od nowa (rola → wejście → przykład → format); właściciel pliku i zgłoszenia | III §III.9 fala 3 |

**Dźwignie:** na liczbę DONE — 1–4 i 7; na czas — 11, potem 12 i 13; najbardziej ryzykowne założenie — czy mały model wystarczy do kodu (10 przed 11).

### Realizacja etapów 0–1 (2026-11-14)

Wdrożone na `main`, bez commitów. `pytest tests` **139/139** (było 125; +7 `tests/test_write_gate.py`, +7 `tests/test_node_scoped_verification.py`), `ruff check` czysty. Każdy nowy test odtwarza jedną porażkę z przebiegu z 2026-11-13.

| # | stan | co dokładnie |
|---|---|---|
| 1 | zrobione | `building.py`: `ast.parse` każdego `.py` przed zapisem (także `source_code`, `test_code`, `plot_script`); błąd z `plik:linia` i 3 liniami kontekstu → `MaterializationError`, nic nie trafia na dysk. Odrzucona odpowiedź (składnia, kształt, kontrakt) → **natychmiastowe ponowienie u tego samego agenta** z polem `rejected_answer` (zdarzenie `BUILDER_ANSWER_REJECTED`, wpis `BUILDING_RETRY` w logu); druga odmowa idzie zwykłą ścieżką. Edycja symbolu w nieparsowalnym pliku zwraca instrukcję „zwróć cały plik w `files`” |
| 2 | zrobione | `ast_editor.py`: `textwrap.dedent` snippetu |
| 3 | zrobione | `test_runner.py`: import po ścieżce z kropkami (`src/a.py` → `src.a`, `src/__init__.py` → `src`), bez duplikatów |
| 4 | zrobione | `building.py`: pusty plik zapisywalny; płaskie `{filename, content}` normalizowane do `files` |
| 5 | zrobione | `runner.py`: `KeyboardInterrupt` → status `INTERRUPTED` zadania i pakietu, artefakty i podsumowanie zapisane, pętla pakietu przerwana |
| 6 | zrobione | `routing.py`: jawna ścieżka → dokładny węzeł, jedyny węzeł o tej nazwie, albo nowy węzeł (przed heurystyką opisu); opis dopasowywany jako cała nazwa pliku z granicą tokenu, dłuższe ścieżki pierwsze |
| 7 | zrobione | `verification.py` + `test_runner.py(scope=)` + `contract_check.check_import_contract`: zakres = węzeł zadania + pliki zapisane od ostatniej weryfikacji + testy sprzężone hiperkrawędzią. W zakresie: py_compile, import, pytest, ruff (blokujące), kontrakt test↔moduł, **L1 statyczny kontrakt importów** (nazwy importowane z modułu workspace'u muszą w nim istnieć; nic nie jest wykonywane). Import, który pada w cudzym pliku (`__init__.py` ciągnący zepsutego sąsiada), to ostrzeżenie, nie błąd. Pliki spoza zakresu: tylko `ast.parse` → `warnings` („Poza zakresem zadania: …”). **Zadanie pisarza nie jest oceniane po kodzie.** Pełny zestaw bez zmian w audycie stanu i przy Gate 3 (tam L1 dla wszystkich modułów). `code_auditor` dostaje tylko pliki z zakresu. Ruff w formacie `concise` |
| 8 | zrobione | `building._record_written`: `last_writer` (`{agent, task_id}`) na każdym zapisanym węźle; `verification`: `failed_file` z diagnostyki (pierwszy plik z zakresu nazwany w ustaleniach), `failed_agent` = jego autor; `_repair_task` i ewolucja używają `report.failed_agent` |
| 9 | **zrobione inaczej** | zapisy poza węzłem i sąsiadami → zdarzenie `OFF_TARGET_WRITE`; zapis pliku cudzej roli (`.py`) → zdarzenie `CROSS_ROLE_WRITE`. **Twardy zakaz (Q12) nie wdrożony:** fixtury mocków mają plan, w którym tester dostaje zadanie na `core.py`, a mock buildera zwraca `core.py` + `test_core.py` + CSV jednym blokiem; zakaz wywracał 4 testy i wymagałby przepisania fixtur z kaskadą asercji. Decyzja: najpierw zmierzyć liczbę `CROSS_ROLE_WRITE` w prawdziwym przebiegu, potem rozstrzygnąć Q12 i ewentualnie uporządkować fixtury (warunek dla fal, §IV.9) |

Zmiana zachowania, którą zobaczysz w przebiegu: odpowiedź z błędem składni nie generuje cyklu W4→W1, tylko drugie wywołanie tego samego agenta; zadanie modułu nie oblewa przez cudzy plik, a w raporcie pojawia się sekcja `warnings` z plikami poza zakresem; `failed_agent` w raporcie może być inny niż agent zadania.

### Realizacja etapu 2 (2026-11-14)

`pytest tests` **144/144** po etapie 2 (+5 `tests/test_evolution_gate.py`; dostosowane: `test_layer1` ×2, `test_layer4_and_orchestrator` ×3, `test_environment_and_benchmarks` ×1 — każde dostosowanie zmienia asercję starej polityki na nową, opisane w samym teście), `ruff` czysty.

| # | stan | co dokładnie |
|---|---|---|
| 10 | **niezrobione** | pomiar jakości małego modelu wymaga przebiegów na modelu; użytkownik przełączył SML na `qwen3.5:4b` (zob. §VI) |
| 11 | zrobione | `complexity_router.select_model_tier(failures)`: SML domyślnie, LRM od 2. porażki zadania (`ESCALATE_TO_LRM_AFTER`); waga węzła nie wybiera już tieru. Planer naprawczy dostaje tier według liczby porażek (w praktyce LRM, bo działa po dwóch szybkich naprawach). Współrezydencja (W1): opcjonalne `HARNESS_OLLAMA_SML_NUM_GPU` / `HARNESS_OLLAMA_LRM_NUM_GPU` w `call_ollama` (np. `LRM_NUM_GPU=0` = duży model tylko na CPU); **nieustawione** — `.env` należy do użytkownika |
| 12 | zrobione | `_repair_task`: porażka → szybka naprawa u autora pliku z błędem (`failed_agent`, `failed_file`) z ustaleniami wprost, **2 razy** (`FAST_REPAIR_ATTEMPTS`), bez W4/W1 → jeden cykl (W4 bramkowane wzorcem + planer) → zadanie zostaje luką, kolejka idzie dalej. `code_auditor` (LLM) tylko przy Gate 3 |
| 13 | zrobione | A: `_issue_category` (kod ruff, `pytest:<wyjątek>`, `contract`, `SyntaxError`…), ewolucja dopiero przy tej samej kategorii u tego samego agenta w ≥ 2 zadaniach (`SKIPPED_NO_PATTERN`), nigdy dla kategorii egzekwowanych przez harness (`SKIPPED_HARNESS_ENFORCED`); architekt dostaje `pattern` (kategoria, liczba, przykłady z różnych plików) i skrócony raport. B: `rule_rejection_reason` — odrzuca reguły z nazwami plików/symboli projektu, kodami błędów i typami wyjątków, o składni/kształcie odpowiedzi/importach, oraz duplikaty (Jaccard ≥ 0,6) → `MUTATION_REJECTED`. C: konsolidacja przepisuje całą sekcję (`invariants`), budżet 6 punktów / 1200 znaków, bez linii `CONSOLIDATED_EPOCH`. D: `failure_ledger.category_log` + `rules` (kategoria, cykl); reguła, po której częstość kategorii nie spadła po ≥ 3 cyklach, jest usuwana przy konsolidacji (`dropped_ineffective`). E: prompty architekta i konsolidatora — forma „When…, …, because…”, pary zła/dobra reguła |
| 14 | zrobione częściowo | ruff `--output-format concise`; deduplikacja błędów i ostrzeżeń (maks. 12); planer naprawczy dostaje zwięzły raport (status, plik, agent, ustalenia, kontrakt, 5 ostrzeżeń); ostrzeżenie, gdy szacowany prompt + `num_predict` > `num_ctx`; `done_reason` w trace i ostrzeżenie przy ucięciu. **Niezrobione:** zawężenie kształtów odpowiedzi per rola w promptach (do etapu 3 / fali 3 promptów) |

---

# Audyt V — 2026-11-14: przebieg benchmarków 01–03 po etapach 0–2 → §VI

## §VI.1. Przebieg

Pierwszy przebieg na kodzie po etapach 0–2 (potwierdzone w logu: zdarzenia `BUILDING_RETRY`, zadania `_FIX1`/`_FIX2`). Modele: SML `qwen3.5:4b`, LRM `qwen3.6:35b`. Start 12:06:46 UTC.

| zadanie | czas (UTC) | wywołania LLM | czas LLM | udział LRM w czasie | koniec |
|---|---|---|---|---|---|
| 01_rl_tictactoe | 12:06–13:12 | 217 | 64 min | 29% | `PRZERWANIE`: „audyt plików się nie zmienił po wielokrotnych próbach” → lista braków (zgodnie z projektem) |
| 02_ml_anomaly_detection | 13:12–14:04 | 176 | 50 min | 38% | `PRZERWANIE`: „wyczerpano cztery przebudowy kolejki” → lista braków (zgodnie z projektem) |
| 03_graph_pathfinding | 14:05–14:11 | 19 | 6 min | — | **urwane** w trakcie weryfikacji T2 (`config.py`); brak dalszych wpisów, brak statusu |

Pozytywne względem 2026-11-13: udział dużego modelu spadł z 83% do 29–38% czasu; żaden plik nie został trwale nieparsowalny; przebiegi 01 i 02 zakończyły się kontrolowanie. Negatywne: wynik nadal słaby (01: 0 zadań DONE w ostatniej generacji kolejki, 02: 1), a `benchmark_summary.json` nie powstał.

## §VI.2. Dlaczego „ciągle problem z testami”

Tester odpowiada za 57/83 porażek w 01 i 36/69 w 02 (`failure_ledger.category_log`). Przyczyna nie leży w testerze.

**1. Wina za nieprzechodzący test trafiała do testu — błąd wprowadzony w etapie 1 (R5).** `failed_file` był pierwszym plikiem nazwanym w ustaleniach, a pytest zawsze wypisuje najpierw plik testu. W przebiegu **77 napraw po nieudanych asercjach poszło do testera na plik testu, 3 do kodera**. Przykład z końcowego stanu 01: `test_agents.py` sprawdza, że na pustej planszy są dozwolone ruchy — test jest poprawny; `tictactoe_env.py` wypełnia planszę zerami, choć jego własny docstring mówi, że puste pole to −1. Tester nie może poprawić modułu, więc test był przepisywany w kółko, a powtarzająca się kategoria `pytest:AssertionError` u testera kończyła się 14 (01) i 10 (02) zgłoszeniami `HARNESS_BUG_REPORTED` — trafnie, choć z innego powodu, niż sugeruje nazwa.

**2. Kolizja nazw testów (02).** `test_config.py` i `tests/test_config.py` → pytest w domyślnym trybie importu pada przy zbieraniu („import file mismatch”) w każdej weryfikacji, zanim uruchomi jakikolwiek test. Żaden agent nie miał jak tego naprawić.

**3. Edycje symboli z kwalifikowaną nazwą (~30 odrzuceń).** Model nazywa symbole tak, jak je czyta: `random_agent.RandomAgent.__init__`, `train.py:main`, `src/experiment/experiment_runner.run_all`, `config.Hyperparameters`. `ast_editor` brał wszystko przed ostatnią kropką za nazwę klasy → `TARGET_NOT_FOUND`.

**4. Pozostałe odrzucenia (dane, nie błędy harnessu):** 38 × zmiana zakontraktowanej sygnatury bez `contract_change` (model przepisujący cały plik gubi symbole ze szkieletu; strażnik działa zgodnie z projektem), 14 × kod nieparsowalny (bramka L0 działa: nic nie trafiło na dysk).

## §VI.3. Urwanie zadania 03

Ostatni wpis: `14:11:08 [VERIFICATION] Weryfikacja zadania T2 na węźle n2 (config.py)`, potem nic do wieczora; brak `ORCHESTRATOR_INTERRUPTED` (Ctrl+C jest od etapu 0 obsługiwany i logowany), więc proces został zabity albo zawisł. Każde wywołanie podprocesu w weryfikacji ma limit czasu; hipoteza do sprawdzenia: na Windows `subprocess.run(..., timeout=)` z przechwytywaniem wyjścia potrafi czekać bez końca, gdy proces potomny (np. kod uruchomiony przez test) trzyma otwarte potoki. Workspace 03 ma jednocześnie `config.py` i `src/config.py`. **Otwarte.** Niezależnie od przyczyny skutek był najgorszy możliwy: podsumowanie pakietu zapisywało się dopiero po ostatnim zadaniu, więc wyniki 01 i 02 też przepadły.

## §VI.4. Wdrożone poprawki (2026-11-14)

`pytest tests` **147/147** (+2 `test_write_gate.py`, test winy zastąpiony dwoma w `test_node_scoped_verification.py`), `ruff` czysty.

| # | poprawka | miejsce |
|---|---|---|
| 1 | winowajca porażki pytesta z tracebacku (`_pytest_culprits`): ramka w kodzie pod testem → ten moduł; tylko ramka testu + `TypeError`/`AttributeError`/`NameError`/`ImportError` (test źle używa API) → test; tylko ramka testu + asercja (zły wynik kodu) → moduł sprzężony z testem hiperkrawędzią (z zakresu w pierwszej kolejności) | `orchestration/verification.py` |
| 2 | pytest z `--import-mode=importlib` (testy o tej samej nazwie w różnych katalogach) | `tools/verification/test_runner.py` |
| 3 | normalizacja symboli edycji: prefiks `plik.py:`, ścieżka i części modułu/katalogu pliku docelowego są zdejmowane; sama nazwa pliku = zapis całego pliku | `orchestration/building.py` (`_plain_symbol`) |
| 4 | częściowe `benchmark_summary.json` (status `IN_PROGRESS`) po każdym zadaniu pakietu | `benchmarks/runner.py` |

## §VI.5. Otwarte po tym przebiegu

- **Zawieszenie weryfikacji (03)** — odtworzyć na workspace 03; jeśli hipoteza z §VI.3 się potwierdzi: `Popen` + `communicate(timeout)` + zabicie drzewa procesów (`taskkill /T /F` na Windows).
- **Q12 rozstrzygnięte danymi:** `CROSS_ROLE_WRITE` = 0 / 1 / 0 w trzech zadaniach → twardy zakaz zapisu według roli niepotrzebny. `OFF_TARGET_WRITE` = 2 / 26 / 0 (02 do przejrzenia przed falami równoległymi).
- **Testy piszą do prawdziwych `adk/logs/`** (każde uruchomienie `pytest` dopisuje dziesiątki `ORCHESTRATOR_START`, `PRZERWANIE` itp. do `harness_process.log`, mieszając je z przebiegami na modelu) — jak pozycja 21 z §V dla `evolution_history.json`.
- **Liczba wywołań nadal wysoka** (01: 217, 02: 176). Po poprawce 1 część pętli testera zniknie; zmierzyć w następnym przebiegu: odsetek napraw po asercjach trafiających do kodera (cel: większość), `BUILDER_ANSWER_REJECTED` (01: 75), wywołania LLM na zadanie DONE.
- **Przeładowania modeli:** przełączenia SML↔LRM nadal występują; współrezydencja W1 wymaga ustawienia `HARNESS_OLLAMA_LRM_NUM_GPU=0` przez użytkownika i pomiaru czasu dużego modelu na CPU.

## §VI.6. Pełna analiza przebiegu (2026-11-14, wieczór)

§VI.2 objęło tylko testy. Poniżej wszystkie ustalenia weryfikacji, które wywołały naprawę (z opisów zadań `_FIX` w `agent_trace.jsonl`, 132 grupy), uszeregowane według liczby wystąpień. „Status” = stan po poprawkach z §VI.4.

| # | problem | dowód (liczby z przebiegu) | proponowane rozwiązanie | status |
|---|---|---|---|---|
| 1 | **Odpowiedź testera odrzucana w całości przez `plot_results.py`.** Schemat odpowiedzi testera zawiera `plot_script`; tester dołączał go do każdej naprawy testu, nadpisywał `plot_results.py` bez symboli ze szkieletu, strażnik kontraktu odrzucał **całą** odpowiedź — razem z poprawionym testem | 01: 37 × „usunięto `generate_diagram_text()`” + 28 × „usunięto `plot_learning_curve(...)`”, wszystkie u `seed_tester` przy zadaniach na `test_env.py` / `results.csv`; dalsze ~30 „Wyjątek szybkiej naprawy … Zapis odrzucony” | (a) materializacja zapisuje tylko artefakty związane z celem zadania: `plot_script` gdy celem jest plik wykresu albo pliku jeszcze nie ma; poza tym pomijany i logowany; (b) naruszenie kontraktu w pliku, który **nie jest celem** zadania, wycina ten plik z odpowiedzi zamiast odrzucać całość; (c) przykład w `seed_tester.md` bez `plot_script` | otwarte |
| 2 | **Wina za asercję dla testu** (błąd z etapu 1) | 77 napraw po asercjach u testera, 3 u kodera; w 01 15 × `assert len(valid_moves) > 0` przy błędzie w `tictactoe_env.py` | winowajca z tracebacku | **naprawione** (§VI.4 pkt 1) |
| 3 | **Edycje symboli z kwalifikowaną nazwą** | 01: 16 × `train.py:main`, 8 × `random_agent.RandomAgent.*`, `tictactoe_env.TicTacToeEnv.step`; 02: 6 × `src/experiment/experiment_runner.py.run_all`, `plot_results.generate_plots`, `config.Hyperparameters`; 03: 10 × `config.py:SEED` itd. | normalizacja nazwy | **naprawione** (§VI.4 pkt 3); **do domknięcia:** `…/plik.py.symbol` (`.py.` w środku) i prefiksy `class ` / `def ` w nazwie symbolu |
| 4 | **Testy używają nazw, których eksporty nie podają.** (a) eksport klas zawiera tylko metody — bez atrybutów klasy i członków enuma; (b) eksport nie mówi, jak zaimportować moduł z pakietu | (a) 01: 12 × `AttributeError: type object 'Player' has no attribute 'PLAYER_ONE'`; (b) 02: 10 × `No module named 'synthetic_data_generator'` (moduł w `src/…`) | (a) `class_method_signatures` + atrybuty klasy (`Klasa.NAZWA`, w tym członkowie `Enum`); (b) w eksporcie pole `import` z kropkowaną ścieżką (`src.data.synthetic_data_generator`); oba w L1 statycznym kontrakcie testu | otwarte |
| 5 | **Brakujące importy standardowych aliasów** | ~17 × ruff F821: `np`, `plt`, `pd`, `pytest` | deterministyczne dopisanie importu dla znanych aliasów (`np`→`numpy`, `pd`→`pandas`, `plt`→`matplotlib.pyplot`, `pytest`) w fazie mechanicznych poprawek, obok `ruff --fix` | otwarte |
| 6 | **Szybka naprawa kierowana na artefakt pochodny** | zadania `_FIX` na `figures/comparison.pdf`, `results.csv`, `results/final_results.json` (02: 4+, 01: T24) — agent nie ma czego edytować | `fast_task.target_node = _repair_target(failed_file)` (producent artefaktu), jak w pełnym cyklu | otwarte |
| 7 | **Pisarz kopiuje składnię wskaźników z promptu** | 02: 6 × `File 'file' does not exist`, `\ref_ast{file:symbol}`, `\ref_ast{<file>:<symbol>}`, `\ref_ast{file}`; 4 × `\ref_csv{results/final_results.json}` (wyniki w JSON, nie CSV); 12 × „Unresolved pointer” do istniejących symboli pod złą ścieżką | (a) `seed_writer.md:15` ma `\ref_ast{file:symbol}` jako zwykły tekst — zastąpić opisem bez składni wskaźnika; (b) komunikat kompilatora: „to placeholder z instrukcji — wybierz z `available_ast_symbols`” + najbliższe dopasowanie (`plik:symbol`) dla nierozwiązanego wskaźnika; (c) wyniki tylko CSV — R9 | otwarte |
| 8 | **Instalacja modułu workspace'u z PyPI** | 03: `DEPENDENCY_INSTALLED` (błąd) dla `src.grid_generator` | `_missing_third_party_modules`: lokalne są też katalogi najwyższego poziomu workspace'u (`src`), nie tylko nazwy plików | otwarte |
| 9 | **Naruszenia kontraktu przy przepisywaniu całego pliku przez mały model** | 01/02: `TicTacToe…`, `Hyperparameters()` usunięte; każde = drugie wywołanie | komunikat odmowy zawiera źródło usuniętych symboli z poprzedniej wersji pliku (do wklejenia), żeby ponowienie nie zgadywało | otwarte |
| 10 | **Kolizja nazw testów** (02) | collection error w każdej weryfikacji | `--import-mode=importlib` | **naprawione** (§VI.4 pkt 2) |
| 11 | **Urwanie 03 — przyczyna nieustalona.** T2 doszło do 3. próby (trzy `WEIGHT_ESCALATED`), ewolucja nie była logowana, więc kolejnym krokiem było wywołanie planera naprawczego (LRM); przed wywołaniem modelu harness nic nie loguje, a `urlopen(timeout=300)` to limit pojedynczej operacji gniazda, nie całego wywołania. Weryfikacja odtworzona na kopii workspace'u 03 przechodzi w 0,2 s. Nie wiadomo, czy zawisło wywołanie modelu, czy proces zamknięto bez Ctrl+C | ostatni wpis 14:11:08, brak `ORCHESTRATOR_INTERRUPTED` | (a) wpis `LLM_CALL_START` (agent, model, rozmiar promptu) przed każdym wywołaniem; (b) twardy limit czasu całego wywołania (np. wątek z `join(timeout)`), po którym wyjątek zamiast czekania; (c) częściowe podsumowanie po zadaniu — **naprawione** (§VI.4 pkt 4) | częściowo |
| 12 | **Testy repozytorium piszą do `adk/logs/`** | wpisy z 20:36–20:40 UTC to uruchomienia `pytest` | logger w testach przekierowany do `tmp_path` | otwarte |

Kolejność proponowana: 1 (największa pojedyncza strata: ~95 odrzuceń całych odpowiedzi testera) → 4 i 3-domknięcie (testy pisane pod niepełny kontrakt) → 6 i 5 (tanie, deterministyczne) → 11 (diagnozowalność) → 7, 8, 9, 12.

## §VI.7. Decyzje użytkownika (2026-11-14)

Ocena użytkownika: problemy z §VI.6 są małe i wszystkie szybkie do rozwiązania. Dwie decyzje zmieniają kierunek pozycji 5 i 8.

**D1. Instalacja pakietów w trakcie przebiegu — usunięta całkowicie** (zastępuje pozycję 8).
Uzasadnienie użytkownika: to zły pomysł, który rozwala wszystko. Dowód z przebiegu: `pip install src.grid_generator` (moduł projektu) w 03. Zakres zmiany:
- akcja `INSTALL_DEPENDENCY` / `INSTALL_PACKAGE` znika z promptu `evolution_architect.md`, z `_KNOWN_EVOLUTION_ACTIONS` i z `orchestration/evolution.py` (gałąź z `install_package`, `_missing_third_party_modules` jako wyzwalacz ewolucji); `tools/evolution/dependency_manager.py` do usunięcia;
- środowisko jest stałe na cały przebieg: zestaw pakietów dostępnych dla kodu wygenerowanego to to, co jest zainstalowane w środowisku przed startem (jedna lista, jawna, podawana agentom);
- import pakietu spoza tej listy to błąd kontraktu L1 dla agenta („pakiet X niedostępny; dostępne: …”), a nie powód do instalacji ani do mutacji promptu.

**D2. Środowisko odporne na błędy modelu: model nie zgaduje importów, harness nie wstawia importów „na zapas”** (zastępuje pozycję 5 i uzupełnia 4b).
Uzasadnienie użytkownika: nie wolno kazać modelowi domyślać się importów ani dopisywać do każdego pliku automatycznie dziesiątek importów, gdy rozszerzeń będzie sto. Kierunek:
- **jedno źródło prawdy o importach**: (a) dla modułów projektu — kontrakt/eksport podaje gotową linię importu każdego publicznego symbolu z kropkowaną ścieżką (`from src.data.synthetic_data_generator import SignalConfig`); (b) dla pakietów zewnętrznych — lista dostępnych pakietów z D1 z jedną kanoniczną formą importu (`numpy as np`, `pandas as pd`, `matplotlib.pyplot as plt`, `pytest`);
- **agent dostaje w ładunku tylko linie importu dla tego, co leży na jego hiperkrawędziach** (sąsiedzi z kontraktu + lista pakietów), więc nie zgaduje nazw ani ścieżek i ładunek nie rośnie z liczbą rozszerzeń projektu;
- **naprawa deterministyczna jest celowana, nie hurtowa**: gdy ruff zgłosi F821 dla nazwy, która ma dokładnie jedno rozwiązanie w źródle prawdy (symbol z kontraktu albo kanoniczny alias pakietu), harness dopisuje tę jedną linię do tego jednego pliku; nazwa bez rozwiązania albo z kilkoma idzie do agenta z listą możliwości;
- odrzucone: automatyczny blok wszystkich możliwych importów w każdym pliku.

**Rozstrzygnięte (2026-11-14): nie.** Celowanej naprawy F821 nie ma. Nierozwiązana nazwa wraca do autora pliku jako ustalenie, z podpowiedzią poprawnej linii importu ze źródła prawdy (jeśli istnieje jednoznaczna).

**D3. Zasada: kto diagnozuje, ten nie edytuje.** Agent krytyczny lub diagnozujący (audytorzy, krytycy, planer naprawczy, architekt ewolucji) i warstwa weryfikacji harnessu niczego w workspace nie zmieniają. Edytuje wyłącznie builder będący właścicielem pliku, w ramach swojego zadania. Uzasadnienie użytkownika: najmniejsza edycja może nieść szereg skutków, których diagnozujący nie widzi (sąsiedzi na hiperkrawędziach, kontrakt, testy, wskaźniki w pracy), a jego zmiana omija bramkę zapisu, kontrakt i `last_writer`.

Konsekwencje do wdrożenia:
- D2: tylko informacja dla agenta, bez dopisywania importów (wyżej).
- **Do przeglądu pod kątem D3:** `test_runner.py` uruchamia w każdej weryfikacji `ruff --fix` oraz `ruff --fix --unsafe-fixes --select F841` na całym workspace (P11 z Audytu II). To edycja wykonywana przez weryfikację, poza bramką zapisu, poza kontraktem i bez `last_writer`; `--unsafe-fixes` może usunąć przypisanie z efektem ubocznym. Zgodnie z D3: weryfikacja tylko zgłasza (mechaniczne ustalenia jako ostrzeżenia albo jako ustalenia dla autora pliku), a ewentualne automatyczne poprawki stylu wykonuje bramka zapisu **przed** zapisem odpowiedzi buildera, w ramach jego zmiany. Decyzja co do `ruff --fix` — do potwierdzenia przez użytkownika.
- Ewolucja zmienia prompty agentów, nie workspace — poza zakresem D3.

Zmieniona kolejność wdrożenia: 1 → 4 + D2 (importy z kontraktu) → 3-domknięcie → D1 → 6 → 11 → 7, 9, 12.

## §VI.8. Realizacja §VI.6–§VI.7 (2026-11-14)

Wdrożone na `main`, bez commitów. `pytest tests` **156/156** (+9 `tests/test_audit_v_fixes.py`, 2 testy instalacji zastąpione), `ruff` czysty.

| poz. | stan | co dokładnie |
|---|---|---|
| VI.6 #1 | zrobione | (a) `building.py`: `test_code`/`csv_content`/`plot_script` zapisywane tylko, gdy plik docelowy jest celem zadania (ta sama ścieżka lub nazwa) albo jeszcze nie istnieje; pominięcie → zdarzenie `SIDE_ARTIFact_SKIPPED`; (b) `_enforce_interface_contract(node_path)`: naruszenie kontraktu w pliku **niebędącym celem** przywraca ten jeden plik (`CONTRACT_FILE_RESTORED`) i zachowuje resztę odpowiedzi; naruszenie w celu nadal odrzuca całość; (c) `seed_tester.md`: `plot_script` usunięty z przykładu, z adnotacją kiedy wolno go zwrócić |
| VI.6 #3 dom. | zrobione | `_plain_symbol`: `src/exp/runner.py.run_all` → (`run_all`, `src/exp/runner.py`); prefiksy `class ` / `def ` zdejmowane |
| VI.6 #4 | zrobione | (a) `class_method_signatures` eksportuje też publiczne atrybuty klasy (w tym członków `Enum`: `Player.X = 1`); (b) każdy eksport ma pole `import` z kropkowaną ścieżką (`module_import_path`: `src/data/gen.py` → `src.data.gen`) |
| VI.6 #6 | zrobione | szybka naprawa celuje w `_repair_target(failed_file)` (producenta artefaktu pochodnego); agentem zostaje `last_writer` producenta albo domyślny dla pliku |
| VI.6 #7 | zrobione | `seed_writer.md`: wiersze o wskaźnikach bez składni `\ref_*` („kopiuj verbatim z `available_ast_symbols`”); `ref_compiler`: nierozwiązany wskaźnik dostaje podpowiedź — placeholder z instrukcji nazwany wprost, a zła ścieżka/nazwa → najbliższe istniejące cele `plik:symbol` (po nazwie symbolu, potem difflib); goły wskaźnik plikowy → instrukcja wyboru pełnego celu |
| VI.6 #9 | zrobione | komunikat odmowy kontraktu zawiera **kod usuniętych symboli z poprzedniej wersji pliku** (`_removed_symbol_sources`, budżet 2000 znaków) — ponowienie wkleja, nie zgaduje |
| VI.6 #11 | zrobione (a, b) | (a) `LLM_CALL_START` (agent, model, tier, rozmiar promptu) logowany **przed** każdym wywołaniem sieciowym; (b) limit zegarowy całego wywołania: wątek-daemon + `join(HARNESS_LLM_WALL_CLOCK_LIMIT_S=600)` → `TimeoutError` zamiast wiecznego czekania (timeout `urlopen` ogranicza tylko jedną operację gniazda) |
| VI.6 #12 | zrobione | `tests/conftest.py`: sesyjna fikstura ustawia `HARNESS_LOG_DIR` na katalog tymczasowy; potwierdzone — pełny przebieg suity nie dotyka `adk/logs/` |
| D1 | zrobione | instalacja usunięta w całości: gałąź `INSTALL_*` z `evolution.py`, akcje z `_KNOWN_EVOLUTION_ACTIONS` (decyzja architekta o instalacji = `UNKNOWN`), `dependency_manager.py` skasowany, `_missing_third_party_modules` i wyjątek w bramkowaniu W4 usunięte, prompt architekta mówi wprost: środowisko stałe, brak akcji instalacji |
| D2 | zrobione | jedno źródło prawdy: `available_package_imports()` (kanoniczna linia importu per pakiet, filtrowana po faktycznej obecności w środowisku) w ładunku każdego buildera jako `available_packages`; L1 `check_import_contract` sprawdza też dostępność pakietów (workspace → stdlib → `find_spec`); **żadnego automatycznego dopisywania importów** (D3) — brakujący pakiet/nazwa wraca jako ustalenie |

**Domknięte 2026-11-15:**
- **D3 / `ruff --fix`:** weryfikacja niczego już nie poprawia. Oba wywołania `ruff --fix` (w tym `--unsafe-fixes` dla F841) usunięte z `test_runner.py`; ustalenia mechaniczne zostają nieblokującymi ostrzeżeniami (`lint_warnings`), blokują nadal tylko `E9,F63,F7,F82`. Decyzja podjęta wprost z zasady D3 (pytanie do użytkownika pozostało bez odpowiedzi; wariant „poprawki w bramce zapisu” odrzucony jako również edycja wykonywana nie przez autora). Test P11 zastąpiony: `test_mechanical_lint_is_a_warning_and_verification_never_edits` (plik po weryfikacji bajt w bajt taki sam). Odwraca P11 z Audytu II w części „naprawiane narzędziem”.
- **§V pkt 21:** `_setup_test_orchestrator` (`tests/test_architectural_phases.py`) przekierowuje `evolution_history_path`; sprawdzone skrótami MD5 — po pełnym przebiegu suity żaden plik w `adk/state/` się nie zmienia.
- `pytest tests` **156/156**, `ruff` czysty.

**Otwarte:** pomiar następnego przebiegu (odsetek napraw po asercjach u kodera, `BUILDER_ANSWER_REJECTED`, wywołania/DONE, zdarzenia `SIDE_ARTIFACT_SKIPPED`, `CONTRACT_FILE_RESTORED`, `LLM_CALL_START` bez odpowiedzi); etap 3 i 4 z §V (R8, R9, R11, R12, R13, logi, fale równoległe, prompty od nowa).

## §VI.9. Przegląd dziennika i kodu (2026-11-15)

**Weryfikacja wdrożeń.** Każdy mechanizm oznaczony w §V (realizacja), §VI.4 i §VI.8 jako zrobiony sprawdzony w kodzie (38 punktów kontrolnych, m.in. `_raise_if_unparsable`, `textwrap.dedent`, `scope=`, `check_import_contract`, `last_writer`, `select_model_tier(failures)`, `FAST_REPAIR_ATTEMPTS`, `rule_rejection_reason`, `_pytest_culprits`, `--import-mode=importlib`, `SIDE_ARTIFACT_SKIPPED`, `CONTRACT_FILE_RESTORED`, `LLM_CALL_START`, `_call_with_wall_clock_limit`, conftest logów) — wszystkie obecne; `INSTALL_*` i `ruff --fix` nieobecne zgodnie z D1/D3. `pytest` 156/156, `ruff` czysty.

**Porządek dziennika.** §V i Audyt V były wstawione przed Audytem I (sprzecznie z zasadą z nagłówka) — przeniesione na koniec, w kolejności chronologicznej, bez utraty treści. Statusy w tabeli-indeksie (Audyt I, II, III, plan falami, Audyt IV, §IV.8, §V, Audyt V) i zdanie o `.env` w §IV.8 zaktualizowane do stanu z 2026-11-15.

**Znalezione słabe miejsca (w kodzie z etapów 0–2 i §VI.8), do decyzji:**

| # | problem | skutek | propozycja | koszt |
|---|---|---|---|---|
| P1 | `_refresh_experiment_after_code` uruchamia eksperyment po zapisie **każdego** `.py`, także `test_*.py` (`building.py:700`; R12 pkt 3) | zbędne uruchomienia eksperymentu przy każdej naprawie testu — czas | pomijać pliki testów | 1 linia + test |
| P2 | `_issue_category`: komunikaty „Wyjątek szybkiej naprawy …” i „Wyjątek zadania naprawczego …” nie pasują do warunku `harness` (szuka „zadania”/„budowania” obok „wyjątek”) → `generic` | kategoria `generic` 15/26 w przebiegu z 2026-11-14; wzorce ewolucji i statystyki rozmyte | rozpoznawać wszystkie trzy formy wyjątku buildera (oraz odrzucenia bramki zapisu) | kilka linii + test |
| P3 | bramka reguł zakazuje każdej nazwy modułu ≥ 4 znaki (`evolution.py:45`); moduł `model.py`, `agent.py`, `game.py`, `data.py` blokuje reguły zawierające zwykłe słowa „model”, „agent”, „data” | dobre, uniwersalne reguły odrzucane jako „nazywa plik projektu” | zakazywać tylko nazw z cechą identyfikatora (`_`, wielka litera w środku, rozszerzenie `.py`, ścieżka) albo dokładnych sygnatur `Klasa.metoda` | kilka linii + test |
| P4 | `REPORT_HARNESS_BUG` po regule zgłaszany przy każdym kolejnym zadaniu z tą samą kategorią (licznik per agent+kategoria na cały przebieg) | 14 / 10 zgłoszeń w 01 / 02 — szum w historii i przerwane naprawy kolejnych zadań | zgłaszać raz per (agent, kategoria) i nie przerywać napraw kolejnych zadań | kilka linii |
| P5 | limit zegarowy wywołania LLM porzuca wątek, ale żądanie do Ollamy dalej się wykonuje; przy `OLLAMA_NUM_PARALLEL=1` następne wywołanie czeka za nim | możliwa kaskada kolejnych przekroczeń limitu po jednym zawieszeniu | po przekroczeniu: krótka pauza i sprawdzenie `/api/ps`, albo ponowienie dopiero po zakończeniu poprzedniego; do zmierzenia, jeśli wystąpi | mały |
| P6 | logi bez rotacji (`harness_process.log` ~1,07 GB, `agent_trace.jsonl` ~0,9 GB; §V #22, S8) | wolna analiza, ryzyko miejsca na dysku | rotacja per przebieg (nowe pliki z datą startu w nazwie) | mały |

Kolejność proponowana: P2, P3 (jakość ewolucji, którą mierzy następny przebieg) → P1 (czas) → P4 → P6 → P5 (tylko jeśli wystąpi).

### §VI.9a. Realizacja P2, P3 i analiza P4, P6 (2026-11-15)

**P2 — zrobione.** `common._issue_category`: odrzucenie przez bramkę zapisu (wszystkie trzy formy „Wyjątek …” + „Zapis odrzucony”, „Edycje symboli odrzucone”, „nic z tej odpowiedzi nie zapisano”, „nie została zapisana”, „Kod nie parsuje się”) → `harness`, i **ma pierwszeństwo** przed błędem, który cytuje (cytowany SyntaxError czy linia pytesta dotyczy odpowiedzi, która nie trafiła na dysk). `contract` tylko dla zweryfikowanych ustaleń „Naruszenie kontraktu…”. Nowa kategoria `document` (nierozwiązane wskaźniki pracy). Test: `test_every_gate_rejection_wrapper_is_harness_not_generic_and_outweighs_quoted_errors`.

**P3 — zrobione.** `evolution._forbidden_rule_names` zakazuje tylko nazw wyglądających na identyfikator (`_`, `.py`, cyfra, wielka litera w środku): `q_learner`, `TicTacToeGame`, `game.py` — tak; `model`, `agent`, `game` — nie. Test: `test_plain_words_are_not_project_identifiers`. `pytest` 158/158.

**P4 — analiza zgłoszeń `HARNESS_BUG_REPORTED` z przebiegu 2026-11-14 (24 zgłoszenia, 01 + 02):**

| przyczyna | zgłoszenia | czyj błąd | stan dziś |
|---|---|---|---|
| symbol z prefiksem pliku/modułu (`train.py:main`, `plot_results.generate_plots`, `config.Hyperparameters`) | 7 (w tym 1 od architekta) | harness | naprawione (`_plain_symbol`, §VI.4/§VI.8) |
| odpowiedź testera odrzucona przez `plot_results.py` (kontrakt pliku nie-celu) | 6 | harness | naprawione (§VI.8 #1) |
| asercja przypisana testowi zamiast kodowi | 4 | harness | naprawione (`_pytest_culprits`) |
| kolizja nazw `test_config.py` (collection error) | 2 | harness | naprawione (`--import-mode=importlib`) |
| naprawa skierowana na `figures/comparison.pdf` | 1 | harness | naprawione (`_repair_target` w szybkiej ścieżce) |
| pisarz: placeholder `file:symbol`, wskaźnik do JSON | 2 | harness (prompt) + model | prompt i podpowiedzi poprawione |
| błąd składni w odpowiedzi (`Kod nie parsuje się`) | 2 | model | kategoria egzekwowana przez harness |
| literówka `config.RANDOM_SEAD` | 1 | model | pojedynczy błąd modelu |

**Wniosek:** ~21 z 24 zgłoszeń wskazało prawdziwe błędy harnessu (wszystkie już naprawione), 3 to błędy modelu. Detektor ma wartość — trafił tam, gdzie ręczna analiza znalazła błędy — ale był hałaśliwy (ten sam powód zgłaszany przy każdym kolejnym zadaniu) i mieszał dwie różne rzeczy.

**Proponowana polityka „kiedy błąd jest powodem do ewolucji”** (do decyzji użytkownika):

1. **Ewolucja (reguła dla agenta)** — tylko gdy agent *mógł wiedzieć lepiej z tego, co dostał w ładunku*, a błąd leży w jego własnym zachowaniu: zweryfikowany zły wynik jego kodu (asercja po poprawnym przypisaniu winy), użycie nazwy spoza kontraktu, który miał w ładunku (`contract`), wskaźnik w pracy spoza `available_*` (`document`), ruff blokujący we własnym pliku. I tylko na wzorzec (≥ 2 zadania).
2. **Nigdy ewolucja** — wszystko, co harness egzekwuje albo za co odpowiada: odrzucenie przez bramkę zapisu (`harness`), składnia, import i pakiety (D1), błąd w pliku, którego agent nie jest autorem, naprawa skierowana na artefakt pochodny, zawieszenie/limit czasu modelu.
3. **Zgłoszenie błędu harnessu** — gdy kategoria z pkt 2 powtarza się w ≥ 2 zadaniach (ten sam wzorzec odrzucenia), albo gdy kategoria z pkt 1 wraca po regule. **Raz na przebieg na (kategoria, odcisk komunikatu)**, z przykładami z różnych zadań; kolejne wystąpienia tylko zliczane, bez przerywania napraw innych zadań.
4. Zgłoszenia lądują w jednym miejscu (`state/harness_bugs.json` + sekcja w podsumowaniu przebiegu), żeby po przebiegu było wiadomo, co naprawić w harnessie.

**P6 — logi.** Stan faktyczny:
- `adk/workspace/benchmarks/<zadanie>/logs/` zawiera `llm_interactions.jsonl/.md`, `experiment.log`, `tectonic.log` — **per zadanie**, ale `llm_interactions` jest eksportowany z pamięci **dopiero po zakończeniu zadania** (`runner.py:387`). Urwane zadanie (03 z 2026-11-14) nie ma go wcale.
- Zdarzenia harnessu (`VERIFICATION`, `BUILDING_RETRY`, `PRZERWANIE`, `LLM_CALL_START`, `EVOLUTION`) są **tylko** w globalnym `adk/logs/harness_process.log`; `adk/logs/agent_trace.jsonl` dubluje `llm_interactions.jsonl`. Oba globalne pliki są dopisywane od października (razem ~2 GB).

Propozycja: na czas zadania benchmarku logger pisze **na żywo** do `<piaskownica>/logs/` (`harness_process.log` + `agent_trace.jsonl`), kopiowanych razem z resztą do `benchmarks/<zadanie>/logs/`; globalne `adk/logs/` tylko dla uruchomień poza benchmarkiem. Każdy przebieg zaczyna od czystych plików, urwane zadanie zostawia pełny ślad, `scripts/analyze_run.py` czyta folder zadania. Stare globalne logi do archiwizacji/usunięcia przez użytkownika.

**P6 — zrobione (2026-11-15).** `core/logger.set_process_log_dir`; `runner.py` na czas każdego zadania kieruje logger do `<piaskownica>/workspace/logs/` (świeże pliki, bo piaskownica startuje z `reset=True`), skąd `harness_process.log` i `agent_trace.jsonl` są kopiowane z resztą workspace'u do `benchmarks/<zadanie>/logs/`; po pakiecie logger wraca do `HARNESS_LOG_DIR` / `adk/logs/`. Zapis jest na żywo, więc zadanie urwane w połowie zostawia pełny ślad (do tej pory zdarzenia harnessu były tylko w globalnym pliku, a `llm_interactions` powstaje dopiero po zakończeniu zadania). Katalog `logs/` jest poza hipergrafem i poza weryfikacją. `scripts/analyze_run.py --logs <folder zadania>`. Test: `test_benchmark_task_logs_live_into_its_own_folder`. `pytest` 159/159. **Do zrobienia przez użytkownika:** zarchiwizować/usunąć stare globalne `adk/logs/harness_process.log` i `agent_trace.jsonl` (~2 GB, przebiegi do 2026-11-14).

**P4 — decyzja użytkownika (2026-11-15): nie ruszać.** Analiza i propozycja polityki zostają powyżej jako materiał na później.

## §VI.10. Awaria przebiegu 01 z 2026-11-15: `PermissionError` przy wskaźniku na katalog

**Objaw.** Przebieg 01 padł na `Q2_CRITIC` (weryfikacja `thesis.md`): `ORCHESTRATOR_CRASHED … PermissionError: … workspace\src`, a następnie cały pakiet zakończył się wyjątkiem w `publish_workspace_thesis_bundle` — bez podsumowania.

**Przyczyna.** Pisarz zapisał wskaźnik `\ref_ast{src:evaluation.py:evaluate_agent}` (dwukropek zamiast ukośnika). Wyrażenie wskaźnika `([^:}]+):([^}]+)` dało plik `src` i symbol `evaluation.py:evaluate_agent`. `ref_compiler._lookup_ast_value` sprawdzał `exists()`, nie `is_file()`, i próbował czytać **katalog** `src` → Windows: `PermissionError`. Błąd wystąpił dwa razy: w weryfikacji (złapany przez runner jako `CRASHED`) i w publikacji (bez żadnej ochrony → koniec pakietu).

**Zasada.** Treść od modelu (wskaźniki, ścieżki, nazwy) jest daną wejściową: zła wartość ma dać ustalenie dla agenta, nigdy wyjątek harnessu. Awaria jednego etapu jednego zadania nie może kończyć pakietu.

**Poprawki** (`pytest` 161/161, `ruff` czysty):
- `ref_compiler`: `is_file()` zamiast `exists()` we wszystkich wyszukiwaniach celu (`_lookup_ast_value`, `_lookup_csv_value`, `_py_path`, `_csv_path`, `_replace_ast`, `_replace_csv`); odczyt celu w `try/except (OSError, UnicodeDecodeError, ValueError, csv.Error)` → ustalenie „Nie da się odczytać …”; komunikat „(to katalog, nie plik)”; podpowiedź poprawnej formy: `\ref_ast{src/evaluation.py:evaluate_agent}`.
- `runner.py`: publikacja zadania w `try/except` → `artifacts.publish_error` + traceback, status `COMPLETED` → `COMPLETED_WITH_GAPS`, pakiet idzie dalej i zapisuje podsumowanie; generator PDF podsumowania i wydruk w `main.py` obsługują zadanie bez artefaktów publikacji.
- Testy: `test_pointer_naming_a_directory_is_a_finding_not_a_crash`, `test_failed_publishing_of_one_task_does_not_end_the_suite`.

**Przy okazji:** dwukrotnie przy dopisywaniu kodu przez powłokę `\ref_ast` zamieniło się w `\r` + `ef_ast` (powrót karetki) — ten sam typ błędu, który Audyt II §II.11 opisał w `orchestrator.py`/`thesis_publisher.py`. Wykryte przez testy, poprawione; w kodzie z `\ref_*` używać surowych stringów lub `\`.

## §VI.11. Analiza przebiegu 01 z 2026-11-15 (pierwszy po §VI.8, P2/P3, P6)

Przebieg 09:55–11:04 UTC, 201 wywołań LLM, 67,5 min, udział LRM 48% (wzrost z 29%). Zakończony awarią z §VI.10. Logi na żywo w piaskownicy zadziałały (P6) — cała analiza z `scripts/analyze_run.py --logs <piaskownica>/workspace/logs`.

**Co zadziałało (potwierdzone danymi):** wina za porażki idzie do autora kodu (porażki: koder 30, tester 15; w przebiegu z 2026-11-14 tester 57, koder 26); `CONTRACT_FILE_RESTORED` ×3 i `SIDE_ARTIFACT_SKIPPED` ×2 — odpowiedzi testera nie są już tracone przez `plot_results.py`; żaden nieparsowalny plik nie trafił na dysk; reguły ewolucji mają formę „When…, because…” bez nazw plików.

| # | problem | dowód | propozycja |
|---|---|---|---|
| N1 | awaria na wskaźniku do katalogu | §VI.10 | **naprawione** (§VI.10) |
| N2 | **koder przepisuje testy.** Odkąd asercja jest winą kodu, koder w szybkiej naprawie poprawia test zamiast modułu — ryzyko „naprawy” przez osłabienie testu | `CROSS_ROLE_WRITE` ×7 (było 0–1): `test_experiment.py`, `tests/test_qlearning_agent.py` przez `seed_coder` w T20_FIX1/2, T24_FIX_2/6/7, Q1_FIX1_FIX1/2 | zapis pliku testu przez kodera pomijany (jak artefakt poboczny), reszta odpowiedzi zostaje; zdarzenie zostaje w logu; jeśli koder uważa test za błędny, pisze to w `summary` → przy następnej porażce naprawa idzie do testera. Rozstrzyga Q12 danymi |
| N3 | **zagnieżdżony `workspace/workspace/` i zdublowane testy.** Ścieżka `workspace/tests/test_experiment.py` z odpowiedzi jest przyjmowana dosłownie; ten sam test powstaje jako `test_experiment.py` i `tests/test_experiment.py` | Q1_FIX1_FIX2; `OFF_TARGET_WRITE` tester → `tests/test_experiment.py` przy węźle `test_experiment.py`; w workspace 01 z 2026-11-14 też był katalog `workspace/` | bramka zapisu zdejmuje prefiks `workspace/`; plik testu o nazwie, która już istnieje gdzie indziej w workspace, trafia do istniejącego pliku |
| N4 | **ucięte nazwy wyjątków w podsumowaniu pytesta** dzielą jedną porażkę na kilka kategorii i odcisków | `- AssertionEr...`, `- Asser...`, `- NameE...` (szerokość terminala w podprocesie); kategorie `pytest:AssertionEr`, `pytest:ValueErro` | `COLUMNS=300` w środowisku podprocesu pytesta; kategoria z linii `E   XError`, gdy jest |
| N5 | **brakujące importy kosztują pełny cykl** (weryfikacja + szybka naprawa) | ~14 × ruff F821: `np`, `pytest`, `tempfile`, `os`, `patch`, `Config` | sprawdzenie nieznanych nazw (ruff F821) w bramce zapisu, przed zapisem: odrzucenie z komunikatem → natychmiastowe ponowienie u autora (D2/D3: harness niczego nie dopisuje, autor poprawia sam) |
| N6 | **za cienki szkielet konstruktora.** `Config.__init__(self)` w szkielecie; implementacja potrzebuje parametrów; model nie używa `contract_change` | 9 odrzuceń „Config.__init__(self) -> Config.__init__(self, learning_rate, …)”, „usunięto run_experiment()” | (a) prompt szkieletu: konstruktory i funkcje z pełnymi parametrami (nie samo `self`); (b) do decyzji: pierwsze rozszerzenie sygnatury, która w szkielecie nie miała parametrów, dozwolone bez `contract_change` (zdarzenie `CONTRACT_CHANGED`) |
| N7 | **niejasne odmowy** | `ast_edits` na `thesis.md` („SyntaxError in new_code”); „pola ['ast_edits'] nie pasują” przy elementach bez `symbol`/`code`; „pola ['task']” | komunikaty: „`ast_edits` tylko dla `.py` — pracę zmieniaj przez `sections`”; wskazać brakujące klucze elementu `ast_edits`; pole `task` w odpowiedzi = echo ładunku, ignorować |
| N8 | **koszt Gate 3** | `redteam_critic_guard` LRM ×6, mediana 59 s, wejście ~69 tys. znaków; `code_auditor` (Gate 3) ~66 tys. znaków | ładunek Gate 3: sygnatury modułów + nieprzechodzące testy + skompilowana praca zamiast pełnego kodu wszystkich plików; budżet znaków jak w §IV.6.4 |
| N9 | eskalacje testera na LRM | tester: 20 × LRM, 31 × SML | skutek N2/N4/N5 (powtarzające się porażki); ocenić po ich naprawie |

Kolejność proponowana: N2 i N3 (integralność testów i workspace'u) → N4 (wiarygodność kategorii, od której zależy ewolucja) → N5 (najtańszy zysk czasu) → N7 → N6 (wymaga decyzji co do b) → N8.

### §VI.11a. Realizacja N2, N3, N4, N6, N7 (2026-11-15)

Decyzja użytkownika: wdrożyć N2, N3, N4, N6, N7; **N5, N8, N9 — nie ruszać**. `pytest` **169/169** (+8 `tests/test_run_1115_fixes.py`; `test_cross_role_and_off_target_writes_are_logged` przepisany na zapis testera do modułu, bo zapis kodera do testu jest teraz pomijany), `ruff` czysty.

| # | co dokładnie |
|---|---|
| N2 | `building._apply_builder_output(agent=)`: zapis pliku testu przez `seed_coder*` (w `files`, `ast_edits`, `test_code`, edycji całego pliku) jest pomijany, reszta odpowiedzi zostaje; zdarzenie `CODER_TEST_WRITE_SKIPPED`. Gdy odpowiedź kodera to wyłącznie test → `MaterializationError` „pliki testów należą do testera … jeśli test jest błędny, napisz to w 'summary'”. Tester nadal może zapisać moduł (logowane jako `CROSS_ROLE_WRITE`) |
| N3 | `_canonical(rel)` w bramce zapisu (pliki, `ast_edits.file`, artefakty poboczne): zdejmuje prefiksy `workspace/` i `./`; plik testu, którego ścieżki nie ma, a jego nazwa istnieje w dokładnie jednym miejscu workspace'u (poza `logs/`), trafia do istniejącego pliku |
| N4 | `test_runner`: `COLUMNS=300` dla podprocesu pytesta; `common._issue_category` bierze nazwę wyjątku z linii `E   XError` (`_PYTEST_E_LINE`), podsumowanie pytesta tylko jako zapas |
| N6 | (a) `seed_coder.md` i opis zadania SKELETON (`planning._skeleton_first`): konstruktory z pełną listą parametrów, nigdy samo `__init__(self)`; (b) `contract_check._is_placeholder_extension`: pierwsze parametry dla sygnatury zastępczej `()` / `(self)` nie są naruszeniem kontraktu, kontrakt się aktualizuje, zdarzenie `CONTRACT_CHANGED` z powodem „uzupełnienie sygnatury zastępczej ze szkieletu” (`interface_contract_extensions`); zmiana prawdziwej sygnatury nadal chroniona |
| N7 | `ast_edits` na pliku innym niż `.py` → „działa tylko dla plików .py; pracę zmieniaj przez 'sections', inne pliki przez 'files'”; element `ast_edits` bez `symbol`/`code` → błąd z listą kluczy, jakie miał (wcześniej znikał i wychodził jako „pola ['ast_edits'] nie pasują”); `task`, `target_file`, `task_id` w `_METADATA_KEYS` (echo ładunku ignorowane) |

## §VI.12. Przyczyny u podstaw: szkielet, kontekst agentów i prompty (przebieg 01 z 2026-11-15, 11:30–12:13 UTC)

Przebieg po §VI.11a: 152 wywołania LLM, 41,6 min, udział LRM 56%. Kolejka z planu + 4 przebudowy (Q1–Q4), potem `PRZERWANIE` „WYCZERPANO CZTERY PRZEBUDOWY KOLEJKI” → `COMPLETED_WITH_GAPS`: 17 braków, `thesis.pdf` zbudowany, na końcu 2/8 testów czerwone, ruff F821 w `src/game_environment.py:172`, brak `results.csv`. To nie jest wyjątek, tylko zaplanowane zatrzymanie (`recovery._rebuild_queue`). Pętla napraw nie zbiega, bo naprawia objawy sprzeczności, które powstają na samym początku przebiegu. Diagram przepływu: artefakt „Przepływ harnessu – benchmark 01”.

### Przyczyny u podstaw

| # | problem | dowód | propozycja |
|---|---|---|---|
| U1 | **szkielet wymyśla architekturę bez planu.** Planer (LRM) opisuje API w prozie zadań, a SKELETON (SML) go nie widzi i ma w prompcie „This is your design: choose names and structure freely” (`seed_coder.md` §1.1) | ładunek SKELETON: 3,2 tys. znaków, sama lista modułów; plan: `TicTacToeEnv` z `reset/step/get_state_hash/is_terminal`, `QAgent.train/select_action`, `RandomAgent`; szkielet: `GameState` + `GameEnvironment` bez `step`/`get_state_hash`, `Q_Learning_Agent(state_encoder, …)`, dwa losowe agenty (`RandomOpponentAgent` w `game_environment.py`, `RandomPlayerAgent` w `random_agent.py`, ten drugi nieużywany). Opisy kolejnych zadań i kontrakt mówią co innego: tester pisze pod opis, koder pod kontrakt (`get_state_hash` w kodzie i testach, `Q_Learning_Agent()` bez argumentów, `patch('src.experiment.write_csv')`) | planer (i tak wywoływany raz, LRM) zwraca pole `interfaces`: moduł → klasy/funkcje z sygnaturami i jednym zdaniem opisu. Opisy zadań i kontrakt powstają w jednym wywołaniu. Szkielet generuje harness deterministycznie z `interfaces` (docstring + `raise NotImplementedError`), bez LLM; SML dalej robi całą implementację (dwa tiery bez zmian) |
| U2 | **„szkielet” to półimplementacja z błędami**, a weryfikacja go przepuszcza | 0 × `NotImplementedError`, 9 funkcji z ciałem (w 02 też 0 × `NotImplementedError`). `check_winner` zwraca remis, póki jest wolne pole, przed sprawdzeniem wygranej; `simulate_episode` to nieskończona pętla z wywołaniem nieistniejącego `_agent_move`; `select_action` czyta niezdefiniowane `self.epsilon`; gracz kodowany jako 1/2, 1/-1 i `True`. Weryfikacja SKELETON: 1 s, PASS (brak testów, kod się kompiluje). Te ciała stają się „zastanym kodem”, który kolejne zadania łatają | rozwiązane przez U1. Jeśli szkielet zostaje przy LLM: bramka zapisu dla SKELETON odrzuca każdą funkcję, której ciało nie jest docstringiem + `raise NotImplementedError` (poza stałymi konfiguracji) |
| U3 | **tester nie widzi modułu, który testuje.** `exports` w ładunku = pliki na wspólnych hiperkrawędziach węzła; krawędzie powstają z importów, a nowy plik testu jeszcze ich nie ma → zostaje tylko wymuszona `E1` (`plot_results.py`) | pierwsze zadania: T7 (`tests/test_game_environment.py`), T10 (`tests/test_agents.py`), T16 → `exports` = tylko `src/plot_results.py`; T9 (`src/random_agent.py`) też. Prompt testera: „The interface of every module is in `exports.signatures` … never guess” — ładunek temu przeczy. Skutki w ustaleniach: `NameError` ×7, `fixture not found` ×4, `AttributeError: Mock` ×4, `unexpected keyword argument` | `exports` dla pliku bez krawędzi (zawsze dla testów): moduły z kontraktu wskazane w opisie zadania + `test_<x>.py` → moduł `<x>`; w małym projekcie po prostu sygnatury wszystkich modułów kontraktu (największe zaobserwowane `exports`: 5,5 tys. znaków) |
| U4 | **prompt testera sam produkuje plik testu poza `tests/`** (nawrót N3) | `seed_tester.md`: „One test file per module: `test_<module>.py`”, przykład `"test_file": "test_<module>.py"`, `"import <module>"`. Węzeł `n16` = `test_experiment.py` w katalogu głównym; od Q3 to on daje czerwone testy | przykłady w prompcie: `tests/test_<module>.py` i `from <pole import z exports> import <Symbol>`; `_canonical`: `test_*.py` bez katalogu → `tests/` |
| U5 | **rola testera obejmuje wyniki i wykresy**, więc planer daje mu artefakty pochodne | `seed_tester.md` §1.1–1.2 (porównanie metod, `generate_plots`); `task_planner.md` przyrost 3: „figures, result checks (`seed_tester`)” → T16 na `results.csv` dla testera | tester = tylko testy; wykresy = moduł kodera; planer: artefakt pochodny (`results.csv`, rysunki) nigdy nie jest celem zadania, tylko jego producent (to samo, co `_repair_target` robi już przy naprawach) |
| U6 | **zadanie nie mówi, kiedy jest skończone.** Agent dostaje prozę opisu, a nie to, co sprawdzi weryfikacja | koder nie wie, które testy muszą przejść, tester — których symboli ma dotyczyć, pisarz — że nie ma jeszcze żadnych wierszy CSV | harness dokleja do zadania deterministyczne pole `done_when`: koder — sygnatury do wypełnienia + pliki testów, które muszą przejść; tester — symbole z kontraktu do pokrycia; pisarz — dostępne wskaźniki, a przy pustym `available_csv_rows` wprost „nie ma jeszcze wyników: opisz planowany pomiar bez liczb i bez `\ref_csv`” |
| U7 | **szum w ładunku małego modelu** | koder i tester dostają `user_prompt` z „DOCUMENT FORMAT: Praca Inżynierska…”, `grounded_hypergraph_state` z dyrektywami o rysunkach („Draw an architecture diagram inline (TikZ or Mermaid)”), wagi węzłów, puste `canonical_baselines`. Ładunek 2,5–3,7 tys. tokenów w pierwszym podejściu, do 7,9 tys. w naprawie — nieduży, ale brakuje w nim akurat kontraktu (U3) | ładunek per rola: koder/tester — zadanie, treść pliku, sygnatury z kontraktu, `failing_tests`, `done_when`; pisarz — grounding, spis treści, cytowania |

### Przepływ (pętla napraw)

| # | problem | dowód | propozycja |
|---|---|---|---|
| U8 | ścieżka z ruff w formacie zwięzłym nierozpoznana w `routing._workspace_paths_in` (szuka tylko `-->`, `File "…"`, `FAILED`) | `Ruff lint failure: adk\…\src\game_environment.py:172:33: F821` → „błąd bez pliku” → `Q4_CODE` na `src/experiment.py` | wzorce `(\S+?\.py):\d+:\d+: [A-Z]+\d+` i `(\S+?\.py):\d+: in ` (krótki traceback pytesta) |
| U9 | zadania dla pracy w każdej generacji, choć kod jest czerwony i nie ma CSV; `CRITIC` i `REFS` dotyczą tych samych wskaźników | Q1–Q4: każda ma `CRITIC`/`REFS`; `csv_columns: []`; `Q4_REFS` BLOCKED po porażce `Q4_CRITIC`; pisarz wstawia `\ref_csv{<file>}`, `\ref_csv{file}` | `_tasks_from_audit`: bez zielonego pytesta i CSV nie generować zadań na wskaźniki zależne od wyników; potem jedno zadanie zamiast `CRITIC` + `REFS` |
| U10 | komunikat `NOWA KOLEJKA n/3`, a limit to 4 | `recovery._rebuild_queue` | ujednolicić; podnoszenie limitu nic nie da przed U1–U3 |

Spór tester–koder (szybka naprawa zadania testera idzie do kodera i odwrotnie: `Q1_FIX1_FIX1` → `q_learner.py`, `FIX2` → `test_agents.py`) to w tym przebiegu skutek U1 i U3, nie osobna przyczyna. Kontrakt nie jest całkiem zamrożony: `contract_change` użyto, `CONTRACT_CHANGED` ×3, jedno odrzucenie bez powodu (`simulate_episode`); problem w tym, że kontrakt startuje sprzeczny z planem, a zmiany idą po kawałku.

Kolejność proponowana: U1 (+U2) → U3 → U4, U5 (prompty) → U6 → U9, U8 → U7, U10. Stan: **otwarte, do decyzji użytkownika**.

### §VI.12a. Realizacja U1–U10 (2026-11-15)

Decyzje użytkownika: wdrożyć cały plan; planer projektuje interfejsy, szkielet bez LLM; tester traci wykresy i wyniki na rzecz kodera. `pytest` **178/178** (+9 `tests/test_root_causes_1115.py`; dwa testy przepisane na nową regułę U5: `test_healing_keeps_planner_order…` — brak zadania na `results.csv`; `test_benchmark_runner_single_task…` — cykl fali wyników na `core.py`), `ruff` czysty. Bez przebiegu na żywo.

| # | co dokładnie |
|---|---|
| U1 | `task_planner.md`: pole `interfaces` (moduł → źródło interfejsu), opisy zadań używają nazw z interfejsów. `planning._plan_interfaces` (słownik lub lista `{file, source}`), `_interface_gaps` (moduły bez interfejsu, nazwy `x(` / `` `x` `` spoza interfejsów; pomija pakiety `np.` i nazwy plików). Braki → jedno ponowienie planisty z `error_feedback`; potem przebieg idzie dalej. `interfaces` w `academic_blueprint.json`. `building._execute_builder_step`: zadanie `SKELETON` przy niepustych `interfaces` nie woła modelu — harness zapisuje stuby (`SKELETON_FROM_PLAN`) przez zwykłą bramkę zapisu i ustala kontrakt |
| U2 | `contract_check.stub_source`: ciała funkcji i metod → docstring + `raise NotImplementedError`, zostają importy, stałe, atrybuty klas. `building._skeleton_stubbed`: tak samo dla szkieletu napisanego przez model (ścieżka zapasowa, też w ponowieniu) |
| U3 | ładunek zadania na pliku `.py`: `exports` = sygnatury wszystkich modułów kodu (nie testów) + dotychczasowe z krawędzi |
| U4 | prompt testera: `tests/test_<module>.py`, import z pola `import`; `_clean_task`: cel `test_*.py` bez katalogu → `tests/`; `_canonical`: goła nazwa testu = własny plik zadania w `tests/` |
| U5 | prompt testera bez wyników i wykresów; `generate_plots` w prompcie kodera; `_clean_task`: cel `*.csv/png/pdf/svg` lub rola `results` → moduł punktu wejścia, koder (`PLAN_OVERRIDE`); leczenie planu nie dodaje zadania „results”, gdy jest zadanie na punkcie wejścia, a gdy dodaje — na punkt wejścia dla kodera |
| U6 | `building._done_when` → pole `done_when` w ładunku: test (ścieżka w `tests/`, tylko symbole z `exports`, pytest + ruff), moduł (kompilacja/import/ruff, sygnatury, testy na krawędziach), praca (wskaźniki z groundingu; przy pustych `available_csv_rows` zakaz `\ref_csv`). Prompty kodera, testera i pisarza zapowiadają `done_when`; pisarz ma regułę „brak wyników” |
| U7 | **nie zrobione** (ładunek per rola) — ocenić po przebiegu |
| U8 | `routing._workspace_paths_in`: ruff zwięzły `ścieżka.py:L:K: KOD` i krótki traceback `ścieżka.py:L: in` (też z literą dysku) |
| U9 | `recovery._tasks_from_audit`: przy czerwonym pytest lub braku CSV ustalenia o wynikach (`ref_csv`/`csv`) czekają (zostają na liście braków); błędy symboliczne dołączone do `CRITIC`, zadanie `REFS` usunięte |
| U10 | komunikat `NOWA KOLEJKA n/4` |

Uwagi użytkownika z przeglądu (2026-11-15), **zrobione**:
- **jeden język dla modelu — angielski.** Wszystkie teksty, które harness dokleja modelowi, w `orchestration/agent_texts.py`: opisy zadań (plan, leczenie planu, audyt), `done_when`, komunikaty odrzuceń bramki zapisu i kontraktu, polecenia napraw, feedback planera, ustalenia weryfikacji (rozdziały, PDF). Ustalenia narzędzi (`contract_check`, `ref_compiler`, `test_runner`, `experiment_runner`, `ast_editor`, `agent_mutator`) przetłumaczone na miejscu, razem ze sprzężonymi wzorcami (`_issue_category`: „contract violation”, „does not parse”; `GATE_REJECTION`; „removed”; „missing chapters”). Przykłady w promptach `task_planner`, `remediation_planner`, `redteam_critic_guard` po angielsku; planer pisze opisy zadań po angielsku. Po polsku zostają: treść pracy (w tym sekcja braków), komunikaty dla użytkownika (konsola, logi, HITL), słowa kluczowe do rozpoznawania polskich nagłówków i „AI fluff”.
- **pliki rdzenia ≤ 400 linii** (podział bez zmiany zachowania; nowe mixiny w klasie orkiestratora): `building.py` → `building.py` + `write_gate.py` + `contract_gate.py`; `planning.py` → `planning.py` + `plan_healing.py` + `plan_interfaces.py`; `orchestrator.py` → `orchestrator.py` + `orchestration/repair.py`; `verification.py` → `verification.py` + `factual_audit.py` (+ `thesis_missing_chapters`) + `failure_attribution.py` (+ `_task_scope`). Największy plik: `common.py` 394. Poza zakresem (decyzja użytkownika): `thesis_publisher.py` 991, `template_manager.py` 767, `core/llm.py` 746, `research_recon.py` 501.
- `pytest` 178/178, `ruff` czysty.

### §VI.12b. Przegląd „podobnych niespodzianek” i martwego kodu (2026-11-15)

Na prośbę użytkownika: szukanie usterek tej samej klasy co U1–U3 (agent nie dostaje tego, czego potrzebuje; prompt obiecuje coś, czego harness nie robi) oraz martwego kodu. `pytest` **181/181** (+3 testy w `tests/test_root_causes_1115.py`), `ruff` czysty. Bez przebiegu na żywo.

| # | niespodzianka | dowód | poprawka |
|---|---|---|---|
| S1 | **pisarz naprawiał wskaźniki na ślepo** | Q2–Q4 `CRITIC`: `existing_content` = nagłówki + ostatnie 600 znaków `thesis.md`; rozdziałów z błędnymi wskaźnikami nie widział (13 nieudanych prób) | `building._document_context`: rozdziały zawierające wskaźniki wymienione w zadaniu |
| S2 | **rozdział ucinany do 1500 znaków przed „zastąp sekcję”** | `_execute_builder_step`: `[:1500]`; rozdział ma 3–6 tys. znaków | cały rozdział, budżet 6000 z jawną adnotacją o ucięciu |
| S3 | **błąd eksperymentu nie docierał do nikogo** (skutek U5) | dołączany tylko przy `is_data_scope` (zadanie na `results.csv`), a takich zadań już nie ma | dołączany też do zadania na module punktu wejścia |
| S4 | **`generate_plots` z `src/` nigdy nie uruchamiany** | skrypt eksperymentu szukał `plot_results.py` tylko w `.` i `code/`; w 01 był `src/plot_results.py` | `importlib.util.find_spec("plot_results")` (te same katalogi co `PYTHONPATH`) |
| S5 | **publikacja nie uruchamiała eksperymentu z planu** | `publish_workspace_thesis_bundle` pisał szablonowy `run_experiment.py` (`import core`) i wołał eksperyment bez punktu wejścia → konwencja znajdowała ten skrypt → „No module named 'core'” | `runner._declared_entrypoint` → `entrypoint=`; szablonowy skrypt tylko bez punktu wejścia |
| S6 | **parafraza modelu zastępowała ustalenia kompilatora wskaźników** | audytor symboliczny (SML) zwracał `\ref_csv{<file>}` zamiast dokładnych błędów z podpowiedziami; jego wersja wygrywała; 26 wywołań | zadania pośrednie: tylko ustalenia deterministyczne (jak audytor kodu); bramka 3: kompilator pierwszy, model uzupełnia |
| S7 | prompt `discoverer_researcher` żądał pól wyrzucanych przez bramkę zapisu | `competitor_baselines`, `research_gap` | usunięte; luka badawcza w treści sekcji |
| S8 | polskie teksty dla modelu bez znaków diakrytycznych (pominięte przy §VI.12a) | `[Kontekst sekcji: …]`, `Brak opisu`, `Usterka obrony pracy`, komunikaty `test_runner`/`ast_editor`/`ref_compiler`/skryptu eksperymentu | do `agent_texts.py` / po angielsku |

**Martwy kod usunięty** (skan: definicja bez żadnego odwołania w `adk/`, `main.py`, `scripts/`; dynamicznych odwołań brak): `LLMConnectionManager.resolve_active_provider/select_model_for_tier/test_connection_endpoints`, `models.EvolutionEvent`, `template_manager._parse_markdown_sections/_build_canonical_chapters/list_available_templates`, `ref_compiler.strip_dangling_symbolic_tags/_csv_path/_py_path`, `literature_engine.fetch_live_or_curated_papers`, `adk.ADK_ROOT`, `agent_texts.THESIS`, `benchmarks/mock_fixtures.py`; duplikat `common._default_agent` (= `_agent_for_path`); 23 nieużywane re-eksporty w `orchestrator.__all__`; nieużywane re-eksporty w `__init__.py` pakietów `benchmarks`, `core`, `mocks`, `tools.building`, `tools.evolution`. Ostatni skan: 0 nieużywanych definicji.

**Dług techniczny, który zostaje** (do decyzji): bardzo długie funkcje (`_plan_phase`, `_run_verification_step`, `_apply_builder_output`, `_repair_task`: ~200–300 linii); pliki > 400 poza rdzeniem (`thesis_publisher.py`, `template_manager.py`, `core/llm.py` z odpowiedziami mock w środku, `research_recon.py` z polskimi danymi dziedzinowymi); szablon `write_executable_runner_script` związany z monolitem `core.py`; resztki roli `results` (`ROLE_DEFAULTS`, wstrzykiwanie porażek mock); U7.

# Audyt VI — 2026-11-16: przebieg 01 i 02 po §VI.12a, błąd u podstaw hipergrafu → §VII

Stan: **A0–A10 wdrożone 2026-11-16 (§VII.13), bez przebiegu na żywo.** **Najważniejsza część: specyfikacja hipergrafu w §VII.12** (decyzja użytkownika: hipergraf jest rdzeniem harnessu). Decyzja użytkownika (2026-11-16): kierunek D4 przyjęty, wdrożenie po dalszej rozmowie. Sekcja ma dwie części: co dokładnie zepsuło 01 i 02 (§VII.1–VII.2) oraz dlaczego od kilku audytów naprawiamy skutki, a nie przyczynę — wraz z projektem, który to domyka (§VII.3–VII.9).

## §VII.1. Przebieg

| | 01_rl_tictactoe | 02_ml_anomaly_detection |
|---|---|---|
| czas (UTC) | 15:44 → 16:35 (51 min) | 16:35 → 17:41 (66 min) |
| wywołania LLM | 160, udział LRM 58% | 204, udział LRM 46% |
| koniec | `PRZERWANIE` „WYCZERPANO CZTERY PRZEBUDOWY KOLEJKI” | to samo |
| pytest na końcu | FAIL: `NameError` przy zbieraniu `tests/test_ql_agent.py` | FAIL: `ImportError` w 4 modułach (`N_REPETITIONS`, `SEED_VALUE`, …) |
| punkt wejścia | `src/run_experiment.py` = stub `raise NotImplementedError` do końca | `src/experiment.py` nigdy nie zaimplementowany (tylko naprawy) |
| `results.csv` | brak | brak |
| porażki wg agenta | tester 21, koder 19, pisarz 7 | koder 80, pisarz 15, tester 12, specjalista 3 |
| kategorie | `pytest:AttributeError` 7, `pytest:NameError` 7, `contract` 6 | `contract` 58, `document` 15, `pytest:NameError` 9 |

Wykluczone jako przyczyna: obcinanie promptu. Ładunek SML ma medianę 13–20 tys. znaków (~4–6 tys. tokenów) przy `num_ctx`=32768; ostrzeżenie o ucięciu nie wystąpiło. „Krzaki” w polskich znakach widoczne w konsoli to artefakt konsoli Windows — w `agent_trace.jsonl` tekst jest poprawny.

## §VII.2. Mechanizmy, które zepsuły 01 i 02 (X1–X6)

| # | mechanizm | dowód | gdzie w kodzie |
|---|---|---|---|
| X1 | **porażka zadania blokuje wszystkie późniejsze zadania na tym samym pliku, a `SKELETON` jest przypięty do pliku punktu wejścia.** Szkielet z planu nie przechodzi weryfikacji (błędy w samym planie, X2), po 4 naprawach FAILED → zadanie implementacji punktu wejścia BLOCKED. Przebudowy kolejki tworzą tylko zadania `*_FIX` z audytu i nigdy nie przywracają zablokowanego zadania implementacji. Status BLOCKED jest tylko w `print`, nie w `harness_process.log` | 01: kolejka po leczeniu zawiera T9 i T12 na `src/run_experiment.py` oraz T13 na `src/plot_results.py`; żadne nie zostało uruchomione (po T11 od razu T14). 02: kolejka zawiera T13 „Create src/experiment.py with the entrypoint run_experiment()” — nieuruchomione; porażka T4 (rozdz. 1) zablokowała też T12, T15, T16, T17 (rozdz. 2–6), stąd zadania `Q*_CH*` w każdej generacji | `orchestrator.py:306-314` (blokada po pliku), `plan_healing._skeleton_first:255` (`entry_file if entry_file in modules`), `recovery._tasks_from_audit` |
| X2 | **plan jest zamrażany jako kod bez sprawdzenia, że da się go wykonać** | 02: `interfaces["src/config.py"]` zawiera `SEEDS = field(default_factory=…)` poza dataclass (→ `TypeError: 'Field' object is not iterable` w szkielecie), `data_generator.py` używa `List` bez importu. 01: `run_experiments(config: dict)` — harness woła punkt wejścia bez argumentów (`experiment.log`: „requires the arguments ['config']”); planer naprawczy w `SKELETON_FIX_2` kazał tę sygnaturę zachować | `planning._plan_phase`, `plan_interfaces._interface_gaps` (sprawdza tylko obecność modułów i nazw) |
| X3 | **`edit_ast_node` po cichu psuje pliki.** (a) nieznany symbol → dopisany na końcu modułu; (b) podmieniana pierwsza definicja, a Python używa ostatniej → po duplikacie naprawy trafiają w martwy kod; (c) importy tylko dopisywane (deduplikacja po `ast.dump`), żadnego sposobu usunięcia starego importu; (d) fragment z kilkoma definicjami → zostaje jedna, reszta znika bez błędu; (e) symbol = nazwa modułu (`src.experiment`, `src/experiment.py`) → **cały plik nadpisany fragmentem** | koder odpowiada `ast_edits` w 113/119 odpowiedzi (02). `experiment.py`: 3× `run_experiment`, 2× `predict`, `fit`/`predict` na poziomie modułu (edycje `__init__`, `fit`, `predict`, `__main__` o 16:53:35 i 17:25:00); dwa importy z `src.config` — stary `from src.config import CHANNELS, …, N_REPETITIONS` (l. 7) jest nieusuwalny i to on daje końcowy `ImportError`. 17:24:51: symbol `src.experiment` z trzema importami nadpisał cały plik. W 02 8 z 14 plików `.py` ma zdublowane definicje lub importy; 01: `test_ql_agent.py` z blokiem `with patch.object(agent…)` na poziomie modułu | `tools/building/ast_editor.py` (`if not replaced: new_body.append`, `and not replaced`, `deduped_imports`, `matching_stmt`), `write_gate.py:267` |
| X4 | **kontrakt podąża za kodem, nie za planem.** `public_api` pomija stałe modułu → `config.py` (w planie same stałe) poza kontraktem; „nowe symbole publiczne wchodzą do kontraktu swobodnie”; każde `SKELETON_FIX*` robi nową migawkę wszystkich plików | 02: `CONTRACT_ESTABLISHED` ×4 z listą 6 plików bez `src/config.py`; T3 (zadanie dopisane przez leczenie planu: „Define the hyperparameters … in config.py”) przepisało config na `get_channels()` itd. **przed** zaplanowanym T5; od tego momentu kontrakt ma gettery, a importerzy stałe → 58 porażek `contract`. Śmieci z X3 (`experiment.py: fit, predict`, `_iforest.py` w katalogu głównym, `validation.py` z kopią `ZScoreBaseline`) są w `interface_contract.json` jako chronione API, a `done_when` każe modelowi zachować sygnatury z `exports` | `contract_gate._enforce_interface_contract:65-73, 115-120`, `contract_check.public_api` |
| X5 | **naprawa jest lokalna dla pliku i bez pamięci.** Błąd importu przypisywany importerowi, nigdy plikowi definicji; ładunek naprawy nie ma pola z poprzednimi próbami; przebudowy Q1–Q4 odtwarzają te same zadania na tych samych plikach | 02: `experiment.py` naprawiany w każdej generacji tym samym `ImportError`; `_iforest.py` (n17) i `src/methods/_iforest.py` (n18) naprawiane na zmianę; `Q4_FIX_config_8_FIX1/2` → `_iforest.py`. 01: ostatnie ~25 min (Q2–Q4) tylko `tests/test_ql_agent.py` | `repair._repair_task`, `routing._repair_target`, `recovery._tasks_from_audit` |
| X6 | **ustalenia o wskaźnikach w pracy trafiają do kodera** | `Fix the file src/config.py according to the verification finding: Symbol 'CONFIG' not found` — to błąd `\ref_ast` w `thesis.md`, a celem naprawy jest plik wskazany w odnośniku | `routing._repair_target` (ścieżka wyciągana z treści ustalenia) |

Do tego: ewolucja (W4) dopisuje do promptów reguły „sprawdzaj, czy symbol istnieje”, „przypisuj zmienne przed użyciem” — leczenie wad X3/X4 regułami dla modelu. `HARNESS_BUG_REPORTED` ×19 w 02 dotyczy głównie `sklearn` spoza środowiska — to błąd modelu (D1). Pisarz w 01 napisał we wnioskach „wyniki eksperymentu nie potwierdziły założenia tezy” przy pustym `available_csv_rows`.

## §VII.3. Dlaczego naprawiamy skutki: błąd u podstaw

X1–X6 mają wspólne źródło: **w systemie nigdzie nie jest zapisana intencja — co ma istnieć, kto to produkuje i kto z tego korzysta.** Każda „prawda” harnessu jest wyprowadzana z bieżącego stanu plików:

- krawędzie hipergrafu — `sync_hypergraph_matrix` przy każdej synchronizacji kasuje krawędzie dynamiczne i wyprowadza je od nowa z importów i `\ref` w bieżącym kodzie;
- kontrakt — migawka plików po szkielecie, rozszerzana o każdy nowy symbol;
- `exports` — sygnatury bieżącego kodu;
- zakres weryfikacji — z bieżących krawędzi;
- cel naprawy — plik, w którym wyszedł błąd.

Skutek: **każde uszkodzenie natychmiast staje się prawdą.** Doklejone `fit`/`predict` stają się krawędzią, eksportem i chronionym kontraktem, bo nie ma z czym ich porównać. Bez punktu odniesienia nie da się wykryć, że coś „jest źle od początku”, więc każda poprawka (U1–U10, N2–N7, S1–S8, a teraz X1–X6) łata objaw tam, gdzie wyszedł.

## §VII.4. Pierwotne założenie H=(V,E,Φ) a stan obecny

Założenie pierwotne: hipergraf jest matematycznym szkieletem projektu, który zastępuje domysły agentów deterministyczną topologią.

- **V** — artefakty repozytorium (kod, testy, konfiguracja, wyniki, wykresy, rozdziały).
- **E** — worki spójności; każdy to kontrakt poprawności dla kilku plików naraz: E1 kod i testy (pytest, składnia), E2 kod–dane–wykres (dane pochodzą z bieżącej wersji kodu: mtime + sha256), E3 narracja (tekst cytuje kod i dane wyłącznie wskaźnikami `\ref_ast`/`\ref_csv`).
- **Φ** — deterministyczne wyrocznie przypisane do hiperkrawędzi (i ich przecięć), sprawdzające inwarianty worka.
- Reprezentacja: macierz incydencji H (wiersze V, kolumny E) w `hypergraph_matrix.json`; d(v) = suma wiersza.
- Role: promień rażenia (wektor zmiany × H → które worki odświeżyć), d(v) ≥ 2 → hub → LRM, uziemienie symboliczne liczb w pracy.

| element | stan 2026-11-16 |
|---|---|
| V — pliki | jest |
| E — worki E1/E2/E3 | **zdegenerowane**: krawędzie dynamiczne z importów, wszystkie dwuelementowe (01: 8, 02: 30); „E1…E30” to identyfikatory bez znaczenia worka |
| Φ — wyrocznia worka | **brak**: weryfikacja = ogólny pytest + ruff + L1 na zakresie z krawędzi; żadna krawędź nie ma własnego inwariantu |
| E2 — świeżość danych | częściowo: `ref_compiler.py:252` porównuje mtime CSV z najnowszym `.py`; sha256 brak |
| d(v) ≥ 2 → LRM | **wyłączone 2026-11-14** (`complexity_router.py:16`): przy trzech zgrubnych workach prawie każdy plik kodu miał d ≥ 2 → 83% czasu modelu na LRM |
| uziemienie `\ref_ast`/`\ref_csv` | działa (jedyny filar zachowany w całości) |

### §VII.4a. Implementacja hipergrafu jest zła — do przepisania, nie do łatania (H1–H8)

Nie chodzi tylko o to, że założenie miało luki (§VII.5). Sam kod hipergrafu (`tools/building/hypergraph_sync.py`, `tools/building/import_sync.py`, `tools/planning/blast_radius.py`, `tools/planning/complexity_router.escalate_node_weight`, `state/hypergraph_matrix.json`) nie realizuje założenia H=(V,E,Φ) w żadnym z trzech filarów:

| # | wada | dowód |
|---|---|---|
| H1 | **to graf, nie hipergraf.** Każda krawędź łączy dokładnie dwa pliki; worek spójności spinający kilka plików jednym kontraktem nie istnieje | `sync_hypergraph_matrix` buduje krawędzie z par `dynamic_couplings` (import, `\ref`, „produces”); 01: 8/8 krawędzi dwuelementowych, 02: 30/30 |
| H2 | **krawędzie bez typu i bez znaczenia.** „E1…E30” to numery w kolejności odkrycia; jedyny typ to `produces`; z krawędzi nie wynika, jaki inwariant obowiązuje ani kto jest producentem, a kto konsumentem | `edge_meta`: `{"dynamic": true}` dla wszystkich krawędzi importów |
| H3 | **resztka statycznego E1 dokleja przypadkową krawędź do kontekstu każdego węzła.** `extract_hyperedge_exports` zawsze dodaje „E1” do aktywnych krawędzi, a E1 to dziś pierwsza odkryta para importu — dowolne dwa pliki | `import_sync.py:51-52` (`if "E1" in edges and "E1" not in active_edges`); w 02 E1 = `[n10, n6]` (`data_types.py`, `experiment.py`) |
| H4 | **wyprowadzany od nowa z kodu przy każdej synchronizacji** — lustro bieżących plików, nie model projektu (§VII.3) | `sync_hypergraph_matrix`: krawędzie `dynamic` usuwane i odtwarzane z importów |
| H5 | **brak Φ:** żadna krawędź nie ma przypisanej wyroczni (§VII.4) | weryfikacja: ogólny pytest/ruff/L1 na zakresie wyliczonym z krawędzi |
| H6 | **ta sama informacja zapisana dwa razy**: `edges` (krawędź → węzły) i `matrix` (węzeł → krawędź → 0/1) oraz przechowywane `degree`; każdy moduł czyta inną formę, więc mogą się rozjechać | `matrix` czytają `verification.py:62`, `import_sync.py`, `blast_radius.py`, `complexity_router.py`; `edges` — `hypergraph_sync`, `import_sync` |
| H7 | **martwe pola zaśmiecają stan i ładunek.** `weight` jest eskalowany (`WEIGHT_ESCALATED`: 47 w 01, 110 w 02), ale od 2026-11-14 nic nie podejmuje na jego podstawie decyzji — trafia tylko do ładunku agenta w `blast_radius`; `degree` jest wyłącznie informacyjny (routing tieru po d(v) wyłączony) | `complexity_router.py:16, 47-49`, `blast_radius.py:95` |
| H8 | **węzły tylko dla plików, które już istnieją albo są wspomniane** (`ensure_node` na żądanie): plan nie tworzy z góry wierzchołków jako celu, więc nie ma „wierzchołka w stanie spec”; pliki spoza planu (`_iforest.py` w katalogu głównym, `validation.py`) dostają węzły na równych prawach z planowanymi | 02: n17 `_iforest.py`, n19 `validation.py` w macierzy |

Skutek dla promienia rażenia: to sąsiedzi o jeden skok po parach importów. Nie obejmuje konsumentów, którzy nie importują (testy przed napisaniem, rozdziały), dlatego tester nie widział testowanego modułu (U3) i trzeba było dokleić `exports` całego projektu — kolejna łatka na wadę H1/H8.

**Wniosek:** obecnej implementacji nie da się doprowadzić do D4 poprawkami. Do zachowania jako H_obs nadaje się tylko skanowanie importów i wskaźników (`_declared_paths`, `_literal_refs`, `_mentions`) oraz `module_import_path`. Reszta (model krawędzi, `matrix` obok `edges`, `weight`, `degree` jako pole, wymuszone E1, węzły na żądanie) zostaje zastąpiona przez H planowaną z D4.1 (§VII.8, pozycja A3 w §VII.11).

## §VII.5. Czego brakowało w samym założeniu (L1–L3)

**L1. Wyrocznia sprawdza spójność worka, nie zgodność z zamiarem.** Φ₁ = „pytest przechodzi” mówi tylko, że pliki w worku zgadzają się ze sobą. W 02 config przeszedł na gettery, tester dopisał testy pod gettery — gdyby importerzy też przeszli, E1 byłby zielony przy projekcie rozjechanym z planem. Worek nie miał odniesienia σ (co ma w nim być). Brak σ łataliśmy kontraktem, `exports` i `interfaces`, a każde z nich wyprowadza prawdę z kodu (§VII.3).

**L2. Worki za grube, żeby wskazać winnego.** E1 = cały kod i wszystkie testy. Czerwony E1 nie mówi, który wierzchołek złamał kontrakt → heurystyki przypisania winy (`_pytest_culprits`, `_repair_target`, `failed_file`; X5, X6). Z tego samego powodu d(v) przestał rozróżniać i został wyłączony.

**L3. Worki bez porządku.** E3 ma sens dopiero przy spełnionym E2, a E2 — przy spełnionym E1. Bez porządku pisarz pisze wnioski bez danych, a liniowa kolejka zadań zastąpiła topologię i może zgubić pracę (X1).

## §VII.6. D4 — projekt: hipergraf jako specyfikacja (σ, drobne worki, porządek, H vs H_obs)

D4 kontynuuje serię decyzji projektowych D1–D3 z §VI.7 (nie mylić z D1–D6 długu technicznego `orchestrator.py` w §II.4). Ta sekcja opisuje kierunek; **docelowa, szczegółowa specyfikacja hipergrafu jest w §VII.12 i w razie rozbieżności obowiązuje ona.**

Nadal H=(V,E,Φ). Dochodzą: σ (specyfikacja worka), stany wierzchołków, porządek worków i rozdzielenie macierzy planowanej od obserwowanej.

### D4.1. Elementy

- **V — wierzchołki.** Artefakty jak dotąd: `path`, `kind` (`code` | `test` | `config` | `data` | `figure` | `chapter` | `bib` | `research`), `owner` (rola buildera: koder, tester, pisarz, badacz), **`state`**: `spec → stub → impl → verified` (dla danych i rysunków: `spec → produced → verified`; dla rozdziałów: `spec → drafted → verified`). Rozdział pracy jest osobnym wierzchołkiem (`thesis.md#ch3`), bo jest osobną jednostką pracy i odpowiedzialności; plik `thesis.md` to tylko miejsce składowania.
- **E — hiperkrawędzie, cztery typy:**

  | typ | członkowie | σ (specyfikacja, ustalana w planowaniu) | Φ (wyrocznia) |
  |---|---|---|---|
  | **I — interfejs** (zastępuje E1, drobny) | jeden producent + wszyscy konsumenci jednego interfejsu modułu: moduły importujące, testy, rozdziały cytujące `\ref_ast` | publiczne API producenta: funkcje i metody z parametrami, klasy, **stałe z typem** (np. `CHANNELS: list[str]`) | (a) producent: publiczne API == σ (bez braków i bez nadmiaru); (b) każdy konsument importuje z producenta tylko nazwy z σ; (c) testy producenta zielone |
  | **R — uruchomienie** (E2) | punkt wejścia + `results.csv` + rysunki + moduł wykresów | sygnatura punktu wejścia bez wymaganych argumentów, schemat kolumn CSV, lista rysunków | punkt wejścia uruchamia się bez argumentów; CSV i rysunki istnieją, kolumny == σ; **świeżość**: sha256 kodu na krawędziach I, z których korzysta punkt wejścia, zapisany przy produkcji danych i równy bieżącemu |
  | **N — narracja** (E3) | rozdział + źródła, które cytuje (moduły, CSV, rysunki, bib) | które symbole, kolumny i rysunki rozdział ma cytować (z planu i spisu treści) | kompilator wskaźników: każdy `\ref_*` się rozwiązuje; brak liczb wpisanych z pamięci; cytowane źródła są w stanie `verified` |
  | **S — struktura** (jedna na projekt) | wszystkie wierzchołki | lista plików z planu | H_obs nie ma wierszy spoza H (pliki spoza planu, np. `_iforest.py` w katalogu głównym, `validation.py`) |

- **Porządek:** I ≺ R ≺ N (częściowy; wewnątrz I topologicznie po importach z σ, np. `config` ≺ `data_generator` ≺ `experiment`). Wyrocznia worka uruchamia się dopiero, gdy wszystkie worki, od których zależy, są spełnione. Rozdział wyników nie ma czego cytować, dopóki R nie jest `verified` — to zastępuje dzisiejsze reguły „brak wyników” w `done_when` i U9.
- **Dwie macierze.** **H** (planowana) powstaje raz z planu i jest stała — zmienia ją tylko jawna zmiana specyfikacji (D4.6). **H_obs** (obserwowana) liczy obecny `sync_hypergraph_matrix` z plików i służy wyłącznie do porównania. **Różnica H_obs − H to naruszenia**: import spoza σ, plik spoza planu, symbol spoza σ. Dziś H_obs jest jedyną macierzą i dlatego legalizuje uszkodzenia.
- **d(v)** liczony z H (planowanej, drobnej), nie z importów: `config.py` jest naprawdę hubem (producent kilku I, członek R), a test i rozdział są liśćmi. Ewentualny powrót d(v) do wyboru tieru — dopiero po pomiarze (pytanie O3); do tego czasu zostaje zasada „SML główny, LRM od drugiej porażki”.

### D4.2. Planowanie i walidacja σ (przed pierwszą linią kodu)

Planer (LRM, jedno wywołanie jak dziś) już zwraca `interfaces` (źródło interfejsu modułu). Harness buduje z nich H i σ deterministycznie i sprawdza:

1. każdy stub z `interfaces` się parsuje **i importuje** w piaskownicy (w kolejności topologicznej, z `NotImplementedError` w ciałach) — łapie `List` bez importu, `field()` poza dataclass, cykle importów;
2. każda nazwa importowana przez konsumenta z modułu projektu jest w σ producenta (stałe też);
3. punkt wejścia istnieje, jest dokładnie jeden i nie ma wymaganych argumentów;
4. każdy wierzchołek `code` ma zadanie implementacji, każdy rozdział ma zadanie pisarza, a R ma producenta (punkt wejścia) — **zadania wynikają z H, nie odwrotnie** (D4.4);
5. pakiety zewnętrzne w σ są na liście `available_packages` (D1/D2);
6. nie ma dwóch modułów o tej samej roli (np. `config.py` i `src/config.py`).

Błąd → feedback do planera z listą naruszeń (dziś jedno ponowienie; do ustalenia: O1). Po walidacji szkielet = stuby z σ (jak dziś `SKELETON_FROM_PLAN`), zapisane bez LLM. Nie jest to zadanie, które może się nie udać, bo σ jest już sprawdzona — **znika zadanie `SKELETON` i jego naprawy, a z nimi X1 i X2.**

### D4.3. Zapis i weryfikacja wobec σ

- **Bramka zapisu** sprawdza zmianę wobec σ, nie wobec migawki: symbol publiczny spoza σ, usunięcie symbolu z σ, zmiana sygnatury, plik spoza H → odrzucenie z natychmiastowym ponowieniem u autora (jak dziś `MaterializationError`). Stałe są częścią σ. `interface_contract.json` przestaje istnieć jako osobny stan — kontraktem jest σ.
- **Weryfikacja zadania** = wyrocznie worków, do których należy zmieniony wierzchołek (promień rażenia z H, jak w pierwotnym założeniu), w porządku I ≺ R ≺ N, bez worków jeszcze niewymagalnych (np. R przed implementacją punktu wejścia).
- **Przypisanie winy jest mechaniczne:** wyrocznia worka I porównuje każdego członka z σ i winny jest ten, kto od niej odbiega (producent bez stałej z σ → producent; konsument importuje nazwę spoza σ → konsument; test wywołuje sygnaturę spoza σ → tester). Gdy wszyscy są zgodni z σ, a testy czerwone → producent (implementacja), z nazwą testu. Znikają heurystyki `_pytest_culprits` / `_repair_target` dla błędów kontraktowych; zostają tylko dla błędów czysto wykonawczych w obrębie jednego pliku. Ustalenie o wskaźniku w rozdziale należy do worka N → do pisarza (X6).

### D4.4. Harmonogram ze stanu H zamiast kolejki

- Następna praca = pierwszy (w porządku worków i topologii σ) wierzchołek w stanie < `verified`, którego wszystkie worki-zależności są spełnione. Rodzaj pracy wynika ze stanu: `stub` → implementacja; naruszenie Φ → naprawa u winnego z D4.3; rozdział `spec` przy spełnionych źródłach → pisanie.
- **Nie ma kolejki do zgubienia ani blokady po pliku:** zablokowany jest wierzchołek, którego zależności są czerwone, i odblokowuje się sam, gdy się zazielenią. Punkt wejścia w stanie `stub` przy zielonych I jest z definicji następną pracą (X1).
- Budżet: limit prób **na wierzchołek** (dziś 2 szybkie + 1 cykl na zadanie) i limit całkowity przebiegu. „Przebudowy kolejki” (`recovery._rebuild_queue`, 4 generacje) znikają.
- Każda zmiana stanu wierzchołka i każde naruszenie trafia do `harness_process.log` (dziś BLOCKED jest tylko w `print`).

### D4.5. Ładunek agenta z H (przy okazji U7)

Agent dostaje: σ własnego wierzchołka, σ producentów, z których korzysta (gotowe linie importu — D2), treść pliku, naruszenia Φ z poprzednich prób **na tym wierzchołku** (historia prób, X5) oraz `done_when` = wyrocznie jego worków w języku zadania. Nie dostaje `exports` całego projektu ani bieżących sygnatur jako „prawdy”. Pisarz dostaje σ worka N rozdziału (co cytować) i grounding tylko ze źródeł `verified`.

### D4.6. Zmiana specyfikacji

σ nie jest nienaruszalna, ale zmienia się tylko jawnie: odpowiedź z `contract_change: {reason}` (jak dziś) albo propozycja planera naprawczego. Zmiana σ to operacja na H: unieważnia `verified` u wszystkich członków worka (promień rażenia) i jest logowana (`SPEC_CHANGED`). Poza tym każda rozbieżność z σ jest błędem pliku, a nie nowym kontraktem.

### D4.7. Poza D4, ale konieczne razem z nim (X3)

`ast_editor` niszczy pliki niezależnie od σ — to wada narzędzia, nie modelu danych:
- nieznany symbol najwyższego poziomu → błąd `TARGET_NOT_FOUND` z listą istniejących symboli (zamiast dopisania), chyba że symbol jest w σ i jeszcze go nie ma (dodanie zgodne ze specyfikacją);
- duplikat definicji w pliku → błąd z prośbą o cały plik (zamiast podmiany pierwszej);
- import z modułu, który plik już importuje → **zastępuje** stary `ImportFrom` tego modułu (jedyny sposób usunięcia nazwy przez `ast_edits`);
- fragment z kilkoma definicjami → każda definicja jako osobna edycja albo błąd, nie ciche pominięcie;
- symbol = nazwa modułu → dozwolony tylko wtedy, gdy kod jest kompletnym modułem (zawiera wszystkie symbole σ); inaczej błąd.

Bramka σ z D4.3 i tak złapie skutki (symbol spoza σ, brak symbolu z σ), ale narzędzie nie powinno ich produkować.

### D4.8. Zgodność z zasadami D1–D3 i dwoma tierami

- D1 (stałe środowisko), D2 (jedno źródło prawdy o importach — teraz σ) i D3 (kto diagnozuje, nie edytuje: wyrocznie tylko zgłaszają, edytuje winny z D4.3) zostają bez zmian, a D4 je wzmacnia.
- Dwa tiery zostają: planowanie i walidacja σ to LRM + deterministyka, całą implementację robi SML. Drobne worki zmniejszają kontekst SML (σ sąsiadów zamiast `exports` projektu).
- Ewolucja (W4) zostaje w trakcie przebiegu, ale naruszenia, których przyczyną jest narzędzie lub σ (np. `ast_editor`, błędna σ), nie są wzorcem zachowania modelu i nie generują reguł. To osobna kategoria `harness`/`spec`.

## §VII.7. Jak D4 pokrywa porażki 01 i 02

| porażka | element D4 |
|---|---|
| zablokowany punkt wejścia i zablokowane rozdziały (X1) | D4.4 — brak kolejki i blokady po pliku; brak zadania `SKELETON` (D4.2) |
| `SEEDS = field(...)`, `List` bez importu, `run_experiments(config)` (X2) | D4.2 p. 1 i 3 — błąd planu w pierwszej minucie, zgłoszony planerowi |
| config: stałe vs gettery (X4) | σ worka I ze stałymi; bramka D4.3 odrzuca przepisanie configu na gettery |
| zadanie „config” dopisane przez leczenie planu przed zaplanowanym T5 | D4.2 p. 4 — zadania wynikają z H, leczenie planu nie dopisuje ról |
| doklejone `fit`/`predict`, `_iforest.py` ×2, `validation.py` (X3/X4) | H stała, worek S; symbol lub plik spoza σ = odrzucenie |
| naprawy importera zamiast configu, brak pamięci prób (X5) | D4.3 przypisanie winy wobec σ; D4.5 historia prób na wierzchołku |
| ustalenia o wskaźnikach kierowane do kodera (X6) | ustalenie należy do worka N → pisarz |
| wnioski bez danych (01) | porządek R ≺ N |
| martwy kod przez duplikaty, nieusuwalne importy (X3) | D4.7 |

## §VII.8. Mechanizmy do usunięcia lub zastąpienia po D4

| mechanizm | plik | zastępuje go |
|---|---|---|
| obecny model hipergrafu (§VII.4a): krawędzie-pary z importów, `matrix` obok `edges`, `weight` i `escalate_node_weight`, `degree` jako pole, wymuszone „E1” w `extract_hyperedge_exports`, węzły na żądanie (`ensure_node`) | `hypergraph_sync.py`, `import_sync.py`, `blast_radius.py`, `complexity_router.py` | H planowana (D4.1) jako jedno źródło; ze starego kodu zostaje tylko skanowanie importów i wskaźników jako H_obs |
| `interface_contract.json`, `CONTRACT_ESTABLISHED`, migawki po `SKELETON_FIX*`, „nowe symbole wchodzą swobodnie” | `contract_gate.py`, `contract_check.public_api` (w roli kontraktu) | σ + bramka D4.3 |
| zadanie `SKELETON` i jego naprawy, `_skeleton_first`, `_skeleton_stubbed` | `plan_healing.py`, `building.py` | stuby z σ po walidacji D4.2 |
| dopisywanie zadań ról (`role_tasks`), `_insert_missing_chapters`, `_entrypoint_after_modules`, przesuwanie testów za kod | `plan_healing.py` | zadania wynikają z H (D4.2 p. 4), kolejność z porządku worków i topologii σ |
| blokada „reszty zadań na pliku”, przebudowy kolejki (4 generacje), `_tasks_from_audit` | `orchestrator.py`, `recovery.py` | harmonogram D4.4 |
| przypisanie winy dla błędów kontraktowych: `_pytest_culprits`, `_repair_target`, `failed_file` z treści ustaleń | `failure_attribution.py`, `routing.py` | D4.3 |
| `exports` całego projektu w ładunku (U3), reguły „brak wyników” w `done_when`, U9 | `building.py`, `recovery.py` | D4.5, porządek R ≺ N |
| krawędzie dynamiczne jako źródło zakresu weryfikacji | `hypergraph_sync.py`, `verification._task_scope` | H planowana; `sync` liczy tylko H_obs do porównania |

Szacunek do sprawdzenia przy wdrożeniu: kodu ubędzie więcej, niż przybędzie. Nowe elementy to walidacja σ, bramka σ, wyrocznie czterech typów worków i harmonogram.

## §VII.9. Etapy wdrożenia i pytania otwarte

Etapy (każdy kończy się `pytest` + `ruff` i testem regresji odtworzonym z logów 01/02 z 2026-11-16). **Obowiązująca kolejność z priorytetami i nakładem: §VII.11.**

1. **σ i walidacja planu** (D4.1 bez stanów, D4.2): H planowana z `interfaces` w `state/`, sprawdzenia 1–6, feedback do planera. Kryterium: plany 01 i 02 z 2026-11-16 odrzucone z konkretnymi naruszeniami (`field()`, `List`, `run_experiments(config)`); poprawiony plan przechodzi; stuby importują się bez błędu.
2. **`ast_editor` (D4.7).** Kryterium: odtworzone edycje z 02 (`__init__`/`fit`/`predict` na `experiment.py`, `src.experiment` z samymi importami, dwa importy z `src.config`) dają błąd albo poprawny wynik, nigdy dopisanie ani nadpisanie.
3. **Bramka i wyrocznie wobec σ (D4.3, D4.6)**, usunięcie `interface_contract.json`. Kryterium: przepisanie configu na gettery odrzucone; winny błędu importu = strona odbiegająca od σ.
4. **Harmonogram ze stanu H (D4.4, D4.5)**, usunięcie kolejki, blokady po pliku i przebudów. Kryterium: przy czerwonym szkielecie praca na punkcie wejścia nie może zostać pominięta; każda zmiana stanu jest w logu.
5. **Pomiar na żywo 01–03**, potem decyzja O3.

Pytania otwarte (do rozmowy przed wdrożeniem):
- **O1.** Ile prób planera przy błędach σ i co po ich wyczerpaniu: przerwanie z listą naruszeń czy deterministyczna naprawa σ przez harness tam, gdzie się da (np. brakujące `from typing import List`)? Uwaga: drugi wariant łamie ducha D2/D3 („harness nie dopisuje importów”).
- **O2.** Granulacja worka I: jeden worek na moduł-producenta (wszystkie jego symbole) czy na symbol? Propozycja: na moduł — mniej worków, a winę i tak przypisuje się po symbolu.
- **O3.** Czy d(v) z drobnego H wraca do wyboru tieru (np. hub przy pierwszej próbie → LRM), czy zostaje „SML główny, LRM od drugiej porażki”? Do rozstrzygnięcia pomiarem po etapie 4.
- **O4.** Testy jako członkowie worka I producenta (jak wyżej) czy osobny worek T na moduł? Od tego zależy, kto jest winny czerwonego testu przy zgodnych σ.
- **O5.** Rozdział jako wierzchołek (`thesis.md#chN`) wymaga bramki zapisu pisarza działającej na sekcjach. „Zastąp sekcję” już istnieje — sprawdzić, czy wystarcza.
- **O6.** Format σ: źródło stubów (jak dziś `interfaces`) parsowane do struktury czy struktura zwracana wprost przez planera? Propozycja: źródło (model lepiej pisze kod niż schematy JSON), strukturę liczy harness.

## §VII.10. Dalsze przyczyny u podstaw, niezależne od D4 (T1–T3)

Sprawdzone przy okazji i **w porządku**: prompty agentów w repo nie dryfują między przebiegami (brak reguł „When…” w `adk/agents`); ewolucja nie przechodzi z 01 do 02 (każde zadanie startuje z czystej piaskownicy, `runner._prepare_evolved_adk_sandbox(reset=True)`); kontekst mieści się w `num_ctx` (§VII.1).

### T1. Brak specyfikacji zachowania — specyfikacją są testy pisane przez mały model

D4 ustala sygnatury (σ), ale nie mówi, **co kod ma robić**. Tę lukę wypełnia tester (SML) i to on de facto definiuje prawdę: wymyśla atrybuty wewnętrzne i oczekiwane wartości, a gdy test jest czerwony, naprawa często trafia do kodera, który nagina kod pod wymyślony test.

| zadanie | co test sprawdza | dokąd poszła naprawa |
|---|---|---|
| T8 (01) | `agent.Q == {}` — `Q` nie istnieje w żadnym interfejsie | tester |
| T10 (02) | `hasattr(model, 'mean_')` — atrybut wymyślony | `T10_FIX1` → **koder** (dopisać `mean_` pod test) |
| T7 (01) | `len(moves_final) == 6` — liczba policzona przez model (kod zwraca 8) | `T7_FIX1` → **koder** |
| T11 (02) | `np` bez importu | tester |
| T9 (02) | `ImportError` przy zbieraniu testu (zła ścieżka importu) | `T9_FIX1` → **koder** |

Liczby: **5 z 5 pierwszych podejść testera** (01: T7, T8; 02: T9, T10, T11) nie przeszło weryfikacji; w 5 z 15 (01) i 7 z 14 (02) rodzin napraw wina przeskakuje między koderem a testerem. Nie ma wyroczni, która rozstrzyga, czy rację ma test, czy kod — L1 z §VII.5 na poziomie zachowania.

**Kierunek (rozszerzenie σ w D4):**
- **σ zachowania:** planer (LRM, w tym samym jednym wywołaniu) podaje dla funkcji i metod publicznych 1–3 przykłady lub własności (np. „pusta plansza, 3 ruchy → `get_legal_moves()` zwraca 6 pól”, „`fit` na stałym sygnale → `predict` nie zgłasza anomalii”). Źródłem może być docstring stubu w formie doctestu (O6: model lepiej pisze kod niż schematy).
- **Test tylko przez σ:** sprawdzenie statyczne w bramce zapisu testu — test używa wyłącznie publicznego API z σ (bez atrybutów spoza σ, bez `_prywatnych`), importy z pola `import` (D2).
- **Walidacja testu na stubach (deterministyczna, przed implementacją):** każdy nowy test uruchamiany na stubach z σ musi paść **wyłącznie** z `NotImplementedError`. Każdy inny wynik (`NameError`, `ImportError`, błąd kolekcji, `TypeError` sygnatury, test zielony na stubie) = błąd testu → natychmiastowe ponowienie u testera. Łapie T9, T11 i błędny kształt wywołań, zanim powstanie implementacja.
- **Rozstrzyganie winy:** test przeszedł walidację na stubach i jest zgodny z σ zachowania → czerwony test po implementacji jest winą producenta. Test sprawdzający coś spoza σ nie przejdzie bramki, więc nie może stać się specyfikacją.

### T2. Harness jest maszyną do napraw, nie do budowania

| | 01 | 02 |
|---|---|---|
| pierwsze podejścia do zadań | 13 budowań, **3,8 min LLM (8%)** | 13 budowań, **2,9 min (5%)** |
| budowania naprawcze | 95, 27,6 min (56%) | 140, 47,4 min (75%) |
| diagnoza (planer naprawczy, krytycy, audytorzy, ewolucja) | 14,9 min (30%) | 10,9 min (17%) |
| planowanie i badania | 3,3 min (7%) | 1,8 min (3%) |

Pierwsze podejście to jeden strzał SML bez informacji zwrotnej poza błędem składni (natychmiastowe ponowienie przy `MaterializationError`). Każdy błąd merytoryczny idzie drogą ścieżką: pełna weryfikacja → diagnoza LLM (planer naprawczy, LRM ~30 s) → zadanie naprawcze z prozą diagnozy. Proza diagnozy bywa błędna i błędy dwóch modeli się składają: 01 `SKELETON_FIX_2` — „zachowaj `def run_experiments(config)` i `raise NotImplementedError`”; 02 `SKELETON_FIX_1` — „zdefiniuj listę seedów lokalnie w funkcji”.

**Kierunek:** dźwignią jest pierwsze podejście z własną wyrocznią, nie kolejne warstwy napraw:
- autor dostaje σ, σ zachowania i testy już zwalidowane na stubach (T1);
- **lokalna pętla u autora:** po zapisie harness uruchamia wyrocznie worka tego wierzchołka i wynik wraca do tego samego autora w tym samym zadaniu (jak dziś ponowienie przy `MaterializationError`, ale dla wyników testów i naruszeń σ), z limitem prób;
- planer naprawczy tylko wtedy, gdy wyrocznia nie wskazuje jednoznacznie winnego albo autor wyczerpał lokalne próby; jego wyjście to wskazanie winnego wierzchołka i naruszenia σ, nie gotowy przepis na kod.

To decyzja projektowa do rozmowy (pytanie O7), nie gotowa poprawka. Mierzyć: udział czasu LLM na pierwsze podejścia i odsetek wierzchołków `verified` po pierwszym zadaniu.

### T3. Logi nie zapisują wyników — nie da się zmierzyć postępu

`harness_process.log` w 01: 86 wpisów `[VERIFICATION]` (start i zakres), **0 wpisów z werdyktem** — brak PASS/FAIL, DONE, FAILED, BLOCKED (`ZATWIERDZONE`, `NIENAPRAWIONE`, `Wstrzymano` istnieją tylko w `print` w `orchestrator._execute_task`). Każda analiza przebiegu (również ta) odtwarza wyniki pośrednio („po zadaniu nie było `_FIX`, więc przeszło”). Dlatego X1 był niewidoczny przez kilka przebiegów. `analyze_run.py`: sekcja „FINDINGS THAT TRIGGERED REPAIRS” jest pusta mimo setek zadań `*_FIX*`, bo nie ma czego czytać.

Harness jest przedmiotem pracy: bez werdyktów w logu nie da się wykazać, że zmiana coś poprawiła.

**Kierunek:** strukturalny dziennik zdarzeń `logs/events.jsonl` (jedno zdarzenie = jedna linia JSON): start i wynik zadania lub wierzchołka (`DONE`/`FAILED`/`BLOCKED` z `blocked_by`), werdykt weryfikacji (status, kategoria, winny plik i agent, pierwsze ustalenie), odrzucenie odpowiedzi w bramce, zmiana kontraktu lub σ, przebudowa kolejki, metryki z §VII.11 (czas LLM na pierwsze podejścia vs naprawy). `analyze_run.py` czyta `events.jsonl` jako źródło główne, a `harness_process.log` tylko dla szczegółów.

### Drobne (nie u podstaw)

- **Kod SML nie parsuje się w ~17% odpowiedzi** (02: 35/210; 01: 7/90; LRM: 1/96). Przyczyny: podwójnie escapowane cudzysłowy (`\"\"\"` — kod w stringu JSON przy `format: json`), wcięcia metod, niedomknięte docstringi. Bramka zapisu łapie to przed zapisem (natychmiastowe ponowienie) — koszt czasu, nie uszkodzenie.
- **Dyrektywy pisarza w ładunku kodera i testera** (`DOCUMENT FORMAT`, TikZ/Mermaid, `\ref_ast` w `grounded_hypergraph_state`): 3/158 odpowiedzi w 02 miało `\ref_csv{…}` w kodzie Pythona. To otwarte U7; rozwiązuje D4.5.
- **Benchmark 03** przestał pisać do logów ok. 17:54 UTC (stan sprawdzony o 20:00 UTC) — prawdopodobnie zawieszone wywołanie; do sprawdzenia, czy działa limit zegarowy `HARNESS_LLM_WALL_CLOCK_LIMIT_S`.

## §VII.11. Lista poprawek z całego Audytu VI: priorytety i nakład

Obowiązująca kolejność (zastępuje listę etapów z §VII.9; pytania O1–O7 trzeba rozstrzygnąć przed pozycją, która od nich zależy).

Nakład (szacunek, do weryfikacji): **S** — do pół dnia, **M** — 1–2 dni, **L** — 3–5 dni; wliczone testy regresji odtworzone z logów 01/02 z 2026-11-16, `pytest` i `ruff`.

Priorytety: **P0** — warunek pomiaru, przed wszystkim; **P1** — usuwa przyczynę, która sama zatrzymuje przebieg; **P2** — fundament D4 (największy wpływ na zbieżność); **P3** — po pomiarze.

| # | co | źródło | prio | nakład | zależy od | kryterium „zrobione” |
|---|---|---|---|---|---|---|
| A0 | diagnoza zawieszenia 03 (czy limit zegarowy LLM działa, gdzie wisi) | §VII.10 drobne | P0 | S | — | przyczyna wskazana w logu; zawieszenie kończy się zdarzeniem i przebieg idzie dalej |
| A1 | **dziennik zdarzeń `events.jsonl`** + `analyze_run.py` na nim (werdykty, DONE/FAILED/BLOCKED, winny, metryki czasu: pierwsze podejścia / naprawy / diagnoza) | T3 | P0 | M | — | z samego `events.jsonl` da się odtworzyć tabele §VII.1 i §VII.10 T2 dla nowego przebiegu; BLOCKED widoczne z `blocked_by` |
| A2 | **`ast_editor` bez cichych uszkodzeń**: nieznany symbol → błąd z listą symboli; duplikat → błąd; import z tego samego modułu zastępuje stary; wiele definicji → osobne edycje albo błąd; symbol = moduł tylko dla pełnego modułu | X3, D4.7 | P1 | S–M | — | odtworzone edycje z 02 (`__init__`/`fit`/`predict` na `experiment.py`, `src.experiment` z samymi importami, dwa importy z `src.config`) nigdy nie dopisują ani nie nadpisują |
| A3 | **hipergraf jako specyfikacja (§VII.12)**: σ z planu + walidacja planu (D4.1 bez stanów, D4.2 reguły 1–6); **przepisanie modelu hipergrafu** (§VII.4a: worki zamiast par, typy krawędzi, jedna reprezentacja, bez `weight`/wymuszonego E1; obecne skanowanie zostaje jako H_obs): H planowana w `state/`, stuby importowalne, każdy konsumowany symbol ma producenta, punkt wejścia bez wymaganych argumentów, zadania wynikają z H (koniec dopisywania ról), feedback do planera | X2, X1 (źródło), L1 | P1 | **L** (rozbicie: §VII.12.16) | O1, O6 | plany 01 i 02 z 2026-11-16 odrzucone z naruszeniami `field()`, `List`, `run_experiments(config)`; poprawiony plan przechodzi; szkielet z σ nie może nie przejść weryfikacji, więc zadanie `SKELETON` znika |
| A4 | **σ zachowania + test tylko przez σ + walidacja testu na stubach** | T1 | P2 | M | A3, O4 | testy T9/T11 z 02 odrzucone przed implementacją; test z `mean_`/`Q` odrzucony w bramce; czerwony test zgodny z σ po implementacji ma winnego = producent |
| A5 | **bramka zapisu i wyrocznie wobec σ** (D4.3, D4.6): stałe w σ, symbol lub plik spoza σ odrzucony, przypisanie winy wobec σ, ustalenia o wskaźnikach → pisarz, `SPEC_CHANGED`; usunięcie `interface_contract.json` i migawek kontraktu | X4, X5, X6, L1, L2 | P2 | L | A3, O2 | przepisanie configu na gettery odrzucone; winny błędu importu = strona odbiegająca od σ; X6 nie występuje |
| A6 | **wyrocznia R**: punkt wejścia bez argumentów, kolumny CSV == σ, świeżość sha256 kodu z krawędzi I | §VII.4 (E2), D4.1 | P2 | S | A3 | zmiana kodu po wyprodukowaniu CSV unieważnia R; rozdział wyników nie cytuje nieświeżych danych |
| A7 | **harmonogram ze stanu H** (D4.4): stany wierzchołków, porządek I ≺ R ≺ N, limit prób na wierzchołek; usunięcie kolejki, blokady po pliku, przebudów, `_tasks_from_audit` | X1, L3 | P2 | L | A1, A3, A5 | przy czerwonym rozdziale 1 pozostałe rozdziały i punkt wejścia dalej są wykonywane, gdy ich zależności są zielone; żadna praca nie znika bez zdarzenia w `events.jsonl` |
| A8 | **ładunek agenta z H** (D4.5): σ własna i sąsiadów, historia prób na wierzchołku, `done_when` z wyroczni; pisarz tylko ze źródeł `verified` (zamyka U7) | X5, U7, §VII.10 drobne | P2 | M | A5, A7 | brak `exports` całego projektu i dyrektyw pisarza w ładunku kodera; naprawa widzi poprzednie próby |
| A9 | **lokalna pętla u autora** (wyrocznie worka wracają do autora w tym samym zadaniu); planer naprawczy tylko przy niejednoznacznym winnym, wyjście = winny + naruszenie σ | T2 | P3 | M | A4, A5, O7 | pomiar: udział czasu LLM na pierwsze podejścia rośnie z 5–8%; odsetek wierzchołków `verified` po pierwszym zadaniu |
| A10 | ewolucja (W4) nie tworzy reguł z naruszeń kategorii `harness`/`spec` | D4.8 | P3 | S | A5 | błędy narzędzia i σ nie dają `AGENT_MUTATED` |
| A11 | decyzja o d(v) w wyborze tieru | O3 | P3 | S | A7, pomiar | decyzja zapisana w audycie na podstawie danych |

**Punkty pomiaru na żywo (01–03):**
1. po A0–A3: oczekiwane — plan odrzucany lub poprawiany w pierwszych minutach, brak zadań `SKELETON_FIX*`, brak dopisanych i zdublowanych symboli; `events.jsonl` daje pełne tabele;
2. po A4–A8: oczekiwane — zbieżność bez przebudów kolejki, `results.csv` powstaje, rozdziały cytują tylko dane `verified`;
3. po A9: porównanie udziału czasu na pierwsze podejścia i liczby budowań na wierzchołek.

**Do usunięcia po drodze** (szczegóły w §VII.8): przy A3 — `SKELETON`, `_skeleton_first`, `_skeleton_stubbed`, dopisywanie zadań ról; przy A5 — `interface_contract.json`, `contract_gate` w obecnej postaci, heurystyki winy dla błędów kontraktowych; przy A7 — kolejka, blokada po pliku, `recovery._rebuild_queue`, `_tasks_from_audit`; przy A8 — `exports` całego projektu, reguły „brak wyników” w `done_when`.

**Łączny nakład (szacunek):** P0 ≈ 1–2 dni, P1 ≈ 5–7 dni (A3 = przepisanie hipergrafu, §VII.12.16), P2 ≈ 9–14 dni, P3 ≈ 2–3 dni.

**Pytania przed wdrożeniem:** O1–O6 z §VII.9 oraz:
- **O7.** Lokalna pętla u autora (A9): ile prób w zadaniu, zanim przejmie planer naprawczy, i czy planer naprawczy w ogóle zostaje (jego rolę może przejąć wyrocznia, która wskazuje winnego wobec σ)?

## §VII.12. Specyfikacja hipergrafu — rdzeń harnessu

Decyzja użytkownika (2026-11-16): **hipergraf jest najważniejszą częścią harnessu i ma być rozpisany jako pierwszy.** Ta sekcja jest specyfikacją docelową. D4 (§VII.6) opisuje kierunek, §VII.4a — dlaczego obecny kod jest do przepisania, a tutaj jest to, co trzeba zbudować. W razie sprzeczności z §VII.6 obowiązuje ta sekcja.

### §VII.12.1. Rola w systemie

Hipergraf jest **jedynym źródłem prawdy o tym, co ma powstać**. Każda część harnessu tylko go czyta albo zgłasza do niego zdarzenia, a żadna nie ma własnej, równoległej prawdy:

| część harnessu | dziś czyta | po zmianie czyta z H |
|---|---|---|
| planowanie | odpowiedź planera + leczenie planu | H budowany z planu (§VII.12.6), walidacja niezmienników (§VII.12.10) |
| bramka zapisu | migawkę kontraktu (`interface_contract.json`) | σ krawędzi, do których należy wierzchołek |
| weryfikacja | ogólny pytest + zakres z krawędzi-par | wyrocznie Φ krawędzi z promienia rażenia |
| przypisanie winy | heurystyki z treści błędu (`_pytest_culprits`, `_repair_target`) | werdykt wyroczni ze wskazanym winnym |
| harmonogram | liniową kolejkę zadań + przebudowy | stany wierzchołków i porządek krawędzi |
| ładunek agenta | `exports` całego projektu, grounding dla wszystkich | σ wierzchołka i jego producentów, historia prób na wierzchołku |
| pisarz | `available_*` z bieżących plików | źródła krawędzi N w stanie `verified` |
| ewolucja (W4) | kategorie porażek | tylko porażki z winnym = agent (nie `spec` / `harness`) |
| logi | `print` + `harness_process.log` | każde zdarzenie H w `events.jsonl` (A1) |

### §VII.12.2. Model formalny

**H = (V, E, ρ, σ, Φ, ≺, s)**:

- **V** — wierzchołki: planowane artefakty projektu (§VII.12.3).
- **E** — hiperkrawędzie: worki spójności, każda typu I, R, N albo S (§VII.12.4).
- **ρ: V × E → {P, C, T, O, X, ∅}** — **rola** wierzchołka w krawędzi. To jest macierz incydencji z pierwotnego założenia, ale zamiast 0/1 ma rolę: P — producent, C — konsument, T — test, O — wynik (dane, rysunek), X — cytujący (rozdział); ∅ = nie należy. Pierwotne „1” to ρ ≠ ∅.
- **σ: E → specyfikacja** — co ma być w worku (§VII.12.5).
- **Φ: E → wyrocznia** — deterministyczna funkcja: (H, pliki) → werdykt z winnym (§VII.12.7).
- **≺** — częściowy porządek na E: e₁ ≺ e₂, gdy wyrocznia e₂ ma sens dopiero przy spełnionej e₁ (§VII.12.4).
- **s: V → stan** — stan wierzchołka (§VII.12.8).

Wartości pochodne (liczone, nigdy przechowywane):

- **d(v)** = |{e : ρ(v,e) ≠ ∅, typ(e) ≠ S}| — stopień, jak w założeniu, ale z worków planowanych, a nie z importów.
- **E(v)** = {e : ρ(v,e) ≠ ∅} — krawędzie wierzchołka.
- **promień rażenia B(v)** = E(v) ∪ {e' : e ≺* e' dla pewnego e ∈ E(v)} — krawędzie wierzchołka i wszystkie po nich w porządku. To, co trzeba ponownie ocenić po zmianie v. Mnożenie „wektor zmiany × H” z założenia to dokładnie E(v); domknięcie po ≺ dodaje to, czego założenie nie miało (L3).

### §VII.12.3. Wierzchołki

Identyfikator = ścieżka względem workspace (czytelny w logach, bez `n1…n19`); rozdział = `thesis.md#ch<N>`.

| pole | znaczenie |
|---|---|
| `id` | ścieżka lub `thesis.md#chN` |
| `kind` | `code` (moduł), `entry` (moduł punktu wejścia), `test`, `data` (CSV), `figure`, `chapter`, `bib`, `research` (np. `docs/literature_review.md`) |
| `owner` | rola buildera: `coder` (code, entry), `tester` (test), `writer` (chapter, bib), `researcher` (research); `data` i `figure` nie mają właściciela — produkuje je uruchomienie (harness wykonuje punkt wejścia, D3 bez zmian: harness nie edytuje kodu) |
| `state` | §VII.12.8 |
| `attempts` | liczba prób na wierzchołku (budżet, D4.4) |
| `history` | ostatnie werdykty wyroczni dla tego wierzchołka (do ładunku naprawy, X5) |
| `last_writer` | agent i zadanie, jak dziś |

Wierzchołki powstają **wyłącznie** z planu (§VII.12.6). Plik, który pojawi się na dysku bez wierzchołka, jest naruszeniem S (§VII.12.9), a nie nowym węzłem. Koniec z `ensure_node` na żądanie (H8).

### §VII.12.4. Krawędzie: typy, członkowie, porządek

| typ | id | członkowie (rola) | znaczenie | odpowiednik w założeniu |
|---|---|---|---|---|
| **I** — interfejs modułu | `I:<moduł>` | moduł (P), moduły go importujące (C), jego testy (T), rozdziały cytujące jego symbole przez `\ref_ast` (X) | kontrakt API jednego modułu i jego zachowania | E1, rozdrobniony na moduły (L2) |
| **R** — uruchomienie | `R:run` (jedna na projekt) | punkt wejścia (P), moduł wykresów (C), `results.csv` i rysunki (O) | dane pochodzą z bieżącego kodu i mają zadany kształt | E2 |
| **N** — narracja rozdziału | `N:thesis.md#chN` | rozdział (X), moduły / CSV / rysunki / bib / research, które cytuje (C — źródło) | rozdział cytuje tylko wskaźnikami i tylko zweryfikowane źródła | E3, rozdrobniony na rozdziały |
| **S** — struktura | `S` (jedna) | wszystkie wierzchołki | na dysku jest dokładnie to, co w planie | nowe (H8) |

Decyzje granulacji (rozstrzygają O2 i O4, do potwierdzenia): **jedna krawędź I na moduł** (nie na symbol); **testy są członkami (T) krawędzi I modułu, który testują** (nie osobny worek), bo winę i tak przypisuje się po symbolu i po roli.

**Porządek ≺** (wyprowadzany z planu, nie z kodu):
1. `I:a ≺ I:b`, gdy moduł b importuje z modułu a według σ (topologia importów planowanych; cykl = błąd planu);
2. `I:m ≺ R:run` dla każdego modułu m w domknięciu importów punktu wejścia;
3. `R:run ≺ N:ch`, gdy rozdział cytuje CSV lub rysunek; `I:m ≺ N:ch`, gdy cytuje symbol modułu m;
4. S nie jest w porządku — jest sprawdzana przy każdym zapisie.

### §VII.12.5. Specyfikacja σ

σ powstaje z `interfaces` planera (źródło stubów, O6) — harness parsuje je do struktury. Model nie pisze JSON-schematów.

**σ(I:m)** — publiczne API modułu m:
```json
{
  "import": "src.config",
  "symbols": {
    "CHANNELS":        {"kind": "const", "type": "list[str]"},
    "SEEDS":           {"kind": "const", "type": "list[int]"},
    "generate_sample": {"kind": "func", "params": ["channel", "noise_level", "anomaly_rate", "seed"], "returns": "SignalSample"},
    "ZScoreBaseline":  {"kind": "class", "methods": {"__init__": ["self", "threshold"], "fit": ["self", "samples"], "predict": ["self", "sample"]}}
  },
  "uses": {"src.data_types": ["SignalSample", "DetectionResult"]},
  "behaviour": [">>> len(generate_sample('EEG', 0.1, 0.05, 0).labels) > 0\nTrue"]
}
```
- `symbols` — pełna lista: stała, funkcja, klasa z metodami publicznymi i `__init__`. To, czego tu nie ma, nie jest publicznym API modułu. Konwencja: wszystko bez `_` na poziomie modułu jest publiczne, a pomocnicze funkcje muszą zaczynać się od `_` (bramka zapisu to wymusza).
- `uses` — co moduł importuje z innych modułów projektu. Z tego powstają role C i porządek ≺.
- `behaviour` — przykłady lub własności zachowania (T1), w formie doctestu z docstringów stubów. Minimum jeden na funkcję/metodę publiczną z wynikiem; planer (LRM) pisze je w tym samym wywołaniu co interfejsy.

**σ(R:run)**: `{"entry": "src/experiment.py:run_experiment", "columns": ["method", "seed", "noise_level", "precision", "recall", "f1"], "figures": ["figures/comparison_chart.pdf"]}`. Punkt wejścia nie ma wymaganych argumentów (reguła walidacji, nie pole).

**σ(N:ch)**: `{"title": "...", "cites": {"symbols": ["src/methods/robust_ensemble.py:RobustEnsemble"], "columns": ["f1"], "figures": [...], "bib": [...]}}` — z planu i spisu treści (`planned_chapters`). Pisarz może cytować więcej źródeł zweryfikowanych, ale musi zacytować te z σ.

**σ(S)**: lista id wierzchołków (pochodna, nie osobne dane).

### §VII.12.6. Budowa H z planu (`build_from_plan`)

Wejście: odpowiedź planera (`tasks`, `interfaces`, `entrypoint`, `planned_chapters`) + lista dostępnych pakietów. Kroki deterministyczne:

1. wierzchołki `code`/`entry` z kluczy `interfaces`; `entry` z `entrypoint`;
2. σ(I:m) z parsowania źródła stubu (stałe z adnotacjami i przypisaniami, funkcje, klasy) + `behaviour` z doctestów;
3. `uses` z importów modułów projektu w stubach → role C i porządek ≺;
4. wierzchołki `test` — po jednym `tests/test_<m>.py` dla każdego modułu, którego plan dotyczy testami (zadania testera w planie) → rola T w I:m;
5. wierzchołki `chapter` z `planned_chapters`, `bib`, `research` z zadań badaczy; σ(N) z opisu rozdziału w planie i spisu treści;
6. `data`/`figure` z σ(R) (kolumny i rysunki z planu: pola `metrics`, `baseline_comparison`, planowane wizualizacje);
7. walidacja niezmienników (§VII.12.10) — błąd → feedback do planera z listą naruszeń (O1), H nie powstaje;
8. zapis `state/hypergraph.json`, stuby z σ do workspace (stan `stub`), zdarzenie `H_BUILT` w `events.jsonl`.

**Zadania nie są już wejściem do H — wynikają z H** (§VII.12.8). Opisy zadań planera zostają tylko jako tekst dla agenta przy danym wierzchołku (`description` wierzchołka). Leczenie planu (`_normalize_and_heal_task_plan`, dopisywanie ról, `_skeleton_first`, `_entrypoint_after_modules`) znika.

### §VII.12.7. Wyrocznie Φ

Każda wyrocznia zwraca werdykt w jednym formacie:
```json
{"edge": "I:src/config.py", "status": "PASS|FAIL|WAIT",
 "violations": [{"vertex": "src/experiment.py", "kind": "IMPORT_OUTSIDE_SPEC", "detail": "imports N_REPETITIONS; σ: CHANNELS, NOISE_LEVELS, …", "culprit": "src/experiment.py"}]}
```
`WAIT` = krawędź jeszcze nieoceniana (członkowie poniżej wymaganego stanu albo krawędź wcześniejsza w ≺ niespełniona). `WAIT` nie jest porażką i nie zużywa budżetu.

**Φ_I(I:m)**, w kolejności (pierwsze naruszenie danego członka kończy jego ocenę):

| # | sprawdzenie | narzędzie (istniejące) | winny |
|---|---|---|---|
| 1 | producent: publiczne API == σ (brak, nadmiar, sygnatura, stała) | `contract_check.public_api` rozszerzone o stałe | producent |
| 2 | konsumenci: importują z m tylko nazwy z σ, wywołują zgodnie z sygnaturą (statycznie) | `check_import_contract` | konsument |
| 3 | testy: używają tylko API z σ, importy z pola `import` | nowe sprawdzenie AST testu | test |
| 4 | testy na stubach: każdy pada wyłącznie z `NotImplementedError` (raz, przy powstaniu testu, przed implementacją) | `test_runner` na stubach z σ | test |
| 5 | `behaviour` z σ: doctesty na implementacji | `doctest` w izolowanym przebiegu | producent |
| 6 | testy na implementacji | `run_isolated_tests(scope=)` | producent (test przeszedł 3–4, więc jest zgodny ze specyfikacją) |

**Φ_R(R:run)**: (1) punkt wejścia uruchamia się bez argumentów, z limitem czasu → wyjątek: winny = wierzchołek najgłębszej ramki traceback w projekcie (to deterministyczne, bo pliki = wierzchołki); (2) `results.csv` istnieje, kolumny == σ → inaczej winny = `entry`; (3) rysunki z σ istnieją → winny = moduł wykresów; (4) **świeżość**: przy produkcji danych zapisywany jest odcisk sha256 plików z domknięcia importów punktu wejścia; różny od bieżącego → status `STALE` → harness ponownie uruchamia punkt wejścia (bez winnego, bez LLM).

**Φ_N(N:ch)**: (1) źródła z σ(N) mają stan `verified`, inaczej `WAIT`; (2) każdy `\ref_*` się rozwiązuje (`ref_compiler`); (3) rozdział cytuje wszystkie źródła z σ(N); (4) brak liczb wpisanych z pamięci (istniejące reguły audytora symbolicznego, część deterministyczna) → winny = rozdział (pisarz).

**Φ_S(S)**: pliki w workspace (w zakresie `is_in_scope`) == wierzchołki V → plik spoza V: odrzucenie już w bramce zapisu; jeśli pojawił się inną drogą — winny = `last_writer`.

**Bramka zapisu = Φ w trybie „przed zapisem”** dla krawędzi wierzchołka, którego dotyczy odpowiedź: sprawdzenia I.1–I.3 i S na treści, która ma zostać zapisana. Naruszenie → `MaterializationError` → natychmiastowe ponowienie u autora (jak dziś). Dzięki temu do workspace nie trafia nic, co łamie σ, i X3/X4 nie mogą się utrwalić.

### §VII.12.8. Stany wierzchołków i harmonogram

Stany:

| kind | stany |
|---|---|
| `code`, `entry` | `stub → impl → verified` (+ `stale`) |
| `test` | `spec → written → validated → verified` (`validated` = przeszedł Φ_I.3–4 na stubach; `verified` = zielony na implementacji) |
| `data`, `figure` | `spec → produced → verified` (+ `stale`) |
| `chapter` | `spec → drafted → verified` (+ `stale`) |
| `bib`, `research` | `spec → drafted → verified` |

Przejścia wykonuje wyłącznie harness, każde jest zdarzeniem w `events.jsonl`: zapis przyjęty przez bramkę → `impl`/`written`/`drafted`; Φ wszystkich krawędzi wierzchołka PASS → `verified`; zmiana pliku, który jest członkiem krawędzi z `verified` wierzchołkiem po nim w ≺ → `stale` u tamtego (ponowna ocena Φ, nie przepisywanie); `R` z innym odciskiem → dane `stale` → ponowne uruchomienie.

**Gotowość** — wierzchołek jest gotowy do pracy, gdy:
- `code`/`entry` w `stub`: wszystkie krawędzie I jego producentów (`uses`) mają producenta co najmniej w `impl` (implementacja przeciw σ sąsiadów; weryfikacja i tak czeka na ich `verified` przez ≺);
- `test` w `spec`: od razu po zbudowaniu H (**testy przed implementacją**, walidowane na stubach — T1);
- `chapter` w `spec`: wszystkie źródła z σ(N) `verified` (rozdziały wstępne i przegląd literatury mają za źródła tylko `bib`/`research`, więc ruszają od razu);
- każdy wierzchołek z naruszeniem Φ, w którym jest winnym: gotowy do naprawy.

**Wybór następnej pracy**: wśród gotowych — najpierw naprawy, potem wierzchołki z krawędzi najwcześniejszych w ≺, potem `test` przed `code` tego samego modułu; remis → kolejność z planu. Zadanie = (wierzchołek, rodzaj pracy: `implement`/`write_test`/`draft`/`repair`, naruszenia z historii). Nie ma listy zadań, którą można zgubić, ani blokady po pliku: wierzchołek z czerwonymi zależnościami czeka (`WAIT`) i rusza sam, gdy się zazielenią.

**Budżet**: `attempts` na wierzchołek (np. 2 próby SML + 1 LRM — istniejąca zasada tieru) i limit całkowity przebiegu. Wierzchołek po wyczerpaniu budżetu → `FAILED` (zdarzenie), jego następnicy w ≺ zostają w `WAIT` z jawną przyczyną w liście braków. Koniec przebiegu: brak gotowych wierzchołków.

### §VII.12.9. H_obs — obserwacja i różnica

H_obs liczy obecne skanowanie (zostaje z `hypergraph_sync`: `_declared_paths`, `_literal_refs`, `_mentions`, plus `module_import_path`) — tylko do porównania, nigdy nie zapisywane jako prawda:

| różnica H_obs − H | rodzaj naruszenia | kto wykrywa |
|---|---|---|
| plik na dysku bez wierzchołka | `FILE_OUTSIDE_PLAN` | Φ_S, bramka zapisu |
| import między modułami spoza `uses` | `IMPORT_OUTSIDE_SPEC` | Φ_I.2 |
| symbol publiczny spoza σ / brak symbolu z σ | `API_MISMATCH` | Φ_I.1 |
| wskaźnik `\ref_*` do źródła spoza σ(N) i spoza `verified` | `CITE_UNVERIFIED` | Φ_N |

### §VII.12.10. Niezmienniki (sprawdzane przy budowie i w testach jednostkowych modułu)

1. każdy wierzchołek poza S należy do co najmniej jednej krawędzi I, R lub N (pierwotny niezmiennik z §II.2.3 / P1);
2. każda krawędź I ma dokładnie jednego producenta; każdy moduł jest producentem dokładnie jednej krawędzi I;
3. każda nazwa w `uses` istnieje w σ krawędzi producenta (stałe też);
4. ≺ jest acykliczny (brak cykli importów w planie);
5. dokładnie jedna krawędź R, z jednym punktem wejścia bez wymaganych argumentów;
6. każde źródło w σ(N) jest wierzchołkiem;
7. stuby z σ importują się w piaskownicy (w kolejności ≺);
8. każdy pakiet zewnętrzny w stubach jest w `available_packages` (D1/D2);
9. brak dwóch wierzchołków o tej samej roli modułu (`config.py` i `src/config.py`);
10. H zmienia się tylko przez `build_from_plan` i `change_spec` (zdarzenia `H_BUILT`, `SPEC_CHANGED`); stan wierzchołka tylko przez API harmonogramu.

### §VII.12.11. Zmiana specyfikacji (`change_spec`)

Wejście: krawędź, nowa σ (z odpowiedzi agenta z `contract_change: {reason}` albo od planera naprawczego), uzasadnienie. Kroki: walidacja niezmienników na H po zmianie → zapis → wszyscy członkowie krawędzi i krawędzie po niej w ≺ tracą `verified` (→ `stale`) → zdarzenie `SPEC_CHANGED` z diffem σ. Zmiana σ nie jest możliwa „przy okazji” zapisu pliku — to osobna, logowana operacja.

### §VII.12.12. Format pliku `state/hypergraph.json`

Jeden plik, jedna reprezentacja (koniec `edges` + `matrix` + `degree` obok siebie — H6). Macierz incydencji, d(v) i B(v) są liczone przy odczycie.
```json
{
  "version": 2,
  "built_from_plan": "sha256 odpowiedzi planera",
  "vertices": {
    "src/config.py":      {"kind": "code",  "owner": "coder",  "state": "stub", "attempts": 0, "history": []},
    "src/experiment.py":  {"kind": "entry", "owner": "coder",  "state": "stub", "attempts": 0, "history": []},
    "tests/test_data_generator.py": {"kind": "test", "owner": "tester", "state": "spec", "attempts": 0, "history": []},
    "results.csv":        {"kind": "data",  "owner": null,     "state": "spec"},
    "thesis.md#ch4":      {"kind": "chapter", "owner": "writer", "state": "spec", "attempts": 0, "history": []}
  },
  "edges": {
    "I:src/config.py": {"type": "I", "members": {"src/config.py": "P", "src/data_generator.py": "C", "src/experiment.py": "C", "tests/test_data_generator.py": "T"}, "spec": {"…": "σ jak w §VII.12.5"}},
    "R:run":           {"type": "R", "members": {"src/experiment.py": "P", "scripts/plot_results.py": "C", "results.csv": "O", "figures/comparison_chart.pdf": "O"}, "spec": {"entry": "src/experiment.py:run_experiment", "columns": ["…"]}, "fingerprint": null},
    "N:thesis.md#ch4": {"type": "N", "members": {"thesis.md#ch4": "X", "results.csv": "C", "figures/comparison_chart.pdf": "C"}, "spec": {"cites": {"columns": ["f1"]}}}
  },
  "order": [["I:src/config.py", "I:src/data_generator.py"], ["I:src/experiment.py", "R:run"], ["R:run", "N:thesis.md#ch4"]]
}
```
Stary `hypergraph_matrix.json` zostaje usunięty; czytające go moduły (§VII.4a H6) przechodzą na API modułu.

### §VII.12.13. Moduł `adk/hypergraph/` (API)

Jeden pakiet zamiast rozproszonych `hypergraph_sync`, `import_sync` (część o krawędziach), `blast_radius`, `complexity_router.escalate_node_weight`; pliki ≤ 400 linii:

| plik | funkcje |
|---|---|
| `model.py` | dataclasses `Vertex`, `Edge`, `Hypergraph`; `load`, `save`; `incidence()`, `degree(v)`, `edges_of(v)`, `blast_radius(v)`; `check_invariants(h) -> list[Violation]` |
| `build.py` | `build_from_plan(plan, available_packages) -> Hypergraph \| list[Violation]`; `spec_from_stub(source) -> ModuleSpec`; `stubs(h) -> dict[path, source]` |
| `observe.py` | `observe(workspace) -> ObservedGraph` (przeniesione skanowanie importów i wskaźników); `diff(h, obs) -> list[Violation]` |
| `oracles.py` | `phi_I`, `phi_R`, `phi_N`, `phi_S` → `Verdict`; `pre_write_check(h, vertex, new_content) -> list[Violation]` (bramka zapisu) |
| `schedule.py` | `ready(h) -> list[Work]`, `next_work(h)`, `apply_write(h, v)`, `apply_verdicts(h, verdicts)`, `change_spec(h, edge, spec, reason)`; każde przejście emituje zdarzenie |

Orkiestrator przestaje operować na liście zadań: pętla `while work := next_work(h): build → pre_write_check → zapis → oracles(blast_radius(v)) → apply_verdicts`.

### §VII.12.14. Jak wyglądałoby 02 z tym hipergrafem

- **Budowa H**: niezmiennik 7 łamią `SEEDS = field(...)` (stub `src/config.py`) i `List` bez importu (`src/data_generator.py`); niezmiennik 9 — `config.py` i `src/config.py` jednocześnie w liście modułów szkieletu. Planer dostaje te trzy naruszenia w pierwszej minucie. W 01 niezmiennik 5 łamie `run_experiments(config: dict)`.
- **σ(I:src/config.py)** zawiera stałe `CHANNELS`, `NOISE_LEVELS`, …; zadanie dopisane dziś przez leczenie planu (T3) nie istnieje, a odpowiedź przepisująca config na `get_channels()` łamie Φ_I.1 przed zapisem → ponowienie u autora.
- **Edycje `__init__`/`fit`/`predict` na `src/experiment.py`** — symbole spoza σ(I:src/experiment.py) → odrzucone przed zapisem. `_iforest.py` w katalogu głównym i `validation.py` → `FILE_OUTSIDE_PLAN`.
- **Testy** powstają zaraz po H, na stubach: `np` bez importu (T11), zła ścieżka importu (T9), `hasattr(model, 'mean_')` (atrybut spoza σ, T10) → odrzucone u testera, zanim powstanie implementacja. Koder dostaje tylko testy, które przeszły walidację.
- **Rozdziały**: porażka rozdziału 1 nie wstrzymuje rozdziałów 2–3 (osobne wierzchołki), a rozdział 4 czeka (`WAIT`) na R `verified`, więc nie da się w nim napisać wniosków bez danych.
- **`src/experiment.py`** jest gotowy do implementacji, gdy producenci jego `uses` mają `impl` — nie ma zadania `SKELETON`, które mogłoby go zablokować.

### §VII.12.15. Co zostaje z pierwotnego założenia, co się zmienia

| pierwotnie | teraz |
|---|---|
| V = pliki projektu | V = planowane artefakty (pliki + rozdziały), powstają tylko z planu |
| E1/E2/E3 — trzy worki na projekt | typy I (na moduł), R (jedna), N (na rozdział) + S; te same trzy kontrakty, drobniej |
| macierz incydencji 0/1 | macierz ról ρ (P/C/T/O/X), liczona, nie przechowywana osobno |
| Φ przypisane do worków | Φ_I, Φ_R, Φ_N, Φ_S z jednym formatem werdyktu i **winnym** |
| promień rażenia = wektor zmiany × H | E(v) domknięte po ≺ |
| d(v) ≥ 2 → LRM | d(v) liczone z drobnych worków; użycie do wyboru tieru — decyzja po pomiarze (O3) |
| mtime + sha256 dla E2 | odcisk sha256 domknięcia importów punktu wejścia w R, `STALE` → ponowne uruchomienie |
| `\ref_ast`/`\ref_csv` — zero liczb z pamięci | bez zmian, plus σ(N): co rozdział musi cytować i tylko ze źródeł `verified` |
| (brak) | σ — specyfikacja worka, stany wierzchołków, porządek ≺, H planowana vs H_obs |

### §VII.12.16. Nakład i kolejność

To jest pozycja A3 w §VII.11 rozbita na części (nakład dla całego pakietu `adk/hypergraph/` z testami jednostkowymi niezmienników, odtworzeniem planów 01/02 z 2026-11-16 i przykładu §VII.12.14):

| część | zawartość | nakład |
|---|---|---|
| A3.1 | `model.py` + format §VII.12.12 + niezmienniki §VII.12.10 | M |
| A3.2 | `build.py`: σ ze stubów (z doctestami), budowa z planu, feedback do planera | M |
| A3.3 | `observe.py` (przeniesienie skanowania) + `diff` | S |
| A3.4 | przepięcie planowania na H, usunięcie leczenia planu i `SKELETON`, usunięcie `hypergraph_matrix.json` i jego czytelników | M |

Razem **L (ok. 4–6 dni)**. `oracles.py` to A4–A6, a `schedule.py` to A7 (§VII.11). Kolejność bez zmian: A0–A1 (pomiar) → A2 (`ast_editor`) → **A3 (hipergraf)** → A4–A8.

## §VII.13. Realizacja A0–A10 (2026-11-16)

Decyzja użytkownika: „robimy ten harness i pozostałe błędy”. Pytania otwarte rozstrzygnięte propozycjami z §VII.9/§VII.11: **O1** — 2 poprawki planisty, potem `PLAN_REJECTED` z listą naruszeń (harness niczego nie dopisuje); **O2/O4** — jeden worek I na moduł, testy jako członkowie (T); **O3** — zasada tieru bez zmian (decyzja po pomiarze); **O5** — istniejące „zastąp sekcję”; **O6** — σ ze źródła stubów; **O7** — 2 próby u autora, planer naprawczy tylko bez jednoznacznego winnego. `pytest` **215/215** (+34 w `tests/test_audit_vi.py`, w tym 2 przebiegi end-to-end ze skryptowanym modelem), `ruff` czysty, pliki rdzenia ≤ 400 linii. **Bez przebiegu na żywo.**

| # | co dokładnie | gdzie |
|---|---|---|
| A0 | 03 nie wisiał: proces zniknął tuż po `LLM_CALL_START` (17:54 UTC), bez `TimeoutError` po 600 s i bez obsługi `KeyboardInterrupt` (brak `benchmark_summary.json` po 03) → zabity z zewnątrz. Brakowało zdarzenia końca wywołania — dodane w A1 | — |
| A1 | `logger.log_event` → `logs/events.jsonl`: `TASK_START/DONE/FAILED/BLOCKED/WAITING`, `VERDICT` (status, winny plik i agent, pierwsze ustalenie), `LLM_CALL_START/END` (czas, `done_reason`, błąd), `RUN_STOPPED`, `RUN_END`, każde zdarzenie ewolucji (`_record_evolution_event`), zdarzenia H (`PLAN_CHECKED`, `PLAN_REJECTED`, `H_BUILT`, `VERTEX_STATE`, `SPEC_CHANGED`, `SPEC_WRITE_REJECTED`, `DATA_PRODUCED/STALE/FAILED`, `TASKS_CARRIED`, `REMEDIATION_SKIPPED`). `analyze_run.py`: sekcja OUTCOMES (wyniki zadań, winni, minuty LLM: pierwsze podejścia / naprawy / diagnoza, wywołania bez końca); naprawiony pusty „FINDINGS” (znacznik po angielsku od §VI.12a) | `core/logger.py`, `core/llm.py`, `orchestrator.py`, `verification.py`, `gates.py`, `runner.py`, `scripts/analyze_run.py` |
| A2 | `ast_editor`: nieznany symbol → `TARGET_NOT_FOUND` z listą symboli, chyba że plan go deklaruje (`planned` z `interfaces` w blueprincie), jest prywatny, jest w pliku testu albo to `__main__`; duplikat → `DUPLICATE_DEFINITION`; import z modułu już importowanego scala się w jedną instrukcję (nowe nazwy + stare nadal używane — nieaktualne znikają); fragment bez celu / z dodatkowymi definicjami → `TARGET_NOT_IN_CODE` / `EXTRA_DEFINITIONS`; symbol = moduł nie może usunąć publicznych symboli (`whole_module_loss`) | `tools/building/ast_editor.py`, `write_gate.py` |
| A3 | pakiet **`adk/hypergraph/`**: `model.py` (H, role, `degree`, `incidence`, `blast_radius`, niezmienniki), `build.py` (σ ze źródła stubu, `code_violations` z importem stubów w osobnym procesie i kontrolą typów stałych, `build_from_plan`), `observe.py` (H_obs tym samym parserem, `diff`). Planowanie: `_validated_plan` (2 poprawki planisty → `PLAN_REJECTED`), `_build_project_hypergraph` (`state/hypergraph.json`, stuby z σ bez zadania `SKELETON`); przy specyfikacji leczenie planu nie dopisuje zadań ról ani `SKELETON`, zadanie `SKELETON` z planu jest pomijane; prompt planisty: bez zadania szkieletu, importy adnotacji, stałe bez `field()`, punkt wejścia bez argumentów, atrybuty jako adnotacje, doctesty | `adk/hypergraph/*`, `orchestration/plan_spec.py`, `planning.py`, `plan_healing.py`, `task_planner.md` |
| A4 | σ zna atrybuty klas (adnotacje, `self.x = …`); `TEST_OUTSIDE_SPEC` dla atrybutów czytanych w teście (także `hasattr/getattr`); `validate_test_on_stubs` (każdy nowy test na stubach: wolno paść tylko z `NotImplementedError`) w bramce zapisu; `check_behaviour` (doctesty z σ na implementacji) w weryfikacji; prompt testera | `oracles.py`, `observe.py`, `spec_gate.py`, `seed_tester.md` |
| A5 | `spec_gate.py`: bramka zapisu wobec σ zastępuje migawkowy kontrakt, gdy jest H (`API_*`, `IMPORT_OUTSIDE_SPEC`, `IMPORT_NOT_IN_PLAN`, `FILE_OUTSIDE_PLAN`); `contract_change` → `_change_spec` (nie usunie nazwy, której planowo używają inne moduły; `SPEC_CHANGED`); weryfikacja: ustalenia σ pierwsze, winny = ich `culprit`; ustalenia o wskaźnikach nie wskazują pliku kodu (verification + `recovery._is_pointer_finding`) — X6; prompt kodera (pomocnicze `_prywatne`, `specification`) | `spec_gate.py`, `write_gate.py`, `verification.py`, `recovery.py`, `seed_coder.md` |
| A6 | `run_fingerprint` (sha256 modułów przed R w ≺) zapisywany przy udanym eksperymencie (`DATA_PRODUCED`, `results.csv` → `verified`); przed oceną pracy `_ensure_fresh_results` — inny odcisk → `DATA_STALE` i ponowne uruchomienie | `oracles.py`, `spec_gate.py`, `building.py`, `verification.py` |
| A7 | `orchestration/schedule.py` + `hypergraph/schedule.py`: zadanie rusza, gdy jego wierzchołek jest gotowy (moduł — producenci mają kod; test — od razu; rozdział — aktualne wyniki i zaplanowane badania), inaczej `WAITING`; brak blokady po pliku; stany wierzchołków (`VERTEX_STATE`); budżet 8 zadań na wierzchołek; przebudowa kolejki przenosi niewykonaną pracę z planu (`TASKS_CARRIED`); `WAITING` po przejściu kolejki → audyt i nowa generacja | `schedule.py`, `orchestrator.py`, `recovery.py` |
| A8 | `_spec_payload`: zadanie kodu/testu dostaje `specification` (σ swojego modułu i modułów, których używa), `exports` tylko tych modułów, `previous_attempts` (ostatnie 4 werdykty na wierzchołku); bez `grounded_hypergraph_state`, `hypergraph_nodes`, `active_edges`, `canonical_baselines` (zamyka U7) | `spec_gate.py`, `building.py`, `verification.py` |
| A9 | przy specyfikacji, gdy winny jest wierzchołkiem H: po 2 próbach autora bez cyklu planera naprawczego (`REMEDIATION_SKIPPED`); wierzchołek wraca w następnej generacji z historią | `repair.py` |
| A10 | kategoria `spec` (naruszenia σ, odrzucenia bramki σ) w `HARNESS_ENFORCED_CATEGORIES` → bez reguł ewolucji; `BEHAVIOUR_MISMATCH` pozostaje kategorią modelu | `common.py` |
| (H7) | przy specyfikacji bez eskalacji martwego `weight` (`WEIGHT_ESCALATED`: 110 zdarzeń w 02) | `repair.py` |

**Odstępstwa od §VII.12 (stwierdzone przy wdrożeniu, obowiązuje to, co tutaj):**
- `SEEDS = field(default_factory=…)` **importuje się bez błędu** (poza dataclass `field()` zwraca obiekt `Field`). Niezmiennik 7 („stuby się importują”) tego nie łapie; doszło sprawdzenie wartości stałych względem zadeklarowanego typu (`CONSTANT_TYPE_MISMATCH`). Na planach z 2026-11-16: 01 → `ENTRYPOINT_HAS_ARGUMENTS`; 02 → `CONSTANT_TYPE_MISMATCH` (`SEEDS`) i 3× `STUB_DOES_NOT_IMPORT` (`List`).
- Wyniki są w formacie „tidy” (kolumna `metric`), a zgodność metryk z planem była celowo ostrzeżeniem (P9). σ(R) przechowuje `metrics`, nie `columns`; Φ_R = istnienie i świeżość danych, zgodność metryk zostaje nieblokująca.
- Worek S jest niejawny (wszystkie wierzchołki), nie zapisywany jako krawędź; Φ_S = `FILE_OUTSIDE_PLAN` w `diff` (bez `__init__.py`).
- Dodatkowe atrybuty implementacji (`self.board`) nie są naruszeniem — tylko zadeklarowane muszą istnieć; testy mogą czytać wyłącznie zadeklarowane.
- „Stub” = ciało puste, `...`, `pass` albo samo `raise NotImplementedError` (przebieg e2e: ciało `...` przeszło jako implementacja). Porażki pytesta wyłącznie z `NotImplementedError` przy specyfikacji nie są porażką (to otwarta praca producenta); moduł-cel zadania, który nadal jest stubem, oraz każdy moduł-stub przy bramce końcowej → `NOT_IMPLEMENTED`.
- Wina zapisana na „agenta” `harness` (autor stubów) trafia do właściciela pliku.
- Zadania i weryfikacja nadal mówią identyfikatorami starej macierzy (`n1`); harmonogram tłumaczy je na ścieżki H.

**Błędy złapane przez przebiegi end-to-end** (`test_e2e_*`, przed jakimkolwiek przebiegiem na żywo): zadania nie mapowały się na wierzchołki (`target_node` przepisany na `n1`) → brak stanów, `specification` i wieczne `WAITING`; test oblewał weryfikację, bo producent był jeszcze stubem, a winę dostawał „harness”; przebieg kończył się `COMPLETED` z punktem wejścia jako stubem; `VERDICT.first_issue` zawsze puste (ustalenia są w sekcjach audytorów). Wszystkie naprawione i objęte testami.

**Zostaje (świadomie):**
- **Ścieżka bez specyfikacji** (plan bez `interfaces` — dziś tylko mocki) działa po staremu: `interface_contract.json`, `SKELETON`, zadania ról, blokada po pliku, `hypergraph_matrix.json` jako źródło zakresu i routingu. Usunięcie (§VII.8) wymaga, by planer mockowy zwracał `interfaces`, i przepięcia routingu oraz zakresu weryfikacji na H — osobny krok po pomiarze.
- Stany wierzchołków nie unieważniają jeszcze `verified` u następników po zmianie producenta (promień rażenia jest liczony, ale stan `stale` dostają tylko dane).
- **A11** (d(v) a tier) — po pomiarze.
- **Pomiar na żywo 01–03** — pierwszy punkt kontrolny z §VII.11; oczekiwane: plan poprawiany lub odrzucany w pierwszych minutach, brak zadań `SKELETON_FIX*`, brak dopisanych/zdublowanych symboli, `events.jsonl` z pełnymi wynikami, `results.csv` powstaje.

---
# Audyt VII — 2026-11-18: pierwszy przebieg na żywo po D4 (01 i 02 z 2026-11-17) — plan niewykonalny od startu → §VIII

Stan: **diagnoza, nic nie wdrożone.** Źródła: `adk/workspace/benchmarks/0{1,2}_*/logs/events.jsonl`, `evolved_adk/state/{hypergraph,academic_blueprint,evolution_history}.json`.

## §VIII.1. Przebieg

| | 01_rl_tictactoe | 02_ml_anomaly_detection |
|---|---|---|
| czas (UTC) | 20:50 → 22:08 (78 min) | 22:08 → 22:15 (7 min) |
| wywołania LLM | 200 (SML 176 / 46,8 min, LRM 24 / 21,4 min) | 4 (3× planer, 1× architekt) |
| plan | `PLAN_CHECKED` attempt 0 bez naruszeń | 2 poprawki planisty, potem przeszedł |
| koniec | `COMPLETED_WITH_GAPS` — „WYCZERPANO CZTERY PRZEBUDOWY KOLEJKI” | `CRASHED` zaraz po `H_BUILT` |
| zadania | 11 DONE / 26 FAILED | żadne nie wystartowało |
| `results.csv` | `stale` od 21:09 do końca; 83× `DATA_FAILED` | brak |
| ewolucja | 3× `AGENT_MUTATED` (seed_coder), 1× konsolidacja, 2× `MUTATION_REJECTED`, 7× `HARNESS_BUG_REPORTED` | 1× `AGENT_CREATED` (`dyn_anomaly_ml_specialist`) |

Co zadziałało w 01 (D4 robi to, co miał): walidacja planu, budowa H, stuby bez zadania `SKELETON`, `baseline.py` + test, `plot_results.py`, przegląd literatury, rozdziały 2–4 `verified`; `FILE_OUTSIDE_PLAN` poprawnie blokował wymyślone pliki; `WAITING` poprawnie wstrzymywał rozdział 5 przy nieaktualnych wynikach.

**Wniosek główny: to nie było „blisko, zabrakło prób”.** Specyfikacja z planu była w dwóch miejscach niespełnialna, walidacja planu tego nie wykryła, a harness traktował σ jako nieomylne i przypisywał winę koderowi. Więcej prób nie mogło pomóc.

## §VIII.2. Przyczyny (01)

### Y1. Doctesty planera nie mogą przejść — 51 z 89 werdyktów FAIL

`BEHAVIOUR_MISMATCH`: `environment.py` 35×, `q_learning.py` 16×. Oba moduły wracały we wszystkich 4 generacjach (`Q1_FIX_environment_6…11`, `Q1_FIX_q_learning_7…12`, `Q2_FIX3/4`).

- `q_learning.py`, `QAgent.learn`: `>>> ns = (0,)*9; ns[0]=1` — przypisanie do krotki, zawsze `TypeError`, niezależnie od implementacji.
- `environment.py`, `TicTacToeEnv.step`: `>>> env.reset()` **bez oczekiwanego wyjścia**, a doctest `reset` wymaga, by `reset()` zwracał planszę → doctest `step` zawsze dostaje nieoczekiwany wydruk krotki. Dwa przykłady σ są wzajemnie sprzeczne.

Dlaczego przeszło: `code_violations` sprawdza tylko formę (import stubów, typy stałych, punkt wejścia bez argumentów, nazwy w opisach). Doctesty nie są wykonywane przy walidacji planu — dopiero `check_behaviour` na implementacji.

Dlaczego się zapętliło: winny = `culprit` ustalenia σ = plik modułu → koder. A9 (2 próby autora, potem `REMEDIATION_SKIPPED`) odcina planera naprawczego, a tylko on mógł zmienić σ. `_change_spec` istnieje, ale wyzwala go wyłącznie `contract_change` zgłoszony przez buildera. Nie ma ścieżki „wyrocznia jest błędna”.

### Y2. Punkt wejścia nie używa zaplanowanych modułów — 83× `DATA_FAILED`

Planer: `entrypoint = config.py:run_experiment`, a interfejs `config.py` nie importuje `environment.py` ani `q_learning.py` (σ: `uses = {}`). W H porządek ma tylko `I:config.py ≺ R:run`; worki I metody i środowiska nie poprzedzają eksperymentu.

Skutki:
- koder `config.py` pisał całą grę od nowa w `run_experiment` i wymyślał `helpers.py` (`FILE_OUTSIDE_PLAN` ×2 — słusznie); eksperyment padał na `No module named 'helpers'` (40×), `attempted relative import` (17×), pusty `max()` (16×), `NameError get_state` (7×);
- `results.csv` `stale` od 21:09 do końca → rozdział 5 i `Q3_PDF`/`Q4_PDF` w `WAITING` przez wszystkie generacje;
- promień rażenia błędny: zmiana `q_learning.py` nie unieważnia wyników, bo eksperyment formalnie od niego nie zależy.

Dlaczego przeszło: żaden niezmiennik nie wymaga, by punkt wejścia (P w `R:run`) importował cokolwiek z planu.

### Y3. Krytyk planu jest atrapą

`task_critic_guard` (`planning.py:325-357`):
- wołany **po** `_build_project_hypergraph` — stuby już zapisane, σ zamrożone;
- dostaje `tasks` i starą `hypergraph_matrix`, **nie dostaje `interfaces`** (tam były Y1 i Y2);
- odrzucenie → `_normalize_and_heal_task_plan` i wpisanie `{"status": "PASS", "healed_in_layer1": True}`; nic nie wraca do planera;
- tier SML.

Założenie z `adk_architecture.txt` („strażnicy jako sztywne bramki jakości”) w praktyce nie obowiązuje.

### Y4. Mniejsze (01)

- **Wskaźniki pisarza:** `\ref_*` z całymi zdaniami w środku i zepsutym kodowaniem (`Symbol 'generate_plots>, ma wygenerowa� …'`); wszystkie zadania `Q*_CRITIC` i `Q*_PDF` FAILED.
- **`TEST_INVALID_ON_STUBS` z „failed on setup … line 12”** dla `tests/test_environment.py`, którego ostatnia wersja nie ma fixture'ów — do sprawdzenia, czy to nie usterka `validate_test_on_stubs` (katalog tymczasowy, `conftest`, ścieżki).
- **18 min bez zadań** między `TASK_WAITING T15` (21:09:42) a `QUEUE_REBUILT` gen. 1 (21:27:58) — audyt stanu / weryfikacja zdrowia; do rozbicia w `analyze_run.py`.

## §VIII.3. Przyczyna (02): harness odrzuca własne stuby — potwierdzone w kodzie

`SPEC_WRITE_REJECTED` na zapisie `H_STUBS`: `API_MISSING … ZScoreBaseline.threshold`, `RobustEnsembleDetector.n_estimators, threshold_percentile`.

- σ (A4) zbiera atrybuty klas także z `self.x = …` w `__init__` (interfejs planera: `self.threshold = threshold`);
- `contract_check.stub_source` zamienia **każde** ciało metody, także `__init__`, na docstring + `raise NotImplementedError` → przypisanie znika → H_obs stuba nie ma atrybutu → bramka σ odrzuca zapis harnessu → wyjątek, `CRASHED`.

Każdy plan, w którym atrybut publiczny jest deklarowany przypisaniem w `__init__` zamiast adnotacją klasy, wywraca przebieg przed pierwszym zadaniem. Testy e2e z §VII.13 tego nie łapią (skryptowany planer deklaruje atrybuty adnotacjami).

## §VIII.4. Plan napraw (propozycja, do decyzji)

| # | co | gdzie | nakład | zamyka |
|---|---|---|---|---|
| B1 | **doctesty σ wykonywane przy walidacji planu na stubach**: wolno paść tylko z `NotImplementedError` (ta sama reguła co `validate_test_on_stubs`) → `DOCTEST_INVALID_ON_STUBS` | `hypergraph/build.py::code_violations`, `oracles.py` | mały | Y1 (`ns[0]=1`) |
| B2 | **statycznie: wywołanie bez oczekiwanego wyjścia do funkcji/metody o typie zwrotnym ≠ `None`** → `DOCTEST_DISCARDS_RETURN` (albo wymóg `_ = …`) | jw. | mały | Y1 (`env.reset()`) |
| B3 | **punkt wejścia musi importować zaplanowany moduł kodu** (gdy plan ma inne moduły niż konfiguracja i wykresy) → `ENTRYPOINT_USES_NO_MODULE` | `code_violations` | mały | Y2, porządek ≺, promień rażenia |
| B4 | **wina na σ po powtórzeniu**: ten sam przykład doctestu pada w ≥ 2 kolejnych zadaniach na wierzchołku → winny plan; poprawka jednego docstringu przez planera (`_change_spec`, `SPEC_CHANGED`) zamiast kolejnego zadania kodera | `repair.py`, `spec_gate.py` | średni | Y1 w trakcie przebiegu; zawór na to, czego B1–B3 nie złapią |
| B5 | **krytyk planu przed budową H, z `interfaces`, bez wymuszonego PASS**: uwagi → `error_feedback` planisty w pętli `_validated_plan`; zakres: semantyka (eksperyment odpowiada na tezę, baseline, sens doctestów), nie to, co sprawdza kod | `planning.py`, `plan_spec.py`, `task_critic_guard.md` | średni | Y3 |
| B6 | **stub zachowuje publiczne przypisania `self.<nazwa> = …`** jako adnotacje klasy (albo `__init__` zostawia przypisania przed `raise`) | `contract_check.stub_source` | mały | §VIII.3 (crash 02) |
| B7 | wskaźniki pisarza: odrzucać `\ref_*` z prozą w celu już w bramce zapisu; sprawdzić kodowanie w ścieżce pisarza | `write_gate.py`, `ref_compiler.py` | mały | Y4 |
| B8 | zweryfikować „failed on setup” w `validate_test_on_stubs` | `oracles.py` | mały | Y4 |

Kolejność proponowana: **B6** (bez tego 02 nie startuje) → **B1–B3** (niewykonalny plan odrzucany w pierwszych minutach) → B4 → B5 → B7, B8.

Kryterium następnego pomiaru: 01 i 02 bez `BEHAVIOUR_MISMATCH` na przykładach, które nie mogą przejść; `results.csv` `verified` przed rozdziałami wyników; zero `DATA_FAILED` z powodu plików spoza planu; 02 dochodzi do pierwszego zadania.

Kierunek (bez zmian względem §VII): hipergraf jako specyfikacja zostaje. Audyt pokazuje, że **σ trzeba walidować co do treści, nie tylko formy**, a harness musi dopuszczać błąd wyroczni.

---
# Audyt VIII — 2026-11-18: nieużywane i przestarzałe elementy, narzut poprzednich iteracji na hipergrafie → §IX

Stan: **diagnoza, nic nie wdrożone.** Zlecenie użytkownika: „kopiowanie do folderu benchmarks nie ma sensu, a hipergraf wygląda, jakby miał narzut starych rzeczy z poprzednich iteracji”. Metoda: odczyt `runner.py`, `orchestration/*`, `hypergraph/*`, `tools/*`; skan definicji bez odwołań (`scan_dead.py`: nazwa występuje tylko w swojej definicji); porównanie z artefaktami przebiegu 01 z 2026-11-17.

**Wniosek główny:** martwych funkcji prawie nie ma (sprzątanie z §VI.12b zadziałało). Dług jest gdzie indziej: **kod trzech poprzednich iteracji nadal się wykonuje obok D4**. Stara macierz `hypergraph_matrix.json` wciąż nadaje identyfikatory, wybiera cel zadania, liczy kontekst i zakres weryfikacji; przełączniki demonstracyjne mocków działają w przebiegach na żywo; publikacja i benchmarki kopiują ten sam przebieg w trzy miejsca. Zdanie z §VII.13 „ścieżka bez `interfaces` zostaje po staremu” jest dziś nieprawdziwe w obie strony: osobnej ścieżki już nie ma (`contract_gate.py` usunięty 17.11), ale jej mechanizmy żyją w ścieżce głównej.

## §IX.1. Kopiowanie wyników: trzy kopie jednego przebiegu

Łańcuch w `benchmarks/runner.py`:
1. `_prepare_evolved_adk_sandbox` → `_evolved_adk_state/<zadanie>/` ze `state/`, `agents/` i **całym `tools/`** (5,4 tys. linii, kopiowane od nowa przy każdym zadaniu). Z kopii `tools/` korzysta tylko `tools/verification/` jako katalog walidatorów promowanych przez ewolucję (`tools/evolution/sandbox_verifier.py`); reszta (`thesis_publisher.py`, `template_manager.py` …) jest martwą kopią — kod i tak importuje `adk.tools`.
2. Po przebiegu: `copytree(sandbox_ws → benchmarks/<slug>/)` + `evolved_adk/{agents,state}` (`runner.py:419-429`).
3. `publish_workspace_thesis_bundle` działa **na kopii**, nie na piaskownicy: ponownie uruchamia eksperyment, przenosi kod do `code/`, pracę do `thesis/`, wyniki do `results/` (`thesis_publisher.py:613+`). W `benchmarks/01_rl_tictactoe/` zostają `__pycache__` po plikach z korzenia i pusty katalog `rl_tictactoe/`.
4. Lustro do korzenia repo: `benchmarks/` (`runner.py:560-572`). Ostatni commit w `benchmarks/`: **2026-11-08**; leżą tam `03_graph_pathfinding`, `04_federated_learning`, `benchmark_steps.md` sprzed 10 dni — lustro jest nieaktualne i śledzone w gicie.

Skutki: 26 MB w `benchmarks/01_rl_tictactoe` + 31 MB w `_evolved_adk_state`; wynik publikacji (eksperyment uruchomiony drugi raz, w innym układzie katalogów) **nie jest tym, co zweryfikował harness**; analizując przebieg trzeba wiedzieć, która kopia jest „prawdziwa” (`analyze_run.py` czyta `benchmarks/<slug>/logs`, a w trakcie przebiegu — piaskownicę). `_evolved_adk_state/` trzyma też śmieci: `03_graph_pathfinding/` z wcześniejszego przebiegu oraz `agents/ state/ tools/ workspace/` w korzeniu (układ sprzed per-zadaniowych piaskownic).

## §IX.2. Dwa hipergrafy naraz

`state/hypergraph.json` (H, D4) i `state/hypergraph_matrix.json` (stara macierz, `n1…nK`, krawędzie z importów i wskaźników pracy) są **oba utrzymywane i oba używane**. `matrix_path` czyta 15 modułów (`building`, `factual_audit`, `planning`, `plan_healing`, `recovery`, `repair`, `routing`, `schedule`, `verification`, `write_gate`, `orchestrator`, `hypergraph_sync`, `import_sync`, `blast_radius`, `contract_check`).

Co nadal robi stara macierz:
| funkcja | gdzie | skutek w 01 (2026-11-17) |
|---|---|---|
| identyfikator zadania | `_execute_task` / `_resolve_target_node` przepisują `target_node` na `n6`, `n12`… | kolejka miesza `n6` i `thesis.md`; `schedule._task_vertex` tłumaczy `n*` z powrotem na ścieżki |
| cel zadania z „ról” | `ROLE_ALIASES`, `_role_file("core"/"tests"/"thesis"/"config")`, `PLAN_OVERRIDE` w `_clean_task` | nieznany cel zgadywany słowami kluczowymi (`config` → plik konfiguracji, reszta → `core`) — mechanizm sprzed P1 |
| kontekst agenta | `building.py:112-175`: `extract_hyperedge_exports`, `calculate_blast_radius`, `get_scoped_hypergraph_context`, `grounded_hypergraph_state` | dla kodu i testów liczone, a potem **wyrzucane** przez `_spec_payload` (`spec_gate.py:95`); pisarz i researcherzy dostają je nadal |
| zakres weryfikacji, `done_when`, testy na krawędziach | `verification._task_scope(matrix_data)`, `building._done_when` | testy modułu brane z krawędzi importów, nie z worka I |
| `last_writer`, odpowiedzialność | `write_gate._record_written` | wina z macierzy, σ-winny z H — dwa źródła |
| planer naprawczy i krytyk planu | `repair.py:289`, `planning.py:43-44, 325-335` | dostają `hypergraph_matrix`, nie H (Y3 z §VIII) |

Struktura starej macierzy w 01: `thesis.md` (`n6`) ma krawędź z **każdym** plikiem kodu i testu (E1–E8, stopień 9), bo krawędzie pochodzą ze wskaźników `\ref_ast`. Dlatego „hipergraf wygląda dziwnie”: to, co widać w stanie i w kontekście, to w dużej części stara macierz, nie H.

## §IX.3. Niedokończone i dziwne miejsca w samym H

- **Rozdziały mapowane wyrażeniem regularnym** (`hypergraph/schedule.vertex_of`: `chapter|rozdział N` w opisie). T1 („draft Section 1.1 (Introduction)…”) nie trafił na `thesis.md#ch1` → rozdział 1 został w stanie `spec` mimo `TASK_DONE`; jego praca nie istnieje dla H.
- **Dwa spisy rozdziałów:** `planned_chapters` (planer, 5 rozdziałów → H) i kanoniczne 6 rozdziałów harnessu (`factual_audit.thesis_missing_chapters`, `CHAPTER_LABELS`, `_insert_missing_chapters` przy `multi_cycle_waves`), do tego `table_of_contents` z `research_recon` w blueprincie. W 01 bramka końcowa zażądała rozdziału 6, którego plan nie przewidywał → zadanie `Q1_CH6` poza H, FAILED.
- **`references.bib` jako wierzchołek bez producenta:** żadne zadanie go nie tworzy, stan `spec` na zawsze; jest C w każdym worku N.
- **Research jako C w każdym rozdziale**, także we wstępie (wszystkie pliki `research` doklejane do każdego N bez względu na treść).
- **`built_from_plan` zawsze `""`** — pole nigdy nieustawiane; `Edge.fingerprint` używane tylko przez `R:run`.
- **Porządek ≺ zależy wyłącznie od importów w stubach** — gdy punkt wejścia ich nie ma (Y2 z §VIII), metoda i środowisko nie poprzedzają eksperymentu, a promień rażenia ich pomija.
- **`Vertex.history` trzyma surowe komunikaty** (ścieżki absolutne, tracebacki po kilkaset znaków) — trafiają do `previous_attempts` w ładunku; brak skrócenia jak `_fit_items`.
- **`hypergraph.schedule.dependents`** — nieużywane (zapowiedziane unieważnianie następników nie powstało).
- **Wierzchołek `entry` = plik konfiguracji** — H nie odróżnia konfiguracji od eksperymentu; planer może zlać je w jeden plik (01), a niezmienniki tego nie widzą.

## §IX.4. Przełączniki demonstracyjne mocków działające na żywo

`benchmarks/tasks.py` niesie flagi pisane pod demonstrację warstwy 4 w trybie mock; część nie jest bramkowana providerem:
- **`missing_specialization`** → `orch.run(missing_agent_specialization=…)` → `planning.py:265` tworzy agenta niezależnie od planera. **Jedyne zdarzenie ewolucji w 02 (2026-11-17, `AGENT_CREATED dyn_anomaly_ml_specialist`) zostało wymuszone przez specyfikację benchmarku, nie przez planera.** Dotyczy 02, 03, 04.
- **`trigger_prompt_consolidation`** (03): przed przebiegiem wstrzykuje do `seed_coder.md` trzy gotowe reguły („Avoid unbound global variables in train_and_evaluate” …) — bez bramki `mock` (`runner.py:303-312`).
- **`trigger_tool_synthesis` + `trigger_prompt_consolidation`** (03): po przebiegu promuje gotowy walidator i woła `_run_evolution_step` z regułą „Final rule triggering automatic prompt consolidation.” — bez bramki `mock` (`runner.py:376-392`).
- `trigger_agent_split` — pole bez żadnego czytelnika.
- `orch.run(target_node="v1", multi_cycle_waves=True)` zawsze; `multi_cycle_waves` steruje dopisywaniem rozdziałów i regułą 6 rozdziałów (§IX.3).
- **Atrapa wykresu na żywo:** przed każdym przebiegiem `figures/comparison_chart.{pdf,png}` z napisem „Empirical Evaluation Pending” (`runner.py:284-296`, bez bramki), a `building.py:143` podaje go w `available_figures`, gdy nie ma żadnego — pisarz może cytować wykres, którego eksperyment nie wygenerował.

## §IX.5. Mocki i publikacja w kodzie produkcyjnym

- `adk/mocks/` = 4 783 linie (**26% kodu `adk/`**); `tasks.py` niesie dla każdego benchmarku gotowy kod, testy, CSV, rozdziały i BibTeX dla mocków.
- **Kod produkcyjny importuje mocki:** `thesis_publisher.py:25` i `template_manager.py:17` (`expand_academic_chapters`); w trybie live gałąź jest pomijana, ale zależność produkcja → mocki zostaje.
- `thesis_publisher.py` (886 l.) i `template_manager.py` (740 l.) — największe pliki narzędzi; publikacja ma własne uruchamianie eksperymentu i wykresów (`exec` kodu `plot_results.py` w procesie harnessu), równoległe do `experiment_runner` używanego w trakcie przebiegu.
- `research_recon.py` (501 l., polskie dane dziedzinowe) produkuje `literature_recon`/`table_of_contents`/`standard_metrics` — w trybie live częściowo nieużywane po P10, ale nadal wołane i logowane („Metryki: …”).

## §IX.6. Martwy kod (skan nazw)

Bez żadnego odwołania poza definicją: `agent_texts.removed_symbols_help`, `skeleton_task`, `skeleton_modules`, `planner_interface_feedback` (po usunięciu `SKELETON` i `contract_gate`), `hypergraph/schedule.dependents`. Tylko w testach: `agent_texts.contract_breach`. Pola bez czytelnika: `BenchmarkTaskSpec.trigger_agent_split`, `Hypergraph.built_from_plan`.

## §IX.7. Repozytorium i dokumentacja

- **Wyniki benchmarków w gicie:** `adk/workspace/benchmarks/` (104 pliki) z `llm_interactions.md` — każdy commit „benchmarks DD.MM” to ±150 tys. linii diffu; do tego lustro `benchmarks/` (§IX.1).
- **`adk/state/` w gicie ze stanem runtime** (stara kolejka „[Etap 1/5 …]”, `failure_ledger`, `evolution_history`) — przy starcie piaskownicy i tak nadpisywane przez `_RUNTIME_STATE`.
- `adk/bin/tectonic.exe` (51 MB) + `adk/cache/tectonic` (526 plików, 50 MB) w gicie; `adk/logs/` 1,9 GB lokalnie (stare przebiegi, §V #22).
- **Dokumentacja nieaktualna:** `adk_architecture.txt`, `documentation/` (sprzed listopada — `CODEBASE_MAP.md` to przyznaje); `CODEBASE_MAP.md` (stan 2026-11-16) opisuje `spec_driven`, `contract_gate.py`, `interface_contract.json` i „starą ścieżkę bez `interfaces`”, których po 17.11 nie ma.
- `adk/main.py` — wrapper na `main.py`; nieśledzone w korzeniu: `gemini-code-1792501985121.txt` (pierwotny plan „Fala 1/Fala 2”), `ideas/`, `__pycache__/`.
- **Kodowanie:** `academic_blueprint.json` z 01 zawiera znaki zastępcze U+FFFD w tytułach rozdziałów (`Rozdzia� 1`) — polskie znaki giną już przy odbiorze odpowiedzi modelu, nie tylko w konsoli; ten sam objaw we wskaźnikach pisarza (§VIII Y4).

## §IX.8. Plan porządków (propozycja, do decyzji)

| # | co | nakład | ryzyko | zamyka |
|---|---|---|---|---|
| C1 | **jeden hipergraf:** zadania adresowane ścieżką wierzchołka H; `_resolve_target_node`, `ROLE_ALIASES`, `_role_file`, `PLAN_OVERRIDE`-zgadywanie, `hypergraph_matrix.json`, `hypergraph_sync`, `import_sync`, `blast_radius.py`, `get_scoped_hypergraph_context` usunięte; zakres weryfikacji, `done_when`, `last_writer`, kontekst planera naprawczego i krytyka z H | duży | średnie (dotyka 15 modułów i wielu testów) | §IX.2 |
| C2 | **rozdziały jako jawne wierzchołki zadań:** planer podaje `chapter` (indeks) przy zadaniu pisarza zamiast regexu; reguła „6 rozdziałów”, `CHAPTER_LABELS`, `_insert_missing_chapters`, `table_of_contents` z recon usunięte — kompletność = wszystkie N z H | średni | niskie | §IX.3 (ch1, `Q1_CH6`) |
| C3 | **przełączniki demo tylko w mock:** `missing_specialization`, `trigger_*`, `simulate_first_fail` czytane wyłącznie przy `provider == "mock"`; `trigger_agent_split` usunięte; atrapa wykresu i domyślne `available_figures` usunięte | mały | niskie | §IX.4 |
| C4 | **jedna kopia wyniku:** piaskownica = katalog wyniku (`benchmarks/<slug>/` bez `copytree`), publikacja na miejscu i bez ponownego uruchamiania eksperymentu (wyniki tylko z `DATA_PRODUCED`); kopia `tools/` → tylko katalog na promowane walidatory; lustro `benchmarks/` w korzeniu usunięte | średni | niskie | §IX.1 |
| C5 | H: `references.bib` i `research` tylko tam, gdzie zadanie je produkuje/cytuje; `built_from_plan` wypełnione albo usunięte; `history` skracane; `dependents` użyte do `stale` następników albo usunięte; σ odróżnia konfigurację od punktu wejścia (razem z B3 z §VIII) | mały–średni | niskie | §IX.3 |
| C6 | martwy kod z §IX.6; zależność `tools → mocks` odwrócona (mock wstrzykuje treść, publikator jej nie importuje) | mały | niskie | §IX.5–6 |
| C7 | repo: `adk/workspace/benchmarks/` i `adk/state/` runtime do `.gitignore` (zostaje wzorzec stanu); tectonic poza gitem albo Git LFS; `CODEBASE_MAP.md` zaktualizowana, `adk_architecture.txt`/`documentation/` oznaczone jako historyczne | mały | niskie (decyzja, co ma zostać w historii) | §IX.7 |
| C8 | kodowanie: znaleźć miejsce utraty polskich znaków w odbiorze odpowiedzi (`core/llm.py`, dekodowanie strumienia) | mały | niskie | §IX.7, §VIII Y4 |

Kolejność proponowana: **C3** (fałszuje pomiar ewolucji już dziś) → **B6, B1–B3 z §VIII** → **C2** → **C1** (największy zysk, największa zmiana — po przebiegu, który przejdzie) → C4 → C5, C6, C8 → C7.

Zależność z §VIII: B3 (punkt wejścia używa modułów planu) i C5 (konfiguracja ≠ punkt wejścia) najlepiej zrobić razem; B5 (krytyk z `interfaces`) jest częścią C1.

## §IX.9. Realizacja (2026-11-18) — §VIII B1–B3, B5, B6 i §IX C2, C3, części C1/C4/C5/C6

Zlecenie użytkownika: „zacznij od usunięcia kopiowania adk/workspace/benchmark do benchmark, potem krytyk planu, żeby nie przepuszczał luźno planów z założenia złych, potem hipergraf i reszta według uznania”. `pytest` **215/215** (w tym 13 nowych w `tests/test_audit_vii.py`), `ruff` czysty. **Bez przebiegu na żywo.**

| # | co dokładnie | gdzie |
|---|---|---|
| C4 (część) | lustro `adk/workspace/benchmarks/` → `benchmarks/` w korzeniu usunięte; `print_summary.py` czyta i pisze w `adk/workspace/benchmarks/` | `runner.py`, `print_summary.py` |
| B1 | sonda stubów wykonuje doctesty: przykład, który nie zależy od wyniku stuba, musi przejść (`DOCTEST_INVALID_ON_STUBS`); nazwy związane przez przykład, który wywołał stub, są „w toku” i przykłady je czytające nie są oceniane; przekroczenie 120 s → `STUB_PROBE_TIMEOUT` zamiast wyjątku | `hypergraph/build.py` (`_IMPORT_PROBE`, `_stub_problems`) |
| B2 | statycznie: przykład bez oczekiwanego wyjścia wywołujący funkcję/metodę/klasę, której wszystkie deklaracje zwracają wartość → `DOCTEST_DISCARDS_RETURN` | `build._discarded_returns` |
| B3 | każdy zaplanowany moduł kodu musi być osiągalny z punktu wejścia przez importy na poziomie modułu (poza modułem z `generate_plots` i `__init__.py`) → `ENTRYPOINT_DOES_NOT_USE` | `build._unused_by_entrypoint` |
| B5 | krytyk planu przepisany: działa **wewnątrz** `_validated_plan`, po kodzie i przed budową H, tylko na planie, który kod przyjął; dostaje `interfaces`, zadania, blueprint i listę agentów; LRM; uwagi `blocking: true` wracają do planisty razem z naruszeniami kodu, a jeśli zostają po 2 poprawkach → `PLAN_REJECTED`; uwagi `blocking: false` idą do planisty tylko przy innej przyczynie poprawki i nigdy nie blokują; nieczytelna odpowiedź krytyka → `PLAN_REVIEW_NO_VERDICT`, nic nie blokuje. Stare wywołanie po budowie H z wymuszonym PASS usunięte | `plan_spec._plan_review`, `planning.py`, `task_critic_guard.md`, `agent_texts.critic_finding` |
| B6 | `stub_source` zachowuje publiczne `self.x = …` z metod jako adnotacje klasy (`x: 'float'`, bez adnotacji `'object'`) | `contract_check._instance_attributes` |
| planer | prompt mówi wprost o doctestach na stubach (`_ = …`, zgodność między metodami), o osobnym module konfiguracji i eksperymentu z importami na górze, o krytyku i o „Chapter N” w zadaniach pisarza | `task_planner.md` |
| C3 | przełączniki demo tylko przy `provider == "mock"`: `missing_specialization`, wstrzykiwanie reguł (`trigger_prompt_consolidation`), synteza walidatora i reguła „Final rule…” (`trigger_tool_synthesis`), atrapa wykresu „Empirical Evaluation Pending”; domyślne `available_figures = ["figures/comparison_chart.pdf"]` usunięte | `runner.py`, `building.py` |
| C2 | rozdziały z planu: `_expected_chapters()` = indeksy `planned_chapters` (kanoniczne 1–6 tylko bez spisu); audyt stanu, bramka końcowa i leczenie planu używają tej listy; komunikat „All 6 chapters” → „Every planned chapter”; `vertex_of` rozpoznaje też „Section 1.1”, „Rozdział/podrozdział/sekcja N” | `factual_audit.py`, `verification.py`, `plan_healing.py`, `hypergraph/schedule.py`, `agent_texts.py` |
| C5 (część) | `references.bib` zapisany przez planowanie → wierzchołek `verified` od startu; pole `Hypergraph.built_from_plan` usunięte; `history` wierzchołka z relatywnymi ścieżkami; nieużywane `schedule.dependents` usunięte | `plan_spec.py`, `hypergraph/model.py`, `spec_gate.py` |
| C1 (część) | planer nie dostaje już `blast_radius`/`hypergraph_matrix` (pusty zasiew i `v1`); przy H żaden agent nie dostaje `hypergraph_nodes`/`active_edges` starej macierzy (pisarz dostawał `thesis.md` połączony z każdym plikiem) | `planning.py`, `spec_gate._spec_payload` |
| C6 (część) | martwe teksty `removed_symbols_help`, `skeleton_task`, `skeleton_modules`, `planner_interface_feedback` usunięte | `agent_texts.py` |
| mapa | `CODEBASE_MAP.md` zaktualizowana (bez `spec_driven`, `contract_gate`, `interface_contract`; krytyk; uwaga o starej macierzy) | `CODEBASE_MAP.md` |

**Sprawdzenie na planach z 2026-11-17** (bez modelu, `code_violations` na `academic_blueprint.json`): 01 → `ENTRYPOINT_DOES_NOT_USE [config.py]` (baseline, environment, q_learning), `DOCTEST_DISCARDS_RETURN` (`env.reset()`), `DOCTEST_INVALID_ON_STUBS` (`ns[0]=1`, TypeError) — wszystkie trzy przyczyny Y1/Y2 łapane przed pierwszym zadaniem; 02 → `ENTRYPOINT_DOES_NOT_USE` (interfejs `run_benchmark.py` nie importuje żadnego modułu planu — trafne), stuby 02 bez `API_MISSING` (B6). Plany mocków 01–04 przechodzą bez naruszeń.

**Korekta §IX.4 / §IX.6:** `trigger_agent_split` ma czytelnika (`mocks/benchmark_mock_handlers.py:192`) — skan pominął `adk/mocks/`; pole zostaje.

**Zostaje (świadomie):**
- **C1 rdzeń:** identyfikatory zadań `n*`, zgadywanie celu po rolach, zakres weryfikacji, `done_when`, `last_writer`, kontekst planera naprawczego — nadal ze starej macierzy. Do zrobienia po przebiegu, który przejdzie (zmiana w ~15 modułach).
- **C4 reszta:** piaskownica → `benchmarks/<slug>/` + publikacja na kopii z ponownym uruchomieniem eksperymentu; kopia całego `tools/`.
- B4 (wina na σ po powtórzeniu), B7 (wskaźniki pisarza), B8 („failed on setup”), C7 (repo), C8 (kodowanie).
- Krytyk to dodatkowe wywołanie LRM na każdą wersję planu (do 3). Jego blokada kończy przebieg — decyzja użytkownika („nie może luźno przepuszczać”); fałszywy alarm krytyka będzie widać w `PLAN_REVIEWED` w `events.jsonl`.

---
# §X — 2026-11-18: jeden hipergraf (rdzeń C1 z §IX.8) i kontrolowana zmiana planu (B4 z §VIII.4)

Stan: **wdrożone, `pytest` 211/211, `ruff` czysty, bez przebiegu na żywo.** Decyzja użytkownika: „hipergraf miał być źródłem prawdy: plan buduje szkielet i hipergraf, a agenci dostają tylko zależności z worków i treść zadania”; „wdrażaj, dokładnie usuwając stare narzuty, żeby nie było trzech rodzajów plików z grafem”; „kontrolowaną zmianę planów też wdróż”.

## §X.1. Zasady (obowiązują)

1. **Jeden graf.** `state/hypergraph.json` to jedyny zapis struktury projektu. Wszystko inne (cel zadania, zakres weryfikacji, winny, `done_when`, kontekst agenta, promień rażenia, świeżość wyników, macierz incydencji) jest **liczone** z H.
2. **Identyfikator = ścieżka** (rozdział `thesis.md#chN`). Cel, którego plan nie zna i który nie jest ścieżką, jest błędem planu, nie zgadywaniem.
3. **Plan zmienia tylko planer** (kontrolowana zmiana, §X.3) albo jawne `contract_change` buildera; harness zmienia stan i rejestruje rozszerzenia.
4. **Obietnic nie wolno złamać, rozszerzać wolno** — rozszerzenie trafia do H, więc H opisuje rzeczywistość, nie tylko plan.
5. **Agent dostaje treść zadania i wycinek H** wynikający z worków swojego wierzchołka; spoza H tylko własny plik i pakiety środowiska.

Warunki z rozmowy (2026-11-18), pod którymi ten projekt działa: twarda walidacja planu na wejściu (§IX.9), kontrolowana zmiana planu w trakcie (§X.3), rejestrowanie rozszerzeń (§X.2).

## §X.2. Co wdrożono

| obszar | zmiana | gdzie |
|---|---|---|
| model | `Vertex.last_writer`, `Vertex.files` (pliki pomocnicze), `Edge.observed`; zapytania `owner_of`, `files_of`, `tests_of`, `tested_module`, `output_producer`, `entry`, `would_cycle`; `module_import_path` przeniesione do H | `hypergraph/model.py` |
| R | worek eksperymentu obejmuje **każdy moduł, który punkt wejścia uruchamia** (domknięcie importów, role C); `run_fingerprint` liczy po członkach R z ich plikami pomocniczymi | `build.py`, `oracles.py` |
| obietnice | `API_EXTRA` usunięte; `API_SIGNATURE` tylko gdy zaplanowane parametry nie są zachowane w kolejności albo nowy parametr nie ma wartości domyślnej; `IMPORT_NOT_IN_PLAN` → `IMPORT_CYCLE` (tylko cykl); `FILE_OUTSIDE_PLAN` nie dotyczy pliku importowanego przez zaplanowany moduł ani testu zaplanowanego modułu; dostęp `import m; m.x` liczy się jako użycie `x` (zastępuje `check_test_contract`) | `observe.py`, `build.spec_from_stub` |
| rozszerzenia | `observe.absorbable` + `spec_gate._absorb` po zaakceptowanym zapisie: plik pomocniczy → `files` właściciela; test → wierzchołek `test` i T w worku I; nowy import → C i ≺ (oraz członkostwo w R, gdy importuje go moduł eksperymentu); zdarzenie `H_EXTENDED` | `observe.py`, `spec_gate.py` |
| cytowania | wskaźniki `\ref_*` rozdziału → członkowie C jego worka N (obserwowani, przeliczani przy każdym zapisie pracy) | `spec_gate._record_citations` |
| routing | `_resolve_target_node` → (wierzchołek, plik) z H; `_entry_file`; `_repair_target`: wyniki → producent R, rysunki → moduł z `generate_plots`, skompilowana praca → `thesis.md`; `_workspace_paths_in` zna pliki z H i istniejące ścieżki | `routing.py` |
| leczenie planu | `_clean_task` na planie (interfejsy, punkt wejścia — H powstaje zaraz potem): ścieżka, test → `tests/`, artefakt pochodny → punkt wejścia; cel niebędący ścieżką → plik z opisu albo zadanie pominięte (`PLAN_OVERRIDE`) | `plan_healing.py` |
| weryfikacja | zakres: plik zadania + zapisane pliki + ich pliki pomocnicze i testy T z H; winny testu: `tested_module`; autor: `last_writer` wierzchołka | `verification.py` |
| zapis | `last_writer` na wierzchołku H; `OFF_TARGET_WRITE` z worków H; `CROSS_ROLE_WRITE` także bez planu | `write_gate.py` |
| kontekst agenta | `_context_for(vertex)`: koder/tester — `specification` (σ swojego worka i używanych modułów), `tested_by`, `experiment` (dla członków R), `previous_attempts`; pisarz — `chapter`, `planned_chapters`, `may_cite` (symbole σ, kolumny/wiersze wyjść R, rysunki, klucze cytowań); researcher — klucze cytowań. Usunięte z ładunku: `exports` wszystkich modułów, `csv_schemas`, `hypergraph_nodes`, `active_edges`, `grounded_hypergraph_state`, `standard_metrics`, `canonical_baselines`, `table_of_contents`, `sampled_methodologies`, `academic_blueprint` | `orchestration/context.py`, `building.py` |
| planer naprawczy | `hypergraph` = wycinek H wierzchołka (worki, role, stany, σ) zamiast `blast_radius` + `hypergraph_matrix` | `context._h_slice`, `repair.py` |
| prompty | koder/tester: `specification`, zasada obietnic i rozszerzeń, `experiment.entrypoint`; pisarz: `may_cite`, `chapter`; planer: cel = ścieżka (bez aliasów `v1..v5`); planer naprawczy: `hypergraph` | `agents/*` |
| podział | walidacja planu wydzielona z `build.py` (474 → 220 linii) do `hypergraph/validate.py` | `validate.py` |

**Usunięte:** `state/hypergraph_matrix.json` (zasiew), `tools/building/hypergraph_sync.py`, `tools/building/import_sync.py`, `tools/planning/blast_radius.py`, `models.HypergraphMatrix`, `contract_check.check_test_contract` (+ `_used_symbols`), `common.ROLE_DEFAULTS/ROLE_ALIASES/_CONFIG_STEMS/build_grounded_symbols`, `routing._role_file/_role_of`, `spec_gate._spec_payload`, `Orchestrator.matrix_path`. `main.py` usuwa `hypergraph.json` i `academic_blueprint.json` przed scenariuszem (wcześniej stary H mógł zostać wczytany przed planowaniem).

**Nazwy agentów (2026-11-18):** `task_critic_guard` → `plan_critic_guard` (krytyk ocenia cały plan, nie zadania); `spec_amender` → `plan_change_guard`. Sufiks `guard` = odporność na mutację i podział przez ewolucję. Starsze wpisy dziennika używają dawnych nazw.

## §X.3. Kontrolowana zmiana planu (B4)

`orchestration/plan_change.py` + `agents/planning/plan_change_guard.md` (LRM). Przed każdą szybką naprawą: jeżeli ten sam błąd σ (`BEHAVIOUR_MISMATCH`, `API_MISSING`, `API_KIND`, `API_SIGNATURE`, `TEST_OUTSIDE_SPEC`, `IMPORT_OUTSIDE_SPEC` z tym samym wierzchołkiem) wystąpił w dwóch kolejnych werdyktach wierzchołka, planer ocenia interfejs modułu (dla testu: modułu testowanego):
- **AMEND** — nowy interfejs walidowany jak plan (`code_violations` na całym planie), nie może usunąć nazwy używanej przez inny moduł; σ, `uses`/≺ i `interfaces` w blueprincie aktualizowane; `SPEC_AMENDED`, wpis w historii wierzchołka;
- **KEEP** — interfejs zostaje, powód trafia do historii wierzchołka (następna próba go widzi); `SPEC_KEPT`;
- odrzucona poprawka → `SPEC_AMEND_REJECTED`; limit 2 ocen na moduł na przebieg.

## §X.4. Odstępstwa i otwarte

- Świeżość „każdy worek ma odcisk” (§rozmowa, punkt 4) zrobiona tylko dla R (wyniki); rozdziały są ponownie sprawdzane przez kompilator wskaźników na bramce końcowej, nie przez odcisk N.
- Rodzaj wierzchołka `config` (odróżnienie konfiguracji od eksperymentu) — niewdrożony; zamiast niego reguła `ENTRYPOINT_DOES_NOT_USE` i prompt planera.
- Krytyk i ocena planu to dodatkowe wywołania LRM (krytyk ≤ 3 na plan, ocena ≤ 2 na moduł).
- Do pomiaru na żywo: `PLAN_CHECKED`, `PLAN_REVIEWED`, `H_EXTENDED`, `SPEC_AMENDED`/`SPEC_KEPT` w `events.jsonl`; reszta C4, B7, B8, C7, C8 bez zmian.

## §X.5. Pełny przebieg na mocku (2026-11-18)

Benchmarki 01 i 02 przez `runner.py` z providerem `mock` (wyniki poza repo): oba `COMPLETED`, jeden plik grafu, PDF powstaje. Znalezione i naprawione (`pytest` 214/214):
- crash zaraz po planowaniu: `print` znaku `σ` na konsoli cp1250 → `logger._tolerant_console` (konsola zastępuje znak, pliki logów w UTF-8);
- rozdziały zostawały `spec`, gdy zadanie pisarza obejmowało kilka rozdziałów → `schedule._chapter_states_from_thesis` (stan z rozdziałów obecnych w `thesis.md`);
- fałszywy `OFF_TARGET_WRITE` dla `references.bib` w zadaniu na `thesis.md` → zadanie na pracy należy do worków wszystkich rozdziałów;
- `DATA_FAILED` przy każdym zapisie kodu, dopóki moduł eksperymentu był stubem → `building._experiment_still_stubbed` (eksperyment rusza dopiero, gdy żaden członek R nie jest stubem).

## §X.6. Mocki tylko symulują agentów; logowanie wywołań LLM (2026-11-18)

Uwagi użytkownika: „mocki mega słabo sprawdzają … powinny tylko symulować odpowiedzi agentów, na maxa wydzielone z kodu”; „problem z logowaniem LLM … krytyk nie obejrzał w teorii planu w żadnym przebiegu”; „logowanie, mocki itd. ładnie podzielone, kod modułowy”.

**Co było nie tak z mockami.** Kod produkcyjny znał symulację i ją wspierał: `template_manager`/`thesis_publisher` dokładały bibliografię z fikstur, gotowe streszczenia, TikZ i sztuczne wykresy także w przebiegach na żywo; `ref_compiler` „leczył” brakujące klucze cytowań z fikstur; `research_recon` przepisywał metodologię z katalogu; orkiestrator miał `inject_failure`/`simulate_first_attempt_fail` (porażka wstrzykiwana przez harness, nie przez agenta). Mock odpowiadał zawsze poprawnie, więc przebieg nie ćwiczył żadnej bramki.

**Teraz.**
- Harness ma dwa szwy: `set_llm_handler(handler(agent, system_prompt, payload, tier))` i `literature_engine.set_paper_source(name, fn)`. `adk/mocks` podłącza do nich `SimulatedAgents` i katalog offline (`install_simulated_agents`); provider `mock` bez podłączonych agentów to `RuntimeError`. Test higieny `test_harness_never_knows_its_agents_are_simulated` pilnuje, że żaden moduł spoza `mocks/` nie importuje `adk.mocks` ani nie porównuje niczego z `"mock"`.
- `scenarios.FLAWS` — błędy, które symulowany agent robi raz i poprawia po informacji zwrotnej harnessu: `planner_unrunnable_plan` (moduł z niemożliwym doctestem, którego eksperyment nie importuje → `PLAN_CHECKED`), `critic_blocks_once` (→ `PLAN_REVIEWED` FAIL, poprawka planisty), `coder_breaks_signature` i `tester_uses_undeclared_name` (→ `SPEC_WRITE_REJECTED`), `coder_adds_helper` (→ `H_EXTENDED`), `writer_bad_pointer` (→ porażka weryfikacji, `FAST_FIX`), `coder_leaves_stub` (→ `NOT_IMPLEMENTED`, `FAST_FIX`). Scenariusze benchmarków mają wszystkie (poza wykluczającym się `coder_leaves_stub`); `default` — żadnej.
- Zadania benchmarku (`benchmarks/tasks.py`) to tylko wejścia; fikstury odpowiedzi są w `mocks/scenarios.py`. Usunięte: `mocks/benchmark_mock_handlers.py`, `default_responses.py`, `mock_pdf_template.py`, `thesis_mock_expander.py`, `benchmarks/tictactoe.py`, flaga CLI `--no-fail-sim`.
- Wynik: 4 benchmarki na symulowanych agentach `COMPLETED`; w każdym `PLAN_CHECKED`×3, `PLAN_REVIEWED`×2, `SPEC_WRITE_REJECTED`×2, `H_EXTENDED`×1, naprawa `FAST_FIX` (04: także `SPLIT_AGENT`).
- Przy okazji: stara asercja `AGENT_MUTATED` w teście fal przechodziła tylko dzięki historii ewolucji skopiowanej ze stanu repo (4171 starych zdarzeń); test liczy teraz tylko nowe zdarzenia.

**Logowanie LLM.** Dlaczego „krytyk nigdy nie oglądał planu”: w przebiegu 02 z 17.11 plan trzy razy nie przeszedł walidacji kodu, a krytyk ocenia tylko plan, który się uruchamia — w logach nie było tego widać, bo `LLM_CALL_START/END` trafiały do `events.jsonl` wyłącznie dla wywołań sieciowych, bez decyzji, a payload zapisywano dopiero po odpowiedzi. Zmiany:
- `core/llm_trace.py` (nowy) odpowiada za to, **co** zapisać: `start_call` (przed wywołaniem: `LLM_CALL_START` z krokiem, agentem, modelem, zadaniem i kluczami payloadu; rekord `request` z pełnym payloadem w `agent_trace.jsonl`), `finish_call` (`LLM_CALL_END` z `verdict` i `decision`; rekord `answer`; blok w `harness_process.log`; konsola z numerem kroku; telemetria), `fail_call` (`LLM_CALL_END ok=false`, rekord `error`). Dotyczy **każdego** wywołania, także symulowanych agentów.
- `core/llm.py` tylko buduje prompt, wywołuje i parsuje (`_parse_model_answer`); `core/logger.py` tylko zapisuje pliki (`log_trace`).
- Krytyk dostaje `entrypoint` także wtedy, gdy planista podał go poza blueprintem; podsumowanie decyzji krytyka pokazuje ustalenia (`BLOKUJĄCE <gdzie>: <problem>`), nie `repr` słownika.
- `scripts/analyze_run.py` liczy tylko rekordy `answer`. Test: `test_every_agent_call_is_logged_before_and_after_it_runs`.

Stan: `pytest` 215/215, `ruff` czysty. Bez commitów.

## §X.7. Poprawka planu = łatka, nie nowy plan (2026-11-18)

Przebieg na żywo 01 (qwen3.6:35b, 15:44): trzy wersje planu, za każdym razem inne moduły i inne błędy, `PLAN_REJECTED`; krytyk ani razu nie został wywołany. Uwaga użytkownika: „mamy poprawiać błędy i ogarniać co jest nie tak, a nie pisać zły plan, słuchać, że zły, i powtarzać sztuczkę, aż się odczepi”.

**Przyczyna (błąd harnessu).** `_validated_plan` wysyłał planiście „popraw te problemy, resztę zostaw i zwróć cały plan”, ale **bez jego planu** — w payloadzie był tylko prompt użytkownika i lista błędów. Model pisał więc plan od nowa z pamięci:
- próba 0: `tictac_*`, eksperyment nie importuje modułów, doctest z nieznaną nazwą;
- próba 1: to naprawione, nowy błąd (`env.reset()` w doctestach bez `_ =` — poprawka jednej linii);
- próba 2: inne moduły (`config.py`, `qlearning_agent.py`), interfejs eksperymentu zniknął → `ENTRYPOINT_NOT_PLANNED`.
Symulowany planista to maskował, bo „pamiętał” swój plan.

**Zmiana** (`orchestration/plan_spec.py`, `agent_texts.planner_patch_feedback`, `task_planner.md`):
- Planista dostaje `current_plan` (zadania, interfejsy, entrypoint, blueprint) i zwraca **łatkę**: `interfaces` (pełne źródło tylko zmienianych/dodawanych modułów), `remove_interfaces`, `entrypoint`, zmienione pola `academic_blueprint`, `tasks` tylko gdy się zmieniają. Harness scala łatkę (`_apply_patch`); reszta planu zostaje bez zmian. Problemy w informacji zwrotnej są pogrupowane po miejscu (`[moduł]`).
- **Postęp, nie losowanie:** łatka jest przyjmowana, jeśli nie wnosi nowych problemów albo naprawia ich więcej, niż wnosi (blokujące uwagi krytyka liczą się jako jedna naprawa — zmieniony plan wraca do krytyka). Inaczej plan zostaje w poprzedniej wersji, a planista dostaje listę tego, co jego łatka zepsuła. Łatka bez zmian — odrzucona.
- Krytyk ocenia daną wersję planu raz (bez ponownego wywołania LRM dla niezmienionego planu).
- Zdarzenie `PLAN_PATCHED`: `accepted`, `changed`, `fixed`, `new`, `remaining`.
- Symulowany planista poprawia łatką do `current_plan`; testy: `test_a_correction_patches_only_what_is_wrong`, `test_a_rewrite_that_trades_one_problem_for_another_is_not_applied`, `test_a_patch_may_surface_a_problem_if_it_fixes_more`.

Otwarte: limit poprawek nadal 2 (`PLANNER_SPEC_RETRIES`); do sprawdzenia na żywo, czy qwen trzyma format łatki.


---
# §XI — 2026-11-18: naprawy po benchmarku na żywo (01, qwen3.5:4b / qwen3.6:35b) — plan

Stan: **plan, do wdrożenia.** Uwaga użytkownika: „dopóki szły po kolei zadania było znośnie, były dobrze rozplanowane, działały; problemy zaczynają się przy jakichkolwiek naprawach”.

## §XI.1. Diagnoza (przebieg 01, 18:11–19:39, 316 wywołań LLM, `COMPLETED_WITH_GAPS`)

- Pierwsze podejście: 8/14 zadań przechodzi od razu. Naprawy: 33 szybkie, **6 przechodzi**; `experiment.py` ani razu w 11 zadaniach (~30 prób).
- **Rozdziały naprawiane za kod:** T14 (rozdział 6) — 21 werdyktów, w większości FAIL z winnym `qagent.py` (`BEHAVIOUR_MISMATCH`); 21 wywołań `remediation_planner` na zadanie pisarza, który nie mógł nic zmienić.
- **Przebudowa kolejki nie jest planem** (`recovery._tasks_from_audit`): audyt faktów → jedno zadanie „FIX <plik>” na plik z błędu + przeniesione zadania; bez modelu, bez diagnozy, bez listy „działa, nie ruszać”, bez historii prób i powodów odrzuceń. **Kolejność ignoruje H**: w generacjach 3 i 4 `experiment.py` naprawiany przed `env.py`/`qagent.py`/`config.py`, których używa. 4 generacje, potem stop.
- **Ewolucja praktycznie martwa:** 13 razy na bramce, architekt 2 razy (`MUTATE seed_coder` — reguła o typach struktur, nie o faktycznym problemie; `MUTATE seed_writer`). 6× `REPORT_HARNESS_BUG` = „ten sam błąd po zmianie promptu → wina harnessu” i zadanie porzucone; zgłoszenia nikt nie czyta. Odrzucone odpowiedzi (`BUILDER_ANSWER_REJECTED`, `SPEC_WRITE_REJECTED` — 66 w przebiegu) w ogóle nie trafiają do wykrywania wzorca. Jedna reguła zamyka kategorię `(agent, kategoria)` na cały przebieg, a kategorie są zgrubne (`harness`, `generic`, `pytest:assert`).

## §XI.2. Dlaczego naprawy atomowych zadań nie wychodziły (analiza po rozmowie)

- **`config.py` (T3, jedna funkcja):** opis „moduł konfiguracji” → model 4b dopisał nieplanowaną klasę `ResultsConfig` z `self` poza klasą (linia 28). Komunikat „`config.py:28:32 F821`” bez kodu i symbolu: trzy naprawy trafiły w inne miejsca (`ResultsConfig`, sygnatura `get_results_dir`).
- **`qagent.py` (T6):** plan po uwadze krytyka („deterministyczny doctest”) dał doctest z `mock.patch`, którego nie da się spełnić (`NameError` w samym przykładzie). `plan_change_guard` włącza się po dwóch takich samych błędach σ z rzędu, a budżet to 3 próby — w całym przebiegu ani razu (zero `SPEC_KEPT`/`SPEC_AMENDED`).
- **139/142 wywołań kodera na SML:** model wybierany z numeru próby (`attempt - 1`), LRM od 2, szybkich napraw 2 — eskalacja nie mogła się włączyć; licznik ginął przy każdym nowym identyfikatorze zadania.
- **Testy i eksperyment szły mimo zepsutego modułu:** gotowość liczyła „ma implementację” (`impl`), także po porażce.
- **Audytorzy LLM bez stopni:** `redteam_critic_guard` 24×FAIL/0×PASS (powtarzał prozą pytest/ruff), `code_auditor` doklejał prozę do prawdziwych błędów, `symbolic_auditor` zgłaszał brak rozdziałów 4–6 przy pisaniu rozdziału 1. Naprawiający dostawał to wszystko jako pracę.

## §XI.3. Plan (zatwierdzony 2026-11-18)

**B0. Stopnie uwag** (`orchestration/findings.py`): każda uwaga = stopień, źródło, plik, symbol, linia, treść. **BŁĄD** = deterministycznie sprawdzone (pytest, doctest z planu, ruff „nie da się uruchomić”, stub, złamana obietnica σ, zły wskaźnik, niezmierzona zadeklarowana metryka) i w zakresie zadania; **OSTRZEŻENIE** = lint mechaniczny, rozszerzenia, opinie audytorów LLM bez sprawdzalnego wskazania (redteam: tylko ostrzeżenia poza niezgodnością metryk), rady krytyka; poza zakresem — do właściciela albo wcale. Deduplikacja (plik + symbol + reguła). Raport: `errors` (do naprawy) i `warnings` (do raportu końcowego).
**B1. Błąd wskazany w kodzie:** z pliku i linii symbol (ast) i linia kodu; ruff → „`config.py › get_results_dir`, linia 28: `…`”; pytest → ostatnia ramka w workspace + ostatnia linia wyjątku; doctest → przykład, oczekiwano/wyszło albo wyjątek z miejscem; bez ramek `doctest.py` i `site-packages`, ścieżki względne.
**B2. Zakres naprawy = zepsute symbole:** zadanie „Popraw `<symbol>` w `<plik>`” + BŁĘDY; pierwotny opis jako tło (`task_context`); payload `repair_focus` (kod zepsutych symboli + σ tego, czego używają); prompt kodera: zmieniasz tylko wymienione symbole (i prywatne helpery).
**B3. Wadliwy kontrakt od razu do zmiany planu:** doctest z planu, którego wyjątek powstaje w kodzie przykładu (ostatnia ramka `<doctest …>`), → `plan_change_guard` od pierwszego wystąpienia; „ten sam błąd σ dwa razy” liczony po wierzchołku.
**B4. Eskalacja po wierzchołku:** `Vertex.failures` w H (porażka weryfikacji i odrzucona odpowiedź), przez zadania i generacje; SML do pierwszej porażki, LRM od drugiej porażki wierzchołka.
**A. Porażka zamraża zależne, potem przeplanowanie fragmentu:** stan `failed`; gotowość: moduł czeka na producentów nie-`failed`, test czeka na `verified` testowanego modułu, eksperyment na swoje moduły, rozdział na zielone dane; niezależne zadania idą dalej; gdy nic nie jest gotowe, a są `failed` — akta (`orchestration/repair_dossier.py`) + planista (LRM, łatki z §X.7) → nowe zadania dla wierzchołków `failed` (opcjonalnie zmiana interfejsu, walidowana jak plan), kolejność z ≺; stop po dwóch przeplanowaniach bez wzrostu `verified`. Mechaniczna kolejka zostaje tylko dla bramki końcowej (rozdziały, PDF, wskaźniki).
**Potem:** przebieg na żywo 01 (porównanie z §XI.1), następnie **C** (ewolucja: rejestr z odrzuceniami i kategoriami z B0, reguła bez efektu wraca do architekta, `REPORT_HARNESS_BUG` do akt).

## §XI.4. Wdrożono (2026-11-18, bez uruchamiania testów — na prośbę użytkownika)

- **B0** (`verification.py`): uwagi `code_auditor`, `symbolic_auditor`, `redteam_critic_guard` to ostrzeżenia (`report.warnings`); bramka końcowa blokuje kod, wskaźniki i zadeklarowane metryki, których brak w wynikach (te idą do pliku punktu wejścia). `VERDICT` ma `errors` i `warnings`.
- **B1** (`hypergraph/oracles.py`, `orchestration/findings.py`): doctesty z planu raportowane per przykład (symbol, oczekiwano/wyszło albo wyjątek z plikiem, funkcją, linią i kodem); ruff i pytest zamieniane na „plik > symbol, linia: `kod` -- błąd”.
- **B2** (`repair.py`, `agent_texts.focused_repair_description`, `seed_coder.md`): szybka naprawa = „Fix `<symbole>` in `<plik>`” + uwagi; `task.repair_focus` (kod tych symboli), `task.task_context` (pierwotny opis).
- **B3** (`oracles.SPEC_EXAMPLE_INVALID`, `plan_change.py`): przykład z planu, który sam rzuca `NameError`/`SyntaxError` (bez wcześniejszej porażki w tym docstringu) → `plan_change_guard` od pierwszego wystąpienia.
- **B4** (`Vertex.failures`, `spec_gate._remember_verdict`, `building.py`, `repair.py`, `orchestrator._execute_task`): porażki i odrzucone odpowiedzi liczone na wierzchołku; model z `select_model_tier(failures wierzchołka)` — LRM od 2. porażki, także w nowych zadaniach.
- **A** (`hypergraph/schedule.readiness`, `orchestration/fragment_replan.py`, `orchestrator.run`/`_defend`): stan `failed`; moduł czeka na producentów nie-`failed`, test na `verified` modułu, rozdział na nie-`failed` członków; zadanie padłe z winy innego wierzchołka → `WAITING` (`TASK_DEFERRED`); po kolejce `_replan_failed` (zdarzenie `REPLANNED`), porażka kodu na bramce końcowej → przeplanowanie zamiast napraw pisarza; koniec po 2 przeplanowaniach bez nowego `verified` albo po 6 (`REPLAN_EXHAUSTED`).
- Symulowany planista odpowiada na `repair_dossier` (jedno zadanie na nieudany wierzchołek).

Niezweryfikowane: pełny `pytest` i przebieg na mocku/żywo nie były uruchamiane. Spodziewane do dostosowania testy: gotowość testów (czekają na `verified` modułu), oczekiwania co do redteam/Gate 3 i treści `BEHAVIOUR_MISMATCH`, cykle napraw w testach benchmarków (`architecture_cycles`).


---
# §XII — 2026-11-19: Audyt IX — benchmarki 19.11 (qwen3.5:4b / qwen3.6:35b)

Uwaga użytkownika: „zbyt agresywnie odrzucamy, wszystko zbyt agresywnie odrzucamy — plan nie przeszedł mnóstwo razy, a pojedyncze zadania ani razu skutecznej naprawy”.

## §XII.1. Przebieg

| zadanie | wynik | LLM |
|---|---|---|
| 01 rl_tictactoe | plan przeszedł; 4 DONE, 5 FAILED, 1 przeplanowanie; **CRASHED** (`TimeoutExpired` w ewolucji) | 56 wywołań, 37 min (LRM 78%) |
| 02 ml_anomaly_detection | **PLAN_REJECTED** po 6 łatkach | 11 wywołań, 12 min (LRM 100%) |
| 03 graph_pathfinding | **PLAN_REJECTED** po 5 łatkach | 12 wywołań, 10 min (LRM 100%) |
| 04 federated_learning | nie uruchomione (logi z 18.11) | — |

## §XII.2. Plan: krytyk nie zbiega się (02, 03)

- Blokady statyczne (kod planu) naprawione w 1–2 łatkach. Potem w każdej rundzie krytyka `PLAN_PATCHED fixed=[] new=[]`, a kolejny przegląd zwraca **~3 nowe** blokady → licznik blokad stoi → `NO_PROGRESS_LIMIT` → `PLAN_REJECTED`.
- **Przyczyna — komunikacja, nie zakres przeglądu.** Uwaga krytyka ma `fix`, ale lokalny: jedno miejsce, bez tego, co musi zmienić się razem z nim. Planista łata to miejsce; następny (całościowy) przegląd znajduje skutki tej łatki:
  - 03: „usuń `END_POS`, licz koniec dynamicznie” → „`START_POS` sprzeczny z T3” → „po usunięciu `END_POS` brak mechanizmu wyboru celu” → „`GridMap.create` bez jawnego źródła losowości” — cztery rundy jednej zmiany.
  - 02: „doctest `inject_anomalies`: dodaj seed do sygnatury, albo `np.random.seed`… *Better:* usuń doctest” — **schody wariantów** zamiast decyzji; planista dodał `seed=42`, następna runda zgłasza błąd w tym nowym kodzie. To samo z AUC (dodane do `metrics` → nowa blokada w doctestcie `compute_metrics`) i z `plot_results` (łatka wprowadziła doctest z nieistniejącą zmienną `p`).
- Planista **nie dostaje ostrzeżeń**: `planner_patch_feedback(blockers, rejected_patch, warnings)` wywoływane bez `warnings` (`plan_spec._validated_plan`); część uwag pobocznych wraca w następnej rundzie jako blokady.
- Krytyk **nie zna historii planu** — nie wie, co i dlaczego zmieniono, więc skutek własnej wcześniejszej rady ocenia jak nowy błąd.
- Poboczne: `_is_proven_blocker` sprawdza tylko, czy `where` zawiera nazwę z planu (spełnia to prawie każda uwaga); krytyk łamie własne „HARNESS RULES” (stałe w `config.py`, nowe zadania, `paper.tex` vs `thesis.md`). Nie ruszane w tym kroku.

**Odrzucone:** „po pierwszej rundzie krytyk sprawdza tylko swoje wcześniejsze blokady” — użytkownik: ocena planu ma być **zawsze całościowa**.

## §XII.3. Naprawy zadań: odrzucamy to, czego nie da się naprawić (01)

- **R1. Zły test → wina kodu.** `ttt_agent.py` `verified` wobec σ; świeży test testera `assert abs(q_vals[a]) > 0.5` po jednej aktualizacji z lr=0.1 (wynik 0.1 — sprawdzone pytestem: `assert 0.1 > 0.5`). `_pytest_culprits` każdą asercję przypisuje kodowi → 3 naprawy SML, `failed`, przeplanowanie (LRM) i 3 kolejne naprawy — bez szans. Koder w odpowiedzi sam pisał, że trzeba poprawić asercję testu. (14.11: „zawsze tester”, dziś: „zawsze kod” — obie reguły sztywne.)
- **R2. Sprzeczny komunikat dla pisarza.** Rozdziały 1–3: 12× „CSV file 'ttt_results' does not exist”. Komunikat każe wybrać cel z `available_csv_columns`, a ta lista jest pusta (`[]` we wszystkich 17 wywołaniach — eksperyment jeszcze nie działał). Model wymyśla nazwę CSV.
- **R3. Odrzucenia formatu zjadają próby:** `files` jako słownik (pole „dozwolone”, zły kształt), edycja `__all__` zawierająca nazwy innych symboli; doctest planu `b.reset()` bez oczekiwanego wyniku, gdy `reset` zwraca `self` (`SPEC_AMENDED` go nie usunął, dopiero przeplanowanie).
- **R4. Crash:** `sandbox_verifier._run_sample` (`subprocess.run(..., timeout=15)`) — `TimeoutExpired` kandydata na narzędzie z ewolucji nie jest łapany i kończy cały przebieg (nawrót klasy błędu z Audytu III).

## §XII.4. Plan (zatwierdzony 2026-11-19: P1–P3)

**P1. Format uwagi krytyka** (`plan_critic_guard.md`): `fix` = **jedna decyzja — najlepsza i najbardziej prawdopodobna**, bez wariantów i schodów („albo…”, „better…”, „if…, otherwise…”); nowe pole `affects`: każde inne miejsce planu (moduł/symbol, doctest, zadanie, pole blueprintu), które musi zmienić się razem z poprawką, i co ma się w nim znaleźć — poprawka ma być spójna w całym planie. Przegląd zostaje całościowy.
**P2. Feedback dla planisty** (`agent_texts.planner_patch_feedback`, `critic_finding`): blokada razem z `affects` i poleceniem „zmień wszystkie wymienione miejsca w tej samej łatce”; nowy kod w łatce podlega tym samym regułom co plan (deterministyczne doctesty, nazwy z interfejsów); ostrzeżenia przekazywane (naprawa przeoczenia w `_validated_plan`).
**P3. Historia jako kontekst krytyka:** poprzednie rundy (uwagi + co planista zmienił) w ładunku krytyka — tylko po to, by rozumiał podjęte decyzje i nie odwracał ich bez powodu; zakres oceny bez zmian (cały plan).
**R1–R4:** diagnoza powyżej, do decyzji użytkownika.

## §XII.5. Wdrożono P1–P3 (2026-11-19)

- **P1** (`plan_critic_guard.md`): sekcja „HOW TO WRITE THE FIX” — jedna decyzja (najlepsza, najbardziej prawdopodobna; bez „albo / if…otherwise / better”), prześledzenie zależności zmienianego elementu, pole `affects: [{where, change}]`; kod w poprawce podlega regułom planu.
- **P2** (`agent_texts.critic_finding`, `planner_patch_feedback`; `plan_spec._affects`): blokada niesie „Change together: [miejsce] zmiana; …”, planista ma zmienić wszystkie miejsca w tej samej łatce; ostrzeżenia trafiają do planisty (wcześniej gubione w `_validated_plan`).
- **P3** (`plan_spec._validated_plan`, `_plan_review`): `review_history` w ładunku krytyka — po każdej łatce `{round, blockers, planner_changed}`; prompt: historia to kontekst, przegląd zawsze całego planu, bez odwracania wcześniejszych poprawek bez powodu.
- Test: `test_plan_spec_validation.py::test_critic_fix_reaches_planner_with_affected_places_warnings_and_history`. Pełny pytest 249/250 (jedyna porażka `test_no_empty_files_in_repository` — puste pliki w `viewer/node_modules`, niezwiązane), ruff czysty.
- Niezmierzone na żywo: kolejny krok — przebieg 02 i 03, porównanie liczby rund krytyka i `fixed`/`new` w `PLAN_PATCHED` z §XII.2.

---
# §XIII — 2026-11-19: Audyt X — wymuszona architektura i sprzeczne instrukcje

Zasada (użytkownik, 2026-11-19, wiążąca): **system sam wybiera architekturę**; harness nie wymusza gotowych plików ani struktury (typu `core.py`, `config.py`, `plot_results.py`, 6 rozdziałów). Prompty i kod nie mogą sobie przeczyć. Punkt wyjścia: §XII — krytyk blokował brak zadania rozdziału, które harness i tak dopisuje sam.

## §XIII.1. Wymuszona architektura w kodzie

| # | miejsce | co wymusza | skutek / dowód |
|---|---|---|---|
| F1 | `hypergraph/build.py:15` `RESULTS_FILE = "results.csv"` (+ `factual_audit`, `thesis_publisher`, `template_manager`, `runner`, `EXPERIMENT_NO_RESULTS`) | plik wyników w korzeniu o stałej nazwie; **nikt nie mówi o tym planiście** (prompt: „file names are yours”) | 01 (19.11): planista wybrał `results/experiment_results.csv` → rozdziały 4–6 `WAITING` „results.csv: the experiment has not produced current results” do końca; przeplanowanie odrzuciło `results/experiment_results.csv` jako „not in the plan” |
| F2 | `thesis_publisher.py:581`, `write_gate.py:79,97,317`, `experiment_runner` (import `plot_results`), prompty | moduł wykresów nazwany `plot_results.py` z `generate_plots(output_dir)` | nazwa pliku narzucona; `ENTRYPOINT_DOES_NOT_USE` ma dla niego wyjątek |
| F3 | `tools/planning/research_recon.py::_detect_domain_profile` | **zaszyte profile benchmarków** (01–04 po słowach z promptu): dziedzina, `algorithm_focus`, metody bazowe, metryki, rozdziały z `core.py`/`config.py`/`test_core.py` | listy metodologii już zerowane w `scout_domain_conventions` (martwe dane, ~150 linii), ale `domain` i `algorithm_focus` nadal trafiają do planisty (`domain_context`) i do ToC — harness „zna” odpowiedzi benchmarków |
| F4 | `research_recon.synthesize_table_of_contents` (zapas, gdy plan nie ma `planned_chapters`) | stałe 6 rozdziałów z `config.py`, `core.py`, `test_core.py`, `target_node: "v4"` (rola starej macierzy, usuniętej w §X) | martwa ścieżka zapasowa ze starą architekturą |
| F5 | `experiment_runner._CONVENTION_ENTRY_FILES` (`core.py`, `main.py`, `train.py`, …) | zgadywanie punktu wejścia po nazwie, gdy plan go nie deklaruje | plan bez punktu wejścia i tak nie przechodzi (`NO_ENTRYPOINT` w `validate.py:240`); ścieżka zgadywania to relikt |
| F6 | `plan_healing._insert_missing_chapters` (`range(1, 7)`, `MISSING_CHAPTER_TASK`, plastry 1–2 / 3–4 / 5+) | kanoniczne 6 rozdziałów, gdy brak tytułów; pozycja rozdziału wg numeru | uzupełnianie brakującego zadania rozdziału jest OK (to nie architektura), ale numeracja 1–6 jako domyślna to wymuszona struktura |

## §XIII.2. Sprzeczne instrukcje (prompt ↔ prompt, prompt ↔ kod)

| # | sprzeczność |
|---|---|
| S1 | `plan_critic_guard.md`: brak zadania rozdziału = blokada; **harness sam dopisuje** brakujące zadania rozdziałów (`_insert_missing_chapters`, po walidacji). Do tego w tym samym prompcie „No task proliferation: do not ask to add T15”. 02 i 03: 3 rundy krytyka na tym. |
| S2 | `task_planner.md`: „You design the project yourself: its modules and file names… Nothing in this prompt prescribes them” ↔ ten sam prompt: „put the configuration constants in their own module and the entrypoint in an experiment module”, „`plot_results.py`”, „chapters 1–2 / 3–4 / 5–6”, przykład z `<config_module>.py`. `seed_coder.md`: „separate configuration, the proposed method, the baseline and the experiment”. |
| S3 | `plan_critic_guard.md` HARNESS RULES: „Seeds or hyperparameters belong in `config.py`” — krytyk w 03 zablokował stałe w `experiment.py` („The harness requires…”). Intencją reguły był tylko zakaz argumentów punktu wejścia. Pkt 1 „WHAT TO CHECK”: „A config module that also holds the whole experiment logic” zakłada istnienie modułu config. |
| S4 | `task_planner.md` §5: „find its cause … at the place named in brackets, and **change only that**” ↔ feedback §XII: „Change together: apply the fix and every listed change”. |
| S5 | `task_planner.md` §5: „`tasks` (the whole list) only if the tasks change” ↔ `agent_texts.planner_patch_feedback`: „`tasks` as a dict mapping only the changed `task_id`… do NOT add, remove”. |
| S6 | `task_planner.md`: „a plan still blocked after **two corrections** stops the run” — nieaktualne (budżety 4/4, maks. 6 łatek, stop po 2 łatkach bez postępu). |
| S7 | Wynik eksperymentu: planista nic nie wie o pliku ani formacie wyników; `seed_coder.md` każe pisać „tidy CSV `method,metric,value`” do nienazwanego „results file”; harness czeka na `results.csv` w korzeniu (F1). Interfejs `run_experiment` pisze planista (docstring „Saves … CSV in OUTPUT_DIR”), koder ma go przestrzegać → trzy źródła, trzy różne odpowiedzi. |
| S8 | `seed_coder.md`: „If a test looks wrong to you, say so in `summary` instead of rewriting it” — harness nie czyta `summary` przy ustalaniu winnego (§XII R1: koder napisał, że test jest zły; naprawy dalej szły do kodu). |
| S9 | `seed_coder.md`: „Skeleton first” / „Form A … and the skeleton” — nie ma już zadania szkieletu (stuby pisze harness, §VII.13). |

## §XIII.3. Co zostaje jako kontrakt harnessu (nie architektura)

`thesis.md` (jeden dokument), testy `tests/test_<moduł>.py`, punkt wejścia bez argumentów **deklarowany w planie**, ustawienia jako nazwane stałe na poziomie modułu (żeby praca mogła je wskazać `\ref_ast`) — **ale w module, który wybierze planista**.

## §XIII.4. Propozycja

- **P1 (prompty, bez decyzji projektowych):** S1 (krytyk: brakujące zadanie rozdziału nie jest blokadą — harness je dopisuje), S3 (reguła tylko o argumentach punktu wejścia), S4 (planista: zmień miejsce z uwagi **i** wszystkie z „Change together”), S5 (jeden format łatki `tasks` — słownik, jak w feedbacku i w `_apply_patch`), S6 (bez liczby poprawek), S9 (bez „skeleton”), S2 w części „config module” → „named module-level constants in a module you choose”, numeracja rozdziałów w przyrostach → „chapters that need …”.
- **P2 (kod, decyzja):** F1+S7 — plik wyników deklarowany w planie (`academic_blueprint.results_file`, obok `entrypoint` i `metrics`), H i bramki biorą go z planu; format tidy CSV mówiony planiście i koderowi tak samo. F2 — analogicznie deklarowane wykresy (`plots: path.py:function`) albo wykresy robi sam punkt wejścia.
- **P3 (usunięcie):** F3 (profile benchmarków — zostaje tylko wyszukiwanie literatury), F4 (ToC zapasowy → brak `planned_chapters` = blokada planu), F5 (zgadywanie punktu wejścia), F6 (domyślne 1–6).
- **P4:** S8 łączy się z §XII R1 (winny przy asercji).

## §XIII.5. Wdrożono P1 (2026-11-19)

- `plan_critic_guard.md`: reguła punktu wejścia tylko o argumentach (ustawienia = nazwane stałe; który moduł — wybór planisty, krytyk nie żąda nazw plików); „Chapter tasks” w HARNESS RULES (harness dopisuje brakujące zadania rozdziałów — nigdy nie zgłaszać); z blokad usunięty brak zadania rozdziału i „config module” z pkt 1 (S1, S3).
- `task_planner.md`: przyrosty bez numerów rozdziałów i bez nazwy `plot_results.py` (odsyłacz do kontraktów); ustawienia jako nazwane stałe w module wybranym przez planistę (2 miejsca); bez „two corrections”; poprawka = miejsce z uwagi + „Change together”; `tasks` w łatce jako słownik, dodanie/usunięcie zadania = cała lista (S2, S4–S6).
- `agent_texts.planner_patch_feedback`: ta sama zasada `tasks` co w prompcie i w `_apply_patch` (S5).
- `seed_coder.md`: bez „Skeleton first” i „the skeleton” w Form A; architektura z planu, nie „separate configuration…”; ustawienia = stałe z interfejsów (S2, S9). `seed_tester.md`, `prompt_consolidator.md`: „declared seed constant” zamiast „configuration module”.
- Test `tests/test_prompt_consistency.py` (żaden prompt nie wymusza `core.py`/`config.py`/„the configuration module”/„Skeleton first”; krytyk nie blokuje zadań rozdziałów; zasady łatki zgodne w prompcie i feedbacku). Pełny pytest: 252/253 (znana porażka `node_modules`), ruff czysty.
- `plot_results.py` zostaje w „Harness contracts” planisty, w HARNESS RULES krytyka i w `seed_coder.md`, bo kod nadal go wymaga — do decyzji P2.

## §XIII.6. Decyzje (2026-11-19)

- **F1 / S7 — `results.csv` zostaje wymagane** (użytkownik: „tam trzymamy wskaźniki, więc to musi być hardcode”). To kontrakt harnessu jak `thesis.md`, więc **mówimy o nim wprost** planiście, koderowi i krytykowi: punkt wejścia zapisuje `results.csv` w korzeniu workspace, wiersze tidy `method,metric,value` (opcjonalnie `std_dev,n_runs`), metryki z `metrics`. Plan ma tylko te dane wyjściowe; podkatalog i inna nazwa = błąd planu.
- **F2 — wykresy deklarowane w planie:** opcjonalne `academic_blueprint.plots = "<path>.py:<function>"`, wywoływane przez harness po eksperymencie **bez argumentów** (jak punkt wejścia). Walidacja jak punktu wejścia (`PLOTS_NOT_PLANNED`, `PLOTS_NOT_DECLARED`, `PLOTS_HAS_ARGUMENTS`); wyjątek w `ENTRYPOINT_DOES_NOT_USE`, członek C worka R, cel naprawy rysunków, oczekujące w audycie faktów, runner i publikacja — z deklaracji, nie z nazwy `plot_results.py` / symbolu `generate_plots`.
- **F3–F6** — wyjaśnione użytkownikowi, czekają na decyzję.

## §XIII.7. Wdrożono F1/F2 (2026-11-19)

- **F2 — `plots` z planu:** `validate.code_violations(…, plots)` (wspólny `_declared_call` dla punktu wejścia i wykresów: `*_NOT_PLANNED`, `*_NOT_DECLARED`, `*_HAS_ARGUMENTS`; wyjątek w `ENTRYPOINT_DOES_NOT_USE` po deklaracji, nie po symbolu `generate_plots`); `build_from_plan(…, plots)` → członek C worka R i `R:run.spec["plots"]`; `Hypergraph.plots()`; `routing._repair_target` (rysunek → moduł `plots`), `factual_audit` (oczekujące), `context` (`experiment.plots` dla kodera); `experiment_runner` (`ADK_PLOTS`, wywołanie bez argumentów po udanym eksperymencie, zamiast `find_spec("plot_results")`); `thesis_publisher` i `benchmarks/runner` przekazują deklarację (usunięty zapas uruchamiający `plot_results.py` po nazwie); `write_gate`: brak nazwy pliku w `test_code`/`plot_script` = cel zadania (usunięte domyślne `test_core.py`, `plot_results.py`); symulowany planista deklaruje `plots`.
- **F1 — `results.csv` jako jawny kontrakt** w `task_planner.md` (kontrakty + `metrics`), `plan_critic_guard.md` (HARNESS RULES: zapis gdzie indziej = blokada, sama nazwa nigdy) i `seed_coder.md` (Results Format). Kod bez zmian (`RESULTS_FILE`).
- Testy: `test_audit_vii::test_declared_plots_module_is_not_required_to_be_imported_by_the_experiment`, `test_root_causes_1115::test_the_experiment_runs_the_declared_plots_from_src`, `test_prompt_consistency::test_results_file_is_a_stated_contract_and_figures_are_declared`; dostosowane: `test_audit_v_fixes`, `test_environment_and_benchmarks`, fikstura `tests/_plans.with_plan(plots=)`. Pełny pytest 253/254 (znana porażka `node_modules`), ruff czysty.

## §XIII.8. Zasada: kod w dowolnych plikach, produkty stałe (2026-11-19)

Użytkownik: „kod może się wykonywać w dowolnych plikach, ale rzeczy stałe muszą być — plik `results.csv` i generowanie wykresów — żeby nie narzucać dodatkowych problemów”.

- Planista wybiera moduły, nazwy i podział kodu. Harness wymaga tylko dwóch produktów: `results.csv` w korzeniu workspace (punkt wejścia) i wykresów w `figures/` z funkcji zadeklarowanej w `academic_blueprint.plots` (dowolny moduł, dowolna nazwa, wywołanie bez argumentów).
- `plots` jest **wymagane**: plan bez niego → blokada statyczna `PLAN_WITHOUT_PLOTS` (`plan_spec._static_blockers`, tekst w `agent_texts`), jak brak punktu wejścia. `plots` czytane jak `entrypoint` (blueprint albo poziom główny planu; `planning` przenosi je do blueprintu).
- Prompty: `task_planner.md` (`plots` required), `seed_coder.md` (bez „if the plan declares figures”).
- Mocki: scenariusz `default` ma skrypt wykresów; zadanie wykresów symulowanego planisty = `T_PLOT` (wcześniej kolidowało z `T4`). Fixtury testów deklarują `plots` (`tests/_plans.SPEC`, `_base_plan`, `_PLAN`, plany w `test_audit_vi`); liczby zadań w `test_layer1`, `test_layer4_and_orchestrator` +1.
- Test: `test_plan_spec_validation::test_a_plan_without_declared_figures_goes_back_to_the_planner`. Pełny pytest 254/255 (znana porażka `node_modules`), ruff czysty.
- F3–F6 (profile benchmarków, zapasowy ToC, zgadywanie punktu wejścia, domyślne rozdziały 1–6) — nadal do decyzji; wszystkie są sprzeczne z tą zasadą.

## §XIII.9. Decyzja (2026-11-19): usunąć F3–F6

Użytkownik zatwierdził usunięcie: profili benchmarków (`research_recon._detect_domain_profile`, zostaje wyszukiwanie literatury), zapasowego spisu treści (`synthesize_table_of_contents`; brak `planned_chapters` = błąd planu), zgadywania punktu wejścia po nazwie (`experiment_runner._CONVENTION_ENTRY_FILES` i odpowiednik w skrypcie) i domyślnych rozdziałów 1–6 (`plan_healing._insert_missing_chapters` uzupełnia tylko rozdziały zadeklarowane w planie).

## §XIII.10. Wdrożono F3–F6 (2026-11-19)

- **F3:** `research_recon.py` 493 → 66 linii: tylko wyszukiwanie literatury (`scout_domain_conventions`: routing badań wg stopnia, cytaty, BibTeX). Usunięte `_detect_domain_profile` (zaszyte profile 01–04), `_EMPTY_PROFILE`, `_METHODOLOGY_KEYS` i klucze `task_key`, `domain`, `algorithm_focus`, `canonical_baselines`, `standard_metrics`, `standard_datasets_or_environments`, `common_structural_patterns`. `planning.domain_context` = tylko rozpoznany typ pracy i szablon; tytuł bazowy = prompt.
- **F4:** usunięte `synthesize_table_of_contents` (6 rozdziałów z `config.py`/`core.py`/`test_core.py`, `target_node: "v4"`). Plan piszący pracę (`include_docs`) bez `planned_chapters` → blokada statyczna `PLAN_WITHOUT_CHAPTERS` (`plan_spec._static_blockers(…, need_chapters)`, przekazywane też do częściowego przyjmowania łatek).
- **F5:** `experiment_runner`: usunięte `_CONVENTION_ENTRY_FILES` i zgadywanie modułów/funkcji w skrypcie; bez zadeklarowanego punktu wejścia nic się nie uruchamia.
- **F6:** rozdziały tylko z planu: `plan_healing._insert_missing_chapters` (bez `range(1, 7)`, bez `MISSING_CHAPTER_TASK`, bez słów kanonicznych `_CHAPTER_WORDS`; pozycja: rozdział o wynikach — `hypergraph.build.RESULTS_WORDS` — na koniec, inny przed implementacją; badacz dla rozdziału literatury po tytule), `factual_audit` (`_expected_chapters` → `{numer: tytuł}` z planu, bez domyślnych sześciu; `thesis_missing_chapters` dopasowuje nagłówek bez numeru po tytule planu zamiast `_CHAPTER_HEADING_WORDS`), naprawy bramki 3 (`common._missing_chapter_tasks(…, chapter_titles)` z tytułami planu zamiast `CHAPTER_REPAIR`), etykiety brakujących rozdziałów z planu (usunięte `agent_texts.CHAPTER_LABELS`). Nowy helper `PlanHealingMixin._planned_chapter_titles`.
- Testy dostosowane (plany deklarują rozdziały; runner i publikacja dostają punkt wejścia; testy rekonesansu sprawdzają brak kluczy projektu; leczenie planu bez rozdziałów nic nie dopisuje). Pełny pytest 254/255 (znana porażka `node_modules`), ruff czysty.

## §XII.6. Decyzje (2026-11-19)

- **R2 — robimy:** komunikat dla pisarza o wskaźnikach nie może kazać wybierać z pustej listy; gdy wyników jeszcze nie ma, mówi wprost: bez `\ref_csv`, metryki słowami.
- **R3 — robimy:** odpowiedź w złym kształcie, którą da się jednoznacznie znormalizować (np. `files` jako słownik ścieżka → treść, `__all__` w edycji symbolu), jest przyjmowana zamiast zużywać próbę naprawy.
- **R4 — robimy:** dłuższy limit czasu sprawdzania kandydata na narzędzie i `TimeoutExpired` = kandydat odrzucony, nigdy crash przebiegu.
- R1 — bez decyzji.

## §XII.7. Wdrożono R2–R4 (2026-11-19)

- **R2** (`tools/verification/ref_compiler.py`): brak pliku dla `\ref_csv` → gdy nie ma jeszcze `results.csv`: jeden komunikat „No results exist yet… Remove every `\ref_csv{...}`, describe the planned metrics in words; cite settings with `\ref_ast`”; gdy wyniki są, a nazwa pliku zła: „write `\ref_csv{results.csv:<kolumna>}`”. Wskaźnik bez dwukropka wskazuje właściwą listę (`available_csv_columns` albo `available_ast_symbols`), nie obie. Błędy deduplikowane (wcześniej jeden komunikat na każdy wskaźnik).
- **R3:** `common._normalized_files` (przeniesione z `write_gate` razem z płaskim `{filename, content}`): `files` jako `{ścieżka: treść}` albo pojedynczy `{filename, content}` → lista. `ast_editor.split_existing_symbols`: edycja symbolu najwyższego poziomu, której kod zawiera kilka symboli **już istniejących** w pliku, idzie jako osobne edycje (importy z pierwszą; bez rozbijania przy dekoratorach); nowa nazwa przy okazji nadal odrzucana (X3).
- **R4** (`tools/evolution/sandbox_verifier.py`): `SAMPLE_TIMEOUT_S` 15 → 60 s; `TimeoutExpired` = kandydat `REJECTED` („did not finish on a sample within …”), nigdy wyjątek przebiegu.
- Testy: `tests/test_audit_xii.py` (6). Pełny pytest 259/261 — dwie porażki higieny to pliki w `viewer/node_modules` (puste / same białe znaki), niezwiązane; ruff czysty; `write_gate.py` 397 linii.
- Otwarte: **R1** (winny przy asercji, gdy moduł `verified` wobec σ, a pada świeży test).

---
# §XIV — 2026-11-19: czy plan i naprawy przestaną się kręcić — krytyczna ocena i triaż przed naprawą

## §XIV.1. Ocena (przed przebiegiem na żywo)

- **Plan:** zniknęły klasy fałszywych blokad z 02/03 (rozdziały, `config.py`, nazwy plików); `affects` + jedna decyzja skracają lawiny, ale to prośba w prompcie. Zostaje: krytyk blokuje **zgadywaniem wyniku doctestu** (≈ połowa blokad 02/03: „float jest kruchy”, „might block paths”, „not blocking per se”), choć harness wykonuje przykłady deterministycznie (`BEHAVIOUR_MISMATCH`, `SPEC_EXAMPLE_INVALID` → kontrolowana zmiana planu); postęp mierzony liczbą blokad.
- **Naprawy:** (1) R1 — zły test obwinia zweryfikowany moduł: 2 szybkie naprawy, `failed`, przeplanowanie, kolejne naprawy LRM, ciągle `0.1 > 0.5`; (2) brak stopu przy identycznym błędzie (01: T1 i T2 po 3× ten sam błąd); (3) `summary` autora („test jest zły”) nieczytane.
- Pomysł użytkownika: trzeźwa ocena „czy to w ogóle da się tu naprawić”. Przyjęte jako **triaż przed naprawą**: najpierw reguły deterministyczne; LLM (`remediation_planner` z werdyktem FIX_HERE / FIX_ELSEWHERE / SPEC_WRONG / NOT_FIXABLE) dopiero, gdy przebieg pokaże przypadki, których reguły nie rozstrzygają. Brakujący producent/plik jest blokowany wcześniej przez gotowość wierzchołków; złego testu i złego przykładu nie da się zablokować z góry.

## §XIV.2. Plan (zatwierdzony 2026-11-19)

- **Q1:** uwaga krytyka ma `category` (`experiment` / `interfaces` / `doctest` / `tasks` / `scope`); `doctest` (przewidywanie wyniku przykładu) zawsze ostrzeżenie — harness sprawdza przykłady na kodzie. Prompt: blokada tylko dla pewnej awarii, nie „might/could/fragile”.
- **Q2 (R1):** asercja widoczna tylko w ramce testu → winny jest **niezweryfikowany** z pary: moduł `verified` + test niezweryfikowany → test (naprawa u autora testu, z informacją, że moduł spełnia przykłady specyfikacji); w przeciwnym razie moduł (jak dotąd).
- **Q3:** szybka naprawa, po której sygnatura błędu (`_issue_signature`) jest identyczna jak przed nią → koniec szybkich napraw u tego autora, od razu pełny cykl (planer naprawczy); zdarzenie `REPAIR_SAME_ERROR`.


## §XIV.3. Wdrożono Q1–Q3 (2026-11-19)

- **Q1** (`plan_critic_guard.md`, `plan_spec._plan_review`): uwaga ma `category`; `doctest` nigdy nie blokuje (harness odrzuca ją deterministycznie, niezależnie od `blocking`); blokada tylko dla pewnej awarii (pkt 1 i 3 „WHAT TO CHECK”), „might/could/fragile” = ostrzeżenie.
- **Q2** (`failure_attribution._suspect_test`, `verification.py`, `repair.py`, `agent_texts.test_contradicts_verified_module`): asercja tylko w ramce testu → winny jest niezweryfikowany z pary; moduł `verified` + test niezweryfikowany → naprawa u autora testu z informacją, że moduł spełnia przykłady specyfikacji („fix the test; change nothing in the module”). Moduł zmieniony po weryfikacji albo oba zweryfikowane → moduł (jak dotąd). Ponieważ test czeka na `verified` swojego modułu, w zadaniu testu podejrzany jest zawsze najpierw test.
- **Q3** (`repair.py`): odcisk błędu (`_issue_signature` — plik:reguła, niezależny od linii i nazw) po szybkiej naprawie identyczny jak przed nią → `REPAIR_SAME_ERROR`, koniec szybkich napraw; przy znanym winnym to od razu `failed` i przeplanowanie fragmentu (LRM, akta napraw), przy nieznanym — cykl planera naprawczego.
- Testy: `tests/test_audit_xiv.py` (3); zmienione oczekiwania: `test_audit_vi::test_a9…` (jedna próba zamiast dwóch identycznych), `test_layer4_and_orchestrator::test_evolution_waits_for_a_pattern_across_tasks`. Pełny pytest 262/264 (dwie porażki higieny: pliki w `viewer/node_modules`), ruff czysty; `verification.py` 394, `repair.py` 374 linie.
- Do pomiaru na żywo: liczba rund krytyka i `fixed`/`new` w `PLAN_PATCHED`; liczba szybkich napraw na zadanie, `REPAIR_SAME_ERROR`, naprawy kierowane do testera. Triaż LLM (`remediation_planner`: FIX_HERE / FIX_ELSEWHERE / SPEC_WRONG / NOT_FIXABLE) — dopiero gdy przebieg pokaże przypadki, których reguły nie rozstrzygają.


---
# §XV — 2026-11-21: Audyt XI — benchmarki 20.11 (commit `978e05b`): 1 plan z 4, a i on bez końca

**Przebieg:** ollama, SML `qwen3.5:4b`, LRM `qwen3.6:35b`; 57 wywołań, 47 min. Logi: `adk/workspace/benchmarks/<zadanie>/logs/` (`events.jsonl`, `llm_interactions.jsonl`).

| zadanie | wynik | rundy planu | gdzie padło |
|---|---|---|---|
| 01 rl_tictactoe | `PLAN_REJECTED` | 4 (3 łatki) | jeden `DOCTEST_DISCARDS_RETURN` |
| 02 ml_anomaly | `COMPLETED_WITH_GAPS` | 2 | 11 DONE, 5 FAILED; `RUN_STOPPED` „przeplanowanie bez postępu” na `src/experiment_runner.py` |
| 03 graph_pathfinding | `PLAN_REJECTED` | 5 | `g` w opisie zadania + blokady krytyka |
| 04 federated | `PLAN_REJECTED` | 5 | `torch` (niezainstalowany) |

## §XV.1. Plan — dlaczego 3/4 odrzucone

- **P1. Planista nie zna środowiska.** `available_packages` trafia tylko do builderów (`building.py:116`); payload planisty (`planning._plan_phase`) go nie ma. 04 zaprojektowało wszystko na `torch` (`torch.nn.Module` w adnotacjach) → `PACKAGE_UNAVAILABLE` / `STUB_DOES_NOT_IMPORT` przez 5 rund.
- **P2. Planista nie widzi istniejącego kodu (03, brownfield).** Runner wkłada `config.py` i `core.py` (`inputs.PATHFINDING_BASELINE_*`), prompt każe „przeczytać je”, ale payload planisty nie zawiera żadnego pliku workspace'u. Krytyk słusznie żądał „importuj istniejący baseline”, planista nie wiedział, że istnieje. Do tego `_build_project_hypergraph` zapisuje stuby dla **każdego** modułu z `interfaces` przez `_materialize_workspace_artifact` bez sprawdzenia, czy plik istnieje — zadeklarowanie `core.py` nadpisałoby baseline stubem. **Brownfield nie jest dziś obsługiwany; tekst promptu tego nie naprawi.**
- **P3. Fałszywa blokada `names_outside_interfaces`.** `plan_interfaces._CODE_NAME` łapie `g(` z wzoru `f(n) = g(n) + w*h(n)` w opisie T5 jako wywołanie nieistniejącego API; blokada trwała przez wszystkie rundy 03 (planista nie miał jej jak usunąć).
- **P4. Krytyk wymyśla wymóg z naszego promptu.** `plan_critic_guard.md:9` pisze „entrypoint (`run_experiment()` / `main()`)”; krytyk zablokował 03: „harness requires … `run_experiment` or `main`”. `_declared_call` przyjmuje dowolną nazwę. Ostatnia blokada krytyka w 03 sama sobie przeczy („…7.07, which is correct”), a przeszła `_is_proven_blocker` (sprawdza tylko obecność `where`/`problem`/`fix`). W 02 runda 1 zablokowana opinią teoretyczną („robust claim theoretically unsound”, per-channel MAD) — ~4 min LRM.
- **P5. Komunikat doctestu bez miejsca.** `validate.py:188` (`DOCTEST_DISCARDS_RETURN [game_env.py]: env.step(4)`) nie podaje symbolu. Planista poprawił `step()`, a gołe `env.step(4)` siedziało w docstringu `get_legal_actions()`; w ostatniej łatce wpisał „Fix: use `_ = env.step(4)`” do **opisu zadania**. Plan (10 min LRM) odrzucony za jedną linię przykładu.
- **P6. Partial fallback rozdziela zależne zmiany.** `_apply_patch_with_partial_fallback` sprawdza każdy moduł osobno: nowy moduł (04: `weights.py` → `model_weights.py` → `model_utils.py`) odpada za `ENTRYPOINT_DOES_NOT_USE`, bo zmiana `experiment.py`, która go importuje, odpada osobno (za `torch`) — i odwrotnie; w każdej rundzie.

## §XV.2. Wykonanie 02 — dlaczego się nie skończył

- **E1. Błąd `plots.py` naprawiany w entrypoincie.** `plots.py:20`: `Axes.boxplot(labels=…)` → `TypeError` (zainstalowany matplotlib wymaga `tick_labels`; potwierdzone lokalnie). Błąd eksperymentu dołączany jest tylko do zadania entrypointu (`verification.py:141`), a ścieżka z tracebacku odpada na filtrze `scope_paths` (`verification.py:349`) → winny `experiment_runner.py`. R3_1 i R4_1 naprawiały poprawny plik → `HARNESS_BUG_REPORTED`, `RUN_STOPPED`; rozdziały 3–5 czekały na wyniki do końca.
- **E2. Ewolucja na śmietniku `generic`.** Kategoria błędu (`common.py:127`) to `generic`, gdy nic nie pasuje: `BEHAVIOUR_MISMATCH` nie jest w `_SPEC_FINDING`, a `_RUFF_FINDING` oczekuje formatu `-->`, podczas gdy raport ma `path:35:20: F821`. Wzorzec „3× ta sama kategoria, ≥2 zadania” złożył się z T6, R2_1 (błędny doctest **planu**, nie koder) i T11 (F821) → `AGENT_MUTATED seed_coder` z regułą „odwołuj się przez `module.CONSTANT`” (przyczyną był brak importu). Reguła została w stanie ewoluowanym. Bramka wzorca nic nie znaczy, dopóki `generic` się liczy.
- **E3. AMEND pod literówkę.** Tester napisał `SyntheticDataset.no_std` (od `noise_std`); `plan_change_guard` dał AMEND i dodał alias `no_std` do interfejsu „to satisfy the consumers' contract”.
- **E4. Błędny przykład w planie.** Doctest `UnivariateZScoreBaseline.predict` w planie był matematycznie zły (`[True, False]` zamiast `[True, True]`); `plan_change` naprawił go po ~4 min (mechanizm zadziałał, ale porażki naliczono koderowi — zob. E2).
- **E5. Puste przeplanowanie.** Runda 1: 77 s LRM, 0 zadań, 6 oznaczonych „dropped”; harness poszedł dalej bez reakcji.
- **E6. T11 `NameError: config`.** Koder 3× odwołał się do nazw bez importu (`config.`, `config_module.`, gołe stałe). Prawdopodobnie interfejs entrypointu nie importował stałych — niesprawdzone.

## §XV.3. Raportowanie i repo

- **R1.** `runner.py:420` liczy `py_lines` tylko z `*.py` w katalogu głównym → 02: `py_lines = 0`. `thesis_publisher.py:661` kopiuje do `code/` tylko pliki z katalogu głównego → `02/code/` **pusty**; opublikowany wynik nie zawiera kodu z `src/`.
- **R2.** `tests/test_repository_hygiene.py` przechodzi po `viewer/node_modules` → 2 stałe porażki i pytest ~5 min zamiast ~2.

## §XV.4. Wdrożono: teksty benchmarków (2026-11-21)

Te same zadania, treść dopasowana do obecnego działania (`adk/benchmarks/inputs.py`; kod startowy 03 i `tasks.py` bez zmian):
- wspólne bloki `_ENVIRONMENT` (jedyne pakiety: numpy, pandas, matplotlib, scipy, scikit-learn, seaborn, networkx, pytest; nic się nie instaluje; bez torch/tensorflow/jax/gym — obejście P1 do czasu poprawki harnessu) i `_METHOD` (entrypoint bez argumentów ze stałymi modułu i importem metody i baseline'u; funkcja `plots` bez argumentów; rozdziały; liczby jako wskaźniki do kodu lub pliku wyników);
- 01: baseline doprecyzowany („losowo spośród legalnych ruchów”), wszystko implementowane w projekcie;
- 02: telemetria generowana przez kod projektu, wstrzyknięte anomalie = ground truth, bez zewnętrznych danych;
- 04: federacja symulowana w jednym procesie w numpy (np. wieloklasowa regresja logistyczna, podział etykiet Dirichletem, serwer/agregacja/straggler jako funkcje);
- 03: opis baseline'u słowami (generator siatek, Dijkstra 8-sąsiedztwo, koszt 1/√2, zwraca koszt i liczbę rozwinięć); pytanie badawcze bez notacji `f(n) = g(n) + w*h(n)` (słownie — omija P3). **Nazw plików nie podano**: `test_layer1::test_benchmark_prompts_dictate_no_files_values_or_metrics` (§XIII) tego zabrania, a i tak nie pomogłoby (P2 — stuby nadpisałyby `core.py`). 03 pozostaje niewykonalne do poprawki U1.
- Zachowane: nagłówki `[DOCUMENT FORMAT …]` (`detect_template_from_prompt` rozpoznaje wszystkie 4 z `is_certain=True`); brak `results.csv`, `config.py`, `core.py`, nazw metryk w tekstach.
- Weryfikacja: pełny pytest 261/262 (+2 odznaczone testy higieny) — jedyna porażka: test §XIII na `results.csv` w tekście; po poprawce testy promptów i benchmarków (`test_layer1`, `test_environment_and_benchmarks`, `test_prompt_consistency`, `test_academic_templates`) 32/32; ruff czysty.

## §XV.6. Wdrożono: karty tematu zamiast instrukcji dla harnessu (2026-11-21, decyzja użytkownika)

Prompt benchmarku = to, co pisze promotor: „Temat pracy w języku polskim / … w języku angielskim / Zakres pracy” (wzór: karta tematu tej pracy dyplomowej), po polsku. Pierwsza linia zostaje: nagłówek `[DOCUMENT FORMAT …]` z typem pracy (użytkownik zawsze wie, jaki typ pisze). Usunięte bloki `_ENVIRONMENT`/`_METHOD` (instrukcje dla harnessu, nie słowa autora tematu); zostały tylko ograniczenia, które napisałby promotor (dane syntetyczne bez zewnętrznych zbiorów; w 04 „bez frameworków uczenia głębokiego”, symulacja w jednym procesie; w 03 rozbudowa istniejącego projektu i porównanie z nim samym). Tytuły = `title_pl`/`title_en` z `tasks.py`.
- **Regresja wyłapana przed przebiegiem:** `literature_engine.arxiv_keywords` brał słowa z „Research question:” albo całego tekstu (tylko ASCII) → dla polskiej karty zapytania arXiv `temat, pracy, zyku, polskim, …`. Poprawka: jeśli jest linia „Temat pracy w języku angielskim”, słowa kluczowe pochodzą z angielskiego tytułu (np. `robust, anomaly, detection, multi-channel, physiological`); ścieżka „Research question” bez zmian. Test: `test_layer1::test_arxiv_keywords_of_a_topic_card_come_from_the_english_title`.
- **Kod startowy 03 oczyszczony z resztek wymuszonej architektury** (pytanie użytkownika o `RESULTS_PATH`): usunięte `RESULTS_PATH` (plik wyników to kontrakt harnessu, nie projektu), `HEURISTIC_WEIGHT = 1.15` i `TRIALS = 40` (dyktowały parametry metody, którą student ma zaprojektować — §XIII), `train_and_evaluate(csv_out_path=…)` (stary punkt wejścia monolitu, parametr nieużywany, nic nie zapisywał), parametr `heuristic_weight` w `search_grid` (Dijkstra go ignorował; podpowiadał rozwiązanie), nieużywane `csv`/`Path`. Zostało to, co miałby prawdziwy istniejący projekt: `config.py` (`SEED`, `GRID_SIZE`, `OBSTACLE_DENSITY`) i `core.py` (`generate_obstacle_grid`, `search_grid` = Dijkstra 8-sąsiedztwo). Kod startowy był tylko reeksportowany przez `mocks/code_fixtures.py`; mocki nadal mają własne kopie starej architektury (dług z §X.6).
- Weryfikacja: kod startowy uruchomiony w osobnym katalogu (siatka deterministyczna, ścieżka znaleziona, ruff czysty); szablony z promptów rozpoznane dla 4 zadań (`is_certain=True`); pełny pytest — §XV.9.

## §XV.5. Propozycje napraw harnessu (do decyzji)

| # | co | gdzie | dotyczy |
|---|---|---|---|
| U1 | kontekst planisty: `available_packages` + źródła istniejących plików workspace'u; stuby nie nadpisują istniejących, niestubowych plików | `planning._plan_phase`, `plan_spec._build_project_hypergraph` | P1, P2 |
| U2 | kategorie: regex ruffa pod oba formaty, `BEHAVIOUR_MISMATCH` jako własna kategoria, `generic` nie liczy się do wzorca ewolucji | `common.py` | E2 |
| U3 | winny błędu eksperymentu = najgłębsza ramka workspace'u w tracebacku, niezależnie od `scope_paths` | `verification.py` | E1 |
| U4 | `_interface_gaps` pomija nazwy jednoliterowe (notacja matematyczna) | `plan_interfaces.py` | P3 |
| U5 | `plan_critic_guard.md:9`: „zadeklarowana funkcja entrypointu (dowolna nazwa)” | prompt | P4 |
| U6 | `DOCTEST_DISCARDS_RETURN` podaje symbol (`in get_legal_actions()`) | `hypergraph/validate.py` | P5 |
| U7 | publisher i `py_lines` rekurencyjnie (z `src/`) | `thesis_publisher.py`, `runner.py` | R1 |
| U8 | `plan_change`: bez AMEND dla nazwy, która jest literówką zadeklarowanego atrybutu | `plan_change.py` | E3 |
| U9 | partial fallback: nowy moduł sprawdzany razem z modułami, które go importują | `plan_spec.py` | P6 |
| U10 | higiena: wykluczyć `viewer/node_modules` | `tests/test_repository_hygiene.py` | R2 |

**Pytanie projektowe:** czy niezgodność opis-zadania↔interfejs i doctesty mają blokować plan, czy po wyczerpaniu budżetu stawać się ostrzeżeniem — w 20.11 to one kończyły przebiegi, choć same nie psują wykonania.

## §XV.7. Wdrożono U1–U10 i szersze środowisko (2026-11-21, decyzja użytkownika)

| # | co zrobiono | gdzie |
|---|---|---|
| U1 | payload planisty: `available_packages` (linie importu), `existing_files` (źródła `*.py` workspace'u przed planowaniem, ≤8000 znaków/plik), `experiment_time_limit_s`; krytyk też dostaje `existing_files`; prompty planisty i krytyka opisują te pola. Stuby nie nadpisują istniejącego, niestubowego pliku; jego wierzchołek dostaje `verified` (albo `impl`, gdy celuje w niego zadanie) | `planning._existing_code`, `plan_spec._build_project_hypergraph`, `task_planner.md`, `plan_critic_guard.md` |
| U2 | regex ruffa w formacie zwięzłym (`path:l:c: F821`) w kategorii i odciskach; `run:<Wyjątek>` z tracebacku; `BEHAVIOUR_MISMATCH` = własna kategoria `behaviour` (zostaje kategorią modelu, A10, ale nie miesza się z innymi); `SPEC_EXAMPLE_INVALID` = `spec`; `generic` → `SKIPPED_UNCLASSIFIED`, nigdy wzorzec ewolucji | `failure_kinds.py`, `repair.py` |
| U3 | winny błędu eksperymentu = najgłębsza ramka workspace'u w tracebacku (`_traceback_culprit`), przed heurystyką ścieżek z `scope_paths` | `failure_attribution.py`, `verification.py` |
| U4 | `_interface_gaps` pomija nazwy jednoliterowe | `plan_interfaces.py` |
| U5 | „the function `academic_blueprint.entrypoint` declares, with **any name**” (było „`run_experiment()` / `main()`”) | `plan_critic_guard.md` |
| U6 | `DOCTEST_DISCARDS_RETURN` podaje docstring (`in the docstring of get_legal_actions`) | `hypergraph/validate.py` |
| U7 | publikacja kopiuje kod z podkatalogami (`code/src/...`, puste katalogi usuwane, `evolved_adk` pominięte); `py_lines` rekurencyjnie | `output_bundle.py`, `runner.py` |
| U8 | `TEST_OUTSIDE_SPEC` na nazwie bliskiej zadeklarowanej (difflib ≥ 0,75) → bez planisty: `SPEC_KEPT` + uwaga „did you mean `noise_std`?” w historii wierzchołka | `plan_change._typos`, `agent_texts.test_name_typo` |
| U9 | partial fallback ocenia razem **nowy** moduł i moduły łatki, które go importują / które on importuje; zmiany modułów już zaplanowanych zostają osobno (poprawka nie ginie z popsutą zmianą sąsiada — test §VIII) | `plan_interfaces._patch_groups`, `plan_patch.py` |
| U10 | higiena pomija `node_modules`, `.nuxt` | `tests/test_repository_hygiene.py` |

**Pakiety (D1: środowisko stałe w przebiegu, ale szersze):** doinstalowane torch 2.15 (CPU), gymnasium 1.4, statsmodels 0.15, sympy 1.14; dopisane do `common._CANONICAL_PACKAGES` (`import torch`, `import gymnasium as gym`, `import statsmodels.api as sm`, `import sympy`) i do `requirements.txt` (który wcześniej nie wymieniał nawet pandas/scipy/sklearn/seaborn/networkx, choć kod je zakładał). numpy/pandas bez zmian wersji.

## §XV.8. Sprzeczności kod ↔ prompt ↔ zadanie (2026-11-21, prośba użytkownika)

Zasada: kontrakt, który harness zakłada, ma być **egzekwowany kodem i podany w payloadzie**, nie tylko opisany w prompcie; prompt nie może zakładać niczego, czego kod nie robi (ani odwrotnie).

| # | sprzeczność | skutek w 20.11 | poprawka |
|---|---|---|---|
| K1 | `seed_coder.md`: „numpy, scipy, pandas, scikit-learn, networkx are available” — sztywna lista obok `available_packages` w payloadzie | rozjazd po dodaniu pakietów | prompt odsyła do `available_packages` |
| K2 | kod scala importy z `code` edycji symbolu z importami modułu (`ast_editor._merge_imports`), prompt tego nie mówi; repair_focus: „change only those symbols” | T11: 3× `NameError: config` (koder nie wiedział, jak dodać import) | prompt: import potrzebny zmienionemu kodowi idzie na górę `code` edycji |
| K3 | eksperyment ubijany po 180 s i powtarzany po każdej zmianie kodu; zadanie i planista: „budżet dobierz sam”; żaden prompt ani payload o limicie | ryzyko timeoutów (RL, torch) | `experiment_runner.EXPERIMENT_TIMEOUT_S` = jedno źródło; `experiment_time_limit_s` w payloadzie planisty, `experiment.time_limit_s` w kontekście kodera; prompty |
| K4 | `plots` pisany zanim są wyniki; plan nie deklaruje etykiet metod | 02: `'Ensemble'` vs `ensemble`, kolumny szerokie | prompt: nazwy metod i metryk z kolumn pliku, nigdy wpisane |
| K5 | format `results.csv` („method,metric,value (+std_dev,n_runs), stały zestaw kolumn”) tylko w promptach; kod nic nie sprawdzał; wskaźnik `method+metric` bierze pierwszy pasujący wiersz | 02: wiersz na seed + kolumna `seed` → praca cytowałaby seed 42 jako wynik | `building._results_format_problem`: brakujące/obce kolumny i powtórzone `method+metric` = błąd eksperymentu u autora entrypointu (`agent_texts.results_format_broken`); prompty planisty, krytyka, kodera: „one row per method and metric, repetitions aggregated” |
| K6 | docstring `_declared_vs_measured_metrics`: odchylenia nieblokujące; bramka końcowa blokowała na **każdym** ustaleniu (też „zmierzona, niezadeklarowana”); porównanie dosłowne (`F1` ≠ `f1`) | — (02 nie doszło do bramki) | blokuje tylko zadeklarowana, niezmierzona; bez rozróżniania wielkości liter |
| K7 | `seed_tester.md`: test na stubach „must fail only with NotImplementedError”; kod dopuszcza też test przechodzący (stała) | tester unikał testów stałych | prompt zgodny z kodem |
| K8 | `PYTHONPATH` eksperymentu zawiera `workspace/src`, `code/` i katalog entrypointu; pytest i sonda stubów — tylko korzeń; płaski `import config` z `src/` działa w eksperymencie, pada w testach | nie zaobserwowano | **nie zmieniono** (ryzyko dla publikacji pakietu z `code/`); do decyzji: jedna ścieżka importu = `module_import_path` |

**Mocki łamały kontrakt, który egzekwujemy (dług §X.6):** wszystkie fixture'y (`code_fixtures.py`) pisały `results.csv` szeroko (`method,episodes,win_rate,…`) i cytowały `results.csv:baseline:win_rate`. Przeniesione na kontrakt: 3 zapisy → wiersze tidy, 4 skrypty wykresów czytają tidy, `*_INITIAL_CSV` tidy, 44 wskaźniki → `results.csv:<metoda>+<metryka>:value`; test szablonów na tym samym wskaźniku. Bez gałęzi mockowych w harnessie.

## §XV.9. Porządki (2026-11-21, prośba użytkownika)

- **Martwy kod:** `vulture` (min. 60%, bez `mocks`/`workspace`) znalazł tylko haki testowe (`set_llm_handler`, `set_paper_source`) i `Hypergraph.degree`/`incidence` (API hipergrafu z §X) — nic do usunięcia. Problemem nie były martwe funkcje, tylko pliki o kilku odpowiedzialnościach dociśnięte do limitu 400 linii.
- **Podziały (bez zmiany zachowania):**
  - `tools/building/thesis_publisher.py` 758 → 532 (renderowanie LaTeX/PDF/HTML) + **`output_bundle.py`** 244 (publikacja zadania benchmarku: ponowny przebieg, kompilacja, układ `code/ thesis/ results/ logs/`).
  - `orchestration/common.py` 386 → 271 + **`failure_kinds.py`** 127 (odciski, kategorie, `_issue_signature`, `_collect_report_issues`).
  - `orchestration/plan_spec.py` 400 → 238 (pętla walidacji, krytyk, budowa H) + **`plan_patch.py`** 178 (blokady statyczne, `_plan_view`, łatka i partial fallback).
  - Importy przepisane przez AST w 11 plikach; `CODEBASE_MAP.md` zaktualizowany.
- Weryfikacja: pełny pytest **277/277** (pierwszy raz bez porażek higieny), ruff czysty; `tests/test_audit_xv.py` — 12 testów (U1–U9, K3, K5, K6).

**Otwarte:** K8 (jedna ścieżka importu); E5 (puste przeplanowanie bez reakcji); pytanie projektowe z §XV.5 (czy doctesty i niezgodność opis↔interfejs mają blokować plan); przebieg na żywo po §XV.

## §XV.10. Odtworzenie logów 20.11 na nowym kodzie (2026-11-21)

Plany zwrócone przez model 20.11 (`llm_interactions.jsonl`) przepuszczone przez nowe walidatory (deterministyczna część; model nie był wywoływany):
- **01:** zostaje prawdziwe `DOCTEST_DISCARDS_RETURN`, teraz z miejscem (`in the docstring of get_legal_actions`) — planista ma co poprawić.
- **03:** po 2. łatce blokady statyczne = 0 (wcześniej `g` do końca); o wyniku decyduje krytyk (blokady o reimplementacji Dijkstry — teraz planista widzi `existing_files`; nazwa entrypointu — usunięta z promptu; ostatnia, sama sobie przecząca — ryzyko zostaje).
- **04:** blokady za brak torcha znikają (zainstalowany); zostaje `NameError: torch` tam, gdzie planista użył torcha w adnotacjach bez importu (błąd planu, komunikat jasny). **Nowe ryzyko:** doctest z reprezentacją tensora (`Parameter containing: tensor(...)`) → `DOCTEST_INVALID_ON_STUBS`.
- **02:** wariant fałszywego alarmu z §XV.1 P3: nazwy bibliotek w opisach zadań (`array`, `sqrt`, `csv`).

Nowe ustalenia w logach i poprawki:
- **E7. Rozdział 2 w 02 nadpisany przez T3.** Discoverer zwrócił `section_title` wielolinijkowy (`Rozdział 2: …\n### 2.2 …`); regex dopisywania w `write_gate` go nie znalazł, `edit_document_section` zastąpił cały rozdział → 2582 znaki przeglądu z T2 utracone, oba zadania PASS. Poprawka: `doc_editor.split_section_title` (dalsze linie tytułu idą do treści) w obu ścieżkach zapisu; odtworzenie 3 zapisów z logu daje 2.1 + 2.2.
- **P3b.** `_interface_gaps` pomija nazwy biblioteki standardowej, `math`/`random`/`statistics` i publiczne nazwy numpy (`_library_names`).
- **P7. Planista pisał pełne implementacje w `interfaces`** (5–6 tys. tokenów odpowiedzi; literówka `self.no_std` pochodziła z ciała w planie), choć harness je wyrzuca. Prompt: „Write every body as `...` … a written body is wasted work”.
- **P8. Kruche doctesty** (repr tablic/tensorów; 02: `array([ True, False])`). Prompt: wyniki jako zwykłe wartości Pythona (`round(float(x), 4)`, `x.shape`, `x.tolist()`, `bool(...)`).
- Sprawdzone i odrzucone: obcięcie kontekstu (wejście 4–12 tys. tokenów przy `num_ctx` 32768; „39 tys.” w analizatorze to znaki).
- Bez zmian (jakość modelu, nie harness): T8 — tester potraktował `generate() -> Tuple[X, y]` jak jedną tablicę, naprawy odpadły na wcięciach; błędny doctest planu w `baselines` (naprawiony przez `plan_change`); `matplotlib` 3.11 usunął `boxplot(labels=)` — model zna starsze API.
- Testy: `test_audit_xv.py` 14; pełny pytest 279/279, ruff czysty.

**Czego nie wiadomo bez przebiegu na żywo:** czy planista poprawi wskazany doctest, czy krytyk przestanie blokować opiniami, czy limit 180 s wystarczy dla torcha, ile rund napraw kosztuje egzekwowany format `results.csv`.

## §XV.11. Benchmarki 21.11 (po §XV.1–10): 01 CRASHED, 02 i 03 PLAN_REJECTED (04 nie uruchomione)

Każde zadanie padło na innym błędzie **harnessu** (model robił postęp):

| zadanie | co się stało | przyczyna | poprawka |
|---|---|---|---|
| 01 | plan przeszedł kod, krytyk zgłosił 2 blokady (jedna sama sobie przeczy: „While the type hint matches the return statement…”); łatka planisty > 300 s → `TimeoutError` → **cały przebieg CRASHED** | `call_agent` loguje i rzuca dalej, wbrew komentarzowi limitu zegarowego („logged failure of one call”); timeout HTTP 300 s < limit zegarowy 600 s | `connection.call_ollama`: timeout = `HARNESS_LLM_WALL_CLOCK_LIMIT_S` (600); `PlanSpecMixin._call_planning_agent`: timeout / niedostępny model w pętli planu = runda bez łatki/werdyktu (`LLM_CALL_FAILED`), także pierwsze wywołanie planisty |
| 01 | `names_outside_interfaces: background_researcher` | nazwa agenta w opisie zadania („Use `background_researcher` …”) | `_interface_gaps` pomija identyfikatory agentów (przyrostki ról) i `assigned_agent` |
| 02 | 3 łatki na `ENTRYPOINT_DOES_NOT_USE`; w 3. planista dodał 4 z 5 importów, łatka **odrzucona** | jedno ustalenie z listą modułów: krótsza lista = inny tekst → „1 naprawione, 1 nowe” = brak postępu | jedno ustalenie na moduł (`ENTRYPOINT_DOES_NOT_USE`, `modules_without_interface`, `names_outside_interfaces`) |
| 03 | 3 łatki na `PACKAGE_UNAVAILABLE core` / `STUB_DOES_NOT_IMPORT core` | planista importował istniejący baseline, ale go nie zadeklarował; sonda stubów widzi tylko `interfaces` | `plan_patch._with_existing`: istniejący moduł importowany przez interfejsy (też w doctestach, przechodnio: `core` → `config`) wchodzi do planu z **własnym źródłem**; w `_validated_plan` i każdej ścieżce łatki |

**Decyzja (2026-11-21): krytyk nie odrzuca planu wykonywalnego.** Po wyczerpaniu budżetu, gdy nie ma blokad deterministycznych (kod, zadania↔interfejsy), plan idzie do budowy, a pozostałe blokady krytyka trafiają do zdarzenia `PLAN_ACCEPTED_OVER_CRITIC`. Krytyk nadal dostaje swoje rundy poprawek. Uzasadnienie: blokady deterministyczne dowodzą wykonalności; uwagi merytoryczne rozstrzyga weryfikacja i kontrolowana zmiana planu w trakcie budowy; 01 zostało odrzucone opinią, która sama sobie przeczyła. Zmienione testy: `test_audit_vii::…goes_on_with_the_objection_logged`, `test_plan_spec_validation::test_growing_critic_blockers…` (liczba rund bez zmian).

**Odtworzenie pętli planu na nowym kodzie z odpowiedziami modelu z logów** (`_validated_plan` z podstawionym `_call_agent`, odpowiedzi w tej samej kolejności; brak odpowiedzi = porażka wywołania):
- 01 (21.11): PASS (plan zaakceptowany ponad krytykiem; wcześniej CRASHED).
- 03 (21.11): PASS po 1. łatce (`core.py`, `config.py` dołączone automatycznie); krytyk nie był w logu (w przebiegu nie doszło do niego).
- 04 (odpowiedzi z 20.11): PASS po 2. łatce (torch zainstalowany, grupowanie nowych modułów).
- 02 (21.11): postęp liczony (5 → 1 brakujący import), ale log kończy się po 4 wywołaniach; w przebiegu zostają 2 łatki budżetu — wynik zależy od modelu.

Testy: `test_audit_xv.py` 18; pełny pytest 283/283; ruff czysty.

## §XV.12. Benchmarki 21.11 po południu (po §XV.11): **3/3 plany przeszły**, wszystkie padły na budowie (04 nie uruchomione)

Pierwszy przebieg, w którym walidacja planu nie była przeszkodą: 01 po 3 łatkach, 02 ponad krytykiem (`PLAN_ACCEPTED_OVER_CRITIC`), 03 po 1 łatce (krytyk: HTTP 500, plan bez werdyktu). Wniosek użytkownika „planista jest za słaby, trzeba go podzielić” **nie wynika z tych logów**: ściana przesunęła się do budowy. Porażki budowy (18 `TASK_FAILED`) według przyczyny:

| klasa | gdzie | przyczyna | poprawka |
|---|---|---|---|
| zmyślony klucz cytowania | 03: 4 z 9 porażek (T1, T6, T9, T10) | writer cytuje klasykę spoza `.bib` (`dijkstra1959`, `wah2016heuristics`), choć dostaje `available_citation_keys`; **tekst nieudanego zadania zostaje w pliku**, więc każda kolejna sekcja tego samego `paper_ieee.tex` dziedziczy błędy (2 → 9 → 17 → 21) | `RoutingMixin._known_citations_only`: przy zapisie sekcji (writer i przegląd literatury) klucz, którego nie ma w `.bib`, jest usuwany (`\cite{a,zly}` → `\cite{a}`, sam zły → nic), zdarzenie `UNKNOWN_CITATIONS_DROPPED` |
| brakujący import | 01 T9 (`matplotlib`), 02 T10 (`plt`, `src`), T11 (`np`), 03 T7 (`pd`, `plot_results`), T5 tester (`np`) | SML zapomina importów; ruff F821 trzy razy z rzędu, **bez podpowiedzi** (decyzja D2 z 14.11 przewidywała podpowiedź, nie została zrobiona) | najpierw automatyczne dopisywanie importu w bramce zapisu — **cofnięte tego samego dnia**, bo łamało decyzję użytkownika D2 (2026-11-14: „Celowanej naprawy F821 nie ma”) i D3. Zamiast tego to, co D2 przewidywała: `orchestration/import_hints.importable_names` (pakiety kanoniczne, `matplotlib`/`mpl`, moduły planu po ścieżce, publiczne nazwy dokładnie jednego innego modułu σ) → `findings.repair_findings(..., hints)` dopisuje do ustalenia F821 „add the import line `…` at the top of the file”; harness niczego nie wstawia |
| „a function still only raises NotImplementedError” | 01 T3 (3× ten sam błąd), 02 T4, 03 T4 | komunikat nie mówił, **która** funkcja | `oracles.stub_functions` → `NOT_IMPLEMENTED: still without an implementation (only a stub body): Env.reset, helper` |
| doctest planu a zapis liczby | 03 T2 (`expected 0.0, got 0`) | porównanie tekstowe doctestu | `Checker` w sondzie zachowania: liczby (też w krotkach/listach) z tolerancją `rel 1e-3`, `np.float64(x)`/`np.True_` jak zwykłe wartości |
| przykład wywołuje metodę, której interfejs nie ma | 03 T4 (`algo.neighbors(3, 3)`; bramka zapisu odrzucała dodanie `neighbors`) | klasyfikowane jako `BEHAVIOUR_MISMATCH` (wina kodera), choć żadna implementacja nie mogła przejść | `AttributeError` na wywołaniu `.nazwa(` spoza σ → `SPEC_EXAMPLE_INVALID` (zmiana planu, nie kodu) |
| test czyta wynik funkcji | 02 T7, R1_2 (`get_ground_truth_mask.shape`, 4 odrzucenia) | `_test_diff` traktował wynik **funkcji** jak obiekt klasy | `TEST_OUTSIDE_SPEC` tylko dla obiektów klas planu |
| odpowiedź nie-JSON | 01 T4_FIX1 (rozumowanie wewnątrz kodu, 33 tys. znaków, `length`), 02 T4 (zerwane połączenie) | model dostawał „fields ['error', 'issues', 'raw_response'] match no allowed shape” — pola, których nie pisał | `texts.unknown_answer_shape`: „not valid JSON (cut off…). Return a shorter answer: only the symbols you change” |

Sprawdzone i odrzucone: systemowe obcięcie kontekstu (1 wywołanie z 4096 tokenami, `done_reason` pusty = zerwane połączenie; pozostałe ≤ 17,5 tys. przy `num_ctx` 32768).

Bez zmian (jakość modelu albo planu): błędne wartości w doctestach planu (03 `octile_distance((0,0),(3,4))` = 5.8284 w planie; poprawnie 5.2426; koder dał 5.657) — po tej rundzie trafiają do `plan_change` tylko jako `BEHAVIOUR_MISMATCH`; niespójność kodera (`self.discount_factor` vs `self.gamma`, 01 T4); kształt maski w 02 (`(10,)` zamiast `(2, 5)`); `TEST_OUTSIDE_SPEC` na atrybutach instancji klas (`ZScoreBaseline.threshold`) — kontrakt, nie fałszywy alarm.

**Podział planisty — rekomendacja: nie teraz.** Plany przechodzą; pozostała słabość planu to błędne liczby w doctestach, czego podział na mniejsze wywołania nie usuwa (LRM i tak liczy „w głowie”). Kandydat na później: wartości oczekiwane doctestów liczone przez wykonanie referencji, nie pisane przez model.

Testy: `test_audit_xv.py` 25 (7 nowych); pełny pytest 290/290; ruff czysty.

# §XVI — 2026-11-21: Planowanie etapami (decyzja użytkownika)

**Prośba:** „podziel planowanie na mniejsze modele i do każdego dopisz odpowiedniego krytyka, na koniec zrób fuzję i niech będzie główny krytyk […] czego się obawiam to że główny krytyk końcowy się wypierdoli i co? wracamy, do którego etapu? to musi jakoś stopniowo narastać […] rozwijamy ten sam plan etapami”. Wcześniej użytkownik odrzucił trzy propozycje automatyzacji budowy (obudowa eksperymentu, testy z doctestów, doctesty jako własności) jako zbyt ograniczające.

**Stan przed:** jedno wywołanie `task_planner` pisało wszystko naraz (moduły z pełnymi interfejsami i doctestami, 15–17 zadań z opisami, metryki, rozdziały); `_validated_plan` sprawdzał całość kodem, krytyk oceniał całość, a każda poprawka była łatką na całym planie (częściowe przyjmowanie, grupowanie modułów). Na 21.11: 01 ~25 min planowania w 4 rundach, 02 ~31 min w 6 rundach (przyjęty ponad krytykiem), 04 w trzeciej rundzie po >10 min; krytyk co rundę znajdował nowe zastrzeżenia; część blokad dotyczyła zadań pisanych przez planistę (nazwy w opisach, brak `assigned_agent`, nieznany agent).

## §XVI.1. Etapy

| etap | autor | sprawdzenie kodem | krytyk | wynik |
|---|---|---|---|---|
| 1. szkic | `plan_outline.md` | `plan_outline.outline_violations`: ścieżki modułów, duplikaty, zależności istnieją i bez cykli, `entrypoint`/`plots` są w `provides` swojego modułu, eksperyment sięga (przez `depends_on`) każdego modułu poza wykresami, metryki i rozdziały przy pracy pisemnej | `outline_critic_guard.md` (eksperyment odpowiada na tezę, obietnice wystarczają odbiorcom, jedna odpowiedzialność w jednym miejscu, zakres) | moduły (`file`, `purpose`, `depends_on`, `provides`), `entrypoint`, `plots`, `academic_blueprint` |
| 2. interfejsy | `plan_module.md`, po jednym module, zależności najpierw, entrypoint ostatni | `_module_problems`: `code_violations` na tle zaakceptowanych interfejsów (winowajca = ten moduł), wszystkie obietnice zadeklarowane, nazwy importowane już przez odbiorców zostają, rozszerzenie istniejącego kodu nie gubi jego nazw | `module_critic_guard.md` (realizuje cel, pasuje do zależności, służy odbiorcom; doctesty tylko jako ostrzeżenia) | źródło interfejsu; zaakceptowany = zamrożony |
| 3. zadania | kod: `plan_tasks.planned_tasks` | — | — | research wg typu pracy → rozdziały bez wyników → moduł + jego testy (moduł z logiką poza funkcjami wołanymi przez harness) w kolejności zależności → rozdziały o wynikach |
| 4. fuzja | — | `code_violations` na całym planie | `plan_critic_guard.md` (całość; zadania nigdy nie są problemem) | plan w tym samym kształcie co dotąd (`tasks`, `interfaces`, `academic_blueprint`) → `_build_project_hypergraph` |

## §XVI.2. „Krytyk główny się wywali — do którego etapu wracamy?”

Do żadnego w całości. Uwaga musi wskazać miejsce (`where`), a `plan_stages._route` kieruje ją tylko do tej części:
- **moduł** (`src/x.py[:symbol]`) → ten moduł dostaje swoją poprzednią wersję i uwagę (`PLAN_MODULE_REOPENED`), przechodzi kod i swojego krytyka; moduły zależne są sprawdzane kodem i otwierane ponownie tylko, gdy zmiana je zepsuła;
- **pole szkicu** (`academic_blueprint.*`, `entrypoint`, `plots`, `modules`) → rewizja szkicu z uwagą; po niej ponownie projektowane są tylko moduły, których wpis się zmienił (`changed_modules`, `PLAN_OUTLINE_REVISED`), usunięte znikają, reszta zostaje zaakceptowana;
- naruszenie kodu z fuzji z winowajcą → ten moduł; bez winowajcy → szkic.

Zabezpieczenia przed pętlą: `OUTLINE_ROUNDS` = `MODULE_ROUNDS` = 3 odpowiedzi na etap, krytyk szkicu może zablokować 2 razy, krytyk modułu raz, krytyk główny `FINAL_ROUNDS` = 2 rundy odsyłania, potem plan, który przechodzi kod, idzie dalej z zastrzeżeniami w logu (`PLAN_ACCEPTED_OVER_CRITIC`, decyzja §XV.11). Moduł, który nie zbiega mimo poprawek, wysyła raz (`ESCALATIONS` = 1) swoje problemy do szkicu (`module_cannot_settle`); dopiero gdy i to nie pomaga — `PLAN_REJECTED`. Moduł, któremu brakuje czegoś w zaakceptowanej zależności, zwraca `needs`; zależność jest rozszerzana pierwsza, potem moduł jest pytany znowu (`NEEDS_BUDGET` = 2 na plan).

## §XVI.3. Istniejący kod (brownfield)

Moduł z `existing_files`, który w szkicu obiecuje tylko to, co jego źródło już definiuje (σ: stałe, funkcje, klasy, metody), zostaje bez projektu i bez zadania (`kept_as_is`). Obiecujący więcej jest rozszerzany: etap 2 startuje od jego źródła, a utrata którejkolwiek istniejącej nazwy jest problemem (`module_drops_existing`); dostaje zadanie i stan `impl` jak dotąd.

## §XVI.4. Usunięte

`plan_spec._validated_plan` i budżety łatek, `plan_patch._apply_patch`/`_apply_patch_with_partial_fallback`/`_static_blockers`/`_plan_view` (z pliku zostało `_with_existing` i `_entrypoint` → `plan_existing.py`), `plan_interfaces._interface_gaps`/`_patch_groups`/`_library_names`/`_AGENT_ID` (opisy zadań pisze kod), teksty `planner_patch_feedback`, `PATCH_CHANGED_NOTHING`, `PLANNER_NO_TASKS`, `PLAN_WITHOUT_*`, `modules_without_interface`, `names_outside_interfaces`; w `planning.py` refleksyjna ewolucja i mutacja W4 planisty przy pustej liście zadań (zadania nie mogą być puste). `task_planner.md` zostaje tylko do przeplanowania nieudanych części (`repair_dossier`); wycięte z niego opisy pętli łatek i krytyka. Mocki: `custom_tasks` i `FEDERATED_CUSTOM_TASKS` (kolejka jest wyprowadzana). Nowe wymaganie: metryki w szkicu przy pracy pisemnej (wcześniej tylko prompt) — scenariusze mocków dostały metryki, które faktycznie mierzą.

## §XVI.5. Pliki

Nowe: `orchestration/plan_stages.py` (331 linii), `plan_outline.py`, `plan_tasks.py`, `import_hints.py`, `mocks/staged.py`; prompty `plan_outline.md`, `outline_critic_guard.md`, `plan_module.md`, `module_critic_guard.md`; `plan_critic_guard.md` przepisany na krytyka głównego (wejście: szkic + interfejsy, kierowanie po `where`). `plan_spec.py`: wspólny czytnik werdyktów `_critic_review` (blokada tylko z celem, problemem i poprawką; `doctest` nigdy), `plan_targets`. Zdarzenia: `PLAN_OUTLINE_CHECKED/ACCEPTED/REVISED/KEPT`, `PLAN_MODULE_CHECKED/ACCEPTED/REOPENED/NEEDS`, `PLAN_FUSED`; `PLAN_CHECKED` = runda fuzji. Konsola: `[PLAN 1/4: SZKIC]`, `[PLAN 2/4: INTERFEJS <moduł>]`, `[PLAN 3/4: ZADANIA]`, `[PLAN 4/4: KRYTYK GŁÓWNY]`. Viewer: `shared/utils/timeline/planStages.ts` (wpis na część: „Szkic planu”, „Rewizja szkicu”, „Interfejs <moduł>”, „Plan złożony”; wywołania autorów i krytyków liczone do swojej części), `viewer/ARCHITECTURE.md`.

## §XVI.6. Weryfikacja

- Benchmarki 01–04 na symulowanych agentach: wszystkie `COMPLETED`; przebieg wad planu: zbędny moduł w szkicu → poprawka szkicu (kod); blokada krytyka głównego na `academic_blueprint` → rewizja szkicu bez ponownego projektowania żadnego modułu.
- `tests/test_plan_stages.py` (18): sprawdzenia szkicu, kolejność, poprawka tylko jednego modułu, krytyk modułu, `needs`, eskalacja, timeout = przegrana runda, kierowanie uwag krytyka głównego do modułu / szkicu, rewizja otwierająca tylko zmienione moduły, plan po rundach krytyka, ostrzeżenia zamiast nieudowodnionych blokad, kod przed krytykiem, nieczytelny werdykt, zadania, istniejący kod zachowany / rozszerzany.
- Przepisane: A3 (`test_audit_vi`), e2e (`staged_answer`), `test_architectural_phases` (pusty szkic wraca do autora zamiast pustej listy zadań), `test_layer1`, `test_academic_templates`, `test_prompt_consistency` (krytycy nie pytają o zadania; każdy etap wymaga miejsca), `test_environment_and_benchmarks`; scenariusze w `test_layer4_and_orchestrator` dostały własne workspace'y (na wspólnym drugi przebieg słusznie zachowywał kod pierwszego).
- Viewer: `bun test` 24/24 (w tym nowy test etapów; test prawdziwego przebiegu uniezależniony od jego wyniku), `eslint` czysty.
- Pełny pytest 286/286 (mniej niż 290: usunięte testy pętli łatek i luk opis↔interfejs, dodane testy etapów); ruff czysty.

**Nie wiadomo bez przebiegu na żywo:** czy LRM trzyma się obietnic szkicu w interfejsach, ile rund kosztują krytycy etapów, czy całe planowanie jest krótsze niż 13–31 min.

## §XVI.7. Przegląd wdrożonego planowania (2026-11-21, na prośbę użytkownika: kod, prompty, mocki, dług)

Przegląd kodu etapów, wszystkich siedmiu promptów planowania (porównanie z ładunkami, które kod faktycznie wysyła), mocków i zależności. Znalezione i naprawione:

| # | znalezisko | skutek | poprawka |
|---|---|---|---|
| 1 | **dziesięć wywołań modelu bez osłony przed timeoutem** (`_call_agent` w budowie, auditorach, ewolucji, naprawach, `plan_change`, `fragment_replan`); `call_agent` łapał wyjątek, logował i **rzucał dalej**, wbrew własnemu komentarzowi | jedno wolne wywołanie kończyło cały przebieg (01, 21.11 — „CRASHED”); osłona z §XV.11 działała tylko w planowaniu | `core.llm.call_agent`: `TimeoutError`/`OSError` → `{"status": "error", "error", "output": {}}` po `fail_call`; wywołujący (`["output"]` + `.get`) znoszą pusty wynik; `_call_planning_agent` bez własnego `try`; błąd programistyczny dalej leci |
| 2 | `fragment_replan` wołał `task_planner` bezpośrednio | j.w. dla przeplanowania | idzie przez `_call_planning_agent`; ładunek dostał `available_packages` (reguła „tylko dostępne pakiety” w prompcie nie miała pokrycia w danych) |
| 9 | odpowiedzi modelu inne niż idealny JSON: `depends_on: "a.py"` (łańcuch → iterowanie po znakach!), `modules` jako słownik, `source` w płocie ``` albo jako jedna linia z `\n` | fałszywe zależności `a`, `.`, `p`, `y`; moduły odrzucane przez parser | `plan_outline._strings`, `outline_of` przyjmuje słownik, `plan_stages._module_source` zdejmuje płot i normalizuje `\n` (jak bramka zapisu) |
| 10 | konsola: „Odpowiedź z polami: modules, …” dla agentów etapów | brak podglądu decyzji | `summarize_agent_decision`: `moduły: N`, `interfejs: N linii` |
| 11 | `scripts/analyze_run.py` liczył agentów etapów jako „first build” | fałszywa statystyka pracy | `_PLANNING_AGENTS` rozszerzony |
| 12 | mocki ćwiczyły etap interfejsów tylko ścieżką „bez wad” | brak pokrycia korekty modułu i krytyka modułu w benchmarku | nowe wady `module_misses_promise` (pierwszy interfejs modułu z entrypointem bez obiecanej funkcji) i `module_critic_blocks_once`; asercje w `test_benchmark_runner_single_task_in_isolated_tmp` |
| 13 | teksty/komentarze o usuniętych mechanizmach (`_validated_plan`, „plan_patch”, „planner” w opisie krytyka) | mylące | poprawione |

Sprawdzone i bez zmian: pętle mają budżety i kończą się (`_settle` — `needs` ≤ 2, eskalacja ≤ 1, fuzja ≤ 2 rundy); nie ma martwych tekstów w `agent_texts.py` ani nieużywanych funkcji w nowych modułach; zdarzenia czytają viewer i analizator; plik ≤ 400 linii (`plan_stages.py` 352).

**Koszt wywołań (do obserwacji na żywo):** każdy moduł to autor + krytyk (LRM), więc plan z n modułami to ≈ 2n + 5 wywołań LRM zamiast dotychczasowych 2–12 długich. Krótsze, ale nie ma gwarancji, że całość jest szybsza; stałe `MODULE_CRITIC_ROUNDS`, `OUTLINE_CRITIC_ROUNDS` w `plan_stages.py` pozwalają zmniejszyć liczbę rund krytyka, jeśli czas planowania urośnie.

---

# §XVII — 2026-11-22: Audyt XII — pierwsze przebiegi na żywo po §XVI (`01`, `02`), doctesty planu i błąd Gate 3

**Analizowane artefakty:** `adk/workspace/benchmarks/{01_rl_tictactoe,02_ml_anomaly_detection,03_graph_pathfinding}/logs/events.jsonl`, wygenerowany kod i `evolved_adk/state/hypergraph.json` w `02`, `scripts/analyze_planning_evolution.py`, `adk/orchestrator.py`, `adk/hypergraph/{oracles,validate}.py`, `adk/orchestration/{plan_stages,plan_change,fragment_replan}.py`, prompty planowania.

## §XVII.1. Co potwierdziły logi i ręczna inspekcja kodu

1. **Planowanie etapowe jest wolne i hałaśliwe na drobiazgach:**
   - `01_rl_tictactoe`: 36 z 63 min (57%) na planowanie (`PLAN_OUTLINE_CHECKED` ×3, `PLAN_MODULE_CHECKED` ×13, `PLAN_FUSED` ×3, `PLAN_MODULE_REOPENED` ×3).
   - Ze wszystkich 30 werdyktów `VERDICT=FAIL` w `02` aż **21–23/30** było **niemożliwe do spełnienia** niezależnie od kodu:
     - **11× `rs_ensemble.py` (`R1_3`–`R5_1`):** doctest w `predict`/`predict_scores` zawierał `>>> det.fit(X)` z oczekiwanym `<RSADetector object>`, podczas gdy Python wypisuje `<rs_ensemble.RSADetector object at 0x...>`, a `oracles.Checker` używa `doctest.ELLIPSIS` bez `...` w stringu.
     - **6× `baselines.py` (`R1_1`, `R2_1`):** błędy arytmetyczne planisty w Z-score (`10.0` zamiast `1.4084`, `[0, 0, 0, 1]` zamiast `[0, 0, 0, 0]` przy `np.std(..., ddof=0)`, `[1.0, 0.0, 1.0]` zamiast `[1.2247, 0.0, 1.2247]`).
     - **4× `evaluation.py` (`T11`, `R1_2`):** błędy arytmetyczne planisty (`(1.0, 0.5, 0.67, 0.75)` i `(0.5, 1.0, 0.67, 0.75)` zamiast poprawnego `(0.5, 0.5, 0.5, 0.5)`).
     - **2× `baselines.py` (`T7`):** mieszane (`nan` od kodera + błędne `10.0` w planie).
     - Pozostałe 7: `3× T9 rs_ensemble.py` (błędy kodera `TypeError`/`IndexError`), `2× T13 figures.py` (naprawione w 3. próbie), `2× T12 test_evaluation.py`.
   - Ręczna inspekcja `code/{rs_ensemble,baselines,evaluation}.py` w `02` potwierdziła, że kod napisany przez `seed_coder` był w większości poprawny i czytelny.

## §XVII.2. Zidentyfikowane błędy architektoniczne

1. **Doctesty w planie wymuszają dokładne liczby zamiast własności i przypadków brzegowych:** mimo wzmianki o własnościach w `plan_module.md` i `task_planner.md`, oba prompty wprost zachęcają do `round(float(x), 4)`, `x.tolist()` i ręcznie liczonych wartości dziesiętnych przed istnieniem implementacji.
2. **Martwa pętla `DOCTEST_DISCARDS_RETURN` (`validate.py`) ↔ `check_behaviour` (`oracles.py`):**
   - `validate._discarded_returns` odrzuca gołe `det.fit(X)` bez wyjścia (`SPEC_AMEND_REJECTED` w `R3` i `R5` w `02`), a `check_behaviour` odrzuca `<RSADetector object>`.
   - Dodatkowo `oracles._example_symbol` przypisuje błąd przykładu z docstringa `predict` do `RSADetector.fit` (ostatniego wywołania w linii), myląc kodera i planistę; `AMENDMENTS_PER_MODULE = 2` w `plan_change.py` blokuje dalszą naprawę specyfikacji.
3. **Asymetria krytyków:** `module_critic_guard.md` i `plan_critic_guard.md` oznaczają błędy `doctest` jako zawsze nieblokujące ostrzeżenia, przez co zabójcze doctesty przechodzą do fazy budowy, a krytycy marnują czas na drobiazgi ciał funkcji.
4. **Błąd atrybucji w Gate 3 (`orchestrator.py::_defend`) w `01_rl_tictactoe`:**
   - W `R3_1` (`figures.py`) poleciało `DATA_FAILED` (błąd wykonania wykresów), mimo to `R3_1` dostało `VERDICT=PASS` i `figures.py` stan `verified`.
   - Rozdziały 4–6 (`T12`–`T14`) zostały w `TASK_WAITING` (brak świeżego `results.csv`), więc kolejka wywołała `_defend(state, defense_task)`, gdzie `defense_task` to było ostatnie zadanie (`R3_1`, `figures.py`).
   - Audyt zgłosił `Incomplete thesis: missing chapters in thesis.md`, ale `failed_file` zostało na `figures.py`, więc `self._code_vertex_of(final_report) is not None` (`orchestrator.py:337`) oznaczyło moduł kodu `figures.py` jako `failed` i zatrzymało przebieg (`PRZEPLANOWANIE BEZ POSTEPU`).
5. **W `03_graph_pathfinding` (jeszcze stary `task_planner`):** 13× zmyślone klucze cytowań przez `seed_writer` (`dijkstra1959`, `wah2016heuristics`), 3× `Import contract violation` w `experiment.py` oraz błędna wartość w docteście `octile_distance` (`5.8284`).

## §XVII.3. Plan napraw (do zrobienia)

1. **Doctesty w planie → wyłącznie niezmienniki, kształty i przypadki brzegowe:**
   - Zmienić `plan_module.md`, `task_planner.md` i `plan_change_guard.md`: zakazać ręcznie liczonych liczb zmiennoprzecinkowych/list oraz `repr()` obiektów (`<Class object>`); wymagać asercji własności, typów, kształtów i przypadków brzegowych (`det.fit(X) is det`, `scores.shape == (...)`, `bool(np.isfinite(scores).all())` dla zerowej wariancji itp.). Szczegółowe testy jednostkowe zostają wyłącznie w `seed_tester` po weryfikacji modułu.
2. **Walidator doctestów (`adk/hypergraph/validate.py`, `oracles.py`):**
   - Odrzucać w planie oczekiwane wyjścia w formacie `<... object>` bez `...` (eliminacja pętli z `rs_ensemble.py`).
   - Rozważyć poprawę `_example_symbol` lub ograniczenie `check_behaviour` do asercji własnościowych.
3. **Naprawa Gate 3 i `DATA_FAILED` (`adk/orchestrator.py::_defend` + weryfikacja `figures.py`):**
   - Nie przypisywać błędów brakujących rozdziałów (`Incomplete thesis` / `factual_audit`) modułowi kodu z `defense_task`.
   - Sprawdzić, dlaczego `DATA_FAILED` podczas `R3_1` (`figures.py`) pozwoliło oznaczyć `figures.py` jako `PASS` / `verified`.
4. **Jakość blokad krytyków planowania bez cięcia rund (`adk/orchestration/plan_stages.py`, `*_critic_guard.md`):**
   - **Decyzja użytkownika:** nie ograniczać liczby rund krytyków (zostawić „do 3 razy sztuka”, żeby drobne poprawki domykać w planie zamiast tracić czas w naprawach budowy); zamiast tego jawnie zakazać blokowania na szczegółach implementacyjnych nieistniejących ciał `...` (brakujące importy używane tylko w ciele, wewnętrzne atrybuty).
5. **Narzędzia analizy (`scripts/analyze_planning_evolution.py`) (opcjonalnie):**
   - Dodać automatyczne grupowanie `BEHAVIOUR_MISMATCH` na prawdopodobne błędy planu (`expected <... object>`, `SPEC_AMENDED`/`SPEC_KEPT` na tym samym przykładzie) vs błędy kodera (`TypeError`/`IndexError`/`AttributeError` w kodzie).

## §XVII.4. Wdrożono plan z §XVII.3 (2026-11-22, decyzja użytkownika: „cały plan od razu”)

1. **Doctesty planu** (pkt 1–2). Prompty `plan_module.md`, `task_planner.md`, `plan_change_guard.md`: przykład = własność, kształt albo przypadek brzegowy, nigdy liczba policzona w głowie. Sam prompt nie wystarczył (`plan_module.md` już prosił o własności, a planista liczył `1.4084` ręcznie), więc **egzekwuje to kod**: `validate._unsound_expectations` (część `code_violations`, więc także poprawek planu `plan_change`) odrzuca oczekiwany wynik z dziesiętną o ≥3 cyfrach znaczących (`DOCTEST_HAND_COMPUTED`) i wydruk obiektu `<Klasa object>` bez `...` (`DOCTEST_OBJECT_REPR`). Nie łapie błędnej liczby o 1–2 cyfrach (`10.0` zamiast `1.4084` zostałoby przepuszczone tylko wtedy, gdyby planista napisał `10.0`; to jest znana luka).
2. **`oracles._example_symbol`**: wyjątek wskazuje symbol, w którym został rzucony (`where.function`), niedopasowanie wartości — wywołanie położone w przykładzie ostatnie (nie ostatnie na liście symboli); koniec mylenia `predict` z `fit`.
3. **Gate 3 / `DATA_FAILED`** (pkt 3): (a) uwaga dokumentu (`Incomplete thesis`, wskaźniki) przy `is_final_gate` i zielonym kodzie wskazuje `thesis.md`, a nie `node_path` zadania obrony (`verification.py`); (b) błąd uruchomienia `plots` obciąża zadanie modułu `plots` (`governs_results` obejmuje teraz zadeklarowany moduł wykresów, nie tylko punkt wejścia). Testy `test_audit_xvii.py` padają na kodzie sprzed zmiany.
4. **Krytycy planowania** (pkt 4, bez cięcia rund): `module_critic_guard.md` i `plan_critic_guard.md` zabraniają blokady na szczegółach ciał; **w kodzie** krytyk modułu i krytyk główny dostają `stub_source(...)` zamiast surowego źródła (`plan_stages._module_stage`, `plan_spec._plan_review`): planista pisał ciała mimo zakazu w prompcie i krytyk blokował na `import csv` w ciele.
5. **`scripts/analyze_planning_evolution.py`** (pkt 5): `behaviour_split` dzieli `BEHAVIOUR_MISMATCH` na „plan” (repr obiektu, przykład pada we własnym kodzie), „koder” (wyjątek w implementacji) i „nie wiadomo” (oczekiwana ≠ wynik). Na `02`: 11 + 4 plan, 2 koder, 11 nie wiadomo (z 28).

# §XVIII — 2026-11-22: ewolucja po krytyku planowania

`orchestration/plan_evolution.py` (`_learn_from_critic`): blokada krytyka planowania (szkicu, modułu, głównego) = porażka autora (`plan_outline` / `plan_module`), zapisana w `failure_ledger[category_log]` z kategorią `critic`. Gdy ten sam autor ma blokady w ≥2 **nowych** miejscach (kursor `_critic_cursor` od ostatniej ewolucji tego autora), wywoływany jest architekt (LRM), a reguła trafia do `agents/planning/<autor>.md` piaskownicy tego przebiegu; planista czyta prompt przy każdym wywołaniu, więc następny moduł już z niej korzysta, a uczenie trwa przez cały przebieg (po każdej kolejnej parze nowych miejsc). Skuteczność mierzy istniejąca konsolidacja (`agent_mutator._effective_rules`, okno ≥3 cykli). `evolution.py`: planiści spoza rejestru (`_PLANNING_AUTHORS`) nie są podmieniani na `seed_coder`. Piaskownica jest per zadanie, więc reguły nie przechodzą między benchmarkami. Testy: `test_plan_evolution.py`.

**Otwarte (nie wdrożone, do decyzji):** (a) `BEHAVIOUR_MISMATCH`/`SPEC_EXAMPLE_INVALID` dowodnie z przykładu planu liczyć jako porażkę `plan_module` w ewolucji (dziś architekt dostaje wzorzec `behaviour` i pisze regułę dla `seed_coder`); (b) fabrykowane klucze cytowań `seed_writer` w `03` (§XVII.2 pkt 5) bez poprawki w planie; (c) łamacz pętli: ten sam przykład, który padł tak samo po `SPEC_AMEND_REJECTED`, nie wraca w kolejnej rundzie przeplanowania.

## §XVII.5. Pierwsze przebiegi na żywo po §XVII–§XVIII (2026-11-22, 01 i 02): oba `PLAN_REJECTED`, dwie przyczyny w harnessie

Przebiegi z 22.11 (01: 34 min, 02: 7 min) nie zbudowały planu. Nowe reguły z §XVII.4 nie zadziałały ani razu (`DOCTEST_HAND_COMPUTED`/`DOCTEST_OBJECT_REPR` = 0 w obu `events.jsonl`); odrzucenia miały inne, wcześniejsze przyczyny:

1. **02 (7 min): `provided_name("class ZScoreDetector: <Class>")` zwracało `class`.** Szkic obiecał moduł jako `class X: <Class>`, a harness wziął pierwszy token jako nazwę symbolu i żądał symbolu `class` (6 prób modułu, `PLAN_REJECTED`). Naprawa: `plan_outline.provided_name` zdejmuje wiodące słowo kluczowe (`class`, `def`, `async def`, `function`, `const`).
2. **01 (34 min): zakleszczenie przy rewizji szkicu.** Rewizja szkicu zmieniła `provides` modułu `baseline.py` (zniknęło `evaluate_random_agent`), a zamrożony wcześniej `experiment.py` nadal je importował; autor `baseline.py` dostawał jednocześnie „zgodnie ze szkicem” i „zachowaj nazwy, które importuje odbiorca” (`module_breaks_consumer`). Naprawa: `_module_problems` chroni tylko nazwy, które szkic obiecuje; odbiorca importujący inną nazwę jest ponownie otwierany na swojej kolei przez `USES_UNDECLARED`. Testy `test_audit_xvii.py` (pada bez zmiany).
3. **Nie naprawione (do decyzji):** (a) jedna nieudana część (moduł, który nie zbiega po 3 próbach i eskalacji) kończy całe planowanie `PLAN_REJECTED`, mimo kilkunastu zaakceptowanych modułów; (b) modele piszą źle sformatowane źródło (`unterminated triple-quoted string`, wieloliniowy doctest bez `...`): harness to wykrywa i zwraca, ale 3 próby nie zawsze wystarczają; (c) 01 zrobiło 8 mutacji planistów w jednej fazie planowania (5× `plan_module`, 3× `plan_outline`), a blokady krytyków dalej się powtarzały (te same trzy o `metrics`, `evaluate_random_agent`, `run_experiment`): brak dowodu, że reguły pomagają.

## §XVII.6. Mocki i testy sprawdzają teraz to, co naprawiono (2026-11-22, na prośbę użytkownika)

Do tej pory mocki nie ćwiczyły żadnej z nowych ścieżek (przebieg z 22.11 wywrócił się na tym, czego nie sprawdzał żaden test). Cztery nowe flawy w `mocks/scenarios.py` (`FLAWS`, każdy dzieje się raz, w każdym scenariuszu `0x_*`):

- `outline_promises_with_keywords`: pierwszy szkic pisze obietnice jako `class X: <Class>` / `def f() -> None`. Bez poprawki `provided_name` plan jest odrzucony (test e2e pada: `COMPLETED_WITH_FAILURES`).
- `module_unsound_examples`: pierwszy interfejs modułu wykresów ma ręcznie policzony ułamek i linię kodu bez `>>>`; kod planu odrzuca je (`DOCTEST_HAND_COMPUTED`, `DOCTEST_CODE_AS_OUTPUT`), poprawiony interfejs przechodzi.
- `second_module_critic_blocks`: krytyk blokuje drugi moduł, więc planista zbiera 2 miejsca → architekt (mock dostał gałąź `critic`, wcześniej odpowiadał `SPLIT_AGENT`) → reguła w `plan_module.md` piaskownicy, raz.
- `plot_run_fails`: pierwszy skrypt wykresów rzuca przy uruchomieniu po eksperymencie (zachowuje sygnaturę z planu); `DATA_FAILED`, werdykt FAIL z `failed_file = plot_results.py`, naprawa u autora wykresów.

Test e2e zadania 2 sprawdza skutek każdego flawu w `events.jsonl` i to, że każdy flaw faktycznie się wydarzył (`flaws_left == set()`), bo flaw, do którego przebieg nie dochodzi, to mock, który nic nie testuje. Zakleszczenie rewizji szkicu (nazwa usunięta ze szkicu, zamrożeni odbiorcy ją importują) pokrywa osobny test na etapach planowania (`test_plan_stages.py`), który bez poprawki pada tym samym komunikatem co 01. Uwaga: e2e z `plot_run_fails` nie rozróżnia poprawki `governs_results` (w mocku wykresy budują się przed `core.py`); tę poprawkę chroni test jednostkowy `test_audit_xvii.py`.

# §XIX — 2026-11-22: doctesty wyłączone (decyzja użytkownika)

**Powód:** przykłady wykonywalne w planie okazały się najgorszą pojedynczą przyczyną porażek (§XVII.1: 21–23 z 30 werdyktów FAIL w `02` było niemożliwych do spełnienia niezależnie od kodu), a kolejne reguły walidatora (§XVII.4) nie zadziałały nawet raz w przebiegach z 22.11, bo plan przewracał się wcześniej na innych przyczynach (§XVII.5). Planista nie może uruchomić kodu, więc przykład z policzoną ręcznie liczbą jest zwykle błędny, a krytyk LLM liczy tak samo źle jak on.

**Co jest teraz:** plan nie niesie przykładów wykonywalnych. Zachowanie opisują docstringi słowami (co zwracane: typ, kształt, zakres; konwencje; przypadki brzegowe). Kontrakt modułu = sygnatury + docstringi + σ (symbole, `uses`, pakiety).

**Zmiany:**
- Prompty: `plan_module.md` (blok „Docstrings describe the behaviour in words”, zakaz `>>>`), `task_planner.md`, `plan_change_guard.md`, `module_critic_guard.md`, `plan_critic_guard.md` (bez reguł i kategorii `doctest`), `seed_coder.md` i `seed_tester.md` (bez `behaviour`, wartości oczekiwane z opisu w docstringach i własnego obliczenia w teście).
- `validate.py`: usunięte `_discarded_returns`, `_unsound_expectations` (wraz z `DOCTEST_*`), uruchamianie doctestów na stubach (`DOCTEST_INVALID_ON_STUBS`); sonda importu zostaje (import stubów, typy stałych).
- `oracles.py`: usunięte `check_behaviour`, `_BEHAVIOUR_PROBE`, `_example_*`; `spec_gate._behaviour_violations` i jego użycie w `verification.py`; `build.spec_from_stub` nie zbiera `behaviour`, `context._spec_view` go nie przekazuje.
- `plan_change.py` i `failure_kinds.py`: bez `BEHAVIOUR_MISMATCH`/`SPEC_EXAMPLE_INVALID` (kategoria `behaviour` znika).
- `repair.py`: `REPAIR_SAME_ERROR` nie kończy szybkich napraw dla naruszenia σ (`API_*`, `TEST_OUTSIDE_SPEC`, `IMPORT_OUTSIDE_SPEC`), żeby następna próba najpierw dała planiście ocenić interfejs (`_amend_spec_if_wrong`).
- Mocki: usunięty flaw `module_unsound_examples` i martwy `_UNRUNNABLE_MODULE`.
- Testy: usunięte testy mechaniki doctestów (`test_audit_vi/vii/xi/xv/xvii`), przepisane tam, gdzie testowały coś jeszcze (σ po powtórzeniu naruszenia, `test_one_hypergraph`), nowe: `test_audit_xix.py` (plan z błędnym przykładem nie jest odrzucany, σ bez `behaviour`, prompty bez `>>>`), `test_audit_xiv.py` (naruszenie σ nie skraca napraw).

**Cena decyzji:** harness traci jedyny oracle zachowania liczony z planu. Wartości sprawdzają teraz tylko testy `seed_tester` (po weryfikacji modułu), więc błąd merytoryczny (np. zły Z-score) przejdzie, jeśli test go nie łapie. To zamiana „plan niemożliwy do spełnienia” na „plan nieweryfikowany co do wartości”; warto zmierzyć w `02`, czy liczba porażek budowy spada bez wzrostu błędów merytorycznych w wynikach.

**Do sprawdzenia na żywo (nie do zrobienia w kodzie):** `03_graph_pathfinding` — czy po ustawieniu `discoverer_researcher` przed rozdziałami nadal pojawiają się nieistniejące klucze `.bib` w `paper_ieee.tex` (§XVII.2 pkt 5).

# §XX — 2026-11-22: diagnoza benchmarków 22.11 (01, 02, 03) i naprawa przeplanowania

**Obserwacje z `events.jsonl` i `hypergraph.json`:**
- **01** (4 rundy `REPLANNED`) i **02** (2 rundy): oba kończą `REPLAN_EXHAUSTED` (`REPLANS_WITHOUT_PROGRESS = 2`); w każdej rundzie ten sam zestaw `failed` (01: `q_agent.py`, `test_tictactoe_env.py`; 02: `synth_data.py` + 3 testy), brak nowego `verified`.
- **03**: `PLAN_REJECTED` — `plan_module` 3× łamał sygnaturę istniejącego `search_grid` (`module_drops_existing` podawał tylko nazwę).

**Przyczyny (potwierdzone w kodzie i w `hypergraph.json`):**
1. `_remember_verdict` ucinał wpis historii do `[:500]`. Głowa raportu pytesta (pasek postępu z paddingiem + bannery `====`) zjadała cały limit, więc `history` i `repair_dossier` nie miały ani asercji, ani tracebacku; w `ANSWER_REJECTED` stały wstęp (~380 zn.) zasłaniał właściwy powód (`TEST_INVALID_ON_STUBS`). Planista przeplanowania nie widział, dlaczego coś padło.
2. `_repair_dossier` dawał tylko plik wierzchołka: padły test bez kodu testowanego modułu, padły moduł bez testów, które go oblały.
3. Brak sprawdzenia, że każdy `failed` (bez nieudanych zależności) dostał zadanie albo wpis w `gaps` (01: `q_agent.py`, 02: `synth_data.py` pomijane w kolejnych rundach). Część „pominięć” w 01 to jednak `dropped` jako „verified or already queued”, nie błąd planisty.

**Wdrożono (2026-11-22, decyzja użytkownika: „wdrożyć wszystkie poprawki”):**
- `spec_gate._essence`: zamiast `[:500]` usuwa pasek postępu i bannery, zwija białe znaki, skraca wstęp `…REJECTED`; limit 900 zn. Zostają linie `E`, `FAILED`, powód odrzucenia.
- `fragment_replan._repair_dossier`: `counterpart_files` (test → kod testowanego modułu; moduł → jego testy; do 3000 zn. na plik).
- `fragment_replan._replan_failed`: pole `uncovered` w `REPLANNED`; w następnej rundzie trafia do `error_feedback` (`replan_failed_instruction(failed, uncovered)`). To tylko ponaglenie — kod sam nie tworzy zadań.
- `agent_texts.module_drops_existing` + `plan_stages`: komunikat zawiera istniejące sygnatury (`def …`/`class …`) utraconych nazw.

**Nie zmieniono:** `REPLANS_WITHOUT_PROGRESS = 2` (rundy były bezowocne z braku kontekstu, nie z braku rund; zwiększać dopiero, gdy nowy przebieg pokaże postęp w 3. rundzie).

**Weryfikacja:** pełna suita 300/300; `_essence` sprawdzony ręcznie na raporcie pytesta i na `ANSWER_REJECTED`. **Nie ma** jeszcze testów jednostkowych `_essence`, `counterpart_files` i `uncovered`, ani przebiegu na żywo — niepotwierdzone, że 03 przechodzi plan i że 01/02 wychodzą z pętli przeplanowania.

**Otwarte:** (a) pętla `SyntaxError` w edycji symbolu testu (01: `test_tictactoe_env.py`, 13 porażek; historia trzyma 4 wpisy); (b) `test_metrics.py:None: The new code of None contains no definition of None` (02) — komunikat o symbolu `None` przy edycji, do zbadania w torze edycji symboli; (c) hipoteza, że `_replan_interfaces` po cichu ignoruje interfejsy plików testowych (`I:{rel}` nie w `h.edges`) — w logach 22.11 niepotwierdzona.


# §XXI — 2026-11-23: benchmarki 22.11 v2 (01, 02) — fałszywy `verified` i przeplanowanie, które nie widzi przyczyny

**Diagnoza (`events.jsonl`, `hypergraph.json`, `task_queue.json`, `llm_interactions.jsonl`; **sprostowanie 2026-11-23 (użytkownik):** wcześniejszy wniosek „strach przed zmianą interfejsu się nie potwierdził” był błędny — `interfaces_changed` niepuste znaczy tylko zmianę sygnatur/kontraktów, nie struktury planu; patrz „Otwarte” niżej):**
- **01 — zakleszczenie.** `tests/test_agent.py` był błędny (`act(0)` zamiast tablicy, `MagicMock` jako env), więc każda wersja `agent.py` padała na `IndexError: array is 0-dimensional`. Test czekał (`T6 WAITING`: „agent.py is not verified yet”), moduł nie mógł zostać `verified` przez ten test. Planista zauważył błąd i dał zadanie naprawy testu, ale `_replan_tasks` odrzuciło je jako „already queued” (T6 był otwarty). `agent.py` przepisano 4 razy.
- **02 — fałszywy `verified`.** `data_generation.py` kończył się na linii 50 bez `return` (`generate_dataset` zwracało `None`), a `T4` dał PASS. W `R1_4` pierwszy werdykt obwinił moduł, zadanie dostał tester (bez prawa edycji modułu) i napisał test z samych komentarzy (bez `assert`); pytest nic nie uruchomił → PASS → oba wierzchołki `verified`. Potem `experiment.py` (T15, R4_1, R5_1) padał na `generate_dataset returned None`, planista go nie widział (dossier: tylko plik wierzchołka i counterpart test↔moduł), a zadanie dla `verified` sąsiada byłoby odrzucone. `done_reason=stop` w każdym wywołaniu: to nie limit tokenów, model sam skończył odpowiedź.

**Wdrożono:**
1. **Guardy bramki zapisu** (`hypergraph/oracles.py`: `assertionless_tests`, `functions_without_return`, `static_defects`; wywołanie w `spec_gate._enforce_spec_on_write` przy zapisie, tylko gdy brak innych naruszeń): `TEST_NO_ASSERTIONS` (test bez `assert`, `pytest.raises/warns/approx/fail`, wywołania `assert*` ani pomocnika asertującego z tego samego pliku) i `FUNCTION_NEVER_RETURNS` (adnotacja zwrotu inna niż `None`/`NoReturn`/`Never`, brak `return <wartość>`, brak `yield`, ostatnia instrukcja nie jest `raise`; pomijane: stuby, `abstractmethod`, `overload`, funkcje zagnieżdżone liczone osobno). Błąd składni → pomijane (ruff/pytest). Obie reguły dopisane do `failure_kinds._SPEC_FINDING` (odrzucenie bramki nie zasila ewolucji).
2. **Zadanie przeplanowania na wierzchołku z otwartym zadaniem** nie jest już odrzucane: nadpisuje `description` otwartego zadania (`updated` w `REPLANNED`).
3. **`force_ready`**: zadanie (nowe lub otwarte) na teście, którego moduł ma stan `failed`, ma flagę jednorazowego pominięcia `readiness` (`schedule._task_order` zdejmuje ją przy pierwszym ocenianiu, drugi raz test znowu czeka na moduł); zadania z flagą idą w kolejce przed modułem — moduł jest oceniany już poprawionym testem. Wcześniej: test wiszący na `verified` modułu, który padał przez ten test.
4. **Dossier: `dependencies`** (stan i kod modułów, których używa wierzchołek `failed`, do `DEPENDENCY_CHARS` = 4000 zn. na plik).
5. **Cofnięcie `verified → stale`** (`_reopenable`, `_replan_tasks`): planista może dać zadanie dla jednego zweryfikowanego modułu z `dependencies` albo modułu, który sprawdza padły test; **najwyżej jeden na rundę, każdy moduł najwyżej raz w przebiegu** (`_replan_reopened`). Reszta zadań na `verified` nadal odrzucana. Zdarzenia: `VERTEX_STATE … by=REPLAN_REOPENED`, `REPLANNED.reopened`/`updated`.
- Teksty: `agent_texts.replan_failed_instruction` i `agents/planning/task_planner.md` (wyjątek od „nie dotykaj `verified_do_not_touch`”, `dependencies`, błędny test jako zadanie na teście).

**Weryfikacja:** `tests/test_replan_reopen.py` (14 testów); pełna suita 314/314; ruff czysty. Guardy puszczone na 22 plikach `code/` z benchmarków 01–04: 3 trafienia, wszystkie prawdziwe (`01 test_agent.py`, `02 data_generation.py`, `02 test_data_generation.py`), zero fałszywych. **Nie ma** przebiegu na żywo — niepotwierdzone, że 01/02 teraz wychodzą z pętli.

**Uzupełnienie tego samego dnia — przegląd testu przed kolejną naprawą modułu (`failure_attribution._test_to_review`, `repair.py`):** po przejściu walidacji na stubach harness domniemywał, że test jest poprawny; zły typ wejścia (01: `act(0)`) widać dopiero na prawdziwym module, więc winny był moduł (4 przepisania). Reguła: moduł, którego historia ma ≥ 2 wpisy „Pytest failure” z nazwą tego samego testu, przy teście nie-`verified` i nie-`failed` → **raz** na parę (moduł, test) naprawa trafia najpierw do autora testu (`TEST_REVIEW`, notatka `agent_texts.test_review_before_module_repair`: sprawdź wejścia i oczekiwane wartości, jeśli test poprawny — nie zmieniaj niczego). Przegląd **nie zużywa próby naprawy** (`repair_attempts = attempt - 1`), nie uruchamia skrótu `REPAIR_SAME_ERROR`, i działa także w gałęzi „pełnego cyklu” (01 wchodził tam przez ten skrót). Testy: `test_replan_reopen.py` (+2), suita 316/316.
**Skutki uboczne i zabezpieczenia:** (1) +1 wywołanie SML na parę, nie więcej (zbiór `_reviewed_tests` w przebiegu; po restarcie przebiegu zeruje się); (2) tester mógłby „naprawić” poprawny test pod wadliwy moduł i ukryć błąd — stąd wprost „jeśli poprawny, zostaw”, ograniczenie do testów, które nigdy nie przeszły, i brak przeglądu po `verified`; (3) jeśli tester nic nie zmieni, kod budowniczego może zgłosić wyjątek „brak zmian” — trafia do `builder_error` tej jednej próby, nie psuje budżetu; (4) niepotwierdzone na żywo, czy SML (qwen 4b) potrafi zostawić poprawny test bez zmian.

**Otwarte (2026-11-23, uwagi użytkownika; niewdrożone, do decyzji):**
- **O1. Planista nie zmienia struktury plików.** W 01 i 02 przez wszystkie rundy przeplanowania wymagał tych samych plików (01: `agent.py`, `q_agent.py`; 02: `data_generation.py`, `experiment.py`), choć mógł je podzielić na mniejsze; ten sam wierzchołek padał 4×, a „naprawą” było przepisanie tego samego pliku. Zmiana sygnatur ≠ zmiana kształtu plików. Wdrożone w §XXI poprawki (guardy, `force_ready`, `dependencies`, cofanie `verified`) tego **nie** dotykają. Do zbadania: czy prompt/kod przeplanowania (`task_planner.md`, `fragment_replan._replan_interfaces`) wymusza ten sam zbiór wierzchołków; propozycja: po N porażkach tego samego wierzchołka jawnie dopuścić jego podział (nowe pliki + przepięcie testów).
- **O2. Przypisanie winy test ↔ moduł musi być kontrolowane, nie domniemane.** Testy powstają przed modułami (§VII.12: „testy przed implementacją”, walidacja na stubach łapie tylko to, że test pada wyłącznie z `NotImplementedError`), więc poprawność wejść i oczekiwanych wartości testu wychodzi dopiero na prawdziwym module. Obecna kontrola w `failure_attribution.py` to heurystyki: (1) ramka w kodzie → moduł; (2) tylko ramka testu i wyjątek z `_TEST_MISUSE` → test, każdy inny (np. `AssertionError`, `IndexError` z nieprawidłowego wejścia) → moduł; (3) `_suspect_test` → test tylko gdy moduł jest już `verified`; (4) `_test_to_review` → przegląd testu **raz** na parę, dopiero po ≥ 2 porażkach i tylko dla testu nie-`verified`. Luki: pierwsze 2 porażki zawsze idą na moduł; po przeglądzie (raz) wina znów domyślnie na moduł; test już `verified` jest zaufany bezwarunkowo (zakleszczenie z (d) niżej); brak sprawdzenia „obu” naraz, gdy nie wiadomo, kto zawinił. Propozycja do decyzji: przy porażce testu, który nigdy nie przeszedł na tym module, od pierwszej próby dawać naprawiającemu **oba** pliki (lub najpierw deterministyczny przegląd wejść testu wobec σ modułu) i wymagać wskazania winnego w odpowiedzi, zamiast zgadywać z typu wyjątku.

**Ryzyka i granice:** (a) `FUNCTION_NEVER_RETURNS` ocenia cały plik, nie tylko dotkniętą funkcję: autor poprawki innej funkcji dostanie uwagę także o starym defekcie w pliku (to prawdziwy defekt); (b) po cofnięciu `stale` testy modułu (`verified`) nie są pisane od nowa — jeśli były puste, zostają puste (guard łapie je dopiero przy kolejnym zapisie tego testu); (c) `force_ready` raz uruchamia test mimo `failed` modułu: werdykt zrzuca winę na moduł → `TASK_DEFERRED`, bez pętli; (d) zakleszczenie, w którym zły test jest już `verified`, nie jest objęte.


# §XXII — 2026-11-23: przyczyny porażek 01 i 02 (przebieg 22.11 v2) i plan napraw (do decyzji, nic niewdrożone)

Źródło: `events.jsonl`, `hypergraph.json`, `llm_interactions.jsonl` obu benchmarków (przebieg sprzed §XXI) i kod. Uzupełnia i sprostowuje §XXI (zdanie o „strachu przed zmianą interfejsu”).

**Przyczyny (potwierdzone):**
1. **Struktura plików zamrożona w kodzie, nie w „strachu” planisty.** `fragment_replan._replan_tasks`: `target_node` spoza H → `dropped` „not in the plan”; `_replan_interfaces`: interfejs modułu bez `I:{rel}` w H jest po cichu pomijany (bez logu); zmieniać wolno tylko moduły `failed`. Prompt `task_planner.md` radzi „split into smaller tasks, one function each”, ale kod dopuszcza jedno zadanie na wierzchołek (drugie nadpisuje opis pierwszego). Podział pliku jest więc niewykonalny, a ten sam plik jest przepisywany od zera (01: `agent.py` ~150 linii, 4×).
2. **Wina z ramki tracebacku.** `failure_attribution._pytest_culprits`: jakakolwiek ramka spoza testu → winny moduł, także gdy zawinił zły test (01: `MagicMock` jako env, `act(0)`; `IndexError` w `agent.py`, `failures=10`). Zły test leży w repo do dziś.
3. **Dossier bez testu.** W 01 planista w rundzie 1 zauważył błąd testu i dał zadanie, ale odrzucono je jako „already queued” (naprawione w §XXI.2); w rundach 2–3 test (`written`, nie `failed`) nie był w dossier, planista zmyślał wymagania dla `agent.py`.
4. **Zmiana interfejsu nie unieważnia testów.** `plan_change._apply_amendment` podmienia σ i blueprint; testy modułu zostają bez przeglądu. W 01 interfejs `agent.py` przepisano w każdej z 3 rund przy niezmienionym teście.
5. **Sprzeczność test ↔ interfejs, a typ zwracany niesprawdzany.** 02: interfejs `predict -> Tuple[ndarray, ndarray]`, test `len(predictions) == n_samples` (`assert 2 == 10`, 4 próby modułu); moduł zaakceptowany po zmianie na `np.ndarray`, blueprint nadal mówi `Tuple`. `observe.diff` porównuje tylko parametry (`params`), nie `returns`. 02 `base_detector`: docstring „get_anomaly_scores po predict()”, test woła po `fit` — sprzeczność w samym planie, naprawiano moduł.
6. **Reszta:** 02 `experiment.py`: `F821 N_ESTIMATORS` (SML gubi stałe przy przepisaniu pliku) i `generate_dataset returned None` (fałszywy `verified`, §XXI.1). 02 w rundach 3–5 robiło postęp (3 moduły `verified`), zatrzymanie dopiero na `experiment.py`.

**Niezweryfikowane:** ładunek dossier w rundach 2–3 (wniosek z kodu `_repair_dossier` i odpowiedzi planisty); logi sprzed §XXI, więc nie wiadomo, ile z pkt 3 i 6 już działa.

**Plan (przeprojektowany, poprawiony po przeglądzie 2026-11-23 — zasady uniwersalne zamiast doraźnych łat):**

- **U1 + U3 — jedna kolejka „test do przeglądu” (`TEST_REVIEW`) z dwoma wyzwalaczami.**
  - *Zasada:* krawędź `I:{module}` jest kontraktem, od którego zależą testy `tests_of(module)`. Test jest przeglądany (raz na wersję σ) gdy (a) moduł padł na nim ≥ 1 raz, a test nigdy nie był `verified` (U3, próg obniżony z 2), albo (b) funkcjonalnie zmieniono σ modułu (zmiana `symbols`/`params` lub adnotacji zwrotu — nie samych docstringów) i moduł pada na tym teście (U1, także na teście `verified`).
  - *Dlaczego przegląd, a nie `stale`:* `stale` uruchamia test ponownie, ten pada na module i znowu obwinia moduł (§XXI, ryzyko b).
  - *Budżet (uwaga recenzenta):* para (moduł, test) przeglądana najwyżej raz na wersję σ — `_apply_amendment` czyści parę z `_reviewed_tests` i wpisuje testy modułu do `_pending_review`; przegląd zdejmuje z `_pending_review` i wpisuje do `_reviewed_tests`. Przegląd nie zużywa próby naprawy i nie uruchamia skrótu `REPAIR_SAME_ERROR`. Gdy tester nic nie zmieni (builder zgłasza „brak zmian” → `builder_error` tej próby), kolejna iteracja naprawia już moduł, bo para jest w `_reviewed_tests` (test jednostkowy). Najgorszy skutek błędu heurystyki: wcześniejsze `COMPLETED_WITH_GAPS` po wyczerpaniu budżetu, nie zawieszenie.
  - *Ładunek recenzenta:* notatka zawiera pełne źródło planowanego interfejsu modułu (z adnotacjami zwrotu i docstringami), bo σ w kontekście testera ma tylko `symbols`/`params` — sprzeczność typu 02 (`predict -> Tuple` vs `len == n`) bez tego nie jest widoczna. Recenzent dostaje wprost: „jeśli test poprawny, nie zmieniaj niczego”.
- **U2 etap 1 — tylko jawne logowanie.** Każde pominięcie w `_replan_interfaces` (moduł spoza `failed`, brak `I:{rel}`) → `SPEC_AMEND_SKIPPED` z powodem, nigdy ciche `continue`.
- **U2 etap 2 — podział pliku i nowe moduły w przeplanowaniu (do decyzji, razem z sekwencją zadań).**
  - *Zasada:* nowy moduł przechodzi **tę samą** bramkę co plan (`code_violations` + `spec_from_stub` + dopisanie krawędzi do `H`).
  - *Dlaczego nie sekwencja zadań na jednym wierzchołku w etapie 1:* weryfikacja zwraca FAIL `NOT_IMPLEMENTED`, gdy jakakolwiek funkcja pliku jest jeszcze stubem, więc zadanie „metoda 1 z 3” uruchomiłoby naprawę. Sekwencja per wierzchołek wymaga odroczenia weryfikacji do ostatniego podzadania (zmiana w `verification` i `repair`); podział na prawdziwe wierzchołki tego problemu nie ma, a odpowiada na obserwację z O1.
- **U4a — krytyk modułu pyta o spójność metod** (`module_critic_guard.md`, kategoria `consistency`): kolejność wywołań i adnotacje zwrotu w docstringach metod jednej klasy (np. `fit` → `predict` ↔ `get_anomaly_scores`). Blokuje tylko pewna sprzeczność.
- **U4b — `API_RETURNS` w `observe.diff`** z normalizacją aliasów (`Tuple`/`tuple`, `List`/`list`, `Optional[X]`/`X | None`, `NDArray`/`np.ndarray`): po pomiarze. Przeniesie konflikt 02 na jawny (kod ma zwrócić tuple, test chce tablicę), rozstrzyga go dopiero przegląd z σ (U1+U3).
- **U5 — podpowiedź przy `F821` (wdrożone 2026-11-23):** D2 podawał linię importu tylko dla nazwy deklarowanej przez dokładnie jeden *inny* moduł. Teraz (a) `uses` własnego σ rozstrzyga nazwę niejednoznaczną (`importable_names`), (b) stała, którą deklaruje σ samego pliku (02: `N_ESTIMATORS`, `SUBSPACE_DIMENSION`), dostaje wskazówkę „zdefiniuj ponownie na poziomie modułu” (`import_hints.own_declarations`, `agent_texts.OWN_NAME_HINT`). Harness niczego nie wstawia (D2). Ograniczenie: nazwy ze starej wersji pliku, której nie ma w σ, nie są podpowiadane.

**Kolejność:** (1) domknięty §XXI; (2) **wdrożone 2026-11-23:** U1+U3, U2 etap 1, U4a, U5; (3) po pomiarze na żywo: U4b, U2 etap 2.

**Weryfikacja po wdrożeniu (2026-11-23):**
- `ruff check adk tests` czysty; `tests/test_replan_reopen.py` 16/16.
- W łączonym przebiegu `test_replan_reopen.py` + `test_audit_xi.py` + `test_layer4_and_orchestrator.py` padł 1 test (`test_the_failed_part_is_re_planned_from_its_dossier` — w izolacji przechodzi). **Przyczyna:** ostatni test w [tests/test_replan_reopen.py#L282](file:///d:/studia-local/Artificial-Degree-Printer/tests/test_replan_reopen.py#L282) nadpisuje `orch.logger.log_event = lambda ...` bezpośrednio na singletonie `get_process_logger()`, przez co wszystkie kolejne testy w sesji przestają zapisywać zdarzenia do `events.jsonl`. Naprawa: użyć `monkeypatch.setattr`.

**Ryzyka:** U3 dodaje 1 wywołanie SML na parę (moduł, test) na wersję σ; SML (qwen 4b) może „poprawić” poprawny test (stąd „jeśli poprawny, nie zmieniaj”); U1 cofa jedynie *przegląd* (nie stan testu), więc zły `verified` test nie jest wykrywany, dopóki moduł nie padnie na nim; U4b bez normalizacji typów odrzucałby równoważne adnotacje; U2 etap 2 jest największą zmianą (`H`, harmonogram i `_clean_task` zakładają stałą listę wierzchołków).


# §XXIII — 2026-11-23: nowy 01 (po §XXII) — jedna reguła: błąd na granicy dwóch plików, winny może być każdy sąsiad z tracebacku

**Jedna przyczyna za 01 v2, 02 i nowym 01.** Błąd na granicy dwóch plików, w którym winny jest sąsiad (zły test, wywołujący, zależność), a harness blokuje jego ruszenie i każe przepisywać ofiarę. Dotąd łataliśmy to kierunkami po kolei: `tests_of(module)` (§XXI), `dependencies` w dół (§XXI), a nowy 01 pokazał kolejne dwa: **wywołujący w górę** i **test innego modułu**.

**Nowy 01 (przebieg po §XXII):** `agent_qlearn.py` przepisano ~5×, a winny był `trainer.py` (`verified`): przekazywał obserwację `(list[int], int)` tam, gdzie σ agenta deklaruje `tuple`; `TypeError: unhashable type: 'list'` padał w agencie, więc atrybucja po najgłębszej ramce wskazywała agenta. Planista w rundzie 1 napisał wprost „trainer.py passed a list as state”, ale `_reopenable` znało tylko `dependencies` (w dół), więc nie mógł cofnąć wywołującego. `test_trainer.py` (asercja `q_agent.q_table` jest `np.ndarray`, σ mówi `dict`) też nigdy nie przeszedł, a `_test_to_review` patrzył tylko na `tests_of(module)`, więc nie trafił do przeglądu. Niepotwierdzone: treść ostatniego błędu `agent_qlearn.py` (wniosek z kodu i historii).

**Reguła (wdrożona 2026-11-23):** każdy sąsiad (w dół i w górę) nazwany w błędach wierzchołka `failed` jest podejrzany.
1. **Przeplanowanie** (`fragment_replan._dependent_sources`, `_reopenable`): dossier ma `dependents` (stan i kod modułów i testów, które używają wierzchołka lub na niego czekają **i** których plik pada w jego historii błędów; `_mentioned` dopasowuje ścieżkę, nie podciąg: `trainer.py` ≠ `test_trainer.py`). Zweryfikowany sąsiad z `dependencies` lub `dependents` może zostać cofnięty (`verified → stale`, najwyżej 1 na rundę, każdy raz w przebiegu). Prompt `task_planner.md` i `replan_failed_instruction` opisują `dependents` i przypadek „wywołujący przekazał złą postać”.
2. **Przegląd testu** (`failure_attribution._test_to_review`): kandydatem jest każdy test, na którym moduł padł (własny albo innego modułu), jeśli nie był `verified`; notatka recenzenta zawiera interfejsy obu modułów (blamowanego i testowanego).
3. **Kontekst wywołania** (`findings._from_pytest`, `agent_texts.CALL_SITE_HINT`): gdy kod, który rzucił, był wywołany z innego modułu (nie z testu), finding dopisuje „called from X.py:N (`linia`)” i prosi o sprawdzenie argumentu względem σ.

**Weryfikacja:** `tests/test_replan_reopen.py` (27 testów, sekcja §XXIII); ruff czysty. **Nie ma** przebiegu na żywo.

**Granice:** (a) sąsiad bez wzmianki w błędach nie jest podejrzany (żeby nie cofać wszystkich użytkowników); (b) cofnięcie dotyczy jednego sąsiada na rundę; (c) koszt: 1 wywołanie SML więcej na parę (moduł, test) także dla testów innych modułów; (d) rozjazd kodowania między modułami (`environment` ↔ `agent`) nie jest łapany na etapie planu — krytyk modułu ma punkt 2, ale w 01 go nie złapał (niezbadane).

**Wstrzymane (decyzja użytkownika):** U4b (`API_RETURNS`) i U2 etap 2 (podział plików) — po pomiarze tej reguły. Sekcje §XXI i §XXII zostają jako zapis diagnozy; obowiązujący jest ten wpis i zasada wyżej, nie lista punktów.

**Uzupełnienie §XXIII — agenci widzą interfejs, z którego mają pisać (2026-11-23, wdrożone).** Sprzeczność prompt ↔ kontekst: `seed_tester.md` każe brać oczekiwane wartości z docstringów interfejsu, `seed_coder.md` mówi, że tester widzi interfejsy planu, a `_context_for` dawał obu tylko `_spec_view` (nazwy, parametry, typy stałych; bez adnotacji zwrotu, docstringów i typów atrybutów, a tester nie widział nawet źródła testowanego modułu). To tłumaczy testy sprzeczne z σ (01: `q_table` jako `np.ndarray` przy σ `dict`; 02: `len(predict(X))` przy zadeklarowanej krotce) i zgadywane wywołania (01: `env.step` jako 3-krotka, plansza jako lista tam, gdzie σ deklaruje krotkę). Zmiana (`orchestration/interface_view.py`, `context._context_for`): `specification[<moduł>]["interface"]` = pełne źródło interfejsu z blueprintu dla testowanego modułu (≤ 6000 zn.) i wycinek użytych nazw (z `uses`, klasa z metodami i docstringami, ≤ 3000 zn. na moduł, ≤ 9000 łącznie) dla modułów, których używa koder; własny interfejs kodera zostaje w `existing_content`. Przegląd testu (`repair._planned_interface`) używa tego samego helpera. Prompty `seed_tester.md` i `seed_coder.md` opisują pole. Testy: `test_replan_reopen.py` (+3); pełna suita 330/330. **Ryzyko:** dłuższy kontekst dla SML; limity zn. są pierwszym przybliżeniem. **Powiązanie:** interfejs jest teraz kontraktem, do którego piszą agenci, więc zaakceptowany moduł łamiący go po cichu (typ zwracany niesprawdzany) podnosi wagę U4b. **Nie zmieniono** σ (brak `returns` i typu atrybutu w `spec_from_stub`) — osobna decyzja razem z U4b. Pomiar po benchmarku: liczba `TEST_INVALID_ON_STUBS` i porażek testów na pierwszej próbie, rozmiar promptów w `llm_interactions.jsonl`.


# §XXIV — 2026-11-24: przebieg 01 (`COMPLETED_WITH_GAPS`) — błąd w prozie niszczy dane, PDF `\\` i rzymskie rozdziały (plan do wdrożenia)

Źródło: `adk/workspace/benchmarks/benchmark_summary.json`, `01_rl_tictactoe/logs/events.jsonl`, `01_rl_tictactoe/evolved_adk/state/{validation_report.json,factual_audit.json,failure_ledger.json}`, `01_rl_tictactoe/academic_blueprint.json`, `01_rl_tictactoe/thesis/{thesis.md,thesis.tex}` oraz kod `adk/`.

**Diagnoza (potwierdzona w logach i kodzie):**
1. **Główny łańcuch porażki (błąd prozy → zepsuty kod → blokada dokumentu):**
   - Część kodowa (`T1`–`T11`) przeszła pomyślnie, `experiment.py` wygenerował `results.csv` i wykresy (`DATA_PRODUCED` o `11:50:13`).
   - W fazie dokumentu (`Q2_CH6`, `R2_1`, `R2_2`) `seed_writer` pisał wskaźniki bez kolumny (np. `\ref_csv{results.csv:q_learning+win_rate}`), ponieważ `_results_targets` (`adk/orchestration/context.py:37`) zwracało w `available_csv_rows` samo `file:method+metric` bez `:value`, a `ref_compiler.py:114-120` zgłaszał mylące `Column 'q_learning+win_rate' not found in 'results.csv'`.
   - `remediation_planner` w `adk/orchestration/repair.py:326-390` (gdzie nie działa filtr z `recovery.py:118`, bo ten drugi jest tylko w `_rebuild_queue`) wygenerował zadanie `R2_2_FIX_1` na `experiment.py`.
   - `seed_coder` zmienił `experiment.py:73` na `turn_player = info['turn']`, podczas gdy `environment.py` zwraca `info = {'current_player': ...}` (w `academic_blueprint.json` w ciele referencyjnym było `turn`, ale docstringi `step()` i `reset()` nie nazywały kluczy słownika). Wywołało to `DATA_FAILED` (`KeyError: 'turn'`) i unieważniło `results.csv` (`stale`, finalnie `csv_rows: 0`).
   - Przy kolejnych próbach (`R3_1` na `thesis.md#ch1`) `verification.py:145-152` nie przekazywał `_last_experiment_error` do zadań na dokumencie, więc `symbolic_auditor` obwiniał `seed_writer` za brak `results.csv` zamiast wskazać `experiment.py`; `R3_2` wisiało jako `TASK_WAITING`, a pętla zakończyła się komunikatem `PRZEPLANOWANIE BEZ POSTEPU`.
   - Dodatkowo `tests/test_experiment.py` ma `2× TypeError` w `track_df` i `F821 Undefined name 'mock_rand'` (z `R2_1_VERIFY_EXP`).
2. **Niezależny błąd kompilacji PDF:** `thesis.md` zawiera podwójnie eskejpowane z JSON-a polecenia matematyczne (`$$ V_\\pi(s) = \\mathbb{E}_\\pi ... $$`, `$v_\\\\pi(s)$` w `thesis.tex`), ponieważ `write_gate.py:382-391` zapisuje `section_content` bez normalizacji `\\` → `\`; `XeTeX` pada na `thesis.tex:39: Missing { inserted`.
3. **Ślepy punkt detektora rozdziałów:** `thesis.md` zawiera `## Rozdział I: Wprowadzenie` oraz `## Rozdział VI: Zakończenie` (obok duplikatów 4/IV, 5/V, 6/VI), ale `_audit_factual_state` (`adk/orchestration/factual_audit.py:94`) szuka wyłącznie cyfr arabskich (`r"^##\s+.*?(\d+)"`), a `thesis_missing_chapters` (`factual_audit.py:27`) również zakłada `\d+`, przez co audyt zgłaszał `chapters_missing: [1, 6]`.

**Plan napraw (zatwierdzony przez użytkownika, do wdrożenia):**
- **A. Główny łańcuch porażki:**
  - **A1.** `_results_targets` (`adk/orchestration/context.py:37`): dla tidy CSV dopisywać `:value` do `available_csv_rows`; poprawić `adk/agents/building/seed_writer.md:34` i sprawdzić `tests/test_prompt_consistency.py`.
  - **A2.** `adk/tools/verification/ref_compiler.py:114-120`: gdy selektor z jednym dwukropkiem pasuje do wiersza `method+metric` w CSV, zwracać komunikat `Pointer selects row X but names no column; append :value` zamiast `Column … not found`.
  - **A3.** `adk/orchestration/repair.py`: wymusić w kodzie, żeby błędy `\ref_csv` / `Column … not found` w prozie trafiały do pisarza; zadanie na `experiment.py` może powstać tylko wtedy, gdy `results.csv` faktycznie nie istnieje albo nie zawiera danej metryki.
  - **A4.** Zabezpieczenie przy zmianie producenta (`adk/orchestration/building.py` / `write_gate.py`): jeśli po zmianie `experiment.py` eksperyment przestaje się uruchamiać (`DATA_FAILED`), zmiana ma zostać odrzucona albo cofnięta, żeby nie unieważniać działającego `results.csv`.
- **B. Błąd wygenerowanego kodu:**
  - **B5.** Kontrakt `info`: sprawdzić i doprecyzować w `plan_module` / `module_critic_guard` (oraz tym, co widzi koder), aby docstringi metod zwracających `dict` jawnie wymieniały nazwy zwracanych kluczy.
  - **B6.** `tests/test_experiment.py` (`2× TypeError` w `track_df`, `F821 mock_rand`): po wdrożeniu A3/A4 sprawdzić, czy problem znika dzięki zablokowaniu zbędnych napraw `experiment.py` przy błędach prozy.
- **C. Błąd niezależny (PDF i audyt rozdziałów):**
  - **C7.** Podwójne ukośniki w matematyce: jedna poprawka przy zapisie sekcji w `write_gate.py` (normalizacja podwójnego escapowania JSON) + guard weryfikacji zgłaszający `\\` przed literą w trybie matematycznym jako błąd (D3: zgłasza, nie naprawia automatycznie).
  - **C8.** Obsługa rzymskich numerów rozdziałów (`I`–`XII`) w `adk/orchestration/factual_audit.py` (`_audit_factual_state` i `thesis_missing_chapters`).
- **Budżet szans (`recovery.py:247`):** podnieść próg `repeated` do `3` (z `2`), aby nie ucinać zbyt wcześnie przebiegów bliskich ukończenia.
- **D. Weryfikacja:** testy jednostkowe dla A1–A3, C7 (i C8), pełne `pytest` i `ruff`, następnie ponowny przebieg benchmarku `01_rl_tictactoe`.



**Wdrożone 2026-11-24 (§XXIV, A1–A4, B5, C7, C8, próg `repeated`):**
- A1 `context._results_targets`: `available_csv_rows` to kompletne wskaźniki `plik:metoda+metryka:value`; `seed_writer.md` zaktualizowany.
- A2 `ref_compiler`: wskaźnik wiersza bez kolumny → „selects a row but names no column: write …:value”.
- A3 `recovery._pointer_fix_is_writers` + `repair._repair_cycle`: gdy dokument padł wyłącznie na wskaźnikach i `results.csv` istnieje, zadanie naprawcze na kod jest kierowane do pisarza. Bez wyników zostaje decyzja planisty.
- A4 `building._guard_results_from_prose_fix` / `_restore_files`: naprawa dokumentu, która zmienia kod i zostawia eksperyment w stanie `DATA_FAILED` (przy działającym wcześniej eksperymencie i istniejącym `results.csv`), jest cofana (plik + `results.csv`), zdarzenie `PRODUCER_CHANGE_REVERTED`. Nie obejmuje napraw kodu wywołanych błędem kodu (zmiana kontraktu może wymagać kolejnych zadań).
- B5 `plan_module.md` / `module_critic_guard.md`: docstring nazywa klucze zwracanego słownika (`info`), wywołujący nie zgaduje.
- C7 `doc_editor._single_backslash_commands` (zapis sekcji `.md`: `\` przed literą → `\`; `\` + spacja/nowa linia zostaje) + guard w `ref_compiler` („Doubled backslash before a command”).
- C8 `factual_audit._chapter_number`: rozdziały rzymskie; `_audit_factual_state` używa `thesis_missing_chapters`.
- `recovery._rebuild_queue`: powtórzony audyt zatrzymuje przebieg od generacji 3 (było 2).
- Testy: `tests/test_audit_xxiv.py` (8), `test_rebuild_queue_detects_oscillating_failures` dostosowany; `pytest` 343 OK, `ruff` czysty. **Nie ma** przebiegu na żywo.


# §XXV — 2026-11-24: wznawianie przebiegu ze stanu (nie powtarzamy zweryfikowanych plików)

**Cel (użytkownik):** historia agentów jest zapisana, więc przebieg można wznowić od jej stanu zamiast budować od zera idealnie wykonane pliki.

**Co jest zapisane i skąd:** piaskownica `_evolved_adk_state/<zadanie>/{state,agents,workspace}` (przebieg zakończony, zatrzymany lub zawieszony) albo folder wyników `benchmarks/<zadanie>/` z dysku lub commita (`evolved_adk/{state,agents}` + `code/`, `thesis/`, `results/`). Commit trzyma tylko stan końcowy przebiegu, nie migawki w trakcie; „punkt” = stan, w którym przebieg się skończył.

**Wdrożono (na `main`, 2026-11-24):**
- `adk/benchmarks/resume.py`: `stage_source` (kopia źródła poza piaskownicą, bo `_prepare_evolved_adk_sandbox(reset=True)` kasuje piaskownicę, a źródłem może być ona sama), `restore_run_state` (hipergraf, kolejka, blueprint, rejestr agentów, rejestr porażek i historia ewolucji; pliki wracają do płaskiego workspace — odwrotność `output_bundle`: `code/`→korzeń, `thesis/*` bez plików pochodnych, `results/`). Nie wracają: logi, `validation_report`, `hitl_flag`, `factual_audit` (należą do jednego przebiegu) ani prompty agentów (obowiązują bieżące, żeby poprawka po tamtym przebiegu działała; z źródła tylko agenci, których bieżący folder nie ma).
- `orchestration/resume.py::_resume_phase` zamiast `_plan_phase` (`run(..., resume=True)`): zadania `IN_PROGRESS`/`TODO` → `TODO`; `DONE` zostaje, dopóki wierzchołek jest `verified` lub `failed`, inaczej wraca do `TODO`; `WAITING` zostaje (gotowość liczona na nowo); `FAILED` zostaje, a wierzchołki `failed` przeplanowuje zwykła pętla (`_replan_failed`) ze świeżym budżetem (`attempts` = 0 dla niezweryfikowanych, nowy `_RunState`). Zdarzenie `RUN_RESUMED`.
- `run_benchmark_suite(resume_from=…)` (dokładnie jedno zadanie) i `main.py --resume-from`.
- Viewer: `POST /api/launch` z `resume: {source, ref}`, `server/utils/resumeSource.ts` (wypakowanie commita `git archive` + `tar`; odmowa dla `live`, gdy `events.jsonl` zmieniono w ostatnich 2 min), przycisk `LaunchResumeButton` w `RunHeader`.

**Weryfikacja:** `tests/test_resume.py` (5), `viewer/shared/utils/launch.test.ts`; `pytest` 348 OK, `ruff`, `bun test`, `bun run lint`, `bun run typecheck` czyste. Ręcznie: stan 01 wypakowany z `HEAD` → `_resume_phase`: 6 zweryfikowanych wierzchołków pominiętych, kolejka `DONE 8 / FAILED 6 / WAITING 4 / TODO 1`. **Nie ma** przebiegu na żywo z `--resume-from` (pełny przebieg nadpisałby `benchmarks/<zadanie>` i `_evolved_adk_state`).

**Granice:** (a) wznowienie nie cofa błędnie zweryfikowanego pliku (jeśli test był zły, zostaje `verified`); (b) bez migawek w trakcie przebiegu nie ma wznowienia „od zadania T7” — tylko od stanu końcowego/zawieszonego; (c) wznowienie nadpisuje piaskownicę tego zadania i po końcu folder wyników; (d) źródło `live` świeżo piszącego przebiegu jest odrzucane.

**Uzupełnienie §XXV — migawki w trakcie przebiegu i wybór punktu w viewerze (2026-11-24, wdrożone):** użytkownik chciał wskazać punkt na osi czasu lub w replayu hipergrafu (np. „jeszcze żaden moduł nie padł”) i kliknąć „wznów”. Commit trzyma tylko stan końcowy, więc harness zapisuje teraz po każdym zakończonym zadaniu migawkę.
- `orchestration/snapshots.py::_save_snapshot` (wołane w `_execute_task` po `TASK_DONE`): `logs/snapshots/<n>_<zadanie>.zip` z `state/*.json` (lista `STATE_FILES`) i źródłami z workspace (`.py .md .bib .csv .json .txt`, bez logów, `figures`, PDF i plików pochodnych); zdarzenie `SNAPSHOT_SAVED {file, task_id, verified, failed, vertices}`. `logs/` jest kopiowane do folderu wyników, więc migawki trafiają do commita razem z nim (kilka–kilkadziesiąt KB na zadanie).
- `benchmarks/resume.py::stage_source` przyjmuje też plik `.zip` migawki.
- Viewer: `shared/utils/snapshots.ts` (`snapshotByTask`, `snapshotAt`), przycisk „Wznów stąd” na zadaniu osi czasu (zielony, gdy migawka bez błędów) i przy replayu hipergrafu (ostatnia migawka sprzed wybranego kroku), `resume.snapshot` w `POST /api/launch` (nazwa walidowana `^\d{3}_[\w.-]+\.zip$`; dla commita zip wyciągany `git show`).
- **Granica:** przebiegi sprzed tej zmiany nie mają migawek, więc w nich działa tylko „Wznów od tego stanu” (koniec przebiegu); „Wznów stąd” pojawia się od następnego przebiegu. Test: `test_a_snapshot_is_saved_after_every_task_and_resumes` (pełny scenariusz mock), `snapshots.test.ts`.

**Uzupełnienie §XXV — wznowienie niesie historię (2026-12-04, wdrożone):** zgłoszenie użytkownika: po wznowieniu viewer pokazywał tylko „Wznowiono”, bez planu i wcześniejszych zadań (log 02 z 4.12 zaczynał się od `RUN_RESUMED`, migawki od `001`). Teraz `stage_source` zabiera z logów źródła `events.jsonl`, `agent_trace.jsonl` i `snapshots/` — dla migawki ucięte do jej `SNAPSHOT_SAVED` (wywołania do ostatniego `step`, migawki do jej numeru) — a `restore_run_state` kładzie je w `workspace/logs/`, do których nowy przebieg dopisuje. Wywołania numerowane dalej (`llm_trace.continue_llm_steps_after(last_step)`), `RUN_RESUMED.from` = nazwa źródła. Viewer: migawka z commita wyciągana razem z folderem przebiegu (logi obok), `summary.runEnd` — stare `RUN_END` przed `RUN_RESUMED` nie kończy przebiegu. Nie przenosi się `llm_interactions.md/.jsonl` (eksport z pamięci na końcu, tylko nowe wywołania; viewer go nie czyta). Testy: rozszerzony test e2e migawki, `test_the_whole_history_of_a_finished_run_comes_along`.


# §XXVI — 2026-11-24: przebieg 24.11 v2 (`01`, `02`, commit `3ac5d74`) — pięć błędów harnessu, kolizje martwych warstw i plan docelowego uproszczenia

Źródło: `adk/workspace/benchmarks/benchmark_summary.json`, `{01_rl_tictactoe,02_ml_anomaly_detection}/logs/events.jsonl`, `{01,02}/evolved_adk/state/validation_report.json`, `01/code/{environment.py,tests/test_environment.py}`, `02/{code/experiment.py,code/figures.py,thesis/thesis.md}` oraz kod `adk/orchestration/` i `adk/orchestrator.py`.

**Co zadziałało z §XXIV:**
- W `01_rl_tictactoe` poprawki A1–A4, C7 i C8 naprawiły tor dokumentowy: `symbolic_status: PASS`, `tex_symbolic_status: PASS`, `thesis.pdf` zbudował się czysto bez błędów `\\` ani rzymskich rozdziałów.
- W `02_ml_anomaly_detection` `experiment.py` w `R5_1` zszedł poniżej limitu czasu i zapisał poprawne `results.csv` (`csv_rows: 4`).
- Mimo to **oba przebiegi zakończyły się `COMPLETED_WITH_GAPS`** — przez 5 błędów samego harnessu, w tym bezpośrednie kolizje starych i nowych warstw kodu.

---

### 1. Pięć przyczyn porażki (potwierdzone w logach i kodzie)

1. **P1. Zmiana limitu w martwym miejscu + gilotyna `progress` karze za `reopened` (`fragment_replan.py:22,167-169` vs `recovery.py:247`):**
   - W §XXIV podniesiono próg `repeated >= 3` w `recovery._rebuild_queue`, ale cała faza budowy działa w **`fragment_replan._replan_failed`** (`REPLANS_WITHOUT_PROGRESS = 2`, `MAX_REPLANS = 6`).
   - Warunek `stalled = len(progress) > REPLANS_WITHOUT_PROGRESS and progress[-1] <= progress[-1 - REPLANS_WITHOUT_PROGRESS]` liczy surową sumę `x.state == "verified"`.
   - **Jak zabiło to `01_rl_tictactoe`:** po fali 0 było `6` wierzchołków `verified`; w rundzie 1 przeszedł `tests/test_agents.py` (`7`); w rundzie 2 `task_planner` trafnie rozpoznał, że `environment.py` (fałszywie `verified` z `T2`, bo `T3` wtedy padło na stubach) tworzy planszę `(3,)` zamiast `(9,)`, i użył **`reopened: ['environment.py']`**, co cofnęło licznik `7 → 6`. W `R2_2` koder naprawił kształt planszy na `(9,)` (`5/7` testów zielonych, brakowało wyłącznie jednej linii `self.current_player = next_player` w `environment.py:62`), po czym `progress = [6, 7, 6]` dało `6 <= 6` → **natychmiastowy stop `PRZEPLANOWANIE BEZ POSTEPU`**, dając **zero rund** na dokończenie właśnie otwartego modułu.
   - **Jak dobiło to `02_ml_anomaly_detection`:** w `R5_1` `figures.py` spadło z `verified` do `failed` (`10 → 9`), więc `progress = [..., 10, 10, 9]` → `9 <= 10` → natychmiastowy stop.

2. **P2. Sprzeczność `Q3` (`REPAIR_SAME_ERROR`) z `O7` (`REMEDIATION_SKIPPED`) w `repair.py:169-174,267-274` — ucinanie napraw po 1 próbie:**
   - `Q3` (`repair.py:169-174`) po **pierwszej** szybkiej naprawie z tą samą sygnaturą błędu przeskakuje próbę 2 z komentarzem *„go straight to the full cycle (repair planner) instead”*.
   - Chwilę niżej `O7` (`repair.py:267-274`) robi `if failed_file in h.vertices: REMEDIATION_SKIPPED; break` z komentarzem *„its author already had the local attempts”*.
   - Skutek w `events.jsonl`: zadania `R1_2` i `R2_2` (`01`) oraz `R4_1` i `R5_1` (`02`) dostały **tylko jedną próbę naprawy (`_FIX1`)** i od razu wyleciały jako `TASK_FAILED (repair_attempts: 3)`.

3. **P3. Związanie `entrypoint` i `plots` w jeden proces (`experiment_runner.py:64-75`) + fałszywy `verified` na `figures.py` bez danych (`02`):**
   - W `T13` (przed powstaniem `results.csv`) `figures.py:17-19` miało `if not os.path.exists('results.csv'): return`, więc przeszło bez wykonania kodu rysującego i dostało `verified`, ukrywając błąd `ax.plot(range(1000), y[:250])` w linii 87.
   - Gdy w `R5_1` `experiment.py` naprawił timeout i w 4 s zapisał poprawne `results.csv`, `experiment_runner.py` w tym samym procesie odpalił `figures.py`, które rzuciło wyjątek i ustawiło `code = 1` (`DATA_FAILED`).
   - Skutek: przez błąd wykresów sukces `experiment.py` przepadł — `experiment.py` został w stanie `impl`, `results.csv` nie dostało `DATA_PRODUCED`/`verified` (więc rozdziały `T16` i `T17` zostały zablokowane w `TASK_WAITING`), a `R5_1` zakończyło się porażką.

4. **P4. Zatrucie międzyrozdziałowe `thesis.md` przez dziurę w filtrze `pending_files` (`verification.py:218-222`, `02`):**
   - Podczas `T1` (`thesis.md#ch1`, przed powstaniem `results.csv`) pisarz skopiował z instrukcji dosłowny placeholder `\ref_csv{<file>:<method>+F1:value}` (`thesis.md:6`).
   - Komunikat błędu z `ref_compiler` zawierał podpowiedź `"... The results are in results.csv: ..."`. Ponieważ `"results.csv"` było w `pending_files`, warunek `not any(pf in err for pf in pending_files)` **wyciął ten błąd** i oznaczył `thesis.md#ch1` jako `verified`.
   - Po wygenerowaniu `results.csv` w `R5_1` ruszyło `R1_4` (`thesis.md#ch3`). Rozdział 3 miał w 100% poprawne wskaźniki (`thesis.md:28`), ale `compile_symbolic_references` waliduje cały `thesis.md` i przypisał błąd z `verified` Rozdziału 1 do `R1_4` (`thesis.md#ch3`). Pisarz 3× przepisywał niewinny Rozdział 3, nie mając prawa edytować Rozdziału 1.

5. **P5. Dziurawy `_known_citations_only` (`routing.py:141-153`) + gołe komendy matematyczne poza `$...$` (`02` PDF):**
   - `if not bibs: return text` w `routing.py:142` sprawia, że rozdziały pisane przed utworzeniem `references.bib` nie przechodzą żadnego filtrowania cytowań — do `02/thesis/thesis.md` trafiło 5× `\cite{available_ast_symbols}`; ponadto regex `r"([ \t]*~?)\\cite\{([^}]+)\}"` (`+` zamiast `*`) nigdy nie usuwa pustego `\cite{}` (8× w `02`).
   - W `02/thesis/thesis.md:22-24` pisarz użył `\mathbf{x}`, `\mathcal{S}_m`, `\sum_{m=1}^{M}` poza `$...$`, na czym padł `XeTeX` (`! LaTeX Error: \mathbf allowed only in math mode`). Guard z C7 sprawdzał jedynie podwójny ukośnik `\\`.

---

### 2. Inwentaryzacja martwego i zduplikowanego kodu w `adk/orchestration/`

Narastające dokładanie nowych warstw bez usuwania poprzednich doprowadziło do sytuacji, w której równoległe mechanizmy wchodzą sobie w drogę:
- **M1. Dwie maszyny przeplanowania (`recovery.py` vs `fragment_replan.py`):** w `orchestrator.py:183-219`, dopóki jakikolwiek wierzchołek `H` ma stan `failed` (moduł, test lub rozdział `thesis.md#ch*`), pętla kręci się wyłącznie w `_replan_failed` (`fragment_replan.py`). Stary generator `_tasks_from_audit` / `_rebuild_queue` (`recovery.py:54-275`, ~220 linii zadań `Q1_CODE`, `Q1_RESULTS`, `Q1_CH*`, `Q1_FIX_*`) w trakcie budowy w ogóle się nie wykonuje — odpala się tylko w narożniku po Gate 3 (`_defend`) lub błędzie końcowego PDF, gdy `failed_vertices` jest puste, a utrzymują go przy życiu głównie bezpośrednie testy jednostkowe z 15.11 (`test_layer4_and_orchestrator.py`, `test_root_causes_1115.py`). Żywe i potrzebne są wyłącznie `_finalize_with_gaps` oraz prosta obsługa uwag z Gate 3 / PDF.
- **M2. Martwy `_repair_cycle` (`remediation_planner`) dla kodu `.py` w `repair.py`:** odkąd wszystkie pliki `.py` są wierzchołkami `H`, warunek `O7` (`if failed_file in h.vertices: break`) sprawia, że wywołanie `_repair_cycle` wewnątrz `_execute_task` jest dla całego kodu Pythona 100% martwe (wykonuje się tylko dla `thesis.md`, bo wierzchołek to `thesis.md#chK`, oraz w `_defend`), podczas gdy pozostawione `Q3` nadal próbuje do niego przeskakiwać.
- **M3. `plan_healing.py` (217 linii) + filtr `SKELETON` (`planning.py:231-241`):** etapowe planowanie (`plan_stages.py`, §XVI) deterministycznie wyprowadza zadania w kodzie z zatwierdzonego szkicu i interfejsów; późniejsze `_normalize_and_heal_task_plan` (spłaszczanie `subtasks`, mapowanie stringów specjalizacji, dopisywanie rozdziałów) oraz odfiltrowywanie zadania `SKELETON` to relikty jednoetapowego `task_planner` z Audytów III–V (utrzymywane przez 5 starych testów w `test_architectural_phases.py`).

---

### 3. Plan napraw i uproszczenia (§XXVI — do wdrożenia)

1. **Jedna pętla przeplanowań i poprawny licznik postępu (`fragment_replan.py` + odchudzenie `recovery.py`):**
   - Ustawić `REPLANS_WITHOUT_PROGRESS = 3` i `MAX_REPLANS = 8` w `fragment_replan.py`.
   - Nie traktować celowego cofnięcia wierzchołka (`reopened`) jako braku postępu: baza porównania uwzględnia cofnięte wierzchołki (lub liczy nowo domknięte/naprawione od ostatniego przeplanowania, tak by `[6, 7, 6]` po `reopened` nie zabijało przebiegu przed wykonaniem kolejnej rundy).
   - Wyciąć martwe gałęzie kodowe z `recovery._tasks_from_audit`, zostawiając `_finalize_with_gaps` oraz domknięcie uwag Gate 3 / PDF (z dostosowaniem starych testów).
2. **Usunięcie kolizji `Q3` + `O7` w `repair.py`:**
   - Dla wierzchołków w `H` wykonywać pełne 2 próby autora (bez przeskakiwania próby 2 przez `REPAIR_SAME_ERROR` w martwy blok `REMEDIATION_SKIPPED`), wymuszając 2. próbę na tierze `LRM`, aby każdy padający moduł/test miał gwarantowaną próbę dużego modelu przed przeplanowaniem.
3. **Rozdzielenie `entrypoint` od `plots` (`experiment_runner.py`, `building.py`, `schedule.py`):**
   - Zadanie `plots` (`figures.py`) w harmonogramie czeka na zweryfikowane `results.csv` i po uruchomieniu musi zostawić przynajmniej 1 plik wykresu w `figures/` (koniec z fałszywym `verified` na pustym `if not exists: return`).
   - W `_refresh_experiment_after_code`: jeśli `entrypoint` zakończył się kodem `0` i `results.csv` ma poprawny format, natychmiast rejestrować `DATA_PRODUCED` (`results.csv` = `verified`), a ewentualny błąd `plots` przypisywać wyłącznie do wierzchołka `figures.py`, bez psucia stanu `experiment.py` ani blokowania rozdziałów czekających na `results.csv`.
4. **Izolacja błędów symbolicznych per rozdział + zakaz `\ref_csv` przed wynikami (`verification.py`, `ref_compiler.py`):**
   - Dopóki `results.csv` nie istnieje, **żaden** błąd `\ref_csv{...}` nie jest wyciszany przez `pending_files` (łapie `<file>:<method>` już w `T1`).
   - Błędy symboliczne w `thesis.md` lokalizować po sekcji (`## ...`): błąd leżący w innym rozdziale niż bieżące zadanie `thesis.md#chK` cofa ze stanu `verified` winny rozdział (`#ch1`) zamiast obwiniać aktualnie pisany `#chK`.
5. **Szczelne czyszczenie `\cite{...}` i guard na gołe makra matematyczne (`routing.py`, `ref_compiler.py`):**
   - W `_known_citations_only`: gdy brak plików `.bib`, wycinać wszystkie `\cite{...}`; zmienić wzorzec na `r"([ \t]*~?)\\cite\{([^}]*)\}"` (`*` zamiast `+`), żeby usuwać również puste `\cite{}`.
   - W `ref_compiler`: dodać guard (zgodnie z D3 — zgłasza błąd z linią i instrukcją otoczenia `$...$`) na komendy trybu matematycznego (`\mathbf`, `\mathcal`, `\mathbb`, `\mathrm`, `\mathtt`, `\sum`, `\prod`, `\int`, `\frac`, `\sqrt` itd.) użyte poza `$...$` / `$$...$$` / `\[...\]` / `\(...\)` / środowiskami matematycznymi.
6. **Usunięcie martwego `plan_healing.py` i `SKELETON` (`planning.py`, `tests/test_architectural_phases.py`):**
   - Usunąć `_normalize_and_heal_task_plan` oraz filtr `SKELETON` po `_staged_plan` i zaktualizować stare testy jednostkowe.
7. **Weryfikacja:**
   - Testy jednostkowe dla pkt 1–5, pełne `pytest` i `ruff check`, a następnie przebieg na żywo (`01_rl_tictactoe` i `02_ml_anomaly_detection` — w tym możliwość szybkiego sprawdzenia poprawki przez `--resume-from` na migawce + pełny przebieg od zera).


# §XXVII — 2026-11-24: przegląd czasu w przebiegu 24.11 v2 i wdrożony pakiet siedmiu poprawek (§XXVI + czas)

Źródło: `events.jsonl` obu przebiegów, `01/code/{environment.py,tests/test_environment.py}`, `02/thesis/thesis.md`, `validation_report.json`, kod `repair.py`, `failure_attribution.py`, `fragment_replan.py`, `experiment_runner.py`, `verification.py`, `routing.py`, `ref_compiler.py`. Cel: skrócić przebieg (~45 i ~55 min), nie zatrzymywać się o krok przed końcem i zamknąć wszystkie błędy prozy/PDF potwierdzone w `02`.

## §XXVII.1. Rozkład czasu

- **01 (45 min):** planowanie 26 min (58%), budowa 19 min. Krytyk fuzji dał `PLAN_REVIEWED FAIL` ×3, każda runda cofała wszystkie cztery moduły, a na końcu było `PLAN_ACCEPTED_OVER_CRITIC` — 13 min przeróbek bez wpływu na wynik.
- **02 (55 min):** planowanie 13 min, budowa 42 min: 18 min `data_generation.py` (`T6` → `R3_1`), 15 min czterech timeoutów `experiment.py` (4 × 3,7 min; w `R5_1` ten sam eksperyment zszedł do 4 s).

## §XXVII.2. Potwierdzone błędy (uzupełnienie P1–P5 z §XXVI)

1. **Timeout bez miejsca zawieszenia:** `experiment_runner.py` wysyłał `f"... exceeded {timeout}s: {exc}"`, a `{exc}` to cały skrypt harnessu (`_SNIPPET`). Koder nie widział, w której pętli własnego kodu utknął program.
2. **Przegląd testu pomijał test `failed` (sprostowanie `01/R2_2`):** `_test_to_review` miał `vertex.state == "failed" → continue`, pomijając test, który nigdy nie przeszedł. W `01/R2_2` złożyły się **dwa** błędy naraz: w `environment.py:61-62` brakowało `self.current_player = next_player` (stąd poprawny test `test_env_step_win_condition_x` padał w 2. ruchu), a jednocześnie w `tests/test_environment.py:118` test remisu używał ruchów `[0..8]` (wygrana X na `0-4-8` zamiast remisu). W `01` cztery z sześciu porażek dotyczyły testów (`T3`, `T5`, `R1_2`, `R2_2`).
3. **Rozdział 3 w `02` ruszył przed `results.csv`** (`T15` padło 3×, podczas gdy rozdziały 4–5 dostały `TASK_WAITING` — `uses_results=false` w szkicu, mimo że pisarz wstawił wskaźniki CSV).

## §XXVII.3. Wdrożone (7 poprawek — kod + proza/PDF)

1. **`experiment_runner.py` (diagnostyka timeoutu):** `faulthandler.dump_traceback_later(timeout − 10)` (z `cancel_dump_traceback_later()` na wyjściu); komunikat timeoutu zwraca realny stos wywołań z chwili przekroczenia limitu + polecenie zmniejszenia obciążenia ~10× zamiast treści skryptu harnessu.
2. **`failure_attribution._test_to_review`:** usunięty warunek pomijający test w stanie `failed` — niezweryfikowany test z wcześniejszą porażką również przechodzi jednorazowy przegląd przed kolejną naprawą modułu.
3. **`repair.py` (koniec kolizji `Q3` + `O7`, §XXVI P2):** skrót `REPAIR_SAME_ERROR` nie kasuje 2. próby dla plików będących wierzchołkami `H` (które i tak pomijają `remediation_planner` przez `O7`); każdy wierzchołek dostaje obie próby autora.
4. **`fragment_replan.py` (koniec gilotyny po `reopened`, §XXVI P1):** postęp mierzony liczbą wierzchołków **kiedykolwiek** zweryfikowanych (`_replan_ever_verified`), więc celowe cofnięcie `reopened` albo awaria wykresu nie wygląda jak brak postępu; `REPLANS_WITHOUT_PROGRESS` podniesione z `2` na `3`.
5. **`verification.py` (koniec zatruwania późniejszych rozdziałów przez `pending_files`, §XXVI P4):** `pending_files` wycisza wyłącznie komunikaty o brakującym pliku lub rysunku (`File '...' does not exist`, `Figure reference '...' not found`) bez nawiasów kątowych `<...>`; błędy `\ref_csv` przed powstaniem `results.csv` oraz skopiowane placeholdery (`<file>:<method>`) zatrzymują od razu rozdział, który je wprowadził (`T1`), zamiast przechodzić jako `verified` i wybuchać w innym rozdziale (`R1_4`).
6. **`routing._known_citations_only` (§XXVI P5a):** brak plików `.bib` oznacza pusty zbiór dozwolonych kluczy (zamiast `return text`), a wzorzec `r"([ \t]*~?)\\cite\{([^}]*)\}"` (`*` zamiast `+`) wycina zarówno zmyślone `\cite{available_ast_symbols}` przed powstaniem bibliografii, jak i puste `\cite{}`.
7. **`ref_compiler.py` (§XXVI P5b):** guard zgłaszający komendy trybu matematycznego (`\mathbf`, `\mathcal`, `\mathbb`, `\sum`, `\prod`, `\int`, `\frac`, `\sqrt` itd.) użyte w prozie poza `$...$` / `$$...$$` / `\[...\]` / `\(...\)` / środowiskami matematycznymi, zanim położą kompilację `XeTeX`.
- **Weryfikacja:** `tests/test_audit_xxvii.py` (5 testów), pełna suita `pytest` i `ruff` czyste; przywrócony brakujący nagłówek §XVII i notatka z końca §XVI w niniejszym dzienniku.

## §XXVII.4. Świadomie odłożone (do decyzji po kolejnym przebiegu na żywo)

- **Ucięcie krytyka planu po pierwszej rundzie fuzji** (największy potencjalny zysk czasowy, ~13 min na `01`): zmienia jakość planu, wymaga osobnej decyzji.
- **Rozdzielenie procesu `entrypoint` i `plots`** (§XXVI pkt 3) oraz **usunięcie nieużywanych ścieżek `recovery._tasks_from_audit` i `plan_healing.py`** (§XXVI M1/M3): odłożone, żeby przed przebiegiem na żywo nie ruszać szerszej powierzchni harmonogramu i starych testów regresyjnych.


# §XXVIII — 2026-11-25: przebieg 25.11 (`01`, `02`, commit `4278406`) — dlaczego końcówka i przeplanowanie nie zmieniają przyczyny porażki; sprzątanie martwego kodu

Źródło: `adk/workspace/benchmarks/{01_rl_tictactoe,02_ml_anomaly_detection}/logs/events.jsonl`, `benchmark_summary.json`, `adk/orchestration/{fragment_replan,recovery,repair,planning}.py`. Powód: wrażenie użytkownika, że audyt przed przeplanowaniem nie działa, zadania stoją i po przeplanowaniu niewiele się zmienia. Wnioski wynikają z zapisów w logach; to, czego nie sprawdzono w kodzie, jest oznaczone jako „nie wiadomo”.

## §XXVIII.1. Stan przebiegów

- **01:** `COMPLETED_WITH_GAPS`, 6 rund przeplanowania, 16 `TASK_DONE` / 19 `TASK_FAILED`, `QUEUE_REBUILT` 1×, stop `PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: experiment.py` (23:13).
- **02:** `COMPLETED_WITH_GAPS`, 5 rund, 15 `TASK_DONE` / 8 `TASK_FAILED`, 26 wpisów `TASK_WAITING`, stop `NIEUDANE: figures.py, thesis.md#ch3` (14:37).
- W obu przebiegach działała już poprawka §XXVII (`_replan_ever_verified`), więc stop nie wynika z gilotyny `reopened` (P1).
- `benchmark_summary.json` ma `status: IN_PROGRESS` i `replan_count: 60` dla 01 — plik nie odpowiada tym przebiegom; nie używać go do liczenia rund.

## §XXVIII.2. Potwierdzone w logach (P6–P10)

**P6. Przeplanowanie zmienia kontrakt tego samego pliku, a błąd leży w uruchomieniu.** Pole `interfaces_changed` w `REPLANNED`:

| przebieg | plik | rundy ze zmianą interfejsu | skutek |
|---|---|---|---|
| 02 | `experiment.py` | R4, R5 | `R4_1` i `R5_1` padły |
| 02 | `data_generation.py` | R1, R3 | `R1_1`, `R2_1` padły (po ~2 min), `R3_1` przeszło w 28 s bez napraw |
| 01 | `experiment.py` | R1, R2 | `R1_1` padło po 11 min 50 s, `R2_1` po 3 min |
| 01 | `figures.py` | R4, R5 | `R4_2` i `R5_1` przeszły dopiero w kolejnych rundach |

Każda runda to jedno zadanie na ten sam plik. Widoczne błędy (timeout `experiment.py`, wyjątek w `run_experiment` linie 168–169, wykresy) nie są błędami kontraktu. Nic w przeplanowaniu nie odróżnia „kontrakt zły” od „implementacja zła”. Nie wiadomo, dlaczego `R3_1` w 02 przeszło bez napraw po dwóch porażkach tego samego pliku (nie porównywano kontraktów z R1 i R3).

**P7. Rozdziały bez wyników padają na `\ref_csv` (wariant P4).** W 01 rozdziały 2–4 (`T10`–`T12`, `R1_4`–`R1_6`, `R2_3`–`R2_5`) padły ~9 razy po 3 próby. Werdykt za każdym razem: *„No results exist yet … Remove every `\ref_csv{...}`”* (raz: literówka `TOTAL_CELS` zamiast `TOTAL_CELLS`). Pisarz dostaje składnię `\ref_csv` i wstawia wskaźnik do rozdziału, który wyników nie cytuje. W `R3_1`–`R3_3` te same rozdziały przeszły w 12–21 s bez napraw; przyczyny zmiany nie sprawdzono (hipoteza: pisarz nie dostał `\ref_csv`).

**P8. Zadania „stoją” z konstrukcji.** W 02 `T16` i `T17` (`thesis.md#ch4`, `#ch5`, wyniki) czekają na `results.csv` przez cały przebieg; `T14` (`experiment.py`) czeka na wszystkie moduły (`data_generation.py failed; it waits for its re-plan`), a `R1_4` (`thesis.md#ch3`) czeka na zepsuty kod. `TASK_WAITING` jest logowane od nowa po każdej rundzie, stąd 26 wpisów na 5 różnych zadań. Konsekwencja: jeden zepsuty moduł blokuje eksperyment, ten blokuje rozdziały wynikowe — praca bez wyników nie powstaje. Rozdział 3 w 02 jest `updated` przez planistę w 4 z 5 rund, choć nigdy nie dostał szansy wykonania (czekał na kod).

**P9. Końcówka w 01 trwa 18 min i niczego nie naprawia.** Po `R6_1` (22:52) wszystkie wierzchołki są zielone, ale obrona (Gate 3) widzi brak wyników (`VERDICT … failed_file: thesis.md`, „No results exist yet”). Do `QUEUE_REBUILT` (23:10) mija 18 min:
- cykle `GATE_3_FIX_2_CORRECT_CODE`, `GATE_3_FIX_3`, `R6_1_FIX`; `SPEC_WRITE_REJECTED` 4× na `tests/test_experiment.py` — reguła `TEST_INVALID_ON_STUBS` („against the stubs a test may fail only with NotImplementedError”) odrzuca poprawkę testu, który pada przy `setup` z własnego powodu (ścieżka pliku). Bramka blokuje jedyną naprawę;
- `DATA_PRODUCED` 22:56 i 22:59 (fingerprint `0cb2a371…`), potem `DATA_FAILED` 5× i `DATA_STALE` — poprawki kodu w Gate 3 psują eksperyment, który raz dał wyniki (guard A4 `PRODUCER_CHANGE_REVERTED` obejmuje tylko naprawy dokumentu);
- audyt tworzy jedno zadanie `Q1_RESULTS` na `experiment.py`; nie ujmuje, że zepsuty jest też test. `Q1_RESULTS` pada po 3 min i przebieg się kończy.

**P10. Reguła „brak postępu” kończy przebieg mimo realnych napraw.** Oba stopy to `PRZEPLANOWANIE BEZ POSTEPU`. W 01 rundy R4–R6 naprawiły `figures.py`, `experiment.py` (`R4_1`) i `tests/test_environment.py`; mimo to końcówka z P9 skończyła przebieg przy jednym nieudanym `experiment.py`. Postęp liczy tylko liczbę wierzchołków kiedykolwiek `verified`, a nie zmianę klasy błędu.

**Dodatkowo (znane, wciąż otwarte):** w 01 `R1_2` ma `node: figures.py`, `failed_file: experiment.py` — wspólny proces `entrypoint`+`plots` (P3 z §XXVI, odłożone w §XXVII.4). Para `experiment.py`+`figures.py` zajęła w 01 ~35 z ~90 min (`R1_1` 11 min 50 s, `R1_2` 11 min 6 s, `R2_1`/`R2_2`/`R3_4`/`R3_5` po 2–3 min).

## §XXVIII.3. Wdrożone dziś (tylko sprzątanie, bez zmiany zachowania)

Korekta §XXVI M1/M3: stwierdzenie, że `recovery._tasks_from_audit`/`_rebuild_queue` i `_repair_cycle` są w 100% martwe, było za mocne. `_next_generation` jest wołane z pętli w `orchestrator.py`, gdy audyt padnie na dokumencie/PDF bez nieudanego wierzchołka kodu (gałęzie kodowe `Q_FIX`/`Q_CODE`/`Q_RESULTS` — gdy `pytest` pada przy samych zweryfikowanych wierzchołkach), a `_repair_cycle` jest używane w obronie końcowej i dla `thesis.md`/plików spoza H. Pozostają w kodzie; usunięcie wymaga decyzji, kto przejmuje te przypadki (§XXVIII.4, pkt 6).

- **Usunięty `adk/orchestration/plan_healing.py`** (217 linii) razem z `_normalize_and_heal_task_plan`, `_clean_task`, `_insert_missing_chapters`, filtrem `SKELETON` w `planning.py` i `texts.node_task`. Powód: `plan_tasks.planned_tasks` zwraca już kanoniczne zadania (ścieżki, agenci, zadanie na każdy `planned_chapter`, brak `subtasks`), więc „leczenie” było funkcją tożsamościową. `_planned_chapter_titles` (używane w `schedule`, `factual_audit`, `orchestrator`) i `_custom_chapter_titles` przeniesione do `planning.py`; parametr `multi_cycle_waves` usunięty z `_plan_phase` (wykrył go test higieny).
- Usunięte: `Hypergraph.degree`, `Hypergraph.incidence` (zero wywołań), zmienna `verified_after` w `scripts/analyze_planning_evolution.py`, trzy testy sprawdzające wyłącznie usunięty kod (`test_elastic_task_count_…`, `test_healing_keeps_planner_order_…`, `test_plan_never_targets_results_…`). Inwariant „plan nie celuje w `results.csv`, testy w `tests/`” zapewnia teraz `planned_tasks`.
- `CODEBASE_MAP.md`: dwa wpisy poprawione.
- **Weryfikacja:** `pytest` 351 OK, `ruff` czysty, `vulture` (próg 60%) zostawia tylko fałszywe trafienia (pola `models.py`, stałe mocków, `_replan_uncovered`). Nie ma przebiegu na żywo; zmiana nie dotyka ścieżki wykonania zadań.

## §XXVIII.4. Plan napraw (do wdrożenia, wg kolejności)

1. **P7 — nie pokazywać pisarzowi `\ref_csv`, gdy `results.csv` nie istnieje** (payload `seed_writer`, `context._results_targets`): usuwamy pokusę zamiast prosić model o ostrożność; zgodnie z decyzją „kontrakty w kodzie, nie w promptach” i bez automatycznej edycji tekstu. Test: rozdział bez wyników nie dostaje składni `\ref_csv` w zadaniu.
2. **P3 — rozdzielić `entrypoint` i `plots`** (`experiment_runner.py`, `schedule.py`): `figures.py` czeka na zweryfikowane `results.csv` i musi zostawić ≥1 plik w `figures/`; sukces `experiment.py` (kod 0 + poprawny `results.csv`) rejestruje `DATA_PRODUCED` niezależnie od wykresów.
3. **P6 — przeplanowanie rozróżnia klasę błędu:** gdy ten sam plik pada w dwóch kolejnych rundach z tą samą klasą błędu (timeout, wyjątek w runtime), planista dostaje pełny ślad błędu (stos z `faulthandler`, §XXVII) i nie może zmienić kontraktu bez uzasadnienia. Najpierw zbadać różnicę kontraktów w `R1_1` i `R3_1` (02).
4. **P9 — końcówka:** (A) w Gate 3 nie stosować `TEST_INVALID_ON_STUBS` do testów, gdy kod nie jest już stubem (sprawdzić w `spec_gate.py`, czy reguła ma sens po fazie planowania); (B) audyt końcowy tworzy zadania dla wszystkich przyczyn (test i eksperyment), nie jedno `Q1_RESULTS`; (C) rozszerzyć A4 (`PRODUCER_CHANGE_REVERTED`) na poprawki kodu w Gate 3, które psują działający wcześniej eksperyment.
5. **P10 — warunek „brak postępu”:** kończyć dopiero po rundzie bez nowego `verified` **i** bez zmiany sygnatury błędu (`_issue_signature`).
6. **P8 / dług:** jedna pętla przeplanowania — zdecydować, czy `fragment_replan` przejmuje przypadki obsługiwane dziś przez `recovery._tasks_from_audit` (pytest pada przy samych zielonych wierzchołkach); dopiero wtedy usunąć gałęzie kodowe `recovery` i testy `test_layer4_and_orchestrator.py`/`test_root_causes_1115.py`, które je sprawdzają. Dodatkowo: logować `TASK_WAITING` tylko przy zmianie powodu, nie po każdej rundzie.
7. **Higiena:** dopisać test na nieużywane funkcje i metody klas (jak istniejący `test_no_unused_function_arguments_in_codebase`), żeby martwy kod nie wracał; poprawić `benchmark_summary.json` (`IN_PROGRESS` i `replan_count: 60` nie odpowiadają przebiegom 25.11).
8. **Weryfikacja każdego punktu:** najpierw migawka + `--resume-from` (§XXV) na zadaniu, które padło (01 przed `R1_1`, 02 przed `R4_1`), potem pełny przebieg 01 i 02. Żadna z napraw P7–P10 nie ma jeszcze przebiegu na żywo, podobnie jak §XXIV i §XXVII.



## §XXVIII.5. Przeplanowanie nie potrafi zrobić kroku w tył (P11, potwierdzone w kodzie)

Źródło: `adk/orchestration/fragment_replan.py` (`_replan_failed`, `_reopenable`, `_replan_interfaces`, `_replan_tasks`, `_repair_dossier`) i `adk/agents/planning/task_planner.md`. Zarzut użytkownika (2026-11-25): system nie może uznać, że dotychczasowy układ jest zły, i zmienić plików, które już przeszły. Zarzut jest trafny; to nie przypadek, tylko reguła „przeplanowanie jest lokalne” (§XVI).

Co wolno planiście po rozpoczęciu budowy:
- **Zadania tylko na nieudane wierzchołki.** Prompt `task_planner` (linia 25): `verified_do_not_touch` zostaje, z jednym wyjątkiem poniżej.
- **Jeden zweryfikowany moduł na rundę** może zostać cofnięty (`stale`), i tylko taki, który jest zależnością albo zależnym nieudanego pliku wskazanym w jego błędach, albo modułem sprawdzanym przez nieudany test (`_reopenable`). **Raz na cały przebieg:** wierzchołek raz cofnięty (`_replan_reopened`) nie wraca.
- **Interfejsy zmienia się tylko nieudanym modułom** (`_replan_interfaces`, zbiór `allowed`); zmiana interfejsu innego modułu daje `SPEC_AMEND_SKIPPED … not a failed module`.
- **Zadanie musi wskazywać istniejący wierzchołek H** (`_replan_tasks`); inaczej trafia do `dropped` jako `not in the plan`. Nie da się dodać modułu, rozdzielić pliku ani scalić dwóch.
- **Zarysu planu nie da się zmienić.** Wsteczne kroki planowania (moduł odsyła dowody do zarysu, `plan_stages`) kończą się z początkiem budowy; po niej architektura jest zamrożona.
- **Budżet:** `MAX_REPLANS = 6`, `REPLANS_WITHOUT_PROGRESS = 3`.

Korekta wcześniejszych sformułowań (§XXVIII.2 P6): planista ma nie „jedną dźwignię (interfejs)”, tylko pracuje wyłącznie **w obrębie nieudanych modułów**; zmiana interfejsu jest dla niego najbardziej dostępnym ruchem.

Przypadki z logów, w których szersze prawo by pomogło (tylko trzy, więc to hipoteza, nie dowód):
- 02: `data_generation.py` (rundy R1–R3, interfejs zmieniony w R1 i R3, `R3_1` przeszło w 28 s) oraz `experiment.py` (R4–R5, interfejs zmieniony dwa razy, oba padły) — nic nie pozwalało zmienić zarysu ani podziału na moduły.
- 01: `environment.py` był fałszywie `verified` i został cofnięty dopiero w drugiej rundzie (§XXVI P1), a sprzęgnięcie `experiment.py` + `figures.py` w jednym procesie (P3) pochłonęło ~35 z ~90 min i żaden mechanizm go nie zauważył.

Nie zmierzono jeszcze, czy szersze cofanie poprawia wyniki; koszt jest realny (cofnięcie stożka unieważnia testy tych modułów, a przebieg trwa 45–55 min).

## §XXVIII.6. Propozycje (do decyzji; nic z tego nie jest wdrożone)

**A. Drabina zakresu** (propozycja asystenta, 2026-11-25) — im dłużej ten sam fragment pada, tym szerzej wolno cofać:
1. poziom 0, lokalny (dziś): runda 1;
2. poziom 1, stożek zależności: ten sam plik pada drugą rundę → planista może cofnąć całe zweryfikowane otoczenie i zmieniać jego interfejsy (poluzowanie „jeden na rundę” i „raz w życiu”);
3. poziom 2, przebudowa fragmentu planu: trzecia runda → ponowne uruchomienie planowania etapowego (`plan_stages`) dla wskazanych modułów albo zarysu, ze zweryfikowanymi plikami zachowanymi (`kept_as_is`, `plan_existing` — mechanika projektów z gotowym kodem już istnieje);
4. poziom 3, cofnięcie w czasie: wznowienie z migawki sprzed pierwszej porażki (§XXV) ze zmienionym planem; najcięższe, odłożyć.
Sygnały eskalacji, które już mamy w logach: ten sam wierzchołek `failed` w dwóch rundach pod rząd, `interfaces_changed` dwa razy dla tego samego pliku, niepusty `uncovered`.

**B. Raport słowny o stanie projektu + prawo przebudowy kolejki** (pomysł użytkownika, 2026-11-25) — lepszy od A, bo rozstrzyga, kto i na jakiej podstawie wybiera zakres:
- przy przeplanowaniu powstaje opis stanu: co jest w każdym pliku, jak ma się do planu, co przechodzi, co pada i dlaczego; planista na tej podstawie może przerobić kolejkę: wydzielić mniejszy plik, zrobić helper, scalić, cofnąć moduł, zmienić interfejs;
- dwie warstwy, zgodnie z zasadą „kontrakty w kodzie, nie w promptach”: **fakty liczy kod** (stan wierzchołka, liczba prób i porażek, sygnatury ostatnich błędów, długość pliku, publiczne API, kto go używa, wyniki testów), **narrację pisze model** (co plik robi, hipoteza przyczyny, „robi dwie rzeczy”, „bardzo duży”); opisy plików małym modelem (SML), syntezę i decyzję dużym (LRM);
- odpowiedź planisty strukturalna: dla każdego problemu akcja z listy (poprawić w miejscu, rozdzielić, wyciągnąć helper, scalić, cofnąć moduł X, zmienić interfejs, usunąć); harness stosuje ją przez istniejące walidatory;
- **najtrudniejsze:** nowy plik to nowy wierzchołek, który musi przejść ścieżkę jak w planowaniu (interfejs od `plan_module`, krytyk modułu, kontrole kodu) z zachowaniem zweryfikowanych plików; precedens rozszerzania H w trakcie przebiegu to zdarzenie `H_EXTENDED` (testy). Potrzebny własny budżet przebudów (np. najwyżej 2 na przebieg), żeby system nie tasował modułów w nieskończoność;
- **zastosowanie do znanych przypadków:** raport powinien wskazać sprzęgnięcie `experiment.py` + `figures.py` (P3) i zły kontrakt `data_generation.py` w 02.
- **Ryzyka (niezmierzone):** jakość opisu napisanego przez model 4B; hipoteza, że mały model lepiej radzi sobie z krótkim plikiem (poszlaka: `experiment.py` raz zszedł z 3,7 min do 4 s po zmianie, ale to jedno zdarzenie); koszt czasowy raportu przy każdej rundzie.

**Plan dwuetapowy (rekomendacja):**
1. **Sam raport**, bez zmiany reszty: trafia do `task_planner` jako dodatkowe dane i zostaje w logach. Sprawdzić na migawkach (01 przed `R1_1`, 02 przed `R1_1`, przez `--resume-from`), czy wskazuje to, co widzimy w logach. Jeśli nie, dalsza budowa nie ma sensu.
2. **Prawo przebudowy** (nowe wierzchołki, podział, scalanie, własny budżet) dopiero po pozytywnym wyniku kroku 1. Poziom 1 z drabiny A można zrobić wcześniej jako tani eksperyment.

**Otwarte pytanie do użytkownika:** czy raport ma powstawać w każdej rundzie przeplanowania, czy dopiero gdy ten sam plik pada po raz drugi. Skłaniamy się ku: część liczona przez kod w każdej rundzie (tania), narracja modelu dopiero przy powtórzonej porażce.

## §XXVIII.7. Viewer: nowa zakładka „Przepływ” (wdrożone 2026-11-25)

Prośba użytkownika: czytelny diagram przepływu systemu — start, agenci po kolei od góry do dołu, rozgałęzienia jako pole „jeśli”, strzałki; klik w agenta pokazuje jego prompt. Gotowe w `viewer/` (zasady z `viewer/ARCHITECTURE.md`, §9b dopisany przed kodem):
- strona `/flow` (`app/pages/flow.vue`, komponenty `app/components/flow/`, composables `useFlowDiagram`, `useFlowStyle`, `useAgentPrompt`): Cytoscape z pozycjami z siatki (`preset`), bez automatycznego układu; klik otwiera panel boczny z opisem bloku i, dla agenta, promptem jako markdown z przyciskiem kopiowania;
- dane: `shared/utils/flow/{nodes,edges,index}.ts`, typy `shared/types/flow.ts`, teksty po polsku w `app/utils/labelParts/{flow,flowSteps,flowAgents}.ts`; pętle wstecz rysowane jako małe przerywane bloki „↩ …”, nie jako długie strzałki;
- serwer: `GET /api/agents/:name` (`server/utils/agentPrompts.ts`) czyta `adk/agents/<grupa>/<name>.md`; nazwa jest dopasowywana do listy plików, nie składana w ścieżkę; sprawdzone: warianty `..%2F`, `.md`, `%00` i wielkie litery dają 404;
- **ukryta na wersji wdrożonej** jak „Na żywo” (`localOnly` w `nav.ts`, `/flow` w `LOCAL_ONLY`), bo czyta `adk/agents/`; nie budowano wersji wdrożonej, więc wynika to z kodu;
- **test pilnuje rozjazdu** (`shared/utils/flow/flow.test.ts`): agenci na schemacie = pliki promptów w `adk/agents/` (19), krawędzie wskazują istniejące bloki, każdy blok i etykieta ma tekst. Schemat jest jednak **ręcznym opisem** harnessu (`orchestrator.run`, `plan_stages`, `building`, `verification`, `repair`, `fragment_replan`): zmiana przepływu w harnessie (np. rozdzielenie `entrypoint` i `plots`, raport z §XXVIII.6, usunięcie `recovery`) wymaga zmiany także tutaj;
- pokazywany jest prompt **bazowy**, nie wyewoluowany w przebiegu (ten jest w widoku Agenci);
- weryfikacja: `bun run lint` czysty, `nuxt typecheck` bez błędów, `bun test` 38 OK, zrzut ekranu w headless Edge oraz klik w blok `seed_coder` przez DevTools (panel z promptem się otwiera). **Niesprawdzone:** widok na telefonie, klik w blok bez promptu, wersja wdrożona;
- serwer `bun run dev` uruchomiony do tej weryfikacji na porcie 3000 został włączony i nie został zatrzymany (próba zatrzymania została zablokowana); do wyłączenia ręcznie;
- wzięta poprawka układu po oglądzie: łańcuch badaczy przesunięty o wiersz wyżej, żeby strzałka „literatura” nie przecinała bloku `seed_writer`.


## §XXVIII.8. Projekt: przeprojektowanie na audycie implementacji (2026-11-25; **wdrożone 2026-11-25, stan w §XXVIII.9**)

**Problem.** Budowanie działa, ale przeprojektowanie nie. Zakładamy, że plik, który przeszedł testy jednostkowe i kontrole kodu, „działa”; w stanie wierzchołka `verified` znaczy to w praktyce tylko „przeszedł testy jednostkowe”. Integracja wychodzi dopiero w `experiment.py`, na końcu, gdy 6–8 modułów jest już zielonych. Wtedy `task_planner` dostaje wyłącznie to, co padło (`_repair_dossier`: pełna treść nieudanych plików i kod ich sąsiadów z błędów), a cała reszta jest dla niego niewidoczna (§XXVIII.5).

**Pomysł użytkownika** (2026-11-25): w audycie pole „zaimplementowane”; dla każdego pliku rozpisane deklaracje i funkcje — dla każdej funkcji co przyjmuje, co zwraca i jak to przetwarza — w jednym dużym pliku JSON. Do projektanta trafia ten audyt, plan i aktualne, niezałatwione błędy; projektant zwraca wytyczne, co zrobić, a potem się to wdraża. Najlepiej dopasować to do projektanta z warstwy 1, żeby przy decyzji o nowym module dało się użyć istniejącej ścieżki planowania. Całość maksymalnie usystematyzowana. Dopowiedzenie użytkownika: do szukania błędów i pomysłów nie są potrzebne ciała funkcji, jeśli ktoś je opisze.

**Ocena asystenta.** Kierunek jest właściwy i da się go zbudować głównie z istniejących elementów: `plan_stages` już zawiera zasadę „uwaga wskazuje część planu i tylko ona jest otwierana ponownie” (`changed_modules`, `kept_as_is`, `_revise_outline`), `plan_tasks.planned_tasks` przyjmuje zbiór `kept` (zachowane pliki nie dostają zadań), `plan_existing._with_existing` obsługuje projekty z gotowym kodem, a hipergraf ma precedens rozszerzania w trakcie przebiegu (`H_EXTENDED`). Zastrzeżenie do „ciał niepotrzebnych”: do **decyzji projektowych** (rozdziel plik, helper, zmiana interfejsu) wystarczą interfejs, opis i błędy; do **znalezienia błędu** ciało bywa konieczne — w 01 `environment.py` nie ustawiał `self.current_player = next_player` (widać tylko w ciele), w 02 `generate_dataset` zwracało `None`, a `experiment.py` przepisano pięć razy, zanim ktoś zajrzał do zależności. Dlatego ciała widzi tylko jeden mały agent, osobno na plik, i opisuje je słowami; projektant widzi opisy.

### §XXVIII.8.1. Co dodać

**1. `implementation_audit.json` (kod, bez modelu).** Nowy moduł `adk/orchestration/implementation_audit.py` (≤ 400 linii). Stan w `evolved_adk/state/implementation_audit.json`. Dla każdego pliku z H:
- plik, stan wierzchołka, odcisk (hash), liczba linii, próby i porażki;
- importy, stałe, klasy (bazy, metody);
- funkcje: nazwa, parametry (typ, wartość domyślna), zwracany typ, docstring, jakie funkcje wywołuje, jakie wyjątki rzuca;
- `uses` / `used_by`;
- testy: ile przechodzi, ile pada;
- ostatnie niezałatwione błędy (sygnatura i pierwsza linia).

Wszystko poza opisem zachowania wynika z drzewa AST i hipergrafu, więc jest deterministyczne i nie może zmyślić. Elementy już istnieją (`contract_check.public_api`, `stub_source`, `interface_view`, `spec_from_stub`, lista symboli AST kompilatora wskaźników); trzeba je złożyć.

**2. Agent `implementation_auditor` (nowy, SML, jedno wywołanie na plik).** Payload: ciało pliku i jego karta z pkt 1. Pytanie stałe: dla każdej funkcji — co wchodzi, co wychodzi, jak przetwarza (2–3 zdania); czy zgadza się z interfejsem z planu; co wygląda podejrzanie. Wynik trafia do `implementation_audit.json` przy funkcji (`behavior`). Opis jest zapamiętany po odcisku pliku, więc kolejna runda opisuje tylko pliki, które się zmieniły. Prompt w `adk/agents/verification/implementation_auditor.md`, teksty w `agent_texts.py`, wpis do schematu w zakładce Przepływ.

**3. Projektant: `plan_outline` w trybie rewizji.** Zamiast nowego agenta rozszerzyć prompt o sekcję włączaną, gdy payload ma pole `revision`. Wejście: bieżący zarys i interfejsy, **skrócony** audyt (sygnatury i opisy, bez ciał), niezałatwione błędy (nie cała historia), powód uruchomienia. Wyjście (wytyczne): dla każdego modułu stan `keep | change | new | remove` z jednym zdaniem *dlaczego*, a dla każdego nieudanego pliku diagnoza (przyczyna w tym pliku / u sąsiada / w podziale na moduły). Format jest wymuszony przez kod: wpis `keep` musi być identyczny ze starym, usunięcie modułu wymaga zmiany jego zależnych, nowa nazwa nie może kolidować z istniejącą (część tego już sprawdza `outline_violations`, resztę dopisać).

**4. Wdrożenie wytycznych — istniejąca ścieżka planowania.** `changed_modules` liczy różnicę zarysów; dla modułów `change` i `new` pracuje `plan_module`, ocenia je `module_critic_guard`, cały plan `plan_critic_guard`; `planned_tasks` dostaje `kept` = zweryfikowane i niezmienione pliki; budowa idzie jak zawsze (`seed_coder`, `seed_tester`, `seed_writer`). Nowy moduł przechodzi więc tę samą drogę co w pierwszym planowaniu.

### §XXVIII.8.2. Agenci

| rola | agent | nowy? | model |
|---|---|---|---|
| opis zachowania pliku | `implementation_auditor` | **nowy** | SML |
| projektant (wytyczne) | `plan_outline` (tryb rewizji) | rozszerzony | LRM |
| interfejsy zmienionych i nowych modułów | `plan_module` | istniejący | LRM |
| krytyk modułu, krytyk planu | `module_critic_guard`, `plan_critic_guard` | istniejące | jak dziś |
| budowa | `seed_coder`, `seed_tester`, `seed_writer` | istniejące | jak dziś |
| ścieżka zapasowa i po wyczerpaniu limitu przebudów | `task_planner` | istniejący, zostaje | jak dziś |

Jeden nowy agent i jeden rozszerzony prompt. Gdyby 4B/LRM mylił dwa tryby w `plan_outline`, wydzielić osobnego `plan_revision` z tym samym formatem wyjścia.

### §XXVIII.8.3. Kiedy uruchamiać i kiedy zatrzymać

**W tym samym momencie, w którym dziś rusza przeplanowanie** (decyzja użytkownika, 2026-11-25): kolejka została wykonana do końca, nie ma już zadań do wykonania, a są wierzchołki `failed` (`orchestrator.py`, wywołanie `_replan_failed`). Nie ma osobnego wyzwalacza ani wyboru ścieżki według `h.entry()` lub powtórzenia wierzchołka; dopóki nie wyczerpano limitu przebudów (`MAX_REDESIGNS = 2`), w tym miejscu wchodzi przeprojektowanie (`verified` przestaje blokować cofnięcie modułu). Udana runda przeprojektowania **nie liczy się** do limitów `MAX_REPLANS = 6` i `REPLANS_WITHOUT_PROGRESS = 3`, natomiast ma własny twardy limit `MAX_REDESIGNS = 2` na przebieg; po jego wyczerpaniu (albo gdy wytyczne nie przejdą walidacji lub zostawią wszystkie moduły jako `keep`) runda spada do `task_planner` i podlega zwykłym limitom `MAX_REPLANS` / `REPLANS_WITHOUT_PROGRESS` (patrz §XXVIII.8.6). **Bramki dla człowieka nie ma** (decyzja użytkownika, 2026-11-25): benchmarki są nieinteraktywne (`interactive_gates=False`, bramki przechodzą same), więc bramka niczego by nie chroniła.

### §XXVIII.8.4. Kolejność prac (do realizacji po ustaleniach z użytkownikiem)

1. **Audyt z faktów** (kod). Sprawdzić na migawkach 01 i 02, czy JSON pokazuje sprzęgnięcie `experiment.py` + `figures.py` i `None` z `generate_dataset`. Bez modelu, tanio — warunek dalszych kroków.
2. **`implementation_auditor`** + cache po odcisku; ocenić, czy opisy są użyteczne.
3. **Tryb rewizji `plan_outline`**, walidatory i wdrożenie przez `plan_stages` z `kept`.
4. **Podpięcie w `_replan_failed`:** przeprojektowanie do limitu `MAX_REDESIGNS = 2`, po wyczerpaniu limitu lub odrzuceniu wytycznych — przejście na `task_planner`.
5. **Testy i higiena:** mocki nowego agenta w `adk/mocks/agents.py` (zasada „bez gałęzi mockowych w harnessie”), `test_prompt_consistency`, aktualizacja schematu w zakładce Przepływ (`shared/utils/flow/`) i wpis w audycie.

### §XXVIII.8.5. Ryzyka i niewiadome

- Jakość opisów małego modelu (4B) nie jest zmierzona. Fakty z AST są niezależne, więc najgorsze scenariusze odpadają, ale „jak to przetwarza” może być płytkie. Plik z błędem, którego nie widać w opisie (np. brak jednej linii), może nadal wymagać wyjątku: projektant prosi o ciało wskazanego pliku.
- Rozmiar: pełny JSON nie zmieści się w prompcie; projektant dostaje wersję skróconą, pełna zostaje w pliku stanu. Nie wiadomo, ile kontekstu bezpiecznie przyjmie lokalny LRM — do sprawdzenia przed krokiem 3.
- Moduł `change` unieważnia testy zależnych (`stale`), więc runda jest droższa; to cena za krok w tył.
- Hipoteza, że krótsze pliki ułatwiają pracę modelu 4B, ma jedną poszlakę (`experiment.py` zszedł z 3,7 min do 4 s po zmianie) i nie jest zmierzona.
- Nie ma przebiegu na żywo, który pokazałby poprawę; weryfikacja przez migawki i `--resume-from` (§XXV).

### §XXVIII.8.6. Decyzje użytkownika i domknięcie warunków brzegowych (2026-11-25)

1. **Audyt powstaje wyłącznie w momencie wejścia w przeprojektowanie** (koniec kolejki z wierzchołkami `failed`, dopóki `_redesign_count < MAX_REDESIGNS`); nigdy po pojedynczych zadaniach w trakcie kolejki i nie „na zapas”. Cache opisów po odcisku pliku zostaje na wypadek drugiego przeprojektowania w tym samym przebiegu.
2. **Bez bramki dla człowieka** (benchmarki mają działać samodzielnie). Zamiast niej zabezpieczenia w kodzie: walidatory wytycznych (`keep` identyczny ze starym, usunięcie modułu wymaga zmiany zależnych, brak kolizji nazw), twardy limit przebudów **`MAX_REDESIGNS = 2` na przebieg**, **ścieżka zapasowa na `task_planner`** (gdy wytyczne nie przejdą walidacji, zwrócą wyłącznie `keep` bez żadnej przebudowy, albo gdy wyczerpano `MAX_REDESIGNS`), oraz wytyczne zapisane jako zdarzenie w logu (do przejrzenia po fakcie w viewerze).
3. **`task_planner` zachowuje prawo do zmiany interfejsów** — bez zmian, jako ścieżka zapasowa oraz ścieżka po wyczerpaniu `MAX_REDESIGNS`. Wcześniejsza sugestia asystenta, żeby zdjąć mu prawo zmiany interfejsów, nie ma dowodu, a jest dowód przeciw: w 02 `R3_1` przeszło w 28 s bez napraw po zmianie interfejsu przez `task_planner`. Wrócić do tematu, jeśli pomiar pokaże, że te zmiany głównie szkodzą (P6, §XXVIII.2).
4. **Jeden wyzwalacz, bez rozgałęzienia po `h.entry()` czy powtórzeniu wierzchołka:** przeprojektowanie rusza dokładnie w tym samym momencie co dzisiejsze `_replan_failed` — kolejka się skończyła, nie ma zadań do wykonania, są wierzchołki `failed` (dopóki `_redesign_count < MAX_REDESIGNS`; potem w tym samym miejscu wchodzi `task_planner`). Odrzucone: wyzwalanie po `h.entry()`, po powtórzeniu wierzchołka w dwóch rundach i rozdzielanie „lokalnie / przeprojektowanie” według tych sygnałów.
5. **Twardy warunek stopu (brak pętli nieskończonej):** udana runda przeprojektowania (zwiększająca `_redesign_count`, maksymalnie `MAX_REDESIGNS = 2`) nie zużywa `MAX_REPLANS = 6` ani `REPLANS_WITHOUT_PROGRESS = 3` (`fragment_replan.py`). Natomiast każda runda przekierowana do `task_planner` (po odrzuceniu wytycznych, przy braku zmian w wytycznych lub po osiągnięciu `MAX_REDESIGNS = 2`) normalnie podlega `MAX_REPLANS = 6` oraz `REPLANS_WITHOUT_PROGRESS = 3` i kończy przebieg przez `REPLAN_EXHAUSTED`. System ma więc gwarantowany koniec w co najwyżej `MAX_REDESIGNS + MAX_REPLANS` rundach końca kolejki.

**Uwaga terminologiczna do opisu obecnego kodu.** Przeplanowanie uruchamia się w `orchestrator.py` (`_replan_failed`) raz po przejściu całej kolejki z co najmniej jednym wierzchołkiem `failed`; pojedyncze zadanie ma wcześniej własne próby lokalne (dwie szybkie naprawy i jeden pełny cykl, w logach `repair_attempts: 3`). Punkt wejścia nie jest zahardkodowany: pochodzi z planu (`blueprint.entrypoint`) i hipergrafu (`h.entry()`); „`experiment.py`” we wcześniejszych przykładach z logów 01 i 02 jest jedynie nazwą pliku z tamtych przebiegów.


### §XXVIII.9. Stan wdrożenia przeprojektowania (2026-11-25): wdrożone, bez przebiegu na żywo

**Weryfikacja:** `pytest` 385 OK (było 368; 17 nowych w `tests/test_redesign.py`, w tym przebieg całego `run()` i limit prób), `ruff` czysty, viewer: `lint`, `nuxt typecheck` i 38 testów `bun` czyste. **Nie ma przebiegu na żywo.** Przebieg `run()` w teście jest na mockach: pierwsze zadanie na `core.py` kończy się jak po wyczerpanych naprawach, kolejka się kończy, projektant jest pytany, `core.py` jest projektowany i budowany od nowa, `config.py` zostaje `verified`, przebieg `COMPLETED`.

**Co powstało:**
- `adk/orchestration/implementation_audit.py`: `source_facts` / `audit_facts` (deklaracje, wywołania i zgłaszane wyjątki każdej funkcji z AST, `uses` / `used_by`, testy, ostatnie błędy, `lacks_planned` = nazwy z planu, których plik nie ma), `_implementation_audit` (opisy zapamiętane po odcisku pliku w `state/implementation_audit.json`), `compact_audit` (widok dla projektanta: deklaracje i opisy, bez ciał; ponad 24 000 znaków skraca się najpierw to, co przeszło bez uwag).
- `adk/agents/verification/implementation_auditor.md` (SML, jedno wywołanie na plik; jedyne miejsce, w którym czyta się ciała funkcji).
- `adk/agents/planning/plan_outline.md`: sekcja REVISING (`revision`: `reason`, `failed`, `implementation`, `unresolved_errors`, `run_error`); odpowiedź to cały zarys plus `revision.modules` (status i powód każdego modułu) i `revision.diagnosis` (przyczyna: `this_file`, `neighbour`, `split`).
- `adk/orchestration/redesign_rules.py` (`decisions_of`, `revision_violations`), `adk/orchestration/redesign.py` (`_redesign_failed`, `_guidelines`, `_apply_redesign`, `_carry_over`), teksty w `agent_texts.py`.
- `plan_stages._converge`: etapy 2–4 planowania wydzielone z `_staged_plan`, żeby przeprojektowanie weszło w nie z zarysem i interfejsami zachowanych modułów.
- Wyzwalacz: `fragment_replan._replan_failed` wywołuje `_redesign_failed` na samym początku, w tym samym miejscu co dotąd; rundy mają limit `MAX_REDESIGNS = 2` (atrybut `max_redesigns`, wyłączalny w testach) i nie wchodzą do `MAX_REPLANS` ani `REPLANS_WITHOUT_PROGRESS`.
- Stan: `state/plan_outline.json` (zarys w mocy, zapisany przy planowaniu i po każdym przeprojektowaniu) i `state/implementation_audit.json` dopisane do `STATE_FILES`, więc trafiają do migawek i `--resume-from`.
- Mocki (`implementation_auditor`; projektant w trybie rewizji: `change` dla nieudanych modułów, reszta `keep`), schemat w zakładce Przepływ (6 nowych bloków i agent `implementation_auditor`), `CODEBASE_MAP.md`.

**Jak przebiega runda:**
1. Audyt: fakty z AST i H dla każdego modułu H; opisy tylko plików zmienionych od ostatniego audytu.
2. Projektant (`plan_outline`, LRM) dostaje payload planowania, `current_outline` i `revision`; ma dwie odpowiedzi (druga z listą problemów). Kod odrzuca: brak statusu, status spoza listy, `keep` przy zmienionym wpisie, `new` dla istniejącego modułu, nazwę nowego pliku zajętą w workspace, zwykłe naruszenia zarysu, rewizję bez żadnej zmiany.
3. Moduły `change` dostają wpis w `reopen` z powodem i przechodzą przez `plan_module` (poprawka, więc LRM) z poprzednim szkicem; moduły `new` (pierwsza odpowiedź SML); zachowane moduły zostają zaakceptowane z dotychczasowym interfejsem (z blueprintu, nie z kodu) i `_settle` sprawdza je kodem na tle zmienionych sąsiadów, a złamany wraca do projektowania. Dalej krytyk modułu i krytyk główny jak w planowaniu.
4. Zastosowanie: pliki modułów `remove` i ich testów są usuwane; blueprint scalony (`interfaces`, zarys, rozdziały), zarys zapisany; H budowany od nowa z pełnego zestawu zadań (`planned_tasks` bez `kept`), nowe moduły dostają stuby, zmienione zostają z dotychczasowym kodem jako bazą (stan `impl`).
5. `_carry_over`: wierzchołek niezmieniony zachowuje stan, próby, porażki, historię i autora; nieudany zaczyna z zerowymi `attempts` (inaczej `VERTEX_BUDGET = 8` oznaczyłby jego nowe zadanie jako `FAILED` od razu), `failures` zostaje (od nich zależy model); testy modułów używających (nawet pośrednio) przeprojektowanego są `stale`; `results.csv` jest `stale`, gdy przeprojektowano moduł z worka `R:run`.
6. Kolejka: zadania wszystkiego, co nie jest `verified`, jako `D<n>_<i>`; czekające i nowe zadania zastępują stare `TODO` / `WAITING`, zapis `DONE` i `FAILED` zostaje.

**Ścieżki zapasowe (runda przechodzi do `task_planner`, H i kolejka bez zmian, runda liczy się do jego limitów):** wyczerpane `MAX_REDESIGNS`; brak zapisanego zarysu (przebiegi zaplanowane przed 25.11 i ich migawki); brak odpowiedzi, którą kod przyjmie, po dwóch próbach; rewizja, w której każdy moduł jest `keep`; plan po zmianach, którego etapy 2–4 nie zbudują. Gwarancja końca z §XXVIII.8.6 pkt 5 zachowana: najwyżej `MAX_REDESIGNS + MAX_REPLANS` rund końca kolejki. Dodatkowo (decyzja wdrożeniowa, nie z planu): próby przeprojektowania, także te bez użytecznych wytycznych, mają limit `ATTEMPTS_PER_ROUND * MAX_REDESIGNS` (4 na przebieg); bez niego zły projektant byłby pytany o dwie odpowiedzi przy każdej z sześciu rund przeplanowania.

**Odstępstwa od §XXVIII.8 i decyzje wdrożeniowe:**
1. Dla zachowanych modułów interfejsem jest dotychczasowy interfejs z planu, nie kod pliku (jak w brownfield). Dzięki temu σ zachowanych modułów się nie zmienia i dostają `verified` z przeniesienia, a nie z ponownej weryfikacji.
2. `keep` dla modułu, który padł, oznacza „interfejs zostaje, plik jest budowany od nowa”: zadanie powstaje ze stanu wierzchołka, nie ze statusu. Status `change` przy identycznym wpisie jest dozwolony i znaczy „projekt do ponownego zrobienia, wpis ten sam”.
3. Krytyk zarysu (`outline_critic_guard`) nie ocenia rewizji (plan §XXVIII.8.1 pkt 4 go nie przewidywał); rewizję pilnuje kod i dalej krytyk modułu i krytyk główny.
4. `implementation_auditor` nie ma wpisu w rejestrze agentów; jest wołany po ścieżce pliku jak `code_auditor`.
5. Ciała plików czyta audytor (obcięte do 12 000 znaków) i, wyjątkowo, projektant: wyjątek z §XXVIII.8.5 jest zbudowany (2026-11-25). Raz na rundę może odpowiedzieć samym `revision.need_source` (do 3 zaimplementowanych modułów; plik nieistniejący, niebędący modułem lub powtórzony jest pomijany); harness odsyła ich kod (po 8 000 znaków) w `revision.sources` i pyta ponownie (`REDESIGN_SOURCE_GRANTED`). Prośba nie zużywa żadnej z dwóch odpowiedzi; druga prośba w tej samej rundzie i prośba o nic, co wolno czytać, są zwykłymi odpowiedziami bez zarysu (dostają uwagę i drugą szansę).
6. Rozdziały pracy zachowują stan z przeniesienia nawet wtedy, gdy kod, który cytują, został przeprojektowany; zweryfikuje je Gate 3 i naprawy.

**Czego nie ma i co sprawdzić w pierwszym przebiegu na żywo:**
- Zdarzenia `REDESIGN_STARTED`, `REDESIGN_GUIDELINES` (statusy, diagnoza, problemy), `REDESIGN_APPLIED`, `REDESIGN_FALLBACK`, `REDESIGN_REMOVED` są w `events.jsonl` i (od 2026-11-25) na osi czasu w viewerze, w fazie „Przeplanowania” razem z zadaniami `D<n>_…` (`viewer/shared/utils/timeline/redesign.ts`; także `IMPLEMENTATION_AUDITED` i `REDESIGN_SOURCE_GRANTED`); schemat Przepływ też je opisuje.
- Nie wiadomo, czy projektant (LRM) odpowie w tym formacie przy pierwszej próbie i czy opisy małego modelu wskażą to, co widać w logach (sprzężenie `experiment.py` + `figures.py`, `None` z `generate_dataset`); pierwsze miejsce do sprawdzenia to `REDESIGN_GUIDELINES.problems`.
- Rozmiar payloadu projektanta (audyt do 24 000 znaków plus zarys) przy lokalnym LRM nie był mierzony.
- Przeprojektowanie cofa pracę: moduł `change` zwykle oznacza nowe zadania dla niego i jego testów, a testy użytkowników `stale`; jedna runda może więc kosztować kilka minut budowy.
- Artefakt „Przepływ harnessu” w claude.ai nie ma jeszcze ścieżki przeprojektowania (zmieniono tylko zakładkę w viewerze).

---

# Audyt XVII — 2026-11-25: Planista piszący pełne ciała funkcji (`plan_module`) oraz monopol LRM (79%–100% czasu) (§XXIX)

**Data audytu:** 2026-11-25  
**Analizowane logi i kod:**
- Logi benchmarków: `adk/workspace/benchmarks/{01_rl_tictactoe,02_ml_anomaly_detection,03_graph_pathfinding,04_federated_learning}/logs/events.jsonl` oraz `agent_trace.jsonl`
- Planowanie etapami i kontrakty: `adk/agents/planning/plan_module.md`, `adk/orchestration/plan_stages.py`, `adk/orchestration/plan_spec.py`, `adk/orchestration/planning.py`, `adk/orchestration/interface_view.py`, `adk/hypergraph/build.py`, `adk/tools/verification/contract_check.py`
- Dobór modelu (SML vs LRM): `adk/tools/planning/complexity_router.py`, `adk/orchestrator.py`, `adk/orchestration/building.py`, `adk/orchestration/repair.py`, `adk/orchestration/verification.py`, `adk/orchestration/spec_gate.py`, `adk/orchestration/plan_change.py`, `adk/orchestration/fragment_replan.py`

---

## §XXIX.1. Diagnoza 1: `plan_module` pisze pełne implementacje funkcji zamiast szkiców

### Dowód z przebiegów
W przebiegu `02_ml_anomaly_detection` (oraz `03_graph_pathfinding`) agent `plan_module` (etap 2 z 4 — z założenia wyłącznie projektujący interfejs modułu) wygenerował pełne implementacje algorytmów wewnątrz pola `"source"`:
- `data_generation.py` (`generate_physio_data`): **57 linii** kompletnego kodu `numpy` (generowanie sinusoid o okresach `100` i `37`, szum Gaussa `* 0.2`, losowanie płaskich indeksów `np.random.choice`, wstrzykiwanie impulsów `* 5` i zwrot słownika),
- `evaluation_metrics.py`: **97 linii**,
- `figures.py`: **124 linie**,
- `experiment.py`: **95–100 linii**.  
Łącznie sam `plan_module` wykonał w `02` **16 wywołań LRM (`qwen3.6:35b`) za 6,5 minuty**, pisząc kompletny kod projektu już na etapie planowania.

### Mechanizm i łańcuch skutków ubocznych w kodzie
1. **Przyczyna u źródła — wymuszony format surowego pliku Pythona (`"source"`):**
   - `adk/agents/planning/plan_module.md` (L3, L28, L41–45) prosi model o zwrócenie całego pliku Pythona w jednym wieloliniowym stringu JSON `"source"`, z miękką uwagą słowną *„Bodies are `...`: the harness keeps no code from the plan”*.
   - Po wygenerowaniu `def generate_physio_data(...) -> dict:` oraz szczegółowego docstringa rozkład pretreningowy LLM naturalnie domyka funkcję pełnym ciałem (dodatkowo męcząc się z escapowaniem `\n` i `\"\"\"` wewnątrz JSON-a).
2. **Zarażanie kontekstu kolejnych modułów (`dependencies`):**
   - `plan_stages.py:243` zapisuje niezmienione `accepted[rel] = result["source"]` (razem z pełnym ciałem).
   - `plan_stages.py:253` przekazuje `accepted` jako `dependencies` do wszystkich kolejnych wywołań `plan_module` i `module_critic_guard`. Gdy pierwszy moduł-liść (`data_generation.py`) zawiera pełny kod, model widzi w przykładach z `dependencies` pełne implementacje i powiela ten wzorzec w każdym następnym module.
3. **Podwójna praca — kasowanie kodu na dysku dla `seed_coder`:**
   - W `_build_project_hypergraph` (`plan_spec.py:141`) harness przepuszcza `interfaces` przez `stub_source(src)` (`contract_check.py:180-210`) i zapisuje do workspace'u wyłącznie `raise NotImplementedError`.
   - `seed_coder` dostaje pusty szkielet i pisze od zera dokładnie tę samą funkcję, za której wygenerowanie na LRM system już raz zapłacił.
   - W `plan_stages.py:278-280` założono wcześniej częściowy plaster (`interface_view(source)`) wyłącznie na wejściu `module_critic_guard` i `plan_critic_guard`, ukrywając objaw przed krytykiem zamiast usunąć przyczynę.
4. **Wyciek skasowanego kodu do `seed_tester` i kontraktu σ:**
   - `planning.py:154` zapisuje surowe `interfaces` (z ciałami z planera) do `academic_blueprint.json`.
   - `interface_view.py:40-56` (`interface_for_test`, `interfaces_for_coder`) przekazuje ten surowy kod z `blueprint["interfaces"]` wprost do `seed_tester` oraz konsumentów `seed_coder`! Skutek: koder piszący moduł widzi na dysku tylko `NotImplementedError` i tworzy własną implementację, natomiast tester widzi w specyfikacji **wyrzucone ciało napisane przez planera** (np. amplitudę `* 5` czy konkretne składowe sinusoidalne) i pisze pod nie asercje, na których kod kodera pada.
   - `hypergraph/build.py:38-45, 103-108` (`spec_from_stub`) robi `ast.walk` po całym drzewie AST łącznie z ciałem metody — przypadkowe `self.x = ...` lub wywołanie `mod.fn()` wewnątrz brudnopisowego ciała z planera staje się twardym wymogiem kontraktu σ (i trafia do klasy przez `contract_check._instance_attributes`).

---

## §XXIX.2. Diagnoza 2: Dlaczego SML jest zmarginalizowany, a LRM zjada 79%–100% czasu

### Twarde dane z przebiegów
Pomiar z `events.jsonl` (`analyze_run.py`):
- **`01_rl_tictactoe`:** 176 wywołań, 85,1 min czasu LLM → **LRM (`qwen3.6:35b`) = 79% czasu** (97 wywołań LRM vs 79 SML). Sam `seed_coder` wykonał **33 wywołania na LRM (24,9 min)** wobec zaledwie **18 na SML (4,2 min)**; `seed_tester`: 10× LRM vs 6× SML.
- **`02_ml_anomaly_detection`:** 98 wywołań, 40,2 min czasu LLM → **LRM = 79% czasu** (65 wywołań LRM vs 34 SML). `seed_coder`: **16× LRM (10,2 min)** vs **11× SML (2,9 min)**; `plan_module`: **16× LRM (6,5 min)**.
- **`03_graph_pathfinding` i `04_federated_learning`:** **100% LRM** (odpowiednio 35 i 5 wywołań).

### Trzy przyczyny w kodzie
1. **Sztywne `model_tier="LRM"` na całej ścieżce planowania (`plan_spec.py:60-63`):**
   - `_call_planning_agent` bezwarunkowo wysyła każde wywołanie do `LRM` — nie tylko architektoniczny `plan_outline` i krytyków, ale też każdą pierwszą próbę `plan_module`, mimo że `plan_module` dostaje już rozstrzygnięty wpis z `outline` (`purpose`, `depends_on`, `provides`) oraz gotowe interfejsy zależności.
2. **Ślepy i nieodwracalny router `select_model_tier(failures)` (`complexity_router.py:10-16`):**
   - Router sprowadza się do `return "LRM" if int(failures) >= 2 else "SML"` na podstawie `Vertex.failures` (`spec_gate.py:92`).
   - **Błąd 2a (nabijanie eskalacji udanym `BUILDING_RETRY`):** w `building.py:176` rzut `MaterializationError` inkrementuje `v.failures += 1` *przed* natychmiastowym ponowieniem (`BUILDING_RETRY`). Nawet gdy SML w ponowieniu sekundę później poprawi kształt JSON-a i zapisze poprawny plik, wierzchołek startuje weryfikację już z `failures = 1`. Pierwszy błąd pytesta podbija licznik do `2` i blokuje SML przed jakąkolwiek szybką naprawą.
   - **Błąd 2b (brak resetu po zmianie kontraktu):** `Vertex.failures` nigdy nie maleje — nawet gdy `plan_change.py` (`SPEC_AMENDED`) lub `fragment_replan.py` oficjalnie zmieniają błędny interfejs modułu, wszystkie kolejne zadania (`R1..R6`) na tym wierzchołku do końca przebiegu jadą na LRM.
   - **Błąd 2c (palenie LRM na usterki mechaniczne):** gdy wierzchołek ma `failures >= 2`, `repair.py:144` wysyła na LRM nawet trywialne naprawy `FAST_FIX`, w których `repair_findings` podaje dokładną linię i gotową podpowiedź (np. `F821` z brakującym `import numpy as np`, nieużywana zmienna `F841`, `SyntaxError`, zły nagłówek kolumn `results.csv`).
   - **Błąd 2d (brak uwzględnienia roli wierzchołka):** wierzchołki tekstowe (`chapter`, `research`, `bib`) eskalują do LRM tak samo szybko jak kod (`failures >= 2`), choć ich błędy to niemal wyłącznie literówki w symbolicznych wskaźnikach `\ref_*` z gotową listą `may_cite`.
3. **Pusty koszt LRM w `redteam_critic_guard` (`verification.py:274`):**
   - Na bramce końcowej (Gate 3) `redteam_critic_guard` dostaje cały kod, CSV i skompilowaną pracę (~64 tys. znaków) na `model_tier="LRM"` (w `01` zjadło to **8 wywołań = 9,1 minuty**), po czym w `verification.py:340-343` jego odpowiedź jest bezwarunkowo przenoszona do nieblokujących `opinion_warnings`, a `status` i `gate_3_approved` są nadpisywane deterministycznym sprawdzeniem metryk.

---

## §XXIX.3. Zatwierdzone decyzje architektoniczne (D5–D6)

- **D5 — Odgórny deklaratywny szkic modułu (zero pola na ciało funkcji, żadnego wycinania ciał po fakcie):**
  - Nie prosimy `plan_module` o pisanie pliku Pythona w polu `"source"` i nie wycinamy napisanych ciał post-factum.
  - `plan_module` deklaruje wyłącznie ustrukturyzowany szkic JSON modułu (`docstring`, `imports`, `constants`, `functions`, `classes`, `needs`), w którym funkcje i metody mają wyłącznie pola `signature` oraz `docstring` — w schemacie wyjścia **nie istnieje pole na ciało**.
  - Harness deterministycznie składa z tego szkicu kanoniczny kod interfejsu Pythona z ciałami `...` (a przy zapisie szkieletu na dysk — `raise NotImplementedError`). Cała dalsza walidacja (`code_violations`, `spec_from_stub`, krytycy, kontekst `seed_tester` i `seed_coder`) operuje na czystym, złożonym przez harness interfejsie bez żadnych ciał implementacyjnych.
- **D6 — Hybrydowy podział i dobór modelu (SML jako realny koń roboczy, LRM do architektury i trudnych eskalacji):**
  - **SML bierze:**
    1. pierwszą próbę `plan_module` (gdy moduł jest projektowany po raz pierwszy na bazie gotowego `outline`, bez uwag naprawczych),
    2. domyślnie całe budowanie w Warstwie 2 (`seed_coder`, `seed_tester`, `seed_writer`, agenci `researcher`),
    3. szybkie naprawy czysto mechanicznych usterek (`SyntaxError`, `ImportError`, błędy lintera ruff jak `F821`/`F401`/`F841`/`E402`, błędy formatu `results.csv`, odrzucenia kształtu odpowiedzi) — o ile wierzchołek nie wpadł w głęboką pętlę powtórzeń,
    4. wszystkich trzech audytorów opinii na Gate 3 (`code_auditor`, `symbolic_auditor`, `redteam_critic_guard`), skoro ich uwagi są wyłącznie ostrzeżeniami.
  - **LRM bierze:**
    1. decyzje architektoniczne i arbitraż kontraktu: `plan_outline`, `outline_critic_guard`, `module_critic_guard`, `plan_critic_guard`, `task_planner` (`_replan_failed`), `plan_change_guard` (`_amend_spec_if_wrong`), `evolution_architect`, `prompt_consolidator` oraz `remediation_planner`,
    2. poprawki `plan_module` (`attempt >= 2` lub moduł ponownie otwarty z `feedback` od walidatora kodu / krytyka / `needs`),
    3. eskalację w budowaniu i naprawach po realnych porażkach weryfikacji (`failures >= 2` dla kodu/testów, `failures >= 3` dla rozdziałów/researchu).
  - **Higiena licznika `Vertex.failures`:**
    1. pojedynczy `MaterializationError`, po którym natychmiastowe `BUILDING_RETRY` zakończyło się udanym zapisem artefaktu, nie podbija `Vertex.failures` (licznik rośnie dopiero, gdy całe wywołanie budowania zakończy się porażką zapisu lub gdy weryfikacja zwróci `FAIL`),
    2. zmiana kontraktu modułu (`SPEC_AMENDED` w `plan_change.py` oraz zmiana interfejsu w `fragment_replan.py`) zeruje `failures` zmienionego modułu (oraz jego testów), przywracając `SML` na nowym kontrakcie.

---

## §XXIX.4. Plan wdrożenia (kolejność, pliki, kontrakty, weryfikacja)

### Etap 1: Moduł składania i dekompozycji szkicu JSON (`adk/orchestration/plan_sketch.py`)
Nowy, mały moduł (~90 linii, dzięki czemu `plan_stages.py` zostaje poniżej limitu 400 linii):
1. **Schemat deklaratywnego szkicu JSON (`plan_module`):**
   ```json
   {
     "docstring": "<one-sentence module summary>",
     "imports": ["import numpy as np", "from <dep> import <Name>"],
     "constants": [{"name": "<CONST>", "type": "<type>", "value": "<literal_expr>"}],
     "functions": [
       {"signature": "<func_name>(<arg>: <type>, ...) -> <return_type>", "docstring": "<behaviour in words>"}
     ],
     "classes": [
       {
         "name": "<ClassName>",
         "bases": [],
         "docstring": "<one sentence>",
         "attributes": ["<attr>: <type>"],
         "methods": [
           {"signature": "__init__(self, <arg>: <type>) -> None", "docstring": "<what it initializes>"}
         ]
       }
     ],
     "needs": {}
   }
   ```
2. **`sketch_to_source(raw: dict[str, Any]) -> str`:**
   - Składa z powyższych pól czysty plik Pythona, w którym każda funkcja i metoda kończy się wyłącznie docstringiem i ciałem `...` (zero ciał implementacyjnych z konstrukcji).
   - Odporna normalizacja drobnych wariacji modelu (np. jeśli w `signature` model wpisze `def foo(x: int) -> int:` lub `async def foo(...)`, zdejmuje dublujący się `def ` i końcowy `:`; jeśli w `constants` poda string `"N: int = 4"` lub w `attributes` słownik `{name, type}`, przyjmuje oba zapisy; jeśli model mimo wszystko doda w `signature` wieloliniowy blok kodu po dwukropku, bierze wyłącznie nagłówek sygnatury — żadne ciało nie ma fizycznej ścieżki wejścia do wygenerowanego źródła).
3. **`source_to_sketch(source: str) -> dict[str, Any]`:**
   - Parsuje istniejący kod Pythona (np. plik `existing[rel]` w projekcie brownfield `03_graph_pathfinding` albo zaakceptowany już interfejs przy ponownym otwarciu modułu) z powrotem do słownika szkicu JSON na potrzeby pola `previous_sketch` przekazywanego do `plan_module` podczas korekty lub rozszerzania istniejącego modułu.

### Etap 2: Przepięcie `plan_module.md`, `plan_stages.py`, `agent_texts.py` i `llm_trace.py` na szkic JSON
1. **`adk/agents/planning/plan_module.md`:**
   - Przepisanie sekcji roli, `INPUTS` (`previous_sketch` + `feedback`), `RULES` i `OUTPUT` na deklaratywny szkic JSON (usunięcie pola `"source"` i przykładów pliku Pythona w stringu).
   - Zachowanie wszystkich niezmienników sprawdzanych przez `tests/test_prompt_consistency.py`, `tests/test_audit_xv.py`, `tests/test_audit_xix.py` oraz `test_every_prompt_names_every_input_the_code_sends`:
     - jawne wymienienie każdego klucza wejściowego (`user_prompt`, `module`, `outline`, `dependencies`, `consumers`, `available_packages`, `experiment_time_limit_s`, `previous_sketch`, `feedback`),
     - kontrakty `results.csv` in the workspace root, `plots`, `Change together` oraz `no executable examples`.
2. **`adk/orchestration/plan_stages.py`:**
   - W `_module_stage`: zastąpienie `_module_source` wywołaniem `sketch_to_source(output)` (z zachowaniem pustego stringa `""` i błędu `texts.MODULE_NO_SKETCH`, gdy odpowiedź nie niesie żadnej deklaracji).
   - Wysyłanie `previous_sketch: source_to_sketch(source)` zamiast surowego `previous_source` (dzięki czemu nawet przy rozszerzaniu pliku brownfield z `existing` autor modułu widzi jego sygnatury jako szkic, bez kopiowania starych ciał!).
   - Przekazywanie `dependencies` przez `interface_view(dep_src)` (dla istniejących plików brownfield w `existing` autor widzi ich czysty interfejs z `...`, a wszystkie nowe moduły mają już `...` z samego `sketch_to_source`).
3. **`adk/orchestration/interface_view.py`:**
   - W `interface_for_test` i `used_part` użycie czystego widoku interfejsu (`...`) także dla plików brownfield z `existing`, żeby `seed_tester` zawsze testował kontrakt, a nie skopiowane wnętrze funkcji.
4. **`adk/orchestration/agent_texts.py` i `adk/core/llm_trace.py`:**
   - Zaktualizowanie komunikatu o pustej odpowiedzi modułu (`MODULE_NO_SKETCH` / `MODULE_NO_SOURCE`) oraz `summarize_agent_decision` w `llm_trace.py`, aby ładnie podsumowywał odpowiedź szkicu JSON (liczba funkcji/klas/stałych).

### Etap 3: Hybrydowy router SML/LRM (`complexity_router.py`, `plan_spec.py`, `plan_stages.py`, `building.py`, `repair.py`, `verification.py`, `plan_change.py`, `fragment_replan.py`)
1. **`adk/tools/planning/complexity_router.py`:**
   - Rozszerzenie `select_model_tier(failures: int = 0, *, kind: str | None = None, issues: list[Any] | None = None, remediation: bool = False) -> ModelTier`:
     - `remediation=True`: `"LRM"` już od `failures >= 1` (planer naprawczy wchodzi po wyczerpaniu szybkich napraw).
     - Wykrywanie czysto mechanicznej usterki (`is_mechanical_failure(issues)`): wszystkie zgłoszone problemy należą do `{SyntaxError, ImportError, F401, F821, F841, E402, I001, format results.csv, odrzucenie kształtu odpowiedzi}` i brak w nich błędów logiki (`pytest:AssertionError`, `pytest:...`, `DATA_FAILED`, `NOT_IMPLEMENTED`, `API_*`, `METRIC_*`). Dla usterki mechanicznej przy `failures < 4` router zwraca `"SML"`, oszczędzając `LRM`.
     - Dla wierzchołków dokumentowych/badawczych (`kind in ("chapter", "research", "bib")`): próg eskalacji `DOC_ESCALATE_TO_LRM_AFTER = 3` (zamiast `2`).
     - Dla kodu i testów (`kind in ("code", "entry", "test")` lub `None`): `ESCALATE_TO_LRM_AFTER = 2` (zachowuje wsteczną zgodność prostych wywołań `select_model_tier(failures=...)`).
   - Dodanie pomocnika `select_planning_tier(agent: str, *, attempt: int = 1, has_feedback: bool = False) -> ModelTier`:
     - dla `plan_module` przy `attempt == 1` i `not has_feedback` → `"SML"`,
     - w pozostałych przypadkach (poprawki `plan_module` oraz `plan_outline`, krytycy, `task_planner`) → `"LRM"`.
2. **`adk/orchestration/plan_spec.py` + `adk/orchestration/plan_stages.py`:**
   - `_call_planning_agent(self, md: Path, payload: dict[str, Any], *, model_tier: str = "LRM")` przyjmuje opcjonalny `model_tier`; `_module_stage` wywołuje go z `select_planning_tier("plan_module", attempt=attempt, has_feedback=bool(fb))`.
3. **`adk/orchestration/building.py`:**
   - W `_execute_builder_step` przy `MaterializationError`: jeśli natychmiastowe ponowienie (`BUILDING_RETRY`) **powiedzie się**, zapisujemy zdarzenie diagnostyczne, ale **nie inkrementujemy `Vertex.failures`** (albo inkrementujemy `Vertex.failures` dopiero w bloku `except MaterializationError as exc2:`, gdy również ponowienie odrzuci odpowiedź).
4. **`adk/orchestrator.py` i `adk/orchestration/repair.py`:**
   - Przekazywanie `kind` wierzchołka (z `H`) do `select_model_tier(...)` w `_execute_task` i `_repair_cycle`, a w szybkiej naprawie (`_repair_task`) dodatkowo `issues=issues_list`.
5. **`adk/orchestration/plan_change.py` i `adk/orchestration/fragment_replan.py`:**
   - Po udanym `_apply_amendment` (zmiana kontraktu `SPEC_AMENDED` lub zmiana interfejsu w `REPLAN`) wyzerowanie `h.vertices[module].failures = 0` oraz `failures = 0` dla testów tego modułu (`h.tests_of(module)`), aby nowy kontrakt startował od `SML`.
6. **`adk/orchestration/verification.py`:**
   - Zmiana wywołania `redteam_critic_guard.md` (L274) z `model_tier="LRM"` na `model_tier="SML"`.

### Etap 4: Aktualizacja symulowanych agentów (`adk/mocks/`) i testów
1. **`adk/mocks/staged.py` i `adk/mocks/agents.py`:**
   - `staged_answer(..., "plan_module", payload)` zwraca deklaratywny szkic JSON wyliczony z `plan["interfaces"][rel]` (przez wspólną strukturę AST w `staged.py`, bez importowania `adk/orchestration` z `mocks/`, zgodnie z testem izolacji mocków!).
   - Flaw `module_misses_promise` w `SimulatedAgents._module` modyfikuje nazwę funkcji w szkicu JSON (`functions`), tak aby test e2e `flaws_left == set()` przechodził w 100%.
2. **Aktualizacja istniejących testów jednostkowych `plan_module`:**
   - Dopasowanie nadpisań `plan_module` w `tests/test_plan_stages.py`, `tests/test_audit_vi.py` i `tests/test_audit_xvii.py` do nowego kontraktu szkicu JSON i klucza `previous_sketch` (oraz sprawdzenie w `test_audit_xi.py`, że `F821` przy `failures=2` idzie teraz celowo na `SML`, podczas gdy błąd `pytest` przy `failures=2` eskaluje na `LRM`!).
3. **Nowe testy regresji (`tests/test_module_sketch_and_tier_routing.py`):**
   - `plan_module` zwracający szkic JSON (importy, stałe, klasy z atrybutami i metodami, funkcje) składa się do poprawnego interfejsu z `...` i przechodzi `code_violations` oraz `spec_from_stub`,
   - próba przemycenia kodu ciała wewnątrz pola `signature` jest ignorowana — wygenerowany interfejs nigdy nie zawiera instrukcji implementacji,
   - `plan_module` idzie na `SML` w 1. próbie i eskaluje na `LRM` w 2. próbie (po błędzie kodu lub blokadzie krytyka),
   - mechaniczna szybka naprawa (`F821` / `SyntaxError`) zostaje na `SML` mimo `failures=2`, natomiast błąd `AssertionError` w `pytest` przy `failures=2` idzie na `LRM`,
   - udane `BUILDING_RETRY` po odrzuceniu kształtu JSON nie nabija `Vertex.failures`, a `SPEC_AMENDED` zeruje `Vertex.failures`,
   - `redteam_critic_guard` na Gate 3 jest wołany z `model_tier="SML"`.

### Etap 5: Pełna weryfikacja
- Szybki przebieg po zmianach: `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider -m "not slow"`
- Pełny zestaw testów (w tym e2e symulacji i higiena repozytorium): `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider`
- Kontrola lintera i limitu linii rdzenia (≤ 400 linii dla nowych/edytowanych modułów): `.venv/Scripts/python.exe -m ruff check adk tests main.py scripts`

---

## §XXIX.5. Stan wdrożenia (2026-11-25): etapy 1–5 zrobione, bez przebiegu na żywo

**Weryfikacja:** `pytest` 368 OK (było 351; 17 nowych w `tests/test_module_sketch_and_tier_routing.py` i `test_mechanical…` w `test_audit_xi.py`), `ruff` czysty, `bun run lint` / `nuxt typecheck` / `bun test` (38) czyste. **Nie ma przebiegu na żywo**, więc nie wiadomo jeszcze, czy model 4B odpowiada w schemacie szkicu (pierwsza odpowiedź `plan_module` jest teraz jego) ani ile LRM faktycznie ubędzie.

**Wdrożone (zgodnie z planem):**
- Etap 1: `adk/orchestration/plan_sketch.py` (`sketch_to_source`, `source_to_sketch`); z `signature` bierze tylko nagłówek (zdjęte `def` / `async def`, końcowy `:` i każde ciało po nim), puste szkice dają `""`.
- Etap 2: `plan_module.md` na szkic JSON (stare pole `"source"` i przykład pliku usunięte; wszystkie niezmienniki testów promptów zachowane), `plan_stages._module_stage` (`sketch_to_source`, `previous_sketch`, `dependencies` przez `interface_view`), `interface_for_test` / `used_part` / `labelled` czytają interfejs bez ciał także dla istniejącego kodu, `MODULE_NO_SKETCH`, podsumowanie szkicu w `llm_trace`.
- Etap 3: `select_model_tier(failures, kind, mechanical, remediation)`, `select_planning_tier`, `_call_planning_agent(model_tier=)`, `kind` wierzchołka w `_execute_task`, szybkiej naprawie i zadaniu chirurgicznym, `redteam_critic_guard` na SML, brak podbicia `failures` po naprawionej odpowiedzi, zerowanie `failures` po zmianie kontraktu.
- Etap 4: mocki (`staged.sketch_of`, flaw `module_misses_promise` zmienia sygnaturę w szkicu), testy dostosowane, testy regresji z planu.

**Odstępstwa od planu (świadome):**
1. `select_model_tier(..., mechanical: bool)` zamiast `issues`: klasyfikację usterek robi `failure_kinds.is_mechanical_failure` na istniejącym `_issue_category` (plus rozpoznanie błędu kolumn `results.csv`), bo router w `tools/` nie powinien importować z `orchestration/` i nie duplikujemy wyrażeń regularnych.
2. `remediation=True` to **zawsze LRM** (plan: od `failures >= 1`). Powód: obrona Gate 3 woła `_repair_cycle` bez szybkich napraw, więc `repair_attempts` = 0 i planista napraw dostałby SML, wbrew D6 (`remediation_planner` na LRM).
3. Zerowanie `failures` jest w jednym miejscu, `plan_change._apply_amendment`, bo przechodzą przez nią zarówno `SPEC_AMENDED`, jak i zmiana interfejsu w przeplanowaniu (plan: dwa miejsca).
4. Schemat szkicu dostał pole `decorators` (funkcje, metody, klasy): bez niego `@dataclass`, `@property`, `@staticmethod` ginęły z kontraktu σ, a dziś przechodzą walidację. `constants` i `attributes` przyjmują też gotowy zapis tekstowy (`"N: int = 4"`).
5. `interface_view` przeniesiony z `plan_spec.py` do `interface_view.py`: jedno miejsce widoku interfejsu bez ciał (`plan_spec` go importuje). Dla krytyka modułu opakowanie zostało **usunięte** (szkic nie ma ciał), dla `plan_critic_guard` i `dependencies` zostaje, bo mogą tam wejść istniejące pliki z ciałami.
6. `BUILDING_RETRY`: `_remember_verdict` przeniesione do bloku po drugiej odrzuconej odpowiedzi; `failures` rośnie raz (dawniej o jeden za każdą odrzuconą odpowiedź) i z powodem ostatniej.
7. Fikstury mocków: `train_and_evaluate` we wszystkich czterech scenariuszach dostała docstring z nazwami metryk. Walidator `METRIC_NOT_IN_ENTRYPOINT` szuka metryki w całym tekście interfejsu, a po zniknięciu ciał i komentarzy zostaje tylko docstring (prompt zawsze tego wymagał; fikstury „zdawały” przez treść funkcji).

**Usunięte jako bezprzedmiotowe:** `_module_source` i `_FENCE` (czytanie `source` / `interface` / `code` z ogrodzeniem markdown i literalnym `\n`), `previous_source`, `MODULE_NO_SOURCE`, trzy testy tego kodu.

**Przegląd sprzeczności (2026-11-25), znalezione i poprawione:** viewer (opis `redteam_critic_guard` jako „duży model”, opis modelu szybkiej naprawy, opis `plan_module`), `CODEBASE_MAP.md` (etap 2 planowania, router, nowe moduły `plan_sketch`, `interface_view`, `is_mechanical_failure`), docstring `plan_stages`, oraz własna sprzeczność wdrożenia z D6 (pkt 2 powyżej). **Sprawdzone i bez sprzeczności:** prompty `module_critic_guard`, `plan_critic_guard`, `seed_coder`, `seed_tester` (mówią o ciałach `...` i stubach, co pasuje do szkicu); testy niezmienników promptów (`test_every_prompt_names_every_input_the_code_sends` pokrywa teraz też `previous_sketch`, bo naprawiłem test, który go nie wysyłał). **Niezmienione, sprzed listopada:** `documentation/` i `adk_architecture.txt` (opisują `redteam_critic_guard` jako SML, więc po tej zmianie są akurat zgodne).

**Skutki do obserwacji w pierwszym przebiegu na żywo:**
- interfejs z planu nie niesie już komentarzy `#`, kolejności definicji autora (stałe, klasy, funkcje) ani instrukcji innych niż deklaracje;
- sygnatury z wieloliniowymi wartościami domyślnymi i literałami z nawiasami w napisach nie były sprawdzane z prawdziwym modelem (`_header` liczy nawiasy, nie parsuje napisów);
- `task_planner` nadal zwraca interfejsy jako kod w `interfaces` (`plan_interfaces.py`), poza zakresem D5; jeśli i tam pojawią się ciała, to ten sam problem w innym agencie.


---

# §XXX — 2026-11-25: przebieg 25.11 po „better replanning” (`01`, `02`, commit `b16312f`) — dlaczego przeprojektowanie nie działa konstrukcyjnie, błąd testu mielony jako moduł i zatrucie planu w `02`

Źródło: `adk/workspace/benchmarks/{01_rl_tictactoe,02_ml_anomaly_detection}/logs/{events.jsonl,llm_interactions.jsonl}`, migawki `01/logs/snapshots/*.zip`, `01/evolved_adk/state/implementation_audit.json`, `benchmark_summary.json` oraz kod `adk/orchestration/{redesign,redesign_rules,implementation_audit,failure_attribution,plan_stages,plan_sketch}.py`, `adk/tools/building/ast_editor.py`, `adk/agents/planning/plan_outline.md`. Wszystko poniżej jest potwierdzone w logach, migawkach i kodzie.

## §XXX.1. Dlaczego przeprojektowanie nie działa (4 wady konstrukcyjne)

W `01_rl_tictactoe` przeprojektowanie uruchomiło się **4 razy** (8 wywołań LRM `plan_outline` + 4 przebiegi `implementation_auditor`) i **4/4 razy spadło do `REDESIGN_FALLBACK`**, nie zmieniając ani jednego zadania. W `02_ml_anomaly_detection` nie ruszyło wcale (`PLAN_REJECTED`). Przyczyną nie są wyłącznie etykiety `keep`/`new`:

**P1. Konflikt `keep` vs przepisany JSON — `settled_decisions` zamieniające `keep` na `change` niszczyło zweryfikowane moduły (WDROŻONE w wersji z przywracaniem wpisu: `redesign_rules.settled_decisions` zwraca poprawiony zarys i statusy; `keep` kopiuje stary wpis, `new` istniejącego modułu to `change`; testy `test_keep_restores_the_old_entry_and_new_for_an_existing_module_means_change`, `test_a_round_survives_a_designer_that_rewords_the_modules_it_keeps`).**
- W logu `01` walidator `revision_violations` odrzucał odpowiedzi za `status keep, but its entry in the outline differs` oraz `status new ... module is already in the old outline`.
- Wdrożona w roboczym drzewie poprawka `redesign_rules.settled_decisions` zamienia oba przypadki na `change`. Symulacja `settled_decisions` na wszystkich 8 rzeczywistych odpowiedziach z `01/logs/llm_interactions.jsonl` pokazała jednak błąd tego podejścia: w wywołaniu `132` projektant jawnie oznaczył działające moduły (`config.py`, `random_agent.py`, `experiment.py`) jako `keep` (*„Configuration constants are correct”*), ale przepisując cały obiekt JSON lekko przeformułował ich `purpose`/`provides`. `settled_decisions` po cichu zamienia im `keep → change` i wysyła **6 z 7 modułów projektu** do ponownego projektowania od zera (unieważniając ich stan `verified` i testy).
- *Właściwa naprawa:* `status == "new"` dla modułu obecnego w starym zarysie oznacza `change`, natomiast przy **`status == "keep"` źródłem prawdy musi pozostać oryginalny wpis ze starego `outline`** (harness kopiuje stary wpis 1:1 zamiast zamieniać `keep` na `change` przez przypadkowy dryf tekstu).

**P2. Sprzeczny szablon `OUTPUT` w `plan_outline.md` prowokuje odpowiedzi bez `modules` (WDROŻONE: jeden kompletny przykład z `revision`, `previous_outline` przy korekcie; testy `test_the_outline_prompt_has_one_complete_answer_shape_for_writing_and_revising`, `test_a_wrong_answer_is_corrected_once`).**
- W 3 z 8 wywołań rewizji w `01` (`104`, `105`, `122`) model zwrócił wyłącznie słownik `{"revision": {"modules": ..., "diagnosis": ...}}` bez tablicy `"modules"`, co kończyło się błędem `OUTLINE [modules]: the outline lists no code modules`. Wywołanie `104` było **pierwszą odpowiedzią w rundzie (`feedback: None`)**, więc nie jest to efekt gubienia kontekstu po korekcie.
- *Przyczyna w kodzie:* `adk/agents/planning/plan_outline.md:100-107` pokazuje na końcu osobny blok `The answer:` zawierający wyłącznie klucz `"revision"`.
- *Naprawa:* zastąpić osobny blok w `plan_outline.md` jednym kompletnym przykładem JSON zawierającym zarówno pola zarysu (`modules`, `entrypoint`, `plots`, `academic_blueprint`), jak i `revision`, a przy korekcie (`feedback`) dołączać poprzedniego kandydata zarysu, jeśli istniał.

**P3. „Głuchy telefon” w `implementation_audit` — halucynacje modelu 4B i ucięte wyjątki (WDROŻONE: `errors` to `findings.headlines`, `suspicious` znika dla cichego modułu `verified`; testy `test_the_designer_reads_the_exception_not_the_banner_of_the_pytest_report`, `test_the_small_auditors_guesses_about_a_quiet_verified_module_do_not_reach_the_designer`).**
- Projektant nie widzi ciał funkcji (`need_source` nie zostało użyte ani razu: `0× REDESIGN_SOURCE_GRANTED`), lecz opisy z `implementation_auditor` (`qwen3.5:4b`) oraz `errors[:400]` w `implementation_audit.json`. W `01` dało to fałszywy obraz projektu:
  1. W `tictactoe_env.py` (`_check_win` ma docstring *„Returns 1 if X wins, -1 if O wins, None otherwise”* i dokładnie to zwraca) audytor 4B zmyślił w `suspicious`, że docstring obiecuje stringi `'X'`/`'O'`.
  2. W zweryfikowanym `config.py` (`state: verified`, `errors: []`) audytor 4B wpisał 4 ostrzeżenia `suspicious`, bo wartości stałych (`0.15`, `50000`) różniły się od przykładowych liczb ze szkicu interfejsu (`0.5`, `20000`) — przez co projektant w wywołaniach `77` i `133` zlecał przebudowę działającego `config.py`.
  3. Z kolei prawdziwy błąd `q_learning_agent.py` został ucięty przez `ERROR_CHARS = 400` (`implementation_audit.py:30`) na samym pasku nagłówkowym `____ test_act_epsilon_greedy ____` zanim pojawiła się linia wyjątku! Projektant zgadywał w ciemno (proponując m.in. usunięcie działającego `random_agent.py` oraz `game_loop.py`).
- *Naprawa:* (a) w `implementation_audit.py` zapisywać w `errors` sformatowane nagłówki `findings.headlines` (zawierające plik, symbol, linię, test i wyjątek — także dla nieudanych testów modułu) zamiast surowych pierwszych 400 znaków wyjścia pytesta; (b) dla modułów `verified` bez błędów w historii nie przekazywać do `compact_audit` spekulacji `suspicious` modelu 4B o wartościach stałych lub stylistyce wykresów (i nie dodawać nowego statusu `retest` do `plan_outline` — naprawa testów należy do warstwy weryfikacji/napraw, nie do zarysu architektury).

**P4. Przedwczesne wyzwalanie przeprojektowania po fali 0 (WDROŻONE: `fragment_replan._redesign_due` — przeprojektowanie dopiero po jednej lokalnej rundzie przeplanowania i gdy żaden nowy wierzchołek nie przeszedł na `verified`; testy `test_the_first_round_is_the_local_re_plan_and_the_designer_comes_when_the_failed_did_not_move`, `test_the_designer_waits_while_the_local_re_plan_still_verifies_something_new`, e2e `test_a_whole_run_redesigns_after_a_failed_module_and_completes`).**
- `_redesign_failed` startuje w `fragment_replan._replan_failed` (`fragment_replan.py:167`) natychmiast po zakończeniu pierwszej kolejki — gdy `experiment.py` i `game_loop.py` są jeszcze nieruszonymi stubami, a pozostałe błędy są lokalne (usterka testu, brakujący import).
- *Naprawa:* uruchamiać `_redesign_failed` dopiero wtedy, gdy lokalne przeplanowanie (`task_planner`) wykonało co najmniej jedną rundę i nadal pozostają nieudane wierzchołki (lub nie przybył żaden nowy `verified`).

---

## §XXX.2. Pozostałe potwierdzone przyczyny porażek `01` i `02`

**P5. Log nie mówił, co padło — `VERDICT.findings` (WDROŻONE).**
- `VERDICT.first_issue` brało pierwsze 400 znaków surowego raportu, czyli pasek postępu pytesta (`.FF..`). Dodane `findings.headlines` (`plik > symbol, linia: kod -- test: wyjątek`, do 4 pozycji) w `VERDICT.findings` i `first_issue` (`findings.py:157-160`, `verification.py:421-427`).

**P6. Winny test `test_q_learning_agent.py` mielony przez 6 rund jako błąd modułu (WDROŻONE: `_WRONG_RESULT` w `failure_attribution`, `_suspect_test` z `_error_survives_rewrites`, `version` w `history` wierzchołka, `TEST_CALL_HINT` w ustaleniu o wywołaniu wprost z testu; testy w `tests/verification/test_culprit_attribution.py`).**
- W `tests/test_q_learning_agent.py`: (1) `test_act_epsilon_greedy` ręcznie wpisuje `q_values = np.array([0.5, 0.0])` przy `valid_moves = [0, 2]` (koder obszedł to defensywnym rozszerzaniem wektora do `BOARD_SIZE = 9` w `q_learning_agent.py:49-56`); (2) `test_learn` w linii 41 wykonuje `assert state1 in [tuple(s) for s in agent.q_table.keys()]` dla `state1 = np.array([0, 0])`, co przy porównaniu `ndarray == tuple` rzuca `ValueError: The truth value of an array with more than one element is ambiguous` **bezpośrednio w ramce testu (zero ramek w kodzie modułu)**.
- Dlaczego `R1_2`–`R6_1` obwiniały `q_learning_agent.py`? Bo `failure_attribution._pytest_culprits` (`failure_attribution.py:15,46`) przy braku ramek kodu uznaje za błąd testu wyłącznie wyjątki z `_TEST_MISUSE = {TypeError, AttributeError, NameError, ImportError, ModuleNotFoundError, SyntaxError}`, a każdy inny wyjątek (w tym `ValueError`, `KeyError`, `IndexError` na wyrażeniu w samym teście) traktuje na równi z `AssertionError` jako zły wynik modułu; z kolei `_suspect_test` wymaga `mod.state == "verified"`.
- *Naprawa:* (a) w `_pytest_culprits` przy braku ramek kodu modułu za zły wynik kodu uznawać wyłącznie `AssertionError` / `Failed` (każdy inny wyjątek rzucony bezpośrednio w kodzie samego testu obciąża test); (b) w `_suspect_test` obwiniać test także wtedy, gdy identyczny wyjątek w tym samym teście powtarza się po co najmniej dwóch różnych wersjach pliku modułu (zmieniony hash modułu, niezmieniony błąd).
- *Weryfikacja z migawek (`013_R2_3.zip`, `015_T6.zip`):* zawieszenia `game_loop.py` w `R2_1`–`R4_1` były rzeczywistym błędem `game_loop.py` (`current_player_id` nie przełączało się wewnątrz pętli `while`, a `agent_a` z testu stale zwracał pole `0` bez filtrowania `valid_moves`), a nie błędem `tictactoe_env.step` — atrybucja `_HANG_FRAME` działa poprawnie.

**P7. 15× `BUILDER_ANSWER_REJECTED` w `ast_editor.py` blokuje naprawy, w tym naprawę złego testu (WDROŻONE: `learn` → `Klasa.learn` przy jednej takiej metodzie, `MODULE_ALIASES` w `write_gate`, komunikat dla ciała bez nagłówka i dla `//`; testy w `tests/building/test_symbol_edits.py`).**
- W `01` `TEST_REVIEW` na `T8` uruchomił się, ale stracił próby na odrzuceniach bramki zapisu (`T8_FIX1`: ciało `test_act_epsilon_greedy` i `test_learn` wysłane bez `def`). Pozostałe wzorce z `benchmark_summary.json`: celowanie w `<module>`, `<module-level>`, `module` (`T3_FIX1`, `T4_FIX1`, `T6_FIX1`), celowanie w `learn` zamiast `QLearningAgent.learn` (`R6_1_FIX1/2`) oraz komentarz `//` (`R2_1`).
- *Naprawa w `ast_editor.py` (czysta normalizacja adresowania, bez auto-edycji kodu zgodnie z D2/D3):* (a) rozwiązywać nazwę metody bez prefiksu klasy (`learn` → `QLearningAgent.learn`), gdy w pliku istnieje dokładnie jedna metoda o tej nazwie; (b) traktować `<module>`, `<module-level>`, `module` tak jak nazwę pliku (edycja całego modułu chroniona przez istniejące `whole_module_loss`); (c) dla ciała bez nagłówka `def`/`class` oraz komentarza `//` zwracać jednoznaczny komunikat z numerem linii i wymaganym nagłówkiem `def <nazwa>(...):`.

**P8. `PLAN_REJECTED` w `02_ml_anomaly_detection` — sprzeczność krytyka z `provides`, zatrucie ewolucją i ślepa eskalacja (WDROŻONE: uwagi krytyka dołączone do eskalacji `module_cannot_settle`, ewolucja uczy się z blokady dopiero po zaakceptowaniu modułu, granice w `module_critic_guard.md` i `outline_critic_guard.md`; testy `test_the_outline_hears_the_critics_objection_when_a_module_cannot_settle`, `test_a_critic_block_teaches_the_author_only_when_the_module_settles`, `test_the_critic_prompts_keep_to_the_outlines_promises_and_the_prompt_scope`).**
- Pełny łańcuch z `02/logs/events.jsonl` i `llm_interactions.jsonl`:
  1. `plan_outline` obiecał w `rs_ensemble_detector.py` funkcje modułowe: `provides: ['fit_reference(...)', 'get_scores(...)', 'detect(...)']`. `plan_module` (SML, 14 s) wygenerował te 3 funkcje.
  2. `module_critic_guard` (krok 15) zablokował moduł, nakazując zamknięcie funkcji jako metod w klasie `RandomSubspaceEnsemble`.
  3. Ewolucja po krytyku (§XVIII, krok 16 `AGENT_MUTATED`) natychmiast dopisała do `plan_module.md` w piaskownicy regułę nakazującą modelować stan wyłącznie przez klasy. W próbach 2 i 3 `plan_module` (LRM) zwrócił klasę `RandomSubspaceEnsemble`, którą kod odrzucił (`the outline promises fit_reference, get_scores, detect ... the interface does not declare them`, bo metody w `spec_from_stub` mają postać `Klasa.metoda`).
  4. Podczas eskalacji do `plan_outline` (`plan_stages.py:90`, krok 19) zarys dostał wyłącznie komunikat `MODULE [rs_ensemble_detector.py]: the outline promises...` **bez treści blokady krytyka mówiącej, dlaczego moduł przeszedł na klasę** — więc zostawił `rs_ensemble_detector.py` bez zmian, natomiast `outline_critic_guard` (krok 20) wymusił zmyślony moduł `literature_review.py` dla Rozdziału 2 (przegląd literatury). W kolejnym cyklu zmutowany `plan_module` znów wygenerował klasę (`RandomSubspaceDetector`) → `PLAN_REJECTED`.
- *Naprawa:* (a) w `plan_stages.py` przy eskalacji `module_cannot_settle` dołączać również ostatnie zastrzeżenia `objections` z `module_critic_guard`, a uwagi krytyka modułu żądające zmiany publicznych nazw z `provides` kierować do zarysu; (b) w `module_critic_guard.md` zakazać usuwania nazw obiecanych w `module.provides`, a w `outline_critic_guard.md` zakazać wymagania modułów `.py` dla rozdziałów teoretycznych/literaturowych; (c) nie uruchamiać mutacji promptu `plan_module.md` po pojedynczej blokadzie krytyka w obrębie jednego modułu.

**P9. Pomiar §XXIX z dzisiejszego biegu (szkic JSON i udział LRM), odcisk błędu w `fragment_replan` i porządek w testach (`P9a`–`P9c`).**
- **P9a — WDROŻONE** (reguła o `imports` w `plan_module.md`, test `test_the_module_author_is_told_that_a_type_needs_its_import`): **P9a (telemetria SML/LRM i brakujące importy w szkicu SML):** `plan_sketch.py` (D5) wyeliminował pisanie ciał funkcji w planie, ale SML (`qwen3.5:4b`) w 1. próbie `plan_module` używa `np.ndarray` w sygnaturach bez dodania `"import numpy as np"` w `"imports"` (`02`, kroki 7 i 10: `STUB_DOES_NOT_IMPORT: NameError: name 'np' is not defined`), co pali próbę SML i eskaluje do LRM. W całym przebiegu LRM nadal zjadł **77% czasu LLM w `01`** (49,2 z 63,7 min; 93 LRM vs 71 SML) oraz **92% w `02`** (9,9 z 10,8 min; 21 LRM vs 4 SML). Dopisać w `plan_module.md` twardą regułę: każdy typ z sygnatury spoza builtins musi mieć odpowiadający wpis w `imports`.
- **P9b — WDROŻONE** (`failure_kinds.error_signature`, `same_error_as_last_round` w dossier, odmowa zmiany interfejsu `SPEC_AMEND_SKIPPED`, pole w `task_planner.md`; testy w `test_replan_of_failed_vertices.py`): **P9b (odcisk błędu między rundami w `fragment_replan`):** w rundach 2–4 i 6 `REPLANNED.interfaces_changed` zmieniał interfejs `game_loop.py` i `q_learning_agent.py` mimo niezmienionego odcisku błędu. Zapisywać odcisk ostatnich błędów wierzchołka (`failure_kinds._issue_fingerprints`) po rundzie; gdy odcisk się nie zmienił, nie ponawiać zmiany interfejsu tego samego modułu.
- **P9c — WDROŻONE** (`small_result_folder` w `tests/support/resume_sandbox.py`): **P9c (`tests/replanning/test_resume.py`):** 2 testy (`test_a_result_folder_is_unbundled_into_the_flat_workspace`, `test_a_sandbox_is_staged_before_it_can_be_wiped`) zależą od żywego katalogu `adk/workspace/benchmarks/01_rl_tictactoe`, który zmienił zestaw plików w `b16312f`; przenieść na własną małą fiksturę w `tests/support/`.

---

## §XXX.3. Kolejność wdrożenia

1. **P6 + P7** (atrybucja wyjątku w ramce testu + powtórzonego wyjątku po zmianie modułu w `failure_attribution.py`; normalizacja `Klasa.metoda` i `<module>` oraz komunikaty w `ast_editor.py`) — usuwa 6-rundową pętlę i 15 odrzuceń zapisu w `01`.
2. **P8** (pełny kontekst eskalacji w `plan_stages.py`, granice `module_critic_guard.md` / `outline_critic_guard.md`, wyłączenie przedwczesnej mutacji `plan_module.md`) — odblokowuje planowanie `02`.
3. **P1 + P2 + P3 + P4** (korekta `settled_decisions` dla `keep`, spójny szablon JSON w `plan_outline.md`, `headlines` zamiast uciętych 400 znaków i filtr `suspicious` w `implementation_audit.py`, wyzwalanie `_redesign_failed` dopiero po nieudanej rundzie lokalnej) — naprawia przeprojektowanie przed kolejnym przebiegiem na żywo.
4. **P9a + P9b + P9c** (reguła `imports` w `plan_module.md`, odcisk błędu między rundami w `fragment_replan.py`, niezależna fikstura w `test_resume.py`).

**Stan 2026-11-25 (wieczór):** P1–P9c wdrożone wraz z testami; nie ma jeszcze przebiegu na żywo. Do obserwacji w następnym przebiegu: czy `REDESIGN_FALLBACK` znika, czy `VERDICT.findings` pokazuje test i wyjątek, czy test obwiniony po powtórzeniu (`TEST_REVIEW`) kończy pętlę `.FF..`, czy `PLAN_REJECTED` w planowaniu 02 znika.


---

# §XXXI — 2026-11-26: przebieg 01 z 25.11 wieczorem (po wdrożeniu §XXX; przerwany po 125 min) — błąd testu naprawiany przez kodera, projektant bez pamięci, krytycy w przeprojektowaniu, zostające stare testy (P1, P2, P5 wdrożone; P3, P4 wycofane)

Źródło: `adk/workspace/benchmarks/_evolved_adk_state/01_rl_tictactoe/workspace/logs/events.jsonl` (1047 zdarzeń, 21:02–23:09 UTC; przebieg ręcznie zatrzymany, kopia do `benchmarks/01_rl_tictactoe/` nie powstała, bo proces został zabity, nie przerwany `Ctrl+C`). Plik `benchmarks/01_rl_tictactoe/logs/events.jsonl` w tym czasie był jeszcze z przebiegu 17:49.

## §XXXI.1. Gdzie poszedł czas (125 min, 107 min LLM)

- planowanie i przeprojektowanie: 66 min (62%); naprawy 23,5 min; pierwsze budowanie 14,6 min;
- plan początkowy 23 min: 48 wywołań planowania (`plan_module` 19, `module_critic_guard` 12, `plan_outline` 6, `outline_critic_guard` 4, `plan_critic_guard` 3, `evolution_architect` 4); krytyk główny odrzucał plan 3 razy (metryka `loss_rate_vs_minimax`, docstringi `run_experiment`, `update` bez `epsilon`), po czym plan szedł dalej jako `PLAN_ACCEPTED_OVER_CRITIC` (to samo w przebiegu 24.11);
- przeprojektowanie nr 1 (12 min) zastosowane; nr 2 (84.–105. min, **21 min**) zakończone `REDESIGN_FALLBACK` (`STUB_DOES_NOT_IMPORT [figures.py]: NameError: name 'train_log' is not defined`): po przebudowie przez krytyków powstał drugi pełny cykl planowania (krytyk główny FAIL ×2, trzy rewizje zarysu, `evolution_architect` zmutował prompty) z nowymi wymaganiami (metryka `draw_rate_vs_minimax`, parametr `epsilon`).

## §XXXI.2. Co jest źle i co wdrożono

**P1. Naprawa pliku testu szła do kodera, który nie może go zapisać (WDROŻONE).** `D1_1_FIX2`, `R4_1_FIX1/2`, `D2_1_FIX2`: werdykt `tests/test_game.py -- IMPORT_OUTSIDE_SPEC` (błąd testu), a `failed_agent = seed_coder` (z `last_writer` wierzchołka testu), więc bramka odrzucała zapis („test files belong to the tester”) 6 razy, z 10× `CODER_TEST_WRITE_SKIPPED`, a tester ani razu nie dostał zadania. *Naprawa:* agent pliku testu to zawsze tester (`verification.py`, `repair.py`: `_is_test` → `_agent_for_path`). Test: `test_a_failing_test_file_is_the_testers_even_when_the_coder_was_its_last_writer`.

**P2. Projektant nie pamiętał własnych rund (WDROŻONE).** Runda 1: „stany jako napisy zamiast tablic numpy”; runda 2: „tablice numpy” — projekt przeskakiwał i był budowany dwa razy. *Naprawa:* `revision.earlier_rounds` (ostatnie 3 rundy: moduły zmienione/dodane/usunięte z powodem i wynik `applied` / `not built: <powód>`), reguła w `plan_outline.md`: nie cofać decyzji bez błędu, który ją wskazuje jako przyczynę. Testy: `test_the_designer_sees_what_its_earlier_rounds_decided_and_how_they_ended`, `test_a_round_that_could_not_be_built_is_remembered_with_its_reason`.

**P3. Krytycy w przeprojektowaniu — NIE WDROŻONE, wycofane (decyzja użytkownika 2026-11-26).** Obserwacja z przebiegu: w przeprojektowaniu nr 2 krytyk główny odrzucił plan dwa razy i dołożył wymagania (metryka `draw_rate_vs_minimax`, parametr `epsilon`), co uruchomiło rewizje zarysu i ponowne planowanie modułów (21 min, `REDESIGN_FALLBACK`). Krytycy są jednak strażnikiem przed halucynacjami planu i mają działać także tu; wyłączanie ich zamieniłoby kontrolę jakości na oszczędność czasu. Zostają bez zmian. Jeśli koszt będzie dalej problemem, ograniczać ich zakres (np. zakaz dokładania metryk spoza `thesis_statement`), nie ich obecność.

**P4. `FINAL_ROUNDS` — NIE ZMIENIONE (2).** Stała mówi, ile razy krytyk główny może odesłać uwagi do modułów lub zarysu, zanim plan wykonywalny pójdzie dalej (`PLAN_ACCEPTED_OVER_CRITIC`); 2 to do trzech przebiegów krytyka. W bieżącym przebiegu rundy miały skutek (`PLAN_OUTLINE_REVISED` zmienił `agent.py`, `experiment.py`, `figures.py`, `game.py` po pierwszej uwadze o metrykach), więc stwierdzenie, że nic nie dały, było przesadą; dowód był też częściowo z audytu 24.11, nie z logu. Koszt rundy (ok. 5 min) jest znany, ale bez dowodu, że uwagi są chybione, stała zostaje.

**P5. Zostający stary test blokuje nowy moduł (WDROŻONE przez hipergraf, bez kasowania plików).** `tests/test_game.py` z importem `get_current_player` (nazwa, której żaden interfejs nie deklaruje) padał w `D1_1`, `D2_1`, `R4_1` przez dwa przeprojektowania: po przeprojektowaniu wierzchołek testu ma stan `spec` (do napisania pod nowy projekt), ale `_task_scope` dokładał jego stary plik do weryfikacji modułu. *Naprawa:* `verification._task_scope` pomija test z H w stanie `spec`, o ile nie jest celem zadania ani nie został w nim zapisany; plik zostaje (tester naprawia go razem z importami, kolejka `D<n>` ma jego zadanie), a gdy tester zapisze test, wierzchołek przechodzi na `written` i wraca do zakresu. Testy: `test_a_test_the_plan_has_not_had_written_yet_is_not_judged_with_the_module_it_tests`, `test_the_new_queue_has_a_task_for_the_tester_on_the_stale_test`.

## §XXXI.3. Nie zrobione / do obserwacji

- **Zakleszczenie `config.py` ↔ `figures.py` w rundzie 2** (3× `STUB_DOES_NOT_IMPORT [figures.py]` przypisane modułowi `config.py`): moduł zostawiony przez projektanta (`figures.py`) łamie się o zmieniony interfejs, ale jest ponownie sprawdzany dopiero po `config.py`, który nie może się zaakceptować. Pomysł: gdy ten sam `STUB_DOES_NOT_IMPORT [inny moduł]` powtarza się dla modułu, otwierać ten inny moduł zamiast ponawiać obecny.
- **Ponowne otwieranie modułów w planie początkowym:** `PLAN_MODULE_REOPENED` 33× w całym przebiegu; po P3/P4 powinno spaść, zmierzyć.
- Kopia logów po ręcznym zatrzymaniu: przerwanie przez `Ctrl+C` zapisuje wyniki i `evolved_adk/`; zabicie procesu nie.
- **Pochodzenie dowodów (korekta 2026-11-26):** liczby czasu, `earlier_rounds`, `D1_1`/`R4_1`/`D2_1` i zakleszczenie pochodzą z bieżącego przebiegu (`_evolved_adk_state/…/events.jsonl`, 21:02–23:09 UTC). Diagnoza §XXX (P1–P9c) pochodziła z przebiegu 17:49, a przebieg 21:02 już ją zawierał; tu widać, co z niej zostało (naprawa testu przez kodera, stare testy). Zdanie o 24.11 przy `FINAL_ROUNDS` było z tekstu audytu, nie z logu.


---

# §XXXII — 2026-11-26: przebieg 01 z 26.11 rano (po §XXXI; `COMPLETED_WITH_GAPS`, 33 min) — porzucone zadanie po winie testu i znak sterujący w rozdziale (P1, P2 wdrożone)

Źródło: `adk/workspace/benchmarks/01_rl_tictactoe/logs/events.jsonl` (418 zdarzeń, 08:38–09:11 UTC) i `evolved_adk/state/*.json` tego przebiegu; przebiegu 02 nie uruchomiono. Wszystkie liczby poniżej pochodzą z tego pliku.

## §XXXII.1. Stan przebiegu

- 33 min i 97 wywołań LLM (32 min), przy 125 min w poprzednim; planowanie 13,3 min (41%), pierwsze budowanie 8,6 min, naprawy 8,2 min. Przeprojektowanie nie ruszyło ani razu (po 2 rundach przeplanowania nie było wierzchołka `failed`), więc P2 i P5 z §XXXI nie zostały jeszcze sprawdzone w praktyce.
- **Potwierdzone jako działające:** `VERDICT.findings` mówi, co padło (`tests/test_environment.py > test_tic_tac_toe_env_init, line 10: assert env.observation_space.high[0] == 2 -- ValueError: The truth value of an array…`); porażki plików testów idą do `seed_tester` (`T3`, `T7`, `R2_1` z `failed_file = tests/test_environment.py`), nie ma ani jednego `CODER_TEST_WRITE_SKIPPED` ani odrzucenia zapisu testu przez kodera (w poprzednim przebiegu 10 i 6).
- Wynik: 16 z 17 wierzchołków `verified`; `experiment.py` w stanie `impl`; PDF nie powstał.

## §XXXII.2. Co było nie tak i co wdrożono

**P1. Zadanie, które upadło z winy testu, nie wracało po naprawie testu (WDROŻONE).** `R2_1` (eksperyment) po 3 próbach padło z `failed_file = tests/test_environment.py`; `_mark_failed` oznaczyło wierzchołek testu jako `failed`, a zadanie dostało `FAILED`, bo odroczenie (`TASK_DEFERRED`) wymaga, żeby `readiness` wierzchołka zadania czekała na obwinionego, a eksperyment nie zależy od wierzchołka testu. Przeplanowanie naprawiło test (`R2_2` → `verified`, 30,3 min), ale `experiment.py` został w stanie `impl` bez zadania w kolejce (przeplanowanie obejmuje tylko `failed`), więc przebieg skończył się z nim jako luką. *Naprawa:* zadanie zapamiętuje `blamed` (obwiniony wierzchołek), a `schedule._requeue_blamed` na końcu kolejki wraca do `TODO` (raz, z zerem prób, `TASK_REQUEUED`), gdy obwiniony jest `verified`, a własny wierzchołek zadania nie jest ani `verified`, ani `failed`. Testy: `test_a_task_that_failed_for_another_vertexs_fault_runs_again_once_that_vertex_is_repaired`, `test_a_task_is_not_run_again_while_the_vertex_at_fault_is_still_broken`, `test_a_vertex_that_was_verified_meanwhile_or_failed_itself_is_left_alone`.

**P2. Znak sterujący w rozdziale zatrzymuje PDF i nikt go nie widzi (WDROŻONE).** W `thesis.md` (rozdział 1, linia 4) stoi `$\x08ar{r}$`: JSON odczytał `\b` z `\bar` jako backspace. XeTeX kończy błędem `thesis.compiled.tex:65: Text line contains an invalid character`, bez wskazania źródła; harness trzy razy przepisał rozdział 1 (`Q1_PDF`–`Q3_PDF`), audyt się nie zmienił i przebieg zakończył się `AUDYT PLIKOW SIE NIE ZMIENIL`. Weryfikacja rozdziałów przechodziła (`PASS`) z tym znakiem. *Naprawa:* `tools/verification/document_chars.control_characters` i `agent_texts.control_character_in_document` — każdy znak sterujący poza tabulatorem, nowym wierszem i CR w `*.md`/`*.tex` jest ustaleniem weryfikacji dokumentu (`CONTROL_CHARACTER [thesis.md]: line N … write every LaTeX backslash doubled`), więc pada zadanie rozdziału, który go wpisał. Testy: `tests/verification/test_document_control_characters.py`.

## §XXXII.3. Nie zrobione / do obserwacji

- **Tester na modelu 4B nie umie napisać asercji o tablicy numpy** (`ValueError: The truth value of an array…` w `T3` trzy razy i w `R2_2`, w końcu `verified` po 5 porażkach wierzchołka). Przyczyna po stronie planu: interfejs `environment.py` odtwarza `gym` (`observation_space.high[0]`, `Box`) dla kółka i krzyżyk, a test patrzy na tablicę zamiast skalaru. Atrybucja do testera działa (P6 z §XXX); pozostaje jakość testu. Pomysł: prompt testera z regułą o porównaniach tablic (`np.array_equal`, `.item()`), albo krytyk modułu pyta, czy `gym` jest potrzebny.
- **Koder 4B napisał w `environment.py` bezsensowne `run_episode`** (`isinstance(agent_p1(step), int) …`, nazwy `step`, `x` bez definicji; trzy werdykty `F821`) i dopiero po dwóch naprawach dostał poprawny kod; model niższej klasy, bez winy harnessu.
- **Przebieg 02 nie ruszył** (zadanie 01 zakończone, przebieg zatrzymany), więc poprawka §XXX P8 (plan 02) nie była dziś sprawdzona.


---

# §XXXIII — 2026-11-26: decyzja użytkownika — na razie tylko duży model (wdrożone); limit rozmiaru pliku wdrożony i wycofany

Źródło decyzji: rozmowa po przebiegu 01 z 26.11 (§XXXII). `experiment.py` miał 240 z 509 linii kodu (47%), a pozostałe moduły 9–95; każde przeplanowanie kończyło się w tym pliku. Użytkownik: najpierw domknąć harness na dużym modelu, potem sprawdzać go na mniejszych; żaden plik nie może mieć połowy kodu projektu.

## §XXXIII.1. Tylko duży model, odwracalnie

- `core.models.forced_tier()` czyta `HARNESS_FORCE_TIER` (`SML` | `LRM` | `none`); **bez zmiennej = `LRM`**. Używają jej `complexity_router.select_model_tier` / `select_planning_tier` (logi zadań pokazują prawdziwy poziom) i `core.llm.call_agent` (jedno miejsce, przez które przechodzi każde wywołanie, także te, które same wołają `model_tier="SML"`: audytorzy, `implementation_auditor`).
- Dwa poziomy zostają w kodzie, w `.env` i w routerze: `HARNESS_FORCE_TIER=none` przywraca projekt „SML pracuje, LRM eskaluje”; `SML` wymusza jeden mały poziom (przyszły eksperyment na mniejszych modelach). `.env` nie był ruszany; opis zmiennej jest w `.env.example`. Testy ustawiają `none` w `tests/conftest.py`, bo opisują projekt dwupoziomowy.
- Testy: `test_until_the_harness_is_closed_every_call_gets_the_large_model`, `test_a_call_that_names_the_small_model_itself_follows_the_switch` (`tests/orchestration/test_model_tier_routing.py`).
- Zastępuje to decyzję z 2026-11-14 („nie przełączać wszystkiego na duży model”): tamta dotyczyła ukrycia prędkości kosztem celu badawczego, ta jest świadomym, tymczasowym etapem.

## §XXXIII.2. Limit rozmiaru pliku — WYCOFANY tego samego dnia

Wdrożony i usunięty w ciągu jednego dnia: użytkownik chciał ograniczyć **zależności** pliku (jeden plik główny powiązany ze wszystkim), nie jego rozmiar, i uznał limit rozmiaru za niepotrzebną zależność i blokadę. Usunięte: `orchestration/size_gate.py`, wpięcie w `verification.py`, teksty `MODULE_TOO_LARGE`, wiersze o rozmiarze w `plan_outline.md` i `seed_coder.md`, `tests/verification/test_module_size.py` oraz odchudzenie fikstury `FEDERATED_CORE_CODE` (przywrócona). Przed usunięciem pokazał użyteczną rzecz: bramka rozmiaru złapała moduł 196 linii w mocku zadania 4, więc liczenie linii działało; nie zostaje nic z tego w kodzie.

## §XXXIII.3. Nie zrobione (rozważania z rozmowy, bez decyzji)

- Eksperyment generowany przez harness z funkcji `trial(seed) -> dict` per metoda; słownik typów w sygnaturach publicznych (zwykłe typy zamiast tablic numpy dla małych dziedzin); wygenerowane testy kontraktowe; limity liczby funkcji i długości docstringów na szkicu. Zamiast limitu rozmiaru: modularność zarysu, §XXXIV.

---

# §XXXIV — 2026-11-26: modularność zarysu — krytyk i autor szukają układu warstwowego, bez twardego limitu (wdrożone)

**Dane (hipergraf przebiegu 01 z 26.11):** graf zależności to gwiazda: `experiment.py` zależy od `agent`, `baseline`, `config`, `environment` (4), a te cztery nie zależą od niczego i nie spotykają się nigdzie poza eksperymentem; `figures.py` jest odłączony. Cała logika łączenia (pętla gry, kodowanie stanu, treningi, ewaluacja, agregacja) musiała więc trafić do `experiment.py` (240 z 509 linii). Limit „maksymalnie 4 połączenia” niczego by tu nie zmienił (eksperyment ma dokładnie 4). Reguła kodu o zasięgu punktu wejścia jest przechodnia (`plan_outline.outline_violations`), więc warstwy są dozwolone, a gwiazda jest wyborem planisty. `config.py` nie jest wymuszany przez harness (może go nie być).

**Decyzja użytkownika:** bez twardego limitu; krytyk ma próbować znaleźć jak najbardziej modularny układ, nienachalnie i nie za wszelką cenę.

**Wdrożone:**
- `plan_outline.structure_facts(outline)` liczy kodem `direct_dependencies` każdego modułu i `possible_hubs` (moduły z ≥ `HUB_DEPENDENCIES` = 4 bezpośrednimi zależnościami, z flagą `its_dependencies_depend_on_each_other`: czy te zależności zależą od siebie gdziekolwiek indziej). To fakty, nic nie blokują; idą w ładunku krytyka zarysu (`structure`, `plan_stages._outline_stage`).
- `outline_critic_guard.md`, punkt 5 „Modularity, gently”: krytyk szuka najbardziej modularnego układu zgodnego z zadaniem; dla hubu, którego zależności się nie spotykają, proponuje **jeden** moduł pośredni (trainer, evaluator, etap potoku) i zgłasza to **raz** (jako jedyna blokada tego rodzaju: inaczej autor w ogóle by tego nie usłyszał, bo uwagi nieblokujące są tylko logowane); jeśli `review_history` pokazuje, że już zgłosił, nie powtarza, a gdy zależności się spotykają albo warstwa tylko przekazywałaby wywołania, milczy.
- `plan_outline.md`: „Prefer a layered, modular design” — około trzech zależności na moduł, współpraca dwóch modułów dostaje własny moduł, warstwa tylko tam, gdzie ma własną pracę (preferencja, nie reguła).
- Testy w `tests/planning/test_planning_in_stages.py`: fakty dla gwiazdy, układu warstwowego i spotykających się zależności; ładunek krytyka zawiera `structure`; treść promptów.

**Do obserwacji:** czy po zmianie zarys przestaje być gwiazdą (nowy moduł pośredni w `PLAN_OUTLINE_CHECKED`), czy krytyk nie dokłada warstw bez pracy, ile rund zarysu to kosztuje. Nie wdrożone (bez decyzji): eksperyment generowany przez harness z `trial(seed)` per metoda, słownik typów w sygnaturach publicznych.

---

# §XXXV — 2026-11-26 wieczorem: przegląd przebiegu 01 z 26.11 rano — co naprawione, co nie, i miękkie wytyczne dla testera i autora modułu (wdrożone)

Nowszego przebiegu niż 01 z 26.11 (08:38–09:11 UTC) nie ma: żaden proces nie działa, `benchmarks/*/logs` i `_evolved_adk_state/*/workspace/logs` mają te same daty. Zmiany z §XXXII–§XXXIV (kolejkowanie po winie testu, znak sterujący, tylko duży model, modularność zarysu) **nie były jeszcze sprawdzone na żywo**.

## §XXXV.1. Stan wad z przebiegu 01 z 26.11

| Wada | Stan |
|---|---|
| `experiment.py` w `impl` po naprawie testu (zadanie nie wracało) | naprawione, §XXXII P1 (`_requeue_blamed`) |
| backspace w rozdziale zatrzymuje PDF | naprawione, §XXXII P2 (`CONTROL_CHARACTER`) |
| cały eksperyment w jednym pliku (gwiazda zależności) | częściowo, §XXXIV (fakty o hubach, jednorazowa uwaga krytyka, wskazówka dla autora zarysu) |
| tester pisze `assert array == value` (`ValueError` w `T3` ×3, `R2_2`; wcześniej `x in [tablic]`) i bare `gym` bez importu (`NameError`) | **naprawione miękko tutaj** (prompt testera) |
| interfejs naśladujący framework (`observation_space.high[0]`, `Box`) i tablice numpy jako stany (klucze niehaszowalne 25.11, nieczytelne testy 26.11) | **naprawione miękko tutaj** (prompt autora modułu) |
| koder 4B pisze bezsensowny `run_episode` (`F821`) | bez zmian w harnessie; jakość modelu, adresuje przejście na LRM (§XXXIII) |
| przeprojektowanie ani razu nie ruszyło | do sprawdzenia w następnym przebiegu (§XXXI P2, P5) |
| zakleszczenie `config.py` ↔ `figures.py` (§XXXI.3) | **niezamknięte**: wymaga otwierania zostawionego modułu w trakcie `_settle` bez żywego przypadku do odtworzenia; nie ruszano |

## §XXXV.2. Wdrożone (miękkie wytyczne, zgodnie z preferencją użytkownika: bez twardych blokad)

- `seed_tester.md` (reguła 2): wartości numpy nigdy w `==`, `in`, `if` (`np.array_equal`, `np.allclose`, `.item()`, `.tolist()`, `.shape`, indeksowanie do skalaru) oraz import na górze pliku każdej używanej nazwy.
- `plan_module.md`: „Plain types first” — w publicznych sygnaturach małej dziedziny zwykłe typy (`tuple[int, ...]` dla planszy 3x3, `int` dla akcji), numpy tylko dla pracy numerycznej, bez kopiowania API frameworku (gym, `Box`), chyba że badanie tego chce.
- Testy: `test_the_tester_is_told_how_to_compare_numpy_values_and_to_import_what_it_uses`, `test_the_module_author_prefers_plain_types_to_arrays_and_framework_apis` (`tests/agents/test_prompt_consistency.py`).

## §XXXV.3. Do sprawdzenia w następnym przebiegu (01 i 02 na `HARNESS_FORCE_TIER`, domyślnie LRM)

1. Czy zarys przestaje być gwiazdą (nowy moduł pośredni w `PLAN_OUTLINE_CHECKED`) i czy krytyk nie dokłada warstw bez pracy.
2. Czy zadanie po winie testu wraca (`TASK_REQUEUED`) i czy `experiment.py` kończy `verified`.
3. Czy w testach znikają `ValueError` o tablicach i czy interfejsy używają zwykłych typów.
4. Czy 02 przechodzi planowanie (§XXX P8), czy pojawia się `REDESIGN_*` i `earlier_rounds`, ile trwa całość (cel: poniżej 33 min z 26.11, bo duży model jest wolniejszy na wywołanie, ale wywołań ma być mniej).


---

# §XXXVI — 2026-11-27: przebieg 01 z 26.11 wieczorem (LRM, przerwany po ~3 h) — trzy pętle harnessu (wdrożone)

Źródło: żywe logi `_evolved_adk_state/01_rl_tictactoe/workspace/logs/` (`events.jsonl`, `agent_trace.jsonl`), czytane narzędziem `scripts/task_timeline.py` (dopisane tego dnia). Przebieg: 268 wywołań LLM, 20 zadań DONE, 14 FAILED, 4 przeplanowania, 2 redesigny (jeden zastosowany), `HARNESS_BUG_REPORTED`. Zadania są mniejsze i jest ich więcej (§XXXIV działa), ale przebieg się nie kończył z trzech przyczyn po stronie harnessu. Zakres tego wpisu to **tylko te trzy**; reszta obserwacji jest niżej, bez zmian w kodzie.

## §XXXVI.1. Poprawny test obwiniany przez 7 rund (`_suspect_test`)

- **Objaw:** `test_get_legal_actions_terminated_game` padał w T3, R1_2, R1_1, D1_2, R2_2, R3_2, R4_2 (piętnaście werdyktów); tester przepisywał test, który był poprawny.
- **Przyczyna kodu:** `environment.py:step` zwraca `terminated=True`, ale nie ustawia `self._terminated`, więc `get_legal_actions()` po wygranej zwracało `[0, 1]` (odtworzone lokalnie partią `legal[-1]`).
- **Przyczyna harnessu:** `_suspect_test` (§XIV Q2) obwinia test, gdy moduł jest `verified` a test nowy. Ale `verified` pierwszego zadania modułu znaczy tylko „kompiluje się, importuje, ma nazwy planu”; żaden test zachowania jeszcze nie przeszedł. Tester dostawał w naprawie `test_contradicts_verified_module` („environment.py already gives every result its specification examples require… change nothing in the module”), czyli fałszywą wskazówkę.
- **Poprawka:** reguła symetryczna do §XXX P6. Ten sam błąd (te same linie `E …`) tego samego testu, który przetrwał dwie różne wersje **testu** (`version` w historii wierzchołka testu), oznacza, że winny jest moduł: `_suspect_test` zwraca `False`, a komunikat o podejrzanym teście nie trafia do testera. Reguła §XIV Q2 pozostaje dla pierwszej próby.
- **Test:** `test_a_test_whose_error_survives_two_rewrites_of_the_test_is_not_the_suspect_even_against_a_verified_module` (`tests/verification/test_culprit_attribution.py`; jedna wersja i inny błąd za każdym razem nadal czynią test podejrzanym).
- **Nie zrobione:** R1_1 dostał opis zadania o zawieszeniu w `_check_winner` z poprzedniej rundy (ostatni zapis historii modułu), a nie o bieżącym teście. Nie ruszano.

## §XXXVI.2. Rozdział z odwołaniem do zniknętego symbolu niewidoczny dla naprawy (9 nieudanych napraw tezy)

- **Objaw:** D1_11–D1_13 (rozdziały 4–6) padały 9 razy z „Symbol 'evaluate_games' not found in 'evaluator.py'”; odpowiedzi pisarza nie zawierały tej nazwy, a `may_cite` miało poprawny `evaluate_symmetric`.
- **Przyczyna:** rozdział 3 (T16) powstał przed redesignem i cytował `evaluate_games` i `run_symmetric_evaluation` (zmienione przez redesign). Weryfikacja sprawdza całą tezę, a komunikat kompilatora odwołań nie zawierał samego odwołania, więc w opisie naprawy nie było `\ref_ast{…}`. `_document_context` pokazuje rozdziały zawierające odwołania z opisu zadania, a bez nich ogon dokumentu (600 znaków): pisarz nie widział rozdziału 3.
- **Poprawka:** `ref_compiler` dołącza odwołanie do ustalenia (`\ref_ast{file:symbol}: …`, tak samo `\ref_csv`, `\ref_fig` przy nieznalezionym celu). Istniejący mechanizm pokazuje wtedy rozdział, który je zawiera; ustalenie nadal jest rozpoznawane jako ustalenie odwołań (`_is_pointer_finding`).
- **Test:** `test_a_pointer_finding_names_the_pointer_so_the_repair_sees_the_chapter_that_holds_it` (`tests/verification/test_symbolic_pointers_and_citations.py`).
- **Nie zrobione:** rozdziały cytujące zmieniony symbol nadal nie wracają same w stan `stale` po redesignie; naprawa teraz widzi rozdział, ale to nadal ona go odnajduje.

## §XXXVI.3. Brak podpowiedzi importu dla nazw z `typing`

- **Objaw:** `experiment.py` używał `Dict`, `List`, `Any` bez importu; trzy naprawy D1_10 powtarzały F821 bez podpowiedzi (podobnie `Tuple` w teście R2_1).
- **Przyczyna:** `import_hints.importable_names` zna kanoniczne pakiety i symbole planu, ale nie `typing`.
- **Poprawka:** `TYPING_NAMES` (`Any`, `Callable`, `Dict`, `Iterable`, `List`, `Literal`, `Mapping`, `Optional`, `Sequence`, `Set`, `Tuple`, `Union`) jako `from typing import X`. Nadal tylko podpowiedź dla autora; harness niczego nie wstawia (D2/D3).
- **Test:** `test_an_undefined_annotation_name_gets_its_typing_import_as_a_hint` (`tests/building/test_what_a_builder_is_shown.py`).

## §XXXVI.4. Obserwacje bez zmian w kodzie

- D1_10: pierwsze zlecenie naprawy F821 w `experiment.py` poszło do `trainer.py` (`failed_file=trainer.py`); prawdopodobnie ustalenie kontraktu miało pierwszeństwo przed ruffem w wyborze pliku. Nie zbadane do końca.
- Czas: planowanie i research to 49% (59 min), `plan_module` 74 wywołania; krytyk zarysu raz z `done_reason: length` (252 s).
- `TASK_REQUEUED` nie wystąpił (brak takiego przypadku), błędów `ValueError` o tablicach w testach nie było.
- Zakleszczenie `config.py` ↔ `figures.py` (§XXXI.3) nadal otwarte.


---

# §XXXVII — 2026-11-27: pogłębiona analiza przerwanego przebiegu 01 z 26.11 wieczorem (piaskownica po utracie zasilania) — siedem dalszych błędów konstrukcyjnych harnessu (do decyzji, nic niewdrożone)

Źródło: pełny stan i logi z piaskownicy `adk/workspace/benchmarks/_evolved_adk_state/01_rl_tictactoe/` (`workspace/logs/{events.jsonl,agent_trace.jsonl}`, `state/{task_queue,hypergraph,implementation_audit,academic_blueprint,evolution_history}.json`, zmutowane `agents/**/*.md`, pliki `workspace/*.py` i `workspace/tests/*.py`). Przebieg trwał `20:57:42 → 23:07:19 UTC` (280 startów LLM na `qwen3.6:35b`, 121,4 min czasu modelu) i urwał się na braku prądu w trakcie wywołania `#280 plan_module` w 2. rundzie przeprojektowania.

Poza trzema poprawkami wdrożonymi w §XXXVI, przebieg ujawnił siedem poważniejszych usterek harnessu (w tym lukę w poprawce z §XXXVI.2 oraz pełne wyjaśnienie zagadki `D1_10` z §XXXVI.4).

## §XXXVII.1. Sabotaż przeprojektowania nr 2: 23 minuty mielenia od zera zweryfikowanych modułów

- **Objaw:** O `22:44:46` ruszył Redesign 2 dla `failed: ["evaluator.py", "tests/test_environment.py", "thesis.md#ch4", "thesis.md#ch5", "thesis.md#ch6"]`. W tym momencie `q_agent.py` + `tests/test_q_agent.py` (od `22:11:56`) oraz `trainer.py` + `tests/test_trainer.py` (od `22:39:05`) były w pełni `verified`. Mimo to projektant w `REDESIGN_GUIDELINES` (`22:47:33`) oznaczył **5 z 7 modułów jako `"status": "change"`**, kopiując **słowo w słowo** uzasadnienia `why` z Rundy 1 sprzed godziny (`"Was a stub..."` dla `trainer.py`/`evaluator.py`/`experiment.py`, `"Fixes AttributeError ... _states"` z `R1_4` dla `q_agent.py`), podczas gdy `PLAN_OUTLINE_REVISED` odnotował **`changed: [], removed: []`**. Aż do utraty zasilania (`23:07:19`) harness od nowa projektował interfejsy działających modułów.
- **Trzy przyczyny po stronie harnessu:**
  1. **Stare błędy na `verified` wierzchołkach w `implementation_audit`:** `spec_gate._remember_verdict` nigdy nie czyści `Vertex.history` po przejściu wierzchołka na `verified`, a `implementation_audit.audit_facts` (linia 109) bezwarunkowo wpisuje `"errors": _error_lines(_latest_errors(vertex.history))`. W `state/implementation_audit.json` zweryfikowany `q_agent.py` nadal pokazywał dawny `IndexError` z `D1_4`, a zweryfikowany `trainer.py` — `TypeError: unexpected keyword argument 'seed'` z `D1_10`. Przez niepuste `errors` żaden z nich nie kwalifikował się też jako `quiet` w `compact_audit`.
  2. **Asymetria walidatora `redesign_rules.revision_violations`:** walidator odrzuca `status == "keep"` przy zmienionym wpisie zarysu (`redesign_keep_changed`), ale **przepuszcza `status == "change"` przy identycznym wpisie zarysu (`changed == set()`)**, a warunek pustej rewizji (`if not (changed or removed or redesigned)`, linia 89) uznaje samą etykietę `"change"` za zmianę. Następnie `redesign._redesign_failed` (linie 121–123) wymusza otwarcie każdego takiego modułu w `_converge`, a `_apply_redesign` (linia 216) kasuje jego stan `verified`.
  3. **Pułapka `earlier_rounds` w `plan_outline.md` (linia 60):** instrukcja *„Do not reverse a decision of an earlier round … unless the errors show that decision as the cause”* w zestawieniu ze słownikiem `decisions` z Rundy 1 zachęciła model do przeklejenia `status: "change"` z Rundy 1 zamiast ustawienia `"keep"` dla modułów naprawionych między rundami.

## §XXXVII.2. Nieskończony ping-pong `experiment.py` ↔ `evaluator.py` (`R3_1` ↔ `R4_1`) i zatruty `results.csv = verified`

- **Przyczyna w kodzie workspace'u:** W `experiment.py` koder w linii 23 przekazał poprawnie `opponent_callable=random_opponent.select_action` do `train_agent`, ale w linii 27 przekazał sam obiekt `opponent=random_opponent` (`RandomAgent` bez `__call__`) do `evaluate_symmetric`, które oczekiwało `Callable[[TicTacToeEnv], int]`.
- **Trzy błędy harnessu składające się na cykl bez wyjścia:**
  1. **Ślepa atrybucja najgłębszej ramki (`R3_1`, `22:23:30`):** Uruchomienie eksperymentu padło wewnątrz `evaluator.py:32` (`action = opponent(env)` → `TypeError: 'RandomAgent' object is not callable`). `failure_attribution._traceback_culprit` bierze zawsze najgłębszą ramkę w workspace'ie, więc obwinił **zweryfikowany `evaluator.py`** (mający zielony `tests/test_evaluator.py`) zamiast wywołującego **`experiment.py`**.
  2. **Rozbicie `evaluator.py` + przedwczesny `DATA_PRODUCED` (`R3_1_FIX1`, `22:24:11`):** W szybkiej naprawie koder zmienił `evaluator.py` na `opponent.select_action(env)`. Eksperyment przeszedł i zapisał `results.csv` → `building._refresh_experiment_after_code` natychmiast wywołało `_record_data_produced()`, ustawiając **`results.csv` w stan `verified` przed uruchomieniem weryfikacji zadania**. Chwilę później weryfikacja `R3_1_FIX1` **oblała** zarówno `tests/test_evaluator.py` (`MockOpponent` miał `__call__`, nie miał `.select_action`), jak i kontrolę metryk (`experiment.py` zapisało w kolumnie `metric` nazwę `'win_rate'` zamiast zadeklarowanego `'win_rate_q_vs_random'` oraz `NaN` dla `convergence_epoch`). Mimo oblanej weryfikacji:
     - `results.csv` **pozostało `verified`**, przedwcześnie odblokowując pisanie rozdziałów wynikowych `D1_11`–`D1_13` na niekompletnych danych;
     - ustalenia o brakujących metrykach z `experiment.py` dopisały się do `history` wierzchołka **`evaluator.py`** i trafiły później do opisu zadania `R4_1`.
  3. **`DATA_FAILED` ignorowane na zadaniu modułu zamyka pętlę (`TASK_DEFERRED` → `R4_1 PASS` → `R3_1` od nowa):** `R3_1` wyczerpało naprawy, przeszło w `WAITING` (`TASK_DEFERRED`, `blamed="evaluator.py"`) i oznaczyło `evaluator.py` jako `failed`. W rundzie 4 zadanie `R4_1` przywróciło w `evaluator.py` wywołanie `opponent(env)`. O `22:41:15` eksperyment znów wybuchł (`DATA_FAILED`: `'RandomAgent' object is not callable`), ale ponieważ `verification._run_verification_step` (linie 152–159) podpina `_last_experiment_error` wyłącznie pod zadania `governs_results` (`entrypoint`/`plots`), **`R4_1` dostało `VERDICT PASS` (`repairs=0`)**. Zweryfikowanie `evaluator.py` o `22:41:16` obudziło `R3_1` (`experiment.py`), które bez jakiejkolwiek zmiany w `experiment.py` powtórzyło cały cykl i o `22:43:08` drugi raz z rzędu odłożyło się z `blamed="evaluator.py"`, wbijając `evaluator.py` z powrotem w `failed`.

## §XXXVII.3. Rozwiązanie zagadki `D1_10` z §XXXVI.4: dwustopniowe porwanie napraw (`0/3` napraw dla `experiment.py`)

Hipoteza z §XXXVI.4 („ustalenie kontraktu miało pierwszeństwo przed ruffem”) nie tłumaczyła przebiegu `D1_10`. Rzeczywisty łańcuch w `verification.py` wyglądał tak:
1. **Priorytet `_last_experiment_error` przed Ruffem (`D1_10` → `trainer.py`):** W `D1_10` `experiment.py` miało 9 błędów Ruffa `F821` (`Dict`, `List`, `Any`), ale zdążyło też wywołać `train_agent(..., env_config={'seed': SEED})`, co rzuciło w `trainer.py:33` `TypeError: TicTacToeEnv.__init__() got an unexpected keyword argument 'seed'` (`DATA_FAILED`). W `verification._run_verification_step` (linie 364–387) kolejność wyboru `failed_file` to: `spec_found` (364) → `_pytest_culprits` (366, pomija Ruffa) → **`_traceback_culprit(_last_experiment_error)` (379)** → **dopiero na końcu `_workspace_paths_in` dla Ruffa (382–387)**. Błąd uruchomienia w sąsiedzie przykrył więc 9 błędów `F821` w samym pliku zadania i skierował `D1_10_FIX1` do `trainer.py`.
2. **`_task_scope` wciąga testy w stanie `failed` (`D1_10_FIX1` → `tests/test_trainer.py`):** Edycja `trainer.py` wpisała go do `_written_since_verification`. W kolejnej weryfikacji `verification._task_scope` (linie 43–46) dołącza każdy test dotkniętego modułu o stanie `!= "spec"` — wciągnęło więc **`tests/test_trainer.py`, które już wcześniej poległo i miało stan `"failed"` po `D1_7`**. Jego `AssertionError` w `_pytest_culprits` (linia 366) przebił zarówno `DATA_FAILED`, jak i Ruffa, przez co `D1_10_FIX2` poszło do `seed_tester` na `tests/test_trainer.py`. Zadanie `D1_10` upadło bez ani jednej naprawy skierowanej do `experiment.py`.

## §XXXVII.4. Wojna promptów w planowaniu: krytycy + `plan_evolution` kontrują §XXXV.2 (62,3 min = 50% czasu LLM, 74 wywołania `plan_module`)

- W §XXXV.2 dopisano do `plan_module.md` (linia 22) regułę **„Plain types first”**: zakaz kopiowania API frameworku (`gym`, `observation_space`, `Box`) i preferencję zwykłych typów Pythona nad `np.ndarray`.
- Prompty `outline_critic_guard.md`, `module_critic_guard.md` i `plan_critic_guard.md` nie dostały odpowiadającej reguły, a `plan_outline` nadal wpisywał w `provides` typy `np.ndarray`/Gymnasium. Krytycy wielokrotnie **blokowali** `environment.py` za niepełną zgodność ze standardem Gymnasium (np. `21:06:46`, `23:04:18`, `23:05:00`: blokada `TicTacToeEnv.reset` za brak argumentu `options` wymaganego przez API Gymnasium).
- Gdy `plan_module` ustępował krytykowi w poprawce, `plan_evolution._learn_from_critic` zapisywało blokadę jako błąd autora i po każdych 2 miejscach uruchamiało Architekta Ewolucji (16 z 21 mutacji `AGENT_MUTATED` w przebiegu dotyczyło `plan_module` i `plan_outline`). W efekcie na końcu zmutowanego `agents/planning/plan_module.md` (linie 76–77) wyhodowano reguły **nakazujące ścisłą walidację sygnatur względem zewnętrznego standardu Gymnasium** — wprost sprzeczne z linią 22 tego samego promptu.

## §XXXVII.5. Trzy luki w obsłudze rozdziałów i wskaźników (w tym dziura w poprawce z §XXXVI.2)

1. **Rozłączny `if / elif` w `building._document_context` (linie 62–68) psuje poprawkę z §XXXVI.2:**
   - W pełnym cyklu naprawy (`repair._repair_cycle`, linia 396) opis zadania dostaje prefiks kontekstu sekcji (`Chapter 4 (Konstrukcja eksperymentu)...`), więc `_extract_canonical_chapter_num` zwraca `target = 4`. Gałąź `elif pointers:` **nigdy się wtedy nie wykonuje** — pisarz nadal widzi wyłącznie Rozdział 4 i nie widzi Rozdziału 3 z zepsutym `\ref_ast{evaluator.py:evaluate_games}`.
   - Z kolei w szybkiej naprawie (`D1_11_FIX1`), gdzie opis nie zawiera numeru rozdziału (`target is None`), `elif pointers:` pokazuje **wyłącznie** Rozdział 3, ukrywając treść Rozdziału 4 będącego celem zadania `D1_11`.
2. **`redesign._carry_over` (linie 55–75) nie cofa rozdziałów cytujących przeprojektowany moduł do `stale`:** Rozdział 3 (`thesis.md#ch3`, napisany w `T16`) miał w hipergrafie krawędź `N:thesis.md#ch3` obserwującą `evaluator.py` (`spec_gate._record_citations`), ale `_carry_over` oznacza jako `stale` wyłącznie testy użytkowników (`new.tests_of(rel)`) oraz `results.csv` — pomija wierzchołki `chapter`. Rozdział 3 został więc `verified` z martwymi wskaźnikami do usuniętych symboli.
3. **Niezamknięta klamra `\ref_ast{...` połyka kolejne akapity (`ref_compiler.py`, linia 316):** W `D1_11` (`22:26:32`) pisarz napisał `` `\ref_ast{random_agent.py:RandomAgent` `` bez `}`. Wyrażenie `r"\\ref_ast\{([^:}]+):([^}]+)\}"` dopasowało `[^}]+` przez dwa akapity aż do `}` następnego `\ref_ast{trainer.py:Trainer}`, produkując mylący komunikat o ukośniku w ścieżce. Wzorzec powinien wykluczać `{` i `\n` (`[^:}\n{]+`) oraz osobno zgłaszać niezamknięty znacznik `\ref_(?:ast|csv|fig)\{`.

## §XXXVII.6. `task_planner` omija D5 (pełne ciała funkcji z błędami w `interfaces`) i zleca łamanie `spec_gate`

1. **Pełne implementacje w `academic_blueprint.json["interfaces"]`:** Zgodnie z obawą zanotowaną po §XXIX D5, `fragment_replan._replan_interfaces` (linie 244–266) zapisuje kod zwrócony przez `task_planner` wprost do `blueprint["interfaces"]` bez wycięcia ciał (`interface_view`). W piaskownicy `q_agent.py`, `evaluator.py` i `experiment.py` mają w `interfaces` pełne 50-liniowe implementacje napisane przez planistę — przy czym ciało `experiment.py` w samym `interfaces` zawierało błędy `opponent=random_opponent`, `'win_rate'` zamiast `'win_rate_q_vs_random'` oraz brak `'convergence_epoch'`.
2. **Polecenia łamiące `TEST_OUTSIDE_SPEC` (`R4_2`):** Ponieważ `environment.py` widniało w `verified_do_not_touch`, `task_planner` w zadaniu `R4_2` wprost polecił testerowi ręczne ustawienie prywatnych pól (`env._board`, `env._terminated = True`), co spowodowało **3 odrzucenia zapisu z rzędu (`SPEC_WRITE_REJECTED: TEST_OUTSIDE_SPEC`)**. W `R4_4` polecił natomiast napisać Rozdział 5 (Wyniki) bez wartości liczbowych.

## §XXXVII.7. Atrybucja zawieszenia (`_HANG_FRAME` w `T9`) i nieświeży opis po `force_ready` (`R1_2` → `R1_1`)

- **Losowa ramka przy zawieszeniu (`failure_attribution._pytest_culprits`, linie 33–37):** W `T9` (`tests/test_trainer.py`) nieskończona pętla leżała w `trainer.py:train_agent`, która w kółko tworzyła i wołała `TicTacToeEnv`. Gdy `faulthandler` przerwał test po 20 s (`21:34:30`), najświeższą ramką było akurat `File "environment.py", line 18 in __init__` (a w 4. próbie sklejony bufor `line 2672 in _check_winner`). Wybór `frames[0]` wysłał kodera w kroku 84 do „naprawiania nieskończonej pętli w `TicTacToeEnv.__init__`”, gdzie nie było żadnej pętli.
- **Zdezaktualizowane `latest_errors` po `force_ready`:** W Rundzie 1 `R1_2` (`tests/test_environment.py`) ruszyło przed `R1_1` (`environment.py`) dzięki `force_ready=True` (`fragment_replan._replan_tasks`, linie 304–305), ale w trakcie `R1_2` szybkie naprawy `R1_2_FIX1/2` zmodyfikowały `environment.py` przed `TASK_DEFERRED`. Gdy bezpośrednio po nim ruszyło `R1_1`, jego opis miał już na sztywno doklejony stary błąd zawieszenia z `_with_latest_errors` z chwili planowania, zamiast aktualnego błędu z `R1_2`.


---

# §XXXVIII — 2026-11-27: przegląd promptów i payloadów wszystkich 14 agentów na danych z żywego przebiegu — za dużo, za mało i rozjazdy prompt ↔ payload (do decyzji, nic niewdrożone)

Źródło: wszystkie prompty `adk/agents/{planning,building,verification,evolution}/*.md`, kod składający ładunki (`context.py`, `building.py`, `plan_stages.py`, `plan_spec.py`, `planning.py`, `fragment_replan.py`, `redesign.py`, `repair.py`, `plan_change.py`, `evolution.py`), `tests/agents/test_prompt_consistency.py` oraz pomiar wszystkich 280 żądań `phase="request"` z `adk/workspace/benchmarks/_evolved_adk_state/01_rl_tictactoe/workspace/logs/agent_trace.jsonl`.

## §XXXVIII.1. Pomiar rozmiarów payloadów w żywym przebiegu (`01_rl_tictactoe`)

| Agent | Wywołań | Payload mediana (zn.) | Payload max (zn.) | Główne składowe w piku |
|---|---:|---:|---:|---|
| `task_planner.md` | 4 | 85 762 | **89 003** | `repair_dossier` (47,4k) + `current_plan` (38,3k: `tasks` 21,4k, `interfaces` 13,8k) |
| `plan_outline.md` | 11 | 7 594 | **30 546** | `revision` w redesignie (20,5k) + `current_outline` (4,1k) |
| `evolution_architect.md` | 23 | 7 431 | **27 407** | `pattern` (13,2k) + `validation_report` (13,2k — identyczna kopia) |
| `plan_module.md` | 75 | 12 140 | **25 969** | `feedback` (11,4k) + `dependencies` (7,1k) + `outline` (3,8k) |
| `seed_coder.md` | 32 | 15 027 | **25 887** | `existing_content` (7,5k) + `specification` (5,6k) + `rejected_answer` (5,2k) + `task` (4,0k) |
| `seed_tester.md` | 46 | 15 214 | **25 552** | `task` (7,7k) + `previous_attempts` (4,6k) + `specification` (4,1k) + `existing_content` (3,6k) |
| `plan_critic_guard.md` | 8 | 19 641 | **22 720** | `interfaces` (9,2k) + `review_history` (6,3k) + `outline` (3,8k) + `academic_blueprint` (1,9k) |
| `module_critic_guard.md` | 40 | 10 994 | **16 645** | `dependencies` (9,4k — domknięcie przechodnie) + `outline` (4,1k) |
| `seed_writer.md` | 18 | 7 831 | 11 755 | `existing_content` (6,6k) + `user_prompt` (1,3k) + `may_cite` (1,1k) |
| `prompt_consolidator.md` | 3 | 9 296 | 9 721 | `base_prompt` (7,1k) + `accumulated_rules` (1,7k) |
| `implementation_auditor.md` | 9 | 7 716 | 9 371 | `source` (5,0k) + `card` (2,3k) + `planned_interface` (2,0k) |
| `outline_critic_guard.md` | 7 | 5 473 | 8 208 | `outline` (4,1k) + `review_history` (2,5k) |
| `remediation_planner.md` | 3 | 6 992 | 7 149 | `specification` (2,6k) + `user_prompt` (1,3k) + `error_report` (0,9k) |
| `background_researcher.md` | 1 | 4 095 | 4 095 | `user_prompt` (1,3k) + `planned_chapters` (0,9k) + `may_cite` (0,6k) |

## §XXXVIII.2. ZA DUŻO — duplikaty, martwy balast i szkodliwe wycieki

1. **`task_planner` (~89 tys. zn., 69–94 s na wywołanie) dostaje >40 tys. zn. duplikatów i historii (`fragment_replan._replan_failed`, linie 204–212):**
   - `current_plan.tasks` (21,4k zn.): wysyłana jest pełna historyczna lista `state.tasks` od początku przebiegu (`T1..T16`, martwe `R1_*`, `D1_*`, `R2_*`, `R3_*`) z doklejonymi wcześniej tracebackami z `_with_latest_errors` i słownikami `harness_bug`. Planista potrzebuje wyłącznie zadań otwartych (`TODO`/`WAITING`).
   - `current_plan.interfaces` (13,8k zn.): zawiera wszystkie moduły (także z `verified_do_not_touch`), bez `interface_view(...)` (więc przenosi pełne ciała wpisane we wcześniejszych rundach), a dla nieudanych modułów dubluje `repair_dossier.failed[i].planned_interface`. Gdy wszystkie `failed` to rozdziały, kod interfejsów jest tam całkiem zbędny.
   - Potrójna kopia tego samego błędu: ostatni werdykt leci w `latest_errors`, jako ostatni element `history`, oraz w opisie wcześniejszego zadania `R*` w `current_plan.tasks`.
2. **`evolution_architect` dostaje identyczne 13,2 tys. zn. dwukrotnie w jednym ładunku (`plan_evolution.py` linie 38–39, `repair.py` linie 227–238):**
   - `pattern.examples` (13 198 zn.) i `validation_report.issues` (13 182 zn.) w `plan_evolution.py` referencjonują dosłownie tę samą listę `examples`, bez limitu znaków na pojedynczy wpis krytyka.
   - Przy `source="planning_critic"` wysyłany jest też pełny `agent_registry` (choć `plan_outline` i `plan_module` w nim nie występują), a w `repair.py` leci `suggested_rule = remediation_directive` zawierające identyfikator zadania (`"Task T3 on node..."`), sprzeczny z zakazem podawania ID zadań w regule.
3. **Domknięcie przechodnie `dependencies` w `plan_module` i `module_critic_guard` (`plan_stages._module_stage`, linia 245):**
   - `_dependency_closure(outline, rel)` wysyła wszystkie moduły pośrednie (do 9,4k zn.), a nie tylko bezpośrednie `module.depends_on`. Ponieważ `plan_module.md` mówi *„Only `dependencies` (by the names they declare)”*, autor widzi w `dependencies` moduły spoza `module.depends_on`, importuje je bezpośrednio i wpada w błąd `USES_UNDECLARED` albo blokadę krytyka.
4. **Duplikat `academic_blueprint` w `plan_critic_guard` i nieprzycięty `feedback` (11,4k zn.) w `plan_module`:**
   - `plan_spec._plan_review` (linie 90–95) wysyła `outline` (zawierające już całe `academic_blueprint`, `entrypoint` i `plots`), a obok dokleja drugi raz identyczne `academic_blueprint` (1,9k zn.) i `entrypoint`.
   - Pojedyncza runda `feedback` w `plan_module` osiągnęła 11 430 zn., bo `plan_spec._critic_review` nie przycina długości pojedynczej uwagi (inaczej niż `module_critic_objection[:600]`).
5. **Pakiety Pythona i zakazane wskaźniki w zadaniach tekstowych oraz podwójny kod w szybkich naprawach (`building.py` linia 138, `context.py` linie 63–64):**
   - `available_packages` (`numpy`, `pytest`, `sklearn`...) trafia w każdym wywołaniu do `seed_writer` i `background_researcher`.
   - `background_researcher` (`T1`, `target_node="thesis.md"`) przez `vertex is None` dostaje `_document_context_slice(h)` z pełnym `may_cite.available_ast_symbols`, mimo że `background_researcher.md` (linia 18) kategorycznie zakazuje używania `\ref_ast` i `\ref_csv`.
   - W szybkiej naprawie z `task.repair_focus` (źródła naprawianych funkcji) `building.py` wysyła równolegle cały plik w `existing_content`; przy `BUILDING_RETRY` mogą jednocześnie polecieć `previous_rejected_answer` i `rejected_answer`.

## §XXXVIII.3. ZA MAŁO — ślepe plamki prowadzące do halucynacji i rozjazdów

1. **`background_researcher` i `seed_writer` dostają wyłącznie gołe klucze BibTeX bez tytułów i abstraktów (`context._literature_slice`, linie 120–126):**
   - `planning.py` pobiera rekordy z arXiv i zapisuje `references.bib`, ale `_literature_slice` przekazuje pisarzom jedynie `available_citation_keys` (145 zn.: 7 samych identyfikatorów w stylu `"deka2022arc"`, `"hwang2023practical"`), bez tytułów, autorów, lat i streszczeń. Autorzy muszą zgadywać zawartość cytowanych prac z samej nazwy klucza. (Dodatkowo w `scout_domain_conventions` → `key_limitations_to_overcome` nadal zaszyty jest sztuczny frazes *„Lacks neuro-symbolic AST/CSV verification and zero-dependency pure-Python reproducibility guarantees”*).
2. **`seed_coder` po pierwszym zapisie traci z payloadu własny zaplanowany interfejs (`context._context_for`, linie 72–80):**
   - `seed_tester` dostaje zawsze pełny `interface_for_test(interfaces, module)` (typy zwracane + docstringi planu z kluczami słowników i przypadkami brzegowymi).
   - `seed_coder` dostaje `"interface"` wyłącznie dla używanych sąsiadów (`uses`), natomiast dla **własnego modułu** widzi tylko `_spec_view` (`symbols: {nazwa: [parametry]}` — bez typów zwracanych i bez docstringa planu). Po nadpisaniu stuba jednozdaniowym docstringiem (zgodnie z `seed_coder.md` pkt 3) koder w żadnej kolejnej naprawie (`_FIX`, `R*`) nie widzi już docstringa kontraktu, z którego rozlicza go tester (tak powstał rozjazd kluczy `'episode_rewards'` vs `'reward_history'` w `trainer.py`).
3. **`seed_writer` nie dostaje `thesis_statement`, `baseline_comparison` ani `metrics` z `academic_blueprint` (`context._document_context_slice`, linie 147–156):**
   - `seed_writer.md` wymaga podania formalnej tezy we Wstępie, opisu porównania z baseline'em na zadeklarowanych metrykach w Eksperymentach i rozliczenia tezy we Wnioskach, ale ładunek zawiera tylko `planned_chapters` i surowy `user_prompt` — zatwierdzone pola z `academic_blueprint` nie są przekazywane.
4. **`evolution_architect` nie widzi promptu ani dotychczasowych reguł agenta, którego mutuje (`evolution._run_evolution_step`, linie 77–85):**
   - Brak podglądu zasad bazowych i sekcji `LEARNED RULES` / `CONSOLIDATED INVARIANTS` mutowanego agenta sprawił, że architekt wygenerował dla `plan_module.md` reguły wymuszające API Gymnasium wprost sprzeczne z linią 22 tego pliku (§XXXVII.4).
5. **Krytycy planowania nie widzą `available_packages`, `experiment_time_limit_s` ani reguły „Plain types first”:**
   - Żaden z trzech krytyków (`outline_critic_guard`, `module_critic_guard`, `plan_critic_guard`) nie dostaje listy pakietów środowiska ani limitu czasu eksperymentu, a brak symetrycznej wytycznej o prostych typach Pythona powodował blokowanie `environment.py` za odejście od Gymnasium.
6. **Brakujące elementy sporu w `remediation_planner`, `plan_change_guard` i `task_planner`:**
   - `remediation_planner` ma oceniać zgodność kodu z sygnaturą i docstringiem (`remediation_planner.md` linia 22), ale w `specification` (`repair.py` linia 355) dostaje tylko nazwy symboli i parametrów (`_specification_symbols`).
   - `plan_change_guard` przy `TEST_OUTSIDE_SPEC` dostaje kod modułu (`implementation`), ale nie dostaje kodu testu zgłaszającego odczyt atrybutu (`plan_change.py` linie 112–122).
   - `task_planner.md` nie ostrzega przed bramką `TEST_OUTSIDE_SPEC` na prywatnych polach `_x` w testach (stąd polecenie ustawiania `env._board` i `env._terminated` w `R4_2`).

## §XXXVIII.4. Rozjazdy prompt ↔ payload poza zasięgiem `test_prompt_consistency.py`

Test `test_every_prompt_names_every_input_the_code_sends` (`tests/agents/test_prompt_consistency.py`, linie 25–61) sprawdza wyłącznie 5 promptów planowania etapowego. W pozostałych 9 agentach w żywym przebiegu wysyłane są klucze nieopisane w ich promptach:
- `background_researcher.md`: z 11 kluczy opisany tylko 1 (`available_citation_keys`); brak opisu `user_prompt`, `task`, `target_file`, `existing_content`, `planned_chapters`, `done_when`, `template_name`, `thesis_type` (+ zbędne `available_packages` i zakazane `may_cite`).
- `seed_writer.md`: brak opisu `user_prompt`, `target_file`, `existing_content` (wraz z etykietami wycinków dokumentu), `available_citation_keys`, `template_name`, `thesis_type` (+ zbędne `available_packages`).
- `seed_coder.md`: brak opisu `user_prompt`, `target_file`, `existing_content`, `rejected_answer`, `previous_rejected_answer`.
- `seed_tester.md`: brak opisu `user_prompt`, `target_file`, `existing_content`, `available_packages`, `rejected_answer`, `previous_rejected_answer`.
- `evolution_architect.md`: brak opisu `validation_report`, `agent_registry`, `agent_failure_count`, `cycle_index`, `task_id`, `target_node`, `suggested_rule`.
- `remediation_planner.md`: brak opisu `user_prompt`, `agent_registry`, `include_docs`, `remediation_directive`.
- `plan_outline.md`: wymienia `domain_context` i `agent_registry`, które są wysyłane w pierwszym planowaniu (`planning.py`), ale pomijane w redesignie (`redesign._redesign_payload`).

## §XXXVIII.5. Proponowany plan porządków (P1–P6, do decyzji)

- **P1 (Odchudzenie `task_planner` z ~89k do ~25k zn.):** w `current_plan.tasks` zostawić tylko zadania otwarte (`TODO`/`WAITING`); `current_plan.interfaces` przepuszczać przez `interface_view` i pomijać moduły obecne już w `repair_dossier.failed[*].planned_interface` (oraz pomijać interfejsy kodu, gdy `failed` to wyłącznie rozdziały); nie powtarzać `latest_errors` jako ostatniego wpisu `history`; dopisać w `task_planner.md` zakaz zlecania dostępu do `_atrybutów` w testach.
- **P2 (Symetria kontraktu dla `seed_coder` i odchudzenie napraw):** dołączać `specification[own]["interface"]` również dla własnego modułu kodera (gdy plik nie jest już stubem); przy `repair_focus` nie dublować pełnego pliku w `existing_content` i czyścić `previous_rejected_answer` przy podaniu `rejected_answer`.
- **P3 (Prawdziwy kontekst dla pisarzy tekstu):** w `_literature_slice` przekazywać zwięzłe rekordy `{key, title, authors, year, summary}` z `references.bib`/arXiv zamiast gołych kluczy (i usunąć zaszyty frazes z `scout_domain_conventions`); w `_document_context_slice` dodać `thesis_statement`, `baseline_comparison` i `metrics`; nie wysyłać `available_packages` do `seed_writer`/`background_researcher` ani `may_cite` do `background_researcher`.
- **P4 (Higiena planowania i ewolucji):** w `plan_stages._module_stage` ograniczyć `dependencies` do bezpośrednich `module.depends_on`; usunąć duplikat `academic_blueprint` w `plan_critic_guard` i przyciąć pojedynczy wpis `feedback`; przekazać krytykom `available_packages`, `experiment_time_limit_s` i zasadę prostych typów z §XXXV.2; w `evolution_architect` usunąć duplikat `validation_report`/`suggested_rule` i dołączyć aktualne reguły mutowanego agenta.
- **P5 (Domknięcie `test_prompt_consistency.py`):** po oczyszczeniu zbędnych pól objąć testem spójności `klucze payloadu ↔ prompt` wszystkie pozostałe agenty budujące, naprawcze i ewolucyjne.
- **P6 (Usunięcie bezsprzecznego martwego kodu i jawnych sprzeczności):** wdrożenie punktów z §XXXVIII.6 poniżej.

## §XXXVIII.6. Bezsprzeczny martwy kod i jawne sprzeczności (potwierdzone skanem AST i przeglądem kodu/promptów)

Poniższa lista obejmuje wyłącznie elementy bezdyskusyjne (pomija dwie otwarte decyzje architektoniczne: los nieużywanego `sota_researcher` oraz sens wywoływania trzech audytorów LLM w Gate 3, których werdykt jest nadpisywany):

1. **`document_chars.py` poza `BUILTIN_VERIFICATION_MODULES` w `adk/tools/verification/test_runner.py` (linie 16 i 295–313) + kasowanie `tools/` przy wznowieniu (`adk/benchmarks/runner.py`, linie 57–59):**
   - `BUILTIN_VERIFICATION_MODULES = {"__init__.py", "test_runner.py", "ref_compiler.py", "contract_check.py"}` nie wymienia dodanego w §XXXII `document_chars.py`. Przez to `run_isolated_tests` traktuje go jako wypromowany skrypt walidatora W4 (`promoted_scripts`) i przy każdej weryfikacji spawnuje osobny podproces `python document_chars.py <plik.py>` dla każdego pliku Pythona w zakresie.
   - Z kolei w `runner.py` bezwarunkowe `shutil.rmtree(sandbox_root / "tools")` przy `resume` niszczy każdy faktycznie wypromowany skrypt z `CREATE_TOOL`.
2. **Martwy plik `adk/benchmarks/print_summary.py` (207 linii) i martwa klasa `TaskItem` w `adk/core/models.py` (linie 23–45):**
   - `0` referencji w `adk/`, `main.py`, `scripts/`, `adk/mocks/` i `tests/`. `print_summary.py` operuje na nieistniejących już kluczach payloadów z połowy listopada (`"rules"`, `"agent_name"`, `"tasks"` w `plan_critic_guard`), a `TaskItem` nie zna połowy obecnych pól zadań (`repair_attempts`, `blamed`, `force_ready`, `requeued`, `harness_bug`).
3. **Martwe i niekompatybilne gałęzie `use_docker` w `adk/tools/verification/test_runner.py` (linie 178–206) i `adk/tools/evolution/sandbox_verifier.py` (linie 22–54):**
   - Nigdzie niewłączane (`use_docker=False` w każdym wywołaniu); gałąź w `test_runner.py` uruchamia `python -m unittest discover` zamiast `pytest`, ignoruje `scope`, pomija `ruff` i zwraca słownik bez wymaganych kluczy `lint_warnings` i `out_of_scope`.
4. **Sprzeczne z kontraktem kształty odpowiedzi z ery sprzed D4 w `adk/orchestration/write_gate.py` (linie 130, 318–356) i `adk/orchestration/common.py` (linie 16–53, 277–279):**
   - `csv_content` + `benchmark_file` (wraz ze sztucznym podbijaniem `os.utime(..., now + 1.0)` obchodzącym kontrakt świeżości `Φ_R`) oraz `plot_script` + `plot_file` (i wyjątek dla `seed_tester` piszącego wykresy w linii 130 `write_gate.py`) nie występują w żadnym obecnym prompcie ani nawet w `mocks/agents.py` (ostały się wyłącznie w starych testach jednostkowych) i łamią zasadę, że wyniki i wykresy powstają wyłącznie z uruchomienia kodu (`entrypoint` / `plots`).
   - `bibtex_entries` + `bib_file` (`_filter_bibtex`, `_merge_bibtex_entries`): wszystkie prompty badaczy zakazują dziś zwracania BibTeXa (bibliografię zapisuje `planning.py`), a tej ścieżki używa już tylko fallback w `mocks/agents.py` (linia 272).
5. **Prehistoryczne szablony promptów w generatorach Warstwy 4 (`adk/tools/evolution/agent_splitter.py` linie 80–85, `adk/tools/evolution/agent_creator.py` linie 58–67):**
   - `agent_splitter.py` wpisuje do generowanego sub-agenta zakazane `"test_file": "test_core.py"` oraz `"csv_content": ""`.
   - `agent_creator.py` generuje koderowi przykład z ciałem `pass` i miesza w jednym schemacie JSON edycję kodu (`ast_edits`) z pisaniem sekcji pracy (`section_title` / `section_content`).
6. **Fałszywy komunikat z ery doctestów w `adk/orchestration/agent_texts.py` (`test_contradicts_verified_module`, linie 176–181):**
   - Wciąż twierdzi: *„`{module}` already gives every result its specification examples require, so the failing assertion is suspect”*, podczas gdy od §XIX plan nie ma żadnych wykonywalnych przykładów, a `verified` po pierwszym zadaniu modułu oznacza jedynie poprawne parsowanie, import i obecność nazw ze stubu.
7. **Jawna sprzeczność ról w `adk/agents/planning/remediation_planner.md` (linia 18) i komentarza w `adk/orchestration/verification.py` (linie 318 i 358):**
   - `remediation_planner.md` linia 18 przypisuje `seed_tester` naprawę eksperymentu, wyników i wykresów (*„`seed_tester` fixes the tests or makes the experiment regenerate its results and figures”*), wprost wbrew `seed_tester.md` linia 4 (*„Code modules, the experiment, results files and figures belong to `seed_coder`”*) i własnej linii 25.
   - Komentarz w `verification.py` linia 318 mówi *„The approval of the defense is the red team's alone”*, po czym linia 358 nadpisuje `redteam_audit["gate_3_approved"] = not metric_errors`.
8. **Niepełne czyszczenie stanu między scenariuszami w `main.py` (`_reset_volatile_state`, linie 27–36):**
   - Kasuje tylko `hypergraph.json` i `academic_blueprint.json`, zostawiając w `adk/state/` pliki `plan_outline.json`, `implementation_audit.json` i `factual_audit.json` z poprzedniego scenariusza.
9. **Nieaktualne opisy kolejności `redesign` ↔ `task_planner` i poziomów modeli w `CODEBASE_MAP.md` (linie 7, 36) oraz `viewer/` (`nodes.ts` linia 41, `flowSteps.ts` linie 69, 82, 97, `flowAgents.ts` linie 15, 51, 71–83) + brak reguły „Plain types first” w `plan_outline.md`:**
   - Mapa i schemat `/flow` opisują, że `redesign` idzie przed pierwszym przeplanowaniem (od §XXX P4 `_redesign_due` wymusza najpierw rundę `task_planner`) oraz opisują wywołania jako `SML` bez wzmianki o domyślnym `HARNESS_FORCE_TIER=LRM` (§XXXIII).
   - Reguła prostych typów z §XXXV.2 trafiła do `plan_module.md` i (w §XXXIX.1) do trzech krytyków planu, ale nadal brakuje jej w `plan_outline.md` (gdzie autor zarysu wpisuje podpowiedzi sygnatur w `provides`).
   - *(Uwaga: zaszyty frazes reklamowy ADK w `literature_engine.py` został już usunięty w ramach §XXXIX.2 P3).*



---

# §XXXIX — 2026-11-27: wdrożenie §XXXVII i §XXXVIII (testy 449/449, ruff czysty; bez przebiegu na żywo)

## §XXXIX.1. §XXXVII — siedem błędów harnessu

- **XXXVII.1 (sabotaż przeprojektowania):** `implementation_audit` nie pokazuje starych `errors` na wierzchołkach `verified`; `settled_decisions` zamienia `change` na `keep`, gdy moduł nie jest w `failed`, a jego wpis w zarysie jest stary (cicha korekta, jak dla `keep`); `plan_outline.md`: status z wcześniejszej rundy to historia, nie domyślna wartość. Test `test_redesign.py` z „zmianą samą etykietą” zmieniony tak, by projektant realnie zmieniał wpis.
- **XXXVII.2 (ping-pong `experiment` ↔ `evaluator`):** `_traceback_culprit` obwinia wywołującego, gdy `X object is not callable` dotyczy parametru funkcji, w której pada błąd (sprawdzane przez `ast`); `_run_verification_step` traktuje moduł obecny w tracebacku nieudanego uruchomienia jak zadanie rządzące wynikami (koniec `PASS` przy `DATA_FAILED`); gdy metryki nie zgadzają się z planem, `results.csv` wraca z `verified` do `stale` (`_mark_results`).
- **XXXVII.3 (porwanie napraw):** błędy lintera w pliku zadania mają pierwszeństwo przed winnym z tracebacku uruchomienia; `_task_scope` nie wciąga testów w stanie `failed`.
- **XXXVII.4 (wojna promptów):** reguła „Plain Python is the plan's rule” w trzech krytykach; `evolution_architect` widzi aktualny prompt mutowanego agenta (`agent_prompt`) i nie dodaje reguły sprzecznej z nim.
- **XXXVII.5 (rozdziały):** `_document_context` pokazuje i rozdział docelowy, i rozdziały z nazwanymi wskaźnikami; `_carry_over` cofa do `stale` rozdziały cytujące przeprojektowany moduł; wskaźniki `
ef_ast`/`
ef_csv` nie przekraczają linii i `{`, niezamknięty znacznik jest zgłaszany.
- **XXXVII.6 (`task_planner`):** interfejsy z re-planu przechodzą przez `interface_view` (bez ciał); `task_planner.md` zakazuje zlecania testom dostępu do pól prywatnych.
- **XXXVII.7:** zawieszony test obwinia kod, który test wywołał (najbardziej zewnętrzną ramkę projektu), a nie przypadkową najświeższą; opis zadania z re-planu odczytuje świeże błędy wierzchołka przy starcie (`planned_description`, `_fresh_description`).

## §XXXIX.2. §XXXVIII — porządki w payloadach

- **P1:** `task_planner` dostaje tylko otwarte zadania, interfejsy modułów, które nie padły (bez ciał, a gdy padły same rozdziały: żadne), i każdy błąd raz (`history` bez ostatniego werdyktu).
- **P2:** `seed_coder` widzi własny zaplanowany interfejs, gdy plik nie jest już stubem; `previous_rejected_answer` nie leci razem z `rejected_answer`. Przy `repair_focus` kod naprawianych symboli jest w `existing_content` zastąpiony komentarzem (jest w całości w `task.repair_focus.symbols`), reszta pliku zostaje: `without_symbols` w `findings.py`.
- **P3:** pisarze dostają `references` (klucz, tytuł, autorzy, rok z `references.bib`) oraz `thesis_statement`, `baseline_comparison`, `metrics`; `available_packages` nie idzie do `seed_writer`/`background_researcher`, a `may_cite` do `background_researcher`; zaszyty frazes o „neuro-symbolic AST/CSV” zniknął z `literature_engine`.
- **P4:** `plan_module` i jego krytyk widzą tylko bezpośrednie `depends_on`; `plan_critic_guard` nie dostaje duplikatu `academic_blueprint`/`entrypoint`; wszyscy trzej krytycy dostają `available_packages` i `experiment_time_limit_s`; pojedyncza uwaga krytyka ≤ 1500 znaków; `evolution_architect` nie dostaje duplikatu `validation_report` ani `suggested_rule` z numerem zadania, ani rejestru dla wzorca krytyka.
- **P5:** nowy `tests/agents/test_builder_prompt_consistency.py` (cztery agenty budujące) i test architekta; promptów dopisano sekcje `INPUTS`. Objęty także `remediation_planner` (sekcja `INPUTS` i test); w `plan_outline.md` `domain_context` i `agent_registry` opisane jako tylko z pierwszego planowania.

## §XXXIX.3. Do sprawdzenia w następnym przebiegu

Czy Redesign nie rusza zweryfikowanych modułów (`REDESIGN_GUIDELINES` bez `change` na `verified`), czy `evaluator.py`/`experiment.py` nie wpadają w cykl, czy rozmiar payloadu `task_planner` spadł z ~89k, i czy krytycy przestali blokować pod Gymnasium. Punkty XXXVII.2.2–2.3 mają tylko testy jednostkowe pomocników, bez testu scenariusza end-to-end.

## §XXXIX.4. §XXXVIII.6 (P6) — martwy kod i jawne sprzeczności

Każdy punkt sprawdzony w kodzie przed zmianą; testy 451/451, ruff, lint i testy viewera czyste.

1. `document_chars.py` dopisany do `BUILTIN_VERIFICATION_MODULES` (koniec podprocesu na każdy plik); `runner.py` kopiuje `tools/` na istniejący folder (`dirs_exist_ok`), więc nie kasuje wypromowanych walidatorów przy wznowieniu.
2. Usunięte `adk/benchmarks/print_summary.py` i klasa `TaskItem` (0 odwołań).
3. Usunięty parametr `use_docker` (i `docker_image`) z `run_isolated_tests` i `evaluate_and_promote_validator` wraz z gałęziami Dockera; wywołania i testy poprawione.
4. `write_gate`: koniec ze starymi kształtami `csv_content`/`benchmark_file` (razem z `os.utime`), `plot_script`/`plot_file` (i wyjątkiem dla testera) oraz `bibtex_entries`/`bib_file`; usunięte `_filter_bibtex`, `_merge_bibtex_entries`, `_verified_citation_keys`, wpisy w `OUTPUT_SCHEMA` i `_METADATA_KEYS`, klucze w mocku badacza oraz trzy testy tych ścieżek. Zostaje `test_code` z regułą pomijania cudzego, istniejącego pliku testowego.
5. `agent_splitter`: bez `test_core.py` i `csv_content`; `agent_creator`: schemat tylko edycji kodu (`ast_edits`), bez ciała `pass` i bez sekcji pracy.
6. `test_contradicts_verified_module` nie twierdzi już, że `verified` oznacza spełnione przykłady specyfikacji.
7. `remediation_planner.md`: tester naprawia tylko testy, eksperyment, wyniki i wykresy należą do `seed_coder`; komentarz w `verification.py` opisuje, że zgodę na obronę liczy harness.
8. `main.py`: `_reset_volatile_state` usuwa także `plan_outline.json`, `implementation_audit.json` i `factual_audit.json`.
9. `CODEBASE_MAP.md` i opisy `/flow` w viewerze: najpierw jedna runda `task_planner`, przeprojektowanie dopiero potem (`_redesign_due`), oraz informacja o `HARNESS_FORCE_TIER=LRM`; reguła prostych typów dopisana do `plan_outline.md`. Topologia schematu `/flow` była poprawna (tylko opisy i komentarz).

---

# §XL — 2026-11-28: benchmarki 27.11 (01, 02, 03; tylko LRM `qwen3.6:35b`) — fałszywy sukces 03 bez `results.csv` (wdrożone)

## §XL.1. Wyniki przebiegu

| zadanie | status | czas | stan faktyczny |
|---|---|---|---|
| 01 tictactoe | `COMPLETED_WITH_GAPS` (`PRZEPLANOWANIE BEZ POSTEPU`) | 152 min | uczciwa porażka: `environment.py`, `experiment.py` i `thesis.md#ch2` `failed`, 31× `DATA_FAILED`, brak PDF; 5 przeplanowań, 2 przeprojektowania; czas LLM po ok. 30% na planowanie, budowę i naprawy |
| 02 anomaly | `COMPLETED` | 62 min | prawdziwy sukces: 15/15 wierzchołków `verified`, `results.csv` z 4 wierszami (2 metody × 2 metryki, `n_runs` 10), PDF |
| 03 pathfinding | `COMPLETED` | 13 min | **fałszywy sukces** (§XL.2) |

## §XL.2. Udane uruchomienie bez `results.csv` przechodziło jako wyprodukowane dane

`code/experiment.py:run_experiment` w 03 kończy się na przypisaniu zmiennych z `config` — niczego nie liczy i nie zapisuje. Mimo to wierzchołek przeszedł na `verified`, harness zalogował dwa razy `DATA_PRODUCED`, wierzchołek `results.csv` dostał `verified` bez pliku na dysku, Gate 3 przepuścił obronę, a rozdział wyników opisuje „monotoniczny spadek liczby rozpatrywanych węzłów”, którego nikt nie zmierzył.

Przyczyna: trzy warstwy traktowały brak pliku jako „eksperyment jeszcze nie ruszył”, a nie „eksperyment nic nie dał”:
- `building._results_format_problem` → `""` dla brakującego pliku („brak zgłosi sam eksperyment” — ale runner nie sprawdzał istnienia, tylko kod wyjścia);
- `common._declared_vs_measured_metrics` → `[]`, gdy nie ma żadnego wiersza;
- więc ani bramka metryk przy zadaniu entrypointu (`verification.py`), ani Gate 3 nie miały czego zablokować.

**Wdrożone:** `building._refresh_experiment_after_code` — uruchomienie zakończone sukcesem (nie `skipped`), po którym w katalogu workspace nie ma `results.csv`, jest porażką z `agent_texts.EXPERIMENT_NO_RESULTS` (runner usuwa stary plik przed startem, więc brak po starcie = nic nie zapisano). Dalej działa zwykła ścieżka `DATA_FAILED`: zadanie entrypointu idzie do naprawy. Tekst `EXPERIMENT_NO_RESULTS` mówi koderowi, co ma zrobić (policzyć zadeklarowane metryki i zapisać je do `results.csv` w katalogu workspace). Pozostałe dwie warstwy bez zmian: po tej poprawce brak pliku przy działającym entrypoincie już do nich nie dochodzi. Test: `tests/verification/test_running_tests_and_the_experiment.py::test_an_experiment_that_exits_cleanly_without_results_csv_failed` (prawdziwe uruchomienie pustego `run_experiment`; bez poprawki pada). Fikstura `tests/e2e/test_story_a_run_with_repairs.py` utrwalała ten sam błąd (zaimplementowany `run_experiment` zwracał listę bez zapisu `results.csv`, a test oczekiwał `COMPLETED`); teraz zapisuje wiersz w formacie kontraktu.

## §XL.3. Poprawki z analizy 01 z 27.11 (były w kopii roboczej bez wpisu)

- `DATA_FAILED` loguje koniec tracebacku (`[-600:]`), nie początek: pierwsze 400 znaków to była tylko ścieżka runnera (31 zdarzeń w 01, żadne czytelne).
- `failure_attribution._pytest_culprits`: ramki spoza projektu (ścieżka bezwzględna, `site-packages`) nie są winnym — `R3_2` było obciążone `Lib/unittest/mock.py` i naprawa szła donikąd.
- `failure_attribution._neighbour_behind_plan` (wołane w `verification.py`): naruszenie kontraktu importu „X imports N from M, which that module does not define”, gdy plan (σ worka `I:M`) obiecuje `N` modułowi `M`, obciąża `M` (sąsiad jest za planem), nie importera — `experiment.py` dostał 3 naprawy, a brakowało `compute_baseline_stats` w `evaluator.py`.
- Testy: `tests/verification/test_culprit_attribution.py` (dwa nowe).

## §XL.4. Do sprawdzenia w następnym przebiegu

Powtórka 01 i 03: czy 03 dostaje naprawę entrypointu zamiast fałszywego `COMPLETED`, czy 01 z poprawkami atrybucji (§XL.3) dochodzi do `verified` `experiment.py`. Na dziś jedynie 02 przechodzi naprawdę; przepływ nie jest potwierdzony jako domknięty.

## §XL.5. Porządek w `adk/orchestration/` (decyzja użytkownika, 2026-11-28)

36 płaskich plików → 6 podfolderów jak w `adk/agents/` i `adk/tools/` (`planning`, `building`, `verification`, `evolution`) plus `recovery` i `run`; prefiks `plan_` zniknął, bo mówi go folder. Wspólne zostają `agent_texts.py` i `common.py`. Przeniesione przez `git mv` (historia plików zachowana), importy przepisane skryptem, a w komentarzach i docstringach zmienione tylko jednoznaczne odwołania. Treść modułów bez zmian poza usunięciem martwego kodu: `planning/existing_code._entrypoint` i `core/models.TaskStatus` (skan AST: 0 odwołań; funkcji używanych tylko przez testy nie ma). Wpisy audytu sprzed tej daty używają starych nazw:

| stara nazwa | nowa ścieżka |
|---|---|
| `planning.py` | `planning/phase.py` |
| `plan_stages`, `plan_outline`, `plan_sketch`, `plan_spec`, `plan_tasks`, `plan_interfaces`, `plan_change` | `planning/stages`, `outline`, `sketch`, `spec`, `tasks`, `interfaces`, `change` |
| `plan_existing` | `planning/existing_code` |
| `agent_task_templates` | `planning/task_templates` |
| `building.py`, `context`, `interface_view`, `import_hints`, `write_gate`, `spec_gate` | `building/builder.py`, `building/context` itd. |
| `verification.py` | `verification/step.py` |
| `failure_attribution` | `verification/attribution` |
| `failure_kinds`, `findings`, `factual_audit` | `verification/…` (te same nazwy) |
| `evolution`, `plan_evolution` | `evolution/evolution`, `evolution/critic_evolution` |
| `repair`, `redesign`, `redesign_rules`, `implementation_audit` | `recovery/…` (te same nazwy) |
| `fragment_replan` | `recovery/replan` |
| `recovery.py` | `recovery/generations.py` |
| `schedule`, `routing`, `gates`, `resume`, `snapshots` | `run/…` (te same nazwy) |

Ponad limit 400 linii nadal: `verification/step.py` (453), `recovery/repair.py` (423), `agent_texts.py` (501, celowo jedno źródło tekstów) — bez podziału w tej zmianie.

---

# §XLI — 2026-11-28: jakość tekstu pracy — diagnoza i decyzje (plan A–E, w realizacji)

## §XLI.1. Diagnoza (przebieg 02 z 27.11, najlepszy z trzech)

Praca magisterska ma 2797 słów, 0 tabel, 0 diagramów; rozdział powstaje jednym wywołaniem (330–690 słów). Przyczyny są w danych, nie tylko w prompcie:
- **Pisarz nie widzi wyników**, tylko nazwy wskaźników (`results.csv:random_subspace+auc_roc:value`). Praca twierdzi „istotnie wyższe AUC i mniejszy rozrzut RSE”, a dane to 0,837±0,101 wobec 0,816±0,082 (różnica w granicach odchylenia, rozrzut RSE większy); prawdziwa obserwacja (F1 0,72 wobec 0,02) nieomówiona. Wykresy opisane z wyobraźni (z samej nazwy pliku).
- **Wskaźniki chronią liczby, nie twierdzenia:** nowe wyniki (`DATA_STALE` → ponowne uruchomienie) nie otwierają rozdziałów, które je interpretują.
- **Literatura to dekoracja:** `plan_outline` dostaje w `domain_context` tylko typ pracy i szablon (zero artykułów), więc metoda bazowa jest wymyślana; `literature_engine` liczy karty z abstraktów arXiv (metoda, dane, raportowany wynik, ograniczenie) i je wyrzuca — `references.bib`, pisarz i badacze mają tylko tytuł, autorów, rok. Wyszukiwanie słowami kluczowymi daje luźno powiązane prace (02: anomalie w grafach, trajektoriach).
- **Kod zamiast koncepcji:** pisarz dostaje nazwy symboli (`experiment.py:WINDOW_SIZE`), nie docstringi, testy ani biblioteki (te zabrał §XXXIX P3), więc opisuje nazwy („w pliku env.py”). Prompt każe każdą wartość parametru pisać wskaźnikiem i cytować klasy wskaźnikami. `\ref_ast` do stałej renderuje wartość, więc nadaje się do opisu koncepcji („okno 50 próbek”).
- **Skład PDF (bez LLM):** `\chapter{Rozdział 1: Wstęp}` dubluje numer klasy, `\subsection{1.1 …}` bez `\section` i z ręcznym numerem; streszczenie = skopiowana teza, streszczenie angielskie po polsku, ogólne słowa kluczowe, skrócony tytuł ucięty w pół słowa; `[klucz]` jako tekst zamiast `\cite`; wartości `0.8367806122448979` czcionką kodu. Puste strony: klasa `twoside,openright` (zostaje, decyzja niżej).

## §XLI.2. Decyzje użytkownika

- Pisarz pisze **tylko wskaźniki**, nigdy wartości (zmienią się po przeprojektowaniu); **widzi** wartości do odczytu, a liczba z wyników wpisana dosłownie jest odrzucana kodem.
- Na końcu **recenzent** czyta skompilowaną pracę z wartościami i wraca do pisarza z uwagami (pętla, limit rund).
- **Metoda bazowa z literatury:** planista widzi karty artykułów przed planowaniem; eksperyment odtwarza metodę z cytowanej pracy na naszych danych.
- **Tabela wyników** (każda para metoda × metryka) **blokuje** rozdział; diagram metody i tabela porównawcza literatury tylko w prompcie.
- **Nazwy plików, klas i stałych** w tekście: zakaz tylko w prompcie (bez blokady kodem).
- **`openright` zostaje** (druk dwustronny).
- Praca opisuje koncepcję, algorytm, strategię testów (warunki brzegowe) i użyte narzędzia, z odniesieniami do literatury z liczbami („w 2015 X uzyskał 30% [cite]; proponowana metoda — 24% na tych samych danych”).

## §XLI.3. Plan (kolejność)

- **D. Skład PDF bez LLM:** nagłówki rozdziałów i podrozdziałów, streszczenia i słowa kluczowe, formatowanie liczb ze wskaźników, `[klucz]` → `\cite`.
- **A. Literatura:** A1 karty artykułów zapisane i podane pisarzowi i badaczom; A2 planista widzi karty, `baseline_comparison` nazywa odtwarzaną metodę z kluczem cytowania; A3 liczba przy `\cite{k}` musi występować w abstrakcie `k`.
- **B. Koncepcja zamiast kodu:** pisarz dostaje docstringi interfejsów, nazwy i docstringi testów, użyte biblioteki oraz wartości wyników do odczytu; prompt przepisany (struktura według roli rozdziału, tabela wyników, diagram TikZ, bez Mermaid, bez nazw kodu, bez powtórzeń wyników); tabela wyników sprawdzana kodem; dosłowna wartość wyniku odrzucana.
- **C. Recenzent końcowy:** po zielonej kolejce i zbudowanym PDF czyta skompilowaną pracę, uwagi z `where` (rozdział/podrozdział), problemem i poprawką → zadania naprawy tylko tych sekcji; 2 rundy, potem praca idzie dalej; każda zmiana wyników = nowa recenzja.
- **E. Podrozdziały** (zarys rozdziału, zadanie na podrozdział) — jeśli po A–C praca dalej za krótka.

## §XLI.4. D wdrożone (2026-11-28, testy 456/456, ruff czysty; PDF pracy 02 złożony ponownie i skompilowany)

- `template_manager`: `_chapter_title` (bez „Rozdział N:” — numer daje klasa), `_body_headings` (`###` → `\section` pod rozdziałem, `####` → `\subsection`; w IEEE poziom niżej; bez ręcznych numerów), `_bracket_citations` (`[klucz]` z bibliografii → `\cite`), wskaźnik w backtickach traci czcionkę kodu, `_results_table` (metody × metryki, „średnia ± odchylenie” zaokrąglone, podpis po polsku/angielsku, `tab:results`) zamiast surowego CSV, `_figure_block` z `fig:<stem>`, `_bibliography` tylko przy `\cite` (zamiast `\nocite{*}`, który wypisywał wszystkie 40 znalezionych prac; bez cytowań BibTeX się wywraca), `_short_title` na granicy słowa.
- `ref_compiler`: `format_number` (3 miejsca po przecinku, liczby całkowite całe) dla `\ref_csv`; `\ref_fig` w `.tex` → `\ref{fig:<stem>}` (numer rysunku zamiast ścieżki).
- **Tytuł artykułu (03):** `thesis_publisher._sanitize_unresolved_latex_tags` usuwał każde `\maketitle` po `\begin{document}`, także szablonowe; w IEEE praca nie miała tytułu (w PŁ strona tytułowa nie używa `\maketitle`, więc 01/02 tego nie odczuły). Teraz usuwane tylko wewnątrz rozdziałów.
- **Tabela wyników:** zamiast blokować pisarza (tabela wskaźników mogła krążyć w naprawach), tabelę zawsze składa harness z `results.csv`; pisarz ma się do niej odwoływać (etap B). Warunek „praca ma tabelę wyników” jest spełniony zawsze.
- Zostaje do B: podpisy rysunków (dziś z nazwy pliku), streszczenie i słowa kluczowe (dziś: teza, ta sama po polsku i „angielsku”, ogólne słowa z szablonu, w IEEE „automated thesis synthesis”).
- Testy: `test_the_typeset_thesis_reads_like_a_thesis`, `test_the_paper_keeps_its_title_and_loses_only_a_pasted_one`; dwa testy szablonów dostosowane (tytuł rozdziału bez prefiksu, brak bibliografii bez cytowań).

## §XLI.5. Plan zaakceptowany po uwagach użytkownika (2026-11-28) — zastępuje §XLI.3 w punktach B, A, C

- **Ewolucja (odblokowana):** dziś `agent_splitter` daje dzieciom sztywny szablon ze schematem testera (`test_file`, `test_code`) i gubi prompt rodzica (przenosi tylko wyuczone reguły), `agent_creator` tworzy tylko agentów `ast_edits`, a `routing._resolve_active_agent` po podziale wybiera pierwsze aktywne dziecko. W historii ewolucji przebiegów 27.11: 30× `AGENT_MUTATED`, 0× podział, 0× nowy agent. Zmiana: dziecko dziedziczy pełny prompt i schemat rodzica + sekcję zakresu, w rejestrze `roles`; nowy agent dostaje schemat swojej domeny; zadanie trafia do agenta, którego `roles` obejmuje rolę zadania. **Start z jednym pisarzem**, podział przez ewolucję na wzorcu.
- **B1 — rola rozdziału:** szkic deklaruje `role` rozdziału (`introduction`, `literature`, `method`, `experiments`, `conclusions`), sprawdzane kodem. Payload pisarza według roli: wyniki i `comparisons` (różnica metod, czy w granicach odchylenia — policzone kodem) dla eksperymentu i wniosków; docstringi interfejsów, testy (warunki brzegowe) i biblioteki dla metody; karty artykułów dla literatury (pozostałe — cytowane); rysunki z docstringiem funkcji rysującej. Rozmiar promptu porównany z dzisiejszymi 25–31 tys. znaków.
- **B2 — zero magicznych liczb (zastępuje „blokadę liczb niecałkowitych”):** w kodzie projektu (poza testami) każda liczba to nazwana stała modułu, także w wartościach domyślnych; dozwolone `0`, `1`, `-1` i wykładniki `** 2`, `** 0.5`; sprawdzane kodem na interfejsach planu (`code_violations`) i przy weryfikacji implementacji; wymóg w promptach `plan_module`, `seed_coder` i krytyków. W pracy każda liczba równa wartości stałej projektu lub komórki `results.csv` (także całkowita) musi być wskaźnikiem; wyjątki: numery rozdziałów/rysunków/tabel, lata, liczby z literatury.
- **B3/A3 — liczby z literatury tylko przez wskaźnik:** kod wyciąga z abstraktów zdania z liczbami jako ponumerowane twierdzenia karty; `\ref_lit{klucz:n}` renderuje liczbę twierdzenia i `\cite{klucz}`; każda inna liczba w zdaniu z `\cite` blokowana.
- **B3 — rysunki:** `![Podpis](figures/x.png)` w tekście → rysunek z podpisem i numerem w tym miejscu (zamiast doklejania na koniec rozdziału z podpisem z nazwy pliku).
- **C — recenzent bez limitu uwag:** typy uwag `edit_section` (pisarz), `missing_literature` (wyszukiwanie), `new_experiment`/`change_method` (przeplanowanie / przeprojektowanie z uwagą jako wejściem); koniec, gdy recenzent akceptuje albo runda nic nie poprawiła (te same uwagi), bezpiecznik 5 rund.
- Kolejność: ewolucja → B2 → B1 + B3 + B4 (streszczenie) → A → C → przebieg na żywo 02 i 03.

## §XLI.6. Ewolucja: podział i tworzenie agentów odblokowane (2026-11-28, testy 458/458, ruff czysty)

- `tools/evolution/agent_splitter.split_agent`: dziecko = pełny prompt rodzica (reguły, schemat odpowiedzi) + sekcja `## SCOPE AFTER SPLIT` przed wyuczonymi regułami (zakres, role, rodzeństwo); `roles` w rejestrze; dwoje lub więcej dzieci; minimalny prompt bez schematu tylko przy braku pliku rodzica.
- `tools/evolution/agent_creator.create_specialized_agent(base_agent=, roles=)`: specjalista z działającego agenta (jego prompt i domena + sekcja `## SPECIALIZATION`), w rejestrze `base_agent`, `roles`; bez `base_agent` jak dawniej.
- `run/routing`: `_task_role` (rola rozdziału z planu, inaczej rodzaj wierzchołka: `module`, `experiment`, `test`, `research`); `_active_successor` — aktywny agent albo jego specjalista z pasującą rolą, po podziale potomek (rekurencyjnie) obejmujący rolę; `_resolve_active_agent(role=)` używane przy wykonaniu zadania (`builder`), zadaniach naprawy (`repair`) i przeplanowania (`replan`); `_reassign_tasks_after_split` najpierw po roli, słowa opisu tylko bez ról.
- `evolution/evolution.py`: `SPLIT_AGENT` przyjmuje `sub_specializations` jako nazwy albo `{name, roles}` (do `MAX_SPLIT_CHILDREN` = 5), `CREATE_AGENT` przekazuje `base_agent` i `roles`; wzorzec dla architekta (`repair.py`) ma `roles` (zadanie → rola).
- `evolution_architect.md`: role w `pattern`, kiedy dzielić (porażki skupione na części ról / wzorzec miesza wymagania ról) i kiedy tworzyć z `base_agent`, schematy obu decyzji. Start: jeden pisarz.
- Testy: `test_a_split_writer_keeps_its_prompt_and_each_child_takes_its_roles`, `test_a_specialist_made_from_the_writer_answers_like_a_writer_and_takes_its_role`. Role rozdziałów wchodzą w B1 (do tego czasu rozdział nie ma roli, routing zachowuje się jak przed zmianą).

## §XLI.7. B2 w kodzie: zero magicznych liczb (2026-11-28, testy 461/461, ruff czysty)

- `hypergraph/oracles.magic_numbers` / `magic_number_nodes`: zgłasza każdą liczbę, która nie jest nazwaną stałą; dozwolone `0`, `1` (więc i `-1` = `-` od `1`), wykładniki `** 2`, `** 0.5`, wartości logiczne oraz cała wartość przypisana nazwie `UPPER_CASE` na poziomie modułu lub klasy (także listy, krotki). Wartość domyślna parametru to też magiczna liczba.
- Egzekwowane kodem w dwóch miejscach: `static_defects` (bramka zapisu kodu, nie testów → `MAGIC_NUMBER`, odpowiedź odrzucona i ponowiona z komunikatem `magic_number_detail`: gdzie, co zrobić, dlaczego) oraz `validate.code_violations` (interfejs planu z liczbą w sygnaturze nie przechodzi). `MAGIC_NUMBER` w `failure_kinds._SPEC_FINDING` (egzekwuje harness → nie karmi ewolucji).
- Prompty: `seed_coder.md` (Zero Magic Numbers, także wartości domyślne; testy zwolnione), `plan_module.md` (sygnatura bez liczb, wartość domyślna = stała interfejsu).
- Mocki: wzorcowe moduły symulowanych agentów (rdzeń i wykresy czterech zadań, 210 liczb) przechodzą przez `mocks/named_numbers.with_named_numbers` (liczba → stała `N_<wartość>` po importach, układ reszty zachowany; kolumny AST liczone w bajtach UTF-8; deduplikacja po `repr`, bo `100 == 100.0`). Fikstury testów pisane przez bramkę: `BOARD_SIZE`, `PLAYERS`.
- Testy: `test_every_number_in_project_code_has_a_name`, `test_a_module_with_magic_numbers_is_refused_and_a_test_is_not`, `test_a_planned_signature_with_a_literal_default_breaks_the_plan`.
- Zostaje do B1/B3: w pracy każda liczba równa wartości stałej projektu lub komórki wyników musi być wskaźnikiem.

## §XLI.8. B1, B3, B4 i druga połowa B2: pisarz, liczby w tekście, rysunki, tabele, streszczenie (2026-11-28, testy 468/468, ruff czysty)

- **Rola rozdziału (B1):** `hypergraph/build.CHAPTER_ROLES` (`introduction`, `literature`, `method`, `experiments`, `conclusions`); `outline_violations` wymaga roli każdego rozdziału (`agent_texts.outline_chapter_role`); `uses_results` wynika z roli (`experiments`, `conclusions`), słowa tytułu (`RESULTS_WORDS`) tylko dla planu bez ról; rola w specyfikacji krawędzi N (czyta ją `routing._task_role`). `plan_outline.md`: pole `role` i opis ról; tytuły bez „Rozdział N:”. Mock planisty nadaje role według pozycji (`mocks/agents._chapter_role`).
- **Materiał pisarza według roli (B1):** nowy `building/writer_context.py` — `method`: `method_concepts` (interfejsy bez ciał, ≤ 9000 zn.), `test_cases` (nazwa + docstring testu, ≤ 5000 zn.), `libraries` (zewnętrzne importy kodu), `constants` (wskaźnik + bieżąca wartość); `experiments`: `results` (wiersze z wartościami do odczytu + `comparisons` policzone kodem: wyższa metoda, różnica, `within_spread`), `figures` (pliki + źródło funkcji rysującej, ≤ 4000 zn.), `constants`; `conclusions`: `results`, `figures`; `introduction`/`literature`: nic nowego. Pomiar na danych 02: metoda +12,5 tys. zn., eksperymenty +5 tys., wnioski +4 tys. (dziś 25–31 tys.). Na 02 kod liczy: AUC różnica 0,021 w granicach odchylenia, F1 różnica 0,694 poza nimi — dokładnie to, co praca 02 opisała odwrotnie.
- **Liczby w tekście (B2):** `tools/verification/literal_numbers.py` — `project_values` (skalarne stałe kodu poza testami + `value`/`std_dev`/`n_runs` wyników, wartość → wszystkie wskaźniki o tej wartości), `typed_project_numbers` (zgodność w precyzji wpisanej liczby, także `%` i przecinek; liczba całkowita tylko z równą całkowitą; pominięte: numery rozdziałów/rysunków/tabel/wzorów, lata, znaczniki list, nagłówki, rysunki TikZ, opcje `[...]`, zdania z `\cite`/`\ref_lit`). `verification/thesis_checks.typed_number_findings` dla rozdziału zadania (na bramce końcowej dla całej pracy) → `TYPED_PROJECT_NUMBER` z wskaźnikiem do wpisania. Na pracy 02: jedno trafienie („domyślnie 3”), zero fałszywych.
- **Rysunki i tabele (B3):** `tools/building/thesis_layout.py` (wydzielony z `template_manager`, który spadł z 534 do ~460 linii) — `![podpis](figures/x.png)` → rysunek z podpisem pisarza i `fig:<stem>` w tym miejscu (`_inline_figures`), na koniec rozdziału wyników tylko niewstawione; obraz nieistniejącego pliku to błąd wskaźnika (`ref_compiler`); tabele Markdown → booktabs z kolumnami `p{}` i podpisem/etykietą z linii `Tabela: … {#tab:nazwa}` (`_markdown_tables`; bez tego tabela porównawcza drukowałaby się jako kreski).
- **Streszczenie (B4):** pisarz rozdziału o roli `conclusions` zwraca `abstract` (`pl`, `en`, `keywords_pl`, `keywords_en`) → `write_gate` zapisuje `abstract.json` → `thesis_layout._abstract_parts` w obu szablonach (bez pliku: teza i neutralne słowa, bez „neuro-symbolic” i „automated thesis synthesis”); `thesis_checks.abstract_findings` → `ABSTRACT_MISSING` dla zadania wniosków. `done_when_document(has_results, role)` wymienia wszystkie te kontrole.
- **Prompt `seed_writer.md` od nowa:** praca opisuje koncepcję, nie pliki (zakaz nazw plików/klas/funkcji/stałych), zawartość każdej roli rozdziału, liczby wyłącznie wskaźnikami (wartości tylko do zrozumienia), interpretacja według `comparisons`, Tabela~\ref{tab:results} od harnessu, rysunki `![…]`, diagramy TikZ w `figure` z `\label{fig:…}` (bez Mermaid), tabele Markdown z podpisem, styl, streszczenie; liczb z literatury nie cytuje (do etapu A).
- Mock pisarza zwraca streszczenie przy wnioskach. Testy: nowy `tests/documents/test_thesis_writing_material.py` (7 testów); w trakcie złapany błąd podziału zdań na kropce dziesiętnej.

## §XLI.9. A: literatura jako fundament (2026-11-28, testy 472/472, ruff czysty)

- **Karty (A1):** `literature_engine.extract_paper_card_from_abstract` trzyma `abstract` (≤ 1500 zn.) i `claims` (`paper_claims`: każda liczba abstraktu z jednostką, `id`, zdanie; lata pominięte); usunięte zmyślone zapasowe zdania (`reported_metrics` „Demonstrates competitive empirical performance…”, `dataset` „Standard empirical benchmark datasets…”) — bez zdania w abstrakcie pole jest puste. `research_recon` zwraca `papers` (pełne karty; twierdzenia liczone też dla kart katalogów bez abstraktu); `phase.py` zapisuje je do `literature.json` obok `references.bib` (poza blueprintem).
- **Metoda bazowa z literatury (A2):** wyszukiwanie działało już przed planem (`initial_recon`), ale planista dostawał tylko typ pracy i szablon; teraz `plan_payload["literature"]` = `planner_view` (klucz, tytuł, rok, metoda, wynik; ≤ 200 zn. na pole). `academic_blueprint.baseline_source` = klucz pracy, której metodę odtwarza moduł bazowy, albo `none: <powód>`; `outline_violations(..., literature_keys)` → `outline_baseline_source`. Krytyk szkicu dostaje literaturę i sprawdza, że moduł bazowy naprawdę odtwarza metodę tej pracy (pusty szyld = blokada; wątpliwe `none:` = ostrzeżenie). Krytyk modułu nie dostaje literatury.
- **Liczby z literatury (A3):** `\ref_lit{klucz:id}` w `ref_compiler` → liczba z twierdzenia + `~\cite{klucz}` (w `.md`: `[klucz]`); nieznane twierdzenie = błąd wskaźnika z listą dostępnych. `literal_numbers.literature_numbers_without_pointer` + `thesis_checks` → `LITERATURE_NUMBER` dla każdej innej liczby w zdaniu z `\cite`. `\ref_lit` chroniony przy escapowaniu, liczony jako cytowanie przez `_bibliography`, oczyszczany w `_sanitize_unresolved_latex_tags`.
- **Pisarz:** `writer_context.papers_view` — `literature`/`introduction`: karty (pola ≤ 240 zn., ≤ 6 twierdzeń), `method`: karta pracy z `baseline_source`, `experiments`/`conclusions`: twierdzenia z liczbami (do zestawienia z naszymi wynikami z zastrzeżeniem różnic ustawień). Prompt `seed_writer.md`: `papers`, `\ref_lit`, porównanie z literaturą; `plan_outline.md`: `literature`, `baseline_source`; `outline_critic_guard.md`: punkt o metodzie bazowej.
- Mock planisty wskazuje pierwszą znalezioną pracę. Testy: 4 nowe w `test_thesis_writing_material.py`; trzy fikstury planów z `baseline_source: none: …`.

## §XLI.10. C: recenzent końcowy (2026-11-28, testy 475/475, ruff czysty, viewer 42/42 + eslint)

- `orchestration/verification/thesis_review.py` (`ThesisReviewMixin`), wywołanie w `orchestrator.run` po zaliczonym Gate 3 i zbudowanym PDF, przed bramką 3. Agent `agents/verification/thesis_reviewer.md` (LRM): czyta skompilowaną pracę z rozwiniętymi wskaźnikami, `results.csv`, rysunki, rozdziały z rolami, liczbę słów na rozdział, tezę, metodę bazową i jej źródło, literaturę (`planner_view`), moduły. Sprawdza: tezę wobec wyników, czy eksperyment rozstrzyga tezę (druga metoda bazowa, ablacja, powtórzenia), literaturę i porównanie z nią, „pracę, nie przegląd kodu”, zadanie każdego rozdziału, język. Uwagi bez limitu, każda z `where`, `problem`, `fix` (bez nich odrzucana, `review_findings`).
- Ścieżki: `edit_section`, `missing_literature` → jedno zadanie pisarza na rozdział (`V<runda>_<i>`, `review_section_task`), wyłączone z `VERTEX_BUDGET` (nowe zlecenie, nie naprawa); `new_experiment`, `change_method` → wskazany moduł (albo entrypoint) `failed` z `FINAL_REVIEW [...]` w historii (`_remember_verdict` + `_mark_failed`) → zwykłe przeplanowanie i obrona od nowa. Koniec: akceptacja, ta sama lista uwag co w poprzedniej rundzie (`THESIS_REVIEW_NO_PROGRESS`), albo `MAX_REVIEW_ROUNDS` = 5 (`THESIS_ACCEPTED_OVER_REVIEW`). Zdarzenia: `THESIS_REVIEWED`, `THESIS_SENT_BACK`.
- **Nie zrobione (świadomie):** `missing_literature` kieruje do pisarza rozdziału, nie uruchamia nowego wyszukiwania (pisarz ma tylko karty z rekonesansu); nowe wyniki nie cofają rozdziałów do `stale` kodem — ich twierdzenia sprawdza następna recenzja (czyta wartości po zmianie).
- Mock recenzenta akceptuje; z wadą `reviewer_sends_back` raz odsyła ostatni rozdział. Viewer `/flow`: węzły `thesis_reviewer`, `d_review`, `j_review` z opisami. Testy: `tests/e2e/test_story_the_thesis_is_reviewed.py` (pętla end-to-end, ścieżka metody, filtr uwag); historia czystego przebiegu kończy się teraz na `VERDICT`, `THESIS_REVIEWED`.
- **Zostaje:** przebieg na żywo 02 i 03 (LRM), żeby sprawdzić długość pracy, tabele, rysunki z podpisami, brak nazw kodu, cytowania z liczbami, zgodność wniosków z wynikami, streszczenie i działanie recenzenta; potem decyzja o E (podrozdziały).

## §XLI.11. Przegląd słabych punktów §XLI (2026-11-28, sprawdzone kodem; testy 478/478)

Kompilacja PDF z tabelą Markdown, diagramem TikZ i rysunkiem w tekście przechodzi (tectonic, bez niezdefiniowanych odwołań); wyglądu stron nie obejrzano (brak narzędzia do renderowania).

**Naprawione (z testami):**
- **Edycja kodu zastanego blokowana za cudze liczby:** baseline zadania 03 ma `2.0`; częściowa edycja byłaby odrzucana za liczbę, której koder nie napisał. `oracles._new_magic` — blokowane są tylko liczby, których przed zapisem w pliku nie było (`static_defects(previous=…)`, poprzednia treść z `originals` bramki zapisu).
- **Komunikat o magicznych liczbach ucinany na 8 pozycjach:** moduł wykresów ma ich dziesiątki, każda strona listy kosztowałaby ponowienie; `MAGIC_LISTED` = 40.
- **Szum w twierdzeniach literatury:** `ResNet-50`, `GPT-4`, `COVID-19`, „Section 4” stawały się „wynikami” (50, 4, 19, 4) do cytowania przez `\ref_lit`; wyłączone liczby doklejone myślnikiem/literą i miejsca w pracy.
- **Luka w kontrolach liczb:** zdanie z samym `\ref_lit` i wpisaną liczbą omijało obie kontrole; kontrola literatury obejmuje teraz też `\ref_lit`.
- **Recenzent nie wykrywał braku postępu:** sygnatura rundy zawierała treść uwagi, a model przeformułowuje ją co rundę; teraz zbiór (typ, miejsce).
- **Recenzent nie widział streszczenia:** dodane do payloadu i promptu.

**Otwarte (do decyzji):**
1. **Liczby całkowite w tekście kolidują z wartościami projektu przypadkiem:** „skorzystano z 3 źródeł” przy `SUBSPACE_DIM = 3`, „150 punktów” przy `FIGURE_DPI = 150` → `TYPED_PROJECT_NUMBER`. Propozycja: jedno miejsce na parametry badania (moduł `config` zadeklarowany w szkicu: to, co praca cytuje i co zmienia przeprojektowanie), stałe techniczne (styl wykresów, tolerancje) jako stałe własnego modułu; kontrola liczb w tekście porównuje tylko z parametrami badania i wynikami.
2. **Okno kontekstu recenzenta:** `OLLAMA_NUM_CTX` domyślnie 32768 tokenów; praca 10–15 tys. słów + literatura przekroczy je, a `connection.py` ucina wtedy **początek** promptu (prompt systemowy). Propozycja: recenzja rozdział po rozdziale + jedno czytanie całości na streszczeniach rozdziałów, z kontrolą rozmiaru.
3. **Późne zmiany metody z recenzji** mogą rozbić działający, zweryfikowany eksperyment w rundzie 4–5. Propozycja: `new_experiment`/`change_method` tylko w pierwszych dwóch rundach.
4. **Procenty:** `\ref_csv` drukuje 0.837, praca nie może napisać „83,7%” wskaźnikiem. Propozycja: przyrostek formatu wskaźnika (`:pct`).
5. **`baseline_source` jest słabo sprawdzany:** krytyk widzi 200 znaków metody pracy; czy moduł bazowy naprawdę ją odtwarza, sprawdzi dopiero recenzent na wynikach.

## §XLI.12. Wdrożone punkty 1–4 z §XLI.11 (2026-11-28, testy 482/482, ruff czysty)

1. **Jeden moduł parametrów badania:** szkic deklaruje `academic_blueprint.parameters` (moduł szkicu; `outline_violations` → `outline_parameters_module`, tylko gdy powstaje praca). Tam są ustawienia, które praca podaje i które zmienia przeprojektowanie; inne moduły je importują; stałe techniczne (styl wykresów, tolerancje) zostają w swoich modułach (zakaz magicznych liczb obowiązuje wszędzie). `literal_numbers.project_values(workspace, parameters)` i `writer_context.constants_view` biorą stałe tylko z tego modułu — „150 punktów na cal” przy `FIGURE_DPI = 150` przestaje być kolizją. Prompty: `plan_outline.md`, `plan_module.md`, `seed_coder.md`. Kolizja „3 źródła” przy `SUBSPACE_DIM = 3` (parametr badania) zostaje — pisarz pisze wtedy liczebnik słownie (prompt i komunikat to mówią).
2. **Recenzja w częściach:** `thesis_review._read_thesis` — gdy payload przekracza `REVIEW_PAYLOAD_CHARS` (60 tys. zn. ≈ 18 tys. tokenów przy oknie 32 768), każdy rozdział jest czytany osobno (`part: chapter N`), a całość w skrócie (początek i koniec każdego rozdziału, `CONDENSED_CHARS` = 1500); uwagi łączone, praca przyjęta tylko gdy wszystkie części ją przyjmą (`THESIS_REVIEW_IN_PARTS`). Prompt recenzenta opisuje `part`.
3. **Zmiany metody tylko w rundach 1–2:** od rundy `METHOD_CHANGE_ROUNDS` + 1 uwagi `new_experiment`/`change_method` są pomijane (`THESIS_REVIEW_METHOD_TOO_LATE`), a recenzent dostaje `can_change_method: false` i słabość dowodu ma opisać jako ograniczenie we wnioskach.
4. **Procenty we wskaźniku:** `\ref_csv{…:value:pct}` drukuje `83.7%` (`\%` w `.tex`); `ref_compiler._replace_csv_value`, prompt pisarza.
- Testy: `test_a_result_pointer_prints_a_percentage_on_request`, `test_only_the_research_parameters_are_values_of_the_project`, `test_the_outline_names_the_home_of_the_research_parameters`, `test_a_long_thesis_is_read_in_parts_and_a_late_reading_does_not_change_the_method`; fikstury planów z `parameters`; mock planisty wskazuje `config.py`.

---

# §XLII — 2026-11-28: benchmarki 02 i 03 po §XLI (LRM) — diagnoza i plan napraw (w realizacji)

## §XLII.1. Wyniki
- **02:** 104 min, `COMPLETED_WITH_GAPS` („wyczerpano cztery przebudowy kolejki”), praca 2043 słowa (wcześniej 2797); `results.csv`: metoda proponowana F1/precyzja/czułość = 0,0 (std 0, n_runs 400), Z-score niezerowy.
- **03:** 85 min, `COMPLETED_WITH_GAPS` (przeplanowanie bez postępu na `plot_results.py`), praca 1272 słowa.
- Recenzent (§XLI.10) ani razu nie ruszył — obrona nie przeszła. Plan: role, `parameters`, `baseline_source` przeszły w obu (oba „none:” z uzasadnieniem). Ewolucja: 02 — 8 mutacji (5× `plan_module`), 03 — 10 (9× `plan_module`, w większości parafrazy jednej reguły „użyj istniejącego kodu bazowego”); 0 nowych agentów, 0 podziałów.
- Schemat obecnego przebiegu z trasami 02 i 03: artefakt „Przebieg harnessu ADK”.

## §XLII.2. Przyczyny
1. **Zakaz magicznych liczb dusi moduł wykresów (moja wina):** odrzucenia `MAGIC_NUMBER` — 02: 24 (12× `plots.py`), 03: 17 (7× `plot_results.py`); `plan_module` wpisał stałe stylu (`FIG_WIDTH`, `BAR_WIDTH`, `OPACITY`…) do interfejsu, koder je gubił → `API_MISSING`.
2. **LaTeX części wstępnej w treści rozdziału przewrócił PDF (częściowo moja wina):** pisarz w zadaniu `R5_1_FIX_3` dodał pole `abstract` i wkleił do treści `\begin{abstract}` oraz `\begin{otherlanguage}{english}` (babel bez angielskiego: „Not loaded”) → PDF padł 3× (`Q2_PDF`–`Q4_PDF`) → koniec przebudów.
3. **Źle skierowana naprawa (stary błąd):** `R5_1_FIX_3` o opisie „Remove the unused ERROR_COLOR parameter from plots.py” trafiło do pisarza na `thesis.md`.
4. **Ślepa naprawa PDF (stary błąd):** raport kompilacji nie wskazuje rozdziału i linii `thesis.md`; trzy przebudowy niczego nie zmieniły.
5. **Testy przepuszczają metodę, która nic nie robi:** 9 testów metody proponowanej sprawdza kształt, typ, determinizm i przypadki negatywne; detektor zwracający same `False` zalicza wszystkie.
6. **Strażnik zerowych metryk nie zadziałał:** działa tylko przy weryfikacji zadania entrypointu (zaliczone 19:11, wyniki jeszcze niezerowe); zera powstały po naprawie detektora (19:20) w zadaniu innego modułu; obrona końcowa zer nie sprawdza.
7. **Czerwony zespół wyłapał, nikt nie posłuchał:** `redteam_critic_guard` 5× pisał „metoda proponowana ma same zera, praca twierdzi, że jest lepsza” — jako ostrzeżenie (§XI B0), bez żadnej naprawy. Żaden audytor nie zauważył wklejonego LaTeX.
8. **Kontrola liczb w tekście przy obronie:** trafienia prawdziwe (np. „próg 3.0” zamiast `Z_THRESHOLD`), ale pisarz poprawiał jedną liczbę i wpisywał inną — 5 rund naprawy obrony (~15 min).
9. **Praca krótsza mimo większego promptu** (mediana 44,5 tys. zn., ~62 s/wywołanie) → etap E do decyzji.
10. Kod modelu: 02 — błąd wymiarów `(5,1000)` vs `(5,5)` w metodzie proponowanej; 03 — wykresy czytały kolumnę `grid_size`, której nie ma w `method,metric,value` (kontrola §XL wyłapała 7× brak `results.csv`).

## §XLII.3. Plan zaakceptowany (kolejność realizacji)
1. **Zerowe metryki** sprawdzane przy weryfikacji każdego modułu, który eksperyment uruchamia, oraz na obronie końcowej (winny: entrypoint → przeplanowanie).
2. **Test zneutralizowanej implementacji:** testy modułu uruchamiane drugi raz na kopii, w której każda publiczna funkcja/metoda zwraca wynik zneutralizowany (zera tego samego kształtu, `False`, ta sama długość); jeśli wszystkie przechodzą — `TEST_VACUOUS` do testera; prompt testera: test pozytywny dla każdego zachowania.
3. **Błąd kompilacji PDF → rozdział i linia** (`thesis.compiled.tex` → rozdział, cytat linii, komunikat), naprawa u pisarza tego rozdziału.
4. **LaTeX części wstępnej w treści rozdziału** (`\begin{abstract}`, `otherlanguage`, `\documentclass`, `\maketitle`, `\title`, `\usepackage`, `\begin{document}`, `\tableofcontents`) → `FRONT_MATTER_IN_CHAPTER`; publikator wycina takie środowiska z treści.
5. **Moduł wykresów sprawdzany na końcu (decyzja użytkownika):** zakaz magicznych liczb dla zadeklarowanego modułu `plots` nie działa przy zapisie, tylko na obronie końcowej (moduł wraca do kodera z pełną listą miejsc); stałe techniczne nie wchodzą do interfejsu. Reszta kodu bez zmian (przy zapisie).
6. **Naprawa dotycząca kodu nie trafia do pisarza:** zadanie z celem w dokumencie, którego opis wymienia tylko pliki `.py` z workspace, idzie do kodera na ten plik.
7. **Czerwony zespół zostaje i jest słuchany (decyzja użytkownika):** zwraca uwagi w schemacie recenzenta (`type`, `where`, `problem`, `fix`); poprawka tekstu → zadanie pisarza rozdziału, metoda/eksperyment → przeplanowanie modułu; wspólny limit rund i wykrywanie braku postępu z recenzentem.
8. **Bramka reguł odrzuca parafrazy** reguł, które agent już ma.
- Do decyzji później: recenzent także po nieudanej obronie, fałszywe uwagi `code_auditor`, etap E, lista wszystkich wskaźników w naprawie liczb.

## §XLII.4. Wdrożone (2026-11-28, testy 490/490, ruff czysty, viewer 42/42)

1. **Zerowe metryki:** `verification/step.py` — przy weryfikacji każdego modułu, który eksperyment uruchamia (członek P/C krawędzi `R:run`), oraz na obronie końcowej (`metric_errors`, winny: entrypoint → przeplanowanie). Test: `test_metrics_that_measure_nothing_fail_any_module_the_experiment_runs_and_the_defense` (pada bez poprawki).
2. **Testy pozorne:** `hypergraph/oracles.vacuous_tests` — testy modułu na kopii z doklejoną owijką `_NEUTRALIZER` (każda publiczna funkcja/metoda zwraca zneutralizowany wynik: zera tego samego kształtu, `False`, 0, ta sama długość); wszystkie przechodzą, a owijka coś zmieniła → `TEST_VACUOUS` w bramce zapisu (tylko gdy moduł ma implementację; funkcje bez wyniku nie są oceniane). Prompt `seed_tester.md`: test pozytywny dla każdego zachowania. Kontrola złapała pozorny test w fiksturze e2e (`assert play(0) >= 0`) — poprawiony. Test: `test_tests_that_pass_for_an_implementation_doing_nothing_are_refused`.
3. **PDF → rozdział i linia:** `factual_audit.pdf_error_location` (pierwszy błąd `thesis.compiled.tex:N`, k-ty nagłówek rozdziału w TeX = k-ty `## ` w `thesis.md`, cytat linii); raport PDF zaczyna się od miejsca; zadanie `Q*_PDF` celuje w ten rozdział i niesie oryginalny tekst błędu (wcześniej cały `thesis.md` i ogon logu małymi literami). Test: `test_a_latex_error_is_located_in_its_chapter`.
4. **LaTeX części wstępnej w rozdziale:** `thesis_checks.front_matter_findings` → `FRONT_MATTER_IN_CHAPTER` (rozdział zadania, na obronie cała praca); `thesis_layout._strip_front_matter` wycina takie środowiska i linie z treści przed składem. Test: `test_template_latex_in_a_chapter_is_reported_and_never_reaches_the_pdf`.
5. **Moduł wykresów na końcu:** `static_defects` i `code_violations` pomijają zadeklarowany moduł `plots`; obrona końcowa sprawdza go (`oracles.figures_magic_numbers`, ustalenie σ z winowajcą = moduł wykresów → przeplanowanie); prompty: stałe techniczne nie wchodzą do interfejsu (prywatne `_FIG_WIDTH`), koder wie, że wykresy są sprawdzane na końcu. Test: `test_the_figures_module_is_checked_for_magic_numbers_only_at_the_end`.
6. **Naprawa kodu nie do pisarza:** `RepairMixin._code_file_of_description` + przekierowanie w `_repair_cycle` (`REPAIR_RETARGETED`): cel w dokumencie, opis wymienia istniejące pliki `.py` i nic o pracy → koder na ten plik. Test: `test_a_repair_about_code_goes_to_the_coder_even_when_it_targets_the_thesis`.
7. **Czerwony zespół słuchany:** prompt `redteam_critic_guard.md` — uwagi w schemacie recenzenta (`verdict`, `findings` z `type`, `where`, `problem`, `fix`); obrona zapisuje je (`_usable_redteam_findings`, tylko z istniejącym miejscem), nie blokują obrony, a dołączają do najbliższej rundy recenzji (`REDTEAM_FINDINGS_HEARD`): rozdział do pisarza, metoda do przeplanowania, wspólny limit rund i wykrywanie braku postępu. Viewer: opis węzła. Test: `test_the_red_team_is_heard_its_finding_sends_the_chapter_back`.
8. **Parafrazy reguł:** `agent_mutator._paraphrase_overlap` (rdzenie słów niosących sens, bez słów ogólnych, nakładanie z krótszą regułą, próg 0,3 dobrany na regułach 02 i 03: parafrazy 0,32–0,52, inne tematy ≤ 0,23) obok dotychczasowego Jaccarda 0,6. Test: `test_the_same_rule_in_other_words_is_rejected_a_rule_on_another_topic_is_not`.
- Ograniczenie: uwagi czerwonego zespołu działają po zaliczonej obronie (w rundzie recenzji); gdy obrona pada na błędach kodu/tekstu, czekają do jej zaliczenia — sprzeczność „zera vs teza” łapie teraz kod (pkt 1).

## §XLII.5. Rozdział z wynikami wraca do pisarza, gdy zmieni się wniosek (2026-11-29, testy 493/493, ruff czysty)
- **Przyczyna (02 z 28.11):** rozdziały 4 i 5 zweryfikowane o 19:08–19:09; potem jeszcze 5 nowych `DATA_PRODUCED` (do 19:20:53), metoda proponowana spadła do F1 = 0,0, a rozdziały zostały `verified` z tezą „metoda komitetowa osiąga wyższe wartości”. Wskaźniki (`\ref_csv`) pilnują wartości, nie kierunku wniosku. Strażnik zer (§XLII.4 pkt 1) łapie tylko przypadek zer, nie zamianę kolejności metod.
- **Wniosek** = dla każdej metryki, która metoda wyższa, albo `≈`, gdy różnica mieści się w większym odchyleniu (`SpecGateMixin._conclusions`, z `writer_context.results_view` — tych samych `comparisons`, które dostaje pisarz). Sam ruch wartości nie zmienia wniosku.
- Gdy rozdział cytujący wyniki (członek `C` krawędzi N będący `O` w `R:run`) przechodzi w `verified`, wniosek zapisuje się w `fingerprint` jego krawędzi N (`_record_conclusions`, wołane z `_set_vertex_state`; viewer pokazuje go w opisie worka).
- `_record_data_produced` → `_stale_chapters_on_new_conclusions`: zweryfikowany rozdział z innym zapisanym wnioskiem → `stale` (`VERTEX_STATE … by=CONCLUSIONS_CHANGED, was, now`).
- `SchedulerMixin._requeue_stale_chapters`: ostatnie zadanie DONE tego rozdziału wraca do TODO z opisem + `texts.results_conclusions_changed(was, now)` (raz na zmianę; gdy rozdział ma już otwarte zadanie — nic); gdy żadne zadanie nie wskazuje rozdziału (pisało kilka naraz) — nowe zadanie pisarza `RC<n>_ch<N>`. Wołane w pętli obok `_requeue_blamed` i po zaliczonej obronie (obrona może przeliczyć wyniki, Φ_R), przed recenzentem. Limit: `VERTEX_BUDGET`.
- Testy: `tests/hypergraph/test_stale_conclusions.py` (zmiana wniosku → stale i ponowne zadanie z oboma wnioskami w opisie; same wartości i różnica w rozrzucie → nic; rozdział bez własnego zadania → nowe zadanie).

# §XLIII — 2026-11-30: benchmarki 01–03 z 29.11 (LRM) — sprzeczności i naprawy

## §XLIII.1. Wyniki i przyczyny
- **01:** 2,5 h, `COMPLETED_WITH_GAPS` (bez postępu na `baseline.py`), 66 przeplanowań. Drugie przeprojektowanie dało `run_training(n_episodes, seed)`, a stary `trainer.py` z `run_training(seed)` i jego testy zostały na dysku jako `impl`. Entrypoint ruszył, łapał każdy wyjątek, zapisał sam nagłówek; `results.csv`, `experiment.py` i rozdział 4 → `verified` (`_declared_vs_measured_metrics`: pusty plik = „jeszcze nie uruchomiony”). Opublikowane wyniki puste.
- **02:** 2,3 h, bez postępu na `experiment_run.py`, ch1, ch5. Docstring interfejsu entrypointu: `generate_dataset(parameters.N_SAMPLES, …)`, `zscore_threshold=parameters.ZSCORE_THRESHOLD if available else 3.0`; σ `parameters.py` nie ma żadnej z nich → import `IMPORT_OUTSIDE_SPEC` (13×), liczba `MAGIC_NUMBER`, stary plik z usuniętymi `inject_anomalies`/`get_sample_level_labels` → `ImportError` 30×. Krytyk główny wskazał niezgodność `evaluate` ze szkicem, plan przyjęto ponad nim.
- **03:** urwane po 36 min (wywołanie `seed_writer` bez odpowiedzi, proces nie żyje). Plan każe liczyć Dijkstrę w pętli po wagach → zduplikowane wiersze (9× `DATA_FAILED`); `weighted_a_star.py` padł 3× na „zerowej metryce” odczytanej z pliku, który ten przebieg odrzucił.
- **Decyzja (użytkownik pytał, czy usunąć docstringi jak doctesty):** zostają — opisują zachowanie, z nich piszą tester i koder, a `METRIC_NOT_IN_ENTRYPOINT` opiera się na nich. Problemem był kod w docstringu niezgodny z σ, więc jest sprawdzany kodem.

## §XLIII.2. Wdrożone (testy 497/497, ruff czysty)
1. **Docstring wobec σ:** `validate._docstring_references` → `DOCSTRING_UNDECLARED` (winny: moduł z docstringiem): fragment w backtickach, który się parsuje, nie może użyć `moduł.NAZWA` spoza σ planowanego modułu ani wywołać planowanej funkcji ze słowem kluczowym, którego ona nie ma (poza `**kwargs`). Działa w planie, przy przeprojektowaniu i zmianie interfejsu (`code_violations`). Na planach z 29.11: 02 → dwa trafienia (`N_SAMPLES`, `ZSCORE_THRESHOLD`), 01 i 03 → zero. Test: `test_a_docstring_may_spell_out_only_what_the_interfaces_declare`. To też odpowiedź na „unikać na etapie interfejsów” i na przegłosowanego krytyka: sprawdzalna część jego uwag (nazwy i parametry między modułami) blokuje teraz kodem; reszta zostaje opinią (§XV.11).
2. **Przeprojektowanie cofa kod łamiący nowe σ:** `redesign._breaks_new_plan` (ten sam `diff`, co bramka zapisu, na H z nowego planu) → pliki modułu i jego testów usunięte przed budową H, nowy stub, stan `stub`, testy `spec` (`REDESIGN_RESET`). Kod zgodny z nowym σ zostaje bazą (§XXVIII.8, §XXXI P5 bez zmian). Na plikach z 29.11: 01 → `trainer.py`, 02 → `experiment_run.py`. Test: `test_old_code_that_breaks_its_redesigned_interface_starts_again_from_the_stub_with_its_tests`.
3. **Pusty wynik nie jest wynikiem:** `builder._results_measure_nothing` — czysty przebieg, a `results.csv` bez wierszy albo bez wiersza zadeklarowanej metryki → `DATA_FAILED` (`texts.experiment_metrics_missing`: nie łap błędów przebiegu), nigdy `DATA_PRODUCED`. Plan bez metryk przy pracy pisemnej już jest odrzucany (`OUTLINE_NO_METRICS`); bez pracy pusty plik i tak odpada. Test: `test_a_clean_run_whose_results_lack_a_declared_metric_measured_nothing`.
4. **Zera tylko z udanego przebiegu:** `verification/step.py` — kontrola zerowych metryk przy module eksperymentu pomija plik, gdy ostatni przebieg się nie udał. Test: `test_results_a_failed_run_left_on_disk_are_not_judged_for_zeros`.

## §XLIII.3. Otwarte (do decyzji)
- Strażnik zer (§XLII.4 pkt 1) prawdopodobnie daje fałszywy alarm (niesprawdzone: plik z 22:40 nadpisany): luka optymalności metody odniesienia (Dijkstra wobec samej siebie) jest 0 z definicji.
- 03: plan prowadzi do wiersza bazowego powtarzanego przy każdej wadze; zapis odrzuca to poprawnie, ale koder dostaje sprzeczne polecenie z docstringu.
- 01: `HARNESS_BUG_REPORTED` 4× dla `baseline.py`, a przyczyną był minimax bez preferencji krótszej wygranej (test na nielegalnej planszy, nazwa „draw”, treść „win”).
- `MAGIC_NUMBER` za `2` (`n // 2`): 22 odrzucenia w 02.
- 03: wywołanie bez odpowiedzi i martwy proces — przerwane ręcznie w viewerze (użytkownik, 30.11); nie jest błędem.

## §XLIII.4. Wdrożone z listy otwartych (2026-11-30, decyzja użytkownika „wdrażaj”; testy 500/500, ruff czysty, viewer 42/42 + eslint)
1. **Strażnik zer:** `common._degenerate_metrics` — metryka stale 0 (std 0, n_runs ≥ 2) dla **każdej** metody, która ją podaje, albo metoda stale 0 w **co najmniej dwóch** metrykach (`texts.method_degenerate`). Jedno zero jednej metody nie wystarcza (luka Dijkstry do siebie samej). Dziura: metoda zerowa w jedynej zadeklarowanej metryce, gdy inne metody mają wartości — łapią to `TEST_VACUOUS` i zmiana wniosku (§XLII.5). Test: `test_one_zero_of_one_method_is_no_proof_that_the_experiment_measures_nothing`.
2. **Wiersz bazowy raz:** `texts.results_format_broken` przy zduplikowanych wierszach mówi, że metoda niezależna od zmienianego ustawienia ma jeden wiersz poza pętlą, a wartość per ustawienie nazywa je w `method`; to samo w `plan_module.md` (plus: metryka szkicu dosłownie, nie `dijkstra_expansions`). Bez kontroli kodem przy planie (docstring opisuje pętle słowami).
3. **„Błąd harnessu” tylko dla wyjątków:** `EvolutionMixin._report_harness_bug` — sygnatura z samych nieudanych asercji → `REPAIR_STUCK`, `source: agent`, w liście braków „naprawa bez postępu”; naprawy przerywane jak dotąd. Viewer i `scripts/analyze_run.py`, `task_timeline.py` znają `REPAIR_STUCK` (i `REDESIGN_RESET`). Test: `test_a_wrong_result_that_survived_prompt_evolution_is_not_called_a_harness_bug`.
4. **`MAGIC_NUMBER`:** wolne `2 * pi` (`np.pi`, `math.pi`) i liczba porównywana z `.ndim` (02: 13 z 22 odrzuceń); komunikat dopowiada, że stała w ciele funkcji się nie liczy (7 odrzuceń `_SPLIT_RATIO` w funkcji). `n // 2` zostaje decyzją. Test: `test_mathematics_is_not_a_magic_number_a_decision_still_is`.

# §XLIV — 2026-11-30: mocki z nagranego przebiegu i błędy harnessu, które znalazły

## §XLIV.1. Co jest
- **Decyzja użytkownika:** mocki mają sprawdzać jak najwięcej, z odpowiedzi agentów z ostatnich przebiegów albo ich parafraz.
- `adk/mocks/recorded_pathfinding.py`: projekt 03 z 29.11 (zastane `config.py`, `core.py` + `weighted_a_star.py`, `metrics.py` jako moduł parametrów, `experiment.py`, `figures.py`, trzy pliki testów, pięć rozdziałów, streszczenie), oczyszczony tak, że działa i daje te same liczby co przebieg na żywo (Dijkstra 812,8 rozwinięć, A* w=5: 38,1). Do tego 27 błędów agentów z 27.–29.11, każdy jako odpowiedź, która go popełniła, z komentarzem: gdzie widziany i co ma go złapać.
- `SEQUENCES`: błąd przypięty do miejsca (`plan:<moduł>`, plik, test, `thesis.md#chN`), popełniany przez kolejne odpowiedzi tam w kolejności (np. `experiment.py`: łapanie wyjątków → zduplikowane wiersze → czysto; `figures.py`: wybuch → magiczne liczby na obronie → czysto). `WHOLE_RUN`: błędy krytyków, recenzenta, czerwonego zespołu.
- `adk/mocks/recorded.py` (`RecordedProjectAgents`): agenci odpowiadają z nagrania; reszta zachowania jak w `agents.py`. Scenariusz `03_graph_pathfinding` jest teraz nagrany (`MockScenario.recorded`).
- `tests/e2e/test_story_a_recorded_run.py`: jeden przebieg na moduł, `EVIDENCE` = dla każdego błędu dowód w zdarzeniach, że złapała go jego kontrola w jego miejscu (np. wpisane wartości w rozdziale 4 przy zadaniu rozdziału 4, nie dopiero na obronie); test `set(EVIDENCE) == set(RECORDED_FLAWS)`; wynik: każdy wierzchołek `verified`, `results.csv` z liczbami przebiegu, rozdziały po kolei, nic z błędów w pracy, PDF. Oznaczony `slow` (~30 s).
- Mock wspólny (`agents.py`): rozdział naprawy z `task_context` (opis naprawy go nie zawiera); wcześniej mock odpowiadał całą pracą i maskował błędy harnessu (pkt 8).

## §XLIV.2. Błędy harnessu znalezione przez mock (naprawione, testy w `tests/verification/test_found_by_the_recorded_run.py`)
1. **Wykresy przed kontrolą wyników:** eksperyment i wykresy w jednym uruchomieniu; wykresy na niepełnym `results.csv` wybuchały pierwsze i brały winę entrypointu. Teraz `execute_workspace_experiment(..., only_plots=True)` po kontroli formatu i metryk.
2. **Rozdział bez numeru w nagłówku poza kontrolami:** `chapter_sections` brał tylko „Rozdział N”; `## Wnioski` czy `## 2. Literatura` (prawdziwy 03) nie podlegały kontrolom rozdziału. Teraz numer z nagłówka (także `2.`) albo z miejsca.
3. **Kolejność rozdziałów w pracy:** rozdział bez numeru doklejany w kolejności zapisu (literatura była pierwsza). `write_gate._numbered_chapter_title`: tytuł planowanego rozdziału → `Rozdział N: tytuł`; sekcja researchera → rozdział o roli `literature`; podrozdziały `3.2` bez zmian.
4. **Listy w module parametrów:** `TEST_WEIGHTS = [1.5, …]` nie były wartościami projektu; „wagi 1.5, 2.0…” przechodziły. `literal_numbers.project_values` czyta elementy list i krotek.
5. **Filtr przyszłych plików wycinał ustalenia rozdziału:** ustalenie z `thesis.md` w tekście znikało, bo kolejne zadanie rozdziału celuje w `thesis.md`; `TYPED_PROJECT_NUMBER`, `FRONT_MATTER_IN_CHAPTER` łapała dopiero obrona. Filtr dotyczy już tylko ustaleń kompilatora wskaźników.
6. **Rozdział odpowiadał za wskaźniki innych rozdziałów:** kompilator czyta całą pracę; wskaźnik rozdziału 1 napisany przed `core.py` (odroczony słusznie) potem oblewał rozdziały 3–6 (mock 02: 4 rozdziały, 3 przeplanowania, stop). Teraz zadanie rozdziału ocenia wskaźniki swojego rozdziału; zepsuty wskaźnik w innym, zweryfikowanym → ten rozdział `stale` (`POINTER_BROKEN`) i jego zadanie wraca do pisarza z ustaleniami (`_requeue_stale_chapters` uogólnione z §XLII.5).
7. **Rola po nazwie agenta:** `agent.startswith("seed_coder")` — agent utworzony przez ewolucję (`dyn_*_specialist`) dopisywał testy (`H_EXTENDED` z `tests/test_experiment.py`), a podzielony tester `seed_coder_unit_testing` liczył się jako koder. Rola = cel zadania.
8. **Uwagi czerwonego zespołu z nieudanej obrony przepadały:** następna obrona je nadpisywała. Teraz czekają do recenzji.
9. **Koder widział początek tracebacku:** błąd eksperymentu szedł jako „other” przycięty od początku (`[:800]`); w łańcuchu pandas to ramki biblioteki, bez `KeyError: 'grid_size'`. `findings._from_traceback`: najgłębsza ramka workspace'u + ostatnia linia wyjątku.
10. **Stary test e2e z backspace'em w regexie** (znak backspace zamiast `\b`, w HEAD): asercja „żaden moduł nie dostał obietnicy ze słowem kluczowym” była pusta.
11. **Mock 02 maskował pkt 6:** asercja testu benchmarku 2 zmieniona na odesłanie rozdziału 1 (`TASK_REQUEUED by POINTER_BROKEN`), żaden rozdział nie pada na cudzym wskaźniku.

## §XLIV.3. Otwarte
- Naprawa rozdziału celuje w `thesis.md` bez `#chN` i bez pola `chapter` w ładunku; rozdział jest tylko w `task_context` (prawdziwy pisarz też musi go z tego wyczytać).
- Nagrać tak samo 01 i 02 (projekty z 29.11 mają błędy, które tu nie występują: przeprojektowanie z `REDESIGN_RESET`, `DOCSTRING_UNDECLARED` z parametrem w `evaluate`).

# §XLV — 2026-11-30: otwarte z §XLIV.3 zamknięte (decyzja użytkownika: „wszystko naprawić”)

## §XLV.1. Naprawa rozdziału jest zadaniem rozdziału
- `recovery/repair.py`: szybka naprawa zadania rozdziału celuje w `thesis.md#chN` (było `thesis.md`): ładunek ma `chapter`, pisarz nie zgaduje rozdziału z `task_context`.
- Przy okazji (złapane przez test e2e): `common._agent_for_path("thesis.md#ch1")` zwracał `seed_coder` (kotwica ukrywała dokument) → naprawy rozdziałów szły do kodera. Teraz pisarz. Test e2e: każda naprawa rozdziału = `seed_writer`, cel `thesis.md#chN`, `chapter` w ładunku.

## §XLV.2. Nagrane 01 i 02, mocki ogólne
- `mocks/mistakes.py`: przekształcenia „czysta odpowiedź → błędna” (kod, test, szkic modułu, rozdział, odpowiedź `ast_edits`); każde sprawdza, że to, co zmienia, istnieje (rozjechana fikstura = wyjątek, nie cicha luka).
- `mocks/recorded.py` (`RecordedProjectAgents`): jeden agent dla każdego nagranego projektu (`MockScenario.recorded` = nazwa modułu); błędy z `MISTAKES` projektu; przeprojektowanie nagrane (`FAILS_UNTIL_REDESIGN`, `REDESIGNED_*`, miejsca `<plik>@redesigned`).
- `mocks/recorded_anomaly.py` (scenariusz `recorded:02_ml_anomaly_detection`): historia 02 z 29.11 — `inject_anomalies` psuje każde uruchomienie, naprawy i przeplanowanie nic nie dają, przeprojektowanie usuwa funkcję, stary `experiment_run.py` → `REDESIGN_RESET`, koder potem importuje usuniętą nazwę i pisze wiersz na ziarno; 19 błędów.
- `mocks/recorded_tictactoe.py` (scenariusz `recorded:01_rl_tictactoe`): Q-learning z 01 — docstring woła `run_training(episodes=…)`, atrybut ustawiany tylko przy wygranej, edycja symbolu ze złą składnią, `opponent.act(state)`, brak zadeklarowanej stałej, wynik liczony po złym znaku (same zera), `agent._q` w teście, `otherlanguage`, wiersz `minimax`; 20 błędów.
- `tests/e2e/test_story_a_recorded_run.py`: trzy projekty, dowody projektu jako dane (`EVIDENCE` w module), wspólne w teście; test, że każdy błąd zmienia czystą odpowiedź; 83 testy.

## §XLV.3. Błędy harnessu znalezione przez nowe mocki (testy w `tests/verification/test_found_by_the_recorded_run.py`)
1. **`AttributeError` obiektu obciążał czytającego:** `'TicTacToeEnv' object has no attribute 'winner'` (atrybut ustawiany tylko przy wygranej) obciążał eksperyment (przeprojektowanie, które nic nie dawało) i test (trzy daremne naprawy testu). `attribution._traceback_culprit` → moduł klasy (`_class_home`); w pyteście brak zadeklarowanego atrybutu to wina modułu, z pominięciem §XIV Q2 (test może czytać tylko zadeklarowane atrybuty — `TEST_OUTSIDE_SPEC`).
2. **Odczyt atrybutu z obiektu budowanego w miejscu:** `QLearningAgent(…)._q` nie był śledzony przez `observe._attributes_used` → test czytający prywatny atrybut przechodził bramkę.
3. **Rola po kotwicy rozdziału** (§XLV.1).
4. Mock: `str.replace` pierwszego wystąpienia trafiał w docstring zamiast w kod (`* PERCENT`) — wada była cicha; stąd test „każdy błąd zmienia czystą odpowiedź”.


---

# §XLVI — 2026-11-30: Audyt XXVIII — przebieg 01–03 na `cabbage` (`qwen3.8:27b`): co nie działa w harnessie, a co w promptach

## §XLVI.1. Wyniki przebiegu (2026-11-30, 13:11–14:56 UTC, 215 wywołań LLM, 105,3 min)

| zadanie | status | czas | wywołania LLM | stan faktyczny |
|---|---|---|---|---|
| `01_rl_tictactoe` | `PLAN_REJECTED` | 3,5 min | 18 (`cabbage`) | 6× `STUB_DOES_NOT_IMPORT [plotting.py]: NameError: name 'results' is not defined` na poprawnej odpowiedzi JSON modelu (`sketch.py` zgubił cudzysłowy `str`) |
| `02_ml_anomaly_detection` | `COMPLETED_WITH_GAPS` | 98,5 min | 180 (175× `cabbage` + 5× wyciek do `google`, 1 timeout 332,5 s) | **w 19. minucie (`13:34:20`) cały kod, testy, `results.csv`, wykresy i 5 rozdziałów przeszły Gate 3 (`VERDICT PASS`)**; kolejne **79 min** to samozniszczenie w 5 rundach recenzji, 2 przeprojektowaniach i 3 przeplanowaniach → stop na `thesis.md#ch5` (`TYPED_PROJECT_NUMBER` na wykładniku `^2` w `$\sqrt{\sigma^2 + \sigma^2}$`) |
| `03_graph_pathfinding` | `PLAN_REJECTED` | 3,3 min | 17 (`cabbage`) | ten sam błąd `sketch.py` co w `01`: 3× `NameError: name 'results' is not defined` w `experiment.py` |

**Główny wniosek (harness czy prompty?):**
- Sam model `qwen3.8:27b` przez proxy `cabbage` radzi sobie z kodem i planem bardzo dobrze — w `02` zbudował kompletny, przetestowany projekt wielomodułowy i pracę w **12,5 minuty** (`T1`–`T18`), a jedyny błąd obrony (`MAGIC_NUMBER` w `figures.py`) naprawił w 47 s.
- `01` i `03` zabił wyłącznie błąd harnessu w `sketch.py` (już naprawiony przed tym wpisem).
- Kaskadę 79 minut w `02` wywołało sprzężenie **3 błędów harnessu** (§XLVI.3) z **4 sprzecznościami w promptach** (§XLVI.4) — samych promptów nie wystarczy poprawić bez wycięcia matematyki z `literal_numbers.py` i zablokowania `REDESIGN` na samych rozdziałach, ale i same poprawki kodu nie wystarczą, dopóki recenzenci odrzucają rok 2026 jako „przyszłość” i dyktują pisarzowi gołe liczby.

---

## §XLVI.2. Naprawione przed audytem (wdrożone z testami: 598/598, ruff czysty, viewer 43/43)

1. **`sketch._assignment` gubił cudzysłowy stałych `str` (`01` i `03` → `PLAN_REJECTED`):**
   - Model zwracał poprawny wg schematu JSON: `{"name": "_RESULTS_FILENAME", "type": "str", "value": "results.csv"}` oraz `{"name": "_FIGURES_DIR", "type": "str", "value": "figures"}`.
   - `ast.parse("results.csv", mode="eval")` nie rzuca `SyntaxError` (parsuje to jako atrybut `results.csv`, a `figures` jako zmienną `Name`), więc `sketch_to_source` emitował `_RESULTS_FILENAME: str = results.csv` bez cudzysłowów → stub padał przy imporcie.
   - **Wdrożone:** dla `kind == "str"` każda wartość niebędąca już literałem napisowym Pythona (`ast.Constant(str)` / `ast.JoinedStr`) przechodzi przez `repr(...)`. Test: `test_module_sketch.py::test_a_constant_value_written_without_quotes_becomes_a_string`.
2. **Wyciek `thesis_reviewer` do Google Gemini (`02`, kroki 62, 77, 156, 162, 172):**
   - `thesis_review._read_thesis` wołało `self._call_agent(prompt, part)` bez `provider=self.provider` i `model_tier="LRM"`. Przy ustawionym `GEMINI_API_KEY` w `.env` recenzent w przebiegu `cabbage` poszedł 5× do Gemini (w tym krok 156 zawisł na `TimeoutError` po 332,5 s).
   - **Wdrożone:** jawne `model_tier="LRM", provider=self.provider` w `thesis_review.py` oraz domyślne `kwargs.setdefault("provider", self.provider)` w `orchestrator._call_agent`.
3. **Domknięcie providera `cabbage` (`connection.py` wobec `proxy_test.py`):**
   - Przejście na strumieniowanie NDJSON (`stream: True`, `Accept: application/x-ndjson, application/json`), chroniące długie generacje przed ucięciem połączenia na proxy Apache/PHP (`ProxyTimeout`);
   - sprawdzanie pola `"error"` w chunkach HTTP 200 (`OSError` → `fail_call` zamiast pustego `{}`);
   - wczesny `RuntimeError` przy braku `CABBAGE_API_KEY` oraz przy `HTTP 401/403` (koniec mielenia rund planowania na złym kluczu);
   - ostrzeżenie o przekroczeniu `num_ctx`, fallback bez `options` przy `HTTP 500`, oraz zliczanie chunków jako przybliżenia `completion_tokens`, gdy proxy pomija `eval_count` (w `01`–`03` wszystkie 210 wywołań `cabbage` miały w telemetrii `0` tokenów);
   - uzupełnione `.env.example`, `CODEBASE_MAP.md` i `tests/README.md` + test `test_cabbage_handles_proxy_errors_missing_key_and_500_fallback`.

---

## §XLVI.3. Błędy harnessu ujawnione w `02` i `01`/`03` (otwarte)

### H1. `literal_numbers.py` skanuje wnętrze wzorów matematycznych LaTeX (`$...$`, `$$...$$`, `\begin{equation}`) — główna przyczyna porażki `02`
- **Dowód z `agent_trace.jsonl` (`02`):** przy `Z_THRESHOLD = 2.0` i `ANOMALY_MAGNITUDES = [1.5, 2.0, ...]` w `research_parameters.py`, zadania rozdziałów 3 i 5 (`V2_2`, `V4_1`, `V5_4`) oblały **15 weryfikacji** i wygenerowały **3× `HARNESS_BUG_REPORTED`** wyłącznie za cyfrę `2` stojącą w matematyce:
  - krok 80 (`V2_2`): `$$ \|\boldsymbol{x}_t\|_2 = \sqrt{\sum_{j=1}^{D} x_{t,j}^2} $$` oraz `\frac{K}{2}`;
  - kroki 163–164 (`V4_1`, `V4_1_FIX1`): wzór na miarę F1 `$$F1 = 2 \cdot \frac{P \cdot R}{P + R}.$$`;
  - kroki 178–180 (`V5_4`, `V5_4_FIX1`, `V5_4_FIX2` — zatrzymanie całego przebiegu!): wzór na łączną niepewność `$\sigma_{\text{łączne}} = \sqrt{\sigma_{\text{ensemble}}^2 + \sigma_{\text{zscore}}^2}$` (napisany na polecenie `redteam_critic_guard` z rundy 5!).
- **Dlaczego pisarz nie mógł tego naprawić:** `seed_writer.md` §2 wymaga wzorów LaTeX, a §3 **zakazuje** wstawiania wskaźników wewnątrz `$...$` (`never put a pointer inside $...$`). Ponadto `typed_project_numbers` (inaczej niż `literature_numbers_without_pointer`) zwraca tylko `2 (= \ref_ast{...})` **bez zacytowanego zdania**, więc w rozdziale liczącym 1000 słów pisarz nie widzi nawet, o które `2` chodzi.

### H2. `_replan_failed` / `_redesign_due` uruchamia pełne przeprojektowanie kodu (`REDESIGN`), gdy `failed` zawiera wyłącznie rozdziały pracy
- **Dowód z `events.jsonl` (`02`, `14:05:33` i `14:08:16`):** wszystkie moduły `.py` i testy były `verified`; jedyny nieudany wierzchołek to `["thesis.md#ch3"]` (przez H1).
- `_redesign_due` w `replan.py:191-210` sprawdza tylko brak przyrostu `verified` po przeplanowaniu, nie sprawdzając, czy w `failed` jest jakikolwiek wierzchołek `code`/`entry`/`test`.
- Projektant `plan_outline` (zmuszony regułą `redesign_rules`, która odrzuciła próbę 2 bez zmian w modułach jako `REDESIGN_FALLBACK`) w próbie 3 przebudował **4 działające moduły kodu** (`evaluation.py`, `random_subspace_detector.py`, `research_parameters.py`, `zscore_detector.py`), wywołał `REDESIGN_RESET` na `research_parameters.py` i dołożył 11 zadań `D2_1`–`D2_11` (~25 min straty). Co gorsza, właśnie ten niepotrzebny redesign nr 2 wprowadził rozjazd `ANOMALY_MAGNITUDES = [1.5..4.0]` vs `experiment.py` (`0.5..2.5`), który zablokował recenzje 3–5!

### H3. Zadania recenzji (`V<runda>_<i>`) nie dostają treści swojego rozdziału w `existing_content`, a częściowy zapis rozdziału kasuje podrozdziały
- **Dowód z `agent_trace.jsonl` (`02`, kroki 79, 80, 178):** w `V2_2` (`thesis.md#ch3`) i `V5_4` (`thesis.md#ch5`) pole `existing_content` miało tylko **1388–1592 znaki** (spis nagłówków + ostatnie 600 znaków dokumentu, bez treści edytowanego rozdziału!). Dopiero w `*_FIX1` (gdy błąd zawierał angielskie `Chapter 3` / `Chapter 5`) `existing_content` rosło do 13–30 tys. zn.
- **Przyczyna 1 (`builder.py:63,137`):** `_document_context` dostaje sam `task["description"]` (`"Revise thesis.md#ch5 after the final review..."`), a `_extract_canonical_chapter_num` szuka `rozdział N` / `chapter N` i nie rozpoznaje `#ch5` (a gdy uwaga recenzenta wspomni „Rozdział 1”, wyciąga rozdział 1 zamiast docelowego!).
- **Przyczyna 2 (`doc_editor.py:116`):** gdy ślepy na treść rozdziału pisarz w `D2_9` zwrócił sam wstęp pod tytułem `"Rozdział 3: Metodologia i algorytmy"` (72 słowa bez `### 3.1..3.4`), `_merge_or_replace_chapter_body` zastąpiło cały rozdział 3 tymi 72 słowami (wytknięte w rundzie 4: `"Chapter 3 is only 72 words long"`).

### H4. Drobne usterki mechaniczne w `sketch.py`, `write_gate.py` i kontrakcie parametrów
- `sketch._header`: w `01` (krok 8, `agent.py`) model napisał w `classes[].methods` `"signature": "QLearningAgent.__init__(self, ...) -> None"` (na wzór `provides` z zarysu) → `def QLearningAgent.__init__(...):` → `SyntaxError: expected '('`. Zdjęcie wiodącego `<ClassName>.` w `_class` eliminuje błąd.
- `sketch._assignment`: w `03` (krok 3, `config.py`) model napisał `{"name": "START", "type": "tuple[int, int]", "value": [0, 0]}` (w JSON nie ma krotek) → `str([0, 0])` dało listę → `CONSTANT_TYPE_MISMATCH`. Dla `kind.startswith("tuple")` i `isinstance(raw_val, list)` wystarczy `repr(tuple(raw_val))`.
- `write_gate` / `builder.py`: przy nieparsowalnym JSON-ie dla `thesis.md` (`02` krok 79) komunikat błędu każe pisarzowi zwrócić `ast_edits` z symbolami kodu.
- Rozjazd `parameters` vs `experiment.py`: w `02` po redesignie nr 2 `experiment.py` zdefiniował prywatne `_MAGNITUDE_MIN = 0.5, _MAGNITUDE_MAX = 2.5` zamiast zaimportować `ANOMALY_MAGNITUDES` z `research_parameters.py`, przez co opis parametrów badania i wiersze `results.csv` mówiły o różnych zakresach.

---

## §XLVI.4. Co jest nie tak w promptach? (4 konkretne wady)

1. **`thesis_reviewer.md` i `redteam_critic_guard.md` — brak daty (rok 2026) i brak wiedzy o zamkniętej puli `references.bib`:**
   - W **4 z 5 rund recenzji** (`02`, rundy 1, 2, 3, 5) zarówno `qwen3.8:27b` (`redteam_critic_guard`), jak i Gemini (`thesis_reviewer`) blokowały pracę za cytowanie artykułów z `2026` w kluczu (`wei2026brace`, `ozbek2026robustness`, `parkar2026stgat`), pisząc wprost: *„zakładając rok akademicki 2024/2025 prace z 2026 roku nie mogą istnieć (halucynacja literatury)”* i żądając dopisania klasyków spoza `.bib` (np. *Chandola et al., 2009*).
   - To ślepa uliczka: mamy listopad **2026**, prace w `literature` / `references.bib` pobrał deterministycznie harness z arXiv, a `seed_writer` ma zakaz (i filtr `_known_citations_only` w bramce zapisu) cytowania czegokolwiek spoza `available_citation_keys`. Oba prompty recenzentów muszą jasno mówić, że: (a) bieżący rok to 2026, a lista `literature`/`references.bib` to zweryfikowane artykuły pobrane z baz naukowych (nie halucynacje pisarza), (b) pisarz nie może dodawać nowych kluczy spoza tej listy, więc uwagi `missing_literature` mogą dotyczyć tylko lepszego wykorzystania dostarczonych kart prac.
2. **`thesis_reviewer.md`, `redteam_critic_guard.md` oraz `agent_texts.review_section_task` — dyktowanie gołych liczb w polu `fix`:**
   - Recenzenci czytają skompilowany tekst z podstawionymi liczbami, więc w `fix` każą pisarzowi wpisać konkretne wartości (*„porównywana z progiem 2.0”*, *„Korekta listy amplitud na [0.5, 1.0, 1.5, 2.0, 2.5]”*, *„wstawienie liczby 0.610”*).
   - Pisarz posłusznie wykonuje `fix` i natychmiast pada na `TYPED_PROJECT_NUMBER` (`D1_6`, `V5_3`) lub `LITERATURE_NUMBER` (`V5_2`). W `review_section_task` (oraz w promptach recenzentów) musi stać wprost, że liczby w uwagach recenzenta pochodzą ze skompilowanego podglądu, a w `thesis.md` pisarz **nadal musi używać wyłącznie wskaźników** `\ref_ast` / `\ref_csv` / `\ref_lit` (lub opisu słownego, gdy danej liczby nie ma we wskaźnikach).
3. **`module_critic_guard.md` — łamanie własnego zakazu usuwania obiecanych nazw (`03`, krok 5):**
   - Mimo zasady w linii 18 (*„no promised name is renamed or removed”*), krytyk w `03` (`config.py`) w polu `fix` nakazał: *„Remove `GOAL: tuple[int, int] = (31, 31)`”*. `plan_module` usunął `GOAL` i w kroku 6 dostał blokadę harnessu `the outline promises GOAL from this module`. Schemat `fix` w `module_critic_guard.md` powinien przypominać, że jeśli obiecana nazwa jest błędna, `fix` musi brzmieć *„keep `<NAME>` in this sketch as promised, or escalate to outline”*, nigdy *„Remove `<NAME>`”*.
4. **`seed_writer.md` i `plan_module.md` — brakujące reguły formatu JSON:**
   - W `seed_writer.md` brakuje ostrzeżenia o podwajaniu backslashy LaTeX wewnątrz napisów JSON (`\\boldsymbol`, `\\bar`, `\\begin`, `\\times`, `\\text`, `\\frac` — pojedyncze `\b`, `\t`, `\f` parser JSON zamienia na znaki sterujące `\x08`, `\x09`, `\x0c`, jak w `V2_2` krok 80; model musiał się tego uczyć dopiero przez ewolucję W4 w kroku 83).
   - W `plan_module.md` przy `constants` warto dopisać wprost, że `value` jest napisem z literałem Pythona (`"(0, 0)"`, `"'results.csv'"`), a `methods[].signature` zaczyna się od nazwy metody bez `Klasa.`.

---

## §XLVI.5. Wdrożone naprawy (H1–H4, P1–P4 oraz ADK Viewer)

1. **H1 (`literal_numbers.py`, `thesis_checks.py`, `evolution.py`):** wycięto bloki matematyczne (`$$...$$`, `$...$`, `\(...\)`, `\[...\]`, `\begin{equation|align|gather|multline|flalign|math|displaymath}`) przed skanowaniem `typed_project_numbers` i `literature_numbers_without_pointer`; w `TYPED_PROJECT_NUMBER` dodano cytat zdania (`with_sentences=True`); w `_report_harness_bug` powtarzające się naruszenia prozy (`TYPED_PROJECT_NUMBER`, `LITERATURE_NUMBER`, `ABSTRACT_MISSING`, `FRONT_MATTER_IN_CHAPTER`) są zapisywane jako `REPAIR_STUCK` (`source: "agent"`), nie `HARNESS_BUG_REPORTED`.
2. **H2 (`replan.py`):** `_redesign_due` zwraca `True` tylko wtedy, gdy w `failed` jest co najmniej jeden wierzchołek `code`, `entry` lub `test` — nieudane rozdziały nigdy nie przebudowują zweryfikowanej architektury kodu.
3. **H3 (`builder.py` + `doc_editor.py`):** `_document_context` rozwiązuje numer rozdziału z kotwicy `target_node` (`thesis.md#chN`) przed opisem zadania; `_merge_or_replace_chapter_body` scala częściowe podrozdziały `### N.k` i chroni istniejące podrozdziały, gdy zapis rozdziału zawiera tylko krótki wstęp bez nagłówków `###`.
4. **P1 + P2 + dynamiczny rok (`literature_engine.py`, `inputs.py`, `thesis_review.py`, `step.py`, `thesis_reviewer.md`, `redteam_critic_guard.md`, `agent_texts.py`):** dodano funkcję `current_year()` (przekazywaną do `search_arxiv_only` dla okna `submittedDate` etapu `discoverer`, do `federated_benchmark_prompt` oraz w ładunku `current_year` dla `thesis_reviewer` i `redteam_critic_guard` — bez zaszytego na sztywno roku w promptach); doprecyzowano zamkniętą pulę `literature` / `bib_files` oraz zakaz dyktowania gołych liczb w `fix` i `review_section_task`.
5. **H4 + P3 + P4 (`sketch.py`, `agent_texts.py`, `seed_writer.md`, `plan_module.md`, `module_critic_guard.md`):** zdejmowanie `Klasa.` z sygnatury metody i konwersja listy JSON na krotkę dla `tuple[...]` w `sketch.py`; osobny komunikat błędu JSON dla dokumentów (bez `ast_edits`); reguła podwójnych backslashy LaTeX w JSON w `seed_writer.md`; zakaz usuwania nazw z `module.provides` w `fix` w `module_critic_guard.md`.
6. **ADK Viewer (`viewer/`):** dodano fazę `Obrona i recenzja` (`defense`) oraz pozycje `review` (`review.ts`: audytorzy Gate 3 `code_auditor`, `symbolic_auditor`, `redteam_critic_guard` + osobny `VERDICT` obrony, wszystkie rundy i zdarzenia `thesis_reviewer`, zadania `V<n>_*`), pełną obsługę `implementation_auditor` i `plan_outline` w `redesign.ts`, `evolution_architect` i odrzuceń reguł w `evolution.ts`, etapów planu na żywo od `LLM_CALL_START` (`planStages.ts`), fallback `events.jsonl` w `calls.ts`, wyszukiwanie po agencie/werdykcie/dostawcy oraz filtrowanie zakładki **Agenci** dokładnie po krokach `entry.steps` klikniętej pozycji osi czasu.

---

# §XLVII — 2026-12-01: Audyt XXIX — przebieg 01–04 z 30.11 wieczorem (`cabbage`, `qwen3.8:27b`, commit `91a0066`): błędy harnessu i przeładowane prompty (do decyzji, nic niewdrożone)

Źródła: `adk/workspace/benchmarks/<zadanie>/logs/` (`events.jsonl`, `agent_trace.jsonl`, `tectonic.log`, migawki), piaskownice `_evolved_adk_state/<zadanie>/workspace/`, `scripts/analyze_run.py`, `scripts/task_timeline.py` oraz pomiar rozmiaru każdego pola ładunku z `agent_trace.jsonl` (507 wywołań). Każde ustalenie poniżej potwierdzone w logu i w kodzie; testów nie uruchamiano (audyt bez zmian w kodzie).

## §XLVII.1. Wyniki

| zadanie | status | czas (UTC) | wywołania / min LLM | stan faktyczny | co zatrzymało |
|---|---|---|---|---|---|
| `01_rl_tictactoe` | `COMPLETED` | 18:46–20:17 (91 min) | 171 / 87,9 | kod, testy, `results.csv`, wykresy, 5 rozdziałów, PDF na szablonie PŁ | nic; ale po drodze 10 zadań `FAILED`, 6 przeplanowań, 2 przeprojektowania; `seed_tester` 45 wywołań = 41,7 min, 29 z 44 werdyktów FAIL obciąża testera |
| `02_ml_anomaly_detection` | `COMPLETED_WITH_GAPS` | 20:17–20:45 (28 min) | 60 / 24,9 | o 20:36 cały kod, testy, `results.csv`, wykresy i 5 rozdziałów PASS | PDF w trakcie przebiegu się nie składa (TikZ `below=of` w rozdziale 3, szablon PŁ bez biblioteki `positioning`); `Q1–Q3_PDF` naprawiały rozdział 1 → „AUDYT PLIKÓW SIĘ NIE ZMIENIŁ” |
| `03_graph_pathfinding` | `COMPLETED_WITH_GAPS` | 20:45–22:17 (91 min) | 179 (+3 odrzucone przez proxy) / 89,1 | kod i testy PASS; praca rozbita strukturalnie | `R4_1` zmienił nazwy metod w `results.csv` po napisaniu pracy → 8 martwych `\ref_csv`; 3 naprawy rozdziału 4 przekroczyły okno 65 536 tokenów; `Q3/Q4_CRITIC` ślepe → stop |
| `04_federated_learning` | `COMPLETED_WITH_GAPS` | 22:17–22:53 (36 min) | 94 / 34,0 | kod, testy, wyniki PASS | `\mu = \ref_ast{…}` w prozie (`Missing $ inserted`); `Q1–Q4_PDF` ślepe (cel `thesis.md` bez rozdziału), praca skurczyła się z 28 899 do 21 035 zn.; w wynikach brak `thesis.pdf` |

**Wniosek:** kod rzeczywiście dochodzi do końca we wszystkich czterech zadaniach. Wszystkie trzy porażki to końcówka: skład PDF i wskaźniki w pracy. Każdą zamknęły błędy harnessu (H1, H2, H4, H8, H10, H12), a prompty je wzmacniały (Q1, Q2). Sam model nie był tu przyczyną: kilka razy poprawnie odpowiedział, że zadanie jest niewykonalne (`{"error": "…I need to see the full text…"}`).

---

## §XLVII.2. Błędy harnessu — końcówka (PDF i praca)

### H1. `pdf_error_location` nigdy nie działa w trakcie przebiegu
- `factual_audit._TEX_ERROR = r"(thesis\.compiled\.tex):(\d+):\s*(.+)"`, a `_pdf_failure_report` kompiluje `thesis.tex` (`build_latex_source` → `compile_latex_to_pdf(tex_path)`). Tectonic pisze `error: thesis.tex:108: Missing $ inserted` (04, `_evolved_adk_state/04_federated_learning/workspace/logs/tectonic.log:15`). Regex nie pasuje, więc w raporcie nie ma `thesis.md#chN`, a `generations._tasks_from_audit` daje `target_node = "thesis.md"`.
- Poprawka §XLII.3.3 działa więc tylko przy publikacji (tam plik nazywa się `thesis.compiled.tex`). Sprawdzić, czy test z §XLII używa nazwy `thesis.compiled.tex`, czyli nie odtwarza ścieżki z przebiegu.
- Skutek: 02 — 3 próby na ślepo, 04 — 4, 03 — 2.

### H2. Zadanie na `thesis.md` bez `#chN` = ślepy pisarz, a bramka zapisu przyjmuje nadpisanie całej pracy
- `_resolve_target_node("thesis.md")` → `thesis.md#ch1`. 02: `Q1–Q3_PDF` (kroki 48, 53, 57) wszystkie na rozdział 1; `chapter` = „Wprowadzenie”, `existing_content` = 4076 zn. (sam spis nagłówków). TikZ z rozdziału 3 nigdy nie trafił do ładunku.
- 03 `Q2_PDF`, krok 105: pisarz odpowiada `{"error": "The requested target file 'thesis.md' was not found in the available context… I need to see the full text of the document…"}`. Po odrzuceniu formatu (krok 106) zwraca `files[{filename: "thesis.md", content: <cały dokument LaTeX z \title, \author, \begin{abstract}, \section>}]` i bramka to zapisuje. Praca: **29 081 zn. / 11 nagłówków `##` → 12 403 zn. / 0 nagłówków** (migawki `017_Q1_PDF.zip` → `018_Q2_PDF.zip`). Stąd w końcowej pracy 03: preambuła IEEE przed rozdziałem 1, pusty rozdział 2, `## \subsection{2.1 …}` na końcu, a przy publikacji `\section{\subsection{…}}` (`thesis.compiled.tex:290`, PDF się nie składa).
- 04: `Q1–Q4_PDF` skurczyły pracę z 28 899 do 21 035 zn.
- Opis `agent_texts.pdf_task`: „Fix thesis.md **and the code** so that LaTeX builds” — pisarz nie może edytować kodu. Do tego 4000 zn. ogona logu, w którym linia `!`/`error:` jest na samym końcu, za ~50 ostrzeżeniami `Citation … undefined` (te są niegroźne: bibliografia dochodzi w drugim przebiegu tectonic).
- Propozycja: (1) regex `thesis(?:\.compiled)?\.tex`; (2) zadanie PDF bez ustalonego rozdziału dostaje rozdział z numeru linii (licząc nagłówki — `pdf_error_location` już to robi), a gdy się nie da — fragment `.tex` wokół linii zamiast spisu treści; (3) forma `files` dla `thesis.md` odrzucana, gdy zapis gubi zaplanowany rozdział (albo zawsze — pisarz ma formy A/B); (4) w opisie zadania PDF tylko linia błędu i 3 linie kontekstu, bez „and the code”.

### H3. Kompilacja PDF w trakcie przebiegu ≠ kompilacja przy publikacji; po cichu inny szablon
- W trakcie: `thesis.tex` z surowego `thesis.md`. Wskaźniki nie są rozwiązywane, `_sanitize_unresolved_latex_tags` zamienia je na nazwy: `\texttt{NUM\_CLIENTS}`, `\texttt{value}`, `\texttt{pct}`, `\texttt{std\_dev}` (04, `workspace/thesis.tex:136, 143`). Przy publikacji: `compile_symbolic_references`, czyli wartości. To dwa różne dokumenty: błąd zależny od wartości wyjdzie dopiero przy publikacji, a błąd w treści wskaźnika — tylko w trakcie przebiegu.
- `output_bundle.py:89–96`: gdy szablon zadania się nie składa, publikacja **po cichu przełącza na IEEEtran**. 02 (`template_name: thesis_plodz`, praca inżynierska) wyszło jako artykuł konferencyjny IEEE (`02_ml_anomaly_detection/thesis/thesis.tex:1`), bez żadnego śladu w podsumowaniu.
- 03: końcowa kompilacja padła, a w wynikach leży `thesis.pdf` z 21:45 UTC, czyli sprzed końca przebiegu (22:17), który nie odpowiada końcowej `thesis.md`. 04: brak `thesis.pdf`.
- Propozycja: jedna funkcja składu dla obu ścieżek (wskaźniki rozwiązane, szablon z blueprintu); zamiast fallbacku IEEE — luka w raporcie; nie kopiować starego PDF.

### H4. Szablon PŁ ładuje `tikz` bez `positioning`, a prompt pisarza zaleca diagram TikZ
- `templates/thesis_plodz/ThesisPLodz.cls:65` → `\RequirePackage{tikz}`; `\usetikzlibrary{positioning}` jest tylko w szablonie ogólnym (`template_manager.py:402`) i w `templates/paper_ieee/template.tex:13`. `seed_writer.md` §2 i §4 każą rysować diagram metody w TikZ, a model naturalnie pisze `below=of`.
- 02: `! Package PGF Math Error: Unknown function 'of'` (`l.93 \node (split) [below=of input]`).
- Propozycja: `\usetikzlibrary{positioning,arrows.meta,shapes.geometric}` w preambule PŁ (`template_manager.py`, gałąź `thesis_plodz`).

### H5. Wskaźnik do elementu listy nie istnieje → `TYPED_PROJECT_NUMBER` niespełnialne; fałszywe trafienia małych liczb
- `literal_numbers.typed_project_numbers` traktuje każdy element stałej-listy jako wartość projektu, a `ref_compiler._replace_ast` podstawia tylko całą stałą.
- 03: `WEIGHTS = [1.0, 1.5, 2.0]` → „w=1.5”, „wagami 1.5 i 2.0”, „w ≤ 2.0” odrzucone w 8 werdyktach (T9, T13 ×2, Gate 3 po D2_1 ×5, rozdziały 1, 5, 6, 7, 8). Podpowiedź `(= \ref_ast{config.py:WEIGHTS})` wstawiłaby całą listę; `remediation_planner` przepisał ją dosłownie do zadania (`GATE_3_FIX_5_FIX_1`).
- 01: `SEEDS = [0, 1, 2, 3, 4]` → „każda komórka przyjmuje wartość 0 (pole puste), 1 (…), 2 (…)” i „rozmiar 3x3” odrzucone jako `SEEDS` (T17, V1_3). `_PLAIN = {0.0, 1.0}`.
- Propozycja: (a) `\ref_ast{plik:NAZWA[i]}` w `ref_compiler` i w podpowiedzi; (b) elementy list ziaren (`SEED*`) i małe liczby całkowite z list (< 10) nie są wartościami projektu.

### H6. Ostrzeżenia Gate 3 trafiają do planera napraw, a jego zadania kodowe idą do pisarza
- 03, krok 92 (`GATE_3_FIX_5`): `issues` = tylko `TYPED_PROJECT_NUMBER`, `warnings` = nieużywane stałe `figures.py`, `F841` w `tests/test_core.py`. `remediation_planner` dostaje cały raport (`error_report` z `warnings`) i robi z ostrzeżeń zadania („Fix linting errors (F841) in `tests/test_core.py`”, „Clean up `figures.py`”). To jest sprzeczne z §XI B0: uwagi audytorów to `warnings`, nigdy nie idą do naprawy.
- `generations._pointer_fix_is_writers` zwraca True (wszystkie `issues` to ustalenia wskaźników, raport o `thesis.md`) i kieruje **każde** zadanie chirurgiczne do pisarza na `thesis.md`. `REPAIR_RETARGETED` (§XLII.3.6) się nie odpala (0 zdarzeń w 4 przebiegach), bo gałąź wskaźników w `repair.py:406` jest sprawdzana pierwsza. Pisarz 4× odpowiedział `{"error": …}` (kroki 94–97), a bramka policzyła to jako zły format.
- Propozycja: do `remediation_planner` tylko `issues`; `_pointer_fix_is_writers` dotyczy tylko zadania, którego opis jest o tekście lub wskaźniku (`_ABOUT_THE_TEXT`).

### H7. Atrybucja: błędy pracy przypisane `seed_coder`
- 03: werdykty `FAIL agent=seed_coder file=thesis.md` (D2_1 ×5 o 21:16–21:25, R4_1 ×6 o 21:54–22:10); raport Gate 3: `failed_task_id: D2_1`, `failed_node: figures.py`, `failed_agent: seed_coder`, `failed_file: thesis.md`. Winny agent pochodzi z ostatniego zadania kodu, a nie z pliku, w którym jest błąd. Skutek: liczniki porażek i ewolucja trafiają w złego agenta.
- Propozycja: `failed_agent` z winnego pliku (`thesis.md` → `seed_writer`).

### H8. Okno kontekstu: `results.comparisons` rośnie kwadratowo, brak budżetu ładunku
- `writer_context.writer_material` liczy porównanie każdej pary metod na każdej metryce. 03 po `R4_1`: 108 wierszy (15,7 tys. zn.) + **2322 porównania (351,6 tys. zn.)**, więc ładunek pisarza miał 367 tys. zn. Proxy: `This model's maximum context length is 65536 tokens…` (kroki 154, 160, 165: `GATE_3_FIX_2_FIX_2`, `GATE_3_FIX_3_FIX_2`, `GATE_3_FIX_4_FIX`, rozdział 4). To były dokładnie te naprawy, które miały usunąć martwe `\ref_csv`.
- Harness nie mierzy ładunku przed wysłaniem: wysyła, proxy odrzuca, a przebieg traci rundę naprawy.
- Propozycja: porównania tylko z metodą bazową (`baseline_comparison`) albo top-k na metrykę; budżet znaków ładunku per agent (`_fit_items` już jest) z wpisem `PAYLOAD_TRIMMED` do logu.

### H9. Kontrakt `results.csv` (jeden wiersz na metodę×metrykę) nie mieści badania z siatką parametrów — do decyzji
- 03: eksperyment `GRID_SIZES × OBSTACLE_DENSITIES × WEIGHTS`; `T8` i `R2_1`: „results.csv has columns outside the contract: grid_size, density; has several rows for …”. Koder obszedł to, kodując parametry w nazwie metody (`astar_w1.0_size16_dens0.2`). To (a) zepsuło wszystkie wskaźniki pracy napisanej wcześniej (H10), (b) dało 72 „metody” i eksplozję H8, (c) dało wykres z 60 etykietami (`FixedLocator` ValueError w `figures.py`, R4_1).
- Do wyboru: kolumna `setting` (parametry przekroju) i selektor `method+metric@setting`; albo plan wymaga agregacji do jednego wiersza, a przekrój idzie do osobnego pliku tylko na wykresy.

### H10. Zmiana zbioru kluczy `results.csv` po napisaniu pracy nie unieważnia rozdziałów
- 03: praca przeszła Gate 3 i 2 rundy recenzji (do 21:49). Potem przeplanowanie `R4_1` (`experiment.py`) zmieniło nazwy metod i dopiero Gate 3 wykrył 8 martwych wskaźników; potem 6 rund obrony i `Q3/Q4_CRITIC`. §XLII.5 cofa rozdział wyników do pisarza, „gdy zmieni się wniosek”, a tu zmienił się zbiór kluczy, nie wniosek.
- Propozycja: po `DATA_PRODUCED` porównać zbiór `method+metric` z poprzednim; zniknięte klucze cytowane w pracy → zadania pisarza na rozdziały, które je cytują (z nowymi kluczami w `may_cite`), zanim ruszy Gate 3.

### H11. Nagłówki artykułu (`Section III`, `IV.`) nierozpoznawane
- `seed_writer.md` §5 podaje jako kanoniczny `"Section III: <title>"`, a `write_gate._NUMBERED` i `factual_audit._chapter_number` rozpoznają tylko `Rozdział N`, `Chapter N`, `N.`.
- 04: rozdział 4 zapisany jako `## IV. Eksperymenty i wyniki` z `## IV.1`, `## IV.2`, `## IV.3` (H2 zamiast `###`); `_numbered_chapter_title` go nie numeruje, rozdział 5 wstawiono przed nim (końcowa kolejność: 1, 2, 3, 5, IV, IV.1–IV.3), a audyt uznał rozdział 4 za obecny po tytule. 03: `## V. Wnioski` obok `## Rozdział 5: Wnioski`; 04: `### V. Wnioski` wewnątrz rozdziału 5.
- Propozycja: `_chapter_number` i `_NUMBERED` rozpoznają `Section N` i rzymskie `IV.`; nagłówek `## N.k` / `## IV.k` (podrozdział) zapisywany jako `###`.

### H12. Kontrola „matematyka poza `$`” nie zna liter greckich ani operatorów
- `ref_compiler` (`bare_math`) sprawdza tylko `\mathbf … \binom`. 04: `\mu = \ref_ast{params.py:MU_FEDPROX}` w prozie przeszło weryfikację rozdziału i padło dopiero w PDF. Prompt do tego popycha (Q2).
- Propozycja: dodać `\alpha … \omega`, `\Gamma … \Omega`, `\le`, `\ge`, `\cdot`, `\times`, `\infty`, `\approx`, `\in`.

## §XLVII.3. Błędy harnessu — budowa i przeplanowanie

### H13. Opis zadania przeplanowania = rozumowanie modelu, wysyłane dwa razy
- `task_planner` wpisuje w `description` całe rozumowanie („Wait, the code says… No, it's in the else block…”): 01 `R1_3` ma 13 158 zn. Harness dokłada `planned_description` (12 344 zn.) do `task` w ładunku testera, więc pole `task` ma 25 839 zn. (krok 73). `replan.py:180` usuwa `planned_description` tylko w widoku dla planera, nie w ładunku budowniczego.
- Ten sam opis zalecał osłabienie testu („removing the strict Q-table equality assertion”), zamiast naprawić `trainer.py`, który w pętli przestawia globalne `random.seed(seed + episode_count)`.
- Propozycja: limit długości `description` (prompt + przycięcie kodem); `planned_description` poza ładunkiem agentów.

### H14. Wywołanie metody na parametrze spoza interfejsu nie jest łapane w planie
- 01: `evaluator.evaluate_agents` woła `agent.select_action(...)`, którego nie ma w interfejsach `QLearningAgent` ani `RandomAgent` (D1_9, D2_5, D2_6 — 7 werdyktów FAIL). Naprawa `D2_5_FIX1` dodająca metodę została słusznie odrzucona przez σ („the planned interface of this module does not declare it”), więc pętla nie miała wyjścia poza przeplanowaniem.
- Propozycja: `code_violations` sprawdza wywołania metod na parametrach adnotowanych zaplanowaną klasą (a przy braku adnotacji — wymóg adnotacji w `plan_module`).

### H15. Drobne
- `benchmark_summary.json`: `total_prompt_tokens = 0` dla `cabbage` (proxy nie oddaje `prompt_eval_count`); `replan_count` 01 = 43 przy 6 zdarzeniach `REPLANNED` (licznik liczy co innego, niż mówi nazwa).
- `factual_audit.json.files` zawiera `.ruff_cache/*` i `logs/snapshots/*.zip`.
- `harness_process.log` zawiera pełne treści plików (`thesis.tex`, `thesis.md`, kod) w wielu wpisach.

---

## §XLVII.4. Prompty i ładunki — co jest przeładowane, czego brakuje

**Pomiar (mediana / maks. znaków ładunku, bez promptu systemowego; 4 przebiegi):**

| agent | n | mediana | maks. | największe pola (mediana) |
|---|---|---|---|---|
| `redteam_critic_guard` | 33 | 92 270 | 130 167 | `compiled_docs` 40 274, `code_files` 25 432, `literature` 8 882, `bib_files` 7 137 |
| `thesis_reviewer` | 4 | 39 590 | 48 767 | `thesis` 32 525, `literature` 5 856 |
| `seed_writer` | 80 | 28 582 | **432 718** | `papers` 11 944 (maks. 39 549), `method_concepts` 9 341, `references` 4 357, `results` 2 515 (maks. **367 329**) |
| `task_planner` | 13 | 28 289 | 54 296 | `repair_dossier` 15 871 (maks. 42 470), `current_plan` 9 833 |
| `code_auditor` | 33 | 26 310 | 48 176 | `code_files` 25 432 |
| `plan_critic_guard` | 14 | 16 381 | 18 376 | `interfaces` 9 733, `outline` 4 085 |
| `seed_tester` | 70 | 13 457 | 45 772 | `rejected_answer` 7 276 (maks. 22 160), `task` 1 866 (maks. 25 839) |
| `symbolic_auditor` | 33 | 11 273 | 21 518 | `bib_files` 7 137 |
| `seed_coder` | 80 | 10 160 | 23 472 | `rejected_answer` 5 114, `specification` 1 721 |
| `plan_module` / `module_critic_guard` | 48 / 40 | ~8 500 | ~15 900 | `outline` 4 064, `user_prompt` 1 499 |

Prompty systemowe: `plan_outline.md` 13,5 tys. zn., `seed_writer.md` 11,6 tys., `seed_coder.md` 9,4 tys., reszta 1,5–8 tys. Same prompty nie są problemem; problemem są ładunki.

### Za dużo
- **P1. `seed_writer.papers` w naprawach.** Karty artykułów idą do każdego zadania rozdziałów wstępu i literatury, także do napraw PDF i recenzji: 02 `Q1–Q3_PDF` dostały po 39,5 tys. zn. kart, żeby poprawić jedną linię TikZ. `references` (4–9,5 tys.) dubluje `available_citation_keys`. Propozycja: zadania naprawcze (`Q*`, `GATE_3_FIX*`, `*_FIX*`) bez `papers`, chyba że ustalenie dotyczy `\ref_lit`/`\cite`; `available_citation_keys` usunąć (klucze są w `references`).
- **P2. `redteam_critic_guard`: mediana 92 tys. zn. (~25 tys. tokenów), uruchamiany przy każdej próbie Gate 3.** 03: 19 wywołań = 21,3 min, czyli 24% czasu LLM tego zadania. `literature` i `bib_files` to te same prace dwa razy; pełne `code_files` dla krytyka pracy. Propozycja: bez `bib_files`; zamiast `code_files` interfejsy i `test_report`; jedno wywołanie na wersję pracy (odcisk `thesis.md` + `results.csv`), nie na próbę.
- **P3. `code_auditor`: 33 × ~25 tys. zn. pełnego kodu, a wynik to wyłącznie `warnings`** (§XI B0), które w dodatku wyciekają do napraw (H6). Propozycja: jedno wywołanie na wersję kodu (odcisk plików), w Gate 3 pominąć, gdy kod się nie zmienił.
- **P4. `symbolic_auditor`: `bib_files` 7–15 tys. zn. w każdym wywołaniu**; 03: 19 wywołań / 4,7 min, wynik = `warnings`. To samo co P3.
- **P5. `task_planner.repair_dossier` 16–42 tys. zn.** plus `current_plan` 10–12 tys. — do przycięcia razem z H13.
- **P6. `rejected_answer` w całości** (tester do 22 tys., koder do 12 tys.) — wystarczy błąd i fragment, którego dotyczy.
- **P7. `user_prompt` (~1,5 tys. zn.) w każdym z 507 wywołań**, także krytyka modułu i audytorów. Niski priorytet.

### Za mało albo sprzeczne
- **Q1. Język artykułu.** `seed_writer.md` l. 3: „in Polish for a thesis and in English for a paper”; §5: „Formal impersonal Polish” bez wyjątku, a wzorce wszędzie po polsku (`Rozdział`, `Rysunek~`, `Tabela~`). `planned_chapters` artykułu 04 ma polskie tytuły. Skutek: 03 (IEEE) w całości po polsku, 04 — rozdział 1 po angielsku, 2–5 po polsku. Propozycja: pole `language` w ładunku z `thesis_type`, §5 i wzorce warunkowo; `plan_outline` daje tytuły w języku pracy.
- **Q2. Wskaźnik a matematyka.** „never put a pointer inside `$...$`” bez poprawnego wzorca → `\mu = \ref_ast{…}` w prozie (04, H12). Dopisać wzorzec: `$\mu$ = \ref_ast{…}` (symbol w `$`, wskaźnik poza).
- **Q3. `section_title` „Section III: <title>”** (§5) — niezgodne z harnessem (H11). Albo usunąć z promptu, albo wdrożyć H11.
- **Q4. Wartość z listy.** Pisarz nie wie, jak nazwać jedną wagę z `WEIGHTS` (H5). Dopisać: wartość z listy słownie („najmniejsza/pośrednia/największa waga”) albo `\ref_ast{plik:NAZWA[i]}` po wdrożeniu H5.
- **Q5. Brak formy „nie da się”.** Pisarz 5× odpowiedział `{"error": …}` (03), bo zadanie było o kodzie albo nie widział tekstu; bramka liczy to jako zły format i zużywa naprawy. Propozycja: forma `{"cannot": "<powód>"}`, którą harness loguje jako sygnał złego celu (`TASK_MISROUTED`) i przekierowuje, a nie traktuje jako porażkę pisarza.
- **Q6. Kształt `abstract`.** 03 `V2_4`: `{pl, en, keywords_pl, keywords_en}` zwrócone na najwyższym poziomie i odrzucone. Prompt pokazuje `abstract` jako dopisek do formy, a nie pełny przykład. Dać pełny przykład formy A z `abstract`.
- **Q7. `plan_module.md` — stany brzegowe w docstringach** (miękka wskazówka, bez blokady). 01: docstring `get_valid_actions` nie mówi, co zwraca po zakończonej grze, a `evaluate_agents` — czy wynik jest deterministyczny przy danym ziarnie. Tester zakłada `[]` i powtarzalność, koder robi inaczej, harness obwinia test (moduł `verified`): 9 + 7 nieudanych napraw testów. Dopisać: docstring metody stanu mówi, co zwraca w stanie końcowym i pustym, a funkcja z ziarnem — czy jej wynik jest powtarzalny.
- **Q8. `task_planner.md`** — brak limitu długości `description`, zakazu rozumowania w nim i zakazu osłabiania asercji testu, gdy test sprawdza obietnicę z docstringu (H13).

---

## §XLVII.5. Proponowana kolejność napraw (do decyzji)

1. **H1 + H2** (lokalizator PDF w trakcie przebiegu, ślepy pisarz, zakaz nadpisania całej pracy, krótki opis zadania PDF) — zamyka bezpośrednią przyczynę 02 i 04 i rozbicia 03.
2. **H4 + H12 + Q2** (`positioning` w szablonie PŁ, litery greckie w `bare_math`, wzorzec „symbol w `$`, wskaźnik poza”).
3. **H8 + P1–P4** (budżet ładunku, porównania tylko z bazą, audytorzy raz na wersję) — zamyka 03 i skraca Gate 3.
4. **H6 + H7 + Q5** (ostrzeżenia nie idą do napraw, atrybucja z winnego pliku, forma „nie da się”).
5. **H10**, potem decyzja w **H9** (zmiana kluczy wyników → rozdziały; kontrakt dla siatki parametrów).
6. **H5, H11, H3** (wskaźniki do elementów listy, nagłówki artykułu, jeden skład PDF bez cichego fallbacku IEEE).
7. **H13, H14, Q1, Q3, Q4, Q6–Q8** (prompty i walidacja planu).

## §XLVII.6. Wdrożone — to, co bezsprzeczne (2026-12-01, decyzja użytkownika; testy 610/610, ruff czysty; bez przebiegu na żywo)

Kod:
- **H1** `factual_audit`: `_TEX_ERROR` rozpoznaje `thesis.tex` i `thesis.compiled.tex` i czyta ten plik, który nazywa log. Rozdziały liczone po `\chapter`, gdy szablon go ma (praca), a po `\section` tylko w artykule. Wcześniej w szablonie PŁ podrozdziały `###` (= `\section`) przesuwały numer rozdziału.
- **H2** `write_gate._chapters_lost`: zapis całego `thesis.md` (forma `files`), który gubi istniejący rozdział `## `, jest odrzucany (`agent_texts.thesis_rewrite_drops_chapters`). Opis zadania PDF (`agent_texts.pdf_task`) już nie mówi „and the code”, a zamiast 4000 zn. ogona logu niesie blok błędu `!` / `error:` (`factual_audit._error_excerpt`).
- **H4** `template_manager` (szablon PŁ): `\usetikzlibrary{positioning,arrows.meta,shapes.geometric}`.
- **H6** `repair._repair_cycle`: `error_report` bez `warnings` (§XI B0).
- **H7** `verification/step.py`: winny plik `.md`/`.tex` → agent z `_agent_for_path` (pisarz), a nie agent zadania, za którym szła bramka.
- **H8** `writer_context.results_view`: przy więcej niż `COMPARE_ALL_UP_TO = 6` metodach na metrykę porównywani są tylko sąsiedzi według wartości (n − 1 porównań zamiast n(n − 1)/2).
- **H11** `factual_audit._chapter_number`, `doc_editor._extract_canonical_chapter_num` / `_extract_subsection_nums`, `write_gate._NUMBERED` / `_numbered_chapter_title`: rozpoznają `Section III`, rzymskie `IV.` (rozdział) i `IV.1` (podrozdział rozdziału 4); tytuł opakowany w `\subsection{…}` jest odpakowywany.
- **H12** `ref_compiler` (`bare_math`): litery greckie, `\le`, `\ge`, `\neq`, `\approx`, `\cdot`, `\times`, `\infty`, `\partial`, `\nabla`.
- **H13** `builder`: `planned_description` i `results_base_description` nie trafiają do ładunku agenta.
- **P1** `builder`: zadania naprawcze (`*_FIX*`, `Q<n>_*`, `GATE_3*`) bez `papers`, chyba że opis dotyczy literatury (`\ref_lit`, `\cite`, `LITERATURE_NUMBER`, „citation”, „paper”).

Prompty:
- `seed_writer.md`: język według `thesis_type` (artykuł po angielsku, także przy polskich tytułach planu) (Q1); wzorzec `$\mu$ = \ref_ast{…}` i zakaz komend matematycznych poza `$` (Q2); wartość z listy podawana słownie (Q4); pełny przykład odpowiedzi z `abstract` (Q6); opis porównań sąsiadów.
- `plan_module.md`: przypadek brzegowy „wywołanie po zakończeniu gry lub epizodu” i powtarzalność funkcji z ziarnem (Q7, miękka wskazówka).
- `task_planner.md`: `description` ≤ ~800 zn., bez rozumowania; testu sprawdzającego obietnicę interfejsu się nie osłabia; tytuły rozdziałów jak w `planned_chapters` (było: „zawsze po polsku”) (Q8).
- `plan_outline.md`: tytuły rozdziałów w języku dokumentu (Q1).

Testy: `tests/documents/test_thesis_end_of_run.py` (7).

Nie wdrożone, bo wymagają decyzji: H3 (jeden skład PDF, cichy fallback IEEE), H5 (wskaźnik `NAZWA[i]`, wykluczenie list ziaren), H9 (kontrakt `results.csv` dla siatki parametrów), H10 (zmiana kluczy wyników → rozdziały), H14 (wywołania metod na parametrach), P2–P4 (audytorzy raz na wersję), P5–P7, Q5 (forma „nie da się”). Druga połowa H6 (kolejność gałęzi w `repair.py:406`, `_pointer_fix_is_writers` przed `REPAIR_RETARGETED`) też zostaje: zmiana cofnęłaby poprawkę z 24.11 (`Column … not found` → `experiment.py`). Bez `warnings` w raporcie zadania kodowe przy samych ustaleniach wskaźników nie powinny już powstawać.
Limit 400 linii: `write_gate.py` 422 (przed zmianą 404), `verification/step.py` 539, `recovery/repair.py` 454 — oba były ponad limitem wcześniej. Podział: §XLVIII.

---

# §XLVIII — 2026-12-01: podział trzech plików ponad limitem i mocki z przebiegu 30.11 v2 (wdrożone; testy 614/614, ruff czysty)

## §XLVIII.1. Podział (kod przeniesiony bez zmian, nowe mixiny dziedziczone przez stare — `orchestrator.py` bez zmian)

| plik | było | jest | wydzielone |
|---|---|---|---|
| `building/write_gate.py` | 422 | 335 | `building/document_write.py` (107): `DocumentWriteMixin._apply_document_output` (sekcje pisarza i badaczy, streszczenie), `_numbered_chapter_title`, `_chapters_lost`, `_NUMBERED`, `_LATEX_HEADING`; `WriteGateMixin(DocumentWriteMixin)` |
| `verification/step.py` | 539 | 328 | `verification/document_audit.py` (205): `DocumentAuditMixin._audit_documents` (kompilator wskaźników, kontrole tekstu, `symbolic_auditor`, `redteam_critic_guard`), `_send_back_chapters_with`, `_own_chapter`, `_chapter_of_pointer`; `verification/verdict.py` (104): `VerdictMixin._blame` → (plik winny, agent), `_supervisor_pass`; `VerificationMixin(DocumentAuditMixin, VerdictMixin)` |
| `recovery/repair.py` | 454 | 326 | `recovery/repair_cycle.py` (145): `RepairCycleMixin._repair_cycle`, `_code_file_of_description`, `_PROSE_FILE`, `_ABOUT_THE_TEXT`; `RepairMixin(RepairCycleMixin)` |

Bloki wycięte skryptem po liniach (bez przepisywania), potem tylko importy. Importy testów przeniesione na `document_write` (`_numbered_chapter_title`, `_chapters_lost`).

## §XLVIII.2. Mocki: błędy z 30.11 v2 w nagranym projekcie 03 (`mocks/recorded_pathfinding.py`)

| błąd | miejsce i kolejność | skąd | dowód złapania (`EVIDENCE`) |
|---|---|---|---|
| `writer_math_outside_dollar` | `thesis.md#ch3`, 2. odpowiedź | 04: `\mu = \ref_ast{…}` w prozie | werdykt rozdziału 3: `Math command outside math mode` (H12) |
| `writer_roman_heading` | `thesis.md#ch4`, 2. odpowiedź | 04: `## IV. Eksperymenty i wyniki` | nowy rodzaj dowodu `not_in_thesis`: w pracy nie ma `## IV.` (H11) |
| `writer_rewrites_whole_thesis` | `thesis.md#ch5`, 2. odpowiedź | 03: `Q2_PDF` zastąpił 11 rozdziałów dokumentem LaTeX | `BUILDER_ANSWER_REJECTED`: `dropped chapter(s) 1, 2, 3` (H2) |

Nowe zmiany w `mocks/mistakes.py`: `chapter_titled`, `whole_document`; `recorded._writer` przepuszcza odpowiedź innego kształtu (`files`). `LEFTOVERS` 03: `\omega`, `\IEEEpeerreviewmaketitle`, `## IV.`.
**Kontrpróba:** z wyłączonymi poprawkami (H2: `raise`, H12: `omega` w wyrażeniu, H11: obie warstwy, `document_write` i `doc_editor`) odpowiednie testy e2e padają; z poprawkami przechodzą. Przy wyłączonej tylko jednej warstwie H11 dowód przechodzi, bo `doc_editor` sam rozpoznaje `IV.` jako rozdział 4.

## §XLVIII.3. Testy jednostkowe dopisane

- `tests/verification/test_culprit_attribution.py`: `test_the_repair_planner_never_sees_the_warnings` (H6) i asercja `failed_agent == "seed_writer"` dla ustalenia w pracy na obronie (H7).
- H8 (porównania sąsiadów) i P1/H13 (ładunek) pokryte tylko testami jednostkowymi §XLVII.6 / bez testu ładunku; w mocku nie ma projektu z > 6 metodami.

---

# §XLIX — 2026-12-01: dlaczego żaden agent nie został podzielony — i naprawa (wdrożone; testy 617/617, ruff czysty)

## §XLIX.1. Diagnoza (przebiegi 01–04 z 30.11)

Architekt ewolucji był wołany 8 razy i 8 razy odpowiedział `MUTATE_AGENT` (3 reguły weszły, 5 odrzuciła bramka). Kod podziału (`SPLIT_AGENT` → `agent_splitter.split_agent` → przepisanie kolejki, routing po `roles`) działał i miał testy; podziału nie było z czterech powodów:
1. 5 z 8 wywołań to wzorce krytyka planowania (`plan_module`): prompt każe wtedy `MUTATE_AGENT`, a planiści nie są w rejestrze (podział rzuciłby `KeyError`). Zostaje tak świadomie: etapy planowania nie mają ról zadań, więc nie ma czego dzielić.
2. Kryterium podziału w prompcie („porażki skupiają się na części ról, a pozostałe agent robi dobrze”) było **niesprawdzalne**: `pattern.roles` zawierało tylko role zadań nieudanych.
3. Wzorzec to ta sama kategoria błędu tego samego agenta, a prompt mówił „reguła, gdy ten sam sposób pracy zawodzi” — więc wszystko ciągnęło do mutacji; do tego `MUTATE_AGENT` stał pierwszy i był domyślny.
4. Koder i tester miały za grube role (`module`/`experiment`, `test`); moduł wykresów — źródło większości porażek kodu 02–04 z 30.11 (`MAGIC_NUMBER`, etykiety osi) — dzielił rolę `module` z kodem metody.

Bramka reguł (`agent_mutator.rule_rejection_reason`) odrzucała dobre reguły: słowo `docstring` w `_HARNESS_TOPICS` (2 reguły `plan_module` — docstring to jego kontrakt, harness go nie sprawdza); nazwa wyjątku w uzasadnieniu „because …” (reguła `seed_coder`); oraz zaszyta w bazowych promptach `seed_coder`/`seed_writer` ogólnikowa reguła („Always preserve AST signature compatibility and symbolic pointer validity”) — o tym, czego pilnuje harness, a blokująca każdą regułę pisarza o wskaźnikach jako parafrazę.

## §XLIX.2. Wdrożone

- `recovery/repair.py`: `pattern.role_record` — każda rola `failed_agent` w przebiegu z wynikami zadań (`first_try`, `after_repair`, `failed`; `_role_record`).
- `run/routing._task_role`: zadeklarowany moduł wykresów (`R:run.plots`) ma rolę `figures`.
- `agents/evolution/evolution_architect.md`: `role_record` i rola `figures` w wejściach; podział opisany jako odpowiedź na przeładowanie (agent wielu ról niesie w każdym wywołaniu instrukcje i dane wszystkich); kolejność decyzji: `REPORT_HARNESS_BUG` → `SPLIT_AGENT`, gdy `role_record` pokazuje role nieudane obok robionych za pierwszym razem → `MUTATE_AGENT`, gdy agent zawodzi tak samo we wszystkich rolach lub ma jedną; przykład podziału kodera (`module`, `experiment` | `figures`).
- `tools/evolution/agent_mutator.py`: bez `docstring` w `_HARNESS_TOPICS`; objaw (kod błędu, wyjątek, numer linii) liczy się tylko przed „because/ponieważ”.
- `agents/building/seed_coder.md`, `seed_writer.md`: usunięte zaszyte reguły (sekcja `LEARNED RULES` pusta na start).
- `mocks/agents.py`: symulowany architekt dzieli według `role_record` (role nieudane → dziecko `<rola>_specialist`, reszta → `generalist`), zanim zadziała stary podział po liczbie porażek.
- Testy: `test_the_figures_module_is_a_role_and_the_architect_sees_every_role_of_the_agent`, `test_an_agent_that_fails_one_role_and_does_the_others_is_split_by_roles` (decyzja → rejestr → routing `figures` do dziecka), `test_a_planners_rule_about_docstrings_and_a_reason_naming_the_failure_pass`; test konsolidacji reguł dokłada czwartą regułę sam (nie liczy na zaszytą).

## §XLIX.3. Wyciek testu do prawdziwego `adk/` i strażnik

Pierwsza wersja testu podziału działała na `_orch` (prawdziwe `adk/`): zarchiwizowała `seed_coder` w `adk/state/agent_registry.json` i zapisała dwa prompty dzieci w `adk/agents/building/`; inny test zobaczył `seed_coder_generalist`. Przywrócone (`git checkout` rejestru, usunięte pliki), test przeniesiony na `_clone_adk_env`. **Strażnik** `tests/conftest._real_agents_untouched` (autouse): po każdym teście rejestr i zbiór promptów `adk/agents/**/*.md` (z czasami modyfikacji) muszą być nietknięte — kontrpróba (dotknięcie czasu jednego promptu) została złapana.

## §XLIX.4. Do sprawdzenia na żywo

Czy architekt na `qwen3.8:27b` faktycznie wybiera `SPLIT_AGENT` przy `role_record` z koncentracją porażek (najbardziej prawdopodobne: koder z `figures`, pisarz z `experiments`/`conclusions`), i czy dzieci (pełny prompt rodzica + zakres) radzą sobie lepiej. Prompt dziecka jest dziś tak samo długi jak rodzica — węższy jest tylko zakres; jeśli przeładowanie wynika z długości promptu, następnym krokiem byłoby przycinanie sekcji ról, których dziecko nie ma (np. §2 `seed_writer` po rolach).

---

# §L — 2026-12-01: schemat metody w pracy egzekwowany kodem (wdrożone; testy 618/618, ruff czysty)

## §L.1. Diagnoza (prace 01–04 z 30.11)

Żadna z czterech prac nie zawierała schematu (przepływu, architektury). `seed_writer.md` tylko wspominał o diagramie TikZ w rozdziale `method`; nic go nie sprawdzało (por. „kontrakty egzekwowane, nie tylko w prompcie”):
- 01 i 03: pisarz rozdziału metody (`T17`, `V1_3`; `T11`, `V1_3`) nie narysował nic;
- 02: schemat był (`T14`), ale `below=of` bez biblioteki `positioning` w szablonie PŁ zatrzymał PDF (§XLVII H4);
- 04: schemat był (`T17`, migawki `015`–`021`), usunęła go ślepa naprawa PDF `Q1_PDF` (migawka `022`, §XLVII H1/H2).

## §L.2. Wdrożone

- `verification/thesis_checks.diagram_findings` (wołane w `document_audit` obok `abstract_findings`): rozdział o roli `method` ma TikZ w środowisku `figure` z `\caption` i `\label{fig:…}`, do którego tekst odwołuje się `\ref{fig:…}`; inaczej `DIAGRAM_MISSING [thesis.md#chN]` z gotowym wzorcem (`agent_texts.diagram_missing`). Goły `tikzpicture` bez podpisu i etykiety nie wystarcza.
- `agent_texts.done_when_document`: punkt o schemacie dla roli `method` (zadanie = prompt = kontrola).
- `seed_writer.md` §4: schemat w rozdziale `method` jest obowiązkowy i sprawdzany, rysowany z `method_concepts` (komponenty/kroki i przepływ danych, nie lista plików); załadowane biblioteki.
- `template_manager`: oba szablony ładują `positioning,arrows.meta,shapes.geometric`.
- Mocki: `mocks/agents.with_method_diagram` (pisarz zgodny z promptem dorysowuje schemat w rozdziale `method`, także w nagranych projektach); pisarz scenariusza `default` pisze rozdział, o który go poproszono, pod planowanym tytułem (wcześniej odpisywał rozdział fixture'a bez numeru — niezgodność, której żadna kontrola treści rozdziału 3 nie wymagała); fixture 04 ma TikZ owinięty w `figure` z podpisem, etykietą i odwołaniem.
- Test: `tests/documents/test_thesis_end_of_run.py::test_the_method_chapter_needs_a_diagram_in_a_figure_the_text_refers_to`.

## §L.3. Otwarte

Schemat jest dziś sprawdzany składniowo (figura, podpis, etykieta, odwołanie), nie kompilowany: błąd TikZ wyjdzie dopiero w PDF (teraz z właściwym rozdziałem, §XLVII H1). Kompilacja samego schematu przy zadaniu rozdziału (tectonic na `standalone`) — do decyzji razem z H3 (jeden skład PDF).

---

# §LI — 2026-12-01: H10 przez hipergraf — nowe wyniki sprawdzają wskaźniki zweryfikowanych rozdziałów (wdrożone; testy 620/620, ruff czysty)

## §LI.1. Dlaczego hipergraf nie złapał 03 z 30.11

Worek `N:thesis.md#ch4/5` miał `results.csv` jako C, `R:run` ma `results.csv` jako O, a po `DATA_PRODUCED` działało `_stale_chapters_on_new_conclusions` (§XLII.5). Mimo to po `R4_1` (21:53, nowe nazwy metod `astar_w1.0_size16_dens0.2`) żaden rozdział nie wrócił do pisarza, bo:
1. rozdziały 4 i 5 zweryfikowano ~21:00, zanim eksperyment dał ważne wyniki; `_record_conclusions` zapisał wtedy `self._conclusions(h) or None` = `None`, a `None` znaczyło „nie cytuje wyników” — więc porównanie było/jest nigdy ich nie objęło (`fingerprint` wszystkich worków N w stanie końcowym = `None`);
2. sprawdzane były tylko **wnioski** (kto wyżej), nigdy to, czy **wskaźniki** rozdziału nadal trafiają w istniejące wiersze;
3. odesłanie rozdziału za zepsuty wskaźnik (`_send_back_chapters_with`) działało tylko przy weryfikacji innego rozdziału, a po `R4_1` następna była obrona (Gate 3), która nie odsyła — 6 rund obrony i `Q3/Q4_CRITIC` na ślepo.
Do tego komunikat `Row selector 'x' not found` nie mówił, jakie wiersze są teraz.

## §LI.2. Wdrożone

- `spec_gate._record_conclusions`: odcisk zapisywany także pusty (`""`); rozdział wyników zweryfikowany bez wyników jest porównany z pierwszymi wynikami.
- `spec_gate._stale_chapters_on_broken_pointers` (wołane w `_record_data_produced` po kontroli wniosków): kompilator wskaźników na `thesis.md`; każdy rozdział `verified`/`stale`, którego wskaźnik nie trafia, idzie do `_send_back_chapters_with` → `stale` (`POINTER_BROKEN`) → `schedule._requeue_stale_chapters` przywraca jego zadanie przed obroną.
- `document_audit._send_back_chapters_with`: także rozdział już `stale` (zmienione wnioski w tej samej chwili).
- `schedule._requeue_stale_chapters`: oba powody naraz → najpierw martwe wskaźniki, potem nowe porównania; `agent_texts.results_conclusions_changed(..., pointers_broken=True)` nie mówi wtedy „keep the pointers”.
- `ref_compiler._lookup_csv_value`: rada w ustaleniu — `Closest rows now: <method+metric>, …` (`difflib`), bez bliskich — pierwsze wiersze wyników.
- Testy (`tests/documents/test_thesis_end_of_run.py`): `test_new_results_send_back_a_verified_chapter_whose_pointers_broke_with_the_rows_there_are_now`, `test_a_results_chapter_verified_before_any_results_is_checked_when_they_come`.

## §LI.3. Otwarte

H9 (kontrakt `results.csv` dla siatki parametrów) zostaje do decyzji: §LI sprawia, że zmiana kluczy nie zostaje niezauważona, ale nie zapobiega temu, że koder koduje parametry w nazwie metody. → zrobione w §LII.

---

# §LII — 2026-12-01: H9 — wyniki z ustawieniami (`setting`) obok wiersza zbiorczego (decyzja użytkownika: wariant 2; wdrożone, testy 624/624, ruff czysty)

## §LII.1. Problem

Kontrakt `results.csv` (`method,metric,value` + `std_dev,n_runs`, jeden wiersz na metodę i metrykę) nie miał miejsca na eksperyment, który zmienia warunki (03: `GRID_SIZES` × `OBSTACLE_DENSITIES` × `WEIGHTS`). Koder dopisał kolumny `grid_size, density` → odrzucenie, a **komunikat odrzucenia sam kazał** „a value per setting names the setting in `method`”; stąd `astar_w1.0_size16_dens0.2`, 72 „metody”, martwe wskaźniki, 2322 porównania, wykres z 60 etykietami.

## §LII.2. Kontrakt

- Kolumny `method,metric,value` + opcjonalne `std_dev,n_runs,setting`. **Metoda** = to, co się porównuje (algorytm lub jego wariant: `astar_w1.5`); **warunek** zmieniany przez eksperyment (rozmiar, gęstość, szum) = `setting` `klucz=wartość;klucz=wartość` (bez `:`), nigdy część nazwy metody.
- Z ustawieniami: wiersz na metodę × metrykę × ustawienie **oraz** wiersz z pustym `setting` na metodę × metrykę — wynik zbiorczy (średnia, `std_dev` między ustawieniami, `n_runs` łącznie). Bez ustawień — bez zmian.
- Wskaźnik `\ref_csv{results.csv:<metoda>+<metryka>:value}` = wiersz zbiorczy; `\ref_csv{results.csv:<metoda>+<metryka>@<ustawienie>:value}` = jedno ustawienie (kolejność kluczy dowolna — porównanie po postaci kanonicznej).

## §LII.3. Wdrożone

- `tools/verification/results_format.py` (nowy): `SETTING`, `canonical_setting`, `is_aggregate`, `aggregate_rows`, `row_key`, `split_selector` — jedno miejsce kształtu wyników.
- `building/builder._results_format_problem`: dopuszcza `setting`; powtórzenia liczone po `row_key`; odrzuca ustawienia bez wiersza zbiorczego i ustawienia nie w postaci `klucz=wartość`. `agent_texts.RESULTS_CONTRACT` + `results_format_broken` (nowe pola, rada „warunek → `setting`”, bez starej rady „nazwij metodę ustawieniem”). `DATA_FAILED` loguje początek i koniec długiego błędu (zdarzenie brało tylko 600 ostatnich znaków).
- Wiersze zbiorcze czytają: tabela wyników (`thesis_layout._results_table`), porównania i wnioski (`writer_context.results_view`, `spec_gate._conclusions`), kontrole metryk (`common._result_rows` → `_degenerate_metrics`, `_declared_vs_measured_metrics`). Pisarz dostaje wiersze zbiorcze i do `SETTING_ROWS_SHOWN = 120` wierszy ustawień (z polem `setting`); `may_cite.available_csv_rows` ma cele `metoda+metryka` i `metoda+metryka@ustawienie` (`context._results_targets`).
- `ref_compiler._lookup_csv_value`: `@ustawienie`; bez `@` w pliku z ustawieniami — wiersz zbiorczy (wcześniej pierwszy pasujący, czyli dowolne ustawienie); podpowiedź `Closest rows now` w postaci `row_key`.
- `failure_kinds._RESULTS_FORMAT` wiąże się ze stałą `RESULTS_CONTRACT` (rozpoznawał błąd formatu po zdaniu, którego już nie ma — router modelu przestałby go traktować jako mechaniczny).
- Prompty: `seed_coder.md`, `plan_module.md` (docstring entrypointu mówi, które warunki są zmieniane i klucze `setting`), `plan_outline.md`, `plan_critic_guard.md`, `outline_critic_guard.md`, `task_planner.md`, `seed_writer.md` (wskaźnik `@ustawienie`, wiersze z `setting` w `results.rows`).
- Mock: nagrany 03 — `experiment_conditions_as_columns` (kolumna `grid_size`, jak `T8` z 30.11) w tej samej odpowiedzi co `experiment_duplicate_rows`; dowód: `DATA_FAILED` z „columns outside the contract: grid_size” i „goes into `setting`”.
- Testy: `tests/verification/test_results_with_settings.py` (3); `test_model_tier_routing` sprawdza mechaniczność na komunikacie generowanym przez `agent_texts`, nie na przepisanym tekście.

## §LII.4. Otwarte

- Moduł wykresów nie dostał osobnej wskazówki, jak rysować przekroje z `setting` (czyta `results.csv` jak każdy kod) — do obserwacji w przebiegu 03.
- Pomysł użytkownika na przyszłość: przebudowa typu wyników na rekordy „nazwa, wartość, …” — nie ruszane.
- `ref_compiler.py` ma 490 linii (przed zmianą 476).

---

# §LIII — 2026-12-01: przebieg 01–03 z 1.12 — ciche pominięcia i błędy struktury pracy (S1–S10 wdrożone; testy 638/638, ruff czysty)

## §LIII.1. Diagnoza

- **01** (77 min, 60 cykli, 6 przeplanowań): pierwotne środowisko miało przeciwnika wewnątrz `step`. Przeprojektowanie o 12:16 zdecydowało „usunąć przeciwnika ze środowiska, eksperyment przełącza tury”, ale `experiment.py` dostał status `keep`, więc nikt tego nie napisał: ten sam agent gra X i O, ocena zachłanna jest deterministyczna (200 identycznych partii), `win_rate` 1.0 ± 0. Kontrola metryki zdegenerowanej miała rację, ale `R4_3`, `R5_2`, `R6_2` były zadaniami na `figures.py`, który nie może tego naprawić. Rozdział 4 twierdzi, że przeciwnikiem był gracz losowy (niezgodność tekst ↔ kod, niczym niesprawdzana); wyciek pola `within_spread = false` do prozy.
- **02**: wyniki 0.0 ± 0 dla obu metod przez cały czas (zmieniał się kod, odcisk `R:run` liczony z kodu). (a) `writer_context.results_view` miał `within_spread = bool(spread) and …` → 0 vs 0 to „ensemble > zscore”: pisarz dostał fałszywe porównanie, napisał przewagę metody (złapał to dopiero red team), a odcisk wniosków się nie zmieniał, więc hipergraf nie miał czego odesłać. (b) `_degenerate_metrics` wymagało `n_runs >= 2`; plik bez `n_runs` omijał kontrolę. (c) Gdy wyniki wreszcie się zmieniły (13:45:23), rozdziały 4 i 5 poszły do `stale` poprawnie, ale sekundę później `RUN_STOPPED` (przeplanowanie bez postępu) — opublikowane z tekstem „wszystko zero” przy F1 0.93/0.98.
- **03**: (a) `literal_numbers._NUMBER` brał `8` z „8-connected grid” za `SEEDS = 8` → ~19 nieudanych werdyktów, podział `seed_writer` na fałszywym ustaleniu, ~40 min. (b) `doc_editor.edit_document_section` dopisywał tytuł niebędący rozdziałem planu (`### III. Methodology`, `A. Problem Formulation…`) jako `## {tytuł}` → 15 „rozdziałów”, ustalenia o rozdziałach 9/12/15, `\section{\subsection{III. Methodology}}` zatrzymał XeTeX. (c) `factual_audit._TEX_ERROR` dopasowywał pierwszą linię `thesis.tex:N:`, czyli `warning: … Underfull \hbox` — prawdziwy błąd (linia 164) nie dotarł do pisarza. Do tego `redteam_critic_guard` 15× po ~120k tokenów w pętli `Q*_PDF` (31% czasu LLM).

## §LIII.2. Wdrożone

- **S1** `literal_numbers._NUMBER`: liczba złączona łącznikiem ze słowem (`8-connected`, `2-D`) jest częścią terminu. Koszt: „10-fold” przy `K_FOLDS = 10` też nie zostanie zgłoszone.
- **S2** `factual_audit._TEX_ERROR`: linia zaczynająca się od `warning:` nie jest błędem; zgłaszany jest pierwszy błąd, który zatrzymał kompilację.
- **S3** `document_write._misplaced_section` (+ `agent_texts.section_title_not_planned`): sekcja pisarza musi być rozdziałem planu (po numerze) albo numerowanym podrozdziałem `N.k` rozdziału planu; inaczej odrzucenie całej odpowiedzi z listą dozwolonych tytułów (nic nie zapisane). `_numbered_chapter_title` zdejmuje wiodące `#`. Bez `planned_chapters` brak odniesienia (to łapie `PLAN_WITHOUT_CHAPTERS`). Mock: pisarz w naprawie oddawał nienumerowany tytuł fixture'a (`Tic-Tac-Toe Q-Learning Evaluation`) — teraz zaplanowany tytuł rozdziału, jak w drugiej gałęzi (§L).
- **S4** `writer_context.results_view`: `within_spread = |a − b| <= spread` — równe wartości nigdy nie są „wyższe”.
- **S5** `common._degenerate_metrics`: zwolniony tylko zadeklarowany pojedynczy przebieg (`n_runs = 1`); brak kolumny nie zwalnia.
- **S10** (decyzja użytkownika: „takie wymyślone reguły powinien odrzucać”) `write_gate._reject_undefined_names`: po kontroli σ każdy plik `.py` zapisany przez odpowiedź przechodzi ruff `F821` (stdin, `test_runner.undefined_names`); nazwa nigdy nie zdefiniowana ani nie zaimportowana → odrzucenie całej odpowiedzi (wszystko albo nic), jak błąd składni. Rada: linia importu z jednego źródła prawdy albo stała z interfejsu pliku (D2: harness nic nie wstawia), inaczej „przypisz `NAME = value` na poziomie modułu”. 02 z 1.12: 8× `F821` (`VOTE_RATIO`, `N_AXIS_TREND`, `np`), 01: 6× — każde kosztowało weryfikację i próbę naprawy. `F821` w weryfikacji zostaje jako druga linia obrony. `test_runner.ruff_binary` wydzielone (jedno miejsce szukania ruff). Test: `tests/building/test_what_a_builder_is_shown.py::test_code_with_a_name_it_never_defines_is_not_saved_and_the_answer_says_how_to_fix_it`.
- Przy okazji (nie ruszane): każdy `.py` w `tools/verification` spoza `BUILTIN_VERIFICATION_MODULES` jest uruchamiany jako „promowany walidator” na każdym pliku — `literal_numbers.py` i `results_format.py` też (bez skutku, exit 0).
- Testy: `tests/documents/test_thesis_writing_material.py` (`test_a_number_joined_to_a_word_is_a_term_and_the_same_number_alone_is_a_value`, `test_a_writer_section_must_be_a_planned_chapter_or_a_numbered_subsection`, rozszerzony `test_a_latex_error_is_located_in_its_chapter`), `tests/verification/test_false_verified_guards.py::test_zeros_without_n_runs_are_degenerate_and_equal_values_are_no_comparison`. Wszystkie cztery padają na kodzie sprzed zmiany.

## §LIII.3. Wdrożone (druga tura, decyzja użytkownika: „zrób S6–S9 oraz dodaj mocki”)

- **S6** `replan._replan_failed`: gdy przeplanowanie jest wyczerpane, najpierw `_requeue_stale_chapters` (runda się nie liczy, `progress.pop()`), stop dopiero przy następnym wywołaniu; `generations._next_generation`: rozdziały `stale` przed przebudową kolejki i przed jej zatrzymaniem. `_finalize_with_gaps`: rozdział, który mimo to został `stale` (np. jego zadanie czeka na wierzchołek `failed`), trafia jawnie do braków (`agent_texts.chapter_left_stale`).
- **S7** `verification/step.py`: kontrola metryk zdegenerowanych przy module z `R:run` pomija zadeklarowany moduł `plots` (czyta wyniki, nie może ich zmienić). Ustalenie zostaje przy entrypoincie, modułach metody i obronie.
- **S8** `redesign_rules._kept_but_involved` (w `revision_violations`): (a) `keep` z uzasadnieniem zlecającym pracę (czasownik zmiany na początku albo po „must/should/needs to”), (b) uzasadnienie `change`/`new` wskazujące moduł `keep` (`plik.py` albo „the <stem> module”; sam rdzeń nazwy to zwykłe słowo — wąsko, żeby nie powtórzyć fałszywych alarmów z 03). Wytyczne wracają do projektanta (`REDESIGN_GUIDELINES.problems`).
- **S9** `document_audit._audit_documents`: obrona z deterministycznymi ustaleniami (`ref_errors`) nie woła `redteam_critic_guard` (`skipped: defense_fails`) — jego uwagi i tak są słuchane dopiero po obronie, która przeszła.
- Testy: `tests/hypergraph/test_stale_conclusions.py` (2: zera 0 ± 0 → „≈”, rozdział `stale` przed stopem; `stale` na końcu w brakach), `tests/replanning/test_redesign.py::test_a_kept_module_whose_reason_orders_work_or_is_given_work_by_a_change_is_refused` (z przypadkami, które nie mogą alarmować), `tests/verification/test_verification_scope_and_defense.py::test_the_red_team_is_not_called_while_the_harness_already_fails_the_defense`, rozszerzony `test_culprit_attribution.py::test_metrics_that_measure_nothing_fail_any_module_the_experiment_runs_and_the_defense` (pada bez S7).

## §LIII.4. Mocki — nowe nagrane błędy (każdy pada na harnessie sprzed §LIII)

- `recorded_anomaly`: `coder_undefined_names` (`plots_figure.py`: brak `import pandas as pd` + `FIGURE_RESOLUTION`; dowód: odrzucenie z linią importu i z „assign it at module level”), `experiment_measures_zero` (trzeci krok `experiment_run.py@redesigned`: 0.0 ± 0 bez `n_runs`; dowód: `failed_file` = `experiment_run.py`, nigdy `plots_figure.py`), `writer_unplanned_section` (rozdział 1 pod „A. Szczegóły realizacji”: odrzucenie), `writer_hyphen_term` („sygnał 5-kanałowy” przy `N_CHANNELS = 5`: nigdy `TYPED_PROJECT_NUMBER`), `designer_keeps_with_work` (`recorded._revision`: pierwszy kept moduł z „Update it to …”; dowód: `REDESIGN_GUIDELINES` z „status keep, but its reason asks for work”).
- `recorded_pathfinding`: `writer_heading_marks` (rozdział 1 pod `### Wprowadzenie`; dowód: brak `## #` w pracy, rozdziały w kolejności).
- `mistakes.chapter_title_prefixed`; `test_story_a_recorded_run.Run.holds`: dowody `no_verdict`, `no_failed_file`.
- Sprawdzenie: harness sprzed zmian (`adk/orchestration`, `adk/tools` cofnięte, mocki zostają) → 9 testów historii pada (7 nowych błędów + końcowy stan 02 + kolejność rozdziałów 03). Dowód `no_failed_file plots_figure.py` w przebiegu mocka przechodzi trywialnie (wykresy nie są weryfikowane przy zerowych wynikach) — S7 pilnuje test jednostkowy.

## §LIII.5. Otwarte

- Zgodność opisu metody z kodem (01: „przeciwnikiem był gracz losowy” przy braku przeciwnika) — kod tego nie rozstrzygnie; kandydat: pytanie do audytora przy obronie (uwaga, nie blokada) albo kontrola przez test zachowania zaplanowany w interfejsie (np. „ruch przeciwnika po każdym kroku”).
- `tools/verification/*.py` spoza `BUILTIN_VERIFICATION_MODULES` uruchamiane jako walidatory (`literal_numbers.py`, `results_format.py`).
- Pomysł: S6 dla rozdziałów czekających na wierzchołek `failed` — dziś zostają `stale` i trafiają do braków.

---

# §LIV — 2026-12-02/03: człowiek w pętli i własna praca z viewera (testy 643/643, ruff czysty, viewer 53/53)

## §LIV.1. Decyzje użytkownika

- Pytają dwa źródła: agent dopytujący o temat **i** bramki promotora. Dopytywanie jest opcjonalne — **agent sam decyduje**, czy i o co pytać.
- Bez osobnej zakładki: w panelu „Uruchom / konsola” na Na żywo przełącznik benchmark / własna praca i checkbox „pytaj użytkownika” (dla obu trybów).
- Nazwa folderu własnej pracy: data + słowa tytułu (`2026-12-02_q-learning-kolko-krzyzyk`), edytowalna; zapis w `adk/workspace/experiments/<nazwa>/`.
- Na żywo: zakładki Przegląd → Pytania (badge, historia pytań i odpowiedzi) → Oś czasu (najnowsze na górze) → Hipergraf → Agenci.

## §LIV.2. Wdrożone

- **Kanał** `adk/core/human.py::ask_human`: harness pisze `state/hitl_question.json` (`id`, `asked_by`, `question`, `options`), czeka bez limitu na `hitl_answer.json` z tym samym `id` i opcją z listy (wyjście = zatrzymanie przebiegu); zdarzenia `HUMAN_ASKED`/`HUMAN_ANSWERED`. Testy i mock: `set_human_handler`.
- **Agent** `agents/planning/topic_interviewer.md` (LRM, przed planem): 0–3 pytań zamkniętych, 2–4 opcje, pierwsza = rekomendacja, w języku tematu; pusta lista przy jasnym temacie. Kształt pilnowany kodem (`experiment._questions`: pytanie z < 2 opcjami albo nie-obiekt odpada, duplikaty opcji usuwane). Odpowiedzi → `agent_texts.author_decisions` dopisane do tematu, który czyta planista.
- **Bramki** GATE_1/2/3 (`_check_hitl_gate`) dostają `gate_approval_callback = experiment.gate_by_human` — bez zmian w orkiestratorze; „Wstrzymaj przebieg” = istniejący status `HITL_PAUSED`.
- **Własna praca**: `main.py --experiment <nazwa>` → `experiment_spec` z `experiment.json` → `run_benchmark_suite(specs=…, output_root=experiments)`; `experiment.json` przeżywa kopiowanie wyników. `--ask-human` (`run_benchmark_suite(ask_human=True)`) działa też dla benchmarku; przy wznowieniu wywiad pomijany. `main.py --list-examples` = tematy benchmarków dla okna przykładów.
- **Viewer**: `POST /api/launch` przyjmuje `askHuman` i `thesis`; `GET /api/live/question`, `POST /api/live/answer`; nazwy `RRRR-MM-DD_…` w `TASK_NAME`, źródła `results`/`live` i strumień czytają folder eksperymentów (`fsSource` z dwoma korzeniami, `live.sandboxOf`); oś czasu: pozycje „Pytanie do autora” / „Autor wybrał”; schemat przepływu z węzłem `topic_interviewer`. Szczegóły: `viewer/ARCHITECTURE.md` §9c.
- Testy: `tests/orchestration/test_experiments_with_the_author.py` (definicja → zadanie, odpowiedzi w temacie, jasny temat bez pytań, bramka, kanał plikowy z wątkiem „viewera”); viewer: `experiment.test.ts`, `human.test.ts`, `timeline/human.test.ts`, `launch.test.ts`.
- Sprawdzone na mocku przez API: własna praca (pytanie agenta + GATE_1/2/3 → `COMPLETED`) i benchmark 01 z `--ask-human` (pytanie + GATE_1/2 → `COMPLETED_WITH_GAPS`, jak bez pytań); zrzuty ekranu Na żywo (zakładki, historia pytań, oś czasu, panel).

## §LIV.3. Otwarte

- Wznawianie własnej pracy („Wznów od tego stanu”) i jej historia z commitów — nie ma (wznawianie przyjmuje zadania 01–04).
- Kontekst bramki GATE_1 to cały blueprint — zapisany w pliku pytania, viewer go nie pokazuje.
- `adk/workspace/experiments/` nie jest w `.gitignore` — eksperymenty trafią do commitów jak benchmarki.
- Następny krok: freeze pracy → Overleaf → rewizja (plan w rozmowie z 02.12: eksport z makrami wskaźników i `\uwaga{}`, raport różnic kodem, triage uwag typami recenzenta, wznowienie z rozdziałami autora); do decyzji: format uwag, czy edycja autora przechodzi recenzję.

# §LV — 2026-12-03: praca za krótka — puste strony i rozdział pisany podrozdziałami

## §LV.1. Diagnoza (zgłoszenie użytkownika: „max 20 stron, połowa pusta”)

- 01 z 1.12: 3 836 słów na 31 stronach PDF, ~12 pustych; 02: 4 387 słów na 39 stronach, ~14 pustych.
- Puste strony: `report` z `twoside` i domyślnym `openright` (rozdział od nieparzystej) oraz trzy `\TPL@blankpage` w `\AtBeginDocument` klasy (po stronie tytułowej, po spisie treści, przed numeracją arabską).
- Mało tekstu: jedno zadanie writera = cały rozdział w jednej odpowiedzi (400–1200 słów); plan nie miał podrozdziałów; długości nikt nie mierzy (recenzent dostaje `words_per_chapter` tylko jako podpowiedź). Ucięć odpowiedzi nie było.

## §LV.2. Decyzje użytkownika

- Puste strony: `openany`.
- Egzekwowanie: **tylko struktura** — plan deklaruje podrozdziały, writer pisze po jednym; bez liczenia słów i bez blokad.
- Docelowo: inżynierska 12–15 tys. słów, magisterska 18–22 tys., artykuł 4–5 tys. — jako wskazówka dla planu i krytyka szkicu.

## §LV.3. Co zrobione

- `templates/thesis_plodz/ThesisPLodz.cls`: `\LoadClass[11pt,a4paper,twoside,openany]{report}`; zostaje jedna pusta strona (odwrót karty tytułowej), pozostałe dwie `\TPL@blankpage` usunięte (po spisie treści `\clearpage`). 01 z 1.12 przekompilowane: 31 → 23 strony, bez pustych stron poza odwrotem tytułowej.
- Plan: `planned_chapters[].sections` (`title`, `focus`); `plan_outline.md` podaje długości per typ (~25–35 / 40–50 / 8–12 podrozdziałów), `outline_critic_guard.md` patrzy na pokrycie jako wskazówkę.
- Kod: `outline_violations` odrzuca rozdział z mniej niż `MIN_SECTIONS = 2` podrozdziałami (`texts.outline_chapter_sections`) — sama struktura; `hypergraph/build.py: planned_sections` przenosi je do `N:thesis.md#chN.spec["sections"]`.
- Budowa: `builder._execute_builder_step` — pierwsze napisanie rozdziału z podrozdziałami to jedno wywołanie writera na podrozdział (`texts.write_section_task`: „ONLY section N.k”, przy pierwszym nagłówek rozdziału z wstępem, przy ostatnim to, co rozdział jeszcze winien — diagram metody, abstrakt). Każde wywołanie widzi wcześniejsze podrozdziały w `existing_content`. Zadanie, jego weryfikacja i naprawy zostają na poziomie rozdziału; naprawa (`repair_of` / `_FIX`) to nadal jedna odpowiedź. Wywołanie z odrzuceniem i ponowieniem wydzielone do `_answer_and_write`.
- `seed_writer.md`: długość podrozdziału ~400–600 słów, kontynuacja bez powtórzeń.
- Mocki: plan deklaruje `MOCK_SECTIONS`; writer na podrozdział k>1 odpowiada krótkim `### N.k` (`later_section`), na pierwszy całym rozdziałem — wstrzyknięte błędy nadal docierają do weryfikacji.
- Testy (647/647, ruff czysty): `tests/documents/test_chapters_written_by_section.py` (kontrola planu, sekcje w H, jedno wywołanie na podrozdział w kolejności, naprawa jedną odpowiedzią); fikstury planów z `sections`.

## §LV.4. Otwarte

- Brak przebiegu na żywo z nowym planem — liczba słów do sprawdzenia na prawdziwym modelu (czy qwen pisze ~500 słów na podrozdział).
- Przepisanie nieaktualnego rozdziału podrozdziałami zostawia stare `###` spoza planu, jeśli plan zmienił podrozdziały.

## §LV.5. Pierwszy przebieg na żywo (02, 4.12) i wydłużenie podrozdziałów

- 02 (magisterska): 10,4 tys. słów. Writer trzyma długość podrozdziału (~400–600, średnio ~500), ale plan miał 20 podrozdziałów zamiast 40–50 — wskazówki liczby podrozdziałów model nie słucha, długości podrozdziału słucha.
- Decyzja (użytkownik: „można trochę wydłużyć”): dźwignia = długość podrozdziału. `seed_writer.md`: ~800–1100 słów w pracy, ~400–600 w artykule; `plan_outline.md` i `outline_critic_guard.md`: cele inżynierska 15–18 tys. / magisterska 20–25 tys. / artykuł 4–5 tys., czyli ~16–20 / 22–28 / 8–10 podrozdziałów. Bez liczenia słów i blokad (jak w §LV.2). Do sprawdzenia w następnym przebiegu.


# §LVI — 2026-12-04: audyt wznowionego przebiegu 02 z 4.12 — czemu `COMPLETED_WITH_GAPS`

Źródło: `benchmarks/02_ml_anomaly_detection/logs/{events,agent_trace}.jsonl` (commit `9d5c305`), `scripts/analyze_run.py`, kod `adk/core/llm.py`, `orchestration/verification/{document_audit,thesis_review}.py`, `orchestration/run/schedule.py`, `benchmarks/resume.py`, `tools/building/output_bundle.py`.

## §LVI.1. Przebieg w liczbach

- Wznowiony 08:35 z 14 zweryfikowanymi wierzchołkami (cały kod, `results.csv`, rozdziały 1–5), zatrzymany 11:24: `PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: thesis.md#ch4, thesis.md#ch5`. Kod nie był przyczyną: po drodze 3 drobne naprawy modułów (R1–R3), wszystkie zielone.
- 169 min LLM: writer 136 min (155 wywołań), recenzent 15 min, red team 9 min. 13/13 nieudanych werdyktów = writer.
- Pętla końcowej recenzji: 5 rund (`MAX_REVIEW_ROUNDS`), każda 15–18 uwag, **każda odsyła wszystkie 5 rozdziałów**; żadna nie przyjęta. Każda runda = ~20 min przepisywania całej pracy podrozdział po podrozdziale.

## §LVI.2. Łańcuch przyczyn końca (potwierdzone w logach i kodzie)

1. **P1. Ucięta naprawa rozdziału zapisana jako jeden podrozdział (`core/llm.py::_extract_json_from_text`, krok 4).** Runda 5 przepisała 4.2 z gołym `\ref_ast{…N_SEEDS} \times \ref_ast{…N_REPETITIONS}`. Naprawa (`V5_4_FIX1`, krok 199) **poprawiła** to (`$… \times …$`), ale naprawa rozdziału to jedna odpowiedź na cały rozdział (§LV.3) — 5 podrozdziałów, 27 196 znaków ≈ `num_predict` 8192 tokenów → odpowiedź ucięta w połowie `\ref_fig`. `json.loads` zawodzi, a krok 4 („pierwszy poprawny obiekt od każdej `{`”) trafia na wewnętrzny obiekt podrozdziału 4.1 i zwraca go jak pełną odpowiedź Formy A. Zapisano tylko 4.1; stary 4.2 z błędem został. To samo w kroku 205 (27 808 znaków, odrzucony jako nie-JSON). **Zmiana z §LV.5 (800–1100 słów) to pogarsza** — rozdział z 5 podrozdziałami przekroczy limit zawsze.
2. **P2. Ucięcia nie widać.** Proxy `cabbage` zwraca `done_reason: "stop"` także dla uciętej odpowiedzi (wszystkie 215 wywołań = `stop`), więc komunikat „ucięta po N tokenach” (`connection.py:389`) nigdy się nie pojawił; 5× `BUILDER_ANSWER_REJECTED` „not valid JSON” to w większości ucięcia.
3. **P3. Błąd tekstu całego dokumentu obciąża każdy rozdział (`document_audit.py:101-109`).** Zawężenie do własnego rozdziału działa tylko dla uwag zaczynających się od wskaźnika (`_POINTER_AT_START`). „Math command outside math mode”, podwójny backslash, znaki sterujące i niezbalansowany TikZ dotyczą całego `thesis.md`. Rozdział 5 **nie zawiera** `\times`, a padł 3× na tym samym błędzie z rozdziału 4 (`V5_5`) — jego writer nie mógł go usunąć.
4. **P4. Uwaga bez miejsca.** „Math command outside math mode (\times)” nie mówi, w którym podrozdziale ani zdaniu. Naprawy zgadywały: `FIX_1` przepisał 4.3–4.5, `FIX_2` 4.5, `FIX_4` 4.4, `FIX_3` przepisał wszystkie i **przywrócił** goły `\times` z `existing_content`.
5. **P5. Budżet wierzchołka zjadany przez recenzję (`schedule.py:110-129`).** `VERTEX_BUDGET = 8`; zadania rund recenzji są zwolnione ze *sprawdzania* budżetu (`review_round`), ale nadal go *zużywają* (`attempts += 1`). Rozdział 4: V1_4, dwa `CONCLUSIONS_CHANGED`, rundy 1–5 = 8. Po `TASK_FAILED` przeplanowanie R4/R5/R6 dostało od razu `VERTEX_BUDGET_SPENT` — trzy puste rundy w 13 s → „bez postępu” → stop.

## §LVI.3. Dlaczego recenzja się nie zbiega

6. **P6. Pusta pula literatury — zgubiona przy wznowieniu (`benchmarks/resume.py::_unbundle`).** `output_bundle` zostawia `literature.json` (i `abstract.json`) w korzeniu folderu wyników; `_unbundle` kopiuje tylko `code/`, `thesis/`, `results/`. Odtworzone doświadczalnie z folderu 02 commitu `f7f71e6` (40 prac): po `restore_run_state` `literature.json` brak, `references.bib` jest. W przebiegu `available_citation_keys: []`. Skutek: uwaga `missing_literature` w rozdz. 2 (oraz 1, 3, 4, 5) w **każdej** rundzie — niewykonalna; writer wymyśla klucze (`UNKNOWN_CITATIONS_DROPPED`: chandola2009, dunn2005, …, `lit1`, `lit2`) albo pisze „w dostarczonym zestawie nie ma pozycji”, co recenzent znów gani.
7. **P7. Każda runda przepisuje całe rozdziały.** Uwaga o literówce w 4.4 odsyła cały rozdział 4 do przepisania od nowa (5 wywołań writera). Nowy tekst przynosi nowe usterki: literówki („elektrounierwanie”), cyrylica („amplitуда”), mojibake („podejŜie”), pusty 3.4, goły `\times` — recenzent je znajduje i runda się nie kończy. Przepisanie zamiast poprawki to też główny koszt czasu.
8. **P8. Uwagi niewykonalne tekstem wracają.** „Brak ablacji / analizy wrażliwości”, „tylko globalne anomalie” to zmiany eksperymentu; po rundzie 2 (`METHOD_CHANGE_ROUNDS`) są odcinane (`THESIS_REVIEW_METHOD_TOO_LATE`), ale recenzent zgłasza je ponownie jako `edit_section` (np. runda 5, 4.4 „no sensitivity analysis”). Kierunkowa teza (H1: komitet lepszy) przy negatywnym wyniku wraca w rundach 3–5 — writer wstępu nie wie, że ma ją przeformułować jako pytanie.
9. **P9. `THESIS_REVIEW_NO_PROGRESS` nie zadziała:** sygnatura = zbiór (typ, rozdział); przy 15–18 uwagach na 5 rozdziałów zbiór jest prawie zawsze inny.

## §LVI.4. Drobniejsze

10. **P10. `TYPED_PROJECT_NUMBER` na liczbie porządkowej:** „| Poziom anomalii 1 | … 2 | … 3” w nagłówku tabeli → „3 = SUBSPACE_DIMS lub N_REPETITIONS lub Z_THRESHOLD”. Liczba pasująca do trzech stałych naraz to raczej zbieg niż wpisana wartość. Kosztowało `V1_5` (3 próby → `TASK_FAILED`, przeplanowanie R1) i `V3_4`.
11. **P11. Wznowienie bez `from`** (naprawione dziś w §XXV, uzupełnienie) — źródła tego wznowienia nie da się ustalić z logów; brak literatury wskazuje na folder wyników (z dysku lub commita).

## §LVI.5. Propozycje (decyzja użytkownika 4.12: „wszystko wdróż”; stan wdrożenia w §LVI.6)

- **W1 (P1, P4) — najważniejsze, przed następnym przebiegiem:** naprawa rozdziału po podrozdziale tak jak pierwsze pisanie: harness znajduje podrozdział (`### N.k`) zawierający błąd i prosi writera tylko o ten podrozdział; uwaga niesie miejsce (podrozdział + fragment zdania). Alternatywa minimalna: uwaga z miejscem + odpowiedź naprawy tylko z poprawionymi podrozdziałami (Forma B).
- **W2 (P1, P2):** krok 4 `_extract_json_from_text` nie może zwracać obiektu zagnieżdżonego w niedomkniętym obiekcie zewnętrznym (ucięta odpowiedź = odrzucenie z komunikatem „ucięta, odpowiedz krócej / mniej podrozdziałów”), a ucięcie wykrywane po treści (niezamknięty JSON), nie tylko po `done_reason`.
- **W3 (P3):** uwagi tekstu całego dokumentu przypisywać rozdziałowi, w którego tekście jest dopasowanie (jak `_chapter_of_pointer`); w cudzym rozdziale → ostrzeżenie + odesłanie tamtego rozdziału.
- **W4 (P5):** zadania `review_round` nie zużywają `attempts` (albo budżet liczony od ostatniej rundy recenzji).
- **W5 (P6):** `_unbundle` przywraca pliki z korzenia folderu wyników (`literature.json`, `abstract.json`); test na folderze z literaturą.
- **W6 (P7):** runda recenzji odsyła tylko podrozdziały wskazane w uwagach (recenzent już podaje „sekcja 4.4”), jako poprawkę, nie przepisanie całego rozdziału.
- **W7 (P8, P9):** recenzent dostaje listę zastrzeżeń odciętych jako „za późno na zmianę metody” i pulę literatury (pusta → nie zgłaszać `missing_literature`); zbieżność mierzona liczbą uwag (np. stop, gdy nie maleje przez 2 rundy).
- **W8 (P10):** `TYPED_PROJECT_NUMBER` pomija liczby w nagłówkach tabel / porządkowe i liczby pasujące do więcej niż jednej stałej (albo zostawia je jako ostrzeżenie).

## §LVI.6. Wdrożone (2026-12-04)

- **W1/W6** `building/builder.py`: naprawa (`repair_of`, `_FIX`) i runda recenzji (`review_round`) rozdziału z podrozdziałami → `sections_named(opis, rozdział, liczba)` czyta wskazane `N.k` (zlokalizowane uwagi harnessu, „w podsekcji 4.4” recenzenta); jedno wywołanie writera na wskazany podrozdział (`texts.revise_section_task`: „revises ONLY section N.k … keep the rest of it word for word”). Bez wskazanego podrozdziału: jedna odpowiedź z `REVISE_CHANGED_SECTIONS_ONLY` (tylko zmienione podrozdziały, Forma B). Pierwsze pisanie bez zmian (§LV).
- **W2** `core/llm.py::json_cut_off`: JSON od pierwszej `{`/`[` niezamknięty = ucięty; `_extract_json_from_text` nie szuka wtedy obiektu w środku; `_parse_model_answer` dodaje `cut_off: <znaki>`; `texts.unknown_answer_shape` daje komunikat „cut off at the answer limit … only the sections you change”; builder loguje `ANSWER_CUT_OFF`. Na prawdziwym śladzie 02: kroki 184, 199, 205 rozpoznane jako ucięte, 203 parsuje się jak dotąd.
- **W3/P4** `tools/verification/ref_compiler.py`: `bare_math_commands`, `doubled_backslashes` (pozycje), stałe `TEXT_PROBLEMS`; `verification/thesis_checks.py::text_problem_findings` → „thesis.md, Chapter N, section N.k -- <problem> (<polecenia>) in «<fragment>»: <jak naprawić>”. `document_audit.py`: dla zadania rozdziału błąd własnego rozdziału = błąd, cudzego = ostrzeżenie + odesłanie tamtego rozdziału (`_send_back_chapters`, uogólnione z `_send_back_chapters_with`; tekst `chapter_pointers_broken` obejmuje teraz też tekst, którego LaTeX nie skompiluje). Na pracy 02: jedna uwaga, rozdział 4, podrozdział 4.2, z fragmentem.
- **W4** `run/schedule.py`: zadanie `review_round` nie zwiększa `attempts`.
- **W5** `benchmarks/resume.py::_ROOT_FILES` (`literature.json`, `abstract.json`) wracają z korzenia folderu wyników; sprawdzone na 02 z `f7f71e6`.
- **W7** `thesis_review.py`: uwagi metody odcięte jako za późne → `_review_settled` → `settled` w kolejnych czytaniach (prompt: nie zgłaszać ich w żadnej postaci); bez `literature.json` uwagi `missing_literature` odpadają w kodzie (`THESIS_REVIEW_NO_LITERATURE`); `REVIEW_ROUNDS_WITHOUT_FEWER = 2`: stop, gdy liczba uwag nie spadła względem rundy sprzed dwóch (`THESIS_REVIEW_NO_PROGRESS {counts}`; na liczbach z 4.12: 18, 16, 15, 18 → stop po rundzie 4). Prompt recenzenta: `settled`, brak literatury, podawać `N.k` w `problem`.
- **W8 (okrojone)** `literal_numbers._TABLE_HEADER`: wiersz nagłówka tabeli pomijany. Reguła „mała liczba pasująca do kilku stałych” **odrzucona**: test `…typed_into_the_text…` pokazał, że „na 10 powtórzeniach” = N_REPETITIONS to prawdziwie wpisana wartość.
- Viewer: `ANSWER_CUT_OFF`, `THESIS_REVIEW_NO_LITERATURE`, `NO_PROGRESS` z liczbami uwag.

## §LVI.7. Mocki z 4.12 i co znalazły

- Symulowany agent może zwrócić **surowy tekst** (`set_llm_handler` → `str`), który idzie przez ten sam parser co odpowiedź modelu; wcześniej mocki omijały całą warstwę JSON/ucięć/backslashy, gdzie dzieje się większość porażek na żywo (19× `BUILDER_ANSWER_REJECTED` w 02).
- Nowe usterki: `writer_bare_math_in_section` (ogólna, `FLAWS`: późniejszy podrozdział z gołym `\times`), `reviewer_never_converges` (recenzent co rundę jedna uwaga w innym rozdziale, „w podrozdziale N.2”), w nagranym 02: `writer_ordinal_in_table_header`, `writer_repair_cut_off` (`mistakes.cut_off`: odpowiedź Formy B ucięta w drugim podrozdziale, pierwszy z markerem). Dowody w `EVIDENCE` i w historiach e2e; sprawdzone mutacyjnie (wyłączenie W2 lub W8 → właściwy test pada).
- **Mock znalazł dwa błędy mojej własnej W3**, niewidoczne w testach jednostkowych: (1) zlokalizowana uwaga zawiera „thesis.md”, a filtr „wskaźnik czeka na plik zapisany przez późniejsze zadanie” wyrzucał ją, bo każde zadanie rozdziału celuje w `thesis.md` — rozdział 2 przechodził z własnym `\times`, łapał go dopiero rozdział 3 (poprawione: uwagi tekstu dodawane po wyznaczeniu `pointer_errors`); (2) rozdział odesłany przez cudzą kontrolę, który potem sam przeszedł weryfikację, był odsyłany drugi raz (poprawione: `verified` usuwa jego wpis z `_pointers_broken`).

## §LVI.8. Błędy u podstaw (do decyzji; nic z tego nie jest wdrożone)

1. **Proza naprawiana jak kod — przez ponowne wygenerowanie.** Dla kodu „wygeneruj od nowa i przetestuj” działa, bo testy są stałe. Dla tekstu każde ponowne wygenerowanie to nowa próbka z nowymi usterkami (literówki, cyrylica, `\times`, puste 3.4) — pętla nie może się zbiec. W1/W6 zmniejszają zakres, ale nadal przepisują cały podrozdział. U podstaw: poprawka jako **edycja** (`edits: [{find, replace}]` na fragmencie wskazanym przez uwagę), a reszta tekstu nietknięta; usterki mechaniczne (goła matematyka, homoglify, podwójny backslash) poprawiane deterministycznie — to drugie wymaga decyzji, bo kłóci się z zasadą „harness nie edytuje za autora” (D2/D3 dotyczyło importów).
2. **Uwagi to napisy, nie dane.** Zawężanie do rozdziału, filtr plików „na później”, klasyfikacja wskaźnik/tekst działają na `startswith`/`in` po treści komunikatu (`_POINTER_AT_START`, `"<" not in err`, `": no such file"`, `TEXT_PROBLEMS`). Błąd (1) z §LVI.7 to dokładnie ta klasa: zmiana brzmienia komunikatu zmieniła, kto za niego odpowiada. U podstaw: uwaga jako rekord `{kind, chapter, section, passage, message, blocking}`, a tekst tylko do wyświetlenia.
3. **Jednostka weryfikacji ≠ jednostka zapisu ≠ jednostka sprawdzenia.** Zadanie i werdykt są per rozdział, plik jest jeden (`thesis.md`), kompilator wskaźników czyta całość. Stąd P3, kaskady `POINTER_BROKEN`, filtr „pending files”. Rozdziały jako osobne pliki składane przy budowie PDF usunęłyby całą tę klasę.
4. **Recenzent bez kryterium akceptacji.** Model czytający 25 tys. słów zawsze coś znajdzie; koniec pętli wyznacza dziś licznik. U podstaw: uwagi z wagą (`blocking`: sprzeczność z wynikami, brak wymaganego elementu; reszta = raport bez pętli) i pętla tylko po blokujących.
5. **Teza ustalona przed wynikami.** Plan zapisuje kierunkową tezę („komitet lepszy”); wyniki ją obaliły, a recenzent w rundach 3–5 wciąż zgłaszał niezgodność wstępu z wynikami. Rozdziały dostają `CONCLUSIONS_CHANGED`, ale `thesis_statement` w blueprincie (który dostaje writer i recenzent) się nie zmienia — do sprawdzenia, czy to nie on podtrzymuje konflikt.
6. **Limit wyjścia nie jest częścią projektu.** `num_predict` = 8192 tokenów, a zadania prosiły o ~27 tys. znaków; nic nie porównuje oczekiwanej długości odpowiedzi z limitem przed wywołaniem. Po §LV.5 podrozdział 800–1100 słów ≈ 3k tokenów mieści się, ale odpowiedź „cały rozdział” już nigdy.
7. **Stan przebiegu bez jednego manifestu.** `output_bundle` rozkłada pliki ad hoc, `resume._unbundle` odtwarza je ręcznie — `_ROOT_FILES` to łatka; jedna tabela „plik stanu → miejsce w paczce” używana w obie strony zamknęłaby P6 na stałe.
8. **Mocki na gotowych słownikach.** Naprawione częściowo (§LVI.7); dalej: tryb **odtwarzania** — surowe odpowiedzi z `agent_trace.jsonl` prawdziwego przebiegu jako odpowiedzi mocka, czyli każdy żywy przebieg daje za darmo deterministyczny test regresji.

## §LVI.9. Autor edytuje kolejkę na żywo (2026-12-04)

Viewer (panel „Kolejka” na Na żywo, `viewer/ARCHITECTURE.md` §9d) pisze zmiany do `state/queue_edits/`; `SchedulerMixin._task_order` przed wyborem każdego zadania woła `_apply_author_edits` (`run/author_edits.py`, kanał plików `core/queue_edits.py`, wzór jak `core/human.py`). Operacje: `remove` (tylko `TODO`/`WAITING` → `REMOVED`), `first` (przed pierwszym otwartym), `add` (zadanie `A<n>`, `by_author`, `texts.author_request_task`, tylko na wierzchołku `code`/`entry`/`test`/`chapter` z treścią). `by_author` jak `review_round`: nie zwiększa `attempts`, w builderze idzie ścieżką poprawki podrozdziałów. Każda zmiana → `QUEUE_EDITED {id, op, task_id, accepted, reason?}`. `run()` czyści zaległe pliki. Test: `tests/e2e/test_story_the_author_edits_the_queue.py` (prośba na rozdziale 2 czeka na `results.csv` jak każde zadanie — zgodnie z H).

# §LVII. Audyt XXXI — przebieg 01–03 z 4.12 (`cabbage`, `qwen3.8:27b`, commit `e0a2f65`)

Źródła: `adk/workspace/benchmarks/0{1,2,3}_*/logs/events.jsonl`, `llm_interactions.jsonl`, `evolved_adk/state/validation_report.json`, `scripts/analyze_run.py --date 2026-12-04`. Benchmark 04 w tym przebiegu nie był uruchamiany (stan z 30.11).

| zadanie | wynik | luki | stop |
|---|---|---|---|
| 01_rl_tictactoe | `COMPLETED_WITH_GAPS` | 10 (pytest, brak rozdziałów 4–6, zadania T4, R1_1, D1_1, D1_2, D2_5 `FAILED`) | `PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: ttt_environment.py` |
| 02_ml_anomaly_detection | `COMPLETED_WITH_GAPS` | 1 (PDF: `Undefined control sequence`, rozdz. 3) | `AUDYT PLIKOW SIE NIE ZMIENIL` po Q1–Q3 `_PDF` |
| 03_graph_pathfinding | `PASS` | 0 | — (13 przeplanowań, 12 cykli FAST_FIX) |

## §LVII.1. 01: plan bez `self`, bramka egzekwuje zepsuty plan

- `plan_module` zapisał interfejs `TicTacToeEnvironment` z metodami `def reset():`, `def step(action):`, `def valid_actions():` — bez `self`. Stuby (`SKELETON_FROM_PLAN`) powstały dosłownie z planu. Nic tego nie złapało: `_stub_problems` tylko importuje stuby (import przechodzi), `module_critic_guard` nie zauważył.
- Koder pisał poprawnie `def step(self, action)`. `_compatible` (`hypergraph/observe.py:85`) porównuje `actual[:len(planned)] == planned` → `['self','action'] ≠ ['action']` → `API_SIGNATURE: TicTacToeEnvironment.step(self, action) breaks the interface (action)`. 28× `SPEC_WRITE_REJECTED`, 15× `BUILDING_RETRY` z tym samym powodem na tym samym pliku.
- Tester: `TEST_INVALID_ON_STUBS: TicTacToeEnvironment.reset() takes 0 positional arguments but 1 was given` — stub naprawdę nie miał `self`, więc test był poprawny, a odrzucony (D1_2 `FAILED`).
- `plan_change_guard` → 2× `SPEC_KEPT` z uzasadnieniem „implementacja pominęła `self`” — odwrócona wina (to plan pominął).
- `evolution_architect` trafnie: `HARNESS_BUG_REPORTED` („missing `self` … generation or harness enforcement bug”) — bez skutku w przebiegu.
- Dwa redesigny (`REDESIGN_APPLIED` runda 1 i 2) odtworzyły ten sam wzorzec; jeden `REDESIGN_FALLBACK` („no guidelines that pass the checks”). Model zaczął obchodzić bramkę `@staticmethod` / `cls` (widoczne w rozumowaniu w `llm_interactions.md`).
- Skutek: `ttt_environment.py` zablokowany, łańcuch zależnych zadań `WAITING`, rozdziały 4–6 nienapisane. Czas LLM: 38% pierwsza budowa, 35% naprawy.

## §LVII.2. 02: `\n` z JSON-a w TikZ, naprawa PDF z fałszywym PASS

- Q1_PDF naprawił inny błąd (`Missing } inserted` przy `\\{1, \dots, K\}`) — skutecznie.
- Q2_PDF, Q3_PDF: `Undefined control sequence` w rozdz. 3. Writer w węzłach TikZ użył `\n` jako złamania linii (`{Obliczenie lokalnego Z-score\ndla kanałów …}`) — artefakt escapowania JSON (`\\n` w odpowiedzi). W LaTeX-u `\ndla` to niezdefiniowana komenda; złamanie linii w węźle to `\\`.
- Zadanie dostało log z `l.207 … Z-score\ndla`, ale komunikat nie nazywa komendy (`\ndla`) ani nie mówi, że `\n` nie jest złamaniem linii. Writer tylko przestawiał słowa (`dla\nkanałów` → `Z-score\ndla`).
- Werdykt `Q*_PDF` za każdym razem `PASS`: lokalna weryfikacja rozdziału nie kompiluje PDF. Trzy generacje bez postępu → stop.
- W tym samym rozdziale są kolejne `\n` (linie 112, 116, 159 `thesis.md`); kompilacja pokazuje tylko pierwszy błąd, więc nawet trafna naprawa szłaby po jednym na generację.

## §LVII.3. Wnioski u podstaw

1. **Błędy mechaniczne łapie kod, nie LLM.** Obie porażki są wykrywalne AST/regexem w milisekundach; diagnoza przez LLM zawiodła w obu (`SPEC_KEPT` z odwróconą winą, writer nie rozpoznał `\n`). Rozszerzenie zasady „kontrakty egzekwowane, nie promptowane” na sam plan (por. §LVI.8 p. 1).
2. **Powtarzalne identyczne naruszenie = podejrzany jest spec.** 15 identycznych odrzuceń jednej reguły na jednym pliku to sygnał, że plan może być zły; dziś system zawsze karze autora. Brak ścieżki „bramka wątpi w plan”; `HARNESS_BUG_REPORTED` nie ma konsumenta.
3. **Brak fałszywych zielonych.** Werdykt naprawy musi mierzyć to, co mierzy bramka końcowa (PDF → kompilacja). Do przejrzenia: gdzie jeszcze lokalna weryfikacja jest słabsza niż końcowa.
4. **Koszt pierwszej budowy.** 01: 35% czasu LLM na naprawy; 03: 13 przeplanowań mimo `PASS`.

## §LVII.4. Propozycje (wdrożone 2026-12-05, §LVII.9)

- **G1 (§LVII.1)** Reguła planu w `hypergraph/validate.py` (obok `_stub_problems`): metoda w klasie bez pierwszego parametru `self`/`cls` i bez `@staticmethod`/`@classmethod` → naruszenie planu, planner poprawia przed budową. Dodatkowo `_compatible` porównuje parametry z pominięciem wiodącego `self`/`cls` po obu stronach. Test na interfejsie `TicTacToeEnvironment` z 4.12.
- **G2 (§LVII.2)** Zadanie `*_PDF` przechodzi dopiero po udanej kompilacji PDF (ta sama wyrocznia co bramka końcowa).
- **G3 (§LVII.2)** Deterministyczny lint `thesis.md` przed kompilacją (rozszerzenie `TEXT_PROBLEMS` w `ref_compiler.py`): `\n` + litera i podobne artefakty escapowania, wszystkie wystąpienia naraz, ze wskazówką „złamanie linii to `\\`”. Komunikat błędu LaTeX-a nazywa niezdefiniowaną komendę z logu (`\ndla`), nie tylko cytuje fragment.
- **G4 (§LVII.3 p. 2, do przemyślenia)** Konsument dla `HARNESS_BUG_REPORTED` / N identycznych `SPEC_WRITE_REJECTED`: przekazanie sporu do planu (otwarcie modułu w planie) zamiast kolejnej próby autora.

## §LVII.5. Ewolucja: jak często działa i dlaczego rzadko

**Przebieg 4.12 v2:** `evolution_architect` wołany tylko w 01 (5×: 3 mutacje — 2× `plan_module`, 1× `seed_coder` — 1 `HARNESS_BUG_REPORTED`, 1 split `seed_coder` → `core_module_coder` + `visualization_coder`). 02 i 03: 0 wywołań. Split o 18:50:34, koniec przebiegu 18:53:22: `core_module_coder` 4 wywołania (3 porażki), `visualization_coder` 0.

**Historia (commity benchmarków):** `AGENT_CREATED` tylko w 02 w commitach 14–17.11 (`dyn_anomaly_ml_specialist`, prawdopodobnie ten sam plik przenoszony między commitami); od 18.11 żadnego nowego agenta od zera. Splity: 3, wszystkie od 1.12 (1.12/03 `seed_writer` → `narrative` 15 wywołań + `technical` 4; 4.12 v1/01 `seed_coder` → `module_coder` 35 wywołań + `experiment_coder`; 4.12 v2/01 jw.). Mutacje: 22–29.11 zwykle 3–15 na zadanie z `PROMPT_CONSOLIDATED`; od 30.11 0–4, konsolidator nie wołany (próg `DEFAULT_COMPACTION_THRESHOLD = 4` reguł nieosiągany). Zastrzeżenie: commity przenoszą stan zadań nieuruchamianych ponownie (04 identyczne od 30.11 do 4.12).

**Jakość w 01:** żadna reguła nie trafiła w przyczynę (brak `self` w planie, §LVII.1). Reguły `plan_module` dotyczą docstringów i metryk. Reguła `seed_coder` — *„read the actual source code … the planned interface specification can be inaccurate”* — uczy nieufności wobec planu, wbrew zasadzie kontraktów egzekwowanych w kodzie.

**Dlaczego rzadko (kod):**
- `category_hits` zbiera porażki także ze ścieżki FAST_FIX (`recovery/repair.py:84-87`), ale decyzja W4 zapada dopiero po wyczerpaniu szybkich prób (`repair.py:192-222`). W 03 każde zadanie naprawiono w 1–2 szybkich próbach, więc wzorce `run:TypeError` (4 zadania) i `pytest:assert` (4 zadania) nigdy nie zostały ocenione.
- `BUILDER_ANSWER_REJECTED` (ucięty JSON, niezdefiniowane nazwy, `ast_edits` zastępujący cały plik — 3× w 03) nie trafia do kategorii porażek.
- `HARNESS_ENFORCED_CATEGORIES` (`harness`, `spec`) wykluczone z W4 — słusznie dla mutacji autora (w 01 reguła byłaby zła), ale sygnał przepada zamiast trafić do planu (G4).

**Decyzja użytkownika (2026-12-05): nie wymuszać ewolucji, poluzować tam, gdzie jest ślepa. Przyjęte E1 i E4; E2 (odrzucenia przed zapisem jako kategorie) i E3 (= G4) bez decyzji. Splity bez zmian (powinny wynikać z ról, §XLIX).**

- **E1 (przyjęte)** Wzorzec sprawdzany przy każdej porażce, także w ścieżce szybkiej naprawy, nie dopiero po wyczerpaniu szybkich prób. Warunki bez zmian: ≥ 2 różne zadania, raz na (agent, kategoria) w przebiegu, bez `HARNESS_ENFORCED_CATEGORIES` i `generic`. Ewolucja odpala się, gdy wzorzec się pojawia, a naprawa idzie dalej szybką ścieżką. Test: sekwencja porażek z 03 (`run:TypeError` u `seed_coder` w dwóch zadaniach, obie naprawione przez FAST_FIX) → jedno wywołanie architekta.
- **E4 (przyjęte)** Filtr jakości reguł w `tools/evolution/agent_mutator.py::rule_rejection_reason`: odrzucić regułę, która każe agentowi nie ufać planowi / interfejsowi / specyfikacji albo omijać ją (wzorzec z 4.12: „the planned interface specification can be inaccurate”, „read the actual source … before”), z powodem w `MUTATION_REJECTED`. Test na regule z 4.12.
- **Miara:** w następnym przebiegu `evolution_architect` w 03 > 0; skuteczność reguły z `category_log` (`_effective_rules`) — kategoria z regułą ma występować rzadziej. Jeśli nie występuje rzadziej, E1 do wycofania.

## §LVII.6. Błędy u podstaw — decyzje użytkownika (2026-12-05)

Przegląd §LVI.8 (p. 1–8) i G4 z §LVII.4 z uwagami użytkownika. Numeracja: F1–F9. Uwagi użytkownika cytowane w skrócie.

### F1. Zły plan nie ma skutecznej drogi powrotu (= G4) — **wdrożone (§LVII.9)**

Pytanie użytkownika: „czy nie wyłapiemy tego patu w przeplanowaniu i nie poprawimy planu?” Sprawdzone na 01 z 4.12: **mechanizm jest, trzy poziomy, i żaden nie zadziałał — bo dowód nie doszedł tam, gdzie zapada decyzja.**

| poziom | kto | widział odrzucenia `API_SIGNATURE`? | decyzja |
|---|---|---|---|
| `_amend_spec_if_wrong` | `plan_change_guard` (18:04:59) | tak (3×) | `SPEC_KEPT` — „koder pominął `self`” (odwrócona wina) |
| przeplanowanie | `task_planner` (`REPLANNED` r. 1–6) | tak (1–2×) | nowe zadania na ten sam plik; `interfaces_changed: []` za każdym razem |
| przeprojektowanie | `plan_outline` + `plan_module` (`REDESIGN_*` 18:08–18:19) | **nie (0 z 15)** | „plik jest stubem, interfejs dobry, brakuje implementacji” → `keep` / przepisanie bez zmiany sygnatur |

Przeprojektowanie dostaje stan plików i porażki testów. Ponieważ każda odpowiedź kodera została odrzucona, plik został stubem — więc diagnoza „brak implementacji” była logiczna na tym, co widziało. Dopiero trzecia próba (18:36, po zmianie zestawu porażek) wpadła na `self`, kwadrans przed stopem.

**Kierunek:** nie nowy mechanizm, tylko dowód do istniejącego:
- akta przeprojektowania (`dossier`) dostają historię odrzuconych zapisów wierzchołka: reguła, komunikat bramki, fragment odrzuconej odpowiedzi (sygnatura, którą autor chciał napisać);
- N identycznych `SPEC_WRITE_REJECTED` (ta sama reguła, ten sam symbol) albo `HARNESS_BUG_REPORTED` na wierzchołku → przeprojektowanie startuje z pytaniem „czy interfejs jest zły?”, a nie „dlaczego plik jest stubem?”;
- `plan_change_guard` dostaje to samo i deterministyczny fakt z AST: „odrzucona wersja różni się od planu tylko parametrem `self`” (po G1 ten konkretny przypadek nie przejdzie planu, ale klasa „autor ma rację, plan nie” zostaje).

### F2. Poprawka prozy jako edycja, nie ponowne wygenerowanie — **wdrożone (§LVII.9)**

Użytkownik: „fajnie, pozwoli oszczędzić tokeny”. Poprawka = `edits: [{find, replace}]` na fragmencie wskazanym przez uwagę; reszta tekstu nietknięta. Zysk podwójny: krótsza odpowiedź (mniej tokenów wyjścia, brak ucięć) i brak nowych usterek w nietkniętym tekście (pętla może się zbiec). `find` musi występować dokładnie raz, inaczej odrzucenie z komunikatem (jak `edit_version`). Pierwsze pisanie podrozdziału bez zmian. Otwarte: czy usterki czysto mechaniczne (goła matematyka, `\n` w TikZ, podwójny backslash) harness poprawia sam — koliduje z D2/D3, osobna decyzja.

### F3. Uwagi weryfikacji jako dane, nie napisy — **krok 1 wdrożony (§LVII.9), reszta migracji otwarta**

Użytkownik: „fajne”. Uwaga = rekord `{kind, file, chapter, section, passage, message, blocking}`; routing (kto winny, czy czeka na plik, czy to wskaźnik) czyta pola, `message` tylko do wyświetlenia. Usuwa klasę błędów z §LVI.7 (zmiana brzmienia komunikatu zmieniała adresata). Migracja stopniowa: najpierw producenci uwag w weryfikacji dokumentu (`thesis_checks`, `document_audit`, `ref_compiler`), potem konsumenci (`generations._tasks_from_audit`, `_is_pointer_finding`, `_waits_for_results`).

### F4. Rozdziały jako osobne pliki — **na przyszłość, wymaga sprawdzenia**

Użytkownik: „nie jestem przekonany, wymaga sprawdzenia”. Przed decyzją zmierzyć na logach 1.12 i 4.12, ile kosztuje dziś jeden plik:
- ile uwag w werdyktach rozdziałów dotyczyło cudzego rozdziału (ostrzeżenie + odesłanie, `_send_back_chapters`);
- ile kaskad `POINTER_BROKEN` i zadań wstrzymanych filtrem „plik zapisze późniejsze zadanie”;
- ile minut LLM poszło na naprawy rozdziałów wywołane cudzym błędem.

Jeśli to pojedyncze przypadki — zostaje jeden plik. Przebudowa dotyka publikacji, wznawiania, viewera i wskaźników.

### F5. Recenzja z bezwzględnym kryterium akceptacji — **wdrożone (§LVII.9)**

Użytkownik: „to, że mamy mniejsze gówno, nie znaczy, że nie mamy gówna”. Stan dziś (sprawdzone): `THESIS_REVIEW_NO_PROGRESS` (`thesis_review.py:101-108`) kończy pętlę i **pozostałe uwagi przepadają** — praca idzie dalej jak przyjęta, uwagi nie trafiają do luk (`_finalize_with_gaps`). Licznik mówi, kiedy przestać naprawiać, nie, czy praca jest dobra.

**Kierunek:**
- każda uwaga recenzenta ma `blocking` z listy typów ustalonej w kodzie: sprzeczność z wynikami / liczbą w `results.csv`, brak wymaganego elementu (rozdział, rysunek, porównanie z bazą, odpowiedź na pytanie badawcze), twierdzenie bez pokrycia w wynikach lub literaturze, błąd merytoryczny metody. Reszta (styl, „można rozwinąć”) = raport bez pętli;
- akceptacja = **zero uwag blokujących**, nie spadek ich liczby;
- stop z braku postępu albo budżetu przy niezerowych blokujących → uwagi blokujące idą do luk (`COMPLETED_WITH_GAPS`, sekcja braków w pracy), nigdy nie znikają;
- powiązane z F3 (uwaga recenzenta to też rekord z `blocking`).

### F6. Teza aktualizowana po wynikach, w granicach zadania — **wdrożone (§LVII.9)**

Użytkownik: „ważne, żeby to nie było sprzeczne z początkowymi założeniami zadania”. Rozdzielić w blueprincie dwie rzeczy:
- **stałe z zadania** (temat, pytanie badawcze, porównywane metody, dane, kryteria oceny z promptu) — nienaruszalne, writer i recenzent dostają je jak dziś;
- **hipoteza kierunkowa** („komitet lepszy od z-score”) — po wynikach dostaje status `potwierdzona` / `obalona` / `nierozstrzygnięta` wyliczony z `results.csv` (porównanie z bazą, istotność), a writer pisze wnioski zgodnie ze statusem: „hipoteza się nie potwierdziła” jest poprawnym wynikiem pracy.

Nigdy: przeformułowanie pytania badawczego pod wyniki, zmiana porównywanych metod, zmiana kryteriów. Kontrola w kodzie: pola „stałe z zadania” po wynikach muszą być identyczne jak przed. Do sprawdzenia przy wdrożeniu: czy to `thesis_statement` podtrzymywał konflikt w 02 (rundy 3–5).

### F7. Limit wyjścia w projekcie zadania — **do sprawdzenia**

Użytkownik: „skoro podrozdziały działają, to chyba nie ma co; zapisać do sprawdzenia”. Dla pisarza §LV raczej wystarcza. Ale w 4.12 ucięte były odpowiedzi **kodera**: 01 — `T4_FIX1` (niezamknięty JSON `ttt_environment.py`) i `D1_4_FIX2` (`trainer.py` ucięty na limicie), 03 — `T6_FIX1` (testera). Sprawdzić w kolejnym przebiegu: liczba `ANSWER_CUT_OFF` i odrzuceń „cut off” per agent; jeśli kod się powtarza — szacunek długości (plik + testy) vs limit przed wywołaniem.

### F8. Jeden manifest stanu przebiegu — **wdrożone (§LVII.9)**

Użytkownik: „dopisz”. Jedna tabela „plik stanu → miejsce w paczce wyników” używana przez `output_bundle` (pakowanie) i `resume._unbundle` (wznowienie); `_ROOT_FILES` znika. Test: pakowanie → rozpakowanie → identyczny zestaw plików stanu (dla każdego wpisu tabeli).

### F9. Mocki z nagrań prawdziwych przebiegów — **wdrożone (§LVII.8)**

Użytkownik: „zrób te mocki jak najlepiej”. Ręczne mocki zostają (scenariusze, których model jeszcze nie pokazał); dochodzi odtwarzanie na poziomie pojedynczego wywołania: (stan sprzed wywołania, ładunek, surowa odpowiedź) → prawdziwy parser i bramka zapisu → werdykt. Pełne odtworzenie przebiegu odrzucone: po zmianie promptów czy kolejności zadań rozjeżdża się przypisanie odpowiedzi do wywołań.

## §LVII.7. Dług techniczny (przegląd 2026-12-05)

Narzędzia: `vulture` (≥ 60%), `coverage` (pełny `pytest`, 667/667, 6 min 45 s), `ruff` (czysty), złożoność `C901` > 25.

- **Pokrycie 91%** (10 838 instrukcji, 934 niewykonane). Poniżej 70%: `tools/building/thesis_publisher.py` 67%, `core/llm.py` 69%.
- **Funkcje nigdy niewykonane przez testy — wszystkie na ścieżkach awaryjnych końca przebiegu, gdzie przebiegi faktycznie padają:**
  - `RecoveryMixin._next_generation` (`recovery/generations.py`, wołana z `orchestrator.py:215-233`): pętla po porażce bramki końcowej (Q1…Q3 → koniec z lukami). Testowane są tylko części (`_rebuild_queue`, `_finalize_with_gaps`). Tą ścieżką 02 z 4.12 spędziło trzy generacje `*_PDF` z fałszywym PASS — bez scenariusza e2e G2 nie ma czym sprawdzić.
  - `_missing_chapter_tasks` (`orchestration/common.py`, `orchestrator.py:397`): brakujące rozdziały przy bramce końcowej (sytuacja 01: rozdz. 4–6).
  - `_inline_safe_bibliography`, `_balance_braces` (`thesis_publisher.py`): awaryjne leczenie bibliografii przy nieudanej kompilacji.
  - drobne: `_probe_cabbage_tags`, wewnętrzne `_repl*` sanitizerów LaTeX.
- **Martwy kod:** tylko `mocks/mistakes.py::constant_adds`. Pozostałe trafienia vulture fałszywe (`self.__dict__.get("_replan_uncovered")`, nazwy używane w testach/mockach).
- **Kopia kodu produkcyjnego w mockach:** `mocks/paper_catalogs.py::format_bibtex` + `_clean_bib_field` (l. 1594–1648) identyczne z `tools/building/literature_engine.py:70-100`; mock buduje BibTeX scenariuszy swoją kopią → po zmianie formatu w produkcji mocki podają stary kształt, testy przechodzą. Poprawka: import.
- **Drobne duplikaty:** `_is_test` w `hypergraph/observe.py` i `verification/attribution.py` (różnią się warunkiem `.py`); `_read_csv_rows` w `template_manager.py` i `thesis_publisher.py`.
- **Złożoność > 25:** `ref_compiler.compile_symbolic_references` 56, `write_gate._apply_builder_output` 47, `evolution._run_evolution_step` 41, `thesis_publisher.compile_latex_to_pdf` 35, `verification/step._run_verification_step` 30. Bez akcji teraz; dzielić przy najbliższej zmianie danej funkcji.
- **Repozytorium:** `benchmark_summary.json` 22 MB w każdym commicie — 21 MB to `tasks[].llm_telemetry.interactions`, kopia `logs/llm_interactions.jsonl` (zostawić w podsumowaniu liczby, bez interakcji). W korzeniu: `gemini-code-1792501985121.txt` (plan z 20.10), `proxy_test.py` (ręczny skrypt), `adk_architecture.txt` (25.11; `CODEBASE_MAP.md` sam ostrzega, że nieaktualny) — do przeniesienia do `documentation/` albo usunięcia (decyzja użytkownika). `adk/workspace/experiments/` poza `.gitignore` (§LIV.3).

**Zrobione 2026-12-05 (§LVII.9):** scenariusz e2e „porażka bramki końcowej → przebudowa kolejki → koniec z lukami” (pokrywa `_next_generation`, `_missing_chapter_tasks`), usunięcie `constant_adds`, import `format_bibtex` w mockach.

## §LVII.8. Mocki z nagrań (F9)

**Jednostka odtworzenia = jedno wywołanie budowniczego**, nie cały przebieg: (stan sprzed wywołania, surowa odpowiedź modelu) → prawdziwy `_parse_model_answer` i bramka zapisu → werdykt (zapisane / odrzucone z komunikatem). Pełne odtworzenie przebiegu odrzucone (po zmianie promptu albo kolejności zadań odpowiedzi trafiają do innych wywołań).

- `adk/mocks/replay.py`: `recorded_calls(logs)` czyta `llm_interactions.jsonl` (wywołania `seed_coder*`, `seed_tester*`, `seed_writer*`), `snapshot_before` wybiera ostatni `logs/snapshots/NNN_TASK.zip` sprzed wywołania, `prelude` to wcześniejsze wywołania tego samego zadania od migawki (stan wewnątrz zadania, którego migawka nie ma), `replay_on_state` odtwarza je i samo wywołanie na świeżym orkiestratorze. `freeze(logs, step, dest, expect)` zapisuje przypadek: `call.json` (źródło, oczekiwany werdykt, preludium, wywołanie) + `state.zip`.
- `scripts/freeze_replay_case.py --logs <run>/logs --step N --name <case> --saved yes|no --why "<…>" [--message-has …] [--known-bug …]` → `tests/replay/cases/<case>/`.
- `tests/replay/test_replayed_answers.py`: (1) werdykt bramki = oczekiwany, a odrzucenie zawiera `message_has`; przypadek z `known_bug` to `xfail(strict=True)`, więc naprawa błędu wymusza zdjęcie znacznika. (2) Dzisiejszy parser daje to samo co nagrany `parsed` dla preludium i wywołania (zmiana parsera, która zmienia sens nagranej odpowiedzi, wychodzi od razu).
- **Walidacja na prawdziwych przebiegach 4.12:** 01 78/78, 02 38/38, 03 88/90 wywołań odtworzonych z tym samym werdyktem co na żywo (204/206). Dwie różnice w 03: przeprojektowanie między migawką a wywołaniem zresetowało pliki (`REDESIGN_RESET`), czego migawka sprzed resetu nie wie. Ograniczenie znane: przypadków z okna po resecie nie zamrażać.
- **Przypadki (6):** `coder_writes_self_the_plan_forgot` (01 krok 42, zapisane — z G1 plan bez `self` jest naruszeniem planu, a odpowiedź z `self` przechodzi), `coder_self_hid_the_real_error` (01 krok 37, odrzucone `MAGIC_NUMBER` — fałszywe `API_SIGNATURE` zasłaniało prawdziwy błąd), `writer_tikz_newline_escape` (02 krok 70, odrzucone z `\n` w komunikacie — G3), `coder_config_saved` (03 krok 22), `coder_ast_edit_named_after_module` (03 krok 31, „WHOLE file”), `coder_uses_undefined_constant` (03 krok 55, „never defined”).
- **Wniosek z odtworzenia:** z G1 zadania T4_FIX2 i R1_1 w 01 zostałyby zapisane; przy nagranym planie błąd `MAGIC_NUMBER` był niewidoczny za `API_SIGNATURE`.

## §LVII.9. Wdrożone (2026-12-05, decyzja użytkownika: „zrób od razu wszystko, co wpisałeś do audytu”)

- **G1** `hypergraph/validate.py::_methods_without_self` → naruszenie `METHOD_WITHOUT_SELF` (z `@staticmethod`/`@classmethod` w porządku); `observe._compatible` porównuje parametry bez wiodącego `self`/`cls`.
- **G2** zadanie `*_PDF` ma `compile_pdf: True`; `verification/step.py` dokłada do błędów raport kompilacji, więc naprawa PDF przechodzi tylko z PDF-em.
- **G3** `ref_compiler.escaped_newlines` (`\n` + litera poza białą listą komend LaTeX-a) w `TEXT_PROBLEMS` i w bramce zapisu (`_reject_escaped_newlines`, tylko nowe trafienia); `pdf_error_location` nazywa niezdefiniowaną komendę z logu i podpowiada `\\` dla `\n…`.
- **G4 / F1** `spec_gate._count_rejected_write` liczy odrzucenia per wierzchołek i reguła (z przykładem); przeprojektowanie dostaje `rejected_writes`, a od 3 odrzuceń jednej reguły `interface_suspects`; `plan_change_guard` dostaje `rejected_writes`. Prompty `plan_outline`, `plan_change_guard`.
- **E1** wzorzec sprawdzany przy każdej porażce, także w szybkiej ścieżce (`repair._new_pattern`, `_evolve_on_pattern`); naprawa idzie dalej szybką ścieżką. **E4** `agent_mutator.rule_rejection_reason` odrzuca regułę uczącą nieufności wobec planu.
- **F2** odpowiedź `edits: [{find, replace}]` dla `thesis.md` (`document_write.apply_text_edits`): `find` dokładnie raz, nagłówki zostają, jedna zła edycja → nic nie zapisane. Prompt pisarza: forma C przy naprawie; `revise_section_task` proponuje edycje. Mock: naprawa gołego `\times` idzie edycją (e2e w `test_story_benchmark_tasks_in_isolation`).
- **F3 (krok 1)** `tools/verification/findings.Finding` — `str` z polami `{kind, file, chapter, section, passage, blocking}` i `record()`. Producenci: `ref_compiler` (`pointer`/`text`), `thesis_checks.text_problem_findings` (`text` z rozdziałem, sekcją, fragmentem), `document_audit` (`missing_chapter`). Konsument: `_is_pointer_finding` czyta `kind`, regex tylko dla tekstu po JSON-ie; `_collect_report_issues` nie gubi pól. **Otwarte:** `_waits_for_results`, routing w `_tasks_from_audit` po plikach, uwagi w stanie kolejki (JSON gubi pola — potrzebny zapis `record()`). Krok 2 (porażka PDF jako `kind=PDF`) w §LVII.10.
- **F5** recenzent i czerwony zespół podają `severity` + `blocking_kind`; `review_findings` liczy `blocking` (zmiana metody zawsze, uwaga tekstowa tylko z dozwolonym rodzajem); drobne do `THESIS_REVIEW_MINOR`; akceptacja = zero blokujących; stop z blokującymi → `COMPLETED_WITH_GAPS`, `reason=REVIEW_BLOCKING_LEFT`, luki rodzaju „recenzja”.
- **F6** `tools/verification/hypothesis.py`: `hypothesis` w blueprincie (`method`, `baseline`, `metric`, `better`), status `potwierdzona`/`obalona`/`nierozstrzygnięta` z wierszy zbiorczych `results.csv` (różnica vs 2 błędy standardowe przy `n_runs`, inaczej łączne odchylenie); `hypothesis_status` w ładunku pisarza i recenzenta; `TASK_CONSTANTS` (tytuł, teza, porównanie, źródło bazy, metryki, hipoteza) przy przeprojektowaniu muszą zostać bez zmian (`redesign_task_constant`). Walidacja planu: metryka hipotezy jest w `metrics`, kierunek `higher|lower` (hipoteza opcjonalna dla starszych planów).
- **F8** `output_bundle.BUNDLE_MANIFEST` (+ `CODE_DIR`, `CLASS_PATTERNS`) używany przez pakowanie i `resume._unbundle`; `_ROOT_FILES` i `_DERIVED` usunięte; test pakowanie → rozpakowanie dla każdego wpisu.
- **Dług techniczny:** `tests/e2e/test_story_the_pdf_never_compiles.py` (PDF nigdy się nie kompiluje → Q1–Q3 `_PDF` z `compile_pdf`, żadna nie przechodzi → `QUEUE_REBUILD_EXHAUSTED` z luką), test `_missing_chapter_tasks`, `constant_adds` usunięte, mocki importują `format_bibtex`.
- **Do sprawdzenia w następnym przebiegu:** `evolution_architect` w 03 > 0 (E1); `interface_suspects` przy powtarzalnych odrzuceniach; udział odpowiedzi `edits` w naprawach i ich odrzuceń; `hypothesis_status` w 02 (czy konflikt z rund 3–5 znika); F4 i F7 jak w §LVII.6.

## §LVII.10. Błąd PDF rozpoznawany po słowach komunikatu (znaleziony przez mocki 2026-12-05, naprawiony)

**Znalezisko.** Przy pisaniu scenariusza e2e „PDF nigdy się nie kompiluje” (§LVII.7) pierwsza wersja podała raport porażki bez słów `pdf`/`tectonic`/`latex`. `_tasks_from_audit` zrobił z niego zadanie `Q1_CRITIC` (pisarz, „popraw uwagi”), nie `Q1_PDF` — a `*_CRITIC` przechodzi bez kompilacji. To ten sam fałszywy PASS co w 02 z 4.12 (§LVII.2), tylko obok G2: G2 działa wyłącznie na zadaniach `*_PDF`.

**Dlaczego uśpiony.** Prawdziwy raport `_pdf_failure_report` zaczyna się od `texts.PDF_FAILED = "PDF compilation failed"`, więc dziś trafia do `*_PDF`. Wystarczyło przeformułować to zdanie w `agent_texts.py` (albo log bez tych słów przy `NO_TECTONIC_LOG`), żeby G2 przestało działać bez żadnego czerwonego testu. Rodzaj naprawy wynikał z brzmienia komunikatu — klasa błędów, którą F3 ma usunąć.

**Naprawa (F3, krok 2).**
- `_pdf_failure_report` zwraca uwagi `Finding(kind=PDF)` (wszystkie trzy drogi: brak `thesis.md`, wyjątek, nieudana kompilacja).
- `_audit_factual_state` nie zamienia już `trigger_issues` na `str` (gubiło pola).
- `generations._is_pdf_failure`: rodzaj z pola; słowa tylko dla zwykłego tekstu (uwaga po JSON-ie). Używany w obu miejscach `_tasks_from_audit`: pominięcie w uwagach pisarza i utworzenie `*_PDF`. Zadanie `*_PDF` dostaje już tylko porażki PDF, nie cały tekst wszystkich uwag (wcześniej słowo „LaTeX” w dowolnej uwadze dodawało zadanie PDF).

**Dowód.** `tests/e2e/test_story_the_pdf_never_compiles.py` uruchamia prawdziwy `_pdf_failure_report` (podmieniona tylko kompilacja na porażkę) w dwóch wariantach: komunikaty jak w kodzie i przeformułowane bez słów `pdf`/`latex`/`tectonic`. W obu każda przebudowa kolejki daje `*_PDF` (żadnego `*_CRITIC`), żadne `*_PDF` nie przechodzi, koniec `QUEUE_REBUILD_EXHAUSTED` z porażką w lukach. Kontrola: z wyłączonym odczytem rodzaju wariant przeformułowany pada (porażka idzie do pisarza) — test łapie ten błąd. Pełne testy 697/697, `ruff` czysty.

**Zostaje z F3:** `_waits_for_results` (wciąż po słowach `csv`/`ref_csv`), routing uwag po nazwach plików w `_tasks_from_audit`, uwagi w stanie kolejki i w `factual_audit.json` (JSON zapisuje sam tekst — przy wznowieniu działa tylko awaryjne rozpoznanie po słowach).


# §LVIII. Audyt XXXII — przebieg 01–04 z 5.12 (`cabbage`, `qwen3.8:27b`, kod z §LVII.9)

Źródła: `adk/workspace/benchmarks/0{1,2,3,4}_*/logs/events.jsonl`, `agent_trace.jsonl`, `evolved_adk/state/validation_report.json`, `scripts/analyze_run.py` (rozszerzony o sekcje `MECHANISM CHECKS` i `RESULT AND GAPS`; sekcja `FINDINGS` znów czyta opisy napraw — zmienił się nagłówek w `agent_texts.py`).

| zadanie | LLM | koniec | luki |
|---|---|---|---|
| 01_rl_tictactoe | 75 min | `PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: tictactoe/agent.py` | pytest `agent.py`, eksperyment `TypeError: 'float' object is not callable`, T5 i R4_1 `FAILED` |
| 02_ml_anomaly_detection | 50 min | `PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: figures.py` | `MAGIC_NUMBER [figures.py] line 53: 2`, PDF (`stealth'` w TikZ) |
| 03_graph_pathfinding | 75 min | koniec kolejki | 3× recenzja (cel `(31, 31)` opisany jako róg siatki, liczności przebiegów) |
| 04_federated_learning | 116 min | koniec kolejki | 7× recenzja (FedAvg „nie zbiega”, hipoteza „nierozstrzygnięta” wbrew danym) |

## §LVIII.1. Przyczyny (potwierdzone w logach i kodzie)

- **H1. `MAGIC_NUMBER` na indeksie (`hypergraph/oracles.py::magic_number_nodes`).** Liczba w `d[2]` (indeks krotki) jest zgłaszana jak wartość badania. W 02 `figures.py` sprawdzany dopiero na obronie (§XLII.3.5) → `failed` → przeprojektowanie (2 wywołania wytycznych) → przeplanowanie; ×3, potem stop. Naprawa PDF przez to nie nastąpiła. `MAGIC_NUMBER` to też najczęstsze odrzucenie zapisu: 9 (01), 3 (02), 22 (04).
- **H2. Plan deklaruje tę samą nazwę jako atrybut i metodę (01).** `plan_module` dał `attributes: ["epsilon: float"]` i `epsilon(self) -> float`. Walidacja planu tego nie łapie (G1 dodało tylko `METHOD_WITHOUT_SELF`), więc `API_KIND` raz żąda atrybutu (T9), raz metody (D1_5); koder, tester i eksperyment rozjeżdżają się, przeprojektowanie poprawia plan za późno. Na końcu `__init__` przypisuje float do `self.epsilon` i przesłania metodę.
- **H3. F6 porównuje nazwy dosłownie (`tools/verification/hypothesis.py::_aggregate`).** Hipoteza: `FedProx`/`FedAvg`, `RandomSubspaceEnsemble`/`ZScoreDetector`; `results.csv`: `fedprox`/`fedavg`, `ensemble`/`zscore`. W 02 i 04 każdy ładunek (12 i 68) ma `nierozstrzygnięta: results.csv has no aggregate value`. W 04 pisarz pisze „nierozstrzygnięta”, recenzent wytyka sprzeczność z danymi. W 03 (nazwy zgodne) działa: `potwierdzona`.
- **H4. Błąd w kodzie widoczny tylko dla recenzenta (04).** `model.fit` zwraca pełne wagi lokalne, `server.aggregate_avg` dodaje ich średnią do wag globalnych jak różnicę → wagi rosną, strata staje na `-log(_EPSILON)` ≈ 11.4 z wariancją 1e-30. FedProx liczy `w + (mean − w)/(1+μ)` i „wygrywa”. Testy modułów przechodzą (każdy zgodny z własnym docstringiem; rozjazd jest w znaczeniu kontraktu, typy `np.ndarray` go nie widzą). Recenzent pisze wprost „characteristic of a code bug”, ale jego uwaga (`edit_section`) trafia do pisarza, a po rundach do luk; status `PASS`. `new_experiment`/`change_method` nie pasują — metoda jest dobra, kod błędny.

## §LVIII.2. Co zadziałało (pozycje „do sprawdzenia” z §LVII.9)

- E1: mutacje w 02 (1), 03 (1), 04 (4); reguły dotyczą ról, nie są łatkami.
- F2: `edits` pisarza 20/37 (03), 20/46 (04), 9/34 (01), 1/18 (02); odrzucenie „passage not in thesis.md” raz na zadanie.
- F6 przy zgodnych nazwach (03); w 01 przeprojektowanie samo zmieniło etykietę CSV na `Q-Learning`.
- `interface_suspects`: 0 we wszystkich zadaniach (próg 3 odrzuceń jednej reguły na wierzchołek nie został osiągnięty); `rejected_writes` 2–6 ładunków na zadanie.

## §LVIII.3. Decyzje użytkownika (2026-12-06)

- **H1, H2, H4 — wdrożyć.** H3 — nie teraz.
- **Podrozdziały jako wierzchołki H** (zamiast tylko `spec["sections"]` na worku rozdziału): w hipergrafie widać dziś całe rozdziały; podrozdział ma mieć własny stan, historię i naprawę (§LVIII.4).

## §LVIII.4. Podrozdziały w H — projekt

Cel: uwaga o tekście (kontrola, recenzja, wskaźnik) cofa jeden podrozdział, nie cały rozdział (§LVI P3/P4/P7: przepisanie całego rozdziału przynosi nowe usterki i zjada czas). Szczegóły wdrożenia i odstępstwa — §LVIII.5.

- **Wierzchołek** `thesis.md#chN.k` (rodzaj `section`, opis = tytuł — focus), członek worka `N:thesis.md#chN` z nową rolą `S`; `Hypergraph.sections_of(rozdział)`.
- **Zadania zostają na poziomie rozdziału.** Pisanie po podrozdziale i poprawka tylko nazwanych podrozdziałów (`builder.sections_named`, §LV/§LVI) już działały; podrozdział nie jest celem zadania, więc harmonogram, budżet i routing się nie zmieniają.
- **Stan:** zapisany podrozdział → `drafted` + `last_writer`; werdykt rozdziału `verified`/`stale`/`failed`/`spec` przechodzi na jego podrozdziały, `drafted` (nieudana kontrola) — nie; uwaga nazywająca `N.k` (weryfikacja przez `_remember_verdict`, recenzja przez `_send_back`) trafia do historii podrozdziału i cofa go z `verified` do `drafted`.

## §LVIII.5. Wdrożone (2026-12-06)

- **H1** `oracles.magic_number_nodes`: stała całkowita w indeksie subskrypcji (`d[2]`, `d[-2]`, `a[:, 3]`) nie jest magiczną liczbą; granice wycinka (`x[:500]`) nadal są. Test `test_an_index_is_a_position_not_a_value_a_slice_bound_still_is`.
- **H2** `validate._attributes_that_are_methods` → `ATTRIBUTE_IS_METHOD` w `code_violations` (nazwa w klasie jako atrybut i metoda, `@property` dozwolone); wraca do autora modułu jak każde naruszenie planu. Test przez prawdziwy `sketch_to_source` ze szkicem jak w 01.
- **H4** recenzja: typ `code_bug` (`thesis_review.FINDING_TYPES`), w każdej rundzie (odcinane po `METHOD_CHANGE_ROUNDS` są tylko `new_experiment`/`change_method`), blokujący z natury; moduł `failed` z `texts.review_code_bug_issue` w historii („metoda zostaje, kod jest błędny, sprawdź, co moduł zwraca i co zakładają wywołujący”) → przeplanowanie. Prompty `thesis_reviewer.md` (nowy pkt 2 „liczby są możliwe”) i `redteam_critic_guard.md` (widzi kod). Test `test_a_code_bug_fails_its_module_in_any_round_a_late_change_of_the_method_does_not`.
- **Podrozdziały w H** (§LVIII.4): `model.section_id`, `VERTEX_KINDS`/`ROLES`, `build.build_from_plan`, `CONTENT_STATE["section"]`, `builder._section_written`, `spec_gate._remember_in_sections`, `schedule._set_vertex_state` (przekazuje werdykt także, gdy rozdział stanu nie zmienia — złapane przez `test_story_a_recorded_run`: poprawiony rozdział `verified` zostawiał podrozdziały `drafted`), `_chapter_states_from_thesis` po rodzaju `chapter`, `redesign` (rozdział `stale` → jego podrozdziały też). Viewer: `vertexLabel` „podrozdz. N.k”, `KIND_ORDER`.
- `scripts/analyze_run.py`: sekcje `MECHANISM CHECKS` i `RESULT AND GAPS`, nowy nagłówek opisu naprawy w `FINDINGS`.

**Otwarte:** H3 (F6 a etykiety CSV) — decyzja: nie teraz. Końcowy alarm `MAGIC_NUMBER` dla `figures.py` nadal idzie ciężką ścieżką (przeprojektowanie); po H1 fałszywy alarm z 02 znika, ale prawdziwa liczba stylu na obronie dalej kosztuje rundę przeprojektowania. `code_bug` po ostatniej rundzie recenzji nie ma już czytania, które sprawdzi poprawione wyniki.

# §LIX. Przegląd XXXIII — treść promptów agentów (2026-12-06)

Przegląd 22 promptów po treści (nie po długości): co każdy agent dostaje w ładunku, co kod robi z jego odpowiedzią i czy jego praca nie jest już czyjaś.

## §LIX.1. Ustalenia

- **Badacze (`background_researcher`, `discoverer_researcher`)** nie szukają: wyszukiwanie w arXiv robi kod przed planowaniem (`research_recon`, przebiegi `background` = trafność i `discoverer` = ostatnie 3 lata), a „jak poprawić stan wiedzy” robi `plan_outline` przy okazji wszystkiego innego (wybór `baseline_source`, hipoteza). Badacze są zadaniami pisania rozdziału 2 z samymi kluczami i tytułami (bez kart, bez `\ref_lit`), na sztywno „Rozdział 2 / 2.1 / 2.2”; pisarz roli `literature` przepisuje potem ten sam rozdział z pełnymi kartami (04 z 5.12: 2 min później). Luka: nikt nie ocenia, które znalezione prace są na temat (wyszukiwanie po słowach kluczowych), a analiza stanu wiedzy i luki dzieje się w przeciążonym zarysie.
- **`sota_researcher`** nigdy nie jest wołany; odpowiada `\subsection{}` (LaTeX) zamiast Markdowna.
- **`code_auditor`** każe sprawdzać pytest, ruff, stuby i adnotacje — to robi kod; wołany tylko na obronie (mały model), wynik to ostrzeżenia. Prawdziwa luka jest gdzie indziej: kod przechodzi testy i kontrakty, a robi coś błędnego (test dopasowany do kodu, wynik na sztywno, połknięty wyjątek, wyciek danych testowych, metryka liczona inaczej niż nazwa) — dziś łapie to dopiero recenzja (`code_bug`, §LVIII H4), najpóźniej i najdrożej.
- **`symbolic_auditor`** dostaje znaleziska kompilatora wskaźników i przepisuje je (Mermaid, którego pisarz ma zakazanego; świeżość po mtime zamiast odcisku). Istnienie wskaźników sprawdza kompilator (blokuje), sens — `thesis_reviewer` czyta pracę z podstawionymi wartościami.
- **`remediation_planner`**: prompt z poprzedniej generacji („HITL Promotor feedback”, którego w ładunku nie ma; „kanoniczny tytuł”, `_FIX_1`); logika = „DIAGNOSE FIRST” `task_planner`. Szybka naprawa (autor pliku, 2 próby) go nie używa; po niej przy winowajcy w H jest pomijany (`REMEDIATION_SKIPPED`). Wołany tylko, gdy winowajca nie jest wierzchołkiem, i w naprawie obrony; w 5.12: 01 — obrona, 02/03 — 0, 04 — 6× pominięty.
- **`redteam_critic_guard`** vs `thesis_reviewer`: sekcja literatury kieruje do usuwanych badaczy; „flag and reject fluff” wbrew recenzentowi (styl = `minor`); brak `settled` i `hypothesis_status` → wraca do spraw zamkniętych i może podważyć status hipotezy policzony przez kod; brak sekcji INPUTS. Unikalne: zgodność wzorów/diagramów z kodem i `code_bug`.
- **`evolution_architect`, decyzja `HITL`**: pytanie trafia do `hitl_flag.json`, którego viewer nie czyta (`viewer/server/utils/human.ts` czyta `hitl_question.json`); z viewera przebieg kończy się `HITL_PAUSED` bez pytania, bez viewera pytanie jest pomijane. Prompt każe pytać o akceptację struktury (to robią bramki w kodzie), przykład `CREATE_TOOL` to walidator `sys.exit(0)`.
- **Martwe:** `plan_out.get("hitl_gate")` (żaden planista go nie zwraca), parametr `run(contradictory_requirements=...)` (tylko test), drugi rekonesans literatury po planowaniu (to samo wyszukiwanie drugi raz), `RESEARCH_STAGES`, `research_routing`, rodzaj wierzchołka `research` (zadania badaczy celują w `thesis.md`, więc nie powstaje).
- **Drobne w zostających:** `seed_writer` nie mówi, jakie groty TikZ (02 z 5.12 padło na `stealth'`); `seed_coder` („każdy parametr eksperymentu to stała z interfejsu”) sprzeczny z `plan_module` (stałe techniczne prywatne, `_FIG_WIDTH`).
- **Bramki człowieka** (Bramka 1/2 po planowaniu, Bramka 3 po recenzji, wywiad tematu, edycje kolejki) są w kodzie, nie w agentach — żadna zmiana poniżej ich nie usuwa.

## §LIX.2. Decyzje użytkownika (2026-12-06) i projekt

„Wpisz do audytu i rób, przeniesienie badaczy też, w całości; całościowo i z usunięciem długu technicznego.”

1. **Usunąć** `sota_researcher`, `symbolic_auditor`, `remediation_planner`. Naprawa obrony bez plannera: jedno zadanie z dokładnymi problemami do autora winnego pliku (+ brakujące rozdziały), dalsza logika `_repair_cycle` bez zmian.
2. **Badacze → planowanie (etap 0, przed zarysem)**, nazwy zostają, prompty w `agents/planning/`:
   - kod szuka w arXiv (oba przebiegi dla każdego typu pracy);
   - `background_researcher` — **stan wiedzy**: z kart wybiera prace na temat (reszta wypada z puli i z `references.bib`), dla każdej: podejście, na czym oceniane, co raportuje (identyfikatory `claims`, nigdy liczby), ograniczenia; może poprosić o ≤2 dodatkowe zapytania (kod szuka, badacz czyta jeszcze raz). Kod sprawdza klucze i identyfikatory;
   - `discoverer_researcher` — **luka i kierunek**: 2–3 kierunki (luka, na czym się opiera = klucz pracy, propozycja, hipoteza, metryka), w granicach pakietów i czasu eksperymentu; kod sprawdza klucz;
   - **autor wybiera kierunek** w viewerze (`ask_human`, ten sam kanał co wywiad); bez autora — pierwszy;
   - `plan_outline` dostaje stan wiedzy i wybrany kierunek; `baseline_source` musi być pracą, na której kierunek się opiera (egzekwowane w `outline_violations`);
   - rozdział 2 pisze `seed_writer` (rola `literature`) ze stanem wiedzy jako materiałem.
3. **`code_auditor` — audytor semantyczny modułu**, wołany na zadaniu modułu (`code`/`entry`), gdy testy i kontrakty przeszły, przed `verified`. Dostaje kod, planowany interfejs, testy modułu i kartę faktów (`implementation_audit.source_facts`). Zamknięta lista typów: `test_fits_code`, `hardcoded_result`, `swallowed_error`, `test_data_leak`, `metric_mismatch`, `not_the_planned_method`. Znalezisko musi wskazać istniejącą funkcję pliku (sprawdza kod), inaczej odpada. Blokuje: wierzchołek raz na przebieg; po tej naprawie jego dalsze uwagi to ostrzeżenia. Test dopasowany do kodu → autor testu.
4. **Czerwony zespół** — tylko zgodność kod ↔ praca ↔ wyniki; dostaje `hypothesis_status` (nie podważa) i `settled`; bez sekcji literatury i stylu; sekcja INPUTS.
5. **HITL architekta** — prawdziwe pytanie do autora (`ask_human`) z 2–4 opcjami w sprawie sprzeczności, której nie rozstrzygnie agent; odpowiedź dopisana do tematu jako decyzja autora (jak po wywiadzie), przebieg idzie dalej; bez kanału do autora — pominięte z wpisem w logu. Usunąć martwe `hitl_gate` i `contradictory_requirements`.
6. Prompty: groty `-Stealth` (`seed_writer`), stałe techniczne prywatne (`seed_coder`), `CREATE_TOOL` z prawdziwym walidatorem.

## §LIX.3. Wdrożone (2026-12-06)

**Agenci:** 19 promptów (było 22). Usunięte: `building/sota_researcher.md`, `verification/symbolic_auditor.md`, `planning/remediation_planner.md`. Przeniesione (`git mv`) i przepisane: `planning/background_researcher.md`, `planning/discoverer_researcher.md`. Przepisane: `verification/code_auditor.md`, `verification/redteam_critic_guard.md`. Rejestr builderów (`state/agent_registry.json`): tylko `seed_coder`, `seed_tester`, `seed_writer`.

1. **Etap 0 planowania** (`orchestration/planning/literature.py`, `LiteratureStageMixin`): `phase.py` szuka raz (`research_recon.scout_literature`; drugi rekonesans po planie usunięty), `background_researcher` → `reviewed` (klucze i id twierdzeń sprawdza kod; `off_topic` wypada z puli i `references.bib` = `bibliography(papers)`; do `EXTRA_QUERIES = 2` zapytań → `more_papers` i drugie czytanie z `previous_review`), `discoverer_researcher` → `directions_of` (`builds_on` z przeczytanych albo `none: <powód>`, do `DIRECTIONS = 3`), wybór autora `gates._ask_author` (kanał `core.human.author_channel`, `orchestrator(ask_author=)`, w benchmarku z `--ask-human`), bez odpowiedzi pierwszy kierunek. Zarys dostaje `state_of_the_art` i `research_direction`; `outline_violations(..., direction_key)` → `texts.outline_not_the_direction`. Zapis: `literature.json`, `literature_review.json` (`REVIEW_FILE`), `blueprint.research_direction` i `literature_recon`. Pisarz ról `literature`/`introduction` dostaje stan wiedzy i kierunek (`writer_context._review_view`). Zdarzenia `LITERATURE_REVIEWED`, `LITERATURE_REVIEW_EMPTY`; konsola `[PLAN 0/4: STAN WIEDZY]`.
2. **Bez zadań badaczy w kolejce:** usunięte `RESEARCH_STAGES`, `task_templates.research_task`, parametr `thesis_type` w `planned_tasks`, rodzaj wierzchołka `research` (`model.VERTEX_KINDS`, `schedule.CONTENT_STATE`, `readiness` bez parametru `planned`, `build._RESEARCH_AGENTS`, `routing._ROLE_OF_KIND`, `complexity_router.DOCUMENT_KINDS`), kształt odpowiedzi `literature_review_section`/`research_stage` (`document_write`, `common.OUTPUT_SCHEMA`), `_numbered_chapter_title(literature=)`, gałęzie badaczy w `builder.py`, `core/llm.py`, `llm_logging.py`, `scout_domain_conventions`/`research_routing`.
3. **Audytor kodu** (`orchestration/verification/code_audit.py`, `CodeAuditMixin._code_audit`): w `step.py` po zaliczonych testach i kontraktach modułu `code`/`entry` (nie stub, nie zadanie dokumentu, nie bramka końcowa), LRM; ładunek `file`, `source`, `planned_interface`, `tests`, `experiment_metrics`. `audit_findings`: typ z `CODE_AUDIT_TYPES`, `problem` i `fix`, plik z ładunku, `test_fits_code` tylko w pliku testu (inne typy tylko w module), funkcja istniejąca w pliku (`defined_functions`). Znalezisko oblewa zadanie (`texts.code_audit_finding`, `CODE_AUDIT <typ> [plik > funkcja]`, kategoria i odcisk `audit:<typ>` w `failure_kinds`); `AUDIT_BLOCKS_PER_VERTEX = 1`, potem ostrzeżenia; ten sam kod i testy nie są czytane drugi raz (odcisk sha256). Zdarzenie `CODE_AUDITED`. Na bramce końcowej audytor nie działa; `code_audit` w raporcie liczy kod (błędy testów), `symbolic_audit` → `pointer_audit`, klucz `supervisors.pointer_compiler`. **Odstępstwo od §LIX.2 pkt 3:** bez karty faktów (`source_facts`) — audytor czyta cały kod, karta powtarzałaby go.
4. **Czerwony zespół** (`document_audit.py`): ładunek `code_files`, `csv_files`, `compiled_docs`, `declared_metrics`, `metric_registration_findings` + `hypothesis_status` (gdy plan ma hipotezę i są wyniki) i `settled` (`_review_settled`); bez literatury (`planner_view`) i bib w migawce (`_collect_workspace_snapshot`).
5. **Naprawa bez planisty:** `_repair_cycle` bez wywołania modelu — `extra_tasks` (brakujące rozdziały) albo jedno `<id>_FIX` z uwagami, routowane do autora (`_code_file_of_description`, `_pointer_fix_is_writers` bez zmian); `_repair_task` zwraca sam raport; usunięte `remediation_directive`, `defense_directive`, `pointer_mismatch`, klucz `covers`, `select_model_tier(remediation=)`, blok `HITL_PAUSED`/`HITL_AUTO_BYPASS` w naprawie, martwe `context._h_slice`.
6. **HITL architekta:** `evolution._ask_author_on_pattern` — pytanie i 2–4 opcje (`MAX_AUTHOR_OPTIONS`), odpowiedź dopisana do `current_user_prompt` (`texts.author_decision_during_run`); `HITL_ANSWERED`/`HITL_NO_AUTHOR`/`HITL_UNUSABLE`. Architekt dostaje `author_available` (i `user_prompt`, gdy ktoś odpowiada). Usunięte `hitl_gate` (planowanie) i `run(contradictory_requirements=)`. Bramki 1–3 bez zmian (`hitl_flag.json` zostaje dla nich).
7. **Prompty:** `seed_writer` (groty `-{Stealth}`, wejścia `state_of_the_art`/`research_direction`), `seed_coder` (stałe techniczne prywatne), `plan_outline` (`baseline_source` = `builds_on`), `evolution_architect` (bez bramek i promotora, HITL z `options`, `CREATE_TOOL` z prawdziwym walidatorem i próbkami).
8. **Mocki:** odpowiedzi `background_researcher` (wszystkie karty, pierwsze twierdzenie) i `discoverer_researcher` (kierunek na pierwszej pracy; `recorded` — na `BASELINE_SOURCE` nagrania), `code_auditor` → `{"findings": []}`; `_plan` bierze `baseline_source` z `research_direction`. Usunięte `_remediation`, `_researcher`, pola scenariuszy `background_*`/`discoverer_*`, `RESEARCH_CITE`, `FEDERATED_SOTA_CONTENT`.
9. **Viewer:** diagram (`flow/nodes.ts`, `edges.ts`): wyszukiwanie → `background_researcher` → `discoverer_researcher` → „Autor wybiera kierunek” → zarys; `s_verify` → `code_auditor` → „Zadanie przeszło?”; obrona = „kontrole bez modelu” → czerwony zespół; „Cykl naprawy” zamiast planisty; etykiety `research`/`more` usunięte; `KIND_ORDER` bez `research`; `DEFENSE_AGENTS` = czerwony zespół. Przy okazji: brakujący import `num` w `timeline/tasks.ts` (oś czasu padała na `ANSWER_CUT_OFF`, test przebiegu 01).
10. **Testy:** nowe `tests/verification/test_code_auditor.py`, `tests/planning/test_literature_stage.py`, `tests/agents/test_architect_asks_the_author.py`, czerwony zespół z `hypothesis_status`/`settled` w `test_verification_scope_and_defense.py`; przepisane testy rekonesansu, kolejki, routingu modeli, atrybucji, obrony i e2e. Wynik: pytest 716 passed (7:56); `ruff` czysto; viewer `bun test` 59/59.
11. **Dokumentacja:** `CODEBASE_MAP.md` (etap 0, audytor kodu, cykl naprawy, HITL), `documentation/architecture.md`, `documentation/workflow.md`, `viewer/ARCHITECTURE.md`. `adk_architecture.txt` to historyczna specyfikacja (opisuje m.in. nieistniejące `initial_task_planner.md`, `task_critic_guard.md`) — nie aktualizowana.

**Do sprawdzenia w przebiegu na żywo:** czy badacz literatury odsiewa prace spoza tematu bez gubienia trafnych; czy kierunki mieszczą się w czasie eksperymentu; ile modułów blokuje audytor kodu i czy jego znaleziska są trafne (`CODE_AUDITED`); pytanie o kierunek w viewerze.

# §LX. Przegląd XXXIV — drogi naprawy (2026-12-06)

## §LX.1. Ustalenia

Porażka weryfikacji ma dziś pięć dróg, każda z własnym kodem i budżetem:
- **A. szybka naprawa** (`repair._repair_task`): autor pliku, 2 próby, w trakcie zadania;
- **B. przeplanowanie** (`replan._replan_failed`, `redesign`): wierzchołek `failed` po kolejce → zadania `R…`/`D…`;
- **C. zadania recenzji** (`thesis_review._send_back`): rozdział z uwagami → zadanie pisarza `V…` w kolejce, z `chapter` w ładunku;
- **D. cykl naprawy** (`repair_cycle._repair_cycle`): po szybkich naprawach (tylko dla pliku spoza H) i w obronie (`_defend`, `GATE_3_FIX_k`), budowany od razu poza kolejką;
- **E. kolejka z audytu** (`generations._tasks_from_audit`, `Q<n>`): po porażce obrony, PDF albo kontroli stanu; cel zgadywany z tekstu uwag (regex na nazwach plików, słowa „pointer”/„pdf”).

A, B, C opierają się na H (winowajca, autor, rozdział). D i E zgadują cel z tekstu. Dowody z 5.12:
- 01: `GATE_3_FIX_1_FIX` — pisarz dostał cały `thesis.md` ze wszystkimi uwagami, `ANSWER_CUT_OFF`, odpowiedź odrzucona; bez `chapter` w ładunku;
- 04: `Q1_PDF` celował w `thesis.md`, choć błąd PDF wskazywał rozdział 2 (8 wywołań);
- gałąź D po szybkich naprawach (plik spoza H): 0 razy w 4 przebiegach; `REMEDIATION_SKIPPED` (plik w H): 2× w 01, 6× w 04;
- kontrola stanu przed obroną (`QUEUE_FINAL`, weryfikacja niekońcowa) sprawdza podzbiór tego, co obrona, i prowadzi do tej samej kolejki E;
- czerwony zespół wołany na obronie daje tylko ostrzeżenia, jego uwagi czekają w `_redteam_findings` na recenzję;
- `_requeue_stale_chapters` wołane w trzech miejscach pętli.

## §LX.2. Decyzja użytkownika (2026-12-06) i projekt

„Wpisz do audytu i rób 1–6.” Po zmianie trzy drogi: A bez zmian, **kod → `failed` → B**, **tekst → zadanie rozdziału (C)**.

1. **Obrona → zadania rozdziałów.** Uwagi obrony dotyczące tekstu dzielone po rozdziałach (miejsce wskaźnika, rozdział błędu, brakujący rozdział); każdy rozdział = jedno zadanie pisarza w kolejce z `chapter` w ładunku, jak w recenzji; pętla idzie dalej i obrona rusza ponownie. Uwaga bez rozdziału → jedno zadanie na pracę (jak dziś). Uwaga o kodzie → wierzchołek `failed` → B (jak dziś porażka kodu na obronie). Budżet: budżet wierzchołka (`VERTEX_BUDGET`) i licznik pokoleń jako bezpiecznik. Pętla `_defend` z `_repair_cycle` znika.
2. **Po szybkich naprawach zawsze `failed` → B**; gałąź `_repair_cycle` dla pliku spoza H znika. Z punktem 1 znika `repair_cycle.py`; `_code_file_of_description` (uwaga o kodzie wysłana pisarzowi → koder) przechodzi do routingu zadań.
3. **Kolejka z audytu → te same drogi:** błąd kodu (pytest, brak wyników) → `failed` winnego modułu → B; tekst i PDF → zadania rozdziałów z pkt 1 (rozdział błędu PDF z `pdf_error_location`). `generations.py` zostaje z licznikiem pokoleń, zakończeniem z listą braków i audytem stanu do raportu.
4. **Bez kontroli stanu przed obroną** — od razu obrona.
5. **Czerwony zespół w rundzie recenzji** (obok recenzenta), nie na obronie; kontrola zarejestrowanych metryk zostaje na obronie pod własną nazwą.
6. **Nieaktualne rozdziały w harmonogramie** — jedno miejsce zamiast trzech.

Przed zmianą: przegląd uwag obrony z nagranych przebiegów 01–04 (czy każda ma rozdział albo moduł).

## §LX.3. Wdrożone (2026-12-06)

Po zmianie porażka ma trzy drogi: **A** szybka naprawa u autora (bez zmian), **kod → `failed` → przeplanowanie (B)**, **tekst → zadanie rozdziału (C)**. Drogi D (cykl naprawy) i E (kolejka z audytu) zniknęły.

1. **Obrona w pętli `run`** (`orchestrator.py`, `_defend` usunięte): weryfikacja `is_final_gate=True`, potem PDF. Porażka kodu → `_mark_failed` i przeplanowanie (bez zmian, bez licznika pokoleń); każda inna porażka obrony albo PDF → `generations._next_generation` (audyt stanu, licznik pokoleń, stop z listą braków po 4 pokoleniach albo powtórzonym audycie od 3.; `_rebuild_queue` wchłonięte).
2. **`_route_audit`** zamiast `_tasks_from_audit`: błąd pytesta → plik z diagnostyki (`_workspace_paths_in`, pochodne przez `_repair_target`), bez pliku → moduł eksperymentu; brak wyników → moduł eksperymentu; uwaga nazywająca plik `.py` (nie wskaźnik, nie PDF) → ten moduł. Moduł: `_remember_verdict` + `_mark_failed` → przeplanowanie; poza H (brak planu) → zadanie `Q<n>_<moduł>` u autora. Brakujący rozdział → `Q<n>_CH<N>` na `thesis.md#chN` (tytuł z planu). Uwaga o tekście → rozdział (`_chapter_of_finding`: pole `chapter` znaleziska, rozdział wskaźnika, `thesis.md#chN`/`Chapter N` w treści) → `_send_back_chapters(any_state=True)` → `_requeue_stale_chapters` (ostatnie zadanie rozdziału wraca z uwagami; błąd PDF ustawia mu `compile_pdf`). Reszta → jedno `Q<n>_THESIS` (z `compile_pdf`, gdy jest wśród nich błąd PDF). Uwagi o wynikach czekają, póki kod jest czerwony albo nie ma wyników (U9). Zdarzenie `FINDINGS_ROUTED` (zamiast `QUEUE_REBUILT`). Kolejka nie jest już zastępowana: `schedule._carry_over` usunięte, a lista braków pomija zadania FAILED, których wierzchołek jest już `verified`.
3. **Bez cyklu naprawy:** `recovery/repair_cycle.py` usunięty (`_repair_cycle`, `_code_file_of_description`); w `repair._repair_task` po szybkich naprawach i W4 zawsze koniec → `failed` (`w1_remediation_task_id = "REPLAN"`; zdarzenie `REMEDIATION_SKIPPED` znika). Reguła §XLII.3.6 (uwaga o kodzie nie trafia do pisarza) żyje w `_route_audit`. Usunięte też `_pointer_fix_is_writers`, `builder._guard_results_from_prose_fix`/`_restore_files` (pisarz nie dostaje już zadań na plikach kodu), `common._missing_chapter_tasks`, teksty `repair_task_exception`, `producer_change_reverted`, `DEFENSE_DEFECT`, `section_context`, `previous_attempt_failed`, `defense_fallback`, `MISSING_CHAPTERS_PATTERN`, `chapter_covers`, `fix_code_task`, `fix_finding_task`, `pdf_task`, `close_task`.
4. **Bez kontroli stanu przed obroną** (`QUEUE_FINAL`): po kolejce, przeplanowaniu i `_requeue_blamed` od razu obrona.
5. **Czerwony zespół w rundzie recenzji:** `thesis_review._redteam_reading` po `_read_thesis` w każdej rundzie (SML; ładunek jak dotąd, `compiled_docs` = `thesis.md` i streszczenie); jego uwagi przez `review_findings` dołączają do uwag recenzenta (`REDTEAM_FINDINGS_HEARD`). Z obrony usunięte: wywołanie w `document_audit._audit_documents` (zwraca teraz `(ref_errors, pointer_audit)`), `_redteam_findings`, `_usable_redteam_findings`, statusy `SKIPPED_INTERMEDIATE_TASK`/`SKIPPED_DEFENSE_FAILS`, `gate_3_approved`, `opinion_warnings`. Kontrola zarejestrowanych metryk zostaje na obronie pod własnym kluczem `supervisors.metric_registration`; `verdict._supervisor_pass(sup)` bez parametru bramki. Zdarzenie `VERDICT` obrony ma `defense: true` (obrona nie woła modelu, viewer nie miał po czym jej poznać). Prompt `redteam_critic_guard`: „w każdej rundzie recenzji, obok recenzenta”.
6. **Odesłane rozdziały w jednym miejscu:** `_requeue_stale_chapters` woła tylko `schedule._task_order` (na początku każdego wyboru zadania); w `run` zostało pytanie `_chapters_to_send_back()` po zaliczonej obronie (eksperyment uruchomiony na obronie mógł zmienić wnioski). Usunięte wywołania w `run` przed obroną i w `_next_generation`.
7. **Viewer** (bez działającego przebiegu): diagram — `d_vertex` i `s_cycle` usunięte (wzorzec → „Zadanie nieudane”), obrona bez czerwonego zespołu, „Audyt stanu i rozesłanie uwag”, czerwony zespół po `thesis_reviewer`; oś czasu — `FINDINGS_ROUTED` (`misc.ts`), `VERDICT` z `defense: true` otwiera obronę, wywołanie czerwonego zespołu przy otwartej recenzji należy do niej (stare przebiegi bez zmian); `summary.ts` liczy `FINDINGS_ROUTED`. Nowy test `shared/utils/timeline/defense.test.ts`.
8. **Testy:** przepisane na nowe drogi `test_queue_rebuild_and_gaps.py` (oscylacja i budżet przez `_next_generation`, błąd PDF do swojego rozdziału z `compile_pdf`, uwagi obrony do modułu/rozdziału/całości), atrybucja (uwaga o kodzie → moduł, wskaźnik → pisarz; lint → plik; pochodna → producent), obrona bez modelu, czerwony zespół w recenzji (ładunek, SML, rozdział odesłany), brakujące rozdziały, e2e PDF (`FINDINGS_ROUTED`, zadania z `compile_pdf`), e2e recenzji (mock czerwonego zespołu); usunięty test strażnika wyników. Wynik: pytest 713 passed (14:15); `ruff` czysto; viewer `bun test` 60/60, `eslint` czysto.
9. **Dokumentacja:** `CODEBASE_MAP.md` (naprawa, obrona, `generations`, `schedule`, `document_audit`, bez `repair_cycle.py`), `documentation/architecture.md`, `documentation/workflow.md`, `viewer/ARCHITECTURE.md`.

**Do sprawdzenia w przebiegu na żywo:** `FINDINGS_ROUTED` — czy uwagi obrony trafiają do rozdziałów, a nie do `Q<n>_THESIS`; błąd PDF z rozdziałem → zadanie tego rozdziału z `compile_pdf`; moduł po szybkich naprawach od razu w przeplanowaniu; liczba wywołań czerwonego zespołu w rundach recenzji i czy jego uwagi idą do rozdziałów.

# §LXI. Audyt XXXV — przebieg 01–04 z 8.12 (`cabbage`, `qwen3.8:27b`, commit `2fd9e79`)

## §LXI.1. Ustalenia (logi, kod przebiegu, `scripts/progress.py`)

1. **01 — zły test, winny poprawny moduł.** `tests/test_environment.py::test_step_draw` ustawia planszę „remisu” `[1,1,2,1,2,2,1,2,0]`, na której X ma już kolumnę 0-3-6 (`check_winner` → `X` przed ruchem). `environment.py` słusznie zwraca `REWARD_LOSE`. Harness obwiniał moduł (`TASK_DEFERRED blamed: environment.py`), dwa przeprojektowania (`REDESIGN_APPLIED` ×2) i 4 przeplanowania przez ~45 min, potem `RUN_STOPPED` „przeplanowanie bez postępu”. `TEST_REVIEW` był dwa razy, tester zostawił tę samą planszę.
2. **Znaleziska z pytesta bez wartości (błąd harnessu).** `findings._from_pytest` brał tylko linie `E   …Error/Exception`; przy gołym `assert` pytest pisze `E   assert -1.0 == 0.0`, a agent dostawał `test_step_draw: failed`. ~1/3 znalezisk pytesta w commitach benchmarków to samo „failed”. W 01 wartość −1.0 (przegrana) wskazywała na rozstrzygniętą planszę.
3. **02 — zakleszczenie dwóch reguł.** Audytor kodu (`CODE_AUDIT setting_outside_parameters`) każe przenieść próg głosowania `0.5` do `parameters.py`; import `MAJORITY_RATIO` odrzuca `IMPORT_OUTSIDE_SPEC` (nie ma go w interfejsie), lokalnej stałej koder nie dodał; przeplanowania 4–6 bez `interfaces_changed`. Uwaga audytora jest przy tym wątpliwa: `0.5` w głosowaniu większościowym to definicja metody, nie ustawienie.
4. **03 — błąd LaTeX-a wskazuje nie tę linię.** `\node (heap, below=of init)` (powinno być `\node[below=of init] (heap)`) daje `No shape named heap`, który LaTeX zgłasza przy `\draw … (heap)`; pisarz trzy razy poprawiał `\draw`. Kontrola rozdziału nie kompiluje, więc przechodziła; obrona zawracała rozdział (`FINDINGS_ROUTED` ×3, stan `stale` z etykietą `by: POINTER_BROKEN`, choć to błąd PDF) → „audyt plików się nie zmienił”, brak PDF.
5. **04** zatrzymany z viewera (`RUN_END STOPPED`, 13:47 UTC, w trakcie wywołania pisarza) — nie porażka harnessu.
6. **Trend (`scripts/progress.py`, 20 commitów):** drabina etapów 02 i 03: 3 → 6, 01 bez zmian (3; nigdy kod w całości `verified` ani metody hipotezy w CSV); praca 2–3× dłuższa; recenzent zaakceptował raz (02, 7.12); cofnięć `verified` w kodzie przybywa; czas do pierwszych danych bez poprawy. Praca 01 z 8.12: ~9900 słów, 0 cytowań.

## §LXI.2. Wdrożone (2026-12-08)

1. **Wartości `assert` w znalezisku** (`verification/findings.py`, `_with_assert_values`): bez linii wyjątku znalezisko niesie `assert …` z pytesta i ewentualne `where …` (`test_len: assert 2 == 3 (where 2 = len([1, 2]))`); przy `AssertionError: komunikat` dochodzi `(assert …)`; przycięte do 160 znaków. Odcisk „ten sam błąd” (`failure_kinds._issue_signature`, `plik:reguła` z surowego raportu) i atrybucja (`attribution.py`) bez zmian. Test: `tests/building/test_what_a_builder_is_shown.py::test_a_failed_assert_shows_the_values_it_compared`. Wynik: pytest 731 passed; `ruff` czysto.
2. **Metryki:** `scripts/progress.py` po audycie — `1st%` ściśle (bez FAIL i odrzuceń od startu zadania; `repair_attempts` zaniża przez `TEST_REVIEW`), rysunki różne zamiast wzmianek, słowa prozy (bez listy braków, wskaźników, powtórzeń akapitów), cofnięcia rozbite na kod i rozdziały.

## §LXI.3. Otwarte (czekają na decyzję)

- 02: pierwszeństwo między `setting_outside_parameters` a `IMPORT_OUTSIDE_SPEC` — przeplanowanie poszerza interfejs albo audytor nie blokuje stałej, której interfejs nie przewiduje.
- 03: przy `No shape named X` wskazać pisarzowi definicję węzła X albo kompilować rozdział przy jego kontroli; etykieta `POINTER_BROKEN` dla błędu PDF.

**Do sprawdzenia w przebiegu na żywo:** czy po zmianie §LXI.2.1 testerzy przy porażce `assert` zmieniają oczekiwanie/dane testu zamiast przeprojektowania modułu (mniej `TASK_DEFERRED` + `REDESIGN_STARTED` po `pytest:assert`).

# §LXII. Autor w pętli: rozmowa zamiast pytań zamkniętych, uwagi zamiast „wstrzymaj” (2026-12-09)

## §LXII.1. Zgłoszenie użytkownika

Zrzut zakładki Pytania: „Bramka promotora GATE_2_METHODOLOGY_APPROVAL: czy zatwierdzasz ten etap? Wstrzymanie kończy przebieg.” — bez treści, którą się zatwierdza, z wyborem tylko między zatwierdzeniem a zabiciem przebiegu (`HITL_PAUSED`). Użytkownik: pytania mają być co najmniej tak/nie, a podstawowo ABC z możliwością wpisania własnej odpowiedzi; agent dopytuje, aż zrozumie, także o preferencje (styl kodu itd.); zatwierdzenia mają być dobrze przedstawione, a odmowa ma prowadzić do dalszych pytań i poprawy, nie do końca przebiegu — „celem jest jak najlepsza praca, nie kończenie w połowie”.

## §LXII.2. Wdrożone

- **Kanał** (`core/human.py`): pytanie ma `details` (markdown: co autor ocenia) i `free_text` (własna odpowiedź obok opcji); `accepted_answer` — opcja albo niepuste słowa, gdy pytanie na nie pozwala. `HUMAN_ASKED` niesie oba pola. `AuthorChannel` przyjmuje `details`/`free_text`; `_ask_author(..., free_text=)` w `run/gates.py`.
- **Wywiad** (`benchmarks/experiment.interview`): rundy; agent dostaje `conversation` (pytania z odpowiedziami) i zwraca `understood` + pytania (≤3 na rundę, 2–4 opcje, tak/nie = 2 opcje, każde z własną odpowiedzią); koniec, gdy rozumie albo nie pyta. `MAX_ROUNDS = 8` to bezpiecznik na model, który nigdy nie mówi „rozumiem”. Prompt `topic_interviewer.md` przepisany: badanie **i** preferencje autora co do kodu (styl, paradygmat, biblioteki) i pracy (ton, nacisk, rysunki); dopytywanie przy niejasnej lub sprzecznej odpowiedzi. Odpowiedzi trafiają do tematu, który czytają planista, koderzy i pisarze (`builder` → `user_prompt`).
- **Bramki** (`run/gates._author_review`, `run/gate_summary.py`): z autorem w przebiegu (`ask_author`) bramka pokazuje w `details` to, co się zatwierdza — GATE_1: teza, porównanie, hipoteza, metryki, rozdziały z podrozdziałami, moduły (po zarysie, **przed** interfejsami); GATE_2: interfejsy modułów jako kod; GATE_3: rozdziały z liczbą słów i status hipotezy. Opcje „Zatwierdzam” / „Mam uwagi” (→ pytanie „co zmienić”, sam tekst) albo od razu własne słowa. Uwagi (`texts.author_gate_notes`, „przeważają nad krytykiem”):
  - GATE_1 → `_outline_stage` z uwagami (rewizja zarysu), pytanie ponownie (`stages._outline_by_author`);
  - GATE_2 → moduł nazwany w uwadze jest otwierany ponownie (`reopen`), bez nazwy — rewizja zarysu; potem `_converge` i pytanie ponownie;
  - GATE_3 → `_author_notes` czyta recenzent w osobnej rundzie, także po wyczerpaniu `MAX_REVIEW_ROUNDS`; każda uwaga = blokujące znalezisko `blocking_kind: author_request` (nowe w `BLOCKING_KINDS` i prompcie `thesis_reviewer.md`), drogi jak w recenzji (rozdział → pisarz, metoda/kod → moduł). Bez kontroli „brak postępu” w tej rundzie. Uwagi, z których recenzent nic nie zrobił → `_author_notes_unused` i następne pytanie bramki mówi o tym autorowi.
  - Bez autora (benchmark) nic się nie zmienia: `_check_hitl_gate` jak dotąd. `gate_by_human`, `GATE_REJECT` usunięte; runner nie podaje już `gate_approval_callback` przy `--ask-human`. Zdarzenia `AUTHOR_APPROVED`, `AUTHOR_NOTES`, `AUTHOR_NOTES_READ`.
- **Wybór kierunku** i **HITL architekta** też przyjmują własne słowa: własny kierunek = `{title, proposal, builds_on: "none: …"}` (zarys nie musi opierać bazy na pracy z puli).
- **Viewer:** `LiveQuestionCard` — `details` przez `renderMarkdown` w przewijanym polu, przyciski opcji, pole tekstowe (Ctrl+Enter / ikona wysyłania); `answerQuestion` przez `acceptedAnswer` (`shared/utils/human.ts`, 400 dla pustej odpowiedzi); historia pokazuje własną odpowiedź jako chip.
- **Testy:** `tests/orchestration/test_author_at_the_gates.py` (uwagi do zarysu → rewizja i ponowne pytanie, „Mam uwagi” → pytanie o treść, zarys i interfejsy w `details`; uwaga z nazwą modułu otwiera tylko ten moduł; bez autora nikt nie jest pytany; uwagi do pracy → recenzent ponad budżet → rozdział odesłany; uwagi bez skutku → informacja przy następnej bramce), `test_experiments_with_the_author.py` (rundy z własną odpowiedzią i dopytaniem, bezpiecznik, `accepted_answer`), architekt (własne słowa przyjęte, puste nie), viewer `acceptedAnswer`. Mock wywiadu: jedna runda, potem `understood`.

## §LXII.3. Otwarte

- Nie sprawdzone na żywo: czy qwen dopytuje sensownie i kończy (`understood`) przed bezpiecznikiem; jak długie są `details` bramki 2 przy wielu modułach.
- Uwagi do GATE_2 trafiają do modułu tylko po nazwie pliku w tekście; uwaga opisowa („klasa agenta…”) idzie przez zarys.
- Wygląd karty nie obejrzany w przeglądarce (viewer nie był uruchomiony).

# §LXIII. „Eksportuj i wstrzymaj”, import LaTeX-a z uwagami, kontekst pytań; rozdział odesłany = poprawka (2026-12-09)

## §LXIII.1. Zgłoszenie użytkownika

Brakuje przycisku, który wstrzymuje przebieg i daje pobrać gotowy LaTeX, a potem pozwala wgrać go z poprawkami (przeciągnij i upuść) i wpisać, co się nie podoba; zmiany i uwagi od razu ocenione, przeplanowanie i dalej — albo „kontynuuj bez uwag”. Pytania na starcie są bez kontekstu: nie widać, na jakiej podstawie są propozycje, nie ma linków do artykułów. Przy okazji (analiza 02/03 z 8.12): podział pisania na podrozdziały nie działa w ścieżce odesłania — rozdział cofnięty przez `_requeue_stale_chapters` szedł ścieżką pierwszego pisania (bez znacznika naprawy) i był pisany od nowa w całości (03: 3.1 i 3.2 po 7 razy, cztery razy w `D2_6` przez jeden błąd TikZ „No shape named heap”; 02: 10 z 16 podrozdziałów dwa razy). Bez naprawy tego pierwszy nieaktualny wskaźnik skasowałby poprawki autora.

## §LXIII.2. Wdrożone

- **§LXIII.0 — odesłany rozdział = poprawka podrozdziałów winnych.** `_requeue_stale_chapters` ustawia `revise_sections` (`run/send_back_scope.sections_at_fault`): podrozdział, w którego tekście jest zmieniony/zepsuty wskaźnik, cytat znaleziska (`passage`) albo pole `section`. Błąd LaTeX-a wskazuje podrozdział z komentarza `%% adk:N.k` nad linią błędu (`factual_audit.pdf_error_section`; `Finding(section=…)` w `_pdf_failure_report` i `_chapter_compile_findings`). Builder: `revise_sections` w zadaniu = ścieżka poprawki; lista niepusta → `revise_section_task` na każdy, pusta → Form B (tylko zmieniane podrozdziały).
- **Znaczniki w LaTeX-u** (`thesis_layout._body_headings` / `_section_marks`): przed `\section` z numerem z `### N.k` komentarz `%% adk:N.k`, przed `\chapter` — `%% adk:N` (token przechodzi przez escaping, potem staje się komentarzem). Kompilacja bez zmian.
- **Pauza** (`run/pause.py`): `state/pause_request.json` → w `_task_order` między zadaniami i w pętli obrony `_pause_if_requested`: eksport `state/export/praca.zip` (`_thesis_latex` + `compile_symbolic_references` + `_sanitize_unresolved_latex_tags`, bib, rysunki, pliki klasy), pytanie `ask_human(kind="pause")` z podsumowaniem pracy w `details`. Proces żyje i czeka — działa też dla własnej pracy (której nie da się wznowić `--resume-from`). Pauza nie wymaga `--ask-human`.
- **Import** (`run/author_import.py`): `.tex` albo zip (`thesis.tex` lub jedyny `.tex`, opcjonalnie `references.bib`, który zastępuje bib przebiegu, gdy różny). `split_marked` dzieli po znacznikach, `changed_parts` porównuje z eksportem (białe znaki bez znaczenia): zmieniony podrozdział/początek rozdziału → diff; preambuła, bibliografia, usunięty lub nowy znacznik → uwaga, bez zgadywania.
- **Ocena i trasy:** każda zmiana autora → znalezisko `edit_section` z `sections` → `_send_back(by_author=True)` → zadanie `P<n>_<i>` (`by_author`, `revise_sections`, opis `texts.author_section_task` z diffem i „przenieś wiernie, wartości zostają wskaźnikami”). Uwagi → nowy agent `verification/author_feedback_triage.md` (tylko umiejscawia, nie ocenia racji autora) → `review_findings` → te same trasy: tekst → pisarz, metoda/kod → `_mark_failed` → przeprojektowanie. Uwaga, której agent nie umieścił → `_author_notes` dla recenzji końcowej. Zadania autora nie zużywają `VERTEX_BUDGET`.
- **Ochrona poprawek autora:** sekcja zapisana zadaniem `by_author` dostaje `last_writer.author_edited` (trwałe przez kolejne zapisy); jej późniejsze poprawki niosą `texts.AUTHOR_EDITED_SECTION` (zachowaj sformułowania autora, tylko edycje).
- **Kontekst pytań:** `_ask_author(details=)`. Kierunek badań: `gate_summary.directions_summary` — każdy kierunek z luką, propozycją, hipotezą, metryką i pracą bazową jako link `[Tytuł (rok)](url)`, plus przeczytany stan wiedzy z linkami. Wywiad: pole `why` pytania (już w prompcie) pokazane jako „Dlaczego pytam”. Architekt: `rationale` i agent, który nie daje rady.
- **Viewer:** `LivePauseButton` (+ „wstrzymam po bieżącym zadaniu”), `LivePauseCard` (pobierz zip, strefa przeciągnij-i-upuść / klik, chip pliku z usunięciem, uwagi, „Wyślij poprawki i kontynuuj” / „Kontynuuj bez uwag”), `POST /api/live/pause`, `GET /api/live/export`, `POST|DELETE /api/live/import`, `shared/utils/authorImport.ts`, `formatBytes`. Diagram przepływu: `s_pause` → `author_feedback_triage` → powrót do kolejki.
- **Testy:** `tests/orchestration/test_pause_and_author_import.py` (znaczniki po escapingu, podział i diff, zip, sekcja błędu PDF, sekcje winne, odesłanie z `revise_sections`, builder pisze tylko 3.2, „Kontynuuj bez uwag” bez pracy i z gotowym zipem, poprawka + uwaga → zadania `P1_*` na właściwych sekcjach, linki kierunków), `test_experiments_with_the_author.py` (`why` → `details`), viewer `authorImport.test.ts`.

## §LXIII.3. Otwarte

- Nie sprawdzone na żywo: kompilacja pobranego zipu poza harnessem (tectonic), wygląd karty pauzy, jak wiernie qwen przenosi diff LaTeX-a do Markdowna.
- Zmiana w tabeli wyników / rysunkach dołożonych przez szablon trafia do ostatniego podrozdziału rozdziału wyników (są w jego części), a nie do danych.
- Pauza w trakcie planowania (przed kolejką) czeka do pierwszego zadania; planowanie ma własne pytania bramek.
- Punkty 2–3 z analizy 8.12 (za mało podrozdziałów w planie, za krótkie podrozdziały) — bez zmian, czekają na decyzję.

## §LXIII.4. Uwagi po wdrożeniu (9.12): „Wznów od tego stanu” i poprawki po końcu przebiegu

- „Wznów od tego stanu” znika, gdy przebieg trwa (`useRunGoing`) — wznawianie biegnącego nie ma sensu.
- Skończony przebieg: „Pobierz LaTeX” (zip jak przy pauzie) i w oknie wznowienia strefa na poprawiony LaTeX + uwagi → `main.py --resume-from … --author-feedback <folder>` → `_take_feedback_folder` przed kolejką: te same trasy co przy pauzie (`P<n>_*`, triage uwag, przeprojektowanie). LaTeX bez znaczników (sprzed §LXIII) → różnica całości jako jedna uwaga. Własną pracę też da się wznowić (`--experiment --resume-from`).
- Sprawdzone na mocku na kopii 02 (osobny `output_root`): `[POPRAWKI AUTORA] 0 zmienionych części, 2 uwag` → `AUTHOR_FEEDBACK_TAKEN sent_back` → `P1_1` na rozdziale 1 → przeprojektowanie `R1_*` → `COMPLETED_WITH_GAPS`.
- Otwarte: przy wznowieniu własnej pracy odpowiedzi z wywiadu mogą nie wrócić do tematu (temat czytany od nowa z `experiment.json`).

# §LXIV. Własny projekt przy starcie: przeciągnij-i-upuść albo GitHub, audyt bez instalowania (2026-12-09)

## §LXIV.1. Zgłoszenie użytkownika

Podawanie nazwy folderu w `adk` przy własnej pracy jest niewygodne — ma się dać upuścić pliki albo podać GitHuba, a harness ma je skopiować, zaudytować i sprawdzić, czy są wszystkie paczki. Decyzje: GitHub = `git clone` tylko publicznych; paczki — tylko raport, bez instalowania; kod = istniejący projekt (brownfield), dane do przestrzeni roboczej, notatki/szkic (md, tex) jako materiał autora.

## §LXIV.2. Wdrożone

- `adk/benchmarks/intake.py`: `extract_zip` (bez wyjścia poza folder, zdejmuje jeden folder główny jak w zipie GitHuba), `project_files` (rodzaje `code`/`tests`/`config`/`data`/`notes`/`unreadable`/`other`; pomija `.git`, `.venv`, `node_modules`…, sekrety `.env`/klucze, pliki >2 MB, >400 plików), `audit` (importy z AST minus lokalne i stdlib, `missing_imports` przez `find_spec`, zadeklarowane w `requirements*.txt`/`pyproject.toml` i niezainstalowane, błędy składni, punkty wejścia) → `report.json`; CLI `python -m adk.benchmarks.intake <folder>`.
- `experiment_spec`: `"input"` w `experiment.json` → `initial_workspace_files` (kod, testy, zależności, dane; `task_type="evolution"`) i `author_material` w temacie (co jest, czego brak — „nie używaj, zastąp zainstalowanymi”, notatki autora ≤12k znaków). Przy wznowieniu pliki nie są wgrywane ponownie (stan z `--resume-from`).
- Viewer: strefa upuszczania (zip albo wiele plików) i pole GitHub w formularzu własnej pracy, raport audytu `LaunchIntakeReport`, endpointy `/api/intake/upload` i `/api/intake/github`, kopia do `experiments/<nazwa>/input` przy starcie. `adk/workspace/intake/` w `.gitignore`.
- Testy: `tests/orchestration/test_own_project_intake.py` (rodzaje i sekrety, audyt braków i składni, zip-slip, CLI, spec z `input`, limit notatek), viewer `intake.test.ts` (adres GitHub, ścieżki plików). Sprawdzone ręcznie: klon `octocat/Hello-World` + audyt; nieistniejące repo kończy się od razu błędem (bez pytania o hasło).

## §LXIV.3. Otwarte

- PDF i docx są w raporcie jako „nieczytelne” — w środowisku nie ma `pypdf`/`python-docx`; szkic w PDF trzeba podać jako md/tex.
- Upuszczony folder (nie zip) przeglądarka podaje jako jeden pusty wpis — folder trzeba spakować albo zaznaczyć pliki.
- `experiments/<nazwa>/input` nie jest w `.gitignore` (jak reszta eksperymentu) — duży projekt autora trafi do commita z wynikami.
- Nie sprawdzone w przeglądarce (wygląd formularza i raportu).

# §LXV. Viewer, który nie stoi, i przebieg, który przeżywa restart viewera (2026-12-09)

## §LXV.1. Zgłoszenia

Widok na żywo często stał i trzeba było go ręcznie odświeżać. Przycisk „Eksportuj i wstrzymaj” był dostępny przy pustej pracy. Pytania: opcje obok siebie z pierwszą wyglądającą na zaznaczoną, pytania zbyt zamknięte („jakiej metryki” — a może kilku). Panel uruchamiania nieuporządkowany (konsola, start i zatrzymanie razem, kolejka innej szerokości). W trakcie prac przebieg 01 (cabbage, `--ask-human`) padł.

## §LXV.2. Przyczyny i poprawki

- **Stary koniec w nowym przebiegu.** Ponowne uruchomienie zadania kasuje piaskownicę, wznowienie zapisuje `events.jsonl` od nowa (od migawki — krótszy). Strumień cofał offset po cichu, strona doklejała nowe zdarzenia do starych i ostatni `RUN_END STOPPED` zostawał — biegnący przebieg wyglądał na zatrzymany. Teraz `logChunk` rozpoznaje log zapisany od nowa (krótszy albo inna pierwsza linia) i strumień wysyła `run` (strona zaczyna od zera). Test: `shared/utils/events.test.ts`.
- **Piętrzące się zapytania.** `useLauncher` ×3, `useRunQueue` ×2 i `useHumanQuestion` miały własne `setInterval` bez czekania na odpowiedź. `usePoll`: jeden licznik na adres, bez nakładania się zapytań.
- **Przebieg 01 padł na `print`.** Edycja `viewer/server/` przeładowała serwer viewera i zamknęła potok wyjścia procesu; następny `print` (drugie pytanie wywiadu) rzucił `OSError [Errno 22]`. Wcześniej strażnik `markDeadRun` dopisał mu fałszywe `RUN_END STOPPED process_gone`, bo `harness.pid` powstawał dopiero w `orchestrator.run()`, po wywiadzie. Poprawki: `core/console.survive_lost_console` (konsola to tylko podgląd), `runner.py` zapisuje `harness.pid` przed wywiadem.
- **Eksport bez tekstu.** „Pobierz LaTeX” (nagłówek, okno wznowienia) tylko gdy jest `thesis.md` i LaTeX (`RunFiles.latex`, `thesisExport.hasThesisLatex`); „Eksportuj i wstrzymaj” dopiero po pierwszym napisanym fragmencie (`authorImport.thesisWritten`); karta pauzy bez eksportu pokazuje tylko uwagi (`HumanQuestion.exported`).
- **Pytania.** Opcje jedna pod drugą, nic nie wybrane z góry, „polecane” przy pierwszej, „Wyślij”; `multiple` (pola wyboru), interviewer ma regułę: nie wymuszaj jednej odpowiedzi, gdy opcje się nie wykluczają.
- **Przebieg przeżywa restart viewera.** `launcher.ts` trzymał proces, konsolę i koniec w pamięci modułu; restart serwera viewera gubił je (brak Zatrzymaj, brak końca dla kolejki), a w dev przez chwilę obsługiwały zapytania dwie kopie modułu (Stop i status widziały różne stany). Teraz stan jest na dysku: wyjście procesu idzie do `viewer/.data/launch.log` (nie potoku), przebieg to rekord `launch.json` (pid, argumenty, `stopped`, `endedAt`), status czyta oba za każdym razem, Zatrzymaj zabija PID z rekordu. Koniec obsługuje raz ta kopia, która przemianuje rekord (`renameSync` → `launch.ending.json`): `exit` procesu albo strażnik co 1 s (proces nie żyje 2 tyknięcia). `runQueue` czyta plik przy każdym wywołaniu, bez pamięci podręcznej.
- **Panele.** `CommonSidePanel` (jedna szerokość, akcje na dole): Uruchom (formularz w sekcjach `CommonFormSection`), Kolejka, Konsola (stan, wyjście, Zatrzymaj). „Twój projekt”: przełącznik Bez plików / Mam projekt, potem Pliki lub zip / GitHub.

## §LXV.2a. Dalsze poprawki (9.12, po liście otwartych)

- **Wznowienie własnej pracy gubiło odpowiedzi z wywiadu.** Wznowienie pomija wywiad, a temat z odpowiedziami żył tylko w pamięci (`current_user_prompt`). Teraz `orchestrator._set_user_prompt` zapisuje go do `state/user_prompt.md` (też po decyzji autora u architekta). Plik jest w `snapshots.STATE_FILES`, więc trafia do migawek i wznowień, a `run(resume=…)` czyta go zamiast podanego tematu. Test: `tests/orchestration/test_resume_keeps_the_topic.py`.
- **Obce pismo w tekście.** qwen wtrąca rosyjskie albo chińskie słowa. `ref_compiler.foreign_words`: litera ani łacińska (z diakrytykami), ani grecka, nowy problem tekstu `FOREIGN_SCRIPT`. Kompilator wskaźników go zgłasza, a `thesis_checks.text_problem_findings` umieszcza go w podrozdziale, jak pozostałe problemy tekstu.
- **Za mało podrozdziałów, za krótkie podrozdziały (analiza 8.12, pkt 2–3).**
  - Zmierzone: 02 (magisterska) miało 16 podrozdziałów przy wskazówce 22–28; mediana podrozdziału to 536 słów w 01 i 704 w 02 przy 800–1100.
  - Bez limitów (pamięć „miękkie wskazówki”). Krytyk zarysu dostaje policzone `structure.sections_per_chapter` / `sections_in_all` / `sections_guidance` (`outline.SECTIONS_GUIDANCE`, `section_facts`). Poniżej zakresu blokuje raz, z tematami brakujących podrozdziałów, jak sugestię modularności.
  - Recenzent pracy dostaje `words_per_section` i `section_words_guidance` (`thesis_checks.section_words`). Podrozdział wyraźnie krótszy, któremu brakuje treści, daje `edit_section` z tym, co dopisać; sama długość to nie ustalenie.
- **Pliki autora w docx itp.** `intake.note_text` czyta `.docx`, `.odt`, `.pptx` (zip + XML, slajdy w kolejności) i `.ipynb` (komórki markdown i kodu) bez nowych paczek, a `.pdf` przez `pypdf` (dodany do `requirements.txt` za zgodą autora; czytanie kończy się po `MATERIAL_CHARS` znaków, uszkodzony plik daje „nie da się odczytać”). Nieczytelny zostaje tylko stary `.doc`.
- `.gitignore`: `adk/workspace/experiments/*/input/` (projekt autora, może być prywatny).
- Zip z LaTeX-em (pauza i viewer) ma `README.txt`: Overleaf → Compiler: XeLaTeX, kompilacja lokalna, nie usuwać `%% adk:`.

## §LXV.3. Sprawdzone

Mock własnej pracy z pytaniami uruchomiony przez API Startu, strona otwarta cały czas bez odświeżania, co 2 s status na stronie porównany z logiem: zero rozjazdów; wywiad, kierunek, bramki 1–3 odpowiedziane przez interfejs; „Eksportuj i wstrzymaj” pojawił się po pierwszym tekście; zip z pauzy skompilował się samodzielnie (tectonic); „Kontynuuj bez uwag”; COMPLETED bez odświeżenia; wznowienie po końcu — strona od razu RUNNING, potem COMPLETED. Restart viewera w trakcie mocka (edycja pliku w `server/`): status i konsola dalej widoczne, Zatrzymaj → `running=false` w 1 s, `RUN_END STOPPED by: viewer` w logu.

# §LXVI. Audyt XXXVI — przebieg 9.12 (01, 02) i przegląd użycia hipergrafu (2026-12-10)

## §LXVI.1. Dlaczego przebiegi 9.12 się nie kończą

Oba `COMPLETED_WITH_GAPS`. 01: „PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: src/experiment.py”; 02: `THESIS_REVIEW_NO_PROGRESS` (uwagi 9 → 7 → 10).

- **01 — zakleszczenie audytor ↔ tester.** Od 11:32 każde zadanie `src/experiment.py` (D1_3, R4_1, D2_1) pada na `CODE_AUDIT test_fits_code [tests/test_experiment.py > test_run_grid_search_structure]`. Ustalenie dotyczy testu, ale `_blame` nie rozpoznawał formatu `[plik > funkcja]` (`_workspace_paths_in`), więc wina spadała na moduł i `seed_coder`. Koder testu zmienić nie może (`R4_1_FIX1`, `D2_1_FIX2` odrzucone), a zadanie testu czeka na `verified` modułu (`TASK_WAITING` T9, D1_4, D2_2). Dwie rundy przeprojektowania i dwie przeplanowania na coś, czego nikt nie mógł naprawić.
- **01 — otwarte ustalenia przeżywają zmianę planu.** A3 („plan mówi `alpha=0.1;gamma=0.9`”) zostaje otwarte po dwóch przeprojektowaniach, których plan już tego nie mówi; otwartych przybywa (A3 → A3, A7 → A3, A7, A8, A9).
- **02 — pisarz obwiniany o nieaktualne wyniki.** R4_1 zmienił `run_experiment.py`, padł bez nowego przebiegu; `results.csv` został `verified`, rozdziały 4 i 5 wróciły do pisarza i padły na „CSV file 'results.csv' is older than Python source code” (V1_3, V2_3 → `failed`). `ref_compiler` sądził świeżość po czasach modyfikacji wszystkich `.py`, H po odcisku `R:run` — dwa kryteria, sprzeczne.
- **02 — recenzja bez pamięci.** Recenzent czyta od zera każdą rundę (brak rejestru otwartych uwag jak w audytorze kodu) → nowe uwagi co rundę, brak zbieżności. Nie zakleszczenie, ale nigdy akceptacja (otwarte, poza §LXVI.4).
- Mniejsze: `setting_outside_parameters` każe czytać `WINDOW_SIZE` z `params.py`, bramka odrzuca import (`IMPORT_OUTSIDE_SPEC`) — kosztowało rundę, rozwiązało się `SPEC_CHANGED`; koder 02 czterokrotnie wysyła `ast_edits` nazwane po module (model).

## §LXVI.2. Wdrożone 10.12 (poprawki 1–3)

1. `verification/verdict._blame`: `CODE_AUDIT … [plik > …]` obwinia plik, który nazywa; test → `seed_tester` (ścieżka szybkiej naprawy już umiała celować w test).
2. `verification/code_audit`: otwarte ustalenia związane z odciskiem interfejsu modułu z planu; nowy interfejs → `CODE_AUDIT_RESET`, moduł czytany od nowa (interfejs w odcisku czytania); `plan` w `CODE_AUDITED`, odtwarzane przy wznowieniu.
3. `building/write_gate._record_written`: zapis kodu członka P/C `R:run`, który zmienia odcisk → `results.csv` `stale` (`RUN_CODE_CHANGED`), rozdziały czekają (`readiness`); `ref_compiler.compile_symbolic_references(check_freshness=False)` w `document_audit` (świeżość rozstrzyga odcisk tuż wyżej).

Testy: `test_a_test_fitted_to_the_code_goes_to_the_tester_not_the_coder`, `test_a_new_planned_interface_settles_the_open_findings`, `test_a_write_to_the_experiment_code_makes_the_results_stale_so_chapters_wait`, asercja `check_freshness` w `test_symbolic_pointers_and_citations`. Bez poprawek 3 nowe testy padają; pełny zestaw 771/771, ruff czysty.

## §LXVI.3. Przegląd: gdzie harness omija hipergraf

Wspólny wzór wszystkich trzech błędów: H zna odpowiedź, a decyzję podejmuje struktura obok.

- **A. Plan zapisany dwa razy.** Tekst interfejsu (docstringi) tylko w `blueprint.interfaces`, σ w `I.spec`. `_change_spec` (`SPEC_CHANGED`) zmienia tylko σ, `_apply_amendment` oba. Migawki 01: po R1_1 σ `params.py` ma `WINDOW_SIZE`, blueprint nie. `_context_for` daje agentowi σ z H i tekst z blueprintu (sprzeczny ładunek); audytor, przeplanowanie, `_planned_names` czytają blueprint, bramka H; przeprojektowanie buduje H z blueprintu i gubi zmiany zrobione tylko w H. `parameters` nie ma w H.
- **B. Kolejka zadań obok H.** Zadanie nie niesie wierzchołka; `vertex_of` czyta rozdział z opisu (`Chapter N`), `_requeue_stale_chapters` pisze „Chapter {n}:” po to, by trafić. Stan `stale`/`failed` → zadanie tylko przez funkcje sklejające (`_requeue_stale_chapters`, `_requeue_blamed`, R/D/V/Q), nikt nie sprawdza pokrycia (poza `uncovered` w przeplanowaniu). Przeprojektowanie wyrzuca wszystkie TODO/WAITING (zadania V z uwagami recenzenta giną).
- **C. Ustalenia jako napisy** — lokalizacja odzyskiwana wyrażeniami (~50 w `routing`, `attribution`, `findings`, `failure_kinds`, `factual_audit`); dwie klasy `Finding`. Część to uczciwe czytanie wyjścia pytesta/ruffa. Pułapka: podklasa `str` z polami traci je w JSON (historia, zdarzenia).
- **D. Stan wierzchołków w pamięci:** `_values_changed`, `_pointers_broken` (jedyna droga rozdziału `stale` do kolejki; nieodtwarzane przy wznowieniu), `_amendments`, `_reviewed_tests`, `_pending_review`, `_refusals_by_vertex`, `_code_audit_open`, `_review_open`.
- Mniejsze: kolejność rozdziałów z tytułu (`tasks._NEEDS_NO_CODE`) zamiast `role`; moduł testu odgadywany z nazwy w `build_from_plan`, choć planista go zna; agent z nazwy pliku (`_agent_for_path`) — kosmetyka, pomijamy; cykl „test czeka na `verified` modułu” — wycofany (poprawka 1 go przerywa, reguła ma powód).

## §LXVI.4. Plan (decyzja użytkownika 10.12: wszystko)

- **H1.** Tekst interfejsu w `I.spec["interface"]` jako jedyne źródło: σ liczone z niego, każda zmiana planu (`_change_spec` przez `stub_source` pliku, poprawka, przeplanowanie, przeprojektowanie) przez jedną funkcję; `blueprint.interfaces` eksportem (czyta go viewer); `parameters` w `R:run.spec`; odczyty `entry`/`plots`/`metrics`/`parameters` z H.
- **H2.** Pole `vertex` w zadaniu przy tworzeniu (`_task_vertex` czyta je pierwsze, opis tylko dla starych kolejek); alarm `VERTEX_WITHOUT_TASK` w planiście, bez automatycznych zadań — najpierw pomiar na benchmarku.
- **H3.** Powody `stale` (zmienione wartości, zepsute wskaźniki) w `Vertex.history`; rozdział `stale` wraca do kolejki ze stanu H, także po wznowieniu.
- **H4.** Kolejność rozdziałów z `role`; moduł testu jawnie z planu (`tests_module` w zadaniu testu).
- **H5.** `test_fits_code` nie blokuje modułu: wierzchołek testu `stale` z ustaleniem, zadanie testera.
- C — stopniowo, źródło po źródle, gdy błąd pokaże zawodny parser (typowane ustalenie zapisywane jako słownik).

## §LXVI.5. Wdrożone 10.12 (H1–H4, H5 w zmienionej postaci)

- **H1.** `build_from_plan` trzyma tekst interfejsu w `I.spec["interface"]` (σ liczone z niego) i `parameters` w `R:run.spec`. Jedna droga zmiany interfejsu po zbudowaniu H: `SpecGateMixin._set_interface` (σ, nowi użytkownicy z kontrolą cyklu, kopia w blueprincie); używają jej `_change_spec` (nowy interfejs = `stub_source` pliku; przy jakiejkolwiek odmowie nic się nie zmienia) i `_apply_amendment`. Odczyty przez `building/plan_facts.py`: `planned_interfaces(h, blueprint)` i `plan_setting(h, blueprint, key)` — H wygrywa, blueprint tylko dla H sprzed 10.12. Przepięte: kontekst agenta, materiał pisarza, `_planned_names`, audyt implementacji, przeprojektowanie (zaczyna od interfejsów z H), przegląd testu, akta przeplanowania, `_amend_spec_if_wrong`, audytor kodu, `step`, `builder`, `verdict`, `document_audit`, recenzja. Blueprint w trakcie przebiegu zapisują tylko planowanie, przeprojektowanie i `_set_interface`.
- **H2.** Zadania niosą `vertex` od utworzenia (`planned_tasks`, `RC`, `D`); `_task_vertex` czyta je pierwsze, a zadaniu bez niego (stara kolejka, odpowiedź przeplanowania) wylicza raz i przypina. `_report_uncovered` przy wyczerpaniu kolejki → `VERTEX_WITHOUT_TASK` (wierzchołki kodu, testu, rozdziału poza `verified`/`failed` bez otwartego zadania, z `waits_for`); tylko alarm — decyzja o zadaniach po pomiarze na benchmarku.
- **H3.** `SchedulerMixin._send_chapter_back(vertex, reason, found)`: powód w `Vertex.history` (`sent_back`, `issues`, `sections`, `pdf` — miejsce ustalenia policzone od razu, bo pola `Finding` nie przeżywają JSON-a) i `stale`. `_requeue_stale_chapters` czyta niewzięte wpisy z H (także po wznowieniu); weryfikacja rozdziału zamyka `POINTER_BROKEN`. Słowniki `_values_changed` / `_pointers_broken` usunięte.
- **H4.** `planning/tasks`: kolejność rozdziałów z `role` (`introduction`, `literature` przed kodem), tytuł tylko bez roli; zadanie testu niesie `tests_module`, `build_from_plan` bierze z niego moduł testu. Skutek w nagranym 03: „Wprowadzenie” (rola `introduction`) pisane przed eksperymentem — wymyślony wiersz łapie odesłanie (`POINTER_BROKEN`), nie werdykt rozdziału (`EVIDENCE` w `recorded_pathfinding` zmienione).
- **H5 — nie w zaplanowanej postaci.** „Moduł `verified`, test `stale`” jest gorsze: przy złym module i dopasowanym teście (dokładnie 01 z 9.12) nowy, poprawny test padający na module obciążyłby test (moduł `verified` + świeży test, §XIV Q2), a „własne zadanie testera” dokłada rundę (test → `_requeue_blamed` → ponowny audyt) wobec szybkiej naprawy testera w zadaniu modułu, którą daje poprawka 1. Wdrożona część: tester w naprawie dostaje tylko ustalenia audytora o swoim pliku (`code_audit.audited_file`, `repair._repair_task`).

Testy: `test_a_contract_change_changes_the_one_interface_agents_read`, `test_the_experiment_settings_are_read_from_h_and_from_the_blueprint_only_before_it`, `test_a_task_keeps_its_vertex_and_an_unfinished_vertex_without_a_task_is_reported`, `test_a_chapter_sent_back_is_requeued_from_h_after_a_resume`, `test_a_test_joins_the_module_its_task_names_not_the_one_its_name_suggests`, kolejność z ról w `test_the_tasks_follow_from_the_outline_and_the_interfaces`, `test_the_tester_repairs_only_what_the_auditor_found_in_its_test`. Testy, które zmieniały fakt planu tylko w blueprincie, używają `tests/support/planned_projects.set_plan_facts` (H + kopia). 777/777, ruff czysty.

Otwarte: pomiar `VERTEX_WITHOUT_TASK` na benchmarku; recenzja pracy bez rejestru otwartych uwag (§LXVI.1 → §LXVI.6); C stopniowo.

## §LXVI.6. Recenzja z rejestrem otwartych uwag; obciążenie promptów (10.12)

- **Rejestr recenzenta** (jak audytor kodu): uwaga blokująca dostaje id (`R1`, `R2`, …; `_review_last_id`, odtwarzane z `THESIS_REVIEWED.last_id`). Kolejna runda daje recenzentowi `open_findings` (w czytaniu po częściach: uwaga rozdziału w czytaniu tego rozdziału, reszta w czytaniu całości), recenzent ocenia każdą (`open_findings_status`: `fixed` / `withdrawn` / `still_open`), a w `findings` daje tylko nowe. Uwaga bez oceny zostaje otwarta. Czerwony zespół dostaje wciąż otwarte jako `already_raised` i ich nie powtarza. Otwarte = wciąż otwarte + nowe blokujące; te same filtry (metoda za późno → `settled`, brak literatury). `THESIS_REVIEWED` ma `closed`, `last_id`.
- **Brak postępu po id, nie po miejscach.** Reguła „te same `(type, where)` co rundę wcześniej” była obroną przed przeformułowaniem; z rejestrem przeformułowanie nie wraca jako nowa uwaga, a mniej uwag w tym samym rozdziale to postęp, który stara reguła ucinała. Teraz: ten sam zbiór otwartych id (nic zamknięte, nic nowe). Reguła liczności (`REVIEW_ROUNDS_WITHOUT_FEWER`) bez zmian.
- Mock recenzenta zamyka podane otwarte uwagi (`fixed`); pomocnik `_reviewing` w testach domyślnie tak samo.

**Obciążenie promptów** (`scripts/prompt_load.py`, przebiegi w `adk/workspace/benchmarks`, 777 wywołań): mediana pisarza 58.7k znaków (max 122k), kodera 25.9k (dłuższa połowa pada częściej: 79% wobec 49%), recenzenta 36k. Największe:
- `task_planner` 309k w 01 z 9.12: `repair_dossier` wklejał cały `thesis.md` (85k) dla każdego niezaliczonego podrozdziału (`thesis.md#ch5.1..5.3`, rodzaj `section` przechodził warunek `kind != "chapter"`). Poprawione: część dokumentu (wierzchołek z `#`) nie ma `current_content`.
- `redteam_critic_guard` 194k — z 5.12, sprzed §LX (wtedy na obronie, z literaturą i bibliografią); obecny ładunek dzieli rozdziały przy `REVIEW_PAYLOAD_CHARS`.

Otwarte: korelacja długości promptu z porażką kodera (składniki ładunku kodera do pomiaru na następnym benchmarku).

Testy: `test_the_reviewer_judges_its_open_findings_and_does_not_read_from_zero`, `test_the_dossier_does_not_paste_the_whole_thesis_for_a_failed_section`; wznowienie sprawdza `_review_last_id`.

**Mocki 10.12** (03, 02, 01 nagrane, katalog tymczasowy): wszystkie `COMPLETED`, każdy flaw złapany; recenzja R1 otwarta w rundzie 1, zamknięta (`closed: [R1]`) w rundzie 2. Fałszywy `VERTEX_WITHOUT_TASK` w 03: `experiment.py` `impl`, jego zadanie T10 `FAILED` z `blamed: figures.py` — `_requeue_blamed` wznowił je po kolejce, a alarm stał przed nim. Zadanie `FAILED` z `blamed`, jeszcze nie wznowione, pokrywa teraz swój wierzchołek. 779/779.

## §LXVI.7. Mocki nowego przepływu (10.12) i luka: test czytany z modułem

Mocki nie przechodziły przez poprawki 1–3, H1 przy zmianie kontraktu, H5 ani przez rejestr recenzenta poza „poprawione” (audytor mocka zawsze zwracał pustą listę). Nowe błędy nagranych przebiegów (`recorded._audit`, `_amend_in_replan`, `_review`; dowody w `EVIDENCE` i `WHOLE_RUN` testu e2e):
- **01 `tester_fits_the_code`:** druga odpowiedź testera `tests/test_qlearner.py` z testem dopasowanym do kodu (`FITTED_MARKER`); audytor daje `test_fits_code` do czasu przepisania. Dowód: werdykt `failed_file` = test, `failed_agent` = `seed_tester`.
- **01 `auditor_holds_against_old_plan`:** uwaga `AUDIT_FINDING` o `baseline.py` trzymana, dopóki planowany interfejs jest ten, przy którym ją zgłoszono; moduł pada, przeplanowanie podaje `AMENDED_INTERFACE`. Dowód: `SPEC_AMENDED` i `CODE_AUDIT_RESET` dla `baseline.py` (H1 `_set_interface` i poprawka 2 end-to-end).
- **03 `reviewer_finds_code_bug` + `coder_bug_only_results_show`:** recenzent zgłasza `code_bug` w `metrics.py` (członek `R:run`), której zweryfikowana wersja różni się od czystej; naprawa po przeplanowaniu zmienia kod przebiegu. Dowód: `VERTEX_STATE` `by: RUN_CODE_CHANGED` (poprawka 3).
- **02 `reviewer_keeps_one_open`:** w pierwszej rundzie druga uwaga (rozdział 1); w drugiej pierwsza z nich `still_open`, druga `fixed`; przyjęcie w trzeciej.

**Luka znaleziona przez mock** (01 z 9.12): audytor kodu działał tylko w zadaniu modułu, a test powstaje po weryfikacji modułu — test dopasowany do kodu był czytany dopiero, gdy moduł wracał z innego powodu (tak powstało zakleszczenie 01). `step`: w zadaniu testu audytor czyta jego moduł (odcisk i tak obejmuje testy); zadanie testu blokują tylko ustalenia o tym teście, uwagi o module czekają w rejestrze na zadanie modułu.

Nie w mockach: akta przeplanowania z niezaliczonym podrozdziałem (test jednostkowy); recenzent przeformułowujący otwartą uwagę (zachowanie modelu; harness ma tylko regułę liczności).

## §LXVI.8. Przebieg 01 z 10.12 (`qwen3.6:35b`): rozdziały 1 i 2 odsyłały się nawzajem; rozdziały po kodzie

- **Objaw.** Po planie (40 min, trzy rundy głównego krytyka) pisarz zaczął od rozdziałów 1 (wstęp) i 2 (literatura). Sprawdzenie każdego kompiluje całą pracę i znajdowało w drugim `\ref_ast{params.py:…}`, „no code of the experiment reads …” — kod jeszcze nie istniał. Własny rozdział ma takie uwagi wybaczone (plik z późniejszego zadania), cudzy był odsyłany (`POINTER_BROKEN`). 8 nawrotów `TASK_REQUEUED` w 16 min, rozdział 2 `failed` po budżecie (tryb poprawek pisarza nie trafiał w `find` z LaTeX-em). W 01 z 9.12: 0 `POINTER_BROKEN` — przed kodem pisano tam jeden rozdział, a odesłanie żyło tylko w pamięci.
- **Przyczyna.** H4 (rola `literature` przed kodem — dwa rozdziały przed kodem zamiast jednego) + H3 (odesłanie trwałe w H, zawsze wraca do kolejki) + asymetria filtra „czeka na późniejsze zadanie” (własny rozdział tak, cudzy nie).
- **Decyzja autora: najpierw kod.** `planning/tasks`: wszystkie rozdziały po modułach i testach, w swojej kolejności (`_chapter_tasks` bez podziału przed/po; `_ROLES_WITHOUT_CODE`, `_NEEDS_NO_CODE` usunięte). Wskaźnik do ustawienia jest ważny dopiero, gdy kod je czyta.
- **Filtr dla cudzego rozdziału** (`document_audit._waits_for`): uwaga o pliku z późniejszego zadania, albo „żaden kod nie czyta X” przy niezapisanym jeszcze kodzie, nie odsyła innego rozdziału — jak nie oblewa własnego. Chroni przed tą samą pętlą po przeprojektowaniu.

Testy: kolejność w `test_the_tasks_follow_from_the_outline_and_the_interfaces` i `test_no_researcher_tasks_in_the_queue`; `test_another_chapter_is_not_sent_back_for_what_a_later_task_settles`. Zmienione przez nową kolejność: `test_benchmark_runner_single_task_in_isolated_tmp` (zły wskaźnik rozdziału 1 łapie jego własne zadanie, bez odesłania), `test_the_author_removes_reorders_and_adds_tasks_between_two_tasks` (prośba autora do napisanego rozdziału nie czeka na kod), dowód `writer_invents_result_row` w nagranym 03 wrócił do werdyktu rozdziału 1.

Otwarte z tego przebiegu (do decyzji): główny krytyk blokował dwa razy `seed` w `trainer.py` regułą funkcji startowej (dotyczy tylko `entrypoint`); rewizja szkicu po krytyku otwiera nowe zarzuty krytyka szkicu (7 z 8 modułów od nowa); model z `.env` (`qwen3.6:35b`), nie `CABBAGE_DEFAULT_MODEL`.

---

# §LXVII. Audyt XXXVII — przebieg 10.12 (01–04, `qwen4:35b`) (2026-12-10)

Commit `1e33a8a` („benchmarks 10.12”), provider `cabbage`, `qwen4:35b` na obu poziomach, 921 wywołań, 3 h 51 min. Narzędzia: `scripts/progress.py`, `scripts/scorecard.py`, `events.jsonl` i `llm_interactions.jsonl` zadań, nowy `scripts/probe_context.py`.

## §LXVII.1. Wynik

| zadanie | status | drabina | czas | wywołania | przeplanowania | koniec |
|---|---|---|---|---|---|---|
| 01 | `COMPLETED_WITH_GAPS` | `P....W..` (2) | 60 min | 313 | 6 | `PRZEPLANOWANIE BEZ POSTEPU`: `q_learning_agent.py`, `thesis.md#ch1` |
| 02 | `COMPLETED_WITH_GAPS` | `P....W..` (2) | 63 min | 341 | 6 | j.w.: `detectors/random_subspace_ensemble.py`, `thesis.md#ch3` |
| 03 | `COMPLETED_WITH_GAPS` | `P.DNHW..` (5) | 100 min | 215 | 6 | j.w.: `core.py`, `thesis.md#ch2` |
| 04 | `CRASHED` | `P.......` (1) | 5 min | 52 | 0 | `UnicodeEncodeError` przed pierwszym zadaniem |

Wobec 9.12 gorzej: 01 i 02 bez danych (9.12: `P.DNHWF.` i `PCDNHWF.`), odsetek zweryfikowanych za pierwszym razem 32% / 22% / 30%. Wspólny wzór 01–03: jeden moduł kodu, którego nikt nie naprawił, i jeden rozdział odsyłany w kółko; sześć przeplanowań na zadanie, `interfaces_changed` niepuste w 2 z 18.

## §LXVII.2. Porażki, których żaden agent nie może naprawić

Werdykt trafia do tego, kto pisał ostatni; nie ma drogi „błędny jest plan / test” do kogoś, kto może go zmienić — albo ta droga istnieje, ale nie zadziałała.

- **01 — plan sprzeczny sam ze sobą, krytyk to widział.** `parameters.py`/`game.py`: `N_STATES = 5478` (liczba osiągalnych pozycji), a stan to liczba trójkowa planszy z zakresu [0, 3^9 = 19683). Każda wersja agenta: `IndexError: index 8024 is out of bounds for axis 0 with size 5478` (`q_learning_agent.py > QLearningAgent.update`), 22 × `DATA_FAILED`. Obejście kodera (`_MAX_STATE_INDEX = 19683`) audytor odrzucił jako `setting_outside_parameters` — słusznie wobec planu. `module_critic_guard` zgłosił tę rozbieżność **trzy razy, za każdym razem `blocking: false`**: 15:58 „~25% of entries are unreachable … acceptable”, fix „add a comment”; 16:33 (po przeprojektowaniu) „3^9 = 19683 is the total number of base-3 encodings … the phrasing could confuse readers”, fix „**No change required**”. Krytyk ocenił to jako sprawę opisu, nie sprawdził, czy zakres produkowanego indeksu mieści się w alokowanym rozmiarze. Przeplanowanie (runda 2 zmieniła `game.py`) zostawiło 5478. Nie sprawdzone: czy akta przeplanowania niosą traceback z wykonania i czy krytyk dostaje go w ponownym czytaniu.
- **03 — zły test obciąża kodera.** `tests/test_core.py > test_search_grid_straight_path`: `assert abs(cost - (1.0 + 2.0 * math.sqrt(2))) < 1e-09`, różnica 0.41421356 = √2 − 1 (najpewniej źle policzona liczba kroków ukośnych w oczekiwanej wartości; do potwierdzenia na siatce z testu). 11 werdyktów `failed_agent = seed_coder`, 5 testerowi; koder testu zmienić nie może. Wcześniej ten sam test: `assert inf < 1e-09`.
- **02 — kształt wyniku nierozstrzygnięty planem.** `RandomSubspaceEnsemble.predict` zwraca 8 etykiet (po kanale), testy oczekują 150–400 (po próbce czasu): `assert 8 == 150`, `assert 8 == 200`, `assert 8 == 400`. Tester i koder przerzucają się przez cztery przeplanowania (`test_predict_detects_anomalies` 15 × koder + 4 × tester), audytor dokłada `not_the_planned_method` (sposób ważenia detektorów) i `setting_outside_parameters` (`_COHERENCE_POWER = 2.0`, próg `0.5`). Nie sprawdzone: czy planowany docstring `predict` mówi o kształcie.
- Pochodne, nie przyczyny: „`\ref_ast{…:SEEDS}`: no code of the experiment reads SEEDS” u pisarza (02: 6 + 3 + 3) — kod eksperymentu nie powstał, bo moduł wyżej padł.

## §LXVII.3. Sprawdzanie liczb w tekście — fałszywe alarmy

`tools/verification/literal_numbers.py`: każda liczba całkowita w prozie równa wartości stałej projektu to `TYPED_PROJECT_NUMBER`; każda liczba w zdaniu z `\cite` to `LITERATURE_NUMBER`. Przy małych wartościach (2, 3) dopasowanie samej liczby prawie nic nie znaczy. Z przebiegu:
- „(1) każda para … (2) …” — wyliczenie → „2 (= `\ref_ast{parameters.py:SEEDS}`)” (01, rozdz. 2, wielokrotnie);
- „Three metrics … (1) … (2) …” → „2 (= `\ref_ast{config.py:WEIGHT_VALUES}`)” (03, rozdz. 1);
- „**Theorem 2 (Consistency).**”, „\emph{Case 2: Diagonal step.}” → to samo (03, rozdz. 2);
- „gra karciana Big 2” obok `\cite{patwa2026selfplay}` → `LITERATURE_NUMBER` (01, rozdz. 1).

Udział w odrzuceniach: 01 — 37 z 96 werdyktów `FAIL` (19 TYPED + 18 LITERATURE), 03 — 23 z 70. 03 kończy przebieg na `REPAIR_STUCK` z sygnaturą `TYPED_PROJECT_NUMBER … config.py:WEIGHT_VALUES`. Nawrót wzoru: „8-connected” (§LIII), nagłówek tabeli (§LVI P10), znaczniki list (`_LIST_MARK`, tylko na początku wiersza) — każdy wyjątek łatany osobno; numerowanie w tekście, twierdzenia, przypadki, nazwy własne z cyfrą nie są wyjątkami.

## §LXVII.4. Ładunek pisarza: `may_cite` i odpowiedzi odrzucone

- **03: `may_cite.available_csv_rows` zawiera każdy wiersz `results.csv`** (3366 wierszy × metryki × ustawienia = 333k znaków; `orchestration/building/context.py`, klucz `available_csv_rows`). Mediana promptu pisarza w 03: ~400k znaków (~114k tokenów), max 463k; reguły (`system_prompt`, 15,6k) to ~3%.
- 01: `rejected_answer` do 86k znaków (cała poprzednia odpowiedź), `existing_content` do 44k; 02: `existing_content` do 63k, `papers` 18k.
- Pisarz zużył 122/313 (01), 69/341 (02), 99/215 (03) wywołań.

## §LXVII.5. `CONTEXT_OVERFLOW` na cabbage — fałszywy alarm (pomiar)

Harness (`core/connection.context_overflow`) ostrzega „początek promptu zostanie ucięty”, gdy szacunek (znaki / 3,5) + `num_predict` > `num_ctx` (domyślnie 32768 z `CABBAGE_NUM_CTX`/`OLLAMA_NUM_CTX`). Zdarzeń: 9.12 — 0–14 na zadanie (`qwen3.8:27b`), 10.12 — 28 / 62 / 61. Pomiar `scripts/probe_context.py` (hasło na początku promptu, pytanie na końcu):

| `num_ctx` | wysłane | `prompt_eval_count` | hasło |
|---|---|---|---|
| 32 768 | ~26k | 24 844 | zachowane |
| 65 536 | ~52k | 51 196 | zachowane |
| 131 072 | ~105k | 103 900 | zachowane |
| 32 768 | ~52k | 51 250 | zachowane |
| 32 768 | ~140k | 141 646 | zachowane |

`qwen4:35b` na proxy: `context_length` 262 144; serwer ignoruje `num_ctx` z zapytania i czyta prompt w całości. Pisarz widział swoje reguły — jego porażki z §LXVII.3 nie są skutkiem ucięcia. Długi ładunek (§LXVII.4) zostaje problemem uwagi i czasu, nie okna. Ostrzeżenie jest prawdziwe tylko dla lokalnej Ollamy, która `num_ctx` honoruje.

## §LXVII.6. 04: `UnicodeEncodeError` w `_run_tool`

`tools/verification/test_runner._run_tool` → `subprocess.run(cmd, capture_output=True, text=True, …)` bez `encoding`: na Windows strumień do rufa (`undefined_names`, `input=source`) koduje się w cp1250. Szkielet planu z „≥” (`≥`) w docstringu → `ORCHESTRATOR_CRASHED` w `_build_project_hypergraph` → `write_gate._reject_undefined_names`, przed pierwszym zadaniem. Ten sam błąd każdego wywołania `_run_tool` z tekstem spoza cp1250 (wejście lub wyjście).

## §LXVII.7. Otwarte — do dyskusji o sposobach naprawy

1. Krytyk modułu: rozbieżność rozmiaru/zakresu między modułami jako `non-blocking` (§LXVII.2, 01). Czy dowód z wykonania (traceback) wraca do krytyka/przeplanowania jako zarzut wobec planu.
2. Przypisanie winy test ↔ kod, gdy oczekiwana wartość testu jest błędna (03) albo plan nie rozstrzyga kształtu (02).
3. Kryterium `TYPED_PROJECT_NUMBER` / `LITERATURE_NUMBER` dla małych liczb całkowitych (§LXVII.3).
4. Rozmiar `may_cite.available_csv_rows` i `rejected_answer` (§LXVII.4).
5. `CONTEXT_OVERFLOW` dla cabbage: ostrzeżenie bez pokrycia (§LXVII.5).
6. `encoding="utf-8"` w `_run_tool` (§LXVII.6).

## §LXVII.8. Ewolucja (warstwa 4) w 10.12 i w historii

Nowy `scripts/evolution_effect.py` (tylko `events.jsonl`, `--commits N` z historii git): dla `AGENT_MUTATED` wyzwalacz = najczęstszy kształt `first_issue` mutowanego agenta w 20 min przed regułą; reguła „trzyma”, gdy ten kształt nie wraca. Dla `AGENT_SPLIT`/`AGENT_CREATED`: wywołania i zadania nowych agentów po, obok rodzica przed. Ograniczenia: reguły z etapu planowania (krytyk, bez werdyktów) nie są mierzone; „trzyma” obejmuje też przypadki, gdy przebieg skończył się zaraz po regule; 03 i 04 w części commitów niepowtarzane (liczone podwójnie w sumach).

**10.12.** Architekt wywołany 29 razy (01: 7, 02: 12, 03: 5, 04: 5): 28 × `MUTATE_AGENT`, 1 × `CREATE_TOOL`, 0 × `CREATE_AGENT`/`SPLIT_AGENT`. Mutacji 23 (9 z planowania), odrzuconych 5. Z 14 reguł z budowania **jedna** zatrzymała swój wyzwalacz (`seed_tester`, 01, 16:34); pozostałe 13 — ten sam kształt wrócił (np. 01 `seed_coder` 16:10: ×3 przed → ×13 po; 03 `seed_writer` 18:07: ×3 → ×20).

**Ewolucja uczy się złej winy.** Architekt dostaje porażkę z `failed_agent` werdyktu, więc poprawia agenta, który nie był przyczyną:
- 01: trzy reguły `seed_coder` o zakresie indeksu / rozmiarze tablicy („validate that the key falls within the valid range”, „derive the size dynamically … rather than pre-allocating”) — przyczyną jest `N_STATES` w planie (§LXVII.2); druga reguła wprost każe obejść plan, czego audytor zabrania (`setting_outside_parameters`).
- 03: `seed_coder` 18:13 „apply the diagonal cost multiplier uniformly …” — błędny był test (tester zmieniał oczekiwaną wartość: `1+2√2` → `√2` → `3+√2`, różnice 0,414 / 2,0 / 1,0).
- 03: `seed_writer` 18:07 „use the pointer … at every occurrence — in theorem statements, proof cases” — utrwala w prompcie fałszywy alarm `TYPED_PROJECT_NUMBER` z „Theorem 2” / „Case 2” (§LXVII.3).

**Detektor „przyczyna poza agentem” działa, ale nikt go nie słucha.** `HARNESS_BUG_REPORTED` 11 razy (01: 6, 02: 4, 03: 1), w tym `TYPED_PROJECT_NUMBER` w każdym z trzech zadań, `IndexError` z 01 i `setting_outside_parameters` z 02, z powodem „Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie)”. Skutek (`evolution._report_harness_bug`, `repair.py`, `generations.py`): koniec napraw zadania i wpis w liście braków w pracy. Zgłoszenie nie trafia do krytyka planu, do przeplanowania jako zarzut wobec interfejsu ani do sprawdzenia, które je wygenerowało. Przy tym `_report_harness_bug` traktuje `TYPED_PROJECT_NUMBER`/`LITERATURE_NUMBER` z definicji jako winę agenta (`prose_rule` → `REPAIR_STUCK`), choć w tym przebiegu to sprawdzenie było przyczyną.

**`CREATE_TOOL` odrzucony po cichu.** 03, 18:17: `hardcoded_assertion_validator.py` (wykrywa stałą oczekiwaną w `assert`). Brak zdarzenia o wyniku `evaluate_and_promote_validator`, `promoted_validators: []`. Sam pomysł chybiony (stała oczekiwana w teście bywa poprawna), ale odrzucenie powinno być widać w zdarzeniach.

**Nowy pomocny agent — w całej historii ani razu.** Zdarzenia od 17.11 (wszystkie commity „benchmarks”):

| przebieg | zdarzenie | rodzic przed | nowi agenci po |
|---|---|---|---|
| 17.11 02 | `AGENT_CREATED` `dyn_anomaly_ml_specialist` | — | 0 wywołań (przebieg `CRASHED`) |
| 1.12 03 | `seed_writer` → `narrative` + `technical` | 4/5 zadań, 4 za pierwszym | `narrative`: 15 wywołań, 0 zadań ukończonych; `technical`: 4 wywołania, 1 ukończone |
| 4.12 01 | `seed_coder` → `module_coder` + `experiment_coder` | 9 ukończonych (7 za pierwszym), 2 nieudane | `module_coder`: 31 wywołań, 1 ukończone, 3 nieudane; `experiment_coder`: 0 wywołań |
| 4.12 v2 01 | `seed_coder` → `core_module_coder` + `visualization_coder` | 12 (11), 3 | 4 wywołania, 1 ukończone; drugi: 0 |
| 7.12 01 | `seed_coder` → `core_module_coder` + `experiment_coder` | 5 (4), 3 | 25 wywołań, 2 ukończone, 1 nieudane; drugi: 2 wywołania, 0 |
| 8.12 01 | `seed_coder` → `core_logic_coder` + `visualization_experiment_coder` | 9 (6), 2 | 6 wywołań, 0 ukończonych, 1 nieudane; drugi: 0 |
| 9.12 01 | `seed_coder` → `core_module_coder` + `experiment_coder` | 6 (5), 3 | 1 wywołanie, 1 ukończone; drugi: 7 wywołań, 0 |

Wzór: podział przychodzi późno (po kilkudziesięciu wywołaniach), jedno dziecko prawie zawsze nie dostaje pracy, drugie radzi sobie gorzej niż rodzic przed podziałem. Ten sam podział `seed_coder` w 01 powtarza się co dzień, bo piaskownica startuje od zera (`runner.py`: `_prepare_evolved_adk_sandbox(…, reset=True)`): rejestr każdego przebiegu to `seed_coder`, `seed_tester`, `seed_writer`, a reguły i podziały nie przechodzą do następnego przebiegu. Ewolucja jest dziś wyłącznie wewnątrz przebiegu.

Historia (12 ostatnich commitów, z podwójnymi): 149 mutacji, reguł z budowania mierzalnych 67, z czego 28 „trzyma” (~42%, z zastrzeżeniem wyżej); 10.12 to 1 z 14.

**Zakłócenie porównania z 9.12:** zmiana modelu (`qwen3.8:27b` → `qwen4:35b`) i poprawki §LXVI.2–§LXVI.8 weszły razem; spadek drabiny w 01/02 nie da się przypisać jednemu z nich bez przebiegu kontrolnego.

7. (dopisane) Ewolucja dziedziczy winę werdyktu; `HARNESS_BUG_REPORTED` bez odbiorcy; `prose_rule` w `_report_harness_bug`; brak zdarzenia o wyniku `CREATE_TOOL`; podziały bez zysku i bez pamięci między przebiegami (`reset=True`) — czy ewolucja ma przechodzić między przebiegami, to decyzja projektowa.

## §LXVII.9. Plan naprawczy (N1–N8 wdrożone 11.12, N9–N10 otwarte)

Ustalenie z kodu: harness ma już arbitra planu — `planning/change._amend_spec_if_wrong` → `plan_change_guard` (AMEND / interfejs zostaje, zmiana przez `_set_interface`, limit `AMENDMENTS_PER_MODULE = 2`). Wołany tylko z `repair.py`, gdy powtarza się ustalenie z `_SPEC_RULES` (`API_MISSING`, `API_KIND`, `API_SIGNATURE`, `TEST_OUTSIDE_SPEC`, `IMPORT_OUTSIDE_SPEC`, `TYPE_ERROR`). Błąd wykonania (`IndexError`), powtarzająca się asercja i ustalenia audytora (`setting_outside_parameters`) do niego nie trafiają — tam naprawa kończy się `REPAIR_STUCK`/`HARNESS_BUG_REPORTED`.

| # | objaw | jak się objawiał | rozwiązanie |
|---|---|---|---|
| N1 | 04 pada przed pierwszym zadaniem | `UnicodeEncodeError '≥'` w `_run_tool` (ruff przez stdin, cp1250) | `encoding="utf-8", errors="replace"` w `subprocess.run` w `_run_tool` (i przegląd innych `text=True` bez `encoding`); test: `undefined_names` na źródle z „≥” |
| N2 | błąd planu/testu kończy naprawę zamiast trafić do arbitra | 01 `IndexError … size 5478` ×22 `DATA_FAILED`; 02 `assert 8 == 150/200/400` przez 4 przeplanowania; 03 zmienne oczekiwania testu; `interfaces_changed` puste 16/18 | poszerzyć wyzwalacz `_amend_spec_if_wrong`: także ten sam błąd po raz drugi na tym samym wierzchołku (sygnatura jak w `REPAIR_SAME_ERROR`) i każde `HARNESS_BUG_REPORTED`/`REPAIR_STUCK` przed końcem napraw. Arbiter dostaje dodatkowo nieudany test i traceback. Trzy werdykty zamiast dwóch: `AMEND` (plan → `_set_interface`, jak dziś), `TEST` (zadanie testera z powodem arbitra), `CODE` (koder z powodem). Werdykt przestawia `failed_agent` przed ewolucją (N4) |
| N3 | ostrzeżenia krytyka modułu giną | 01: trzy razy „5478 vs 3^9 = 19683”, `blocking: false`, nikt tego później nie czyta | nieblokujące uwagi krytyka zapisywać w H przy module (`Vertex.history`, rodzaj `critic_warning`) i podawać arbitrowi (N2) oraz w aktach przeplanowania tego modułu. Progu blokowania krytyka nie ruszamy (więcej fałszywych blokad planowania); opcjonalnie przykład w pkt 2 promptu: „zakres wartości produkowanych przez jeden moduł większy niż rozmiar alokowany przez drugi = blokujące” |
| N4 | ewolucja uczy niewinnego agenta | 13/14 reguł bez skutku; reguły kodera o indeksach (wina planu), o przekątnej (wina testu), pisarza „pointer w Theorem 2” (wina sprawdzenia) | architekt wołany z winą po werdykcie arbitra (N2): `AMEND` → reguła dla `plan_module` (lub żadna), `TEST` → `seed_tester`; w `_report_harness_bug` usunąć założenie `prose_rule` → wina agenta; `HARNESS_BUG_REPORTED` blokuje mutację agenta za ten sam kształt (dziś reguła i zgłoszenie idą obok siebie) |
| N5 | fałszywe `TYPED_PROJECT_NUMBER`/`LITERATURE_NUMBER` | „(1) … (2)”, „Theorem 2”, „Case 2”, „Big 2”; 37/96 odrzuceń w 01, 23/70 w 03, koniec 03 | `literal_numbers`: (a) `_PLACE` o numerację w tekście: `theorem|lemma|case|step|definition|twierdzeni\w*|lemat\w*|przypad\w*|krok\w*|definicj\w*` i wyliczenia w nawiasie `(N)`; (b) liczba całkowita ≤ 10 bez jednostki/procentu → ostrzeżenie, nie blokada (wartości typu `SEEDS = 2` są nie do odróżnienia od języka; zgodnie z „łagodne wskazówki zamiast twardych limitów”). Przed zmianą: przeliczyć na zapisanych rozdziałach 9.12–10.12, ile prawdziwych trafień (np. „5 powtórzeń” przy `N_REPEATS = 5`) by przepadło |
| N6 | prompt pisarza w 03 ~400k znaków | `may_cite.available_csv_rows` = każdy wiersz `results.csv` (3366) | `_results_targets`: wiersze zbiorcze `method+metric` w całości; wiersze z ustawieniem — zamiast iloczynu, listy składników (`methods`, `metrics`, `settings`) i format klucza `method+metric@setting`; `ref_compiler` i tak sprawdza istnienie wiersza. Drugorzędnie: `rejected_answer` tylko z sekcjami, których dotyczą ustalenia |
| N7 | fałszywy `CONTEXT_OVERFLOW` | 28–62 zdarzeń na zadanie, a serwer czyta 141k tokenów przy `num_ctx = 32768` | ostrzeżenie z pomiaru zamiast szacunku: po odpowiedzi porównać `prompt_eval_count` z szacunkiem; zdarzenie tylko, gdy model przeczytał wyraźnie mniej (np. < 70%). Działa dla każdego dostawcy; alternatywa bez kodu: `CABBAGE_NUM_CTX=262144` w `.env` |
| N8 | `CREATE_TOOL` znika bez śladu | 03, 18:17: brak zdarzenia, `promoted_validators: []` | zdarzenie `VALIDATOR_PROMOTED` / `VALIDATOR_REJECTED` (z powodem z `evaluate_and_promote_validator`) |
| N9 | podziały bez zysku | 6 podziałów: jedno dziecko bez pracy, drugie gorsze od rodzica; ten sam podział `seed_coder` co dzień | najpierw pomiar przyczyny „dziecka bez pracy” (role zadań po podziale vs role dziecka); decyzja autora: czy ewolucja ma przechodzić między przebiegami (`reset=True` w `runner.py`) — np. przenoszenie tylko reguł, które „trzymały” (`evolution_effect.py`) |
| N10 | nie wiadomo, co pogorszyło 10.12 | model `qwen3.8:27b` → `qwen4:35b` i §LXVI.2–8 razem | po N1–N7: przebieg 01 i 02 na `qwen4:35b`, a jeden przebieg kontrolny na `qwen3.8:27b` |

Kolejność: N1, N7, N8 (małe, bez ryzyka) → N5, N6 (fałszywe porażki i ładunek pisarza) → N2 + N3 + N4 (jedna zmiana: arbiter z trzema werdyktami, wina przed ewolucją) → N9 (decyzja) → N10 (benchmark).

**Wdrożone 11.12 (N1–N8; N9 i N10 do ustalenia przy następnym przebiegu):**
- **N1** `test_runner.undefined_names`: ruff przez stdin z `encoding="utf-8"` (tylko ten wywołanie: pytest i python dziecka piszą w cp1250). Test: źródło z „≥”.
- **N7** `llm.py`: `CONTEXT_OVERFLOW` dopiero po odpowiedzi, gdy dostawca nie podał `prompt_eval_count` albo model przeczytał < `TRUNCATED_SHARE = 0.7` szacunku; komunikat mówi, ile przeczytał.
- **N8** `evolution.py`: `VALIDATOR_PROMOTED` / `VALIDATOR_REJECTED` (ze szczegółami z `evaluate_and_promote_validator`).
- **N5** `literal_numbers`: `_PLACE` o numerację (theorem, lemma, case, step, … i polskie odpowiedniki), `\%` jako procent; liczba całkowita < `SMALL_WHOLE = 10` bez jednostki → ostrzeżenie w `contract_warnings`, nie odrzucenie (`typed_number_findings` zwraca `(found, warnings)`). Część „(N)” wyliczeń nie dodana osobno — mieści się w regule małych liczb.
- **N6** `building/context.py`: powyżej `SETTING_ROWS_LISTED = 200` wierszy z ustawieniem `may_cite` daje wiersze zbiorcze + `available_csv_settings` (klucz → wartości); `seed_writer.md` mówi, jak złożyć `<metoda>+<metryka>@k=v;...`. Na 03: 333k → 580 znaków. Nie zrobione: przycięcie `rejected_answer`.
- **N3** `stages._module_stage`: nieblokujące uwagi `module_critic_guard` przy przyjętym module → `blueprint["critic_warnings"][moduł]`; zachowywane przy przeprojektowaniu (`redesign.py`).
- **N2** bez nowego agenta: `plan_change_guard.md` dostał werdykt `TEST` (tylko gdy dostaje test) i zmianę interfejsu zależności (tylko gdy dostaje zależności); `change._arbitrate` (`KEEP` = `CODE`) woła go także dla błędów wykonania i asercji: ten sam (niemechaniczny) błąd po naprawie autora na wierzchołku code/entry/test → jedno pytanie na (moduł, sygnaturę) z interfejsem, zależnościami, `critic_warnings`, testem i kodem. `AMEND` (moduł lub jego zależność, przez `_apply_amendment`, `SPEC_AMENDED rule=ARBITER`) i `TEST` dają jedną dodatkową próbę na wskazanym pliku (autor zależności / tester, z notatką `arbiter_note`); `CODE` zostaje w historii wierzchołka bez zmiany budżetu. Zdarzenia `ARBITER_VERDICT` / `ARBITER_UNANSWERED`.
- **N4** `repair.py`: po werdykcie `failed_agent` = autor wskazanego pliku; przy `AMEND` ewolucja pominięta. `_report_harness_bug`: `REPAIR_STUCK` (wina agenta) tylko, gdy wszystkie linie sygnatury to asercje; reguła prozy pisarza, która nie pomogła, idzie już jako `HARNESS_BUG_REPORTED` (dawniej `prose_rule` → zawsze agent).
- Testy: `test_write_gate` (locale), `test_cabbage_provider` (overflow), `test_agent_creation_splitting_and_mutation` (validator), `test_thesis_writing_material` (numeracja, małe liczby), `test_results_with_settings` (składniki ustawień), `replanning/test_failure_arbiter.py` (AMEND zależności, TEST, odmowa modułu spoza zależności).

# §LXVIII. Audyt XXXVIII — przebieg 11.12 (01–04) (2026-12-11)

## §LXVIII.1. Diagnoza
- Wszystkie cztery przebiegi skończyły `REPLAN_EXHAUSTED`. 01 i 04 ucięty twardym limitem 6 przeplanowań, choć każda runda dokładała zweryfikowane wierzchołki (01: 17 → 19 → 20 → 21; 04: 14 → 17 → 20 → 21). 02 i 03 stanęły naprawdę (3 rundy bez nowego wierzchołka).
- Odsetek zadań za pierwszym razem spadł do 10–32% (wcześniej 50–75%), wywołań na zweryfikowany wierzchołek 2–4× więcej. Werdykty FAIL z `CODE_AUDIT` (9.12 → 11.12): 01 10 → 26, 02 6 → 20, 03 10 → 18, 04 0 → 35. Od 8.12 uwaga blokuje do zamknięcia, od 10.12 audytor dostaje planowany interfejs.
- Audytor nie zbiega: `fedavg.py` (04) 13 uwag na jedną funkcję, „mu z parametrów” i „mu z parametrów łamie FedAvg” na zmianę; „nieużywany import, nieszkodliwy” jako blokada. 03: `core.py` blokowany za `GRID_SIZE` z `config.py`, którego nikt nie czyta (wada planu). `HARNESS_BUG_REPORTED` 25× na tych regułach.
- Kaskada na pracę: rozdziały padają na `\ref_ast{parameters.py:X}: no code of the experiment reads…`, gdy moduł eksperymentu wisi na audycie; w 02 także wskaźniki na symbole usunięte przy przeprojektowaniu (`FREQ_LOW`, 33×) i obce litery (20×).

## §LXVIII.2. Wdrożone 11.12
- `replan.py`: bez `MAX_REPLANS`; jedyny limit to `REPLANS_WITHOUT_PROGRESS = 3` (wierzchołków jest skończenie wiele).
- `code_audit.py`: `BLOCKING_READINGS = 2` — otwarte uwagi modułu blokują przez 2 czytania z otwartymi uwagami na jeden planowany interfejs, potem są ostrzeżeniami (nadal oceniane; licznik `readings` w `CODE_AUDITED`, odtwarzany przy wznowieniu, zerowany nowym interfejsem). `setting_outside_parameters` bez liczby policzonej przez `numbers_outside_parameters` → ostrzeżenie (`unbacked`).
- Viewer: tablica kolejki pokazuje `vertex`, wykrzyknik z powodem `TASK_WAITING`, po końcu przebiegu kolumna „zablokowane”; „Teraz” nad kolejką poniżej `xl`.
- Testy: `test_code_auditor` (blokada przez 2 czytania, ostrzeżenie bez policzonej liczby), `test_replan_of_failed_vertices` (bez twardego limitu).

## §LXVIII.3. Otwarte
- ~~Reguła „rozdział czeka na wyniki” obejmuje tylko `chapter`~~ — wdrożone 11.12: `schedule.readiness` sprawdza podrozdział przez worek `N:` jego rozdziału (test `test_a_section_of_the_results_chapter_waits_for_current_results_too`).
- Tryb krytyki pracy i naprawiania (następny krok).

## §LXVIII.4. Recenzja pracy w viewerze (11.12)
- Zgłoszenie: krytyka pracy ma iść albo przez pobrany i poprawiony LaTeX (było, §LXIII), albo jak komentarze w Google Docs: podświetlone fragmenty z komentarzami, uwagi ogólne, tryb recenzenta (zaznaczasz i od razu komentujesz), przeciągnij-i-upuść poprawionej pracy w tym samym widoku. Pierwsza wersja (przycisk „Komentuj” + okno modalne) odrzucona przez autora.
- Viewer: pasek „Recenzja pracy” nad pracą, podświetlenia `<mark>` z dymkami, dymek przy zaznaczeniu, lista obok; jeden szkic recenzji `{ comments, file }` na serwerze per przebieg (`commentsKey` = zadanie + start), wspólny dla zakładki Praca, okna wznowienia i karty pauzy; `/api/live/import` i `useAuthorImport` usunięte (plik zawsze przez `/api/feedback`, przy pauzie kopiowany przez `/api/live/review`).
- Harness (`run/pause.py`): `read_comments`, `comment_findings` — miejsca komentarza nie zgaduje model; triage tylko rozróżnia tekst / metodę / kod; nic nie ginie (fallback na podrozdział, rozdział nienapisany → recenzja końcowa). Uwagi ogólne idą jako notatki (jak dotąd).
- Testy: `test_pause_and_author_import.py` (komentarz → zadanie na jego podrozdziale, triage nie przesuwa miejsca, pauza z komentarzami, „kontynuuj” je odrzuca), viewer `thesisComments.test.ts`.

# §LXIX. Przebieg 12.12 i wznowienie 02 z recenzją autora (2026-12-13)

## §LXIX.1. Wynik 12.12 (`scripts/scorecard.py`)
| zadanie | status | przeplanowania | czas | wywołania | uwagi |
|---|---|---|---|---|---|
| 01 | `COMPLETED_WITH_GAPS` | 130 | 126 min | 392 | seria 74 odrzuceń, 49 nierozwiązanych wskaźników, bez PDF |
| 02 | `COMPLETED_WITH_GAPS` | 52 | 85 min | 263 | wszystko zweryfikowane; hipoteza potwierdzona |
| 03 | `PLAN_REJECTED` | 0 | 4 min | 36 | `MAGIC_NUMBER` za `math.sqrt(2.0)` w danym `core.py` (poprawione 13.12: `kept`) |
| 04 | `COMPLETED_WITH_GAPS` | 47 | 46 min | 204 | hipoteza obalona; `fedavg final_loss = inf` |

Najczęstsze odrzucenia: 01 — `\ref_ast{game/constants.py:BOARD_SIZE}` (plik nie istnieje) ×30, `experiment_runner.py:N_EPISODES` ×18, „no code of the experiment reads” `NUM_SEEDS` ×15 / `EPSILON_END` ×14; 04 — wskaźnik `…+mean_gradient_norm` bez `:pct` ×14.

## §LXIX.2. Wdrożone 13.12
- **Nazwy rund po wznowieniu** (`replan.next_round`): `R<n>`/`D<n>` liczone z kolejki, nie z licznika procesu. 02 po wznowieniu z recenzją dostało drugie `R1_3` (tester 12.12 19:43, pisarz 13.12 11:55). Licznik `[PRZEPLANOWANIE n]` (brak postępu) bez zmian.
- **Ustawienie bez czytelnika w planie** (`validate._unread_settings`, `SETTING_UNREAD`): stała modułu z samymi stałymi, której żaden inny interfejs nie importuje ani nie wymienia (docstring, wartość domyślna — szkic z `import parameters as p` nie pokazuje `p.X`), a sam moduł jej nie używa. W fuzji (`stages`) odsyła moduł jak uwaga krytyka, ale nie odrzuca planu po `FINAL_ROUNDS`; pomijane w etapie modułu (czytelnicy jeszcze nie zaprojektowani) i w poprawkach planu (`change._apply_amendment`). Na planach z 11 commitów: 12.12 01 `EPSILON_END, NUM_SEEDS`; trafienia w ~1/3 planów (np. 11.12 04 `LEARNING_RATE`, `LOCAL_EPOCHS`). 04 z 12.12 (`N_SAMPLES`) to nie ten przypadek: `orchestrator.py` je czyta, rozdział powstał wcześniej.
- **NaN/inf w wynikach oceniany, nie zakładany** (`hypothesis.non_finite_rows` → `non_finite_results` u `redteam_critic_guard`, pkt 5): wynik metody (rozbieżność, metryka nieokreślona) → praca musi go opisać (`edit_section`, `missing_element`); defekt kodu (log/dzielenie przez 0, pusta średnia) → `code_bug`. Pkt 4 promptu kazał dotąd traktować przepełnienie zawsze jako `code_bug`. 04: rozbieżność FedAvg przy α=0,1 to wynik pracy.
- **N6 dokończone** (`builder._rejected_output`): odpowiedź nieparsowalna wraca tylko jako `raw_response` (bez kopii w `content`/`section_content`); pisarzowi każdy tekst ucięty do `REJECTED_TEXT_CHARS = 3000`. 12.12: 370 odrzuconych odpowiedzi, mediana 3,8k, p90 20,8k, max 121k znaków (01: 77k = ta sama odpowiedź trzy razy). Koder dostaje kod bez cięcia.
- Viewer: „Wstrzymaj i nanieś poprawki” na pasku recenzji w trakcie przebiegu (`useReviewPause`); przełącznik Komentarz/Zmiana także w dymku przy zaznaczeniu.
- **Prośby autora nie giną w kolejce** (`run/author_requests.py`, wznowienie 02 13.12). Diagnoza z logu: `P1_1` dostało naraz Z2 + C1 + C2 + uwagę dla rozdziału 1, odpowiedź ucięta przy 25k / `find` nietrafione → `FAILED`; prośby rozpłynęły się w zadaniach R/V dopisanych na koniec `state.tasks`, a przemianowanie podrozdziału blokowała bramka nagłówków. Teraz:
  - jedno zadanie `P*` na prośbę autora (`thesis_review._send_back`, `by_author`: grupa = jedno znalezisko), wstawione **przed** pierwsze otwarte zadanie (`_queue_first`), nie na koniec;
  - zadanie autora, które padło, wraca raz jako `<id>_AGAIN` na początek kolejki z listą błędów (`texts.author_task_retry`); po drugiej porażce `AUTHOR_REQUEST_NOT_APPLIED` + prośba trafia do uwag autora (`_author_notes`) — widoczne w timeline viewera, nie ciche;
  - tytuł podrozdziału zmienia harness (decyzja autora 13.12): zmiana Z na samym nagłówku (`heading_rename`) albo `rename_section` z triage („powinno się nazywać X”, `section_renames`) → `_rename_part` poprawia blueprint, `plan_outline.json`, krawędź/wierzchołek H i nagłówek w `thesis.md` (`SECTION_RENAMED`; nieznany podrozdział → `SECTION_RENAME_REFUSED`). Pisarz nadal nie rusza nagłówków;
  - fragment z viewera jest tekstem **wyrenderowanym** (Z2: `(Random Subspace Ensemble)`, w źródle `(*Random Subspace Ensemble*)` dwa razy) → `source_passage` szuka go w źródle podrozdziału z tolerancją na znaczniki i podaje pisarzowi fragment źródłowy (komentarz: rozszerzony do zdania; zmiana: dokładny).
  - Mocki: triage rozpoznaje „ma się nazywać X” i oddaje `rename_section` + `edit_section`; `tests/support/author_review_02.py` to prawdziwa recenzja 02 (C1–C3, Z1–Z3, uwaga) odtwarzana w `tests/orchestration/test_author_requests.py`. Viewer: wpisy timeline `author.ts`.

- **Uwagi autora uczą przebieg, nie tylko jeden fragment** (decyzja autora 13.12: „agent nie ma nigdy modyfikowanego promptu”). Dotąd każda uwaga = jedno zadanie i koniec; uwaga ogólna szła raz do recenzenta końcowego i była czyszczona; ewolucję zasilały tylko blokady krytyków planu i porażki budowania.
  - **Wskazówki na całą pracę** (`guidance` w odpowiedzi `author_feedback_triage`): preferencja, która ma obowiązywać wszędzie, także w rozdziałach jeszcze nienapisanych („tak ma być wszędzie”, styl, terminy), oprócz poprawki w miejscu idzie do tematu (`_keep_author_guidance` → `_set_user_prompt`, `texts.author_guidance`) i do `state/author_guidance.json` (w migawkach, przeżywa wznowienie; nowy przebieg go usuwa). Recenzent końcowy dostaje `author_guidance`: fragment wbrew niej → `author_request`. Zdarzenie `AUTHOR_GUIDANCE_KEPT`.
  - **Ewolucja z uwag autora** (`critic_evolution._learn_from_author`, kategoria `author`, `source = author_review`): każde znalezisko autora to błąd agenta, który napisał miejsce (`last_writer` podrozdziału; notatka na cały rozdział = jedno miejsce, pisarz większości podrozdziałów; moduł → jego koder). Te same progi co u krytyka planu (`CRITIC_PATTERN_MIN = 2` miejsca od ostatniej ewolucji agenta), jedno wywołanie Architekta na agenta na rundę. Architekt dostaje słowa autora (przy zmianie: „autor zamienił X na Y”), role miejsc (rola rozdziału) i `role_record`, więc może dać regułę, podzielić agenta albo stworzyć nowego (`evolution_architect.md`: wzorzec od autora; autor jest standardem, preferencja już w temacie nie wymaga reguły).
  - Mocki: triage oddaje `guidance` dla uwag z „wszędzie / nigdy / zawsze / w całej pracy”; Architekt na wzorzec `author` daje regułę pisarzowi. Testy: `tests/orchestration/test_author_learning.py` (na recenzji 02).
  - Viewer: wpis timeline `AUTHOR_GUIDANCE_KEPT` (`timeline/author.ts`); czas przebiegu liczony bez oczekiwania (`summary.workSeconds`: bez czasu od pauzy/końca do `RUN_RESUMED` i luki przed wznowieniem po zabitym procesie; 01 pokazywało 20,8 h, z czego 18,1 h to przerwa na uwagi autora — teraz 2,8 h).

## §LXIX.3. Otwarte
- **`find` pisarza nie trafia w źródło** (wznowienie 02, 13.12): cytaty z uwag recenzenta końcowego pochodzą z pracy skompilowanej (`6 [masakuna2024impact]` zamiast `\ref_lit{masakuna2024impact:1}`), a pisarz gubi `*…*`. Dla próśb autora naprawione (`source_passage`, wyżej); uwagi recenzenta końcowego — nadal otwarte.
- 01: pisarz powtarza ten sam nieistniejący cel `\ref_ast` mimo podpowiedzi najbliższych celów.

# §LXX. Wznowienia 01 i 02 z recenzją autora (13.12) (2026-12-13)

## §LXX.1. Diagnoza (`scripts/review_findings.py`, `events.jsonl`)
- **01** (13:22–15:02, już z `author_requests.py`): 22 zadania P, 9 zrobionych (wszystkie w rozdz. 1, 2, 5 — zweryfikowanych przed wznowieniem), 13 nieudanych, 12× `AUTHOR_REQUEST_NOT_APPLIED` — wszystkie w rozdz. 3 i 4; koniec `RUN_STOPPED` (`ch3`, `ch3.2`) po rundach R9–R11 bez powodzenia.
- **Przyczyna: edytor dublował podrozdziały.** Rozdział 3 w 01: 51 nagłówków, 12,6k słów (w `320e909`: 7 nagłówków, 7k), każdy podrozdział 2–3 razy. `doc_editor`: podrozdział `### 3.1` kończył się na dowolnym `###`, więc nienumerowany `### Przestrzeń akcji` w treści ucinał go tam i każde przepisanie zostawiało stary ogon pod nowym tekstem. Skutki w 01: 76 odrzuceń „occurs 2 times”, `existing_content` ~35k znaków, 16 odpowiedzi uciętych przy 25k, 26 „drops the heading” (zdublowany nagłówek). W 04 też są nienumerowane `###`.
- `find` nietrafiony: ze 164 różnych w 01 aż 128 to parafrazy / chińskie tokeny; normalizacja `\\` i spacji uratowałaby 10 — dopasowanie przybliżone się nie opłaca. `find` liczony w całym `thesis.md`, nie w podrozdziale wywołania.
- Triage: „za mało schematów i rysunków” → 5 zadań pisarza (po jednym na rozdział, reguła „styl całej pracy”); „rysunki… poziome linie” → pisarz rozdz. 4, choć to `figures.py` — triage dostawał same nazwy modułów. Pisarz dorabia TikZ (12 → 22 `tikzpicture`); 01 bez PDF 12.12 i 13.12, bez zdarzenia o porażce kompilacji.
- Preferencje autora powtarzają się w 01 i 02 (forma bezosobowa, bez „w rozdziale N”, bez plików/CSV, parametr słowami, „(ang. …)”); „w rozdziale N”: 7 → 9 (01), 9 → 10 (02). `AUTHOR_GUIDANCE_KEPT` = 0 i brak ewolucji z uwag — oba wznowienia sprzed tych zmian.
- 02, recenzja końcowa: rundy 4–5 72 → 91 uwag, `language_error` 21 → 36, `contradicts_results` 5 → 19, `THESIS_ACCEPTED_OVER_REVIEW`.

## §LXX.2. Wdrożone 13.12
- **Granice podrozdziału** (`doc_editor._SECTION_END`): `### N.k` kończy się na następnym `### N.k` albo `## `; nienumerowany `###` w treści podrozdziału → `####` (`_demote_unnumbered_h3`). Przepisanie podrozdziału usuwa ogony zostawione wcześniej (sprawdzone na kopii rozdz. 3 z 01: 7 nagłówków w 3.1 → 1).
- **`find` w podrozdziale wywołania** (`apply_text_edits(…, part)`, `doc_editor.section_span`): w wywołaniu „revises ONLY section N.k” edycje szukane i liczone tylko w nim; komunikat „is not in section N.k”. Zadania bez podrozdziału (krytyk poprawiający wskaźniki w innym rozdziale) bez zmian.
- **Druga próba prośby autora przepisuje podrozdział w całości** (`texts.author_task_retry`: bez `edits`, Form B; `AUTHOR_EDITED_SECTION` pomijane przy `author_retry`). `author_edited` tylko dla podrozdziałów ze zmianami autora (Z), nie każdego dotkniętego zadaniem P — dotąd taki podrozdział był na zawsze „tylko edycje”.
- **Triage zna role modułów z H** (`pause.module_roles`): moduł `plots` — „Draws every figure… (figures/*.png)”, wejście — „Runs the experiment and writes results.csv”, reszta — opis wierzchołka. Prompt: defekt rysunku → `code_bug` na module rysującym, nowy wykres → `change_method` tam; schemat metody → jeden rozdział, który ją opisuje; uwaga o całej pracy, która nie jest stylem → tylko tam, gdzie dotyczy.
- Testy: `test_ast_and_document_editing` (dwa: nienumerowany nagłówek, stare ogony), `test_revision_by_section` (zakres `find`, ponowienie w całości), `test_author_requests` (role modułów).

## §LXX.3. Otwarte
- Podrozdziały 3.x w 01 mają 15–25k znaków; przepisanie w całości może dobić do limitu odpowiedzi 25k, jeśli pisarz nie usunie powtórzeń.
- Do decyzji: kto rysuje schematy metody (pisarz w TikZ / rysunki z kodu / osobny agent); czy `author_guidance.json` przechodzi między przebiegami.
- Zdarzenie o nieudanej kompilacji PDF i metryki w `scorecard.py` (prośby autora zastosowane/nieudane na rozdział, zdublowane nagłówki).
- Styl autora sprawdzany kodem („w rozdziale \d”, pliki w tekście).

# §LXXI. Akapity, dług rozdziału, rysunki w H, krytyk prośby, filtr recenzji, PDF z błędnym rozdziałem (2026-12-13)

Na podstawie §LXX. Pominięte świadomie: podrozdziały jako osobne pliki (duża zmiana całego toru tekstu; wracamy, jeśli akapity nie wystarczą).

## §LXXI.1. Wdrożone
- **Poprawki po numerach akapitów** (`tools/building/paragraphs.py`): w wywołaniu rewizji podrozdziału pisarz widzi `[¶n] …` (`builder.with_numbered_section`, tylko przy `revision`) i oddaje `{"paragraph": n, "text"}` (zamiana; pusty tekst usuwa) albo `{"after": n, "text"}` (wstawienie, `after: 0` na początek). Środowisko LaTeX, blok ``` i `$$` to jeden akapit; nagłówek to osobny akapit i nie może zniknąć. `apply_text_edits` stosuje je w podrozdziale wywołania (bez podrozdziału — odrzucone, `texts.paragraph_edit_without_section`); `find`/`replace` dalej działa, znaczniki `[¶n]` skopiowane przez pisarza są usuwane (`unmarked`). Prompt `seed_writer.md` (Form C), mock pisarza (naprawa F2 po numerze).
- **Dług rozdziału** (`Vertex.debt`, `document_audit._settle_chapter_debt`): zadanie rozdziału zapisuje jego uwagi w H; prośba autora jest oceniana tylko po tym, co dodała — odziedziczone uwagi idą do ostrzeżeń (`AUTHOR_TASK_INHERITED`), a rozdział nie jest `verified`, dopóki dług stoi (`schedule._on_task_result`). Dług maleje o to, co prośba poprawiła po drodze.
- **Rysunki jako wierzchołki H** (`Hypergraph.set_figures`, `figures()`, `output_producer` przez I): po danych (`spec_gate._record_data_produced`, `observe.drawn_figures`) każdy `figures/*.png` jest wierzchołkiem `figure`, członkiem O w `I:<moduł plots>`. Triage dostaje `figures` (rysunek → moduł), może wskazać `where: figures/<plik>`; `pause.on_drawing_module` przenosi to na moduł rysujący (`texts.on_figure`). Lista rysunków pisarza też z `drawn_figures`.
- **Krytyk prośby autora** (`agents/verification/author_request_critic.md`, `author_requests._author_request_unmet`): po przejściu wszystkich kontroli zadanie `by_author` bez `author_changes` (komentarz, uwaga) — LRM czyta prośbę i podrozdziały (≤ 20k znaków) i mówi `applied`/`missing`; niespełniona → `AUTHOR_REQUEST_UNMET: …` jako uwaga weryfikacji. Zdarzenia `AUTHOR_REQUEST_CHECKED` / `AUTHOR_REQUEST_UNCHECKED` (brak odpowiedzi nie blokuje). Mock: `applied: true`, flaw `author_request_unmet` raz `false`.
- **Filtr uwag językowych recenzji** (`verification/review_filter.py`): uwaga `language_error` odpada, gdy żaden cytowany fragment nie jest w tekście (`not_in_thesis`) albo poprawka = cytat (`fix_changes_nothing`); bez cytatu — zostaje. `thesis_review._read_thesis`, zdarzenie `LANGUAGE_FINDINGS_DROPPED`, `scripts/review_findings.py` pokazuje odrzucone. Na 02 (13.12) wstecz: 54 zostaje, 3 odpada.
- **PDF mimo błędnego rozdziału** (`tools/building/pdf_rescue.py`, `output_bundle`): zamiast cichego przejścia na IEEE (który w 01 też padał: `Counter too large`) — pierwszy błąd z `logs/tectonic.log`, rozdział z tą linią (po `%% adk:N`) dostaje nagłówek i notkę „nie został złożony… wiersz N”, kompilacja od nowa, aż się uda albo błąd jest poza rozdziałami. Szablon zostaje. Wynik w `pub_res["pdf"]` (`ok` / `partial` / `failed`, `first_error`, `excluded_chapters`) i zdarzenie `PDF_FAILED`.
- **Matematyka w nagłówkach** (`thesis_layout.math_in_heading`): goła komenda matematyczna (`\varepsilon`, `\alpha_t`, …) w tytule rozdziału/podrozdziału → `$…$`; tytuł z `$` bez zmian. To był pierwszy błąd PDF 01.
- Testy: `building/test_numbered_paragraphs`, `verification/test_language_findings_filter`, `hypergraph/test_figures_in_h`, `documents/test_pdf_rescue` (z prawdziwą kompilacją PŁ), `orchestration/test_author_requests` (dług, krytyk prośby).

## §LXXI.2. Otwarte
- Na żywo do sprawdzenia: czy qwen trzyma się numerów akapitów (odsetek `paragraph` vs `find` w odpowiedziach), ile prośb ratuje dług, ile `AUTHOR_REQUEST_UNMET` i czy krytyk nie jest zbyt surowy.
- Drugi błąd PDF 01 (`\(` bez `\)` w rozdz. 4) zostaje jako notka w PDF — sam tekst naprawia pisarz, gdy rozdział wraca (`factual_audit.pdf_error_section`).
- `scorecard.py`: metryki `PDF_FAILED`, `AUTHOR_TASK_INHERITED`, `AUTHOR_REQUEST_UNMET`, `LANGUAGE_FINDINGS_DROPPED`.
