# ADK Viewer — dokument projektowy

Przeglądarka przebiegów harnessu ADK: historia benchmarków z commitów, podgląd trwającego przebiegu i jego uruchamianie.
Ten dokument jest źródłem prawdy dla kodu w `viewer/`; zmiana zasad = zmiana tutaj najpierw.

## 1. Cel

| Zakładka | Pytanie, na które odpowiada |
|---|---|
| **Historia** | Jak wypadły dotychczasowe benchmarki? (kafelek na commit z wynikami w `adk/workspace/benchmarks`) |
| **Porównanie** | Czym różnią się przebiegi (do 4)? Czas, wywołania, czas obliczeń SML/LRM, ≈ tokeny, postęp w czasie, agenci — na wspólnych wykresach, z różnicą względem pierwszego. |
| **Na żywo** | Co harness robi teraz? Co z planu jest gotowe, co padło, co się toczy, który agent myśli? |
| **Przepływ** | Jak system działa krok po kroku? Który agent po którym, gdzie są rozgałęzienia i pętle, i jaki prompt ma każdy agent (klik w agenta). |
| **Na żywo → panel „Uruchom / konsola”** | Start i stop benchmarku albo **własnej pracy** (wklejony temat → `adk/workspace/experiments/<data_słowa-tytułu>/`) oraz konsola w panelu z prawej strony podglądu na żywo (dawna strona `/launch` przekierowuje tutaj z otwartym panelem). Checkbox „pytaj użytkownika” = człowiek w pętli: pytania z opcjami pojawiają się na górze Na żywo (§9c). |

Widok jednego przebiegu jest wspólny dla Historii i Na żywo: **Oś czasu** (plan i jego wykonanie), **Hipergraf**, **Agenci**, **Praca**.

Poza zakresem: edycja czegokolwiek w `adk/`, czytanie `.env`. Praca na innym komputerze niż lokalny — tylko historia, przez wersję wdrożoną (§13).

## 2. Stack

| Warstwa | Wybór | Wersja (≥ 2 tyg., sprawdzone 2026-11-18) |
|---|---|---|
| Framework | Nuxt 4 (`app/`, `server/`, `shared/`) | `nuxt` 4.6.4 |
| UI | Vuetify przez `vuetify-nuxt-module` | `vuetify` 4.3.2, `vuetify-nuxt-module` 0.19.5 |
| Ikony | `@mdi/js` (zestaw `mdi-svg`, bez fontu) | najnowsza ≥ 2 tyg. |
| Język | TypeScript `strict` | `typescript` 5.9.3, `vue-tsc` 3.3.14 |
| Graf | Cytoscape (tylko klient) | `cytoscape` 3.34.4 |
| Markdown | markdown-it | `markdown-it` 14.3.3 |
| Wykresy | ECharts przez `vue-echarts` (tylko porównanie; rejestrowane tylko linie i słupki) | `echarts` 6.1.0, `vue-echarts` 8.3.2 |
| Narzędzia | Bun (instalacja, uruchamianie, testy `bun test`), ESLint przez `@nuxt/eslint` | `bun` 1.3, `@nuxt/eslint` 1.17.0, `eslint` 10.14.0 |

Uruchomienie: `cd viewer && bun install && bun run dev` (port 3100, tylko `127.0.0.1`; 3000 zajmuje inna aplikacja). Kontrola: `bun run lint`, `bun run typecheck`, `bun test`.

Storybook: `bun run storybook` (port 6006) — `@nuxtjs/storybook` 10.0.3 / `storybook` 10.6.5, framework `@storybook-vue/nuxt` (startuje prawdziwą aplikację Nuxt, więc Vuetify, motyw i auto-importy działają jak w viewerze). Stories w `stories/*.stories.ts`, dane z prawdziwego przebiegu 18.11 w `stories/fixtures/` (`hypergraph.json`, `timeline.json`; `bun stories/fixtures/build.ts <events.jsonl>` odtwarza oś czasu). Vuetify jest tree-shakowany: komponenty `v-*` użyte w szablonach-stringach stories i dekoratora trzeba zaimportować z `vuetify/components`.

ESLint pilnuje zasad z §3: zakaz bloków `<style>`, atrybutów i bindowań `style`, limit 160 linii na plik i 40 na funkcję (poza testami).

## 3. Zasady kodu

1. **Bez własnego CSS.** Motyw jeden, ciemny: granatowe powierzchnie, wyrazisty szmaragdowy akcent (`primary`), zdefiniowany w `vuetify.config.ts`; animacje z przejść Vuetify (`v-slide-y-transition`, `v-fade-transition`, `v-expand-transition`). Żadnych bloków `<style>`, plików `.css`, atrybutów `style`. Wygląd = komponenty Vuetify, ich propsy (`color`, `variant`, `density`, `elevation`) i klasy narzędziowe Vuetify (`d-flex`, `ga-2`, `pa-4`, `text-medium-emphasis`, `text-truncate`). Kolory tylko z motywu (`primary`, `success`, `error`, `warning`, `info`, `surface-variant`). Zaokrąglenia i warianty to domyślne propsy w `vuetify.config.ts` (karty `xl`, chipy, przyciski i pola `pill`), nie atrybuty w szablonach. Jedyny wyjątek: `app/spa-loading-template.html` (ekran startowy przed załadowaniem aplikacji — Vuetify jeszcze nie istnieje, więc ma własne kilka linii CSS, kolory z motywu). **Animacje** (wszystkie wyłączają się przy `prefers-reduced-motion`): przejście `fade-transition` między stronami, szkielety `CommonPageSkeleton` w czasie ładowania, liczby odliczane do wartości (`CommonCountUp` / `useCountUp`), poświata wierzchołka zmieniającego stan w odtwarzaniu hipergrafu (`flashClass('changed')`), przejścia Vuetify w listach i oknach, rysowanie wykresów ECharts.
2. **Logika w composables, komponenty prezentują.** Komponent dostaje dane przez propsy, emituje zdarzenia, nie liczy niczego poza formatowaniem. Pobieranie, przekształcanie, filtrowanie, stan — w `use*`.
3. **Czyste funkcje w `shared/utils`.** Mapowanie zdarzeń na oś czasu, stany, kolory, formatowanie — funkcje bez Vue, testowane `bun test`, używane przez klienta i serwer.
4. **Typy w `shared/types`.** Jeden opis danych dla serwera i klienta; żadnych `any` w API.
5. **Małe pliki.** Komponent ≤ ~120 linii, composable ≤ ~80, funkcja ≤ ~30. Jeden plik = jedna odpowiedzialność. Za duże → podział, nie wyjątek.
6. **Nazwy po angielsku, teksty interfejsu po polsku.** Teksty interfejsu w `app/utils/labels.ts` i jego częściach `app/utils/labelParts/*` (jak `agent_texts.py` w harnessie).
7. **Serwer tylko czyta**, z dwoma wyjątkami: `server/api/launch/*` uruchamia i zatrzymuje proces, przy czym start własnej pracy zapisuje jej `experiment.json`, a `POST /api/live/answer` zapisuje odpowiedź autora (`state/hitl_answer.json` w piaskownicy przebiegu), a `POST /api/live/queue` jego zmianę kolejki zadań (`state/queue_edits/<czas>_<id>.json`, §9d); na maszynie w chmurze `POST /api/save` commituje i wypycha wyniki (§13a); kolejka uruchomień zapisuje swój stan w `viewer/.data/run_queue.json`. Żadnych importów z `adk/`; styk z harnessem = pliki, git, CLI `main.py`.
8. **Błąd danych nie psuje strony.** Brakujący plik (stare commity nie mają `events.jsonl`) = pusta sekcja z informacją, nie wyjątek. **Ładowanie i błąd to dwa różne stany, żaden nie udaje „braku danych”:** w trakcie — `CommonPageSkeleton` albo szkielet w miejscu treści (komunikat „brak pliku” dopiero po załadowaniu); błąd serwera — `CommonLoadError` z „Spróbuj ponownie” (`refresh()` z `useFetch`/`useAsyncData`); strumień na żywo po odmowie ponawia połączenie co 3 s; szczegóły wywołania pokazują tylko odpowiedź dla wciąż otwartego kroku (szybkie ← → nie mieszają odpowiedzi). Teksty Vuetify (tabele, paginacja) po polsku: `locale: pl` w `vuetify.config.ts` — zmiana tego pliku wymaga restartu `bun run dev`.
9. **Jeden kształt dla jednej rzeczy.** Okno elementu listy z ← → i Esc = `CommonBrowseDialog` + `useListDialog`; klikalna karta = `CommonHoverCard` (ramka w kolorze akcentu, bo cień na granacie jest niewidoczny); adresy przebiegu = `app/utils/runUrls.ts`; kolory statusów, werdyktów, tierów i kolejki = `shared/utils/colors.ts`; ikony = `app/utils/icons.ts`; JSON, który może być ucięty = `shared/utils/json.ts`. Nowy widok składa się z tych klocków, nie kopiuje ich.
10. **Telefon też.** Bez poziomego przewijania strony przy 390 px; pasek zakładek pokazuje wtedy same ikony, hipergraf startuje w widoku macierzy.
11. **Wykresy według metody dataviz.** Kolory serii przebiegów `SERIES_COLORS` i tierów `TIER_COLORS` (`shared/utils/compare.ts`) przeszły walidator palety na tle `#0a1430` (pasmo jasności, odstęp dla daltonistów, kontrast); kolor należy do przebiegu, nie do miejsca na liście. Jedna oś Y na wykres, linie 2 px, legenda + etykiety na końcu linii, podpowiedź pokazuje wszystkie przebiegi w danej minucie. Napisy w kolorach tekstu motywu (`useChartInk`), nie w kolorze serii. Brak danych = „—” i brak linii, nigdy fałszywe zero.

## 4. Źródła danych

Jeden interfejs, trzy implementacje (`server/utils/sources/`):

```ts
interface RunSource {
  listTasks(): Promise<string[]>                      // 01_rl_tictactoe, ...
  readText(task: string, rel: string): Promise<string | null>
  exists(task: string, rel: string): Promise<boolean>
}
```

| Źródło | `ref` | Skąd czyta | Uwagi |
|---|---|---|---|
| `git` | sha commita | `git show <sha>:adk/workspace/benchmarks/<task>/<rel>` | niezmienne → cache w pamięci po `(sha, ścieżka)` |
| `results` | `current` | `adk/workspace/benchmarks/<task>/<rel>` | ostatnie wyniki na dysku |
| `live` | `current` | `adk/workspace/benchmarks/_evolved_adk_state/<task>/` (`workspace/logs/`, `state/`) | pliki dopisywane w trakcie przebiegu |

Folder wyników wynika z nazwy przebiegu (`server/utils/repo.ts::resultsDirOf`): zwykłe zadanie → `benchmarks`, własna praca (`RRRR-MM-DD_…`) → `experiments`, badanie (`…__evo_r1`) → `ablation`.

Ścieżki w obrębie przebiegu (różne między źródłami, mapuje je `server/utils/layout.ts`):

| Co | `results` / `git` | `live` |
|---|---|---|
| zdarzenia | `logs/events.jsonl` | `workspace/logs/events.jsonl` |
| ślad agentów | `logs/agent_trace.jsonl` | `workspace/logs/agent_trace.jsonl` |
| hipergraf, kolejka, blueprint | `evolved_adk/state/*.json` | `state/*.json` |
| praca, wyniki | `thesis/`, `results/` | `workspace/` |

Commity historii: `git log --format=%H%x09%aI%x09%s -- adk/workspace/benchmarks`. Podsumowanie zadania z jego `events.jsonl`; przebiegi sprzed 17.11 nie mają tego pliku — wtedy status, wywołania LLM, przebudowy i czas pochodzą z `benchmark_summary.json` obok folderów zadań (`server/utils/legacySummary.ts`).

## 5. API (Nitro, `server/api/`)

| Metoda i ścieżka | Zwraca |
|---|---|
| `GET /api/history` | `CommitSummary[]` |
| `GET /api/changelog` | `Changelog`: sekcje audytu z datami i wszystkie commity ze statystyką zmian |
| `GET /api/runs/:source/:ref` | `TaskSummary[]` |
| `GET /api/runs/:source/:ref/:task` | `RunBundle` (zdarzenia, hipergraf, blueprint, kolejka, lista plików) |
| `GET /api/runs/:source/:ref/:task/calls` | `AgentCallSummary[]` (bez promptów) |
| `GET /api/runs/:source/:ref/:task/calls/:step` | `AgentCallDetail` (payload, odpowiedź, prompt systemowy) |
| `GET /api/agents/:name` | `AgentPrompt`: prompt bazowy agenta z `adk/agents/<grupa>/<name>.md` (nazwa tylko `[a-z_]`, szukana na liście plików, nie składana w ścieżkę) |
| `GET /api/runs/:source/:ref/:task/file?path=` | plik (obraz, PDF, CSV, markdown) |
| `GET /api/runs/:source/:ref/:task/files` | `RunFiles` (sama lista plików pracy: tekst, wyniki, rysunki, PDF) — zakładka Praca na żywo czyta ją ponownie, bez całego `events.jsonl` |
| `GET /api/live/stream` | SSE: nowe zdarzenia i zmiany stanu trwającego przebiegu |
| `GET /api/launch` | `LaunchStatus` (czy działa, PID, argumenty, ostatnie linie konsoli) |
| `POST /api/launch` | start: `{ tasks, provider, template?, resume? }` → `main.py --benchmark-task … --provider …`; `resume: { source, ref }` (jedno zadanie) dodaje `--resume-from <folder stanu albo zip migawki>` (`resume.snapshot` = plik z `logs/snapshots/`): z dysku (`results`, `live` — odmowa, gdy przebieg pisał w ostatnich 2 min) albo wypakowany z commita (`git archive`). Przyciski „Wznów od tego stanu” (nagłówek przebiegu), „Wznów stąd” przy zadaniu na osi czasu i przy replayu hipergrafu (ostatnia migawka sprzed wybranego momentu; zielony = bez błędów) |
| `DELETE /api/launch` | stop procesu |
| `GET /api/launch/queue` | `RunQueueState` (`current`, `items`, `paused`, `finished`) |
| `POST /api/launch/queue` | jak `POST /api/launch` → projekt na koniec kolejki (start od razu, gdy nic nie biegnie i kolejka nie jest wstrzymana) |
| `PATCH /api/launch/queue` | `{ id, move: -1 \| 1 }`, `{ id, remove: true }`, `{ paused }`, `{ clearFinished: true }` |
| `POST /api/launch` (cd.) | `ablation: none, h, evo, h-evo` dodaje `--ablation` (badanie hipergraf × samoewolucja; nie łączy się z `resume` ani `askHuman`, inaczej 400). Formularz wybiera kilka wariantów i powtórzeń, `splitRuns` robi z nich osobne pozycje kolejki. Wynik ma własny folder `adk/workspace/ablation/<zadanie>__<wariant>_r<n>` (`shared/utils/ablation.ts::ablationOf`), a „Dokończ” puszcza taki przebieg od nowa |
| `POST /api/launch` (cd.) | `parallel` (1-5, inaczej 400) dodaje `--parallel N`; `askHuman: true` dodaje `--ask-human`; `thesis: { name, title, topic, document }` zamiast zadań = własna praca: zapis `experiment.json` (istniejąca nazwa = 409) i `main.py --experiment <name>` (§9c) |
| `GET /api/experiments/examples` | `ExperimentExample[]` z `main.py --list-examples` (tematy benchmarków; czytane raz) |
| `GET /api/live/question` | `LiveQuestion` (`task` + `HumanQuestion` z `state/hitl_question.json` bieżącego przebiegu) albo `null` (brak pytania lub odpowiedź już zapisana) |
| `POST /api/live/answer` | `{ task, id, choice }` → `state/hitl_answer.json`; 409, gdy to pytanie już nie czeka albo opcji nie ma na liście |
| `POST /api/live/queue` | `{ task, op: remove \| first \| add, task_id?, target_node?, description? }` → `{ id }`; plik w `state/queue_edits/` (zapis obok i `rename`); 409, gdy przebieg nie trwa albo to nie on jest na żywo (§9d) |

`:source` ∈ `git | results | live`. Każda trasa waliduje parametry (`zod` z `h3` `getValidatedRouterParams`), ścieżki plików nie mogą wyjść poza przebieg.

## 6. Model danych (`shared/types/`)

- `RunEvent` — linia `events.jsonl` (`ts`, `event`, pola zdarzenia). Typy zdarzeń jako unia literałów.
- `TaskSummary` — status (`RUN_END`), czas, zadania gotowe/wszystkie, wywołania LLM, porażki weryfikacji, odrzucone zapisy, wersje planu, przeplanowania.
- `CommitSummary` — sha, data, wiadomość, `TaskSummary[]`.
- `Hypergraph` — `vertices` (`kind`, `state`, `attempts`, `failures`, `history`, `last_writer`, `files`), `edges` (`type`, `members` z rolami, `spec`, `fingerprint`, `observed`), `order`.
- `AgentCallSummary` / `AgentCallDetail` — z `agent_trace.jsonl` (`phase` request/answer/error) połączone z `LLM_CALL_END` po `step`.
- `TimelineEntry` — pozycja osi czasu (rozdz. 7).

## 7. Oś czasu (plan jako timeline)

Główny widok przebiegu. Pokazuje plan i jego wykonanie w kolejności, w jakiej się działo.

**Na górze: pasek faz** (`v-timeline direction="horizontal"`, `density="compact"`):

`Planowanie → Budowanie → Naprawy → Przeplanowania → Obrona i recenzja → Koniec`

Każda faza z liczbą pozycji i kolorem stanu (zielona: przeszła, czerwona: padła, niebieska: trwa). Klik przewija do fazy.

**Pod spodem: oś pionowa** (`v-timeline side="end" density="compact"`), jedna pozycja na wydarzenie istotne dla człowieka:

| Pozycja | Z jakich zdarzeń | Kropka | Rozwinięcie (`v-expansion-panels`) |
|---|---|---|---|
| Etap planu (od 2026-11-21, §XVI harnessu) | `PLAN_OUTLINE_CHECKED`/`_ACCEPTED`/`_REVISED`/`_KEPT` („Szkic planu”, „Rewizja szkicu”), `PLAN_MODULE_CHECKED`/`_ACCEPTED`/`_REOPENED`/`_NEEDS` („Interfejs <moduł>”), `PLAN_FUSED` („Plan złożony”) — na żywo widoczne już od `LLM_CALL_START` | `error` po próbie z uwagami, `success` po przyjęciu | próby z problemami kodu i blokadami krytyka, zastrzeżenia przyjęte ponad krytykiem, powody ponownego otwarcia, czego moduł potrzebował od zależności |
| Wersja planu | `PLAN_CHECKED` (+ `PLAN_REVIEWED`, `PLAN_PATCHED`, `PLAN_ACCEPTED_OVER_CRITIC`) | `error` z blokadami, `success` bez | naruszenia kodu, uwagi krytyka (głównego od §XVI), co łatka zmieniła / naprawiła / zepsuła |
| Hipergraf zbudowany | `H_BUILT` | `primary` | liczba wierzchołków, worków |
| Nowy agent | `AGENT_CREATED` | `secondary` | specjalizacja |
| **Zadanie** | `TASK_START` … `TASK_DONE` / `TASK_FAILED` / `TASK_DEFERRED` / `TASK_REQUEUED`, wszystkie `VERDICT` pomiędzy | stan końcowy zadania | **zagnieżdżona mini-oś prób**: każda próba = werdykt, odrzucone odpowiedzi, przegląd testu (`TEST_REVIEW`), ten sam błąd (`REPAIR_SAME_ERROR`), zmiana planu (`SPEC_AMENDED`/`SPEC_KEPT`/`SPEC_AMEND_SKIPPED`) |
| Czekanie | `TASK_WAITING` | `grey` | na co czeka |
| Przeplanowanie | `REPLANNED` | `warning` | nieudane wierzchołki, nowe zadania, odrzucone propozycje, luki |
| Przeprojektowanie (od 2026-11-25, §XXVIII.8 harnessu) | `REDESIGN_STARTED`, `IMPLEMENTATION_AUDITED`/`_FAILED` (z wywołaniami `implementation_auditor`), `REDESIGN_SOURCE_GRANTED` („Projektant czyta kod”), `REDESIGN_GUIDELINES` (z wywołaniami `plan_outline`), `REDESIGN_RESET`/`_REMOVED`, `REDESIGN_APPLIED`, `REDESIGN_FALLBACK` (`shared/utils/timeline/redesign.ts`) | `running` / `info` / `ok`, `warning` przy problemach w odpowiedzi projektanta i przy wycofaniu | decyzja dla każdego modułu (zostaje / zmieniony / nowy / usunięty, z powodem) i diagnoza nieudanych, co zastosowano (od nowa, usunięte, zachowane, zresetowane), zadania `D<n>_…`; przy wycofaniu powód i problemy. Wszystkie w fazie „Przeplanowania”, tak jak zadania `D<n>_…` |
| Obrona i recenzja (`review`) | `VERDICT` z `defense: true` („Obrona końcowa Gate 3”; przebiegi sprzed §LX: po wywołaniu `redteam_critic_guard`), `FINDINGS_ROUTED` (uwagi obrony do modułów i rozdziałów, `misc.ts`), wywołania `redteam_critic_guard` w rundzie recenzji, `THESIS_REVIEWED`, `THESIS_SENT_BACK`, `REDTEAM_FINDINGS_HEARD`, `THESIS_REVIEW_IN_PARTS`, `THESIS_REVIEW_METHOD_TOO_LATE`, `THESIS_REVIEW_NO_PROGRESS`, `THESIS_ACCEPTED_OVER_REVIEW` z wywołaniami `thesis_reviewer` (`shared/utils/timeline/review.ts`), zadania `V<n>_…` | `running` / `ok` / `warning` / `error` | błędy bramek obrony, uwagi recenzenta i czerwonego zespołu (`where`, `type`, `problem`, `fix`), odesłane rozdziały i moduły |
| Ewolucja | wywołania `evolution_architect` + `AGENT_MUTATED`, `AGENT_SPLIT`, `MUTATION_REJECTED*`, `PROMPT_CONSOLIDATED`, `VALIDATOR_PROMOTED`, `HARNESS_BUG_REPORTED`, `REPAIR_STUCK` (`shared/utils/timeline/evolution.ts`) | `secondary` / `warning` | reguła, powód odrzucenia, agent |
| Dane | `DATA_PRODUCED`, `DATA_STALE`, `DATA_FAILED` | `info` / `warning` / `error` | błąd eksperymentu |
| Koniec / wznowienie | `RUN_RESUMED`, `RUN_END`, `RUN_STOPPED` | stan przebiegu | luki |

Zasady:
- Mapowanie zdarzeń → `TimelineEntry` to czysta funkcja `buildTimeline(events)` w `shared/utils/timeline/` (`builder.ts` stan przejścia, `plan.ts`, `planStages.ts`, `tasks.ts`, `redesign.ts`, `review.ts`, `evolution.ts`, `misc.ts`, `index.ts` złożenie i fazy). Zadanie grupuje swoje naprawy (`T5_FIX1` → `T5`), ale `Q3_FIX1` z przebudowanej kolejki zostaje osobnym zadaniem. Każde wywołanie `LLM_CALL_*` trafia do pozycji, w której zaszło (wraz z numerem kroku w `entry.steps`), dzięki czemu żaden agent nie ginie, a kliknięcie chipa liczby wywołań filtruje zakładkę **Agenci** dokładnie po krokach tej pozycji. Testy: `shared/utils/timeline/timeline.test.ts` i `defense.test.ts` (przypadki) oraz `tests/timeline.real.test.ts` (prawdziwe przebiegi).
- `LLM_CALL_*` nie są osobnymi pozycjami — zasilają liczniki i rozwinięcie zadania (który agent, ile razy, ile sekund).
- Filtry (`v-chip-group`): typy pozycji, „tylko problemy”. Wyszukiwanie po pliku/wierzchołku.
- Na żywo oś rośnie od dołu; ostatnia pozycja ma stan „trwa” i pokazuje bieżące wywołanie agenta.

## 8. Pozostałe widoki przebiegu

- **Przegląd** (nagłówek przebiegu, `v-card` + `v-chip`): status, czas, liczniki z `TaskSummary`.
- **Hipergraf**: dwa widoki — graf (Cytoscape w `ClientOnly`, klik w worek wygasza wszystko poza jego członkami) i macierz incydencji (`shared/utils/incidence.ts`: wiersze = wierzchołki, kolumny = worki, chip roli P/C/T/O/X, obrys = członek dopisany z obserwacji); wierzchołki = pliki/rozdziały (kolor stanu), worki = romby (I/R/N), krawędzie z rolą; panel szczegółów (`v-navigation-drawer location="end"`) dla klikniętego elementu; `v-slider` odtwarzania — stany wierzchołków po `VERTEX_STATE` do wybranej chwili.
- **Agenci**: `v-data-table` wywołań (krok, agent, model, czas, zadanie, werdykt, decyzja; na żywo domyślnie od najnowszego kroku na górze, wraz z aktualnie trwającym wywołaniem `request` ze statusem „w toku”; wywołanie, którego prompt przekroczył okno modelu (`CONTEXT_OVERFLOW` z krokiem), ma chip „ucięty prompt”, a oś czasu notatkę we wpisie tego wywołania); szczegóły w `v-dialog`: payload i odpowiedź jako drzewo (`v-treeview`), prompt systemowy zwinięty.
- **Praca**: `thesis.md` przez markdown-it z wyróżnionymi wskaźnikami `\ref_*` (`v-chip` w treści), `results.csv` w `v-data-table`, rysunki, link do PDF.
- **Pliki** (też na żywo): moduły i testy projektu z wierzchołków H (`shared/utils/projectFiles.ts`) ze stanem, flagą „szkielet” (same `...`/`NotImplementedError`) albo „brak pliku”, licznik „X z Y napisanych” i podgląd treści z numerami linii. Kod czytany przez `/file` z `code/` (historia) albo `workspace/` (na żywo); na żywo `useProjectFiles` odświeża się z każdą paczką zdarzeń, gdy zakładka jest otwarta.

## 9. Na żywo i Uruchom

- **Na żywo**: SSE `/api/live/stream` — serwer obserwuje pliki piaskownicy (odczyt przyrostowy `events.jsonl` od ostatniego offsetu, `shared/utils/events.ts::logChunk`; log zapisany od nowa — to samo zadanie uruchomione ponownie albo wznowione, rozpoznane po krótszym pliku lub innej pierwszej linii — wysyła `run` i strona zaczyna od zera, zamiast trzymać stary `RUN_END`; oraz znaczniki zmian hipergrafu/kolejki i `agent_trace.jsonl`), wysyła nowe `RunEvent`, stan hipergrafu/kolejki oraz sygnał `trace` dla nowych wywołań agentów. Klient: `useLiveRun()` aktualizuje `events`, `hypergraph`, `queue` i `traceStamp`, dzięki czemu oś czasu, hipergraf i zakładka **Agenci** (lista wywołań, rozwinięty podgląd i otwarte okno szczegółów) odświeżają się na żywo. Dodatkowo tablica zadań (`v-row` z kolumnami: czeka / w toku / gotowe / padło / odłożone) i karta „Teraz” (otwarty `LLM_CALL_START`: agent, zadanie, model, sekundy).
- **Uruchom**: formularz (`v-select` zadania 01–04 / cały pakiet, dostawca `mock`/`ollama`/`google`, szablon), Start/Stop, konsola (`v-sheet` z ostatnimi liniami). Serwer: jeden proces naraz (`child_process.spawn` z `.venv` Pythonem, `cwd` = korzeń repo), status w pamięci, `.env` nietykany (dostawca tylko flagą).

- **Agenci naraz:** `LaunchParallelSlider` (1-5, im więcej, tym cieplejszy kolor) w formularzu i w oknie wznowienia; „Dokończ” bierze liczbę z ostatniego `TASKS_WRITTEN_AHEAD` (`runParallel`), a chip „N naraz” (`CommonParallelChip`, `TaskSummary.parallel`) stoi obok wariantu badania w nagłówku przebiegu i w Historii (numer w nazwie `_r<n>` to powtórzenie, nie liczba agentów). Karta „Teraz” pokazuje wszystkie otwarte wywołania (`openCalls`), a na osi czasu wywołania pisane z wyprzedzeniem należą do swojego zadania.

## 9c. Własna praca i człowiek w pętli

Bez osobnej strony: panel „Uruchom / konsola” na Na żywo ma przełącznik **benchmark / własna praca** i przełącznik **„Pytaj mnie w trakcie”** (`--ask-human`, działa w obu trybach). Własna praca: tytuł, temat, rodzaj dokumentu (`inzynierska` / `magisterska` / `paper`), nazwa folderu (`experimentName`: data + do 4 słów tytułu bez polskich liter, `shared/utils/experiment.ts`; podąża za tytułem, dopóki autor jej nie zmieni; `useOwnThesis`), „Wstaw przykład z benchmarków” (okno z tematami 01–04 z `main.py --list-examples`). Start (`POST /api/launch` z `thesis`) zapisuje `adk/workspace/experiments/<nazwa>/experiment.json` (istniejąca nazwa = 409) i uruchamia `main.py --experiment <nazwa>`; harness prowadzi go przez runner benchmarków (piaskownica `experiments/_evolved_adk_state/<nazwa>`, wyniki w folderze eksperymentu, `experiment.json` przetrwa kopiowanie).

Pytania: harness pisze `state/hitl_question.json` (`adk/core/human.py`: `id`, `asked_by`, `question`, `options`, `details` — markdown, `free_text` — własna odpowiedź dozwolona) i czeka na `hitl_answer.json` z tym samym `id`. Pytają: `topic_interviewer` przed planem — rozmowa w rundach, dopytuje, aż zrozumie (opcje ABC lub tak/nie + własna odpowiedź, wszystko dopisane do tematu) — oraz bramki promotora GATE_1/2/3: `details` pokazuje zarys planu / interfejsy / rozdziały, „Zatwierdzam” albo „Mam uwagi” (albo od razu własne słowa); uwagi wracają do pracy, bramka pyta ponownie — nie ma „wstrzymaj” (§LXII). Karta (`LiveQuestionCard`) renderuje `details` (`renderMarkdown`) i pole tekstowe; serwer przyjmuje odpowiedź przez `acceptedAnswer` (`shared/utils/human.ts`), historia pokazuje własną odpowiedź jako chip. Na żywo odpytuje `GET /api/live/question` co 1,5 s (`useHumanQuestion`: pytanie bieżącego przebiegu, `liveTask`) i pokazuje je w zakładce **Pytania** (badge, gdy coś czeka; `LiveQuestionsPanel`: karta czekającego pytania + historia pytań i odpowiedzi z `HUMAN_ASKED`/`HUMAN_ANSWERED`, `shared/utils/human.ts`); klik = `POST /api/live/answer`.

**Układ Na żywo (od 02.12):** zakładki Przegląd (połączenie, nagłówek przebiegu, „Teraz”, tablica kolejki — karta pokazuje `vertex` zadania (`thesis.md#ch4`), w kolumnie „czeka” ikona wykrzyknika z powodem z ostatniego `TASK_WAITING` po najechaniu (`waitingReasons`), a po `RUN_END`/`RUN_STOPPED` kolumna nazywa się „zablokowane”, bo te zadania już nie ruszą) → Pytania → Oś czasu (tu **najnowsze na górze**, `RunTimeline newest-first`; w historii przebiegu kolejność bez zmian) → Hipergraf → Agenci → **Praca** (od 08.12: `LiveThesisPanel` = `ThesisPanel` z historii; lista plików z `/files` (`useRunFiles`), tekst, `results.csv` i rysunki czytane ponownie przy każdej paczce zdarzeń, tylko gdy zakładka jest otwarta, jak w Plikach; rysunki z `&v=<stamp>`, żeby przerysowany wykres się przeładował) → Pliki. Na osi czasu `HUMAN_ASKED` / `HUMAN_ANSWERED` to pozycje „Pytanie do autora” / „Autor wybrał” (planu dla wywiadu, obrony dla bramek). Nazwy eksperymentów (`\d{4}-\d{2}-\d{2}_…`) przyjmuje `TASK_NAME`, a źródła `results`/`live` i strumień na żywo czytają je z folderu eksperymentów (`fsSource` z dwoma korzeniami, `live.ts`), więc „Na żywo” i przebieg na dysku działają jak dla benchmarku. Wznawianie eksperymentu — jeszcze nie. **Historia z commitów (17.12):** commit z wynikami to commit, który zmienił `adk/workspace/benchmarks` albo `experiments` (`history.ts`, `changelog.ts`); `gitSource` rozróżnia zadania po nazwie jak `fsSource` (`EXPERIMENT_NAME` → `experiments/`), więc przebieg pracy własnej z commita otwiera się i pakuje do snapshotu jak benchmark. Kafelki i okna (commit, „Wyniki na dysku”) pokazują najpierw benchmarki, pod nimi podsekcję „Prace własne” (`splitTasks`, `HistoryTaskRows`, `HistoryTaskCards`).

## 9d. Kolejka uruchomień (od 04.12)

Projekty startują jeden po drugim: benchmarki, własne prace, wznowienia. Nagłówek Na żywo ma trzy przełączane panele boczne (jeden naraz, wspólna obudowa `CommonSidePanel` — ta sama szerokość, przyciski akcji przyklejone na dole): **Uruchom** (`LaunchPanel`, formularz w sekcjach `CommonFormSection`: co uruchomić / temat pracy / Twój projekt / badanie ablacyjne / ustawienia przebiegu; zadania i warianty jako wiersze z polem wyboru `LaunchChoiceList`, ustawienia tak/nie jako `LaunchSwitchField`; nad przyciskami `launchSummary` mówi, ile przebiegów ruszy, albo że trzeba wybrać zadanie; `?launch=1`), **Kolejka** (`LaunchQueuePanel`) i **Konsola** (`LaunchConsolePanel`: stan procesu, „Zatrzymaj”, wyjście `main.py`; `?console=1`, otwiera się sama po Starcie). Obok **Start** jest **„Dodaj do kolejki”**; w trakcie przebiegu zostaje tylko on, a pola formularza są aktywne, żeby złożyć następny projekt. W panelu:
- co trwa (z kolejki albo „uruchomiony przyciskiem Start”);
- projekty czekające, z przyciskami ↑ ↓ i „usuń”;
- „Wstrzymaj / Wznów kolejkę”;
- zakończone (kod wyjścia, „zatrzymany”, „nie wystartował: <powód>”) z przyciskiem „wyczyść”.

Serwer (`server/utils/runQueue.ts`, stan w `viewer/.data/run_queue.json`, więc przeżywa restart viewera; harness o kolejce nie wie):
- Dodanie (`POST /api/launch/queue`) sprawdza projekt tak jak Start (`parseLaunch` w `launchRequest.ts`). Gdy nic nie biegnie i kolejka nie jest wstrzymana, projekt rusza od razu.
- Koniec procesu (`onLaunchEnd` w `launcher.ts`) uruchamia następny projekt.
- Proces przeżywa restart serwera viewera: `launcher.ts` nie trzyma stanu w pamięci. Wyjście `main.py` idzie do `viewer/.data/launch.log`, przebieg to rekord `viewer/.data/launch.json` (pid, argumenty, `stopped`, `endedAt`, `exitCode`), status i Zatrzymaj czytają rekord, koniec obsługuje jedna kopia modułu (przemianowanie rekordu). `runQueue.ts` czyta swój plik przy każdym wywołaniu.
- Ręczny Stop wstrzymuje kolejkę.
- Własna praca dostaje swój `experiment.json` dopiero przy starcie. Jej nazwa musi być wolna i nie może się powtarzać w kolejce (inaczej 409).
- Projekt, który nie wystartuje, trafia do zakończonych z powodem, a kolejka idzie dalej.
- Plugin `server/plugins/runQueue.ts` wczytuje kolejkę przy starcie serwera, więc działa też po przebiegu uruchomionym przyciskiem Start.

**Zatrzymany przebieg** (`taskkill /F`, harness nie zdąży zapisać końca): po wyjściu procesu `server/utils/runEndMarker.ts` dopisuje do `events.jsonl` piaskownicy `RUN_END {status: STOPPED | CRASHED, by: viewer, exit_code}`, jeśli przebieg nie ma końca. To jedyna linia, którą viewer dopisuje do logu harnessu. Bez niej Na żywo pokazywało RUNNING w nieskończoność, a wznowienie z `live` odmawiało jako „wciąż pisze” (`liveIsQuiet` przepuszcza teraz log zakończony `RUN_END`). `STOPPED` i `INTERRUPTED` mają kolor ostrzeżenia, nie błędu. Przebieg zabity poza viewerem albo przed restartem viewera rozpoznaje strumień na żywo. Co 15 s (`markDeadRun`) sprawdza: brak końca w logu, log cichy od 60 s, launcher nic nie prowadzi, a PID z `state/harness.pid` (harness zapisuje go zaraz po przygotowaniu piaskownicy, przed wywiadem — `runner.py`) nie żyje albo pliku nie ma. Wtedy dopisuje ten sam `RUN_END STOPPED` z `reason: process_gone`. Na Na żywo zatrzymany benchmark ma nad nagłówkiem `LiveStoppedAlert` z przyciskiem **„Dokończ”**: wznowienie z `live/current` z dostawcą jego ostatniego wywołania, na początek kolejki, kolejka rusza. Zakończone zadanie benchmarku z kodem ≠ 0 ma w kolejce przycisk **„Dokończ”**: wznowienie z `live/current` na początek kolejki (`POST /api/launch/queue?first=1`) i zdjęcie pauzy.

Sprawdzone na dwóch, a potem trzech pracach na mocku: druga ruszyła sama po pierwszej, a Stop trzeciej wstrzymał kolejkę.

**Eksportuj i wstrzymaj** (§LXIII): `LivePauseButton` (przegląd strony live, tylko gdy przebieg trwa) → `POST /api/live/pause` (`server/utils/pause.ts` pisze `state/pause_request.json`, jak `queueEdits`: `.tmp` + rename). Harness pauzuje po bieżącym zadaniu i zadaje pytanie `kind: 'pause'`; strona sama przechodzi do zakładki Pytania, a `LiveQuestionsPanel` pokazuje zamiast zwykłej karty `LivePauseCard`: `GET /api/live/export?task=` (zip z `state/export/praca.zip`), strefa przeciągnij-i-upuść / wybór pliku (`.tex` albo `.zip`, `shared/utils/authorImport.ts::importProblem`) — od 11.12 wspólna z recenzją przebiegu (`useThesisReview`, plik przez `POST /api/feedback`), pole uwag, „Wyślij poprawki i kontynuuj” (uwagi albo opcja „Wysyłam poprawki”) i „Kontynuuj bez uwag”. Przy wysłaniu karta oddaje recenzję `POST /api/live/review` (komentarze i zmiany tekstu → `state/author_comments.json`, plik kopiowany do `state/author_import/`), uwagi ogólne idą w odpowiedzi. Eksport i recenzja działają tylko, gdy pauza czeka (409 inaczej).

**Poprawki po końcu przebiegu** (§LXIII.4): „Pobierz LaTeX” w `RunHeader` (każdy niebiegnący przebieg) i w zakładce Praca (zawsze, gdy praca ma tekst; przebieg live: LaTeX składany przy pobraniu z kopii piaskownicy, `scripts/export_latex.py`) → `GET /api/runs/<source>/<ref>/<task>/latex` (`server/utils/thesisExport.ts`: zip `thesis.compiled.tex` → `thesis.tex`, bib, rysunki, klasa; `shared/utils/zip.ts` — zip bez kompresji, bez zależności). Okno „Wznów od tego stanu” (`LaunchResumeButton`, schowane, gdy przebieg trwa — `provideRunGoing`) ma strefę na poprawiony LaTeX (`POST /api/feedback` → `adk/workspace/author_feedback/<id>/`) i uwagi; „Wznów z poprawkami” = `main.py --resume-from … --author-feedback <folder>` (`authorFeedback.feedbackDir` dopisuje `notes.json` i `exported.tex` — LaTeX, który autor pobrał). Własną pracę też da się wznowić (`--experiment <nazwa> --resume-from`, `resumeDir` z `experiment`).

**Recenzja pracy** (11.12, §LXVIII.4), jak komentarze w dokumencie współdzielonym: nad pracą `ThesisReviewBar` — przełącznik „Tryb recenzenta”, „Pobierz LaTeX”, na dole paska przycisk „Nanieś poprawki” (tylko w trybie recenzenta, wyłączony bez recenzji; `LaunchResumeButton apply`: okno tylko z wyborem modelu i podsumowaniem recenzji; po końcu przebiegu); w trybie recenzenta strefa na poprawiony LaTeX (`CommonFileDrop`) i podpowiedź o pauzie, gdy przebieg trwa (wtedy przycisku nie ma). W tekście (`ThesisDocument`) skomentowane fragmenty są w `<mark class="bg-warning">` (`app/utils/highlight.ts`: `markPassage` po tekście ze zwiniętymi odstępami, także przez granice elementów; `clearMarks` przed każdym nałożeniem); klik w podświetlenie → `v-menu` z komentarzem (popraw, usuń); w trybie recenzenta zaznaczenie → `v-menu` w miejscu zaznaczenia (`target: [x, y]` z `selectedPassage`, podrozdział z najbliższego numerowanego nagłówka, `headingSection`). W trybie recenzenta pole na uwagę ogólną (`ThesisGeneralComment`) jest na dole okna jak pole czatu (`v-footer app`: układ zostawia nad nim miejsce na pracę i liczy się z szyną i dolnym paskiem telefonu). Obok pracy, też tylko w trybie recenzenta (razem z podświetleniami w tekście), jeden kafelek `ThesisComments` w dwóch częściach, bez własnego przewijania: u góry uwagi ogólne, pod nimi komentarze w tekście (klik → przewinięcie i dymek; „nie ma go w tym widoku”, gdy fragmentu nie ma w bieżącym widoku wskaźniki/wartości). Stan: `useThesisReview` (szkic `{ comments, file }` na serwerze per przebieg, `commentsKey(task, started)` → `GET|PUT /api/review/<key>`, `adk/workspace/author_feedback/drafts/`; wspólny przez `useState`). Tylko lokalnie: po deployu `ThesisPanel` nie dostaje klucza (`useDeployed`), więc nie ma paska, trybu recenzenta, pola na dole ani kafelka komentarzy; `LaunchResumeButton` też jest wyłączony, a `/live` przekierowuje na historię). Wysyłka: okno wznowienia → `feedback` (`id` pliku, `notes` = uwagi ogólne + wpisane, `comments` = komentarze do tekstu i zmiany tekstu (`pinned`) → `comments.json`), karta pauzy → `POST /api/live/review` + odpowiedź; po wysłaniu szkic czyszczony.

**Zmiany tekstu** (12.12): w trybie recenzenta dwustronny przełącznik „Komentarz | Zmiana” (`ThesisReviewBar`, `ReviewMode`; lewa strona pomarańczowa, prawa czerwona — `v-switch` z `base-color`, słowa po bokach też przełączają; na dole paska, po lewej od „Nanieś poprawki”; podpowiedź w kolorze strony). Po stronie „Zmiana” zaznaczenie otwiera pole z nowym tekstem fragmentu (puste usuwa); pozycja recenzji z `replacement` (`ThesisComment`, `isChange`), w tekście stary fragment `<del class="text-error">`, nowy `<ins class="text-success">` za nim, klik → dymek (`ThesisChange`, popraw, usuń). Wgrany poprawiony LaTeX (`.tex` albo `.zip`, `server/utils/unzip.ts::texOfZip`) → `POST /api/runs/…/<task>/latex-changes` (`server/utils/latexChanges.ts`: porównanie z LaTeX-em, który autor dostał — eksport pauzy `state/export/praca.zip` dla przebiegu live, inaczej `exportedTex`) → `shared/utils/latexChanges.ts::latexChanges`: części po znacznikach `%% adk:N.k`, słowa jak w wyrenderowanej pracy (`plainWords`), różnice słów (LCS, bliskie zmiany złączone, fragment z kontekstem do 4 słów, `source: 'latex'`); zmiana samych znaczników LaTeX-a → jedna zmiana linii LaTeX-a (`source: 'markup'`, tylko na liście). Nowy plik zastępuje zmiany poprzedniego, usunięcie pliku je zabiera. Kafelek `ThesisComments` ma trzecią część „Zmiany tekstu”. Harness (`adk/orchestration/run/author_changes.py`): zmiany idą prosto do pisarza podrozdziału (bez triage), zadanie niesie `author_changes`, a zapis odpowiedzi (`write_gate._reject_dropped_author_changes`) odrzuca taką, w której brakuje tekstu autora (dozwolone: interpunkcja, wielkość liter, literówki, końcówki; wartość = jej wskaźnik); sekcje z pliku harness już nie czyta — z pliku bierze tylko bibliografię i uwagi spoza podrozdziałów.

Wydajność trybu recenzenta: `app/utils/highlight.ts::markPassages` nakłada wszystkie fragmenty w jednym przejściu po tekście (wcześniej każdy komentarz od nowa przechodził całą pracę znak po znaku), a `useThesisReview` zapisuje optymistycznie: zmianę widać od razu, szkice idą na serwer kolejno w tle.

**Które wystąpienie (17.12):** zaznaczenie zapisuje obok fragmentu jego numer wystąpienia w pracy (`occurrence`, `selectedPassage` → `occurrenceAt` na tekście bez dopisanych `<ins>`), a `markPassages` stawia znak na tym wystąpieniu (`nthIndex`). Wcześniej fragment powtórzony w pracy (to samo zdanie, wskaźnik, krótka fraza) był skreślany na pierwszym wystąpieniu, choć autor zaznaczył inne. Szkice bez `occurrence` = pierwsze, jak dotąd. Harness dostaje dalej sekcję i fragment; powtórzenie fragmentu w obrębie jednej sekcji pisarz musi rozstrzygnąć sam.

**Własny projekt przy starcie** (§LXIV): `LaunchOwnThesisFields` ma strefę na zip projektu albo jego pliki (`CommonFileDrop multiple`, ścieżki z `webkitRelativePath`, `shared/utils/intake.ts::intakePath`) i pole publicznego repozytorium GitHub (`githubRepo`). `POST /api/intake/upload` / `POST /api/intake/github` (`server/utils/intake.ts`: `adk/workspace/intake/<id>/project`, `git clone --depth 1` bez `.git` i bez pytania o hasło) → `python -m adk.benchmarks.intake <folder>` (rozpakowanie, audyt) → `LaunchIntakeReport` (pliki wg rodzaju, brakujące paczki — tylko raport, błędy składni, pominięte sekrety). Id idzie w `OwnThesis.intake`; `saveThesis` kopiuje projekt do `experiments/<nazwa>/input` i dopisuje `"input": "input"`. Kopia w `intake/` jest tymczasowa: każde nowe wgranie kasuje starsze niż doba (`intakeCleanup.ts`); wcześniej zostawały na zawsze.

**Odpytywanie** (`usePoll`): `/api/launch`, `/api/launch/queue` i `/api/live/question` czyta jeden wspólny licznik na adres, bez względu na to, ile paneli ich używa, i nie wysyła zapytania, póki poprzednie nie wróciło. Wcześniej każdy panel miał własny `setInterval`; na wolnym serwerze dev zapytania piętrzyły się w limicie połączeń przeglądarki i strona stała do odświeżenia.

**Pytania do autora** (`LiveQuestionCard`): opcje jedna pod drugą, żadna nie jest wybrana z góry (pierwsza ma znaczek „polecane”), wysyła „Wyślij”; własne słowa dopisują się do opcji. `multiple: true` (np. metryki) — pola wyboru, odpowiedź to zaznaczone opcje złączone `; ` (`shared/utils/human.ts::composeAnswer`, `MULTI_SEPARATOR`; harness: `core/human.py::accepted_answer(multiple=)`).

**Edycja zadań przebiegu** (osobna rzecz, bez interfejsu od 04.12): `POST /api/live/queue` → `state/queue_edits/`, a w harnessie `adk/core/queue_edits.py` i `run/author_edits.py`: usuń / następne / dodaj prośbę `A<n>`, odpowiedź przez zdarzenie `QUEUE_EDITED`, pozycja „Autor …” na osi czasu.

**Okno commita (17.12):** klik w kafelek commita w Historii (`HistoryCommitCard` → `open`) otwiera `HistoryCommitDialog` na `CommonBrowseDialog` (← → po commitach widocznych po filtrach): pełny sha z kopiowaniem, statystyka zmian, każde zadanie w `HistoryCommitTask` (cały opis, status, start–koniec, wszystkie liczby `TaskSummary`, „Otwórz przebieg”, „Porównaj”) i pełna lista sekcji audytu (klik → `ChangelogAuditDialog` nad oknem; `keys` w `CommonBrowseDialog` oddaje mu wtedy strzałki). Wiersz zadania na kafelku dalej prowadzi prosto do przebiegu. Tak samo kafelek „Wyniki na dysku” (`HistoryRunList` → `open`) otwiera `HistoryCurrentDialog`: karty zadań `HistoryCommitTask` z `results/current` i — na maszynie w chmurze — przycisk „Zapisz wyniki” (§13a), który pytanie o nazwę commita i wynik zapisu pokazuje w swoim oknie.

**Zadanie = grupa przebiegów (29.12):** `shared/utils/taskGroups.ts` — przebieg badania (`01_…__evo_r3`) należy do zadania 01, a wszystkie własne prace to jedna grupa. Na grupach działają filtr „zadania” i lista zadań na wykresie; warianty badania mają osobny filtr. „Wyniki na dysku” (`HistoryRunGroups`) to zwinięte grupy z liczbą przebiegów na status, po rozwinięciu jeden wiersz na przebieg (`HistoryRunLine`); okna z kartami zadań pokazują jedną grupę naraz. Godziny i dni w całym viewerze są w strefie przeglądarki (`localTime` w `format.ts`), logi zostają w UTC.

**Kafelek commita = tylko zmiany (17.12):** `listHistory` dokłada do `CommitSummary` pole `changed` — zadania, których pliki commit zmienił względem pierwszego rodzica (`git diff --name-only`, także ich `_evolved_adk_state`; `changedTasks`). Kafelek pokazuje tylko je (`shownTasks`), więc niezmienione benchmarki z poprzedniego dnia nie wiszą na każdym commicie. Okno commita i filtry dalej biorą wszystkie zadania; pierwszy commit (bez rodzica) pokazuje wszystko.

**Przebiegi i tokeny (23.12):** KPI i wykres liczą każdy przebieg raz (`distinctRuns`: tylko zadania zmienione w commicie, a przebieg wznowiony — ten sam początek — tylko w ostatnim stanie). Wykres bez wybranego zadania pokazuje wszystkie przebiegi jako słupki (benchmarki i prace własne w dwóch kolorach), z zadaniem — linię tego zadania; domyślnie wszystkie przebiegi i suma tokenów. `TaskSummary.tokens` (`tokensOf`) = `prompt_tokens + completion_tokens` z udanych `LLM_CALL_END` (w logach od 22.12); starsze wywołania są szacowane jako `prompt_chars / 3,5` (grudniowe przebiegi: do 6% od policzonych) i mają „≈”; bez obu danych „—”, nigdy 0.

## 9a. Porównanie i nawigacja

**Porównanie** (`/compare?runs=git:362092f:01_rl_tictactoe,…`): wybór jest w adresie, więc link do porównania da się wysłać; przycisk „Porównaj” w nagłówku przebiegu otwiera je z tym przebiegiem, a „to samo zadanie w ostatnich commitach” wybiera jednym kliknięciem. `runProfile(events)` liczy z `events.jsonl` sumy (czas obliczeń `LLM_CALL_END.elapsed_s` ogółem i na tier, `LLM_CALL_START.prompt_chars`, wywołania i czas na agenta) i sumy narastające w minutach od startu. Modele są lokalne, więc „koszt” = czas obliczeń, a tokeny = znaki / 4 (podpisane jako szacunek; `prompt_chars` jest od 18.11). Przebiegi sprzed 17.11 nie mają zdarzeń: w tabeli mają tylko czas, wywołania i przebudowy z `benchmark_summary.json`, na wykresach ich nie ma.

**Planowanie na osi czasu** to trzy kroki z własnymi wpisami: „Plan początkowy” / „Poprawka planu N” (wywołanie `task_planner`, od startu ze statusem „w toku”), „Weryfikacja planu N” (wywołanie `plan_critic_guard` + `PLAN_CHECKED`). Wpis planisty pamięta numer wywołania (`entry.step`), a okno i rozwinięty kafelek pokazują sam plan z odpowiedzi w `agent_trace.jsonl` (`TimelinePlanView`: praca, zadania, interfejsy); adres przebiegu dostaje przez `provideRunAt`/`useRunAt`.

**Płynność:** strumień na żywo oddaje nowe zdarzenia paczką najwyżej raz na sekundę (`useLiveRun`), połączenie i ponawianie w `useEventStream`; karty commitów renderują się przy przewijaniu (`v-lazy`); układ grafu liczy się po animacji zakładki; bez przejść między stronami (czekanie 0,3 s przed każdym ciężkim montowaniem).

**Nawigacja:** na desktopie wąski pasek z ikonami po lewej, rozwijany po najechaniu; na telefonie dolny pasek. **Ctrl K** (albo przycisk w pasku) otwiera paletę: wszystkie strony i wszystkie przebiegi (commit × zadanie, wyniki na dysku), filtr po każdym wpisanym słowie, ↑ ↓ i Enter.

## 9b. Przepływ systemu

Strona `/flow` (tylko lokalnie, jak Na żywo: czyta `adk/agents/`): schemat blokowy od **Start** do **Koniec**, od góry do dołu — krok bez modelu (prostokąt), agent (zaokrąglony prostokąt), rozgałęzienie „jeśli” (romb) i strzałki; pętle (powrót do wcześniejszego kroku) są przerywane. Klik w blok otwiera boczny panel: opis kroku i, dla agenta, jego prompt (markdown).

- **Źródło prawdy o przepływie** to `shared/utils/flow/` (węzły z pozycją `col`/`row`, krawędzie z etykietą); teksty po polsku w `app/utils/labelParts/flow.ts`. To ręczny opis kodu harnessu (`orchestrator.run`, `plan_stages`, `building`, `verification`, `repair`, `fragment_replan`), nie generowany: zmiana przepływu w harnessie = zmiana tutaj.
- **Pilnuje go test** (`flow.test.ts`): każdy plik promptu w `adk/agents/` jest na schemacie i odwrotnie, krawędzie wskazują istniejące węzły, każdy węzeł ma tekst.
- **Prompt bazowy**, nie wyewoluowany: prompt konkretnego wywołania w przebiegu jest w widoku Agenci.
- Układ: Cytoscape z pozycjami z danych (`preset`), bez automatycznego układu — kolejność i kolumny są decyzją autora schematu.

## 10. Struktura katalogów

```
viewer/
  nuxt.config.ts            # vuetify-nuxt-module, @nuxt/eslint; ssr: false; 127.0.0.1:3100
  vuetify.config.ts         # motyw „adk” (granat + szmaragd), ikony mdi-svg, domyślne propsy (zaokrąglenia)
  eslint.config.mjs         # zakaz style, limity linii
  shared/                   # bez Vue: wspólne dla serwera i klienta, testy *.test.ts obok
    types/                  # run, hypergraph, timeline, calls, live, changelog
    utils/
      timeline/             # buildTimeline: builder, plan, tasks, misc
      events, json, summary, replay, graph, incidence, roles, states, colors, format,
      historyStats, audit, changelogDays, live, markdown, csv, jsonTree, projectFiles, compare (runProfile, valueAt, klucze, kolory)
  server/
    utils/sources/          # RunSource: gitSource (git show), fsSource (results, live), types, index
    utils/                  # repo (git), runLayout, runBundle, legacySummary, history, calls, changelog, live, launcher, params
    api/                    # history, changelog, runs/[source]/[ref]/[task]/{index,file,files,calls}, live/stream (SSE), launch
  app/
    app.vue                 # pasek z logo i wyszukiwaniem; boczny pasek (desktop) albo dolny (telefon); paleta Ctrl K
    pages/                  # index (Historia), compare (Porównanie), changelog (Postęp), live, launch, run/[source]/[ref]/[task]
    components/
      common/               # BrowseDialog, HoverCard, Chart (ECharts), PageHeader, StatusChip, CopyButton
      nav/                  # AppRail (ikony, rozwija się po najechaniu), BottomNav, CommandPalette (Ctrl K)
      compare/              # RunPicker, MetricTable, OverTimeCharts, AgentBars, TierSplit
      history/              # KpiTiles, HistoryFilters, TrendCard, RunList, TaskStatusRow, CommitCard
      changelog/            # ChangelogDay, AuditDialog
      run/                  # RunHeader
      timeline/             # RunTimeline, PhaseStrip, TimelineFilters, TimelineEntryCard, DetailList, TaskAttempts, EntryDialog
      graph/                # HypergraphPanel, HypergraphCanvas, IncidenceMatrix, ReplayControls, GraphLegend,
                            # ElementDetails, ElementDialog, ElementBody, VertexDetails, BagDetails
      agents/               # AgentsPanel, CallsTable, CallPreview, CallDialog, JsonTree
      thesis/               # ThesisPanel, ThesisDocument, ResultsTable, FigureGallery
      files/                # FilesPanel, FilesList, FilesViewer
      live/                 # NowCard, TaskBoard, TaskDialog
      launch/               # LaunchForm, ConsoleTail
    composables/            # useHistory, useHistoryDashboard, useChangelog, useRunBundle, useTimeline,
                            # useHypergraphReplay, useGraphElement, useGraphStyle, useCytoscape, useAgentCalls,
                            # useCallDetail, useThesis, useProjectFiles, useLiveRun, useLauncher, useListDialog, useArrowKeys, useSecondsSince,
                            # useCompare (wybór w ?runs=), useChartInk, useCommandPalette
    utils/                  # labels (+ labelParts/), icons, runUrls, nav (lista stron), chartOptions, compareMetrics, echarts
  stories/                  # Storybook: *.stories.ts, fixtures/ z przebiegu 18.11
  .storybook/               # main.ts (@storybook-vue/nuxt), preview.ts (ciemny v-app)
  tests/                    # timeline.real.test.ts: oś czasu z prawdziwych events.jsonl
```

Nazwy komponentów nadaje Nuxt: katalog + plik, ze zdublowanym przedrostkiem zwiniętym (`agents/AgentsPanel.vue` → `<AgentsPanel>`, `graph/ElementDialog.vue` → `<GraphElementDialog>`). Zła nazwa w szablonie nie daje błędu kompilacji, tylko ostrzeżenie w konsoli i pusty element — stąd zrzuty ekranu i Storybook przy każdej zmianie widoku.

## 11. Etapy

| Etap | Zakres | Gotowe, gdy |
|---|---|---|
| 1 | szkielet (Nuxt + Vuetify, motywy), źródła `git` i `results`, `/api/history`, Historia (kafelki), nagłówek przebiegu | kafelki 10 commitów z benchmarkami, przebieg otwiera się z każdego |
| 2 | `buildTimeline` + Oś czasu (pasek faz, oś, rozwinięcia, filtry) | oś przebiegu 01 z 18.11 pokazuje 3 wersje planu, 34 zadania z próbami, 4 przebudowy kolejki; testy `bun test` `buildTimeline` |
| 3 | Agenci (tabela + szczegóły) | wywołanie otwiera payload i odpowiedź |
| 4 | Hipergraf z odtwarzaniem | stany wierzchołków zmieniają się z suwakiem |
| 5 | źródło `live` + SSE + tablica zadań + „Teraz” | przebieg na mocku widać na żywo |
| 6 | Uruchom | start/stop przebiegu na mocku z przeglądarki |
| 7 | Praca; porównanie dwóch commitów | — |

**Stan (2026-11-18): wszystkie etapy 1–7 zrobione.** Historia (22 commity + wyniki na dysku); widok przebiegu: Oś czasu (pasek faz, filtry, próby zadań, chipy agentów, przejście do wywołań), Hipergraf (graf dwudzielny z podświetlaniem worka i jego członków, **macierz incydencji** wierzchołki × worki z chipami ról, odtwarzanie stanów, szczegóły), Agenci (tabela z rozwijanym podglądem, okno z odpowiedzią i payloadem jako drzewo, surowa odpowiedź, prompt), Praca (markdown z klasami Vuetify i wyróżnionymi wskaźnikami, przełącznik wskaźniki/wartości, wyniki CSV, rysunki, PDF); Na żywo (SSE, karta „Teraz”, tablica kolejki, oś/hipergraf/agenci trwającego przebiegu); Uruchom (formularz, start/stop `main.py`, konsola). Testy: `bun test` (10). **2026-11-19:** dashboard historii (kafelki, filtry dat — gotowe zakresy i `v-date-input`, zadań i statusów, trend `v-sparkline` dla wybranego zadania i metryki), karty commitów ze statystyką zmian i sekcjami audytu od poprzedniego commita, strona **Postęp** (`/changelog`: `audit_repairs.md` + commity dzień po dniu, `shared/utils/audit.ts`, `changelogDays.ts`), nawigacja ← → w oknach (wywołania agentów, rysunki, sekcje audytu) i w odtwarzaniu hipergrafu (`useArrowKeys`), kopiowanie promptów i odpowiedzi, nagłówki stron i okruszki. Testy: 13. Potem: zaokrąglenia w motywie (karty/arkusze `xl`, chipy/przyciski/pola `pill`), ikony w chipach, okna szczegółów z ← → dla pozycji osi czasu (`EntryDialog`), wierzchołków i worków (`ElementDialog`) i zadań na żywo (`TaskDialog`), zwijane długie komunikaty prób (tracebacki), **Storybook** z historiami komponentów. **Porządki:** wspólne okno `CommonBrowseDialog` + `useListDialog` (6 okien), `CommonHoverCard`, `useGraphElement` + `GraphElementBody`, `runUrls`, kolory werdyktów/tierów/kolejki w `colors.ts`, `shared/utils/json.ts`; usunięte `CallDialogHeader`, `ClientOnly` (ssr: false), zbędne eksporty; widok telefonu (zakładki-ikony, macierz zamiast grafu). Testy: 15. **Potem:** strona **Porównanie** (tabela z różnicami, 4 wykresy narastające w czasie, agenci, SML/LRM; ECharts), nawigacja: boczny pasek z ikonami, dolny pasek na telefonie, paleta Ctrl K, przycisk „Porównaj” w przebiegu. Testy: 19. **Potem:** ekran startowy, przejścia stron, szkielety, liczby odliczane, poświata zmian w grafie. **Ładowanie i błędy:** sprawdzone na każdej stronie przy API opóźnionym o 2,5 s i przy odpowiedziach 500 — wszędzie szkielet, potem treść albo komunikat z ponowieniem.

## 12. Decyzje otwarte

- Zakładka **Uruchom** startuje procesy na komputerze użytkownika (tylko localhost) — do potwierdzenia przed etapem 6.
- **Zakres historii**: wszystkie commity z `adk/workspace/benchmarks` (od 05.11); starsze bez `events.jsonl` pokazują tylko to, co mają.

## 13. Wersja wdrożona (Firebase Hosting, plan Spark)

Ten sam viewer, zbudowany z `NUXT_PUBLIC_DEPLOYED=true`: tylko historia z gita, statyczne pliki, bez serwera i bez logowania (to tylko podgląd). Z maszyną w chmurze i logowaniem: §13a.

| Lokalnie | Wdrożony |
|---|---|
| Nitro czyta git, dysk i piaskownicę | brak serwera: SPA z `nuxt generate` + paczki snapshotu w `/snapshot/*.json` |
| Historia, Porównanie, Postęp, Na żywo, Uruchom | bez Na żywo i Uruchom (`localOnly` w `nav.ts`, `LOCAL_ONLY` w middleware `local-only.global.ts`); „wyniki na dysku” puste |

**Dane = snapshot API.** `scripts/snapshot.ts` przechodzi po lokalnym API (`bun run dev` musi działać) i zapisuje w `.snapshot/` paczki JSON: `index` (`/api/history` + `/api/changelog`) i jedną na przebieg (`<task>_<drzewo gita folderu przebiegu>`, od 30.12: commity, które niosą przebieg bez zmian, wskazują tę samą paczkę przez `TaskSummary.tree`; klient bierze commit i podsumowanie z `index`; bundle, wywołania, szczegóły każdego wywołania, pliki jako base64). Typy w `shared/types/snapshot.ts`. Spakowany przebieg nie jest czytany drugi raz, historia też czyta każdy przebieg raz (`server/utils/history.ts`), a serwer odpala najwyżej 16 procesów `git` naraz (`limit.ts`). `generate:deployed` kopiuje `.snapshot/` do `.output/public/snapshot/`; Hosting kompresuje w transferze, a `firebase deploy` wysyła tylko zmienione pliki. Całość ~47 MB / 70 paczek (2026-11-19), w limitach Spark.

**Klient bez zmian.** `app/plugins/deployed.client.ts` (lokalnie nic nie robi) podmienia `globalThis.fetch` dla `/api/*` (`app/utils/snapshot/fetchShim.ts` + `packs.ts`): ofetch woła `globalThis.fetch` przy każdym zapytaniu, więc `useFetch`/`$fetch` we wszystkich composables dostają odpowiedzi z paczek (`snapshotRoute` w `shared/utils/snapshot.ts`, testy obok). Jedyny wyjątek: rysunki i PDF w `<img>`/`href` idą przez `useFileUrls` (adresy `blob:`).

**Cache:** adresy stron (`/`, `**/!(*.*)`) i `*.html` dostają `no-cache`, żeby po deployu nikt nie został na starej wersji z plikami JS, których już nie ma; `/_nuxt/**` i paczki snapshotu są niezmienne (rok). `public/sw.js` i `public/service-worker.js` to „wyłącznik” service workera po aplikacji, która wcześniej stała na tej domenie: przeglądarka z takim workerem pobiera go przy sprawdzaniu aktualizacji, a on wyrejestrowuje się, czyści swoje cache i przeładowuje karty. Viewer własnego service workera nie ma.

**Deploy robi GitHub Actions** (od 16.12, `.github/workflows/deploy-viewer.yml`): po każdym pushu na `main` albo `cloud-runs` buduje viewer z `main`, a historię z obu gałęzi (`ADK_HISTORY_REFS=HEAD origin/cloud-runs` w `server/utils/history.ts`; lokalnie zmienna pusta = bieżąca gałąź), robi snapshot (paczki z poprzednich deployów w cache Actions), `generate:deployed` i `firebase deploy`. Sekret `FIREBASE_SERVICE_ACCOUNT` (konto usługi z rolą Firebase Hosting Admin) w ustawieniach repo; projekt Firebase bierze się z klucza, opcjonalnie `FIREBASE_CONFIG` (cały `firebaseConfig` aplikacji Web; włącza logowanie, klucz prywatny w nim zatrzymuje deploy) i `GATEWAY_URL` (maszyna).

**Ręcznie nadal można** (np. podgląd przed pushem). `viewer/.env` (poza repo, szablon `.env.example`) trzyma `FIREBASE_PROJECT_ID`. `bun run dev` w jednym terminalu, w drugim `bun run deploy` (snapshot → generate → `scripts/deploy.ts`: `firebase deploy --project <FIREBASE_PROJECT_ID> --only hosting`). Podgląd przed wysłaniem: `bunx firebase emulators:start --only hosting --project demo-viewer` (port 5000).

## 13a. Maszyna w chmurze (GCP) za logowaniem (od 16.12)

Wersja wdrożona może dostać serwer: harness i serwer viewera (Nitro) działają na maszynie GCP, włączanej tylko na czas pracy. Bez konfiguracji (puste zmienne niżej) wdrożony viewer zostaje taki jak w §13.

```
przeglądarka ──(web.app: SPA + snapshot)──> historia jak w §13
     │  token Firebase (Authorization albo ?token= dla strumienia)
     ▼
bramka (Cloud Run, scripts/cloud/gateway) ── sprawdza token, GET /vm, POST /vm/start|stop
     │  /api/* przez sieć VPC (adres wewnętrzny, port 3100)
     ▼
maszyna `adk` (Compute Engine): Nitro (`adk-viewer.service`) + harness; bez otwartych portów poza SSH
```

- **Adresy z ukośnikiem:** Firebase Hosting serwuje strony jako `/auth/login/`; strony logowania rozpoznaje `isPublicPath` (`shared/utils/authForm.ts`, bez końcowego ukośnika), a `returnPath` nigdy nie wraca na stronę logowania — wcześniej po pierwszym „Zaloguj” zostawało się zalogowanym na `/auth/login/` i trzeba było klikać drugi raz.
- **Logowanie tylko w wersji wdrożonej** (`NUXT_PUBLIC_FIREBASE_*` przy `generate`): Firebase Auth, e-mail i hasło, reset hasła przez Firebase; rejestracji nie ma (wyłączona w konsoli Firebase, konta zakłada właściciel). Bez zalogowania cała strona kieruje na `/auth/login` (`auth.global.ts`); otwarte są tylko strony logowania (`PUBLIC_PATHS` w `shared/utils/authForm.ts`): `/auth/login`, `/auth/reset` (e-mail → link) i `/auth/action` (link z maila → nowe hasło dwa razy, wymagania polityki haseł z Firebase przy polu; adres ustawiony w szablonie maila Firebase). Pola walidowane przed zapytaniem do Firebase (`app/utils/cloud/rules.ts`), zalogowanie trzyma Firebase w IndexedDB przeglądarki. Wszystkie trzy mają wspólne ruchome tło na canvasie (`pages/auth.vue` → `AuthBackdrop`, `useBackdrop`; karta zgłasza się przez `AUTH_FRAME`), które nie restartuje się przy przejściu między nimi: cyberpunk: neonowa paleta przeskakuje w rytmie 0,6 s (poniżej 3 błysków/s — granica fotowrażliwości), podłoga synthwave, scanlines, glitche (`app/utils/backdropSky.ts`); karty graficzne z 1–3 wiatrakami dryfują i odbijają się od krawędzi, gruby wąż omija je w drodze do jedzenia (BFS w `shared/utils/backdrop.ts`, z testami); wokół bieżącej karty tęczowa, płynąca ramka rysowana na tym samym canvasie (bez CSS); przy `prefers-reduced-motion` jedna nieruchoma klatka. Lokalnie nic się nie zmienia; tylko pod `nuxt dev` strony logowania są otwarte do podglądu (bez konfiguracji Firebase wysłanie formularza kończy się błędem). Paczki snapshotu pozostają plikami statycznymi — logowanie chroni serwer, nie historię.
- **Serwer jest, gdy jest bramka** (`NUXT_PUBLIC_GATEWAY`): `useHasServer()` = lokalnie albo wdrożony z bramką. Wtedy wracają Na żywo, Przepływ, wznawianie i recenzja pracy; shim (`fetchShim.ts`) odpowiada z paczek na to, co ma snapshot, a resztę `/api/*` wysyła do bramki z tokenem. „Wyniki na dysku” pochodzą z maszyny, gdy działa (wyłączona = pusto, historia się nie psuje). Przebiegi z chmury trafiają do Historii dopiero po merge `cloud-runs` i `bun run deploy`. Strumień na żywo idzie wprost do bramki z `?token=` (EventSource nie wysyła nagłówków).
- **Dostawcy modeli w chmurze:** maszyna nie ma Ollamy ani mocków, więc wdrożony viewer proponuje tylko `cabbage` (domyślnie) i `google` (`launchProviders` w `shared/utils/launch.ts`, `useProviders`); serwer na maszynie (`ADK_CLOUD=1` w `adk-viewer.service`) odrzuca inne. Konto zalogowanego (`NavAccountButton`) to ostatni, zielony przycisk w prawym górnym rogu.
- **Maszyna** (`LiveMachineCard` na Na żywo): stan i przyciski Włącz/Wyłącz (`useMachine`, `GET /vm`); `ready` = serwer viewera na maszynie odpowiada.
- **Zapis wyników: przy wyłączeniu i na żądanie.** `adk-save.service` przy każdym zamknięciu systemu (przycisk, `shutdown` po przebiegu, bezczynność, limit czasu maszyny) uruchamia `save_results.sh`: commit `adk/workspace/benchmarks`, `experiments` i `ablation` na gałąź `cloud-runs` i push. Ten sam skrypt odpala przycisk **„Zapisz wyniki”** (z polem „Nazwa commita”: podpowiedź `benchmarks DD.MM`, `defaultSaveMessage`, do edycji; serwer przyjmuje jedną linię do 200 znaków, `saveMessage`, i podaje ją skryptowi jako argument, bez powłoki; zapis przy wyłączeniu zostaje `benchmarks DD.MM (gcp)`) (`CloudSaveResults`, `useSaveResults` → `POST /api/save`, tylko przy `ADK_CLOUD=1`) w karcie maszyny na Na żywo i pod „Wynikami na dysku” w Historii; wynik pokazuje wyjście gita. Od 17.12 skrypt sam ustawia tożsamość gita, gdy maszyna jej nie ma, pcha także commity z wcześniejszych nieudanych pushy i dopisuje każdą próbę do `~/adk_save.log` — do 16.12 ani jeden zapis nie dotarł na `origin` (brak `cloud-runs`). Bezczynność: `idle_shutdown.sh` (cron) wyłącza po 30 min bez `main.py`, bez SSH i bez otwartego połączenia z viewerem.
- **Historia sama się odświeża (17.12):** strona Historii co minutę (przy widocznej karcie, `useHistoryUpdates`) czyta od nowa „Wyniki na dysku”, a commity — lokalnie zawsze, po deployu tylko gdy `snapshot/index.json` (`no-cache`, 304 bez zmian) ma inną listę commitów (`packReader.refreshIndex`, `utils/snapshot/refresh.ts`). Wyniki wypchnięte z maszyny pojawiają się więc kilka minut po pushu (czas GitHub Actions) bez przeładowania. Szkielet i błąd tylko przy pierwszym ładowaniu, odświeżenie w tle nie mruga stroną.
- **Gateway się nie zapycha (17.12):** gateway ma `--max-instances 3 --concurrency 1000`, bo przy jednej instancji i 80 miejscach otwarte karty (strumień Live trzyma połączenie do godziny) zapchały go i Cloud Run odpowiadał 429 bez nagłówków CORS, co w przeglądarce wyglądało jak błąd CORS. Gateway przerywa zapytanie do maszyny, gdy przeglądarka się rozłączy. Przeglądarka: `usePoll` i `useMachine` pytają tylko przy widocznej karcie (`utils/visibleInterval.ts`), a `useEventStream` zamyka strumień po minucie w ukrytej karcie i łączy się znów po powrocie (nie od razu, bo ponowne połączenie przysyła cały przebieg). `gatewayFetch` ustawia `gatewayDown` (`gatewayFailing`: 429, 500, 502, 504 albo brak odpowiedzi; 503 to „maszyna wyłączona”), a `NavConnectionSnackbar` pokazuje wtedy pasek, a przy braku sieci w urządzeniu pasek „offline”.
- **Lżejszy start (17.12):** wykresy to `LazyCommonChart`, więc echarts (~580 KB) ładuje się dopiero przy wykresie, a nie razem ze stroną Historii. Logo na ekranie ładowania pulsuje w osobnej warstwie (`will-change`), więc nie zacina się, gdy telefon parsuje aplikację.
- **Instalacja:** maszyna — `scripts/cloud/setup_vm.sh`; bramka — `scripts/cloud/gateway/deploy.sh` w Cloud Shell. Opis kroków: `scripts/cloud/README.md`.
