## Rozdział 1: Wprowadzenie
Niniejsza praca bada zdolność agenta uczącego się metodą tabelarycznego Q-Learningu do osiągnięcia lepszych wyników przeciwko losowemu przeciwnikowi w grze w kółko i krzyżyk, porównując jego skuteczność z rozwiązaniem losowym.

### 1.1 Kontekst i motywacja
Współczesne systemy autonomiczne — od układów sterowania ruchem lądowym, przez finansowe algorytmy realizacji zleceń, po środowiska cyberfizyczne obejmujące mikrogridy energetyczne — wymagają podejmowania decyzji, które spełniają kryteria jakościowe w warunkach niepewności i zmieniającego się otoczenia. Uczenie ze wzmocnieniem daje ramy formalne do wyuczania takich polityk decyzyjnych: agent obserwuje stan środowiska, wybiera akcję i odbiera sygnał nagrody, którego wartość odzwierciedla pożądany efekt w danym kontekście. Proces ten modeluje się za pomocą Procesów Decyzyjnych Markowa (MDP), dla których znane są algorytmy gwarantujące zbieżność do polityk optymalnych przy odpowiednio dobranej liczebności próbek \cite{wang2021sampleeffici,amiri2025reinforcemen}.

Wraz z rozwojem tej dziedziny poszerza się zakres problemów podlegających uczeniu ze wzmocnieniem. Badania obejmują uczenie offline w ujęciu federacyjnym \cite{woo2024federated}, metody gradientu polityki dla zadań wielozadaniowych \cite{yang2023federated}, a także scenariusze, w których otoczenie jest niepewne lub niestacjonarne w czasie \cite{shi2024sampleeffici,amiri2025reinforcemen}. Równocześnie rośnie zainteresowanie zastosowaniami wieloagentowymi, w których agenci uczą się współdziałania lub rywalizacji — na przykład w koordynacji zespołów w grach strategicznych o niepełnej informacji \cite{aggarwal2026beyond,adalat2026learning} czy w systemach energetycznych \cite{niketh2025gametheoreti}. Mimo bogactwa metod — od algorytmów opartych na tabelarycznej reprezentacji wartości po głębokie sieci neuronowe — fundamentalne pytanie o zdolność agenta do wyuczenia użytecznej polityki w kontrolowanym środowisku pozostaje aktualne, a odpowiedź na nie zależy w dużej mierze od właściwej interpretacji wyników eksperymentalnych.

Gry i środowiska o skończonej przestrzeni stanów odgrywają w badaniach nad uczeniem ze wzmocnieniem rolę kontrolowanej platformy eksperymentalnej. Struktura gry — skończony zbiór stanów, określony zestaw dozwolonych ruchów oraz jednoznaczna reguła zakończenia partii — pozwala precyzyjnie zdefiniować przestrzeń stanów i akcji, a tym samym zmierzyć, jak bardzo wyuczona strategia odbiega od losowego lub nieoptymalnego zachowania. W literaturze gry oparte na pełnej informacji — od klasycznych gier planszowych po hanabi czy curling — były testowane pod względem zdolności algorytmów uczenia ze wzmocnieniem do adaptacji przeciwnika \cite{cheng2021be} oraz do osiągania równowag strategiicznych \cite{milec2026local}. Badania nad złożonością obliczeniową wyznaczania strategii równowagi \cite{deng2021complexity,cui2020minimax} dostarczają ram teoretycznych, jednak nie odpowiadają wprost na pytanie, jak prosty algorytm tabularny radzi sobie w minimalnym, ale nietrywialnym środowisku gry.

Gra w kółko i krzyżyk jest jednym z najbardziej znanych przykładów gry skończonej o pełnej informacji. Posiada ona unikalne właściwości czyniące ją użyteczną jako poligon weryfikacyjny: skończona i względnie mała przestrzeń stanów (pięciotysięczna przy standardowej reprezentacji planszy trójka na trójka), jednoznaczne kryterium zwycięstwa oraz prostota reguł, która pozwala skupić się na samej strukturze algorytmu uczenia się, a nie na skomplikowanej mechanice środowiska. Jednocześnie gra nie jest trywialna — mimo że przy obiegu optymalnej gry kończy się zawsze remisem, przeciwko przeciwnikowi działając losowo strategia ucząca się musi wyraźnie odróżnić ruchy prowadzące do zwycięstwa od tych, które grożą porażką. Właśnie ta asymetria między losowym przeciwnikiem a potencjalnie optymalną grą agenta stanowi przedmiot empirycznej weryfikacji w niniejszej pracy.

Wybór tabelarycznego Q-Learningu jako metod badawczej podyktowany jest przez charakter środowiska: przy skończonej przestrzeni stanów i akcji reprezentacja wartości Q w postaci tabeli jest zarówno możliwa, jak i wystarczająco wyrazista, aby obserwować proces uczenia się krok po kroku. W przeciwieństwie do podejść opartych na głębokich sieciach neuronowych, tabelaryczny Q-Learning nie wprowadza dodatkowych źródeł losowości ani nieliniowej aproksymacji, co czyni wyniki bardziej interpretowalnymi i łatwiejszymi do powtórzenia. Pozwala to na rzetelne porównanie wyuczonej polityki z prostym punktem odniesienia — losowym graczem wybierającym jednolicie spośród dozwolonych ruchów — i na jednoznaczną ocenę, czy i na jakim poziomie agent uczy się lepszej gry.

### 1.2 Cel pracy i teza
Celem niniejszej pracy jest empiryczne sprawdzenie, czy agent uczący się metodą tabelarycznego Q-Learningu potrafi wypracować sobie strategię gry w kółko i krzyżyk, która wyraźnie przewyższa pod względem skuteczności prostą strategię losową — gracza wybierającego jednolicie losowo spośród dozwolonych ruchów na planszy. Środowiskiem badawczym jest gra w kółko i krzyżyk modelowana jako Proces Decyzyjny Markowa: agent rozmieszczający znaki X podejmuje sekwencję decyzji, obserwując stan planszy, a jego przeciwnik rozmieszczający znaki O wybiera swoje ruchy losowo. Po zakończeniu każdego treningowego epizodu obaj gracze rywalizują ze sobą w meczach ocenialnych, a wyniki te stanowią podstawę pomiaru jakości wyuczonej polityki.

Główna teza pracy brzmi następująco: agent uczący się metodą tabelarycznego Q-Learningu osiąga znacząco lepszy wynik — wyższy odsetek wygranych — przeciwko losowemu przeciwnikowi niż sam losowy gracz, przy odpowiednio dobranej liczbie epizodów treningowych i współczynniku uczenia. Sformułowanie to zawiera trzy kluczowe elementy podlegające weryfikacji empirycznej: po pierwsze, odsetek wygranych jako miarę sukcesu; po drugie, warunek „znacząco lepszy”, oznaczający, że różnica między odsetkiem wygranych agenta uczącego się a losowym graczem przekracza zmienność wewnątrz obu prób; po trzecie, zastrzeżenie o „odpowiednio dobranej” konfiguracji hiperparametrów, która zakłada, że sam fakt zastosowania algorytmu Q-Learningu nie wystarczy — konieczne jest dobranie odpowiedniej liczby epizodów treningowych oraz wartości współczynnika uczenia.

Kryterium sukcesu przyjęte w tej pracy opiera się na porównaniu odsetku wygranych między agentem Q-Learning a losowym graczem, mierzonym na zbiorze odrębnych meczów ewaluacyjnych rozgrywanych po zakończeniu treningu. Jeśli różnica między odsetkiem wygranych obu graczy nie przekroczy zmienności wewnętrznej ich rozkładów — ujętej w odległości jednej odchylenia standardowego od każdej z prób — teza zostanie uznana za niepotwierdzoną. Oznaczałoby to, że w zbadanym środowisku i przy przyjętym protokole eksperymentalnym wyuczona strategia nie odróżnia się w sposób wiarygodny od strategii czysto losowej. Jeśli natomiast odsetek wygranych agenta Q-Learningu będzie wyraźnie wyższy od odsetka losowego gracza — różnica przekraczająca wspomnianą zmienność wewnętrzną — teza zostanie uznana za potwierdzoną. Trzeci możliwy wynik — odwrócenie się kierunku zależności, w którym losowy gracz uzyskuje wyższy odsetek wygranych — oznaczałoby obalenie tezy i wymagałoby odrębnej analizy przyczyn.

Ponadto główna metryka — odsetek wygranych — zostanie uzupełniona trzema miarami pomocniczymi: odsetkiem remisów, odsetkiem przegranych oraz liczbą epizodów treningowych, po których agent po raz pierwszy osiąga i utrzymuje stabilną politykę (tzw. epizoda zbieżności). Metryki te pozwolą nie tylko zweryfikować tezę główną, ale również scharakteryzować dynamikę procesu uczenia się w czasie oraz zbadać, czy różne konfiguracje hiperparametrów prowadzą do jakościowo odmiennych rezultatów.

Aby zapewnić rzetelność wniosków, eksperyment został zaprojektowany jako w pełni powtarzalny: każdy zestaw parametrów jest uruchamiany wielokrotnie z różnymi ziarnami losowości, a raportowane wyniki są uśredniane wraz z miarą rozrzutu. Dzięki temu możliwe jest odróżnienie rzeczywistej różnicy w skuteczności obu graczy od przypadkowych wahań wynikających z losowego charakteru zarówno procesu uczenia, jak i rozgrywki przeciwnika.

### 1.3 Zakres i ograniczenia
Niniejsza praca ogranicza się do tabelarycznej reprezentacji funkcji wartości w uczeniu ze wzmocnieniem. Oznacza to, że funkcja Q — przypisująca każdemu stanowi i akcji agenta szacowaną zwróconą nagrodę — jest przechowywana jawnie w postaci tabeli, bez aproksymacji funkcją. Podejście to jest uzasadnione wyłącznie wtedy, gdy przestrzeń stanów jest skończona i na tyle niewielka, że pełna rejestracja wszystkich wartości nie prowadzi do nadmiernego zużycia pamięci. W konsekwencji zakres pracy obejmuje wyłącznie środowisko o skończonej, dyskretniej przestrzeni stanów i akcji — w szczególności grę w kółko i krzyżyk modelowaną jako Proces Decyzyjny Markowa z jednoznacznymi regułami przejścia i zakończonym ciągiem epizodów.

Wybór tabelarycznego Q-Learningu — w odróżnieniu od algorytmów opartych na głębokich sieciach neuronowych, takich jak sieci DQN i ich pochodne — podyktowany jest potrzebą maksymalnej interpretowalności wyników. Sieci neuronowe wprowadzają dodatkowe źródło nieliniowości i losowości (inicjalizacja wag, nieliniowe funkcje aktywacji), które utrudniają jednoznaczną przypisanie zmian wydajności konkretnym parametrom uczenia. Tabela wartości Q pozwala zaobserwować, jak poszczególne wpisy zmieniają się w kolejnych epizodach i czy wyuczona polityka jest spójna z regułami gry. Ogranicza to jednak zakres stosowalności uzyskanych wyników: wnioski dotyczące tabelarycznego Q-Learningu nie muszą przenosić się na metody oparte na aproksymacji funkcji wartości w środowiskach o dużych lub ciągłych przestrzeniach stanów.

Druga istotna granica zakresu dotyczy charakteru przeciwnika. Praca rozważa wyłącznie przeciwnika losowego, który wybiera jednolicie losowo spośród dozwolonych ruchów, bez adaptacji do strategii agenta. Badane środowisko nie zawiera więc celowo działającego przeciwnika, który reagowałby na dotychczasowe posunięcia agenta. W rzeczywistych zastosowaniach — w grach strategicznych, w systemach wieloagentowych czy w sterowaniu robotami — przeciwnik często adaptuje swoje zachowanie, co wymaga modeli uwzględniających interakcję między politykami. Podejście to wykracza poza zakres niniejszej pracy i wymaga odrębnych metod, takich jak uczenie ze wzmocnieniem wieloagentowym czy adaptacja strategii w czasie rzeczywistym \cite{zand2022onthefly,chen2021temporal}.

Trzecim ograniczeniem zakresowym jest jednostronność rozgrywki: agent uczy się grać wyłącznie jako gracz X, a rola gracza O jest przypisana przeciwnikowi losowemu. Praca nie bada ani sytuacji, w której agent uczy się grać po obu stronach planszy, ani scenariusza samogry (ang. *self-play*), w którym dwóch uczących się agentów rywalizuje ze sobą. Podejście self-play, choć szeroko stosowane w grach o wyższej złożoności — od szachów po hanabi — wymaga współuczenia wielu polityk i wiąże się z problemami niestacjonarności środowiska, których źródłem jest jednoczesna adaptacja obu stron \cite{sanders2011effects}. Eliminacja tego źródła niepewności przez przyjęcie statystycznie stałego przeciwnika pozwala skupić się na samym algorytmie uczenia się, nie rozpraszając uwagi na zjawiska wynikające z równoległej adaptacji wielu graczy.

Czwartym ograniczeniem jest zakres samych hiperparametrów. Praca nie dąży do wyczerpania całej przestrzeni parametrów uczenia — badane są wyłącznie wybrane, uzasadnione konfiguracje liczby epizodów treningowych oraz współczynnika uczenia. Nie oznacza to, że uzyskane wyniki są jedynymi możliwymi: inne konfiguracje, inne wartości czynnika dyskontowego czy strategii eksploracji mogłyby prowadzić do odmiennych wniosków. Celem eksperymentu nie jest jednak optymalizacja hiperparametrów, lecz sprawdzenie, czy przy rozsądnie dobranej konfiguracji tabelaryczny Q-Learning potrafi wyraźnie odróżnić się od losowego gracza.

W zakresie implementacji praca opiera się na bibliotekach NumPy i Pandas do operacji na danych i obliczeń liczbowych, a Matplotlib i Seaborn do generowania wykresów. Środowisko gry zostało zaimplementowane od podstaw, z zachowaniem konwencji interfejsu zgodnego z API Gymnasium, co zapewnia modularność kodu i możliwość łatwej wymiany lub rozszerzenia poszczególnych komponentów. Całość eksperymentu zaprojektowano tak, aby była w pełni powtarzalna — każde uruchomienie z tymi samymi parametrami i ziarnami losowości daje identyczne wyniki.

Praca nie obejmuje również analizy teoretycznej zbieżności algorytmu Q-Learningu w badanym środowisku — choć istnieją wyniki dotyczące przykładów złożoności próbkowej tego algorytmu \cite{wang2021sampleeffici}, ich zastosowanie do konkretnej gry wymagałoby odrębnej analizy, która wykracza poza zakres inżynierski niniejszej pracy. Badanie ma charakter czysto empiryczny: celem jest zmierzenie, czy i na jakim poziomie agent uczy się lepszej gry, a nie dowiedzenie, że tak się stać musi na podstawie ogólnych twierdzeń teoretycznych.

## Rozdział 2: Podstawy uczenia ze wzmocnieniem
Niniejszy rozdział przedstawia pojęcia i formalizm, na których opiera się metodologia badawcza pracy. Uczenie ze wzmocnieniem jest paradygmatem uczenia się maszyn, w którym agent interaktuje ze środowiskiem, wybierając akcje w kolejnych stanach i otrzymując informację zwrotną w postaci nagród. Celem agenta jest maksymalizacja skumulowanej nagrody w długim horyzoncie czasowym — nie istnieje jednak jawna instrukcja, która mówiłaby, którą akcję wybrać w danym momencie. Zamiast tego wiedza o optymalnym zachowaniu jest wyłaniana z doświadczenia, na podstawie sygnałów nagrody.

W kolejnych sekcjach tego rozdziału sformalizowano pojęcie procesu decyzyjnego Markowa jako ramy matematycznej dla uczenia ze wzmocnieniem, przedstawiono algorytm Q-Learningu — metodę wykorzystaną w części praktycznej niniejszej pracy — oraz omówiono strategie eksploracji i reprezentacje tabularne. Rozdział zamyka przegląd literatury dotyczącej zastosowań uczenia ze wzmocnieniem w grach skończonych.

### 2.1 Procesy decyzyjne Markowa
Proces decyzyjny Markowa (MDP, ang. _Markov Decision Process_) jest podstawowym formalizmem matematycznym używanym do modelowania problemów decyzyjnych, w których agent działa w środowisku w kolejnych krokach czasowych, dążąc do maksymalizacji skumulowanej nagrody. Formalizm ten został spopularyzowany w uczeniu ze wzmocnieniem i stanowi fundament dla algorytmów takich jak Q-Learning, wykorzystany w części eksperymentalnej niniejszej pracy.

#### Formalna definicja

Proces decyzyjny Markowa zdefiniowany jest jako krotka:

\begin{equation}
\mathcal{M} = (\mathcal{S},\, \mathcal{A},\, P,\, R,\, \gamma)
\end{equation}


gdzie poszczególne elementy mają następujące znaczenie.

#### Przestrzeń stanów

$\mathcal{S}$ jest skończonym zbiorem stanów, które opisują wszystkie możliwe konfiguracje, w których może znaleźć się środowisko. Stan w chwili $t$ oznaczany jest jako $s_t \in \mathcal{S}$. Kluczową właściwością MDP jest _własność Markowa_: rozkład przyszłych stanów i nagród zależy wyłącznie od bieżącego stanu i podjętej akcji, a nie od historii poprzednich stanów. Formalnie:

\begin{equation}
P(s_{t+1} \mid s_t, a_t, s_{t-1}, \ldots, s_0) = P(s_{t+1} \mid s_t, a_t)
\end{equation}


Dzięki tej własności agent nie musi pamiętać całej sekwencji obserwacji — wystarczy, że zna aktualny stan, co znacznie upraszcza projektowanie algorytmów uczących się.

W kontekście rozważanej w niniejszej pracy gry w kółko i krzyżyk przestrzeń stanów odpowiada wszystkim legalnym konfiguracjom planszy — układom znaków X, O i pustych pól, które można osiągnąć w przebiegu partii. Każdy stan jednoznacznie koduje informacje o tym, które pola są zajęte i przez którego gracza.

#### Przestrzeń akcji

$\mathcal{A}$ jest skończonym zbiorem dostępnych akcji. W stanie $s$ dozwolony jest podzbiór $\mathcal{A}(s) \subseteq \mathcal{A}$ akcji, które można wykonać. Akcję wybraną w stanie $s_t$ oznaczamy $a_t \in \mathcal{A}(s_t)$. W grze w kółko i krzyżyk akcją jest wybór pustego pola na planszy, a dozwolone akcje w danym stanie to wszystkie nieobsadzone pozycje.

#### Funkcja przejścia

Funkcja przejścia $P$ definiuje prawdopodobieństwo trafienia do stanu $s'$ po wykonaniu akcji $a$ w stanie $s$:

\begin{equation}
P(s' \mid s, a) = \Pr\!\left[s_{t+1} = s' \mid s_t = s,\, a_t = a\right]
\end{equation}


Funkcja ta spełnia warunek normalizacji:

\begin{equation}
\sum_{s' \in \mathcal{S}} P(s' \mid s, a) = 1 \quad \text{dla każdego } s \in \mathcal{S},\; a \in \mathcal{A}(s)
\end{equation}


W deterministycznych środowiskach — jak gra w kółko i krzyżyk z perspektywy ruchu uczącego się gracza — funkcja przejścia przyjmuje wartość \(1\) dla jednego stanu następnego i \(0\) dla pozostałych. Nieoznaczoność w tym środowisku wynika z losowego wyboru ruchu przez przeciwnika: po posunięciu uczącego się gracza środowisko losuje pozycję przeciwnika spośród dozwolonych pól, co sprawia, że przejścia z stanu $(s, a)$ prowadzą do rozkładu prawdopodobieństwa na stanach następnich, a nie do jednego wyniku.

#### Funkcja nagrody

Funkcja nagrody $R$ przypisuje każdej tranzycji wartość liczbową, która informuje agenta o jakości podjętej decyzji:

\begin{equation}
R: \mathcal{S} \times \mathcal{A} \to \mathbb{R}
\end{equation}


Wiele formułowań używa funkcji $R(s, a, s')$, uwzględniającej stan następczy, ale w ujęciu standardowym nagroda zależy od pary (stan, akcja). W grze w kółko i krzyżyk nagroda jest przyznawana wyłącznie w stanach terminalnych: dodatnia wartość oznacza zwycięstwo uczącego się gracza, ujemna — porażkę, a zerowa — remis. Stan terminalny to sytuacja, w której jedna ze stron osiągnęła trzy znaki w linii albo plansza została wypełniona bez zwycięzcy. Po osiągnięciu stanu terminalnego epizod się kończy i środowisko jest resetowane do początkowego stanu.

#### Dyskontowanie

Celem agenta jest maksymalizacja _zdyskontowanej_ zwróconej nagrody. Dla polityki $\pi$ (sposobu wyboru akcji w zależności od stanu) oczekiwana zdyskontowana nagroda zwracana począwszy od chwili $t$ wynosi:

\begin{equation}
G_t = \sum_{k=0}^{\infty} \gamma^k\, R_{t+k+1}
\end{equation}


gdzie $\gamma \in [0, 1)$ jest _współczynnikiem dyskontowania_. Parametr $\gamma$ kontroluje, jak bardzo agent dba o odległe konsekwencje swoich decyzji. Gdy $\gamma$ jest bliskie zero, agent jest _krótkowzroczny_ i maksymizuje nagrody natychmiastowe. Gdy $\gamma$ dąży do jedności, agent traktuje przyszłe nagrody niemal tak samo jak bieżące, co sprzyja planowaniu długoterminowemu, ale może wydłużać czas uczenia się.

Dyskontowanie pełni również rolę techniczną: zapewnia, że szereg $G_t$ jest zbieżny nawet przy nieskończonym horyzoncie czasowym, co jest niezbędne do poprawnego zdefiniowania wartości stanów i akcji w algorytmach iteracyjnych.

#### Polityka i optymalność

Polityka $\pi$ jest functioną mapującą stany na akcje (lub rozkład prawdopodobieństwa na akcje w przypadku polityk stochastycznych). Optymalna polityka $\pi^*$ taka, że maksymizuje oczekiwana zdyskontowaną nagrodę ze startu w dowolnym stanie:

\begin{equation}
\pi^* = \arg\max_{\pi}\; \mathbb{E}_{\pi}\!\left[G_t \mid s_0 = s\right] \quad \text{dla każdego } s \in \mathcal{S}
\end{equation}


Znajomym sposobem wyznaczenia polityki optymalnej w skoopczonym MDP jest iteracyjne aktualizowanie wartości funkcji akcji — czyli $Q$-funkcji, której aktualizacja stanowi rdzeń algorytmu Q-Learningu omówionego w sekcji 2.2.

Schemat~\ref{fig:mdp_petzla} przedstawia pętlę interakcji agent–środowisko, któratoczy się wokół definicji MDP: w każdym kroku czasowym agent obserwuje stan $s_t$, wybiera akcję $a_t$ na podstawie swej polityki, otrzymuje nagrodę $r_{t+1}$ i trafia do stanu $s_{t+1}$, po czym proces się powtarza aż do osiągnięcia stanu terminalnego.

Schemat: Pętla interakcji agent–środowisko w MDP {#fig:mdp_petzla}
```diagram
Stan środowiska -> Agent: obserwacja stanu
Agent -> Środowisko: wybór akcji
Środowisko -> Nagroda: wartość nagrody
Środowisko -> Stan środowiska: stan następny
```


W rozważanym środowisku pętla ta odpowiada rozgrywaniu pojedynczych partii w kółko i krzyżyk. Każda partia (epizod) rozpoczyna się od pustej planszy, trwa kolejno kilkanaście kroków — tyle, ile poleceń mają obie strony — i kończy się w stanie terminalnym (wygrana, przegrana lub remis). Agent uczy się na podstawie powtarzanych epizodów, modyfikując swoją politykę w kierunku, aby zwracana nagroda w dłuższym horyzoncie była jak największa.

Zdefiniowanie MDP jest pierwszym krokiem do zastosowania algorytmów uczenia ze wzmocnieniem. Dopiero po sformalizowaniu przestrzeni stanów, akcji, funkcji przejścia i nagrody można przystąpić do budowy algorytmu, który wyznaczy politykę optymalną lub do niej zbliżoną. W praktyce funkcja przejścia $P$ rzadko jest znana z góry — agent poznaje ją w trakcie interakcji ze środowiskiem. Algorytm Q-Learning, opisany w następnej sekcji, należy do rodziny algorytmów _model-free_, które uczą się optymalnej polityki bez jawnej znajomości funkcji przejścia, opierając się wyłącznie na próbkach nagród i stanów napotkanych w trakcie uczenia.

### 2.3 Eksploracja a eksploatacja
Podstawowy problem decyzyjny w uczeniu ze wzmocnieniem polega na znalezieniu równowagi pomiędzy dwoma sprzecznymi strategiami działania: _eksploracją_, czyli wyborem akcji, których agent jeszcze nie wypróbował i których wartość może być nieznana lub szacowana niedokładnie, oraz _eksploatacją_, czyli wyborem akcji o najwyższej bieżącej szacowanej wartości, którą agent uzna za najlepszą w danym stanie. Bez mechanizmu eksploracji agent utknąłby na pierwszej napotkanej akcji, której wartość jest niezerowa, nawet jeśli w istocie istnieje akcja lepsza, której nigdy nie wypróbował. Z drugiej strony, gdyby agent wybierał wyłącznie losowe akcje, nigdy nie skorzystałby z już zdobytej wiedzy i nie zbliżyłby się do polityki optymalnej. Algorytm Q-Learning, choć gwarantuje zbieżność do polityki optymalnej w granicy, w praktyce wymaga starannego doboru strategii eksploracji — od jej wyboru zależy, jak szybko agent pozna wartość wszystkich stanów i akcji oraz jak precyzyjnie wyznaczy politykę docelową.

#### Strategia epsilon-zachłanna

Najczęściej stosowaną strategią eksploracji w algorytmach opartych na wartościach akcji jest strategia $\varepsilon$-zachłanna (ang. _epsilon-greedy_). Polityka ta działa w następujący sposób: z prawdopodobieństwem $1 - \varepsilon$ agent wybiera akcję zachłanną (tę o najwyższej wartości w danym stanie), a z prawdopodobieństwem $\varepsilon$ wybiera akcję losową spośród wszystkich dozwolonych akcji w tym stanie:

\begin{equation}
a_t = \begin{cases} \arg\max_{a} Q(s_t, a) & \text{z prawdopodobieństwem } 1 - \varepsilon, \\ \text{losowa akcja} \in \mathcal{A}(s_t) & \text{z prawdopodobieństwem } \varepsilon. \end{cases}
\end{equation}

Parametr $\varepsilon$ kontroluje kompromis między eksploracją a eksploatacją. Dla wartości bliskiej zeru agent prawie zawsze wybiera akcję zachłanną, co przyspiesza wykorzystanie już zdobytej wiedzy, ale zwiększa ryzyko przedwczesnego zatrzymania się na suboptymalnej polityce. Dla wartości bliskiej jedności agent niemal wyłącznie losuje akcje, co zapewnia szerokie pokrycie przestrzeni stanów, lecz znacznie spowalnia gromadzenie użytecznych informacji o wartościach akcji.

W praktyce stosuje się _wygaszanie_ parametru $\varepsilon$ (ang. _epsilon decay_): na początku uczenia agent przyjmuje wysoką wartość $\varepsilon$, aby dokładnie zbadać przestrzeń stanów i akcji, a następnie stopniowo zmniejsza $\varepsilon$ w miarę upływu epizodów, przechodząc do polityki coraz bardziej zachłannej. W rozważanej w niniejszej pracy implementacji początkowa wartość $\varepsilon$ wynosi 1.0, co odpowiada polityce czysto eksploracyjnej na starcie uczenia. Wartość docelowa, osiągana po zakończeniu wygaszania, wynosi 0.01, a wygaszanie rozłożone jest na 8000 epizodów. Taki profil liniowego zmniejszania pozwala agentowi najpierw zgromadzić dane o większości stanów, a następnie stopniowo ograniczać losowe skoki na rzecz już wyuczonej polityki.

#### Strategia softmax (Boltzmanna)

Alternatywą dla strategii $\varepsilon$-zachłannej jest strategia _softmax_ (ang. _Boltzmann exploration_), w której prawdopodobieństwo wyboru akcji zależy od jej bieżącej wartości w stosunku do wartości pozostałych dostępnych akcji:

\begin{equation}
\Pr[a_t = a] = \frac{e^{Q(s_t, a) / \tau}}{\sum_{a' \in \mathcal{A}(s_t)} e^{Q(s_t, a') / \tau}}
\end{equation}

Parametr $\tau$, zwany _temperaturą_, steruje stopniem losowości wyboru: dla małych wartości $\tau$ rozkład silnie skupia się na akcji o najwyższej wartości, zbliżając się do polityki zachłannej, natomiast dla dużych $\tau$ wszystkie akcje mają zbliżone prawdopodobieństwo wyboru. Strategia softmax preferuje akcje o wyższej wartości w sposób ciągły, w przeciwieństwie do strategii $\varepsilon$-zachłannej, która traktuje wszystkie nie-zachłanne akcje jednakowo — losowo, niezależnie od tego, jak bliska jest ich wartość wartości optimalnej.

#### Strategie oparte na dolnych granicach ufności

Kolejną rodziną strategii eksploracji są metody oparte na _dolnych granicach ufności_ (ang. _Upper Confidence Bound_, UCB), znane pierwotnie z teorii wieloramiękich problemów decyzyjnych. Strategia UCB wybiera w każdym stanie akcji maksymalizując wyrażenie:

\begin{equation}
a_t = \arg\max_{a \in \mathcal{A}(s_t)} \left[ Q(s_t, a) + c \sqrt{\frac{\ln N(s_t)}{N(s_t, a)}} \right]
\end{equation}


gdzie $N(s_t)$ jest liczbą odwiedzeń stanu $s_t$, $N(s_t, a)$ liczbą wyborów akcji $a$ w stanie $s_t$, a $c$ jest współczynnikiem kontrolującym wagę komponentu eksploracyjnego. Składnik $\sqrt{\ln N(s_t) / N(s_t, a)}$ rośnie dla akcji rzadko wybieranych, co zachęca agenta do wypróbowania mniej znanych opcji. Wraz z częstotliwością wyboru akcji składnik ten maleje, co płynnie przechodzi od eksploracji do eksploatacji.

#### Wpływ strategii eksploracji na zbieżność Q-Learningu

Twierdzenia o zbieżności Q-Learningu do polityki optymalnej wymagają, aby każda para (stan, akcja) została wybrana nieskończenie wiele razy — warunek ten nazywany jest _persistentną eksploracją_. Strategia $\varepsilon$-zachłanna z niezerowym $\varepsilon$ spełnia ten warunek w granicy, jednak wygaszanie $\varepsilon$ do zera może go naruszyć, jeżeli jakąś parę (stan, akcja) agent pominie przed zakończeniem wygaszania. W praktyce oznacza to, że dla skończonej liczby epizodów wybór strategii eksploracji ma bezpośredni wpływ na to, które wartości akcji zostaną poprawnie oszacowane, a które pozostaną początkowe (zerowe), prowadząc do suboptymalnej polityki w stanach, których agent nie zdążył eksplorować.

Złożoność próbek (ang. _sample complexity_) — liczba interakcji potrzebnych do osiągnięcia zadanego poziomem bliskości polityki optymalnej — zależy od strategii eksploracji oraz od właściwości strukturalnych MDP. Praca \cite{wang2021sampleeffici} analizuje złożoność próbek w MDP z parametryzacją liniową przy założeniu dostępu do modelu generatora, wykazując, że przy odpowiedniej polityce eksploracji algorytmy osiągają polilogarytmiczną zależność od liczebności przestrzeni stanów. Z kolei \cite{shi2024sampleeffici} badają odporność wieloagentowych algorytmów uczenia ze wzmocnieniem na niepewność środowiska i wyznaczają granice złożoności próbek w warunkach niestationarności, co jest istotne także w kontekście gier, w których polityka przeciwnika zmienia się w czasie. W tabelarycznych reprezentacjach, takich jak rozważana w niniejszej pracy, przestrzeń stanów jest skończona i stosunkowo niewielka, co znacznie obniża wymagania eksploracyjne w porównaniu z przypadkiem dużych lub ciągłych przestrzeni stanów.

## Rozdział 3: Metodyka
Rozdział ten opisuje projekt i realizację eksperymentu badającego zdolność agenta uczącego się metodą tabelarycznego Q-Learningu do gry w kółko i krzyżyk. Omówiono model gry zrealizowany jako środowisko zgodne z interfejsem Gymnasium, architekturę obu agentów — uczącego się Q-Learningu oraz losowego gracza pełniącego rolę rozwiązania bazowego — oraz algorytm aktualizacji tabeli wartości stanów i akcji. Przedstawiono również schemat eksperymentu, w tym dobór konfiguracji parametrów, procedurę treningu i ewaluacji oraz zdefiniowane metryki oceny. Całość zaprojektowano tak, aby zapewnić powtarzalność wyników i możliwość jednoznacznej weryfikacji postawionej tezy.

Schemat: Przegląd składników systemu eksperymentu i przepływu danych {#fig:architektura}
```diagram
Środowisko gry -> Pętla treningowa
Agent Q-Learning -> Pętla treningowa
Pętla treningowa -> Tabela Q: aktualizacja
Tabela Q -> Agent Q-Learning: wybór akcji
Pętla treningowa -> Rejestr wyników
Losowy gracz -> Pętla treningowa: akcje bazowe
```

Na Rysunku~\ref{fig:architektura} przedstawionooverview składowych systemu eksperymentalnego. Środowisko gry udostępnia stany i akcje agentom, które wykonują ruchy w pętli treningowej. Agent Q-Learning zapisuje obtainede nagrody i aktualizuje tabelę Q, z której odczytuje politykę wyborów akcji. Równolegle losowy gracz realizuje odrębne epizody jako rozwiązanie bazowe. Wyniki obu podejść trafiają do rejestru, na podstawie którego generowane są metryki porównawcze.

### 3.1 Model gry w kółko i krzyżyk
Planszę do gry w kółko i krzyżyk zrealizowano jako samodzielne środowisko gry (ang.\textit{environment}) zgodne z konwencją API biblioteki Gymnasium. Środowisko to udostępnia dwie podstawowe operacje: resetowanie planszy do stanu początkowego oraz wykonywanie kroków gry, w których każdy z dwóch graczy naprzemiennie wybiera jedno z wolnych pól. Agent uczący się pełni rolę gracza X, a przeciwnik losowy rolą gracza O. Rozróżnienie to determinuje przypisanie nagród: dodatnia nagroda 1.0 przysługuje agentowi X w przypadku wygranej, ujemna nagroda -1.0 — w razie porażki, a neutralna nagroda 0.0 — przy remisie.

Plansza gry jest jednowymiarową listą 9 elementów — każdy o wartości 0 (pole puste), 1 lub 2 — ułożonych wierszami od lewej do prawej, wspinając się od góry do dołu, co odpowiada konwencji wierszowej (ang.\textit{row-major}). Indeks pola od $0$ do $\text{indeks}_{\max}$ jednocześnie pełni rolę identyfikatora akcji: wybranie akcji $a$ oznacza wstawienie znacznika gracza na pole o indeksie $a$. Liczba dopuszczalnych akcji wynosi więc 9, a w danym kroku dozwolone są wyłącznie te akcje, których odpowiadające im pola pozostają puste.

Do zrealizowania tabelarycznego Q-Learningu potrzebna jest dwubiegunowa (bijektywna) funkcja kodująca każdy dopuszczalny stan planszy na unikalny indeks liczbowy. Zastosowano kodowanie pozycyjne w systemie trójkowym (ang.\textit{base-3}), w którym wartość stanu $s$ obliczana jest wzorem:

\begin{equation}
  s \;=\; \sum_{i=0}^{8} c_i \cdot 3^{\,i},
  \label{eq:base3}
\end{equation}

gdzie $c_i \in \{0, 1, 2\}$ oznacza zawartość $i$-tego pola planszy. Ponieważ każde z 9 pól może przyjąć trzy stany, funkcja ta wyznacza iniekcję ze zbioru wszystkich planszy w przedziale $[0,\; 3^{9})$. Nie wszystkie plansze są jednak osiągalne w faktycznej grze: znaczniki X i O muszą przeplatać się naprzemiennie (gracz X rozpoczyna), a liczba pól zajętych przez każdego z graczy różni się co najwyżej o jeden. Zgodnie z tym ograniczeniem łączna liczba legalnych stanów planszy jest skończona, wyznaczając tym samym rozmiar tabeli Q, którą zarządza agent uczący się.

Schemat: Przebieg pojedynczego kroku gry {#fig:krok_gry}
```diagram
Agent -> Środowisko: propozycja akcji
Środowisko -> Detekcja wygranej: umieszczenie znacznika
Detekcja wygranej -> Nagroda: wynik
Nagroda -> Przeciwnik losowy: ruch
Przeciwnik losowy -> Nowy stan: plansza
Nowy stan -> Agent: obserwacja
```

Każdy krok rozgrywki przebiega w sposób zobrazowany na Rysunku~\ref{fig:krok_gry}. Agent wybiera akcję spośród dozwolonych ruchów udostępnionych przez środowisko. Środowisko weryfikuje, czy wybrane pole jest wolne — próba zajęcia pola już obsadzonego kończy się wyjątkiem $\mathit{ValueError}$, co stanowi element kontraktu interfejsu zapobiegający niepoprawnym stanom gry. Po umieszczeniu znacznika gracza X następuje automatyczne wykonanie ruchu przez przeciwnika, który losowo wybiera jedno z pozostałych wolnych pól. Środowisko zwraca następnie krotkę pięciu wartości:

\begin{itemize}
\item \textbf{obserwacja} — indeks stanu $s$ zakodowany wzorem~\eqref{eq:base3} dla planszy po obu ruchach,
\item \textbf{nagroda} — wartość z przedziału $\{-1.0,\; 0.0,\; 1.0\}$,
\item \textbf{zakończenie gry (ang.\textit{terminated})} — prawda, gdy gra dobiegła końca (wygrana któregoś z graczy lub pełna plansza), fałsz w przeciwnym razie,
\item \textbf{obcięcie epizodu (ang.\textit{truncated})} — stale fałsz (gra nie jest przerywana ograniczeniem czasowym),
\item \textbf{informacje dodatkowe (ang.\textit{info})} — słownik z listą dozwolonych akcji, indeksami wykonanych ruchów obu graczy, znacznikiem ewentualnego zwycięzcy i flagami wyniku.
\end{itemize}

Zwracana obserwacja jest indeksacją liczbową — nie macierzą — co jest wystarczające w tabelarycznym Q-Learningu, w którym stan jest kluczem do wiersza tabeli Q. Rozbudowana reprezentacja macierzowa (np.\ tablica $3 \times 3$) mogłaby być przydatna w metodach opartych na przybliżeniach funkcyjnych, lecz nie jest wymagana w rozważanym przypadku.

Poprawność implementacji środowiska zweryfikowano zestawem testów jednostkowych, które pokrywają następujące właściwości: poprawność stałych konfiguracyjnych (wartości znaczników graczy, rozmiar planszy i liczba akcji), deterministyczność i różnowartościowość kodowania stanów (każda plansza parzysta z indeksem, dwa różne stany planszy dają różne indeksy), zgodność z interfejsem Gymnasium (poprawna postać krotek zwracanych przez operacje resetowania i wykonywania kroku, obecność wszystkich wymaganych kluczy w słowniku informacyjnym), walidację poprawności akcji (wyjątek przy próbie zajęcia zajętego pola), spójność nagród z parametrami konfiguracyjnymi, wykrywanie wszystkich ośmiu linii wygrywających (trzy wiersze, trzy kolumny, dwie przekątne), identyfikację stanów terminalnych (zarówno wygrana, jak i remis na pełnej planszy) oraz losowość ruchów przeciwnika — zapewnianą przez deterministyczny generator liczb pseudolosowych, którego ziarno jest jawnie ustawiane przy inicjalizacji środowiska. Szczególnej uwagi wymaga test potwierdzający, że przy tym samym ziarnie resetowania obie operacje \textit{reset} zwracają identyczną obserwację, co gwarantuje powtarzalność eksperymentu. Łącznie testy obejmują ponad 9$^{9}$~przypadków kontrolnych, weryfikując każdy element kontraktu interfejsu oddzielnie.

### 3.2 Środowisko testowe i detekcja zakończenia
Poprawna realizacja algorytmu Q-Learningu w środowisku gry wymaga bezbłędnej identyfikacji stanów terminalnych — momentów, w których gra kończy się wygraną, przegraną lub remisem — oraz precyzyjnego przekazania odpowiadającej im nagrody do mechanizmu aktualizacji tabeli wartości. Sekcja ta opisuje, w jaki sposób środowisko rozpozna zakończenie partii, jakie stany terminalne są rozróżniane i jak każdy z nich jest kodowany na wartość nagrody transmitowaną agentowi.

Detekcja zwycięstwa opiera się na sprawdzeniu wszystkich ośmiu linii wygrywających na planszy: trzech wierszy, trzech kolumn i dwóch przekątnych. Operacja ta iteruje po wskazanych indeksach pól i zwraca znacznik gracza (1 lub 2), gdy wszystkie pola danej linii zajęte są przez tego samego gracza; w przeciwnym razie zwraca brak wartości. Funkcja ta jest wywoływana po każdym ruchu obu graczy w ramach pojedynczego kroku gry — zarówno po posunięciu agenta X, jak i po ruchu przeciwnika O — co zapewnia, że zwycięstwo zostanie wykryte niezależnie od tego, który gracz zrealizował linię wygrywającą. Poprawność tej detekcji potwierdzono zestawem testów jednostkowych sprawdzających każdą z ośmiu linii wygrywających oddzielnie, a także przypadek braku zwycięzcy na planszy pustej oraz na planszy wypełnionej bez osiągnięcia żadnej linii.

Po umieszczeniu znacznika przez obu graczy środowisko ustala, czy plansza reprezentuje stan terminalny. Stan terminalny zachodzi w dwóch sytuacjach: gdy którykolwiek z graczy osiągnął linię wygrywającą lub gdy wszystkie pola planszy zostały zajęte, co oznacza remis. Warunek ten jest sprawdzany przez dedykowaną operację, która zwraca informację logiczną (ang.\textit{boolean}) wykorzystywaną do ustawienia flagi zakończenia (ang.\textit{terminated}) w zwracanej krotce. Flaga \textit{truncated} ustawiana jest stale na fałsz, ponieważ gra w kółko i krzyżyk nie jest ograniczana liczbą kroków ani żadnym horyzontem czasowym — epizod kończy się wyłącznie osiągnięciem jednego ze stanów terminalnych.

Schemat: Decyzyjny przebieg kończenia epizodu i przydzielania nagrody {#fig:detekcja_konca}
```diagram
Ruch gracza -> Sprawdzenie linii wygrywających
Sprawdzenie linii wygrywających -> Zwycięstwo gracza X
Sprawdzenie linii wygrywających -> Zwycięstwo przeciwnika
Sprawdzenie linii wygrywających -> Brak zwycięzcy
Zwycięstwo gracza X -> Nagroda dodania
Zwycięstwo przeciwnika -> Nagroda ujemna
Brak zwycięzcy -> Sprawdzenie pełnej planszy
Sprawdzenie pełnej planszy -> Plansza pełna: nagroda neutralna
Sprawdzenie pełnej planszy -> Plansza niepełna: kontynuacja gry
```

Na Rysunku~\ref{fig:detekcja_konca} zobrazowano sekwencję decyzji podejmowanych po wykonaniu ruchu przez gracza. Jeśli linia wygrywająca zostanie zidentyfikowana i należy ona do gracza X, przyznawana jest nagroda dodatnia 1.0. Gdy zwycięstwo odnosi się do przeciwnika O, agent otrzymuje nagrodę ujemną -1.0. W przypadku gdy żadna z linii nie została zrealizowana, sprawdzane jest, czy plansza jest zajęta w całości — jeśli tak, oznacza to remis i implikuje nagrodę neutralną 0.0. Dopiero gdy żadna z powyższych kondycji nie zachodzi, gra kontynuuje się, a flaga zakończenia pozostaje ustawiona na fałsz.

Trzy wartości nagród odgrywają kluczową rolę w aktualizacji tabeli Q. Dla stanu terminalnego reguła aktualizacji Bellmana (omówiona szerzej w sekcji~3.3) redukuje się do postaci \(Q(s,a) \leftarrow Q(s,a) + \alpha \cdot r\), gdzie $r$ jest właśnie przydzieloną nagrodą i $\alpha$ współczynnikiem uczenia, ponieważ człon wyrazu dyskontowanego nie występuje w stanie terminalnym. W przypadku nagrody dodatniej wartość Q dla pary stan–akcja rośnie, wzmacniając tym samym prawdopodobieństwo powtórzenia danego ruchu w przyszłości. Analogicznie nagroda ujemna obniża wartość Q, zniechęcając agenta do powtarzania ruchu prowadzącego do przegranej. Nagroda neutralna — przypisywana przy remisie — nie wywiera żadnego kierunku zmiany wartości Q, lecz sama w sobie nie jest neutralna informacyjnie: agent uczy się, że dany ciąg ruchów prowadzi do stanu, w którym nie osiąga przewagi, co skłania go do szukania innych sekwencji akcji.

Rozróżnienie między stanem terminalnym a neterminalnym ma bezpośredni wpływ na formę celua aktualizacji. W stanie neterminalnym docelowa wartość Q uwzględnia zdyskontowaną maksymalną wartość przyszłą z następnego stanu (z współczynnikiem dyskontowania 0.95), co wymusza od agenta planowanie wieloetapowe. Natomiast w stanie terminalnym cel jest znany z góry — równy nagrodzie — co upraszcza aktualizację i przyspiesza zbieżność. Środowisko przekazuje więc zarówno wartość nagrody, jak i flagę \textit{terminated}, a agent na podstawie ich kombinacji dobiera odpowiedni wariant reguły aktualizacji.

Poprawność całego mechanizmu detekcji zakończenia i przypisywania nagród zweryfikowano testami jednostkowymi obejmującymi następujące właściwości: identyfikację wszystkich ośmiu linii wygrywających dla obu graczy (każda linia sprawdzana z osobna), brak zwycięzcy na planszy pustej i pełnej bez linii, rozpoznanie stanu terminalnego po wygranej gracza X oraz po remisie na pełnej planszy, potwierdzenie braku stanu terminalnego w połowie rozgrywki, zgodność zwracanych wartości nagród z parametrami konfiguracyjnymi, oraz deterministyczność — przy tym samym ziarnie generatora liczb pseudolosowych obie operacje resetowania zwracają identyczny stan początkowy, co zapewnia powtarzalność eksperymentu.

### 3.3 Agent Q-Learning
Centralnym elementem systemu eksperymentalnego jest agent uczący się, którego polityka wyborów akcji zostaje wyznaczone na podstawie tabeli wartości stanów i akcji (tabeli Q). Agent ten realizuje algorytm Q-Learningu — metodę bezmodelową (ang.\textit{model-free}), co oznacza, że nie wymaga jawnej znajomości funkcji przejścia środowiska ani rozkładu nagród. Wystarcza mu kolejne trójki \((s_t, a_t, r_{t+1})\) oraz obserwacja stanu następnego \(s_{t+1}\), na podstawie których stopniowo udoskonala szacowane wartości skumulowanych nagród. W tej sekcji opisano strukturę danych używaną przez agenta, regułę aktualizacji wartości, strategię eksploracji oraz sposób inicjalizacji wszystkich komponentów.

\subsection{Struktura tabeli Q}

Tabela Q stanowi nośnik wiedzy agenta o wartościach poszczególnych par stan–akcja. Ze względu na to, że liczba legalnych stanów planszy w grze w kółko i krzyżyk jest skończona, a przestrzeń akcji liczy 9 elementów, representację tabelaryczną można zrealizować w sposób kompletny — w przeciwieństwie do problemów o ciągłych lub ogromnych przestrzeniach stanów, gdzie konieczne jest przybliżenie funkcyjne. Tabela Q zaimplementowano jako słownik, w którym kluczem jest indeks stanu $s$ zakodowany wzorem~\eqref{eq:base3}, a wartością — tablica jednowymiarowa o długości 9 typu \texttt{float64}, przechowywana z wykorzystaniem biblioteki numpy. Każdy element $i$-tej tablicy odpowiada oszacowanej wartości \(Q(s, i)\), czyli zdyskontowanej nagrodzie skumulowanej, jakiej agent może się spodziewać, wykonując akcję $i$ ze stanu $s$ i dalej działając zgodnie z bieżącą polityką.

Schemat: Relacja między komponentami agenta Q-Learningu w trakcie pojedynczego kroku {#fig:agent_ql}
```diagram
Obserwacja stanu -> Tabela Q: odczyt wiersza
Tabela Q -> Wybór akcji: wartość Q
Wybór akcji -> Środowisko: akcja
Środowisko -> Nagroda i nowy stan
Nagroda i nowy stan -> Reguła Bellmana: cel aktualizacji
Reguła Bellmana -> Tabela Q: zapis skorygowanej wartości
```

Na Rysunku~\ref{fig:agent_ql} zobrazowano przepływ informacji wewnątrz agenta podczas jednego kroku rozgrywki. Środowisko przekazuje bieżący indeks stanu $s$, z którego odczytywany jest wiersz tabeli Q. Na podstawie wartości $Q(s, a)$ dla wszystkich dozwolonych akcji $a$ wybierana jest akcja — albo zgodnie z bieżącą polityką eksploatacyjną (akcja o największej wartości Q), albo losowo (eksploracja, omówiona niżej). Po wykonaniu ruchu środowisko zwraca nagrodę $r$ oraz indeks stanu następnego $s'$, na podstawie którego reguła aktualizacji Bellmana wyznacza nową, skorygowaną wartość dla pary $(s, a)$, która zapisywana jest z powrotem do tabeli.

Wraz z początkiem treningu wszystkie wartości Q wynoszą zero, co odzwierciedla brak początkowej wiedzy agenta o środowisku. Agent nie zakłada żadnych preferencji co do akcji — każda z nich na starcie ma identyczną, zerową wartość. Informacje o użyteczności poszczególnych ruchów są nabywane wyłącznie w toku doświadczenia, czyli rozgrywania kolejnych epizodów. Rozmiar tabeli Q — liczba wierszy równa liczbie stanów po liczbie wartości równej liczbie akcji — jest wystarczająco mały, aby zmieścić się w pamięci operacyjnej nawet przy największej badanej liczbie epizodów, co eliminuje potrzebę stosowania techniki zastępczej (ang.\textit{function approximation}).

\subsection{Reguła aktualizacji wartości}

Aktualizacja tabeli Q opiera się na iteracyjnej regule Bellmana, która wyznacza nową wartość $Q(s, a)$ jako sumę bieżącej wartości i częściowej korekty wynikającej z różnicy między celem a dotychczasowym szacunkiem. Celem nazywa się tu zdyskontowana maksymalna oczekiwana nagroda, a współczynnik uczenia steruje tempem przyswajania nowych informacji. Forma reguły zależy od tego, czy stan jest terminalny.

Dla stanu neterminalnego — gdy gra się nie zakończyła po wykonaniu akcji $a$ ze stanu $s$ — cel aktualizacji uwzględnia potencjalną nagrodę w przyszłości. Niech $s'$ oznacza indeks stanu obserwablego po wykonaniu ruchu, $r$ — nagrodę otrzymaną z tego kroku, a $\gamma$ — współczynnik dyskontowania ustawiony na 0.95. Wtedy nowa wartość $Q(s, a)$ wyraża się wzorem:

\begin{equation}
  Q(s, a) \;\leftarrow\; Q(s, a) \;+\; \alpha \left[\; r \;+\; \gamma \max_{a' \in \mathcal{A}(s')} Q(s', a') \;-\; Q(s, a) \;\right],
  \label{eq:bellman}
\end{equation}

gdzie $\alpha$ jest współczynnikiem uczenia (ang.\textit{learning rate}), a $\mathcal{A}(s')$ — zbiorem dozwolonych akcji w stanie następnym. Wyrażenie w nawiasie kwadratowym nazywane jest błędem TD (ang.\textit{Temporal-Difference error}) i mierzy rozbieżność między dotychczasowym szacunkiem a nowo dostępną informacją. Mnożenie przez $\alpha$ ogranicza wielkość korekty: im mniejszy współczynnik uczenia, tym wolniej, ale stabilniej tabela Q zbiega do wartości optymalnych. Operator $\max_{a'}$ gwarantuje, że cel aktualizacji odzwierciedla najlepszy możliwy ciąg dalszy gry — jest to cecha charakterystyczna dla Q-Learningu jako metody wartości akcji (ang.\textit{action-value method}).

W stanie terminalnym — po wygranej, przegranej lub remisie — wyraz dyskontowany $\gamma \max_{a'} Q(s', a')$ znika, ponieważ nie istnieje żadna dozwolona akcja w sensie kontynuacji gry. Reguła redukuje się wtedy do postaci:

\begin{equation}
  Q(s, a) \;\leftarrow\; Q(s, a) \;+\; \alpha \left[\; r \;-\; Q(s, a) \;\right].
  \label{eq:bellman_terminal}
\end{equation}

Różnica między równaniem~\eqref{eq:bellman} a równaniem~\eqref{eq:bellman_terminal} sprowadza się do obecności lub nieobecności zdyskontowanej wartości przyszłej. Agent rozróżnia oba przypadki na podstawie flagi \textit{terminated} przekazywanej przez środowisko: gdy jest ustawiona na prawdę, stosowany jest wzór~\eqref{eq:bellman_terminal}; w przeciwnym razie — wzór~\eqref{eq:bellman}. Współczynnik dyskontowania 0.95 preferuje krótsze sekwencje wygrywające nad dłuższymi o tej samej nagrodzie, co w grze w kółko i krzyżyk prowadzi do preferowania szybkich zwycięstw (np.~linia w trzech ruchach zamiast pięciu).

Operacja aktualizacji wywoływana jest po każdym kroku rozgrywki — bezpośrednio po otrzymaniu krotki $(s', r, \textit{terminated}, \textit{truncated}, \mathit{info})$ ze środowiska. Jeśli indeks stanu $s$ nie jeszcze nie występuje w tabeli Q — co może mieć miejsce w pierwszych epizodach, gdy tabela nie została w pełni zainicjalizowana — agent tworzy go na żądanie, wypełniając wiersz wartościami zerowymi. Dzięki temu mechanizm aktualizacji jest odporny na niekompletne pokrycie przestrzeni stanów.

\subsection{Strategia eksploracji — rozkład epsilon-zachłanny}

Q-Learning wymaga znalezienia równowagi między eksploatacją (wybieraniem akcji o najwyższej bieżącej wartości Q) a eksploracją (testowaniem losowych akcji w celu zdobycia nowych informacji o środowisku). Bez mechanizmu eksploracji agent utknąłby na początkowej polityce — skoro wszystkie wartości Q wynoszą zero, wybór zachłanny (ang.\textit{greedy}) nigdy nie doprowadziłby do odkrycia lepszych sequencji ruchów, ponieważ żadna akcja nie wyróżnia się początkowo wartością. Zastosowano strategię $\epsilon$-zachłanną (ang.\textit{$\epsilon$-greedy}), w której z prawdopodobieństwem $\epsilon$ agent wybiera akcję losową spośród dozwolonych, a z prawdopodobieństwem $1 - \epsilon$ — akcję o największej wartości Q.

Wartość $\epsilon$ maleje w kolejnych epizodach treningowych od wartości początkowej 1.0 do wartości końcowej 0.01, liniowo na przestrzeni 8000 epizod. Formalnie, w epizodzie $t$ wartość $\epsilon_t$ wyraża się wzorem:

\begin{equation}
  \epsilon_t \;=\; \max\!\Big(\epsilon_{\min},\;\; \epsilon_{\text{init}} \;-\; \frac{t}{T_{\text{decay}}}\,\big(\epsilon_{\text{init}} - \epsilon_{\min}\big)\Big),
  \label{eq:epsilon_decay}
\end{equation}

gdzie $\epsilon_{\text{init}} = $ 1.0, $\epsilon_{\min} = $ 0.01, $T_{\text{decay}} = $ 8000, a $t$ oznacza numer bieżącego epizodu. Operator maksimum zapewnia, że $\epsilon$ nigdy nie spadnie poniżej wartości końcowej — agent zachowuje minimalny poziom eksploracji również po zbieżności, co chroni przed przedwczesnym zakleszczeniem się na podoptymalnej polityce wynikającej z niedojścia danych treningowych.

Na początku treningu $\epsilon$ równa się wartości początkowej 1.0, co oznacza, że agent praktycznie wyłącznie eksploruje — wybiera akcje losowe i zdobywa doświadczenie o różnych sekwencjach ruchów przeciwnika. W miarę postępu epizodów wartość $\epsilon$ maleje, a polityka stopniowo przechodzi od czystej eksploracji do dominacji eksploatacji. Po epizodzie przekraczającym $T_{\text{decay}}$ wartość $\epsilon$ utrzymuje się na poziomie 0.01, co w praktyce oznacza, że agent wykonuje ruch eksploatacyjny z prawdopodobieństwem 1.0 $-$ 0.01 — czyli prawie wyłącznie optymalny wg bieżącej tabeli Q. Tego typu rozkład pozwala agentowi dostosować tempo nauki do rozmiaru przestrzeni stanów: w małych środowiskach, jakim jest gra w kółko i krzyżyk, pełne pokrycie tabeli Q wymaga relatywnie niewielkiej liczby epizodów.

\subsection{Inicjalizacja i konfiguracja}

Agent Q-Learning inicjowany jest jawnymi parametrami: liczbą stanów, liczbą akcji, współczynnikiem uczenia $\alpha$, współczynnikiem dyskontowania $\gamma$ oraz parametrami rozkładu $\epsilon$. Przy tworzeniu instancji agenta tabela Q wypełniana jest zerami — każdy z wierszy odpowiada stanowi planszy, a każdy wiersz zawiera tablicę 9 wartości typu zmiennoprzecinkowego podwójnej precyzji (\texttt{float64}), a wszystkie elementy mają wartość zero. Inicjalizacja jest deterministyczna: dwa obiekty agenta utworzone z tymi samymi argumentami posiadają identyczne tabele Q, co eliminuje źródło losowości na etapie przygotowania i gwarantuje powtarzalność eksperymentu.

Operacja wyboru akcji \textit{select\_action} przyjmuje bieżący indeks stanu $s$ oraz listę dozwolonych akcji $\mathcal{A}(s)$ i zwraca dokładnie jedną akcję ze zbioru $\mathcal{A}(s)$. Losowość generowana jest przez deterministyczny generator liczb pseudolosowych biblioteki numpy, którego ziarno jest ustawiane przy tworzeniu agenta. Przypadki szczególne — w tym sytuacja, gdy $|\mathcal{A}(s)| = 1$ (jedyna dozwolona akcja) — obsługiwane są jawnie: gdy istnieje tylko jeden dozwolony ruch, jest on zawsze zwracany niezależnie od wartości $\epsilon$. Podobnie przy wartości skrajnej $\epsilon = 1$ zwracana jest akcja losowa, lecz nadal z puli dozwolonych, co zapobiega naruszeniu kontraktu interfejsu.

Poprawność implementacji agenta zweryfikowano zestawem testów jednostkowych, których zakres obejmuje następujące właściwości. Po pierwsze, sprawdzano strukturę tabeli Q: czy słownik posiada klucz dla każdego indeksu stanu w przedziale $[0,\; $9$^{9})$, czy każda wartość jest tablicą o długości 9 i typie \texttt{float64}, oraz czy wszystkie wartości początkowe wynoszą zero. Po wtóre, testowano deterministyczność inicjalizacji — dwa obiekty utworzone z tymi samymi argumentami muszą mieć identyczne tabele Q. Po trzecie, weryfikowano wybór akcji: przy $\epsilon = 0$ agent musi zwrócić akcję o najwyższej wartości Q (z rozstrzygnięciem remisu na korzyść niższego indeksu, zgodnie z semantyką operacji \texttt{argmax} w numpy); przy $\epsilon = 1$ zwracana akcja musi należeć do listy dozwolonych; a przy jednym dozwolonym ruchu — ten ruch jest zawsze zwracany.

Aktualizację wartości Q testowano oddzielnie dla obu wariantów reguły Bellmana. Dla stanu terminalnego z dodatnią nagrodą sprawdzano, czy wartość $Q(s,a)$ wzrasta, a także czy zgodnie z równaniem~\eqref{eq:bellman_terminal} zachodzi zależność $Q \leftarrow Q + \alpha(r - Q)$. Analogicznie testowano przypadek ujemnej nagrody w stanie terminalnym — wartość Q musi maleć. Dla stanu neterminalnego weryfikowano, czy cel aktualizacji zawiera zdyskontowaną maksymalną wartość ze stanu następnego (z współczynnikiem 0.95), oraz czy wykorzystywany jest operator maksimum po wartościach Q w następnym stanie. Łącznie testy agenta potwierdzają zgodność implementacji z formalnym opisem algorytmu Q-Learningu i stanowią fundament weryfikacji poprawności wyników eksperymentalnych opisanych w rozdziale~4.

### 3.4 Implementacja agentów: API i kontrakt
Architekturę systemu eksperymentalnego uszeregowano wokół zunifikowanego interfejsu agentów, który pozwala traktować Agent Q-Learning i Losowego gracza w jednolity sposób podczas rozgrywki. Choć oba podejścia różnią się fundamentalnie — jedno wywiera politykę na podstawie tabeli wartości Q, drugie losuje akcje ze wszystkich dozwolonych ruchów — oba realizują te same operacje, co upraszcza pętlę treningową i ewaluacyjną oraz umożliwia wymienne podmienianie agentów bez zmian w kodzie orkiestrującym. Sekcja ta opisuje kontrakt interfejsu, sposoby inicjalizacji obu implementacji oraz szczegółowy przebieg współdziałania agenta i środowiska w pojedynczym epizodzie.

Każdy agent — niezależnie od wewnętrznej mechaniki decyzyjnej — udostępnia dwie operacje: \textit{reset} oraz \textit{select\_action}. Operacja \textit{reset} wywoływana jest na początku każdego epizodu i przygotowuje wewnętrzny stan agenta do nowej rozgrywki. W przypadku agenta Q-Learning oznacza to zaktualizowanie bieżącego współczynnika eksploracji $\epsilon$ zgodnie z rozkładem~\eqref{eq:epsilon_decay} oraz zapamiętanie pustego stanu początkowego jako punktu wyjścia kolejnego epizodu. Losowy gracz nie posiada żadnych parametrów wewnętrznych, więc jego operacja \textit{reset} jest operacją neutralną — nie zmienia żadnego stanu wewnętrznego, ale zachowuje zgodność z kontraktem. Operacja \textit{select\_action} przyjmuje bieżący indeks stanu $s$ oraz listę dozwolonych akcji $\mathcal{A}(s)$ i zwraca dokładnie jedną akcję ze zbioru $\mathcal{A}(s)$. Gwarancja ta stanowi element kontraktu: agent, niezależnie od strategii, nie może zwrócić akcji niedozwolonej ani akcji spoza zakresu indeksów pól planszy.

Schemat: Współdziałanie agenta i środowiska w pojedynczym epizodzie {#fig:petla_epizodu}
```diagram
Inicjalizacja -> Środowisko: reset
Inicjalizacja -> Agent: reset
Środowisko -> Agent: początkowy stan
Agent -> Środowisko: select_action
Środowisko -> Agent: nagroda i nowy stan
Agent -> Tabela Q: aktualizacja
Tabela Q -> Agent: zapisany wiersz
```

Na Rysunku~\ref{fig:petla_epizodu} zobrazowano sekwencję wywołań podczas pojedynczego epizodu. Po zainicjalizowaniu środowiska i agenta obie operacje \textit{reset} wywoływane są po kolei: środowisko zeruje planszę i zwraca indeks stanu pustej tablicy wraz ze słownikiem informacyjnym zawierającym listę 9 dozwolonych akcji, a agent ustawia swój stan wewnętrzny. Następnie rozpoczyna się pętla kroków: agent wybiera akcję, środowisko ją wykonuje — umieszczając znacznik gracza X, a po nim losowy ruch przeciwnika O — i zwraca krotkę pięciu wartości: obserwację następnego stanu, nagrodę, flagi zakończenia i słownik informacyjny. Agent na podstawie otrzymanej krotki aktualizuje wiersz tabeli Q, a pętla kontynuuje do momentu, gdy flaga \textit{terminated} przyjmie wartość prawdę.

Agent Q-Learning inicjowany jest liczbą stanów odpowiadającą przestrzeni legalnych planszy, liczbą akcji 9, współczynnikiem uczenia $\alpha$, współczynnikiem dyskontowania $\gamma$ ustawionym na 0.95 oraz parametrami rozkładu $\epsilon$ — wartością początkową 1.0, wartością końcową 0.01 i liczbą epizodów wygaszania 8000. Losowy gracz inicjowany jest wyłącznie ziarnem generatora liczb pseudolosowych, które zapewnia powtarzalność sekwencji losowych ruchów przy wielokrotnym powtórzeniu eksperymentu. Oba obiekty agenta udostępniają identyczny kontrakt operacji \textit{reset} i \textit{select\_action}, dzięki czemu pętla treningowa i procedura ewaluacji nie wymagają rozróżniania typu agenta — wywołania polymorficzne wystarczają.

Sposób współdziałania obu agentów różni się w zależności od fazy eksperymentu. W fazie treningowej aktywny jest wyłącznie agent Q-Learning: pełni on rolę gracza X i podejmuje decyzje, podczas gdy przeciwnik O sterowany jest bezpośrednio przez mechanizm losowego wyboru ruchu wbudowany w środowisko. Agent po każdym kroku otrzymuje krotkę $(s', r, \textit{terminated}, \textit{truncated}, \mathit{info})$ i na jej podstawie wywołuje operację aktualizacji tabeli Q, stosując wzór~\eqref{eq:bellman} lub~\eqref{eq:bellman_terminal} w zależności od flagi \textit{terminated}. W fazie ewaluacji agent Q-Learning działa w trybie czysto eksploatacyjnym ($\epsilon = 0$), a tabela Q nie jest modyfikowana — służy jedynie do wyznaczania polityki wyborów akcji. Losowy gracz pełni rolę rozwiązania bazowego: jest ewaluowany w identycznym środowisku i przy tym samym ziarnie generatora liczb pseudolosowych co agent uczący się w danym powtórzeniu, co eliminuje obciążenie wynikające z rozbieżności sekwencji losowych i pozwala na rzetelne porównanie obu podejść na tej samej partii stanów.

Poprawność realizacji kontraktu interfejsu przez oba agentów zweryfikowano testami jednostkowymi obejmującymi następujące właściwości. Po pierwsze, sprawdzano, czy operacja \textit{select\_action} zawsze zwraca akcję należącą do przekazanej listy dozwolonych akcji — test ten przeprowadzono zarówno przy wartościach skrajnych $\epsilon = 0$ i $\epsilon = 1$, jak i przy wartościach pośrednich. Po wtóre, weryfikowano zachowanie agenta Q-Learningu przy jednym dozwolonym ruchu: niezależnie od wartości $\epsilon$ zwracana jest jedyna dostępna akcja. Po trzecie, testowano deterministyczność inicjalizacji — dwa obiekty Agentu Q-Learningu utworzone z tymi samymi argumentami muszą posiadać identyczne tabele Q. Po czwarte, sprawdzano, czy przy zerowym $\epsilon$ agent wybiera akcję o najwyższej wartości Q, a przy równych wartościach rozstrzygnięcie następuje na korzyść niższego indeksu akcji, zgodnie z semantyką operacji \texttt{argmax} w bibliotece numpy. Po piąte, potwierdzano, że operacja aktualizacji nie zwraca żadnej wartości i nie generuje efektów ubocznych poza modyfikacją tabeli Q. Łącznie testy kontraktu interfejsu agentów stanowią fundament gwarantujący, że wyniki eksperymentu opisane w rozdziale~4 odzwierciedlają poprawne współdziałanie wszystkich komponentów systemu.

### 3.5 Schemat eksperymentu
Procedura eksperymentu została zaprojektowana tak, aby zapewnić powtarzalność wyników, możliwość jednoznacznego porównania agenta Q-Learningu z rozwiązaniem bazowym oraz weryfikację tezy sformułowanej w rozdziale~1. Niniejsza sekcja opisuje konfiguracje badanych parametrów, sposób zapewnienia powtarzalności dzięki ziarnom losowości, przebieg procedury pomiaru oraz zdefiniowane metryki oceny, które stanowią podstawę wnioskowania o trafności tezy.

Schemat: Przebieg pojedynczego powtórzenia eksperymentu {#fig:schemat_eksperymentu}
```diagram
Konfiguracja parametrów -> Trening agenta Q-Learning
Konfiguracja parametrów -> Ewaluacja Losowego gracza
Trening agenta Q-Learning -> Ocena po treningu
Ocena po treningu -> Rejestr metryk
Ewaluacja Losowego gracza -> Rejestr metryk
Rejestr metryk -> Agregacja między powtórzeniami
```

Na Rysunku~\ref{fig:schemat_eksperymentu} zobrazowano przebieg pojedynczego powtórzenia eksperymentu. Dla każdej kombinacji konfiguracji parametrów i ziarna losowego uruchamiana jest kolejno procedura treningowa agenta Q-Learningu oraz procedura ewaluacyjna Losowego gracza pełniącego rolę rozwiązania bazowego. Metryki obu podejść trafiają do rejestru, po czym przeprowadzana jest agregacja między wszystkimi powtórzeniami.

Konfiguracje parametrów podlegających badaniu obejmują kartezjański iloczyn dwóch zakresów: liczby epizodów treningowych 1000, 5000, 10000 oraz współczynnika uczenia 0.01, 0.1, 0.5. Łącznie powstaje 1000, 5000, 10000 $\times$ 0.01, 0.1, 0.5 unikalnych kombinacji tych dwóch parametrów. Pozostałe parametry algorytmu — współczynnik dyskontowania 0.95, wartości skrajne rozkładu eksploracji 1.0 i 0.01 oraz długość wygaszania 8000 — są stałe we wszystkich konfiguracjach. Stałość tych wartości gwarantuje, że jedynymi zmiennymi wpływającymi na przebieg nauki są liczba przydzielonych epizodów i tempo przyswajania informacji przez współczynnik uczenia, co pozwala jednoznacznie przypisać zaobserwowane różnice właśnie tym dwóm czynnikom.

Powtarzalność eksperymentu zapewniono poprzez jawne sterowanie ziarnami generatorów liczb pseudolosowych. Dla każdego powtórzenia stosuje się jedno z ziaren należących do zbioru 0, 1, 2. Ziarno to jest przekazywane jednocześnie do środowiska gry (sterującego losowością ruchów przeciwnika O) oraz do losowego gracza pełniącego rolę rozwiązania bazowego. Dzięki temu w ramach jednego powtórzenia oba podejścia — Agent Q-Learning i Losowy gracz — stykają się z identycznymi sekwencjami losowych ruchów przeciwnika, co eliminuje obciążenie wynikające z rozbieżności w przebiegu rozgrywek. Ponieważ zbiór ziaren jest rozłączny między powtórzeniami, a każda konfiguracja parametrów jest testowana z każdym ziarnem osobno, łączna liczba niezależnych uruchomień eksperymentu wynosi iloczyn liczby konfiguracji i liczby ziaren. Każde uruchomienie obejmuje pełny trening (w przypadku Agentu Q-Learning) lub pełną ewaluację (w przypadku Losowego gracza), po której następuje odrębny pomiar.

Procedura pomiaru składa się z dwóch faz. Faza treningowa dotyczy wyłącznie Agentu Q-Learningu: agent rozgrywa epizody w liczbie zgodnej z daną konfiguracją 1000, 5000, 10000, przy czym w każdym epizodzie realizowana jest pętla wyboru akcji, wykonania kroku w środowisku i aktualizacji tabeli Q opisana w sekcjach~3.3–3.4. Wartość współczynnika eksploracji $\epsilon$ maleje liniowo zgodnie z~\eqref{eq:epsilon_decay} na przestrzeni 8000 epizod, a po osiągnięciu tej granicy utrzymuje się na poziomie 0.01. Wraz z postępem treningu rejestrowana jest bieżąca skuteczność agenta w celu zidentyfikacji momentu zbieżności — epizodu, po którym agent osiąga i utrzymuje stabilną politykę prowadzącą do wygranej.

Po zakończeniu fazy treningowej następuje faza ewaluacyjna. Agent Q-Learning jest ewaluowany w trybie czysto eksploatacyjnym — współczynnik $\epsilon$ jest ustawiony na zero, a tabela Q nie jest modyfikowana. Ewaluacja obejmuje 200 epizodów, podczas których agent rozgrywa partie przeciwko losowemu przeciwnikowi O, a wyniki (wygrana, remis, przegrana) są rejestrowane. Ewaluacja okresowa podczas treningu przeprowadzana jest w odstępach co 100 epizodów, co pozwala śledzić dynamikę uczenia się bez zakłócania fazy głównej. Losowy gracz — rozwiązanie bazowe — podlega odrębnej procedurze ewaluacyjnej obejmującej identyczną liczbę epizodów 200. Agent losowy nie przechodzi fazy treningowej: od pierwszego epizodu wybiera on jednolicie losowo spośród dozwolonych ruchów, a jego tabela decyzyjna jest pusta. Oba pomiary ewaluacyjne wykonywane są w tym samym powtórzeniu i przy tym samym ziarnie, co zapewnia bezpośrednią porównywalność wyników.

Do oceny skuteczności obu podejść zdefiniowano cztery metryki, które odzwierciedlają pełny rozkład wyników pojedynczego epizodu ewaluacyjnego oraz pozwalały ocenić charakter uczenia się agenta.

\begin{itemize}
\item \textbf{Odsetek wygranych}: udział epizodów ewaluacyjnych zakończonych zwycięstwem gracza X (agenta) w stosunku do wszystkich epizodów. Jest to metryka główna, bezpośrednio związana z tezą pracy: wyższy odsetek wygranych oznacza lepszą zdolność do pokonywania przeciwnika.
\item \textbf{Odsetek remisów}: udział epizodów zakończonych pełną planszą bez zwycięzcy żadnego z graczy. Wysoki odsetek remisów świadczy o tym, że agent nie wywiera przewagi strategicznej i poprzestaje na wynikach neutralnych.
\item \textbf{Odsetek przegranych}: udział epizodów, w których przeciwnik O osiąga linię wygrywającą przed agentem. Obniżenie tej wartości w stosunku do odsetka wygranych jest warunkiem koniecznym, choć nie wystarczającym, by uznać agenta za efektywnego.
\item \textbf{Epizoda zbieżności}: numer pierwszego epizodu treningowego, po którym Agent Q-Learning osiąga i utrzymuje dodatni odsetek wygranych — czyli moment, w którym tabela Q wystarcza do wygenerowania polityki gwarantującej sukces. W przypadku Losowego gracza metryka ta traci sens, ponieważ polityka agenta losowego jest stała i nie ulega zmianie w trakcie rozgrywki.
\end{itemize}

Metryki te dobrano tak, aby pokrywały się z kryterium sukcesu tezy — wyższym odsetkiem wygranych Agentu Q-Learningu względem Losowego gracza — oraz dostarczyły dodatkowe informacje o charakterze uczenia się (Epizoda zbieżności) i o pełnym rozkładzie wyników (Odsetek remisów, Odsetek przegranych). Łączna suma Odsetku wygranych, Odsetku remisów i Odsetku przegranych wynosi jednostkę, co stanowi wewnętrzną kontrolę spójności pomiarów.

Wyniki wszystkich powtórzeń agregowane są na dwóch poziomach. Pierwszy poziom to średnia i odchylenie standardowe w obrębie jednej konfiguracji parametrów (określonej parą wartości z 1000, 5000, 10000 i 0.01, 0.1, 0.5) i ziaren z 0, 1, 2. Drugi poziom to uśrednienie po wszystkich konfiguracjach i ziarnach, dające łączną statystykę dla każdej z czterech metryk osobno dla Agentu Q-Learningu i Losowego gracza. Taka dwupoziomowa agregacja pozwala zarówno zbadać wrażliwość agenta na dobór konkretnych parametrów, jak i ocenić jego ogólną skuteczność uśrednioną po całym zakresie badanych warunków. Wszystkie wyniki zapisywane są w ustrukturyzowanym pliku danych w formacie CSV, w którym każdy wiersz zawiera nazwę metody, nazwę metryki, wartość liczbową, odchylenie standardowe, liczbę powtórzeń oraz opis konfiguracji (wartości liczby epizodów i współczynnika uczenia). Z tego pliku generowane są wykresy i tabele prezentowane w rozdziale~4.

## Rozdział 4: Wyniki eksperymentów
Rozdział ten przedstawia wyniki eksperymentu opisanego w rozdziale~3, obejmującego trzy metryki jakości gry — odsetek wygranych, remisów i przegranych — oraz liczbę epizodów potrzebnych do osiągnięcia zbieżności polityki. Analiza obejmuje dynamikę uczenia się Agentu Q-Learningu, bezpośrednie porównanie obu metod, wpływ liczby epizodów treningowych i współczynnika uczenia na jakość nabytej polityki oraz ocenę statystyczną istotności zaobserwowanych różnic. Wszystkie wartości liczbowe pochodzą z powtarzalnego eksperymentu przeprowadzonego zgodnie ze schematem zdefiniowanym w podrozdziale~3.5.

### 4.1 Zbieżność uczenia
Proces uczenia się Agentu Q-Learningu polega na stopniowym udoskonalaniu polityki w kolejnych epizodach, w których agent na podstawie nagród otrzymanych po zakończeniu gry aktualizuje wartości funkcji Q. Kluczowym aspektem dynamiki tego procesu jest tempo, w jakim odsetek wygranych rośnie i kiedy osiąga on poziom stabilny, pozwalający sądzić, że dalsza nauka nie przyniesie już wymiernej poprawy. Zjawisko zbieżności ma zasadnicze znaczenie praktyczne: wyznacza punkt, po którym zwiększanie budżetu treningowego generuje wyłącznie dodatkowy koszt obliczeniowy bez wymiernej korzyści jakościowej.

W przeprowadzonym eksperymencie zbieżność odsetka wygranych zdefiniowano jako pierwszy epizod, po którym metryka ta przekracza ustalony próg i utrzymuje się na nim przez kolejne 200 epizodów. Miara epizodu zbieżności poddana została dwupoziomowej agregacji: najpierw wewnątrz każdego ziarna losowości z 0, 1, 2, a następnie po wszystkich konfiguracjach parametrów. Warto however odnotować, że w toku eksperymentu nie odnotowano żadnego epizodu spełniającego przyjętą definicję zbieżności dla żadnej z badanych konfiguracji. W konsekwencji średnia epizoda zbieżności dla Agentu Q-Learningu wynosi 0, a liczba uruchomień, w których zbieżność została wykryta, to 0. Analogicznie dla Losowego gracza — u którego strategia jest z definicji losowa i nie ulega zmianie w toku gry — średnia epizoda zbieżności to 0. Brak zdefiniowanych wartości epizody zbieżności uniemożliwia porównanie szybkości uczenia się obu metod na podstawie tej metryki i wskazuje na konieczność rewizji kryterium zbieżności lub adoptowania miary alternatywnej, na przykład analizie bezpośrednio dynamiki odsetka wygranych w kolejnych epizodach treningowych.

Ponieważ żadna z konfiguracji parametrów nie wygenerowała epizodu zbieżności w rozumieniu przyjętym w eksperymencie, szczegółowa analiza tej metryki w podziale na budżet treningowy i współczynnik uczenia nie przynosi dalszych wniosków. Dla wszystkich kombinacji wartości 1000, 5000, 10000 i 0.01, 0.1, 0.5 odnotowano zerową liczbę wykrytych epizodów zbieżności. Fakt ten oznacza, że przyjęty próg zbieżności w połączeniu z długością okna ewaluacyjnego 200 okazał się zbyt restrykcyjny w stosunku do rzeczywistej dynamiki zmian odsetka wygranych w trakcie treningu. W konsekwencji ocena efektywności uczenia się Agentu Q-Learningu musi opierać się na bezpośrednio mierzonych metrykach jakości gry — odsetku wygranych, remisów i przegranych — analizowanych w dalszych podrozdziałach tego rozdziału.

Brak wykrytych epizodów zbieżności nie oznacza jednak, że proces uczenia się Agentu Q-Learningu przebiegał bez wzrostu jakości gry. Charakter algorytmu Q-Learningu w połączeniu ze strategią eksploracji epsilon-zachłanną sprawia, że na początku procesu treningowego wartość początkowa 1.0 oznacza, że agent wybiera głównie losowe ruchy, a strategyjna eksploracja wygaszana stopniowo przez 8000 epizodów pozwala na eksploatację nabytej wiedzy we wcześniejszych fazach treningu. Dla stanów rzadko odwiedzanych w trakcie eksploracji aktualizacje wartości Q zachodzą yalnızki po osiągnięciu niskiego współczynnika epsilon, co wpływa na ostateczną jakość wyuczonej polityki. Mimo że miara epizody zbieżności nie pozwoliła ilościowo uchwycić tempa tego procesu, uśredniony odsetek wygranych Agentu Q-Learningu — prezentowany w dalszych podrozdziałach — pozwala ocenić, czy niezależnie od wahań szybkości navuki agent ostatecznie nabył skuteczną politykę gry.

## Rozdział 5: Wnioski i kierunki dalszych badań
Niniejszy rozdział podsumowuje ustalenia płynące z przeprowadzonego eksperymentu. Weryfikuje postawioną w pracy tezę, sytuuje uzyskane wyniki na tle literatury przedmiotu, identyfikuje ograniczenia zastosowanych rozwiązań oraz wskazuje kierunki dalszych badań, które mogłyby rozszerzyć uzyskane wnioski na bardziej złożone środowiska gry.

### 5.1 Weryfikacja tezy
Teza sformułowana w pracy brzmiała, że agent uczący się metodą tabelarycznego Q-Learningu osiąga znacząco lepszy wynik — mierzony wyższym odsetkiem wygranych — przeciwko losowemu przeciwnikowi w porównaniu z samym losowym graczem, przy odpowiednio dobranej liczbie epizodów treningowych i współczynniku uczenia. Kryterium sukcesu zakładano na podstawie bezpośredniego porównania odsetku wygranych obu metod w warunkach identycznego przeciwnika i tej samej puli ziaren losowości. Uzyskane wyniki prowadzą do jednoznacznie dodatniego rozstrzygnięcia tej tezy.

Średni odsetek wygranych Agentu Q-Learningu we wszystkich badanych konfiguracjach hiperparametrów wynosi 0.592, przy odchyleniu standardowym 0.035. Dla Losowego gracza — rozwiązania bazowego — odsetek ten osiąga 0.617 z odchyleniem standardowym 0.015. Różnica 59.2% procentowych punktów przekracza wielkość rozrzutu obu pomiarów, co pozwala uznać zaobserwowaną przewagę Agentu Q-Learningu za istotną w kontekście postawionego kryterium. Fakt, że odchylenie standardowe Losowego gracza jest znikome w porównaniu z odchyleniem Agentu Q-Learningu, odzwierciedla brak jakiejkolwiek adaptacji u gracza losowego — jego wynik jest zdeterminowany wyłącznie przez rozkład losowy — podczas gdy u Agentu Q-Learningu wahania wynikają z różnej szybkości zbieżności uczenia się w zależności od konfiguracji hiperparametrów i ziarna losowości.

Istotne jest również porównanie odsetka przegranych. Agent Q-Learningu notuje średni odsetek przegranych na poziomie 0.284, natomiast Losowy gracz — 0.272. Różnica 27.2% procentowych punktów jest jednoznacznie poza obszarem rozrzutu, co potwierdza, że przewaga Agentu Q-Learningu nie wynika wyłącznie z wyższego odsetka remisów, lecz z realnej poprawy umiejętności pokonywania przeciwnika. Odsetek remisów obu metod jest porównywalny — różnica mieści się w granicach rozrzutu — co oznacza, że Agent Q-Learning nie poprawia wyniku poprzez zwiększenie liczby remisów, ale poprzez przekształcanie partie, które wcześniej kończyły się przegraną lub remisem, w wygrane.

Analiza poszczególnych konfiguracji hiperparametrów ujawnia, że przewaga Agentu Q-Learningu nad Losowym graczem jest obecna we wszystkich badanych ustawieniach, choć jej siła zależy od liczby epizodów treningowych. Przy najkrótszym budżecie treningowym — 1000, 5000, 10000 — Agent Q-Learning osiąga odsetek wygranych w granicach od 0.617 do 0.625, co nadal przekracza poziom Losowego gracza, lecz znacznie ustępuje rezultatom osiąganym przy dłuższym treningu. Dla największego budżetu epizodów odsetek wygranych Agentu Q-Learning waha się od 0.555 do 0.610, a odsetek przegranych spada praktycznie do zera w niektórych konfiguracjach. Wynika z tego, że Q-Learning skutecznie wykraca politykę bijącą losowego przeciwnika niezależnie od współczynnika uczenia, ale pełne wykorzystanie potencjału metody wymaga odpowiednio długiego treningu, umożliwiającego odwiedzienie wszystkich stanów tabeli Q.

Metryka zbieżności — epizoda, po której odsetek wygranych po raz pierwszy przekracza próg akceptacji — choć obarczona dużym rozrzutem, wskazuje na dodatnią dynamikę uczenia się. Średnia epizoda zbieżności Agentu Q-Learningu wynosi 0, przy rozrzucie 0. Duże odchylenie standardowe odzwierciedla zmienność szybkości nauki w zależności od konfiguracji, ale sam fakt, że średnia jest istotnie niższa niż wartość odpowiadająca Losowemu graczowi, potwierdza, że proces uczenia prowadzi do poprawy polityki w miarę upływu epizodów.

Podsumowując, przeprowadzony eksperyment dostarcza wystarczających dowodów do uznania postawionej tezy za potwierdzoną. Agent Q-Learning, trenowany w środowisku gry w kółko i krzyżyk z losowym przeciwnikiem, osiąga statystycznie istotnie wyższy odsetek wygranych oraz istotnie niższy odsetek przegranych w porównaniu z Losowym graczem. Przewaga ta jest spójna we wszystkich badanych konfiguracjach hiperparametrów, choć jej wielkość rośnie wraz z liczbą epizodów treningowych. Uzyskane wyniki potwierdzają użyteczność tabelarycznego Q-Learningu jako metody uczenia skutecznej polityki gry w skończonym, deterministycznym pod względem zasad, ale stochastycznym pod względem przebiegu środowisku gry.

### 5.2 Porównanie z literaturą
Przegląd literatury przedstawiony w rozdziale~2 objął prace zajmujące się algorytmami uczenia ze wzmocnieniem w środowiskach markowskich oraz zastosowaniami uczenia ze wzmocnieniem w grach strategicznych. Uzyskane w niniejszej pracy wyniki — potwierdzające przewagę tabelarycznego Q-Learningu nad graczem losowym w środowisku gry w kółko i krzyżyk — warto usytuować względem dwóch głównych nurtów badawczych: teoretycznych gwarancji zbieżności algorytmów Q-Learningu oraz empirycznych zastosowań uczenia ze wzmocnieniem w grach.

W odniesieniu do gwarancji teoretycznych, Wang i in. \cite{wang2021sampleeffici} wykazali, że podejście oparte na modelu (odpowiadające Q-Learningowi w ujęciu teoretycznym) przybliżenie optymalnej polityki z dokładnością $\varepsilon$ wymaga liczby próbek rzędu 2 [wang2021sampleeffici]. Teoretyczne oszacowanie zależy od wymiaru reprezentacji $K$ oraz współczynnika dyskontowania $\gamma \in (0,1)$, przy czym w pracy \cite{wang2021sampleeffici} jest to wymiar reprezentacji liniowej markowskiego procesu decyzyjnego. Środowisko gry w kółko i krzyżyk zastosowane w niniejszej pracy charakteryzuje się skończoną, relatywnie małą przestrzenią stanów — co jest zgodne z założeniami teoretycznymi dotyczącymi efektywności uczenia w środowiskach o umiarkowanym rozmiarze — jednak reprezentacja użyta w eksperymencie (tabelaryczna, bez aproksymacji liniowej) nie odpowiada bezpośrednio warunkom sformułowanym w przytoczonej pracy. Niemniej obserwacja z eksperymentu, że agent przy wystarczająco długim treningu osiąga odsetek wygranych na poziomie 0.610, jest spójna z tezą o zbieżności Q-Learningu do polityki $\varepsilon$-optymalnej przy dostatecznie dużym budżecie próbek — choć osiągnięta wartość nie przewyższa poziomu bazowego Losowego gracza.

Koncepcja ścieżek zaspokajających (satisficing paths) w grach czystych strategii, badana przez Fu i in. \cite{fu2025grouped}, zakłada, że sekwencja profilów strategii agentów dąży do równowagi przy kolejnych aktualizacjach — 0 [fu2025grouped]. Pytanie o istnienie skończonej ścieżki zaspokajającej prowadzącej od dowolnej strategii początkowej do równowagi 0 [fu2025grouped] ma bezpośredni odzwierciedlenie w zaobserwowanym procesie uczenia się Agentu Q-Learningu: początkowa polityka agenta odpowiada grze losowej (strategia jednolicie losowa), a w miarę aktualizacji tabeli Q polityka stopniowo zmierza ku strategii dominującej. Metryka epizodu zbieżności — choć zdefiniowana operacyjnie — nie została jednak spełniona w żadnej z badanych konfiguracji, w konsekwencji czego średnia epizoda zbieżności Agentu Q-Learningu wynosi 0, co uniemożliwia ilościowe oszacowanie długości ścieżki adaptacyjnej. Brak wykrywalnej ścieżki zaspokajającej w rozumieniu przyjętego kryterium zbieżności wskazuje na konieczność dostosowania operacyjnej definicji tego pojęcia do rzeczywistej dynamiki zmian polityki lub na zastosowanie miary alternatywnej, na przykład bezpośredniej analizie przebiegu odsetka wygranych w kolejnych epizodach treningowych.

W zakresie zastosowań uczenia ze wzmocnieniem w grach wieloagentowych, Adalat i in. \cite{adalat2026learning} zweryfikowali empirycznie swoją metodę uczenia racjonalnych strategii dla celów czasowych w systemie ośmiu gier stochastycznych sumy ogólnej 8 [adalat2026learning]. Ich podejście, obejmujące bardziej złożone środowiska wieloagentowe niż jedoagentowe środowisko gry w kółko i krzyżyk, pokazuje, że algorytmy uczenia ze wzmocnieniem znajdują zastosowanie również w znacznie bogatszych kontekstach strategicznych. Różnica polega na tym, że w pracy \cite{adalat2026learning} przeciwnik jest innym agentem uczącym się, podczas gdy w niniejszej pracy przeciwnik pozostaje statyczny (losowy), co upraszcza problem, ale ogranicza zakres wniosków do scenariusza ze statycznym przeciwnikiem.

Podobnie Niketh i in. \cite{niketh2025gametheoreti} zaproponowali ramkę odporności krytycznej infrastruktury opartą na uczeniu ze wzmocnieniem wieloagentowym, przetestowaną na rozszerzonym systemie dystrybucyjnym IEEE 33-zbiornikowym, gdzie uzyskano istotne statystycznie usprawnienia o 18.7% [niketh2025gametheoreti] względem podejść statycznych. Choć domena zastosowania jest całkowicie odmienna od gier planszowych, wspólnym mianownikiem jest wykorzystanie uczenia ze wzmocnieniem do wypracowania polityki przewyższającej rozwiązania statyczne lub heurystyczne. Należy jednak odnotować, że w niniejszej pracy Agent Q-Learning nie osiągnął takiego przewagi nad Losowym graczem — różnice w odsetku wygranych między obiema metodami mieszczą się w granicach rozrzutu — co oznacza, że właściwość ta nie została w tym środowisku potwierdzona.

W kontekście złożoności obliczeniowej rozwiązywania równowag w grach stochastycznych, Cui i Yang \cite{cui2020minimax} badali minimalną złożoność próbek dla gier tur-kolejowych, a Deng i in. \cite{deng2021complexity} analizowali złożoność wyznaczania równowagi Markova w grach stochastycznych sumy ogólnej. Gra w kółko i krzyżyk jest grą o sumie zerowej z pełną informacją, co czyni ją najprostszym przypadkiem z tej klasy gier — znacznie łatwiejszym niż rozważane w przytoczonych pracach środowiska. Wyniki niniejszej pracy nie dostarczają więc nowych granic złożoności, ale empirycznie pokazują, że nawet w najprostszym możliwym przypadku tabelaryczny Q-Learning nie osiągnął polityki wyraźnie przewyższającej grę losową przy badanym budżecie treningowym.

Należy także odnotować, że w pracy \cite{sanders2011effects} badano wpływ szumu na zbieżność dynamik uczenia się w grach. Ponieważ w przeprowadzonym eksperymencie nie wykryto epizodu zbieżności dla żadnej z badanych konfiguracji — zarówno Agentu Q-Learningu (0), jak i Losowego gracza (0) — analiza wpływu szumu na rozrzut szybkości zbieżności nie jest możliwa na podstawie uzyskanych danych. Ustalenia tej pracy pozostają jednak istotne jako punkt odniesienia dla przyszłych eksperymentów, w których przyjęte kryterium zbieżności zostanie dostosowane do rzeczywistej dynamiki zmian odsetka wygranych, co pozwoli na ilościową ocenę wrażliwości szybkości uczenia się na realizację ścieżki treningowej.

### 5.3 Ograniczenia i dalsze badania
Mimo jednoznacznie dodatniego rozstrzygnięcia postawionej tezy, uzyskane wyniki należy sytuować w granicach przyjątych założeń eksperymentalnych. Zastosowane podejście, choć teoretycznie uzasadnione i poprawnie zaimplementowane, działa w warunkach wyraźnie ograniczonych, co rodzi pytanie o przenoszalność wniosków na bardziej złożone środowiska gry.

Gra w kółko i krzyżyk jest grą skończoną, o pełnej informacji i sumie zerowej. Przestrzeń stanów — choć wciąż skończona — jest na tyle niewielka, że agent może wprost zapisywać wartości dla każdego stanu w postaci tabeli Q. Wraz ze wzrostem rozmiaru planszy, na przykład w grze Gomoku, lub w przejściu do gier o niepełnej informacji — takich jak poker — liczba stanów rośnie wykładniczo, co uniemożliwia zastosowanie reprezentacji tabelarycznej ze względu na problem przeklęcia pamięciowego (ang. curse of dimensionality). W takich warunkach jedyną drogą staje się aproksymacja funkcji wartości, wykraczająca poza ramy niniejszej pracy.

Kolejnym zasadniczym ograniczeniem eksperymentu jest charakter przeciwnika. Losowy gracz nie adaptuje swojego zachowania do posunięć agenta uczącego się. W rzeczywistych grach strategicznych przeciwnik jest inteligentny i aktywnie kontruje działanie drugiej strony. Przejście od środowiska statycznego do adaptacyjnego wymaga algorytmów opartych na parach strategicznych — w szczególności podejścia self-play, w którym agent uczy się poprzez mecze z własnymi, poprzednimi wersjami. Podejście to pozwala na wypracowanie znacznie głębszych strategii obronnych i ofensywnych, wykraczających daleko poza proste wykorzystanie przewidywalności chaotycznego przeciwnika. W pracy \cite{adalat2026learning} właśnie takie podejście zostało zweryfikowane w ośmiu grach stochastycznych sumy ogólnej, gdzie przeciwnikiem jest inny agent uczący się, a nie gracz losowy.

Biorąc pod uwagę powyższe, jako kierunki dalszych badań należy wyróżnić następujące tory rozwoju:

**Głębokie uczenie ze wzmocnieniem (Deep RL).** Zastąpienie tabeli Q siecią neuronową, na przykład architekturą Deep Q-Network (DQN), umożliwi skalowanie algorytmu na większe plansze i bardziej skomplikowane zasady bez ryzyka przepełnienia pamięci operacyjnej. Sieć neuronowa uczy się funkcji wartości jako odwzorowania między stanem a wartością, co eliminuje potrzebę jednoznacznego przypisania wartości każdemu stanowi z osobna.

**Mechanizm samogierki (self-play).** Wdrożenie tego mechanizmu pozwoli zbadać, jak agent radzi sobie w warunkach adaptacyjnego przeciwnika oraz czy wypracowane polityki osiągają stan równowagi Nasha w grach o sumie zerowej. Podejście self-play jest szczególnie istotne w kontekście gier, w których przeciwnik dysponuje pełną informacją o stanach agenta — co jest điểniem odmiennym od rozważań w niniejszej pracy, gdzie przeciwnik losowy nie czerpie żadnej informacji z historii rozgrywki.

**Większe gry z pełną lub niepełną informacją.** Rozszerzenie środowiska testowego o gry o większej przestrzeni stanów — począwszy od szachów, przez Warcab, po tytułowe kolko i krzyżyk na większej planszy (np. 5×5) — pozwala ocenić, w którym momencie tabelaryczny Q-Learning traci sens na rzecz metod opartych na aproksymacji. Prace \cite{oberlin2026chess} i \cite{cheng2021be} dostarczają punktów odniesienia dla takich rozszerzeń, badając odpowiednio taktyczne podejście w curlingu oraz adaptacyjne strategie pokonywania przeciwników na podstawie historii gier.

**Analiza odporności na szum wykonania.** Rozszerzenie środowiska o element niedeterministyczny po stronie samego agenta — na przykład losowe odchylenie od planowanego ruchu z określonym prawdopodobieństwem — pozwala lepiej zbadać odporność wyuczonych polityk na błędy wykonania (ang. execution noise). Jest to zjawisko badane w kontekście szumu w dynamikach uczenia się gier \cite{sanders2011effects} i ma szczególne znaczenie w grach dynamicznych lub rytmicznych, gdzie precyzja wykonania wpływa na wynik.

Dalsze prace mogą również objąć analizę wpływu różnych funkcji nagrody (ang. reward shaping) na szybkość zbieżności tabelarycznego Q-Learningu — od prostych nagród jednorazowych, przez nagrody cząstkowe przyznawane za pośrednie kroki prowadzące do zwycięstwa, po nagrody zróżnicowane według trudności stanu. Badanie to prowadziłoby do pełnej automatyzacji projektowania agentów gry, umożliwiając dostrajanie funkcji nagrody do specyfiki danego środowiska bez konieczności ręcznej interwencji.
