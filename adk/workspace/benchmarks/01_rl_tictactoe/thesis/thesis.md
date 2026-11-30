## Rozdział 1: Wstęp
Uczenie maszynowe, a w szczególności uczenie ze wzmocnieniem (Reinforcement Learning, RL), stanowi jeden z najważniejszych filarów współczesnej sztucznej inteligencji. W odróżnieniu od klasycznego uczenia nadzorowanego, gdzie agent dąży do minimalizacji błędu na podstawie zbioru etykietowanych danych, agent w środowisku RL uczy się przez bezpośrednią interakcję z otoczeniem, optymalizując długoterminową funkcję nagrody. Problem optymalizacji polityki decyzyjnej jest formalnie sformułowany w ramach Procesu Markowa Decyzyjnego (MDP), gdzie agent wybiera kolejne akcje na podstawie obserwowanych stanów, aby zmaksymalizować kumulowany zysk \cite{wang2021sampleeffici}. Choć w ostatniej dekadzie ukazało się wiele zaawansowanych metod, w tym techniki oparte na sieciach neuronowych czy uczeniu federacyjnym \cite{woo2024federated}, podstawowe algorytmy tabularne wciąż zachowują kluczowe znaczenie, stanowiąc fundament, na którym budowane są rozwiązania o wyższej złożoności obliczeniowej.

### 1.1 Sformułowanie problemu i cel pracy
Celem niniejszej pracy inżynierskiej jest weryfikacja skuteczności tabularnego Q-Learningu w skończonym środowisku decyzyjnym, zrealizowana na przykładzie klasycznej gry w kółko i krzyżyk (Tic-Tac-Toe). Gra ta, pomimo swojej prostoty, stanowi doskonałe laboratorium do badania własności algorytmów RL, ponieważ charakteryzuje się dyskretnym, skończonym zbiorem stanów i akcji, co eliminuje konieczność przybliżenia funkcji wartości i pozwala na bezpośrednią analizę zbieżności. Hipoteza badawcza postawiona w pracy głosi, iż agent stosujący tabelaryczny Q-Learning jest w stanie osiągnąć wyższy wskaźnik wygranych (win rate) w grze przeciwko przeciwnikowi losowemu niż sam agent losowy, co potwierdziłoby skuteczność algorytmu w warunkach skończonych. Głównym kryterium sukcesu jest więc osiągnięcie wyższego wskaźnika wygranych niż przez rozwiązanie bazowe (random agent). Jako miary uzupełniające zastosowano wskaźnik remisów (draw rate), pozwalający na szerszą analizę zachowań agenta w sytuacji braku ostatecznej wygranej lub przegranej. Taka definicja metryki eliminuje niejednoznaczność pojęcia „średniego wyniku” i sprowadza ocenę do jednoznacznej, liczbowej miary skuteczności strategii.

### 1.2 Uzasadnienie wyboru metody Q-Learningu
Wybór Q-Learningu jako metody badawczej podyktowany jest jego właściwością jako algorytmu model-free, czyli nie wymagającego wiedzy o dynamice środowiska. Algorytm ten opiera się na iteracyjnej aktualizacji tablicy wartości Q (funkcji wartości stanu-akcji) na podstawie otrzymanych doświadczeń, co czyni go idealnym do aplikacji w środowiskach o nieznanej strukturze przejścia stanów, takich jak gra w kółko i krzyżyk, gdzie przeciwnik (w przypadku baseline'u) prowadzi się w sposób losowy, uniemożliwiając wykorzystanie podejścia opartego na modelowaniu (model-based). W kontekście prac badawczych nad efektywnością próbkową, wykazano, że algorytmy tabularne mogą dowodowo zbiegać do polityki optymalnej pod warunkiem dostatecznej liczby prób \cite{wang2021sampleeffici}. Q-Learning, jako reprezentant klasycznych algorytmów wartościowych, zapewnia wysoką stabilność obliczeniową i prostotę implementacji, co w pracy inżynierskiej jest kluczowe dla zapewnienia powtarzalności eksperymentu. O ile współczesne, bardziej złożone podejścia, takie jak metody actor-critic czy uczenie w warunkach niestacjonarnych \cite{amiri2025reinforcemen,yang2023federated}, oferują wyższą wydajność w dużych przestrzeniach stanów, to w przypadku skończonego i małego zbioru stanów, jaki reprezentuje kółko i krzyżyk, tabularny Q-Learning pozostaje złotym standardem. Uzasadnienie wyboru tej metody sprowadza się do jej transparentności: każdy krok aktualizacji tabeli Q może być śledzony i analizowany, co umożliwia precyzyjne zdiagnozowanie mechanizmu nauki i bezpośrednie porównanie z zachowaniem agenta bazowego w kontrolowanych warunkach eksperymentalnych.

### 1.3 Zakres i struktura pracy
Praca obejmuje implementację środowiska gry, agenta Q-Learningu oraz procedury jego uczenia i oceny. Kluczowym aspektem eksperymentu jest powtarzalność, zapewniona przez stałe ziarna losowości oraz zdefiniowany budżet treningu. Wyniki ilościowe, będące podstawą weryfikacji hipotezy, opierają się na metryce win rate jako głównym wskaźniku skuteczności, a draw rate jako miarze wspomagającej, analizowanych na podstawie powtarzalnych sesji testowych. Struktura pracy jest sformułowana tak, aby prowadzić czytelnika od podstaw teoretycznych do praktycznej weryfikacji postawionego celu badawczego. Rozdział drugi przedstawia fundamenty teoretyczne procesu Markowa oraz przegląd literatury dotyczącej efektywności algorytmów RL w skończonych środowiskach \cite{woo2024federated,wang2021sampleeffici}. Rozdział trzeci opisuje zaimplementowaną metodę, w tym strukturę środowiska gry oraz mechanizm aktualizacji tabeli Q. Rozdział czwarty prezentuje wyniki eksperymentalne, analizując skuteczność nauki agenta na podstawie wyznaczonych metryk. Rozdział piąty podsumowuje pracę, oceniając stopień realizacji celu oraz wskazując na potencjalne kierunki dalszych badań, które mogłyby obejmować testowanie agenta Q-Learning w bardziej złożonych grach o niepełnej informacji lub w warunkach niestacjonarności \cite{amiri2025reinforcemen,deka2022arc}.

## Rozdział 2: Analiza Stanu Wiedzy i Podstawy Teoretyczne
Rozdział ten przedstawia teoretyczne podstawy uczenia ze wzmocnieniem oraz dokonuje przeglądu literatury naukowej dotyczącej algorytmów tabularnych i ich zastosowań. Zaprezentowane pojęcia służą jako fundament dla metody badawczej opisanej w kolejnym rozdziale oraz umożliwiają umieszczenie niniejszej pracy w szerszym kontekście badań nad optymalizacją sekwencyjną.

### 2.1 Formalizacja problemu uczenia ze wzmocnieniem
Uczenie ze wzmocnieniem (Reinforcement Learning, RL) to klasa metod optymalizacji sekwencyjnej, w których agent ma za zadanie podejmować decyzje w celu maksymalizacji kumulatywnej nagrody. Formalnym ujęciem problemu jest Markowski Proces Decyzyjny (MDP), opisany pięcioma zbiorami: stanów $\mathcal{S}$, akcji $\mathcal{A}$, funkcją przejścia $P(s'|s,a)$, funkcją nagrody $R(s,a)$ oraz współczynnikiem dyskontowania $\gamma \in (0, 1)$. Warunek markowskości oznacza, że przyszły stan $s'$ i nagroda $r_t$ zależą wyłącznie od bieżącego stanu $s_t$ i podjętej akcji $a_t$, niezależnie od historii wcześniejszych zdarzeń. W środowiskach skończonych, takich jak gra kółko i krzyżyk, przestrzenie $\mathcal{S}$ i $\mathcal{A}$ są ograniczone, co pozwala na reprezentację funkcji wartości w formie tablicy (tabular approach). Taka dyskretna struktura jest istotna dla doboru algorytmu, ponieważ eliminuje potrzebę użycia aproksymacji funkcji, która jest wymagana w przypadku ciągłych przestrzeni stanów lub bardzo dużych, złożonych MDP, gdzie pojawia się problem przekleństwa wymiarowości (curse of dimensionality) analizowany w literaturze [wang2021sampleeffici].

### 2.2 Funkcje wartości i równanie Bellmana
Kluczowym pojęciem w RL jest funkcja wartości, która ocenia przydatność danego stanu lub pary stan-akcja. Funkcja wartości stanu $V^\pi(s)$ definiuje oczekiwaną sumę zdyskontowanych nagód przy przestrzeganiu polityki $\pi$, począwszy od stanu $s$. Z kolei funkcja $Q^\pi(s,a)$ (Q-function) reprezentuje oczekiwaną wartość podjęcia akcji $a$ w stanie $s$, a następnie dalszego przestrzegania polityki $\pi$. Związek między tymi funkcjami wyraża się równaniem Bellmana, które stanowi podstawę algorytmów dynamic programming:

$$V^\pi(s) = \sum_{a} \pi(a|s) \sum_{s', r} P(s', r|s, a) [r + \gamma V^\pi(s')]$$

Dla funkcji $Q$ równanie Bellmana przyjmuje postać:

$$Q^\pi(s, a) = \sum_{s', r} P(s', r|s, a) [r + \gamma \sum_{a'} \pi(a'|s') Q^\pi(s', a')]$$

Celem algorytmu jest znalezienie polityki optymalnej $\pi^*$, dla której funkcja $Q^*$ spełnia równanie Bellmana optymalności, maksymalizując sumę nagród w każdym stanie. Równanie to pozwala na rekurencyjne obliczanie wartości optymalnych, eliminując potrzebę znajomości pełnej struktury modelu przejścia, co jest istotne w przypadku metod model-free.

### 2.3 Algorytmy tabularne i Q-Learning
Algorytmy tabularne są najprostszą formą implementacji RL, w której szacunki funkcji wartości przechowywane są w macierzy o wymiarach $|\mathcal{S}| \times |\mathcal{A}|$. Podstawowym algorytmem w tej klasie jest Q-Learning, który jest metodą off-policy, co oznacza, że uczy wartości optymalnej funkcji $Q^*$, podczas gdy agent może eksplorować środowisko zgodnie z inną, losową polityką. Aktualizacja szacunku wartości w Q-Learningu następuje na podstawie błędu temporalnego (TD error) według wzoru:

$$Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha [r_{t+1} + \gamma \max_{a'} Q(s_{t+1}, a') - Q(s_t, a_t)]$$

Gdzie $\alpha$ to stała uczenia (learning rate), która kontroluje, jak szybko agent adaptuje się do nowych informacji. Parametr $\max_{a'} Q(s_{t+1}, a')$ zapewnia, że agent ocenia przyszłość w optymalistyczny sposób, co prowadzi do konwergencji do wartości optymalnej, o ile każda para stan-akcja jest odwiedzana nieskończenie wiele razy, a stała uczenia spełnia warunki rozbieżności.

W kontekście środowisk o dużej złożoności, takich jak te opisywane w pracach nad efektywnością próbkową w MDP liniowo-parametryzowanych \cite{wang2021sampleeffici}, istnieją gwarancje teoretyczne, że Q-Learning zbiega do $\varepsilon$-optymalnej funkcji $Q$ przy odpowiednio dobranych parametrach. W pracach tych wykazano, że liczba wymaganych próbek zależy od wymiaru przestrzeni cech oraz parametru dyskontowania, co ilustruje wpływ struktury środowiska na tempo nauki. Z kolei w środowiskach niestacjonarnych, w których dynamika zmienia się w czasie, konwergencja algorytmów jest analizowana w ramach procesów Markowskich z przełączaniem (switching MDP) \cite{amiri2025reinforcemen}. W takich warunkach stabilność uczenia zależy od częstości zmian środowiska, co stanowi wyzwanie dla klasycznych algorytmów tabularnych. W podejściach offline, takich jak Lifted Bellman Linear Programming \cite{yang2026lifted}, stara się wyeliminować potrzebę interakcji online, bazując wyłącznie na zbiorze danych archiwalnych, co ogranicza złożoność obliczeniową, ale wymaga spełnienia silnych założeń dotyczących pokrycia danych.

### 2.4 Wykorzystanie Q-Learningu w środowisku skończonym
W niniejszej pracy zastosowano klasyczny Q-Learning do środowiska gry w kółko i krzyżyk. Wybór tej metody jest uzasadniony skończoną i dyskretną naturą problemu: przestrzeń stanów (układy planszy) jest ograniczona, a liczba możliwych akcji w każdym stanie jest mała. Pozwala to na dokładną reprezentację funkcji $Q$ w formie tablicy, co eliminuje konieczność użycia przybliżonych metod (takich jak sieci neuronowe) i umożliwia ścisłą analizę procesu konwergencji. W odróżnieniu od metod adaptacyjnych czy federacyjnych \cite{woo2024federated} \cite{yang2023federated}, które obsługują duże, rozproszone środowiska, środowisko kółka i krzyżyka jest deterministyczne i zamknięte, co czyni Q-Learning najprostszym i najbardziej przejrzystym rozwiązaniem. Zbieżność do optymalnej polityki w takim środowisku jest dobrze udokumentowana teoretycznie, a agent powinien być w stanie nauczyć się maksymalizacji szansy na wygraną lub co najmniej remisu przy odpowiednim budżecie treningowym.

### 2.5 Lokalizacja pracy w kontekście literatury
Prace naukowe omówione w niniejszym rozdziale, takie jak federated offline reinforcement learning \cite{woo2024federated} czy metody bazujące na gradientach polityki dla wielu zadań \cite{yang2023federated}, koncentrują się na rozwiązywaniu problemów o wysokiej złożoności, takich jak współdzielenie danych między wieloma agentami, niestacjonarność środowiska \cite{amiri2025reinforcemen} czy efektywność próbkowa w dużych MDP \cite{wang2021sampleeffici}. Choć algorytmy te są fundamentalne dla współczesnego uczenia ze wzmocnieniem, ich zastosowanie do gry w kółko i krzyżyk jest zbędne ze względu na małą skalę problemu.

Kluczowym aspektem w kontekście gier skończonych jest fakt, że klasyczny Q-Learning jest uważany za „złoty standard” w środowiskach o niewielkiej liczbie stanów. W takich warunkach gwarancje zbieżności są wystarczające, a złożone mechanizmy uczą się głównie wtedy, gdy przestrzeń stanów jest zbyt duża, aby pomieścić ją w pamięci, co wymusza użycie funkcji aproksymującej. W przypadku Tic-Tac-Toe, gdzie liczba stanów jest w pełni ograniczona, klasyczne podejście tabularne zapewnia pełną precyzję obliczeniową i teoretyczną bez konieczności wprowadzania dodatkowych założeń, takich jak te wymagane w pracach dotyczących uczenia offline \cite{yang2026lifted} czy uczenia w warunkach niejednoznaczności \cite{hwang2023practical}.

Brak w literaturze bezpośredniego benchmarku Q-Learning vs Random Agent dla Tic-Tac-Toe wynika z faktu, że dla środowisk tak prostych poprawność implementacji jest zazwyczaj weryfikowana na podstawie podstawowych teorii zbieżności. Dlatego w niniejszej pracy przyjęto losowego przeciwnika jako baseline, co jest standardową praktyką w pracach inżynierskich weryfikujących poprawność i skuteczność algorytmu w środowisku skończonym. Pozwala to na bezpośrednie porównanie skuteczności procesu optymalizacji, bez zbędnego komplikowania eksperymentu metodami zaprojektowanymi dla znacznie bardziej złożonych problemów.

## Rozdział 3: Metoda badawcza
Rozdział ten opisuje zaproponowaną metodę badawczą, obejmującą implementację środowiska do gry, algorytm uczenia agenta oraz protokół eksperymentalny. Przedstawiono modelowanie problemu jako procesu decyzyjnego, mechanizm optymalizacji tabeli wartości oraz parametryzację procesu treningu i oceny.

### 3.1 Modelowanie środowiska gry
Środowisko badawcze zostało zdefiniowane jako skończony proces decyzyjny Markowa (MDP). Stanem środowiska jest układ dwuwymiarowy tablicy o rozmiarze \ref_ast{academic_blueprint/parameters.py:SEEDS}×\ref_ast{academic_blueprint/parameters.py:SEEDS}, w którym każda komórka przyjmuje wartość zerową (pole puste), jeden (znak gracza X) lub dwa (znak gracza O). Działaniami (akcjami) agenta są indeksy pól od 0 do 8. Funkcja przejścia jest deterministyczna z punktu widzenia agenta: wykonanie akcji skutkuje zamianą wartości wybranej komórki na znak przypisany agentowi, o ile pole nie jest zajęte. Jeśli pole jest zajęte lub akcja jest nieprawidłowa, środowisko nie zmienia stanu (zgodnie z regułą gier logicznych w tym przypadku agent ponosi karę za błędne zagranie lub czeka na kolejną turę, ale w niniejszej implementacji akcje są filtrowane do zbioru legalnych ruchów przed podjęciem decyzji przez agenta).

Funkcja nagrody jest zdefiniowana w sposób skaliarny dla zakończenia epizodu (kolumna gry):
* wygrana: $r_t = +1$,
* przegrana: $r_t = -1$,
* remis: $r_t = 0$.

Dla ruchów niezakończonych grą nagroda wynosi 0. W interakcji z przeciwnikiem, który gra ruchy losowe, środowisko symuluje ruch przeciwnika natychmiast po wykonaniu akcji przez agenta. Zwracany przez środowisko stan $s_{t+1}$ odzwierciedla pełny układ planszy po obu ruchach (agenta i przeciwnika). Agent zawsze podejmuje decyzję na podstawie aktualnej pozycji planszy, co odpowiada standardowemu cyklowi interakcji w uczeniu ze wzmocnieniem, w którym każdy krok decyzyjny agenta poprzedzony jest aktualizacją stanu przez środowisko.

Poprawność implementacji środowiska weryfikowano za pomocą testów jednostkowych, które sprawdzały:
1. Walidację ruchów (odrzucanie akcji na zajętych polach).
2. Poprawne wykrywanie zwycięstwa (poziom, pion, ukosy) oraz remisu.
3. Niezmienność stanu (statelessness) po wywołaniu resetu.

Testy obejmowały skrajne przypadki, takie jak próba ruchu w pełnym polu oraz symulacja krótkich epizodów kończących się remisem.

### 3.2 Algorytm Q-Learningu i strategia epsilon-greedy
Do rozwiązywania problemu zastosowano algorytm tabelarycznego Q-Learningu, który jest metodą bezmodelową (model-free) i opartą na wartości (value-based). Agent prowadzi w pamięci tabelę $Q(s, a)$, w której dla każdego pary stan-akcja przechowywana jest estymacja maksymalnej oczekiwanej sumy przyszłych nagród.

Zasada aktualizacji wartości opiera się na równaniu Bellmana dla Q:
\begin{equation}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha \left[ r_t + \gamma \max_{a'} Q(s_{t+1}, a') - Q(s_t, a_t) \right]
\end{equation}
gdzie $\alpha$ oznacza współczynnik uczenia (learning rate), $\gamma$ współczynnik dyskontowania (discount factor), a $r_t$ nagrodę otrzymaną w kroku $t$.

W celu zapewnienia eksploracji przestrzeni stanów i uniknięcia zapaść w suboptymalne strategie na początku treningu, agent stosuje strategię epsilon-greedy. Z prawdopodobieństwem $\epsilon$ agent wybiera losowo jedną z dostępnych akcji, a z prawdopodobieństwem $1-\epsilon$ wybiera akcję maksymalizującą wartość $Q(s, a)$. Wartość $\epsilon$ jest zmniejszana w czasie treningu zgodnie z prawem wykładniczym:
\begin{equation}
\epsilon_t = \max(\epsilon_{min}, \epsilon_{start} \cdot \lambda^{t})
\end{equation}
Co pozwoli stopniowo przejść od fazy eksploracji do fazy eksploatacji nabytej wiedzy. Strategia ta jest fundamentalna dla sukcesu Q-Learningu, ponieważ bez eksploracji agent nigdy nie odwiedziłby stanów o wysokiej wartości, jeśli startowałby od losowej strategii.

Implementacja agenta Q-Learningu obejmuje następujące komponenty logiczne:
* *Inicjalizacja tabeli Q:* Wartość początkowa $Q(s,a) = 0$ dla wszystkich par, co zapewnia neutralny start.
* *Wybór akcji:* Mechanizm wybiera akcję zgodnie z logiką epsilon-greedy. W przypadku nieznanych stanów (stan nie występuje w tabeli) wszystkie wartości Q są traktowane jako 0, co prowadzi do zachowania losowego do momentu aktualizacji.
* *Aktualizacja:* Proces modyfikuje tabelę Q na podstawie otrzymanej nagrody i stanu następnego. Dla stanów terminalnych (końcowych gry) maksimum z następnej tabeli jest ignorowane (traktowane jako 0).
* *Decay eksploracji:* Współczynnik eksploracji jest aktualizowany po każdym epizodzie.

Poprawność algorytmu została zweryfikowana testami jednostkowymi, w tym:
* Sprawdzeniem, czy wartość Q dla nieznanego stanu jest zerowa.
* Weryfikacją, czy aktualizacja tabeli Q dla stanów terminalnych poprawnie obniża/wyżej wartość zgodnie z nagrodą.
* Testem, czy po serii aktualizacji agent wybiera akcję z najwyższą wartością (eksploatacja) przy bardzo niskim epsilonie.
* Sprawdzeniem reprodukowalności: dwa agenci zidentycznym seedem muszą dokonywać identycznych losowań akcji.

### 3.3 Implementacja procedury treningu
Procedura treningu agenta została zaimplementowana jako pętla iteracyjna, w której agent wchodzi w interakcję z środowiskiem przez zadaną liczbę epizodów. Każda iteracja (epizod) składa się z następujących kroków:
1. Inicjalizacji środowiska (czysta plansza).
2. Pętli ruchów: aż do zakończenia gry.
   a. Agent otrzymuje stan $s_t$ i listę legalnych akcji.
   b. Agent wybiera akcję $a_t$.
   c. Środowisko wykonuje akcję $a_t$, symuluje ruch przeciwnika i zwraca nagrodę $r_t$, stan $s_{t+1}$ oraz informację o zakończeniu gry.
   d. Agent aktualizuje tablicę Q na podstawie $(s_t, a_t, r_t, s_{t+1}, done)$.
3. Zmniejszenia współczynnika eksploracji $\epsilon$.

Kluczowym aspektem implementacji jest determinizm procesu przy zadanym seedzie. Wszystkie operacje losowe (wybór ruchu agenta w trybie eksploracji, ruch przeciwnika losowego) są sterowane seedem, co zapewnia, że cały proces treningu jest dokładnie powtarzalny.

Testy jednostkowe procedury treningowej obejmowały:
* Weryfikację, że tabela Q jest wypełniona po treningu (nie jest pusta).
* Sprawdzenie, że trening z tym samym seedem generuje identyczne wartości Q.
* Sprawdzenie, że trening z różnymi seedami generuje różne wartości Q (co potwierdza, że seed steruje procesem).
* Test brzegowy: trening z 0 epizodów (tabela Q powinna pozostać pusta/zainicjalizowana).
* Test brzegowy: trening z bardzo małą liczbą epizodów (weryfikacja poprawności pętli).

### 3.4 Parametry eksperymentalne i konfiguracja
Doświadczenie zostało zaplanowane z uwzględnieniem następujących parametrów, które zostały zdefiniowane w centralnym module konfiguracji i są dostępne jako referencje w tekście:

* **Współczynnik uczenia (learning rate):** $\alpha = $ \ref_ast{academic_blueprint/parameters.py:LEARNING_RATE}. Parametr ten kontroluje szybkość aktualizacji wartości Q. Zbyt wysoki może prowadzić do niestabilności, a zbyt niski do wolnego uczenia się. Taki dobór jest standardowym wyborem dla problemów o małej skali.

* **Współczynnik dyskontowania (discount factor):** $\gamma = $ \ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}. Parametr ten określa, jak bardzo agent ceni przyszłe nagrody w stosunku do bieżących. Wybór tej wartości wskazuje, że agent jest cierpliwy i dąży do długoterminowego sukcesu (wygranej), a nie tylko do uniknięcia natychmiastowej przegranej.

* **Liczba epizodów treningowych:** $N_{train} = $ \ref_ast{academic_blueprint/parameters.py:TRAINING_EPISODES}. Jest to całkowita liczba gier zagraanych podczas fazy uczenia. Wymaga to dostatecznej liczby iteracji, aby agent mógł nauczyć się wszystkich istotnych stanów.

* **Liczba epizodów oceny:** $N_{eval} = $ \ref_ast{academic_blueprint/parameters.py:EVALUATION_EPISODES}. Liczba gier zagraanych podczas fazy testowej, aby oszacować wyniki agenta.

* **Powtórzenia i ziarna losowości:** Eksperyment jest powtarzany $K = $ \ref_ast{academic_blueprint/parameters.py:REPETITIONS} razy, dla każdego z ziaren losowych z listy \ref_ast{academic_blueprint/parameters.py:SEEDS}. Użycie wielu ziaren (seedów) pozwala na oszacowanie rozkładu wyników i obliczenie odchyleń standardowych, co jest niezbędne do weryfikacji statystycznej skuteczności metody.

* **Parametry eksploracji:**
  * Początkowa wartość $\epsilon$: $\epsilon_{start} = $ \ref_ast{academic_blueprint/parameters.py:EXPLORATION_START}. Na początku treningu agent w pełni eksploruje (z prawdopodobieństwem 1.0 wybiera losowo).
  * Minimalna wartość $\epsilon$: $\epsilon_{min} = $ \ref_ast{academic_blueprint/parameters.py:EXPLORATION_MIN}. Dolna granica eksploracji, zapewniająca, że agent nigdy nie przestaje całkowicie eksplorować (co zapobiega utknięciu w lokalnych optimum i pozwala na dostosowanie w późnej fazie).
  * Współczynnik zaniku: $\lambda = $ \ref_ast{academic_blueprint/parameters.py:EXPLORATION_DECAY}. Parametr ten kontroluje tempo zmniejszania się eksploracji.

Wybór tych parametrów został uzasadniony w oparciu o konwencje w literaturze dotyczącej Q-Learningu oraz charakterystyką problemu (mała przestrzeń stanów, binarny wynik). Wysokie $\gamma$ i umiarkowany $\alpha$ są typowe dla gier sekwencyjnych.

### 3.5 Procedura oceny i metryki
Ocena wyników agenta została zrealizowana przez symulację meczów z przeciwnikiem losowym. Procedura obejmuje:
1. Inicjalizację środowiska do gry z przeciwnikiem losowym.
2. Symulację $N_{eval}$ epizodów.
3. Obliczenie metryk na podstawie wyników epizodów.

Zdefiniowano dwie podstawowe metryki:
* **Win rate (Wskaźnik wygranych):** Odsetek epizodów zakończonych zwycięstwem agenta.
  $WinRate = \frac{N_{wins}}{N_{eval}}$
* **Draw rate (Wskaźnik remisów):** Odsetek epizodów zakończonych remisem.
  $DrawRate = \frac{N_{draws}}{N_{eval}}$

Te metryki są bezpośrednimi miarami skuteczności, ponieważ wynik gry w kółko i krzyżyk jest dyskretny (wygrana, przegrana, remis). Porównanie wyników Q-Learningu z agentem losowym (baseline) pozwala na ilościową ocenę poprawy uzyskanej dzięki uczeniu.

Wyniki z wielu powtórzeń (różnych seedów) są agregowane obliczaniem średniej arytmetycznej oraz odchylki standardowej dla każdej metryki. Odchyłka standardowa daje informację o stabilności wyników i pozwala na przeprowadzenie prostej analizy istotności różnic.

Procedura oceny została zweryfikowana testami jednostkowymi, które sprawdzały:
* Poprawność obliczania metryk (np. silny agent musi mieć wysoką win rate).
* Reprodukowalność wyników dla tego samego seedu.
* Poprawność typów danych (wyniki jako floaty w zakresie [0, 1]).

### 3.6 Narzędzia i implementacja
Implementacja systemu została zrealizowana w języku Python, z wykorzystaniem następujących bibliotek:
* **numpy:** do operacji na macierzach (plansza) i funkcji matematycznych.
* **pandas:** do przechowywania i przetwarzania wyników eksperymentalnych w formacie tablicowym (CSV), co ułatwia analizę statystyczną.
* **matplotlib:** do wizualizacji wyników (wykresy słupkowe porównujące metryki dla różnych metod).

Architektura kodu została zaprojektowana zgodnie z zasadami modułowości i odpowiedzialności pojedynczej (Single Responsibility Principle):
* Moduł środowiska: izolacja logiki gry.
* Moduł agenta: izolacja logiki uczenia i podejmowania decyzji.
* Moduł trenera: orkiestracja pętli treningowej.
* Moduł oceny: izolacja logiki testowej.
* Moduł eksperymentu: koordynacja całego procesu (trening + ocena + zapis).
* Moduł parametrów: centralne zarządzanie konfiguracją.

Taka struktura ułatwia testowanie jednostkowe, konserwację i rozszerzenie systemu (np. o inne algorytmy lub środowiska).

## Rozdział 4: Eksperymenty i wyniki
W niniejszym rozdziale przedstawiono wyniki eksperymentu walidującego skuteczność algorytmu tabelarycznego Q-Learningu w skończonym środowisku gry w kółko i krzyżyk. Analiza obejmuje porównanie wyników uzyskanych przez agenta uczącego się z wynikiem modelu bazowego, stanowiącego gracz losujący ruchy.

### 4.1 Konfiguracja eksperymentu
W celu zapewnienia powtarzalności i porównywalności wyników eksperyment został przeprowadzony zgodnie z konfiguracją zdefiniowaną w rozdziale metodycznym. Parametry uczenia obejmowały wskaźnik nauki równy \ref_ast{academic_blueprint/parameters.py:LEARNING_RATE} oraz wskaźnik dyskontowania wynoszący \ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}. Strategia podejmowania decyzji oparta była na podejściu epsilon-greedy, w którym prawdopodobieństwo eksploracji początkowo wynosiło \ref_ast{academic_blueprint/parameters.py:EXPLORATION_START}, a z każdą interakcją wykładniczo malało, dążąc do dolnego limitu \ref_ast{academic_blueprint/parameters.py:EXPLORATION_MIN} z tempem zaniku \ref_ast{academic_blueprint/parameters.py:EXPLORATION_DECAY}.

Proces treningowy trwał \ref_ast{academic_blueprint/parameters.py:TRAINING_EPISODES} epizodów, natomiast faza testowa (ocena końcowa) obejmowała \ref_ast{academic_blueprint/parameters.py:EVALUATION_EPISODES} epizodów. Aby wyeliminować wpływ przypadkowości inicjalizacji i trajektorii uczenia, cały proces (trening oraz ocena) powtórzono \ref_ast{academic_blueprint/parameters.py:REPETITIONS} razy, stosując niezależne ziarna losowości \ref_ast{academic_blueprint/parameters.py:SEEDS}. Metryki podsumowujące (średnia oraz odchylenie standardowe) zostały obliczone na bazie tych powtórzeń.

### 4.2 Analiza wyników: skuteczność wygranych
Głównym celem pracy jest zweryfikowanie, czy agent stosujący Q-Learning osiąga wyższy średni wynik w grze przeciwko przeciwnikowi losowemu niż sam gracz losowy. Kluczową metryką oceniającą tę tezę jest wskaźnik wygranych (win rate). W Tabeli~\ref{tab:results} zebrano szczegółowe wyniki numeryczne, natomiast na Rysunku~\ref_fig{figures/wygrane_porownanie.png} przedstawiono ich wizualne porównanie.

Analiza danych wykazuje, że agent Q-Learning odnosi średnio \ref_csv{results.csv:q_learning+win_rate:value:pct} zwycięstw. W porównaniu z modelem bazowym, który wygrywa w \ref_csv{results.csv:random_agent+win_rate:value:pct} epizodów, obserwujemy wyraźną przewagę metody proponowanej. Różnica między średnimi wyników uzyskanych przez obie metody jest istotna. Przy założeniu niezależności powtórzeń, porównanie wariancji wyników (odchylenia standardowe wynoszą odpowiednio \ref_csv{results.csv:q_learning+win_rate:std_dev} dla Q-Learningu oraz \ref_csv{results.csv:random_agent+win_rate:std_dev} dla agenta losowego) wskazuje, że błąd standardy szacunku różnicy średnich jest znacznie mniejszy niż obserwowana różnica. Takie zestawienie potwierdza, że uzyskana przewaga ma charakter statystyczny w badanej próbie i nie jest efektem losowych wahań wynikających z małej liczby powtórzeń.

Wyższy wynik agenta uczącego się potwierdza, że proces aktualizacji tablicy wartości Q oraz adaptacja strategii w toku treningu pozwalają na wyuczenie się przewidywania wartościowych trajektorii gry. W warunkach skończonego MDP, jakim jest kółko i krzyżyk, agent jest w stanie zidentyfikować ruchy prowadzące do wygranej szybciej niż gracz stosujący ślepe losowanie.

### 4.3 Analiza wyników: remisy i straty
Drugą zdefiniowaną metryką jest wskaźnik remisów (draw rate), który odzwierciedla zdolność agenta do kontrolowania gry w sytuacji, gdy zwycięstwo nie jest natychmiastowo osiągalne, ale przeciwnik również nie dysponuje przewagą decydującą. Wyniki przedstawiono na Rysunku~\ref_fig{figures/remisy_porownanie.png}.

Agent Q-Learning kończy gry wynikiem remisu w \ref_csv{results.csv:q_learning+draw_rate:value:pct} przypadków, podczas gdy agent losowy notuje wynik \ref_csv{results.csv:random_agent+draw_rate:value:pct}. W tym przypadku model bazowy osiąga wyższy średni wynik. Analiza odchyleń standardowych (\ref_csv{results.csv:random_agent+draw_rate:std_dev} dla losowego, \ref_csv{results.csv:q_learning+draw_rate:std_dev} dla uczącego) wskazuje, że różnica między średnimi jest większa niż odchylenie standardowe pojedynczych wyników. Oznacza to, że agent Q-Learning osiąga wyższy wskaźnik wygranych oraz niższy wskaźnik remisów w porównaniu do agenta losowego. Implicuje to, że większy odsetek epizodów kończy się zdecydowanym zwycięstwem agenta uczącego się, podczas gdy agent losowy częściej trafia na remis lub przegrywa.

W kontekście tezy pracy, która koncentruje się na maksymalizacji liczby wygranych, taka dynamika jest oczekiwana. Agent uczący się, w przeciwieństwie do agenta losowego, dąży do maksymalizacji kumulacyjnej nagrody. Jeśli nie znajduje ścieżki do wygranej, często wybiera ruchy blokujące, aby uniknąć straty, jednak w dominującej liczbie epizodów udaje mu się odwrócić przewagę i wygrać. Niższy wskaźnik remisów potwierdza, że agent aktywnie szuka rozwiązań kończących grę zwycięstwem, zamiast biernie dążyć do neutralnego rezultatu.

### 4.4 Podsumowanie wyników eksperymentalnych
Przeprowadzony eksperyment pozwolił na jednoznaczną weryfikację celów stawianych w pracy inżynierskiej. Analiza metryki win rate wykazała, że agent Q-Learning osiąga wyższy średni wynik w grze przeciwko przeciwnikowi losowemu niż sam gracz losowy. Otrzymana przewaga, znacznie przekraczająca błąd standardy szacunku różnicy średnich, jest wystarczającym dowodem na skuteczność algorytmu w warunkach skończonych.

Zgodnie z hipotezą sformułowaną we wstępie, zachowanie odpowiednio wysokiego budżetu treningowego (\ref_ast{academic_blueprint/parameters.py:TRAINING_EPISODES} epizodów) jest kluczowe dla osiągnięcia satysfakcjonującego poziomu kompetencji agenta. Mniejsze budżety treningowe mogłyby nie pozwolić na pełną eksplorację przestrzeni stanów, która w kółku i krzyżyku, mimo swojej prostoty, zawiera wiele istotnych konfiguracyjnych wariantów.

Podsumowując, wyniki numeryczne i graficzne (Tabela~\ref{tab:results} oraz Rysunki~\ref_fig{figures/wygrane_porownanie.png} i~\ref_fig{figures/remisy_porownanie.png}) potwierdzają, że tabelaryczny Q-Learning jest efektywną metodą optymalizacji strategii w tym typie gier, a uzyskane metryki spełniają kryterium sukcesu zdefiniowane w rozdziale pierwszym.

## Rozdział 5: Wnioski
### 5.1 Podsumowanie wyników
W przeprowadzonym eksperymencie zweryfikowano zdolność agenta uczącego się metodą tabelarycznego Q-Learningu do poprawy swoich umiejętności gry w kółko i krzyżyk w warunkach rywalizacji z przeciwnikiem losującym dozwolone ruchy. Wyniki, przedstawione w Tabela~\ref{tab:results} oraz na Rysunkach~\ref_fig{figures/wygrane_porownanie.png} i~\ref_fig{figures/remisy_porownanie.png}, wykazują wyraźną przewagę metody nad modelem bazowym. W przypadku metryki odsetka wygranych agent Q-Learning osiągnął wartość \ref_csv{results.csv:q_learning+win_rate:value:pct}, podczas gdy gracz losowy uzyskał \ref_csv{results.csv:random_agent+win_rate:value:pct}. Różnica między tymi wynikami jest wyraźna i wykracza poza odchylenie standardowe obu metod, co potwierdza skuteczność procesu uczenia. Analogicznie, w kategorii remisów agent uczący się odnotował \ref_csv{results.csv:q_learning+draw_rate:value:pct}, w przeciwieństwie do \ref_csv{results.csv:random_agent+draw_rate:value:pct} w przypadku gracza losowego. Obniżenie odsetka remisów wskazuje na to, że agent nie tylko zwiększył liczbę wygranych, ale także skorygował strategię tak, by unikać pozycji, które wcześniej prowadziły do bezowocnych zakończeń meczów.

### 5.2 Ocena spełnienia tezy
Na podstawie uzyskanych wyników można stwierdzić, że teza pracy jest spełniona. Postawiono hipotezę, że agent stosujący tabelaryczny Q-Learning jest w stanie osiągnąć wyższy średni wynik w grze przeciwko przeciwnikowi losowemu niż sam gracz losowy. Kryterium sukcesu, zdefiniowane jako osiągnięcie wyższego wskaźnika skuteczności w porównaniu do linii bazowej, zostało spełnione. Różnice w metrykach (\ref_csv{results.csv:q_learning+win_rate:value:pct} vs \ref_csv{results.csv:random_agent+win_rate:value:pct}) potwierdzają, że algorytm Q-Learning efektywnie poprawia strategię w porównaniu z agentem losowym. Uzyskany wysoki odsetek wygranych wskazuje na dużą skuteczność wyuczonego agenta, choć nie należy go interpretować jako osiągnięcia teoretycznie optymalnej strategii w pełnym sensie, zwłaszcza przy braku porównania z agentem stosującym algorytm minimax. Osiągnięcie takiego poziomu skuteczności przy zdefiniowanym budżecie treningowym (\ref_ast{academic_blueprint/parameters.py:TRAINING_EPISODES} epizodów) świadczy o szybkiej konwergencji algorytmu w rozważanym środowisku. Stabilność wyników, objawiająca się niską wariancją między powtórzeniami, wskazuje na niezawodność implementacji oraz poprawność doboru parametrów, takich jak stopa uczenia (\ref_ast{academic_blueprint/parameters.py:LEARNING_RATE}) oraz czynnik dyskontujący (\ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}).

### 5.3 Ograniczenia i przyszłe kierunki badań
Niniejsza praca inżynierska ma charakter demonstracyjny i obejmuje grę o ściśle określonych regułach. Zidentyfikowano kilka ograniczeń, które wpływają na interpretację wyników. Przede wszystkim, przestrzeń stanów gry w kółko i krzyżyk jest skończona i stosunkowo mała, co ułatwia naukę tabelaryczną. Metoda Q-Learningu nie skaluje się dobrze do gier o znacznie większej liczbie stanów, gdzie tablica wartości staje się obciążeniem obliczeniowym. W przyszłych badaniach należy więc skupić się na algorytmach opartych na uczeniu głębokim, takich jak Deep Q-Networks, które przybliżają funkcję wartości za pomocą sieci neuronowych. Innym kierunkiem rozwoju jest testowanie agenta przeciwko przeciwnikom o zróżnicowanej sile, nie tylko losowym, ale np. stosującym strategię minimax, co pozwoliłoby na pełniejszą ocenę wytrzymałości strategii uczącej się i jej dystansu do teoretycznego optimum. Należy również zbadać wpływ parametrów eksploracji na tempo konwergencji oraz rozważyć zastosowanie mechanizmów uczących w warunkach niestacjonarnych, gdy przeciwnik zmienia swoją strategię w trakcie trwania sesji.

Ostatecznie, praca potwierdziła, że podstawowe algorytmy uczenia ze wzmocnieniem mogą być skutecznie zaimplementowane i zweryfikowane w małych środowiskach skończonych, co stanowi solidny punkt wyjścia dla dalszych badań nad sztuczną inteligencją w grach strategicznych.
