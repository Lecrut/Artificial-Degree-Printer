# Pomysł: ocena reguł ewolucji na zamrożonych przypadkach (mocki jako metryka agenta)

**Data:** 2026-12-12
**Status:** pomysł, niewdrożony. Pierwszy krok (etap 0) jest darmowy i niezależny od reszty.
**Źródło:** konferencja Google (12.12). Tam ewolucja agentów była oceniana na mockach, które służyły agentowi za metrykę.

---

## 1. Idea

Agent działa naprawdę, ale jego świat jest zamrożony: stan, ładunek zadania i bramki. Każda kandydująca zmiana promptu (u nas: reguła dopisana przez architekta ewolucji) jest puszczana na zestawie takich przypadków. O werdykcie decyduje prawdziwa, deterministyczna bramka. Reguła zostaje tylko wtedy, gdy naprawia przypadek, z którego powstała, i nie psuje innych.

To odwrócenie tego, jak dziś używamy mocków:

| | co jest prawdziwe | co jest udawane | co testuje |
|---|---|---|---|
| `mocks/agents.py` (`SimulatedAgents`) | harness | agent (LLM) | harness |
| replay §LVII.8 (`mocks/replay.py`) | parser + bramka zapisu | stan (migawka) + **nagrana** odpowiedź | harness |
| **ten pomysł** | agent (LLM z kandydującym promptem) + parser + bramka | stan (migawka) | **agenta** |

Metryka to werdykt bramki, czyli kontrakt egzekwowany w kodzie, a nie ocena innego LLM-a. Jest to zgodne z zasadą „kontrakty egzekwowane, nie promptowane”.

## 2. Stan dziś

- Architekt dopisuje regułę do `agents/<rola>/<agent>.md` w piaskownicy **od razu, w trakcie przebiegu**. Bramka `agent_mutator.rule_rejection_reason` ocenia tylko treść reguły, a nie jej skutek.
- Skuteczność ocenia dopiero po fakcie `agent_mutator._effective_rules`: czy kategoria błędu po regule występuje rzadziej niż przed nią. Warunek to co najmniej `MIN_CYCLES_AFTER_RULE = 3` cykli. Filtr jest wołany **tylko przy konsolidacji** (`consolidate_agent_prompt`).
- Replay (§LVII.8) ma 6 przypadków w `tests/replay/cases/` i obejmuje tylko wywołania `seed_coder*`, `seed_tester*` i `seed_writer*`. Planowania nie odtwarza.

## 3. Pomiar: czy złe reguły to realny problem (benchmarki 7–12.12)

6 commitów benchmarków × 4 tematy, **108 reguł** dopisanych przez ewolucję. Nie wykonano żadnego wywołania modelu.

**A. Czy błąd, który wywołał regułę, wrócił w tym samym przebiegu** (`scripts/evolution_effect.py --commits 6`):

| wynik | reguły | udział |
|---|---|---|
| błąd nie wrócił (`HELD`) | 42 | 39% |
| błąd wrócił mimo reguły | 30 | 28% |
| nie da się zmierzyć (reguły z planowania, bez własnej porażki w oknie 20 min) | 36 | 33% |

Spośród 72 reguł, które da się zmierzyć, **42% nie zatrzymało swojego błędu**.

**B. Kryterium `_effective_rules` puszczone wstecz na końcowych `failure_ledger.json`:**

- nieskuteczne: **31 / 108**; za młode do oceny (mniej niż 3 cykle do końca przebiegu): 30; wśród ocenialnych to około 40%,
- w trakcie przebiegów filtr zadziałał tylko przy **4 konsolidacjach** i usunął **5 reguł**. Około 26 reguł, które sam uznałby za nieskuteczne, zostało w promptach do końca przebiegu,
- kategorie reguł: `critic` 34, `pytest:*` 28, `audit:*` 33, `document` 10, `run:*` 4.

**Wniosek.** Prawie co druga reguła, którą da się zmierzyć, nie działa, a zostaje w prompcie. Problem jest realny. Najtańsza poprawka nie wymaga mocków: istniejący filtr działa za rzadko.

**Zastrzeżenia do pomiaru.** Obie miary są przybliżone i nie mówią o przyczynie. „Błąd nie wrócił” może wynikać z tego, że zadanie się skończyło. „Wrócił” nie oznacza, że reguła zaszkodziła. Kategoria `critic` jest bardzo szeroka, więc dla reguł z planowania kryterium B jest zgrubne.

## 4. Jak to zrobić najlepiej: etapami, każdy z warunkiem przejścia

### Etap 0: darmowy filtr częściej (bez wywołań modelu)

`_effective_rules` wołany nie tylko przy konsolidacji, ale także przy każdej nowej regule danego agenta i na końcu przebiegu. Reguły odrzucone trafiają do `evolution_history` (np. jako zdarzenie `RULE_DROPPED_INEFFECTIVE`) z liczbami `before`/`after`.

- Koszt: zero wywołań modelu.
- Ponowny pomiar: na następnych benchmarkach powtórzyć A i B z §3.
- **Warunek przejścia do etapu 1:** udział reguł, które nie zatrzymały swojego błędu, nadal jest wysoki (np. powyżej 25% mierzalnych).

### Etap 1: pomiar agenta na zamrożonych przypadkach (bez wpływu na ewolucję)

1. Więcej przypadków: `scripts/freeze_replay_case.py` uruchamiany po każdym benchmarku dla odrzuconych zapisów z `BUILDER_ANSWER_REJECTED`. Cel: co najmniej 20 przypadków na agenta (coder, tester, writer).
2. Nowy skrypt `scripts/eval_agent_on_cases.py`. Dla przypadku: migawka, preludium, **nowe** wywołanie modelu z bieżącym promptem agenta, potem `replay_on_state` i werdykt bramki. Wynik: odsetek zdanych przypadków dla każdego agenta, kilka prób na przypadek.
3. Skrypt leży w `scripts/` i `tests/`, poza harnessem. W harnessie nie ma gałęzi dla mocków (test higieny `mocks/`).
4. **Warunek przejścia do etapu 2:** wynik dla tego samego promptu jest stabilny między powtórzeniami (rozrzut wyraźnie mniejszy niż różnice, które chcemy wykrywać).

### Etap 2: bramka reguł między przebiegami

- Reguły zbierają się w przebiegu normalnie, tak jak dziś.
- **Między benchmarkami** (np. w nocy) każda reguła jest sprawdzana na:
  - przypadku, z którego powstała: czy go naprawia (ten przypadek trzeba zamrozić w chwili tworzenia reguły),
  - **K losowych przypadkach tego samego agenta** (np. K = 5): czy niczego nie psuje.
- Wczesne przerwanie: reguła, która nie naprawia swojego przypadku, odpada po 1 wywołaniu. Kolejne próby tylko przy wyniku granicznym.
- Do promptów przechodzi tylko to, co przeszło bramkę.

Koszt na regułę to stałe **1 + K** przypadków × liczba prób, czyli około 12 wywołań przy K = 5 i 2 próbach, **niezależnie od wielkości kolekcji przypadków**. Dla porównania: same wywołania budowniczych w przebiegach z 4.12 to 78, 38 i 90 na przebieg. Przy weryfikacji między przebiegami benchmark nic za to nie płaci.

### Ewentualny etap 3: miara modelu SML

Ten sam zestaw daje odsetek zdanych przypadków na agenta dla małego modelu. To liczba, po której widać, czy harness jest „zamknięty” na tyle, by odejść od samego LRM (`HARNESS_FORCE_TIER`).

## 5. Ryzyka

| ryzyko | skutek | ograniczenie |
|---|---|---|
| **Koszt rośnie z liczbą przypadków** | pełne „reguła × wszystkie przypadki × próby” zjada więcej niż benchmark | stałe K na regułę, tylko przypadki tego agenta, wczesne przerwanie, weryfikacja między przebiegami (etap 2) |
| **Prawo Goodharta / przeuczenie na zestawie** | reguły uczą się konkretnych przypadków, a nie ogólnej zasady | duża i rotowana kolekcja, losowe K, przypadki z różnych tematów; reguła nie może cytować przypadku (sprawdzane w `rule_rejection_reason`) |
| **Model nie jest deterministyczny** | jeden werdykt to szum, więc zła reguła może przejść, a dobra odpaść | kilka prób, porównanie odsetków; etap 1 najpierw mierzy rozrzut |
| **Za mało przypadków** | 6 przypadków to za mało, żeby cokolwiek rozstrzygnąć | zamrażanie po każdym benchmarku; etap 2 dopiero po osiągnięciu progu |
| **Zasięg: planowanie poza replayem** | 36 ze 108 reguł (planowanie, `critic`) nie da się tak ocenić, a to one są dziś najsłabiej mierzone | dla planowania zostaje filtr z etapu 0; odtwarzanie etapów planowania to osobny, większy pomysł |
| **Słaba metryka dla writera i krytyków** | bramka mierzy tylko `ref_compiler` i `TEXT_PROBLEMS`, a nie jakość tekstu | dla writera bramka tylko „nie psuje”; ocena jakości zostaje u krytyka (actor–critic, bez dodatkowych sędziów) |
| **Migawka nieaktualna po `REDESIGN_RESET`** | przypadek z okna po resecie daje inny werdykt niż na żywo (2/206 w 03 z 4.12) | takich przypadków nie zamrażać (ograniczenie znane z §LVII.8) |
| **Starzenie się przypadków** | po zmianie bramki lub parsera zamrożony werdykt traci sens | istniejący test replay (`test_replayed_answers.py`) wykrywa zmianę werdyktu; przypadek wtedy ponownie zamrozić albo usunąć |
| **Ewolucja zbyt zachowawcza** | bramka może dławić ewolucję, a ewolucja ma się dziać | bramka odrzuca tylko regułę, która **nie naprawia** swojego przypadku albo **psuje** inne; brak danych = reguła przechodzi |
| **Opóźnienie przy weryfikacji między przebiegami** | zła reguła działa do końca przebiegu, w którym powstała | etap 0 działa już w przebiegu; etap 2 pilnuje tego, co przechodzi dalej |
| **Kontekst z cabbage** | proxy czyta całe prompty, więc fałszywe `CONTEXT_OVERFLOW` mogą zaśmiecić wynik | ignorować `CONTEXT_OVERFLOW` z cabbage przy liczeniu werdyktów |

## 6. Otwarte pytania

- Czy reguły przechodzą między przebiegami lub tematami? Od tego zależy, ile daje etap 2 (weryfikacja między przebiegami chroni tylko to, co jest przenoszone dalej).
- Jakie K i ile prób na przypadek? Wynika to z rozrzutu zmierzonego w etapie 1.
- Czy przy tworzeniu reguły zamrażać automatycznie przypadek, z którego powstała? Bez tego etap 2 nie ma czego sprawdzić.

## 7. Odtworzenie pomiaru z §3

```
python scripts/evolution_effect.py --commits 6
```

Kryterium B: `_effective_rules` z `adk/tools/evolution/agent_mutator.py` wołane dla każdego agenta na `failure_ledger.json` z `git show <commit>:adk/workspace/benchmarks/<temat>/evolved_adk/state/failure_ledger.json`.
