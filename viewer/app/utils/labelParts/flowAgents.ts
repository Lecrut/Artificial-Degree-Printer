import type { FlowText } from './flowSteps'

/** The agents: what each does and when it runs. The prompt itself comes from `adk/agents/` (the base version, not an evolved one). */
export const flowAgents: Record<string, FlowText> = {
  topic_interviewer: {
    label: 'topic_interviewer',
    note: 'Tylko w eksperymencie z viewera: przed planem czyta wklejony temat i sam decyduje, czy dopytać autora (do 3 pytań zamkniętych, 2–4 opcje). Odpowiedzi trafiają do tematu, który czyta planista; jasny temat = brak pytań. Benchmarki go pomijają.',
  },
  plan_outline: {
    label: 'plan_outline',
    note: 'Etap 1 planu: moduły z celem, zależnościami i obiecanymi nazwami, punkt wejścia, wykresy, metryki i rozdziały. Pisze go jeden agent, a poprawia na uwagach kodu i krytyka. Ten sam agent w trybie rewizji (pole revision) po nieudanej kolejce zwraca zarys i status każdego modułu: keep, change, new, remove.',
  },
  outline_critic_guard: {
    label: 'outline_critic_guard',
    note: 'Krytyk zarysu. Ocenia moduły, zależności, obiecane nazwy, eksperyment, metryki i rozdziały, zanim powstanie jakikolwiek interfejs; nie powtarza kontroli kodu. Blokuje w najwyżej dwóch rundach.',
  },
  plan_module: {
    label: 'plan_module',
    note: 'Etap 2 planu: deklaruje interfejs jednego modułu naraz (nazwy, sygnatury, docstringi), zależności najpierw. Zwraca szkic JSON bez miejsca na ciało funkcji; interfejs składa z niego harness. Pierwszą odpowiedź pisze mały model, każdą poprawkę duży. Widzi zaakceptowane interfejsy, na których się opiera, i może poprosić zależność o brakujące elementy.',
  },
  module_critic_guard: {
    label: 'module_critic_guard',
    note: 'Krytyk interfejsu jednego modułu: sprawdza go po tym, jak przeszły kontrole kodu. Jedna runda blokująca.',
  },
  plan_critic_guard: {
    label: 'plan_critic_guard',
    note: 'Etap 4 planu: krytyk główny ocenia cały plan (zarys, interfejsy, zadania) po złożeniu. Do dwóch rund może odesłać część planu.',
  },
  seed_coder: {
    label: 'seed_coder',
    note: 'Buduje i naprawia moduły kodu. Dostaje zadanie i wycinek hipergrafu swojego pliku (interfejs, zależności, testy), a nie całą wiedzę o projekcie.',
  },
  seed_tester: {
    label: 'seed_tester',
    note: 'Pisze testy modułów. Test musi pasować do zamrożonego interfejsu; na stubach może padać tylko NotImplementedError.',
  },
  seed_writer: {
    label: 'seed_writer',
    note: 'Pisze rozdziały pracy (thesis.md). Liczby i symbole z kodu cytuje wskaźnikami \\ref_csv, \\ref_ast i \\ref_fig, które kompilator rozwiązuje na prawdziwe wartości.',
  },
  background_researcher: {
    label: 'background_researcher',
    note: 'Planowanie, etap 0: czyta karty prac znalezionych na arXiv i mówi, jaki jest stan wiedzy: co każda praca robi, na czym ją oceniono, co raportuje (numery twierdzeń, nie liczby) i czego nie rozwiązuje. Odsiewa prace spoza tematu (znikają z bibliografii) i może raz poprosić o dwa dodatkowe wyszukiwania. Potem czyta każdą wybraną pracę w całości (HTML albo PDF z arXiv): metoda, ustalenia i słabe punkty, każde z cytatem, który kod odnajduje w tekście. Kod sprawdza każdy klucz i numer twierdzenia; nieprzeczytanej pracy nie wolno cytować.',
  },
  discoverer_researcher: {
    label: 'discoverer_researcher',
    note: 'Planowanie, etap 0: na podstawie stanu wiedzy proponuje 2–3 kierunki pracy: lukę, pracę bazową (jej metoda to baseline), propozycję, hipotezę i metrykę. Kierunek musi się zmieścić w zainstalowanych pakietach i limicie czasu eksperymentu. Autor wybiera kierunek; bez autora obowiązuje pierwszy.',
  },
  task_planner: {
    label: 'task_planner',
    note: 'Przeplanowanie nieudanych wierzchołków: pierwsza reakcja na koniec kolejki z porażkami, a potem znów, gdy rundy przeprojektowania są wyczerpane albo ich wytyczne nie przeszły. Dostaje akta napraw (co próbowano i jaki był błąd) i zmienia zadania albo interfejsy tylko nieudanych fragmentów; zweryfikowanych nie rusza.',
  },
  plan_change_guard: {
    label: 'plan_change_guard',
    note: 'Sędzia zmiany interfejsu (duży model). Gdy ten sam błąd powtarza się jako naruszenie interfejsu, decyduje: AMEND (interfejs jest zły i się zmienia) albo zostaje, razem z uzasadnieniem dla autora.',
  },
  evolution_architect: {
    label: 'evolution_architect',
    note: 'Samoewolucja (warstwa 4, duży model). Widzi wzorzec porażek jednego agenta w kilku zadaniach i proponuje regułę do jego promptu, albo zgłasza błąd harnessu, gdy reguła nic nie da.',
  },
  prompt_consolidator: {
    label: 'prompt_consolidator',
    note: 'Gdy agent zbierze w sekcji LEARNED RULES cztery reguły, mechanizm zmiany promptu (agent_mutator) wzywa konsolidatora, który redaguje prompt całościowo, żeby nie rósł i nie sprzeczał sam sobie.',
  },
  implementation_auditor: {
    label: 'implementation_auditor',
    note: 'Audyt implementacji (mały model, jedno wywołanie na plik, wynik zapamiętany po odcisku pliku): czyta kod jednego modułu i opisuje słowami, co każda funkcja bierze, zwraca i jak liczy, czy plik zgadza się z interfejsem z planu i co jest podejrzane. Jedyne miejsce, w którym czyta się ciała funkcji; projektant dostaje same opisy. Fakty (deklaracje, wywołania, wyjątki, kto kogo używa, testy, błędy) liczy kod z drzewa AST, więc nie da się ich zmyślić.',
  },
  code_auditor: {
    label: 'code_auditor',
    note: 'Audyt modułu po zaliczonych testach (duży model): szuka tego, czego testy nie widzą — test dopasowany do kodu, wynik wpisany na sztywno, połknięty wyjątek, dane testowe w uczeniu, metryka liczona inaczej, niż mówi nazwa, inna metoda niż w planie. Uwaga blokuje tylko, gdy ma znany typ i wskazuje funkcję, która istnieje w pliku; jeden wierzchołek blokuje raz, potem uwagi są ostrzeżeniami. Ten sam kod nie jest czytany drugi raz.',
  },
  redteam_critic_guard: {
    label: 'redteam_critic_guard',
    note: 'W każdej rundzie recenzji, obok recenzenta: czerwony zespół sprawdza zgodność kodu, wyników i tekstu (czy praca twierdzi to, co pokazują wyniki, i czy kod liczy to, co opisuje praca). Dostaje status hipotezy policzony przez kod i to, co recenzent już rozstrzygnął, więc tego nie otwiera. Jego uwagi idą tymi samymi drogami co uwagi recenzenta.',
  },
  author_feedback_triage: {
    label: 'author_feedback_triage',
    note: 'Po pauzie autora: umieszcza każdą jego uwagę w pracy — podrozdział do poprawy (pisarz), brak literatury albo metoda i kod (przeprojektowanie modułu). Nie ocenia, czy autor ma rację; niczego nie pomija. Poprawki wpisane przez autora w LaTeX-u idą do pisarza bez tego agenta.',
  },
  author_request_critic: {
    label: 'author_request_critic',
    note: 'Tylko po poprawce tekstu, o którą prosił autor, gdy przeszła pozostałe sprawdzenia: ocenia, czy tekst robi teraz to, o co autor prosił. Nie ocenia, czy prośba jest słuszna. Gdy czegoś brakuje, mówi czego, i zadanie wraca do pisarza.',
  },
  thesis_reviewer: {
    label: 'thesis_reviewer',
    note: 'Recenzja całej pracy po zbudowanym PDF: czyta pracę z wartościami wskaźników, jak promotor. Uwagi bez limitu: rozdział do poprawy (pisarz), brak literatury, nowy eksperyment albo zmiana metody (przeplanowanie modułu).',
  },
}
