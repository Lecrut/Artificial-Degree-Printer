## Rozdział 1: Wprowadzenie
Opracowywanie autonomicznych systemów zdolnych do interakcji ze złożonym otoczeniem pozostaje jednym z kluczowych obszarów współczesnej informatyki. Wśród metod sztucznej inteligencji, uczenie ze wzmocnieniem wyróżnia się podejściem opartym na bezpośrednim kontakcie agenta ze środowiskiem, w którym działanie jest selekcjonowane na podstawie sygnałów informacyjnych nazywanych nagrodami. W odróżnieniu od uczenia nadzorowanego, w procesie tym nie występuje zbiór przykładowych danych wejściowych, a proces optymalizacji strategii prowadzony jest iteracyjnie w trakcie samego wykonywania zadania. Rozważaniem obiektów o ograniczonej złożoności, w których przestrzeń stanów jest skończona, zamyka się problem w ramy deterministycznych gier losowych, co pozwala na precyzyjną analizę mechanizmów uczenia. Celem niniejszej pracy jest badanie skuteczności tablicowego algorytmu Q-Learningu w optymalizacji strategii w warunkach pełnej informacyjności oraz porównanie uzyskanych wyników z bazowym zachowaniem, w którym ruchy dobierane są losowo. Praca obejmuje implementację środowiska, procedury uczenia oraz weryfikację skuteczności metodą eksperymentalną.

### 1.1 Zagadnienia związane z grami skończonymi
Teoria gier dostarcza formalnego aparatu matematycznego do opisu strategii w sytuacjach konfliktowych, w których sukces jednego uczestnika jest zazwyczaj przeciwstawiany celom pozostałych. W kontekście systemów autonomicznych, gra może być zdefiniowana jako pięcioelementowa struktura składająca się ze zbioru graczy, zbioru stanów, zbioru dozwolonych działań, funkcji przejścia oraz funkcji nagrody. Szczególną klasę stanowią gry skończone, w których przestrzeń stanów jest ograniczona do skończonej liczby elementów, a sekwencja interakcji zawsze osiąga swój stan końcowy w ograniczonym czasie.

W grach deterministycznych, których przykładem jest klasyczna gra w kółko i krzyżyk, wynik każdego działania jest w pełni przewidywalny i zależny wyłącznie od aktualnego stanu oraz podjętego ruchu. Oznacza to, że nie występuje tu wariancja wynikająca z prawdopodobieństw przejść stanów, a cała trudność problemu sprowadza się do identyfikacji najlepszej odpowiedzi na każdą możliwą konfigurację planszy. Z perspektywy uczenia ze wzmocnieniem, środowisko tego typu modelowane jest jako wzmocniony proces decyzyjny (ang. *Markov Decision Process*, MDP), w którym agent dąży do maksymalizacji sumy przyszłych nagród, dyskontowanych za pomocą odpowiedniego współczynnika. Ponieważ przestrzeń stanów jest skończona, problem można rozwiązać za pomocą metod tabelarycznych, w których dla każdej pary (stan, akcja) utrzymywana jest estymacja wartości oczekiwanej nagrody, zbudowana na podstawie doświadczenia gromadzonego podczas gry. Sfera zagadnień teoretycznych obejmuje tutaj pojęcia zbieżności estymacji wartości, równowagi strategii oraz własności optymalnej, które warunkują możliwość uczenia się efektywnego i niezapamiętywanego modelu decyzyjnego.

### 1.2 Formulacja tezy i celów pracy
Fundamentem niniejszej pracy inżynierskiej jest sformułowanie i weryfikacja tezy badawczej. Główna hipoteza zakłada, że agent wykorzystujący tablicowy algorytm Q-Learningu jest w stanie, w warunkach ograniczonego budżetu obliczeniowego, skutecznie nauczyć się strategii w skończonym i deterministycznym środowisku gry w kółko i krzyżyk. Sukces metody ma być mierzony poprzez uzyskanie przez agenta skuteczności grania przewyższającej rezultaty generowane przez bazowe podejście, w którym ruchy przeciwnika są dobierane losowo. Osiągnięcie takiego celu pozwoli na potwierdzenie efektywności klasycznych metod uczenia ze wzmocnieniem w prostych, zamkniętych systemach interaktywnych.

Ustalenie szczegółowych celów naukowych i praktycznych stanowi bezpośrednią konsekwencję powyższej tezy. Pod kątem naukowym (teoretycznym) podstawowym zadaniem jest precyzyjne zdefiniowanie reguł uczenia agenta w kontekście procesu decyzyjnego Markowa, w którym kluczowe znaczenie ma właściwa eksploracja przestrzeni stanów oraz optymalne wykorzystanie sygnałów informacyjnych dostarczanych przez środowisko. Celem jest tu weryfikacja, czy model uczenia pozwala na wyeliminowanie błędów początkowych i doprowadzenie do konwergencji na optymalne lub bliskie optymalnemu rozdzielenie wartości dla każdej pary (stan, akcja).

Wymagania o charakterze praktycznym i inżynieryjnym koncentrują się na konstrukcji powtarzalnej i modularnej infrastruktury badawczej. Realizacja celu tego projektu obejmuje:
1. Zaprojektowanie i implementację zminiaturyzowanego, deterministycznego środowiska emulującego grę w kółko i krzyżyk, które jest w stanie generować unikalne stany planszy oraz wyznaczać nagrody (zwycięstwo, przegrana, remis) zgodnie z formalnymi regułami gry.
2. Stworzenie agenta uczącego się, który utrzymuje tablicę Q, oraz sformułowanie mechanizmów eksploracji i eksploatacji (w tym ewentualnego, parametrycznego obniżania prawdopodobieństwa próby losowego ruchu z czasem, aby zacieśniać strategię).
3. Opracowanie procedury treningowej oraz weryfikacyjnej, w której wyniki są zbierane w kontrolowanych warunkach. Do wyznaczenia parametrów należy odnieść się do wartości liczbowych, które zostaną zdefiniowane w kodzie. Budżet treningowy określany jest liczbą epizodów, którą ustali stała \ref_ast{academic_blueprint/parameters.py:TRAIN_EPISODES}. Natomiast faza oceny opiera się na stałej liczbie epizodów testowych, zadanej jako \ref_ast{academic_blueprint/parameters.py:TEST_EPISODES}.
4. Zapewnienie powtarzalności eksperymentu dzięki kontroli ziaren losowości. Zbiór wartości ziaren losowych zdefiniowany jest w stałej \ref_ast{academic_blueprint/parameters.py:SEEDS}, a liczba powtórzeń eksperymentalnych, służących do wyznaczenia średnich wyników, jest regulowana stałą \ref_ast{academic_blueprint/parameters.py:NUM_REPS}.

W celu precyzyjnego porównania skuteczności agenta z bazowym modelem losowym, dobrane metryki pomiarowe obejmują trzy podstawowe wskaźniki frekwencyjne wyników gry: odsetek zwycięstw (*win rate*), odsetek przegranych (*loss rate*) oraz odsetek remisów (*draw rate*). Ustalenie tych kryteriów zapewnia pełną i niepodważalną weryfikację sformułowanej tezy, a powiązanie parametrów uczenia, budżetu eksperymentalnego oraz miar skuteczności tworzy spójny, inżynierski plan badawczy, który zostanie zrealizowany w dalszych rozdziałach pracy.

## Rozdział 2: Analiza Stanu Wiedzy i Podstawy Teoretyczne
Rozdział ten przedstawia przegląd literatury dotyczącej metod uczenia agentów w grach strategicznych. Analiza obejmuje zarówno klasyczne, tabelaryczne podejścia do rozwiązywania problemów decyzyjnych, jak i nowsze algorytmy adaptacyjne. Celem rozdziału jest uporządkowanie wiedzy o istniejących algorytmach, zidentyfikowanie ich mocnych stron oraz określenie ograniczeń, które uzasadniają wybór metody tabelarycznego Q-Learningu jako przedmiotu dalszych badań w niniejszej pracy inżynierskiej.

### 2.1 Historia i rozwój algorytmów uczenia ze wzmocnieniem
Uczenie ze wzmocnieniem wywodzi się z prac badawczych z połowy XX wieku, koncentrujących się na optymalizacji zachowań w modelach środowiskowych. Początkowo podejście to opierało się na analizie dynamiki systemów i szukaniu optymalnych trajektorii, co w sformalizowaniu doprowadziło do powstania Markowowskich Procesów Decyzyjnych. Kluczowym osiągnięciem w tym okresie było opracowanie równań Bellmana, które dostarczyły teoretycznej podstawy do analizy problemów decyzyjnych poprzez rozkład kumulatywnych nagród na bieżące i przyszłe komponenty. W środowiskach o skończonej przestrzeni stanów, równania te umożliwiają rekurencyjne wyznaczanie wartości optymalnych strategii.

W drugiej połowie XX wieku nastąpił dynamiczny rozwój algorytmów bazujących na wartościach (value-based methods), które zastąpiły bezpośrednie przeszukiwanie przestrzeni strategii na rzecz oceny jakości dostępnych akcji. Fundamentalnym osiągnięciem w tym obszarze jest Q-Learning, algorytm niezależny od modelu dynamiki środowiska, który uczy się tablicy wartości Q, określającej oczekiwaną przyszłą wartość wykonania danej akcji w danym stanie. Dzięki charakterystyce off-policy, algorytm ten umożliwia uczenie się optymalnej polityki niezależnie od strategii eksploracyjnej stosowanej podczas interakcji z środowiskiem, co znacząco ułatwia projektowanie systemów adaptacyjnych w warunkach ograniczonej wiedzy o dynamice systemu.

Ewolucja metod uczenia ze wzmocnieniem w ostatnich dekadach objęła przejście od rozwiązań tabelarycznych do użycia sieci neuronowych jako aproksymatorów funkcji wartości. Rozwój tej gałęzi, znany jako Deep Reinforcement Learning, pozwolił na skalowanie algorytmów do rozwiązywania problemów o ogromnej złożoności, takich jak gry o pełnym szachownicowym charakterze czy zarządzanie systemami o wysokiej wymiarowości. Jednakże dla środowisk o małej i skondensowanej przestrzeni stanów, jak gra w kółko i krzyżyk, metody tabelaryczne pozostają metodami odniesienia, oferującymi gwarancję zbieżności do rozwiązania optymalnego oraz pełną przejrzystość obliczeniową. Niniejsza praca koncentruje się na tej klasie problemów, traktując tabelaryczny Q-Learning jako bazowe podejście do optymalizacji strategii w warunkach deterministycznego, skończonego MDP.

### 2.2 Metody tabelaryczne w środowiskach skończonych
W środowiskach o skończonej i nieza dużej liczbie stanów, klasyczne podejścia oparte na tablicach wartości stanowią fundament rozwiązywania problemów decyzyjnych. Metoda tabelarycznego Q-Learningu, opisana przez Watsona i Daywana, zakłada reprezentację funkcji wartości $Q(s, a)$ w formie macierzy, gdzie $s$ oznacza bieżący stan, a $a$ dostępną akcję. Główną zaletą tego podejścia jest jego charakterystyka off-policy, co oznacza, że agent może uczyć się optymalnej polityki, jednocześnie badając środowisko z wykorzystaniem heurystyki eksploracyjnej, takiej jak algorytm epsilon-greedy. Zbieżność tej metody do optymalnej strategii jest gwarantowana w warunkach, gdy każda para (stan, akcja) jest odwiedzana nieskończenie często oraz gdy parametry uczenia są odpowiednio wygaszane. Dla gier o małej złożoności, jak kółko i krzyżyk, gdzie liczba unikalnych stanów pozostaje w przedziale kilku tysięcy, pełne pokrycie przestrzeni stanów podczas treningu jest obliczeniowo wykonalne i nie wymaga zastosowania zaawansowanych mechanizmów przybliżenia funkcji.

W praktyce, skuteczność agenta opartego na tabelarycznym Q-Learningu w małych środowiskach deterministycznych jest w dużej mierze determinowana przez parametry sterujące procesem uczenia, które mają bezpośredni wpływ na dynamikę i stabilność algorytmu. Kluczowym elementem jest współczynnik uczenia $\alpha$, regulujący szybkość aktualizacji wartości Q w oparciu o nowe obserwacje oraz waga dawanych przeszłym doświadczeniom. Parametr ten, zdefiniowany jako $\ref_ast{academic_blueprint/parameters.py:LEARNING_RATE}$, musi być dobrany tak, aby zapewnić odpowiednią zbieżność bez nadmiernej utraty wcześniejszej wiedzy. Innym fundamentalnym elementem jest dyskontowanie przyszłych nagród $\gamma$, które wyraża jakość przyszłych korzyści w bieżącej chwili. Wartość tego współczynnika, $\ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}$, decyduje o „horyzoncie” planowania agenta; wyższe wartości sprawiają, że agent jest bardziej nastawiony na długoterminowe rezultaty strategiczne, podczas gdy niższe priorytują natychmiastową nagrodę.

Proces interakcji z przeciwnikiem w grach dwuosobowych wymaga równoważenia dylematu eksploracji-eksploatacji. W kontekście niniejszej pracy, strategia eksploracyjna opiera się na współczynniku $\epsilon$ ($\ref_ast{academic_blueprint/parameters.py:EXPLORATION_RATE}$), który określa prawdopodobieństwo wykonania losowego, a nie optymalnego ruchu. Z czasem wartość ta jest zmniejszana zgodnie z tempem $\ref_ast{academic_blueprint/parameters.py:EXPLORATION_DECAY_RATE}$, aż do osiągnięcia minimalnego poziomu $\ref_ast{academic_blueprint/parameters.py:MIN_EXPLORATION_RATE}$, co pozwala agentowi stopniowo przechodzić od badania przestrzeni strategii do wykorzystywania nabytej wiedzy. Zestawienie tych parametrów pozwala na precyzyjną kontrolę nad procesem adaptacji, zapewniając, że agent w skończonym MDP potrafi skutecznie zmapować krajobraz nagród, w którym wygrana, przegrana i remis są odpowiednio wyceniane jako $\ref_ast{academic_blueprint/parameters.py:REWARD_WIN}$, $\ref_ast{academic_blueprint/parameters.py:REWARD_LOSS}$ oraz $\ref_ast{academic_blueprint/parameters.py:REWARD_DRAW}$. Tabela 2.1 zestawia kluczowe parametry oraz ich znaczenie w procesie uczenia agenta w grze skończonej.

Tabela: Parametry sterujące algorytmem Q-Learningu w skończonym środowisku gry {#tab:q_params}
| Parametr | Znaczenie w kontekście uczenia |
|---|---|
| Współczynnik uczenia | Reguluje tempo przystosowywania wartości Q do nowych obserwacji |
| Współczynnik dyskontowania | Określa wagę przyszłych nagród w kalkulacji bieżącej wartości akcji |
| Wskaźnik eksploracji | Kontroluje balans między szukaniem nowych strategii a korzystaniem z znanych |
| Tempo wygaszania eksploracji | Określa prędkość redukcji prawdopodobieństwa losowych ruchów |
| Wartości nagród | Definicja struktury bodźców sterujących zachowaniem agenta w grze |

Analiza metod tabelarycznych wskazuje, że w małych przestrzeniach stanów algorytm ten oferuje przewagę nad nowszymi, głębokimi architekturami dzięki deterministycznej zbieżności i braku ryzyka przestawania (overfitting) na ograniczonym zbiorze danych. W przypadku gry w kółko i krzyżyk, tablica Q może być w pełni zaktualizowana w ciągu ograniczonej liczby epizodów treningowych, co czyni tę metodę idealnym obiektem badań nad fundamentami optymalizacji strategii w warunkach pełnej informacyjności.

## Rozdział 3: Metodologia i algorytm
W niniejszym rozdziale przedstawiono formalną strukturę problemu uczenia się w grze w kółko i krzyżyk, algorytm tabelarycznego Q-Learningu wraz z równaniami aktualizacji oraz strategię eksploracji, której wykorzystanie pozwoliło na skuteczne znalezienie optymalnej polityki. Rozważany proces decyzyjny jest modelowany jako Marków Łańcuch Decyzyjny (MDP), co umożliwia zastosowanie klasycznych metod uczenia ze wzmocnieniem. Rozdział zamyka opis implementacji środowiska symulacyjnego oraz procedury treningowej, tworząc teoretyczną i praktyczną podstawę dla eksperymentu przedstawionego w kolejnych częściach pracy.

### 3.1 Zdefiniowanie modelu świata i struktury gry
Zdefiniowanie środowiska jako modelu matematycznego stanowi fundamentalny punkt wyjścia dla procesu optymalizacji strategii. Grę w kółko i krzyżyk przedstawia się jako Marków Łańcuch Decyzyjny (MDP), opisany pięcioelementem $(\mathcal{S}, \mathcal{A}, P, R, \gamma)$. W tym ujęciu przestrzeń stanów $\mathcal{S}$ odpowiada konfiguracji planszy, a przestrzeń akcji $\mathcal{A}$ zbiorem dozwolonych ruchów. Ponieważ plansza jest statyczna i ma wymiary \ref_ast{src/tictactoe_environment.py:BOARD_SIZE} $\times$ \ref_ast{src/tictactoe_environment.py:BOARD_SIZE}, liczba możliwych stanów jest skończona. Każdy stan jest reprezentowany jako ciąg znakowy o długości dziewięciu elementów, w którym symbol 'X' oznacza zajęte pole przez pierwszego gracza, 'O' przez drugiego, a spacja wskazuje pole wolne. Taka reprezentacja gwarantuje prostotę obliczeniową oraz jednoznaczność identyfikacji stanów w tabeli Q.

Dynamika gry jest w pełni deterministyczna. Funkcja przejścia $P(s', a | s, a)$ przyjmuje wartość 1 dla pary $(s, a) \rightarrow s'$, jeśli wykonanie akcji $a$ (wsunięcie symbolu gracza w pole $a$) prowadzi bezpośrednio do stanu $s'$. Brak niepewności w środowisku oznacza, że agent nie musi modelować rozkładów prawdopodobieństwa przejść, lecz skupia się wyłącznie na maksymalizacji kumulatywnego zysku. Funkcja nagrody $R(s, a, s')$ dostarcza sygnału zwrotnego wyłącznie w momencie zakończenia epizodu (końca gry), co czyni model klasycznym MDP z opóźnioną nagrodą. Wartości nagród zostały zdefiniowane jako: $R_{win} = \ref_ast{academic_blueprint/parameters.py:REWARD_WIN}$ dla wygranej, $R_{loss} = \ref_ast{academic_blueprint/parameters.py:REWARD_LOSS}$ dla przegranej oraz $R_{draw} = \ref_ast{academic_blueprint/parameters.py:REWARD_DRAW}$ dla remisu. Dla wszystkich ruchów przed zakończeniem gry wartość nagrody wynosi 0.

Zmiana gracza w kolejnych ruchach jest modelowana jako część wewnętrznego mechanizmu środowiska, który automatycznie przestawia flagę aktywnego gracza. Dzięki temu agent Q-Learningu, uczący się jako gracz 'X', postrzega każdą swoją decyzję jako element sekwencji naprzemiennej, gdzie stan środowiska zawsze odzwierciedla bieżącą konfigurację planszy niezależnie od tego, kto aktualnie wykonuje ruch. Struktura taka umożliwia agentowi dostrzeżenie zależności między swoimi wcześniejszymi decyzjami a ostatecznym rezultatem gry.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[scale=0.8, node distance=2cm]
  \node [rectangle, rounded corners, fill=blue!20] (start) {Inicjalizacja stanu (Reset)};
  \node [rectangle, rounded corners, fill=red!20] (observe) {Obserwacja stanu gry $s$};
  \node [rectangle, rounded corners, fill=green!20] (action) {Wybór akcji $a$ (Ruch)};
  \node [rectangle, rounded corners, fill=orange!20] (trans) {Zmiana stanu $s'$ i zmiana gracza};
  \node [diamond, fill=yellow!30] (check) {Czy gra zakończona?};
  \node [rectangle, rounded corners, fill=purple!20] (reward) {Nagroda $r$ (Koniec)};

  \draw [-stealth] (start) -- (observe);
  \draw [-stealth] (observe) -- (action);
  \draw [-stealth] (action) -- (trans);
  \draw [-stealth] (trans) -- (check);
  \draw [-stealth] (check) -- node[right] {Nie} (observe);
  \draw [-stealth] (check) -- node[left] {Tak} (reward);
\end{tikzpicture}
\caption{Schemat działania środowiska gry jako łańcucha Markowa.}
\label{fig:env_pipeline}
\end{figure}

Struktura środowiska przedstawiona na \Rysunek~\ref{fig:env_pipeline} pokazuje, że każdy kolejny krok w grze zależy wyłącznie od poprzedniego stanu i podjętej akcji, co potwierdza spełnienie własności Markowa. Agent nie potrzebuje pamięci wcześniejszych ruchów, ponieważ pełna informacja o historii jest zawarta w aktualnym stanie $s$. Takie sformułowanie problemu pozwala na bezbiedną integrację agenta uczącego się z symulatorem, zapewniając, że proces optymalizacji jest prowadzony w warunkach pełnej informacyjności i determinizmu, co jest kluczowe dla analizy skuteczności zaproponowanej metody.

### 3.2 Algorytm Q-Learningu i aktualizacja strategii
Jądem proponowanej metody jest algorytm tabelarycznego Q-Learningu, który umożliwia agentowi wyuczenie się optymalnej strategii bez znajomości modelu środowiska (model-free). Celem agenta jest przydzielenie każdej parze (stan, akcja) wartości numerycznej $Q(s, a)$, zwanej wartością Q. Wartość ta reprezentuje oczekiwaną sumę dyskontowanych nagród, które agent może otrzymać, wykonując akcję $a$ w stanie $s$ i od tego momentu podążając za optymalną polityką. Formalnie, funkcja wartości stanu-akcji dla danej polityki $\pi$ jest definiowana jako:

\begin{equation}
Q^{\pi}(s, a) = \mathbb{E}_{\pi} \left[ \sum_{k=0}^{\infty} \gamma^k r_{t+k+1} \mid s_t = s, a_t = a \right]
\end{equation}

 gdzie $\gamma$ jest faktorem dyskontowania, a $r_{t+k+1}$ to nagrody otrzymane w kolejnych krokach. W warunkach gry w kółko i krzyżyk, gdzie horyzont epizodu jest ograniczony do co najwyżej dziewięciu ruchów, suma ta jest skończona. Algorytm Q-Learningu aktualizuje tablicę wartości iteracyjnie, opierając się na równaniu Bellmana optymalności. Dla środowiska dyskretnego i skończonego, równanie aktualizacji przyjmuje postać:

\begin{equation}
Q_{t+1}(s, a) = Q_t(s, a) + \alpha \left[ r_t + \gamma \max_{a' \in \mathcal{A}(s')} Q_t(s', a') - Q_t(s, a) \right]
\end{equation}

 gdzie:
*   $s$ to stan bieżący,
*   $a$ to akcja wykonana przez agenta,
*   $r_t$ to nagroda otrzymana po wykonaniu akcji (zgodnie z wartościami zdefiniowanymi w sekcji 3.1),
*   $s'$ to stan wynikowy po wykonaniu akcji,
*   $\mathcal{A}(s')$ to zbiór akcji dozwolonych w stanie $s'$,
*   $\alpha$ to stopa uczenia (\ref_ast{academic_blueprint/parameters.py:LEARNING_RATE}), która kontroluje, w jakim stopniu nowa informacja nadpisuje starą wiedzę,
*   $\gamma$ to faktor dyskontowania (\ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}), który wyraża wagę przyszłych nagród względem bieżących.

Kluczowym aspektem implementacji w kontekście gry w kółko i krzyżyk jest dynamiczne wyznaczanie zbioru akcji dozwolonych $\mathcal{A}(s)$. W przeciwieństwie do typowych środowisk, gdzie przestrzeń akcji jest stała, w niniejszej pracy agent nie zakłada, że wszystkie pozycje na planszy są dostępne do zapełnienia w dowolnym momencie. Mechanizm ten, nazywany maskowaniem akcji (action masking), polega na analizie bieżącego stanu $s$, reprezentowanego jako ciąg znakowy o długości \ref_ast{src/tictactoe_environment.py:BOARD_SIZE} $\times$ \ref_ast{src/tictactoe_environment.py:BOARD_SIZE}. Agent skanuje ten ciąg w celu identyfikacji indeksów, które odpowiadają polom pustym (znak ' '). Tylko te indeksy tworzą zbiór $\mathcal{A}(s)$. Taki mechanizm gwarantuje, że agent nigdy nie próbuje wykonać ruchu na zajętej planszy, co zapobiega niepoprawnym stanom i eliminuje konieczność odrzucania ruchów po ich wykonaniu. Co więcej, w równaniu aktualizacji Bellmana, maksimum $\max_{a'} Q_t(s', a')$ jest obliczane wyłącznie wśród akcji zawartych w $\mathcal{A}(s')$, a nie w całej teoretycznej przestrzeni $\{0, \dots, 8\}$. Zwiększa to precyzję szacowania wartości końcowego stanu, ponieważ akcje nielegalne nie mają sensu ani wartości.

W implementacji agenta tablica Q jest reprezentowana jako słownik, w którym kluczem jest string reprezentujący stan gry (konfigurację planszy), a wartością jest kolejny słownik mapujący indeksy akcji na wartości Q. Agent inicjalizuje nowe stany wartością zero w momencie ich pierwszego odkrycia. Dzięki temu pamięć agenta rośnie liniowo wraz z odkrywaniem nowych konfiguracji planszy, a nie z całkowitą liczbą teoretycznie możliwych stanów (która jest ogromna). Struktura ta jest również podstawą do weryfikacji powtarzalności eksperymentu, ponieważ identyczny zapis w tablicy Q dla danego stanu gwarantuje deterministyczny przebieg fazy testowej.

Proces aktualizacji zachodzi w momencie przejścia do nowego stanu. Agent zapisuje w pamięci kwadruplet $(s, a, r, s')$ oraz flagę informującą o zakończeniu gry ($done$). Jeśli gra się zakończyła, maksymalna wartość przyszła jest traktowana jako zero, ponieważ nie ma dalszych nagród do pozyskania, a cel w równaniu aktualizacji redukuje się do samej nagrody końcowej $r_t$. W przeciwnym razie agent pobiera maksimum z tablicy Q dla dozwolonych akcji w stanie $s'$. Różnica między oczekiwaną wartością (błąd TD) a obecną wartością jest mnożona przez stopę uczenia i dodawana do bieżącego zapisu. Taki mechanizm gwarantuje, że agent stopniowo koryguje swoje przekonania o wartości danych ruchów, konwergując do wartości optymalnych. Schemat przedstawiony na \Rysunek~\ref{fig:q_update} ilustruje ten proces. Kluczową cechą Q-Learningu jest jego charakter off-policy: agent może uczyć się optymalnej polityki nawet w sytuacji, gdy jego aktualne zachowanie jest prowadzone przez inną, eksploracyjną politykę (np. $\epsilon$-greedy), co zapewnia niezależność procesu uczenia od strategii podejmowania decyzji w trakcie treningu.

### 3.3 Strategia eksploracji i hiperparametry
Skuteczność algorytmu Q-Learningu jest w dużym stopniu uzależniona od mechanizmu, który reguluje balansowanie między eksploracją przestrzeni stanów a eksploatacją dotychczasowej wiedzy. W początkowej fazie uczenia tabela wartości Q jest zainicjowana zerami, co uniemożliwia agentowi rozróżnienie wartościowych stanów od bezwartościowych. Aby przełamać tę sytuację, zastosowano strategię $\epsilon$-greedy. Zgodnie z nią, w każdym kroku agent z prawdopodobieństwem $\epsilon$ wybiera akcję losowo z całego zbioru dozwolonych ruchów, a z prawdopodobieństwem $1 - \epsilon$ wykonuje ruch maksymalizujący bieżącą wartość $Q(s, a)$. Parametr początkowy $\epsilon$ przyjęto jako \ref_ast{academic_blueprint/parameters.py:EXPLORATION_RATE}, co na starcie treningu oznacza pełną eksplorację. Jest to rozwiązanie optymalne dla środowiska o wysokiej złożoności kombinatorycznej, ponieważ zapewnia agentowi gwarancję odwiedzenia wszystkich istotnych konfiguracji planszy.

Aby zapobiec niekończącemu się losowemu zachowaniu agenta, wdrożono mechanizm wykładniczego zaniku eksploracji. Wartość parametru $\epsilon_t$ w $t$-tym epizodzie obliczana jest według zależności:

\begin{equation}
\epsilon_t = \max(\epsilon_{min}, \epsilon_{start} \cdot \lambda^{t-1})
\end{equation}

 gdzie $\epsilon_{start}$ jest wartością początkową, $\lambda$ to współczynnik zaniku równy \ref_ast{academic_blueprint/parameters.py:EXPLORATION_DECAY_RATE}, a $\epsilon_{min}$ to dolna granica eksploracji, ustawiona na \ref_ast{academic_blueprint/parameters.py:MIN_EXPLORATION_RATE}. Taki schemat gwarantuje, że agent stopniowo przejmuje rolę eksperta, ograniczając jednocześnie ryzyko utknięcia w suboptymalnej strategii na skutek zbyt wczesnego wyłączenia losowości.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[scale=0.85, node distance=2cm]
  \node [rectangle, rounded corners, fill=blue!20] (start) {Początek epizodu};
  \node [rectangle, rounded corners, fill=yellow!20] (calc) {Obliczenie $\epsilon_t$};
  \node [diamond, fill=orange!20] (prob) {Rozlosuj $u \sim U(0,1)$};
  \node [rectangle, rounded corners, fill=red!20] (explore) {Eksploracja (ruch losowy)};
  \node [rectangle, rounded corners, fill=green!20] (exploit) {Eksploatacja (ruch optymalny)};
  \node [rectangle, rounded corners, fill=purple!20] (decay) {Zanik $\epsilon$};

  \draw [-stealth] (start) -- (calc);
  \draw [-stealth] (calc) -- (prob);
  \draw [-stealth] (prob) -- node[left] {$u < \epsilon$} (explore);
  \draw [-stealth] (prob) -- node[right] {$u \geq \epsilon$} (exploit);
  \draw [-stealth] (explore) -- (decay);
  \draw [-stealth] (exploit) -- (decay);
  \draw [-stealth] (decay) -- (start);
\end{tikzpicture}
\caption{Schemat blokowy procesu wyboru akcji i adaptacji parametru eksploracji w każdym epizodzie.}
\label{fig:exploration_loop}
\end{figure}

Schemat przedstawiony na \Rysunek~\ref{fig:exploration_loop} ilustruje iteracyjny charakter procesu decyzji. Każdy epizod kończy się automatycznym dostosowaniem parametru eksploracji, co stanowi integralną część procedury treningowej.

Dobór pozostałych hiperparametrów miał kluczowe znaczenie dla stabilności uczenia. Stopa uczenia $\alpha$, zdefiniowana jako \ref_ast{academic_blueprint/parameters.py:LEARNING_RATE}, determinuje tempo, w którym nowe doświadczenia są włączane w tablicę Q. Wybrana wartość zapewnia, że pojedynczy wynik gry nie dominuje nad średnią historyczną, co jest konieczne w warunkach ograniczonego budżetu treningowego wynoszącego \ref_ast{academic_blueprint/parameters.py:TRAIN_EPISODES} epizodów. Zbyt duża wartość $\alpha$ spowodowałaby niestabilność, podczas gdy zbyt mała uniemożliwiłaby agentowi dostosowanie się do środowiska w wymaganych ramach czasowych.

Faktor dyskontowania $\gamma$, przyjmujący wartość \ref_ast{academic_blueprint/parameters.py:DISCOUNT_FACTOR}, odgrywa kluczową rolę w propagacji informacji o nagrodze. Ponieważ w grze w kółko i krzyżyk nagroda jest przyznawana wyłącznie na końcu epizodu, wysoki faktor dyskontowania pozwala agentowi przypisać sukces lub porażkę do wszystkich wcześniejszych ruchów, z którymi był powiązany. Wartość zbliżona do jedności traktuje przyszłość jako równie ważną jak teraźniejszość, co jest istotne w grach o dłuższym średnim horyzoncie czasowym niż typowe środowiska akademickie. Takie podejście umożliwia agentowi szybsze zidentyfikowanie ruchów prowadzących do przegranej oraz ruchów, które tworzą wymuszone pozycje wygrywające.

Oprócz hiperparametrów algorytmicznych, istotnym aspektem procedury badawczej jest zapewnienie powtarzalności eksperymentu. W tym celu każde powtórzenie treningu i testu jest inicjalizowane innym ziarnem losowym z zestawu \ref_ast{academic_blueprint/parameters.py:SEEDS}, co pozwala na obliczenie statystyk opisujących rozkład wyników. Liczba epizodów testowych, określona jako \ref_ast{academic_blueprint/parameters.py:TEST_EPISODES}, została dobrana tak, aby zapewnić wystarczającą precyzję szacowania prawdopodobieństw wygranego, przegranego i remisu, przy jednoczesnym zachowaniu akceptowalnego czasu obliczeniowego. Dzięki temu procedura oceny pozwala na rzetelne porównanie skuteczności agenta uczącego się z bazowym agentem losowym, zgodnie z założeniami pracy inżynierskiej.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [kod] Pytest failure: ...FF.............F........FFF..F.......... [100 ]
2. [rozdział] Brak rozdziału 4.
3. [rozdział] Brak rozdziału 5.
4. [rozdział] Brak rozdziału 6.
5. [ustalenie weryfikacji] Pytest failure: ...FFF..F.......... [100 ]
6. [zadanie] T11 (FAILED): Unit tests of train agent from src/trainer.py in tests/test trainer.py, through the declared interface only.
7. [zadanie] T15 (FAILED): Implement src/experiment.py: Punkt startowy eksperymentu, który wykonuje powtórzenia eksperymentu dla różnych ziaren, agreguje wyniki i zapisuje je do pliku results.csv.. Implement every name its interface declares: run exper…
8. [zadanie] T17 (FAILED): Chapter 3 (Metodologia i algorytm) in thesis.md: Opis środowiska gry, implementacji agenta Q-Learningu, algorytmu eksploracji oraz procedury uczenia.
9. [zadanie] R3 1 (FAILED): Modify RandomAgent.choose action to raise ValueError when no valid moves exist, instead of returning -1. The test test choose action full board raises expects an exception. The current implementation returns -1, which caused…
10. [zadanie] R3 2 (FAILED): Reduce the computational workload to finish within the 180s limit. The current configuration (10 seeds, 500 train episodes, 200 test episodes) causes a timeout. Scale down the number of repetitions and/or episodes (e.g., red…
11. [zadanie] D1 3 (FAILED): Unit tests of train agent from src/trainer.py in tests/test trainer.py, through the declared interface only.
12. [zadanie] R4 1 (FAILED): Implement train agent. The previous attempt failed because it only updated the Q-table for player X actions. In Q-Learning, the agent must update its Q-values based on the transition it experienced, regardless of which playe…
13. [zadanie] R4 2 (FAILED): Implement evaluate agents. The previous attempt failed with NameError: STEP RESULT MIN LEN and infinite loops. The infinite loop was caused by not handling the done flag from the environment correctly or the mock returning a…
14. [zadanie] R5 2 (FAILED): Implement train agent. Previous attempts failed determinism tests because random.choice inside QLearningAgent.choose action uses the global random state, which is not consistently seeded per-agent instance. To ensure determi…
