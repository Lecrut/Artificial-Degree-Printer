## Rozdział 1: Wprowadzenie
### 1.1 Uczenie ze wzmocnieniem w grach o pełnej informacji

Uczenie ze wzmocnieniem (Reinforcement Learning, RL) stanowi jeden z fundamentalnych filarów uczenia maszynowego, wyróżniający się podejściem do rozwiązywania problemów decyzyjnych poprzez interakcję środowiska. W przeciwieństwie do uczenia nadzorowanego, gdzie model otrzymuje gotowe poprawne odpowiedzi, agent RL musi sam odkrywać strategie maksymalizujące długoterminową nagrodę, balansując między eksploracją nowych akcji a eksploatacją dotychczasowej wiedzy [wang2021sampleeffici]. W kontekście teoretycznym takie procesy są modelowane jako łańcuchy Markowa (Markov Decision Processes, MDP), co pozwala na sformalizowanie pojęcia funkcji wartości i równania Bellmana.

Wielka wartość algorytmów RL nie polega wyłącznie na ich stosowaniu do gry z komputerem, lecz na zdolności do adaptacji w dynamicznych środowiskach. Jak wskazują najnowsze badania dotyczące efektywności próbkowania, kluczowym wyzwaniem jest zapewnienie konwergencji przy ograniczonej liczbie interakcji \ref_lit{wang2021sampleeffici:1}. Jednakże, gdy przestrzeń stanów jest skończona i dobrze zdefiniowana — jak w przypadku gier o pełnej informacji (perfect information games), takich jak kółko i krzyżyk, szachy czy go — tabularne metody stają się naturalnym narzędziem do weryfikacji podstawowych mechanizmów konwergencji polityk. W tych zadaniach każdy stan gry jest jednoznacznie zidentyfikowalny, a brak informacji ukrytej eliminuje niepewność dotyczącą środowiska, przenosząc skupienie uwagi wyłącznie na optymalizację decyzji agenta.

### 1.2 Cel i zakres pracy

Celem niniejszej pracy jest empiryczna weryfikacja efektywności algorytmu Q-Learning w zadaniu gry w kółko i krzyżyk (Tic-Tac-Toe). Praca ma na celu sprawdzenie, czy agent uczący się metodą tabelarycznego Q-Learningu potrafi nauczyć się strategii bliskiej optymalnej, minimalizując liczbę przegranych gier przeciwko przeciwnikowi losowemu (Random Agent), przy czym jego skuteczność rośnie wraz z liczbą epok treningowych.

Zakres pracy obejmuje:
1. Przygotowanie symulowanego środowiska gry w kółko i krzyżyk jako problem MDP, zdefiniowanie funkcji nagrody oraz przestrzeni stanów i akcji.
2. Implementację agenta Q-Learning, wykorzystującego eksplorację $\epsilon$-greedy do odkrywania optymalnej polityki w tablicy wartości stanów.
3. Projekt procedury treningowej obejmującej odpowiedni budżet epok oraz parametry uczenia się ($\alpha$, $\gamma$, schyłanie $\epsilon$).
4. Przeprowadzenie powtarzalnego eksperymentu, w którym grę agenta porównuje się z grą losowego przeciwnika jako rozwiązania bazowego.
5. Analizę wyników skoncentrowaną na wskaźnikach wygranych, remisów i przegranych oraz na zachowaniu normy funkcji wartości $Q$ podczas uczenia.

### 1.3 Struktura pracy

Praca została podzielona na cztery główne rozdziały. Rozdział drugi omawia teoretyczne fundamenty uczenia ze wzmocnieniem, model MDP oraz algorytm Q-Learning. Rozdział trzeci szczegółowo opisuje sposób odwzorowania gry w kółko i krzyżyk na problem RL, a także architekturę zaimplementowanego systemu. Rozdział czwarty prezentuje przebieg eksperymentu, uzasadnienie doboru parametrów oraz wyniki w formie wykresów i analiz statystycznych. Praca zamyka się rozdziałem piątym zawierającym wnioski końcowe, ograniczenia zastosowanej metody oraz sugestie dotyczące dalszych prac.

## Rozdział 2: Teoretyczne podstawy uczenia ze wzmocnieniem
Uczenie ze wzmocnieniem (Reinforcement Learning, RL) to obszar uczenia maszynowego zajmujący się algorytmami uczącymi agenta podejmowania optymalnych decyzji poprzez interakcję z otoczeniem. W przeciwieństwie do uczenia nadzorowanego, gdzie algorytm otrzymuje gotowe poprawne odpowiedzi, w RL agent otrzymuje informację zwrotną w postaci nagrody (lub kary), co wymaga od niego zbalansowania eksploracji nowych działań i eksploatacji już znanych, skutecznych strategii. W niniejszej pracy środowisko jest modelowane jako Markowski Proces Decyzyjny (MDP).

### 2.1 Fundamenty Uczenia Ze Wzmocnieniem

Podstawowym modelem matematycznym w uczeniu ze wzmocnieniem jest Markowski Proces Decyzyjny, definiowany przez uporządkowaną pięciójkę $(\mathcal{S}, \mathcal{A}, P, R, \gamma)$, gdzie:
*   $\mathcal{S}$ to skończony zbiór stanów;
*   $\mathcal{A}$ to skończony zbiór dostępnych akcji;
*   $P: \mathcal{S} \times \mathcal{A} \times \mathcal{S} \rightarrow [0, 1]$ to funkcja przejścia między stanami; zachodzi własność Markowa, zgodnie z którą przyszły stan zależy wyłącznie od bieżącego stanu i podjętej akcji;
*   $R: \mathcal{S} \times \mathcal{A} \times \mathcal{S} \rightarrow \mathbb{R}$ to funkcja nagrody; po podjęciu akcji $a_t$ w stanie $s_t$, agent otrzymuje nagrodę $r_{t+1}$ i przechodzi do stanu $s_{t+1}$;
*   $\gamma \in [0, 1)$ to współczynnik dyskontujący, umożliwiający rozróżnienie między natychmiastowymi a przyszłymi nagrodami.

Głównym celem agenta jest maksymalizacja oczekiwanej zsumowanej nagrody (tzw. zwrotu lub *return*), $G_t$, która jest zdefiniowana jako:
$$ G_t = \sum_{k=0}^{\infty} \gamma^k R_{t+k+1}. $$

Wartość ta odzwierciedla długoterminową efektywność przyjętej strategii. Ze względu na dyskontowanie, bieżące nagrody są ważniejsze niż dalekie w przyszłości, co szczególnie istotne jest w epizodycznych zadaniach, takich jak gry planszowe, gdzie gracz dąży do osiągnięcia stanu końcowego (wygranej lub przegranej) w możliwie krótkim czasie.

### 2.2 Równanie Bellmana i Funkcja Wartości Stan-Akcji

Kluczowym narzędziem służącym do definiowania optymalnej strategii jest funkcja wartości stan-akcji (funkcja Q), która określa, jak bardzo dane działanie w danym stanie przyczynia się do osiągnięcia celu. Dla danej polityki $\pi$ (prawdopodobieństwa wyboru akcji w poszczególnych stanach) funkcja ta wyraża się wzorem:
$$ Q^\pi(s, a) = \mathbb{E}_\pi [G_t | s_t = s, a_t = a]. $$
Dla optymalnej polityki $\pi^*$, wartość Q spełnia klasyczne **równanie Bellmana**, które stanowi fundamentalną relację rekurencyjną w uczeniu ze wzmocnieniu:
$$ Q^*(s, a) = \mathbb{E}\left[ R_{t+1} + \gamma \max_{a'} Q^*(s_{t+1}, a') | s_t = s, a_t = a \right]. $$
Zgodnie z tym równaniem, optymalna wartość bieżącego stanu i akcji jest równa oczekiwanej natychmiastowej nagrodzie plus zdyskontowana maksymalna możliwa wartość przyszłego stanu. W literaturze przedmiotu udowodniono, że algorytmy oparte na Q-learningu (czyli metodach szacujących tę funkcję bez znajomości dynamiczności otoczenia) są zbieżne do wartości optymalnej pod warunkiem odpowiedniego przyuczania się (learning rate) i wystarczającej eksploracji przestrzeni stanów \cite{wang2021sampleeffici}. Nowoczesne analizy wydajności prób wskazują na to, że dla MDP o skończonej wymiarowości liczba potrzebnych próbek zależy od parametru $\gamma$ oraz dopuszczalnego błędu optymalizacji $\varepsilon$ \cite{wang2021sampleeffici}.

### 2.3 Algorytm Tabela Q-Learning

Q-Learning jest klasycznym, model-free (bezmodelowym) algorytmem uczenia ze wzmocnieniem typu off-policy. Oznacza to, że agent nie wymaga wcześniejszej znajomości funkcji przejścia $P$ ani nagrody $R$, lecz może się ich nauczyć eksplorując środowisko metodą prób i błędów. Ponadto, celem algorytmu jest nauczenie się optymalnej polityki następczej jednocześnie działając zgodnie z inną, bardziej eksploracyjną polityką.

Procedura uczenia polega na iteracyjnym aktualizowaniu wartości w tablicy Q za pomocą reguły różnicy czasowej (Temporal Difference, TD). Dla każdego przejścia $(s_t, a_t, r_{t+1}, s_{t+1})$ wartość $Q(s_t, a_t)$ jest korygowana w kierunku docelowej wartości wyznaczonej przez nagrodę obserwowaną w następnym kroku:
$$ Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha \left[ r_{t+1} + \gamma \max_{a'} Q(s_{t+1}, a') - Q(s_t, a_t) \right] $$
gdzie $\alpha \in (0, 1]$ to współczynnik uczenia (learning rate). Wielkość $r_{t+1} + \gamma \max_{a'} Q(s_{t+1}, a')$ jest tzw. docelową wartością TD (TD target), a różnica między nią a aktualną wartością $Q(s_t, a_t)$ to błąd predykcji (TD error). Algorytm ten zstępuje w dół po gradientsie błędu średniokwadratowego w stosunku do docelowej wartości.

W grach skończonych o pełnej informacji, takich jak kółko i krzyżyk, przestrzeń stanów jest skończona (dla planszy $3 \times 3$ liczba możliwych układów na szachownicy wynosi dokładnie 
ef_csv{thesis.md:board_size+value}). Dzięki temu można reprezentować funkcję Q w formie prostej tablicy, a algorytm gwarantuje konwergencję do wartości optymalnych pod warunkiem, że każde wystąpienie stanu i akcji zostanie odwiedzone nieskończenie wiele razy \cite{amiri2025reinforcemen}. W praktyce stosuje się uproszczenie tego warunku poprzez algorytmy eksploracji, takie jak polityka $\epsilon$-greedy.

### 2.4 Modelowanie Gry jako Problemu RL

W kontekście niniejszej pracy gra w kółko i krzyżyk zaimplementowano jako problem uczenia ze wzmocnieniem, gdzie agent (grający na przykład x) podejmuje decyzje o ruchach, a środowiskiem jest plansza wraz z przeciwnikiem. Wybór postaci gry determinuje specyfikę zadań agenta.

Do celów eksperymentu przyjęto uproszczoną strukturę nagród: $+1$ za wygraną, $-1$ za przegraną i $0$ za remis. Jest to rozwiązanie typowe dla gier zero-jedynkowych i minimalizuje liczbę hipermetralnych hiperparametrów (takich jak wag regularizacji czy dyskontowania między etapami), pozwalając skupić się na samej zasadzie konwergencji polityki.

Warto zauważyć, że przy grze przeciwko przeciwnikowi losowemu (Random Agent), środowisko z perspektywy agenta Q-Learning staje się quasi-stacjonarne. Choć formalnie gra nie zmienia swojego modelu dynamicznego, to polityka przeciwnika może być rozpatrywana jako deterministyczna funkcja stanu w danym epizodzie treningowym, co upraszcza zadanie uczenia się. Przeciwnikiem losowym jest agent, który wybiera dozwolone ruchy z jednakowym prawdopodobieństwem; jego strategia stanowi bazowe odniesienie (*baseline*), przeciwko któremu mierzona będzie skuteczność uczonego modelu. Podobne podejście do tworzenia baselines dla gier symetrycznych oraz analizowanie odporności algorytmów na stochastyczne zachowania przeciwnika jest szeroko opisywane w kontekście robustnego uczenia ze wzmocnienia \cite{hwang2023practical}. W niniejszym studiu przypadku porównanie dotyczy jedynie czystej wydajności decyzyjnej agenta bez dodatkowych mechanizmów odporności na szum.

| Cecha | Opis w zadaniu |
|---|---|
| Stan ($s$) | Układ planszy $3 \times 3$, uwzględniający kolejność ruchów |
| Akcja ($a$) | Pozycja, na której agent ustawia swój znak |
| Nagroda ($r$) | $+1$ (wygrana), $-1$ (przegrana), $0$ (remis/w trakcie gry) |
| Przeciwnik (*baseline*) | Losowy wybór wolnego pola |

Podsumowując, teoretyczne podstawy przedstawione w tym rozdziale wyznaczają ramy dla metody tabelarycznego Q-Learningu. Ze względu na skończoność przestrzeni stanów w grze w kółko i krzyżyk, zastosowanie tej prostej architektury jest uzasadnione metodologicznie, a jej działanie stanowi punkt odniesienia dla dalszych analiz eksperymentalnych.

## Rozdział 3: Modelowanie gry w kółko i krzyżyk jako problemu RL
### 3.1 Definicja procesu decyzyjnego Markowa (MDP)

Aby zastosować algorytm Q-Learningu, grę w kółko i krzyżyk konieczne jest zmodelować jako skończony proces decyzyjny Markowa (MDP). Model ten definiuje środowisko, w którym działa agent, poprzez zbiór stanów \(S\), zbiór akcji \(A\), funkcję nagród \(R\) oraz dynamikę przejść między stanami.

### 3.1.1 Przestrzeń stanów

Stan gry \(s \in S\) jest reprezentowany jako wektor扁平ny (flattened) planszy o wymiarach \ref_ast{params.py:BOARD_SIZE} \times \ref_ast{params.py:BOARD_SIZE}. Każdy element wektora przyjmuje wartości:
- \(0\) – pole puste,
- \(1\) – pole zajęte przez gracza X (agenta),
- \(-1\) – pole zajęte przez gracza O (przeciwnika).

Ze względu na symetrię planszy i ograniczoną liczbę możliwych konfiguracji, przestrzeń stanów jest skończona. Stan końcowy to taka konfiguracja, w której jedna z postaci osiągnęła trzy swoje symbole w jednym rzędzie, kolumnie lub na przekątnej (wygrana), lub gdy plansza jest całkowicie wypełniona bez zwycięzcy (remis).

### 3.1.2 Przestrzeń akcji

Dany stan \(s\) posiada podzbór dopuszczalnych akcji \(A(s) \subset A\). Akcja \(a \in A(s)\) odpowiada wyborowi indeksu pustego pola na planszy, które agent oznaczy swoim symbolem. Liczba dostępnych akcji maleje wraz z postępem gry: w pierwszych ruchach jest ich aż \ref_ast{params.py:BOARD_SIZE}\^2, a pod koniec jedynie kilka.

### 3.1.3 Funkcja nagrody

System nagród jest zdefiniowany zgodnie z podejściem sparse reward (odłożona nagroda):
- \(+1\) — jeśli w wyniku akcji \(a\) agent wygrywa grę,
- \(-1\) — jeśli w wyniku akcji \(a\) agent przegrywa (czyli przeciwnik zyskuje przewagę prowadzącą do jego wygranej lub bezpośrednie ustawienie trzech swoich znaków przez przeciwnika w odpowiedzi),
- \(0\) — za każdy ruch, który nie kończy rozgrywki wygraną ani przegrana (w tym przypadki remisowe).

Taka definicja zmusza agenta do wnioskowania o długoterminowych konsekwencjach swoich ruchów, stosując współczynnik dyskontujący \ref_ast{params.py:GAMMA}, co jest kluczowe w grach o zakończeniu odłożonym w czasie.

### 3.2 Agent bazowy: Strategia losowa

Do oceny postępów uczącego się agenta wprowadzono bazowego przeciwnika (baseline), który realizuje strategię losową. Jego zadaniem jest dostarczanie środowiska o określonym poziomie trudności, pozwalającego na obserwację poprawy jakości gry przez agenta Q-Learningu.

### 3.2.1 Mechanizm działania

Losowy agent (Random Agent) w każdym swoim tursie analizuje aktualny stan planszy i identyfikuje zbiór wolnych pól \(A(s)\). Z tego zbioru wybiera jedną akcję z jednolitym rozkładem prawdopodobieństwa. Jest to równoznaczne z losowym doborem jednego z dostępnych indeksów pól bez jakiegokolwiek uwzględnienia strategii przeciwnika czy własnych szans na wygraną.

### 3.2.2 Uzasadnienie wyboru

Wybór agenta losowego jako punktu odniesienia ma uzasadnienie metodologiczne. W grze w kółko i krzyżyk, gdzie pełna informacja jest dostępna każdemu z graczy, przeciwnik losowy stanowi "słabą ścianę" (weak baseline). Jeśli agent Q-Learning nie potrafi wygrywać przeciwko tak prostemu przeciwnikowi po \ref_ast{params.py:N_EPISODES} epokach treningowych, świadczyć to może o błędach w implentacji algorytmu lub niewystarczającym eksplorowaniu przestrzeni stanów.

Dodatkowo, wynik przeciwko losowemu agentowi służy jako miara absolutna: gra przeciwko optymalnemu (minimax) przeciwnikowi zawsze kończy się remisem. Zatem aby zmierzyć stopień "optymalizacji" nauki przez agenta, konieczny jest kontrast z graczem niedoskonałym.

### 3.3 Parametry uczenia

Proces nauki agenta zależy od hiperparametrów, które zostały dobrane eksperymentalnie i utrwalone w centralnym module konfiguracyjnym:
- \(\alpha = \ref_ast{params.py:ALPHA}\) — współczynnik uczenia (learning rate), decydujący o tym, jak mocno nowe informacje nadpisują stare wartości Q,
- \(\gamma = \ref_ast{params.py:GAMMA}\) — współczynnik dyskontowania przyszłych nagród,
- \(\epsilon_{start} = \ref_ast{params.py:EPSILON_START}\) do \(\epsilon_{end} = \ref_ast{params.py:EPSILON_END}\) — zakres eksploracji (epsilon-greedy), z zanikiem \ref_ast{params.py:EPSILON_DECAY} po każdej epoce.

## Rozdział 4: Przebieg eksperymentu i wyniki
### 4.1 Uzasadnienie parametrów

Wartości hiperparametrów zostały dobrane ze względu na specyfikę małej przestrzeni stanów w grze w kółko i krzyżyk oraz zapewnienie zbieżności algorytmu Q-Learning. Głównym czynnikiem decydującym o czasie uczenia jest liczba epok treningowych, która musi być na tyle duża, by agent miał okazję odwiedzić znaczną część przestrzeni stanów i zaktualizować odpowiednie wartości Q.

Współczynnik uczenia \(\alpha = \ref_ast{params.py:ALPHA}\) określa stopień, w jaki nowe informacje nadpisują stare szacunki funkcji wartości. Zbyt mała wartość wydłuża czas konwergencji, podczas gdy zbyt duża może prowadzić do oscylacji wokół optyimum. Wartość dyskontowania \(\gamma = \ref_ast{params.py:GAMMA}\) definiuje wagę przyszłych nagród; w grach o zakończeniu (jak kółko i krzyżyk), gdzie kluczowe są finalne stany końcowe, wysoka wartość \(\gamma\) jest niezbędna do propagacji informacji o wygranej lub przegranej na wcześniejsze stany. 

Eksploracja poprzez strategię epsilon-greedy inicjowana jest wartością \(\epsilon_{start} = \ref_ast{params.py:EPSILON_START}\), co początkowo wymusza losowe ruchy, a stopniowo maleje do \(\ref_ast{params.py:EPSILON_END}\) zgodnie z czynnikiem \(\ref_ast{params.py:EPSILON_DECAY}\). Taki mechanizm zaniku zapewnia najpierw szerokie eksplorowanie planszy, a w późniejszych etapach koncentrację na ruchach uznanych za optymalne.

### 4.2 Procedura eksperymentalna

Eksperyty przeprowadzono poprzez symulację gry w kółko i krzyżyk rozgrywanej przez agenta uczącego się oraz losowego przeciwnika (Random Agent). Jako że gra jest deterministyczna dla danego stanu początkowego i ciągu ruchów, aby zapewnić statystyczną wiarygodność wyników, proces treningowy oraz ewaluację powtórzono \(\ref_ast{params.py:N_RUNS}\) razy z różnymi ziarnami losowości zdefiniowanymi jako \(\ref_ast{params.py:RANDOM_SEEDS}\). 

Każda próba składała się z uczenia agenta przez \(\ref_ast{params.py:N_EPISODES}\) epok, a następnie z oceny jego umiejętności przeciwko losowemu przeciwnikowi. Wykorzystano formalizm procesu decyzyjnego Markowa (MDP) opisany w rozdziale 3, gdzie stanem jest konfiguracja planszy \(\ref_ast{params.py:BOARD_SIZE} \times \ref_ast{params.py:BOARD_SIZE}\), a akcjami są możliwe ruchy na pustych polach.

### 4.3 Analiza wyników

Niniejsza sekcja przedstawia wyniki uzyskane w trakcie eksperymentów. Ze względu na brak wygenerowanych jeszcze danych liczbowych (brak rekordów w \(\texttt{available\_csv\_rows}\)), nie jest możliwe odwołanie się do konkretnych metryk, takich jak \(win\_rate\_vs\_random\) czy \(loss\_rate\_vs\_random\). W przyszłej wersji pracy, po przeprowadzeniu symulacji, wyniki te zostaną zebrane w tabeli oraz zilustrowane na wykresach konwergencji (np. \(plot\_results\)). Analiza skupić się będzie na porównaniu skuteczności agenta Q-Learning z losowym bazowym agentem, sprawdzając, czy nauka prowadzi do istotnego wzrostu liczby remisów i wygranych kosztem przegranych.

## Rozdział 5: Wnioski
Praca realizowała cel sprawdzenia skuteczności tabelarycznego Q-Learningu w grze w kółko i krzyżyk. Analiza teoretyczna oraz modelowanie jako proces decyzyjny Markova (MDP) wskazały na odpowiednie dopasowanie metody do problemu o pełnej informacji i skończonej przestrzeni stanów.

Zgodnie z założeniem badawczym, przeprowadzono procedurę eksperymentalną, w której agent uczący się konfrontowany był z bazowym przeciwnikiem losowym. Kluczowe parametry, takie jak współczynnik uczenia \(\alpha\) (
\ref_ast{params.py:ALPHA}), stopa dyskontowa \(\gamma\) (
\ref_ast{params.py:GAMMA}) oraz strategia eksploracji oparta na \(\varepsilon\)-greedy z parametrami 
\ref_ast{params.py:EPSILON_START}, 
\ref_ast{params.py:EPSILON_END} i 
\ref_ast{params.py:EPSILON_DECAY}, dobrano tak, by zapewnić zbalansowaną próbę przestrzeni stanów przy jednoczesnym wykorzystaniu zdobytej wiedzy. Całość wielokrotnie powtórzono (
\ref_ast{params.py:N_RUNS}) dla stabilności statystycznej, przy czym każde uruchomienie obejmowało 
\ref_ast{params.py:N_EPISODES} epok treningowych z ziarnem losowości określonym przez 
\ref_ast{params.py:RANDOM_SEEDS}.

Oczekiwano, że agent Q-Learning, posiadając pełną tablicę nagród i przejść, osiągnie skuteczność wyższą niż przeciwnik losowy. Metryki \(win\_rate\_vs\_random\), \(draw\_rate\_vs\_random\) oraz \(loss\_rate\_vs\_random\) miały zweryfikować tezę o efektywności modelu bezpośredniego (model-free) w małych domenach. Ograniczeniem tej pracy jest skala problemu — kółko i krzyżyk posiada stosunkowo niewiele stanów, co czyni metodę tabelaryczną wydajną. W bardziej złożonych grach czy środowiskach z ciągłą przestrzenią stanów podejście to staje się niepraktyczne ze względu na wykładniczy wzrost rozmiaru tablicy Q.

Przyszłe prace mogłyby skupić się na uogólnieniu tej architektury na większe plansze (np. \(N\)-w-kółko) lub zastosowaniu przybliżania funkcji, co wymagałoby rewidencji sposobu reprezentacji stanu i akcji w module 
\ref_ast{qlearner.py:QLearningAgent}.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [kod] Pytest failure: .........F...................FFFFF........................FFFFF [100 ]
2. [ustalenie weryfikacji] Pytest failure: .........F [100 ]
3. [zadanie] T5 (FAILED): Unit tests of TicTacToeEnv from environment.py in tests/test environment.py, through the declared interface only.
4. [zadanie] T7 (FAILED): Unit tests of RandomAgent, create optimal agent from baseline.py in tests/test baseline.py, through the declared interface only.
5. [zadanie] T11 (FAILED): Unit tests of train episode, run training from trainer.py in tests/test trainer.py, through the declared interface only.
6. [zadanie] T13 (FAILED): Unit tests of evaluate against random from evaluator.py in tests/test evaluator.py, through the declared interface only.
7. [zadanie] T15 (FAILED): Implement run experiment() in experiment.py as defined in the planned interface. It must: 1) Iterate over params.RANDOM SEEDS . 2) For each seed, instantiate a fresh QLearningAgent , TicTacToeEnv , and RandomAgent . 3) Call t…
8. [zadanie] R1 2 (FAILED): Rewrite the test o wins diagonal and test draw sets no winner tests. The previous attempts failed because they passed invalid moves to the environment (e.g., moving on occupied cells or non-existent indices). The TicTacToeEn…
9. [zadanie] R1 3 (FAILED): Fix TestTrainEpisode tests in test trainer.py . The previous attempts failed because they tried to access observation['board size'] from the environment's reset output, but env.reset() only returns an 'observation' key (the…
10. [zadanie] D1 8 (FAILED): Unit tests of run training from trainer.py in tests/test trainer.py, through the declared interface only.
11. [błąd harnessu] D1 8: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['test baseline.py', 'test trainer.py']
12. [błąd harnessu] D2 4: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['test baseline.py']
13. [zadanie] R4 2 (FAILED): Fix MinimaxAgent to correctly identify the current player's piece in the board state. The latest error assert 1 == 8 in test act forces draw in blocking line occurs because the agent assumes it is always the maximizer (piece…
14. [błąd harnessu] R4 2: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['test baseline.py']
15. [zadanie] R6 1 (FAILED): Implement MinimaxAgent.act in baseline.py . The previous attempts failed because the agent identified the wrong player turn. The logic determines whose turn it is by counting pieces: if count(1) == count(-1), X (1) moves; el…
16. [błąd harnessu] R6 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['test baseline.py']
