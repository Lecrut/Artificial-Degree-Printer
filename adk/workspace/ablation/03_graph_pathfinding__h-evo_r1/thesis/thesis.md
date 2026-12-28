## Rozdział 1: Wprowadzenie
Poszukiwanie ścieżek na siatkach przestrzennych stanowi fundamentalny podproblem w wielu dziedzinach inżynierii i informatyki. Niezależnie od tego, czy chodzi o wyznaczanie trasy pojazdu autonomicznego w środowisku zabudowanym, wytyczanie kolejek ruchu w systemach logistycznych, planowanie obchodu przeszkód przez robota mobilnego czy generowanie zaciekle optymalnych tras w grach komputerowych — w każdym z tych przypadków konieczne jest znalezienie ścieżki łączącej węzeł startowy z węzłem docelowym w sieci połączeń obarczonej kosztami i ograniczeniami. Reprezentacja przestrzeni jako dwuwymiarowej siatki, na której komórekom przypisuje się koszt przejścia lub blokuje jako niedostępne, pozwala ujednolicić szereg rzeczywistych problemów planowania i uczynić je dostępnymi dla algorytmów grafowych. Mimo prostoty tej reprezentacji, efektywne rozwiązywanie zagadnienia ścieżki pozostaje wyzwaniem zarówno teoretycznym, jak i praktycznym.

### 1.1 Kontekst i motywacja
Wyznaczenie najkrótszej lub bliskiej najkrótszej ścieżki na siatce z przeszkodami pojawia się w szerokim wachlarzu zastosowań inżynierskich. W robotyce mobilnej planista ścieżki odpowiada za wyznaczenie sekwencji ruchów, której robot ma wykonać od punktu startu do celu, omijając przeszkody statyczne i dynamiczne. W planowaniu ruchu — od ruchu pieszego na obszarach miejskich po koordynację flot mobilnych robotów magazynowych — siatka dyskretna modeluje przestrzeń dostępną dla obiektów, a jakość wyznaczonej trasy wpływa bezpośrednio na czas dotarcia, zużycie energii i bezpieczeństwo operacji. W grach komputerowych i symulatorach interaktywnej rozgrywki wyszukiwanie ścieżki musi zaspokoić rygorystyczne ograniczenia czasowe: operacja planowania wykonywana w każdej klatce animacji powinna zakończyć się w ciągu kilku milisekund, co wyklucza stosowanie algorytmów o nadmiernej złożoności obliczeniowej.

Klasycznym rozwiązaniem zagadnienia ścieżki na grafie ważonym jest algorytm Dijkstry, który gwarantuje znalezienie ścieżki o minimalnym koszcie, lecz wymaga rozwiniecia wszystkich węzłów o koszcie nie większym niż koszt optymalnej ścieżki. W praktyce oznacza to przeszukiwanie coraz to większej części siatki wraz ze wzrostem jej rozmiaru i zbliżaniem się celu do granic obszaru startowego. W przypadkach, gdzie dostępna liczba zasobów obliczeniowych jest ograniczona — jak ma to miejsce w systemach wbudowanych robotów lub w grach wymagających responsywności w czasie rzeczywistym — pełna ekspansja przestrzeni wyszukiwania staje się niemożliwa lub niepożądana. Algorytm A*, rozszerzający Dijkstrę o heurystykę kierującą przeszukiwanie w stronę celu, pozwala ograniczyć liczbę rozwijanych węzłów kosztem ewentualnej suboptymalności znalezionej trasy. Poprzez skalowanie heurystyki współczynnikiem wagowym można sterować stopniem tego kompromisu: waga równa jeden daje algorytm gwarantująco optymalny, lecz wartość większa od jeden przyspiesza wyszukiwanie kosztem długości ścieżki. Wybór odpowiedniej wartości wagi oraz ocena rzeczywistego wpływu na optymalność i wydajność w różnych konfiguracjach siatek stanowią centralny problem niniejszego artykułu.

Siatka dwuwymiarowa z blokowadłymi komórkami i ośmioma dozwolonymi kierunkami ruchu — czterema prostymi i czterema diagonalnymi — wymaga uwzględnienia niejednorodnych kosztów przejścia. Ruch po przekątnej jest tańszy niż odpowiednik dwóch ruchów prostych, co implikuje zastosowanie metryki oktylowej jako heurystyki dopuszczalnej. Właściwe dobranie metryki i wagi jest kluczowe dla osiągnięcia pożądanej równowagi między szybkością a jakością rozwiązania. Artykuł ten podejmuje systematyczne badanie tego zagadnienia, porównując ważony algorytm A* z bazową implementacją algorytmu Dijkstry na seriach siatek o różnej wielkości, gęstości przeszkód i różnych wartościach wagi heurystyki.

### 1.3 Struktura artykułu
Artykuł został zorganitzowany w pięć rozdziałów, z których każdy realizuje odrębny cel w łańcuchu badawczym — od uwarunkowania problemu przez opis stanu wiedzy, metodologię, wyniki aż po wnioski.

Rozdział~2 przybliża fundamenty teoretyczne wykorzystywane w dalszej części pracy. Przedstawia algorytm Dijkstry wraz z jego złożonością i gwarancjami optymalności, a następnie algorytm A* jako rozszerzenie heurystyczne, ze szczególnym uwzględnieniem pojęcia dopuszczalności heurystyki oraz właściwości ważonego A*. Omówiona zostaje również metryka oktylowa jako funkcja prowadząca szacowanie kosztu dla siatek o ośmiu kierunkach ruchu.

Rozdział~3 opisuje metodologię eksperymentu: architekturę generatora siatek z przeszkodami, implementacje obu algorytmów oraz parametry badawcze — rozmiary siatek, gęstość przeszkód, wartości wagi heurystycznej oraz liczbę powtórzeń i ziaren losowości. Prezentowany jest protokół pomiaru, w tym sposób zbierania danych i zapewnienia powtarzalności badań.

Rozdział~4 zawiera wyniki eksperymentu zaprezentowane w postaci tabel i wykresów. Analiza obejmuje liczbę rozwiniętych węzłów przez oba algorytmy, koszt znalezionych ścieżek oraz współczynnik suboptymalności w zależności od badanych parametrów. Wyniki są konfrontowane z tezą sformułowaną w rozdziale~1.

Rozdział~5 formułuje wnioski wynikające z przeprowadzonych badań, wskazuje ograniczenia metodologii oraz proponuje kierunki dalszych badań, w tym rozszerzenie analizy o algorytmy heurystyczne adapted-domain oraz badanie wpływu struktury przeszkód na skuteczność przeszukiwania.

## Rozdział 2: Przegląd literatury i algorytmów
Planowanie ścieżek na siatkach z przeszkodami stanowi jeden z fundamentów sztucznej inteligencji i robotyki mobilnej. Wybór algorytmu przeszukiwania decyduje o równowadze między dokładnością znalezionej trasy a zasobami obliczeniowymi potrzebnymi do jej wyznaczenia. Niniejszy rozdział przybliża podstawowe algorytmy użyte w badaniu, metrykę oktylową oraz pojęcia dopuszczalności i ważenia heurystyki, tworząc teoretyczne podstawy dla porównania algorytmu Dijkstry i ważonego algorytmu A* przedstawionego w rozdziałach dalszych.

### 2.1 Algorytm Dijkstry na siatkach ośmierunkowych
Algorytm Dijkstry jest metodą znajdowania ścieżek o minimalnym koszcie w grafach ważonych, zaproponowaną po raz pierwszy w 1959~r. W kontekście planowania ścieżek na siatkach rozważa się siatkę dwuwymiarową z komórkami reprezentującymi przestrzenie albo swobodne, albo zablokowane przez przeszkody. W ujęciu ośmierunkowym każda komórka siatek łączy się z ośmioma sąsiadami: czterema w kierunkach prostych — północ, południe, wschód i zachód — oraz czterema ukośnymi — północny wschód, połnocny zachód, południowy wschód i południowy zachód. Taki model ruchu odzwierciedla swobodne przemieszczanie się jednostki w płaszczyźnie, w której obroty są dozwolone w pełnych krokach 45-stopniowych.

Kluczowym założeniem kosztowym jest asymetria między ruchami prostymi a ukośnymi. Przejście do sąsiada prostego kosztuje jednostkę, oznaczaną dalej jako $c_{\text{prosty}}$, natomiast ruch po przekątnej do sąsiada ukośnego kosztuje $c_{\text{ukośny}}$. W standardowej formulacji na siatkach jednorodnych, w których odległość euklidesowa między sąsiednimi komórkami prostymi wynosi~1 a między sąsiednimi komórkami ukośnymi wynosi $\sqrt{2}$, przyjmuje się:

\begin{equation}
c_{\text{prosty}} = 1, \qquad c_{\text{ukośny}} = \sqrt{2} \approx 1{,}4142\text{.}
\end{equation}

Warto zauważyć, że dwa kolejne kroki po przekątnej — w kierunkach prostopadłych do siebie, na przykład jeden krok na północny wschód i jeden na południowy wschód — prowadzą do tej samej pozycji co dwa kroki proste w kierunkach prostopadłych, ale ich łączny koszt $2\sqrt{2} \approx 2{,}8284$ przewyższa koszt dwóch kroków prostych, równy~2. Tabela~\ref{tab:porownanie_kosztow} zbiera te zależności w formie porównawczej, co pozwala ocenić, kiedy ruch ukośny jest ekonomicznie uzasadniony.

Tabela: Porównanie kosztów ruchów na siatce ośmierunkowej. {#tab:porownanie_kosztow}
| Typ kroku | Koszt | Odległość euklidesowa |
|---|---|---|
| prosty | 1 | 1 |
| ukośny | $\sqrt{2}$ | $\sqrt{2}$ |

Algorytm Dijkstry działa na zasadzie systematycznego rozszerzania węzłów w kolejności rosnącego kosztu dojścia od węzła startowego. Algorytm utrzymuje kolejkę priorytetową, w której każdy węzeł przechowywany jest wraz z jego dotychczasowym kosztem dojścia, nazywanym dalej $g(n)$. Na początku jedynym węzłem w kolejce jest węzeł startowy z $g = 0$. W każdym kroku z kolejki pobierany jest węzeł o najmniejszej wartości $g$ — węzeł ten zostaje rozwinięty, co oznacza, że jego sąsiedzi otrzymują jako swój koszt dojścia wartość $g$ tego węzła powiększoną o koszt krawędzi łączącej go z rozwijanym węzłem. Jeśli nowo wyznaczony koszt dojścia sąsiada jest mniejszy niż dotychczasowa rejestracja tego sąsiada, koszt ten jest aktualizowany i węzeł trafia do kolejki priorytetowej. Proces kończy się, gdy z kolejki pobierany jest węzeł będący celem; w tym momencie znana jest ścieżka o minimalnym koszcie.

Gwarancja optymalności algorytmu Dijkstry wynika z zachowania monotonności kosztów dojścia w kolejce priorytetowej. Ponieważ każdy koszt krawędzi na siatce jest nieujemny — krok prosty kosztuje $c_{\text{prosty}} = 1 > 0$, a krok ukośny $c_{\text{ukośny}} = \sqrt{2} > 0$ — pierwszy raz wyłonięty z kolejki węzeł docelowy musi mieć koszt mniejszy lub równy kosztowi dowolnej innej ścieżki do tego węzła. W praktyce oznacza to, że algorytm Dijkstry na siatce ośmierunkowej znajduje ścieżkę o minimalnym możliwym koszcie, niezależnie od rozmieszczenia przeszkód na siatce.

Złożoność czasowa algorytmu Dijkstry zależy od strategii realizacji kolejki priorytetowej. Przy użyciu kopiec binarnego (ang.\ binary heap) oraz odwracalnej struktury pomocniczej dla Operacji DecreaseKey złożoność wynosi:

\begin{equation}
\mathcal{O}\!\bigl((V + E)\log V\bigr)\text{,}
\end{equation}


gdzie $V$ oznacza liczbę wierzchołków (komórek siatki), a $E$ liczbę krawędzi. Na regularnej siatce ośmierunkowej o boku $n$ liczba komórek wynosi $V = n^2$, a każdy węzeł wewnętrzny ma co najwyżej osiem sąsiadów, więc $E = \mathcal{O}(n^2)$. Złożoność upraszcza się do $\mathcal{O}(n^2 \log n)$, co jest znane i efektywne, ale niekorzystne dla dużych siatek, gdy algorytm rozwinąć musi praktycznie każdy dostępny węzeł — stąd Motywacja do zastosowania heurystyki przyspieszającej przeszukiwanie, omówionej w sekcji~2.2.

Schemat~\ref{fig:przebieg_dijkstry} ilustruje przebieg algorytmu Dijkstry na siatce ośmierunkowej: od inicjalizacji przez iteracyjne rozwijanie węzłów w kolejce priorytetowej aż do wyłonienia węzła docelowego.

Schemat: Przebieg algorytmu Dijkstry na siatce ośmierunkowej {#fig:przebieg_dijkstry}
```diagram
Inicjalizacja -> Wybór węzła: g minimalne
Wybór węzła -> Rozwinięcie węzła: sąsiedzi
Rozwinięcie węzła -> Aktualizacja kosztów:DecreaseKey
Aktualizacja kosztów -> Kolejka priorytetowa
Kolejka priorytetowa -> Cel?: węzeł docelowy wyłoniony
Cel? -> Zakończenie: ścieżka optymalna
Cel? -> Wybór węzła: kontynuacja przeszukiwania
```

W niniejszej pracy algorytm Dijkstry pełni rolę punktu odniesienia dla oceny efektywności ważonego algorytmu A*. Jego właściwość gwarantowanej optymalności pozwala traktować koszt ścieżki znalezionej przez Dijkstrę jako dolne ograniczenie kosztu, z którym porównywany jest koszt ścieżek zwracanych przez algorytm heurystyczny. Różnica między tymi kosztami wyrażona jako współczynnik suboptymalności stanowi jedną z głównych metryk eksperymentu opisanych w rozdziale~4.

### 2.2 Algorytm A* i heurystyki na siatkach
Algorytm Dijkstry gwarantuje optymalność znalezionej ścieżki, lecz rozwinąć musi każdy węzeł o koszcie dojścia nieprzekraczającym kosztu ścieżki optymalnej — w szczególności wszystkie węzły leżące wewnątrz promienia o tym koszcie wokół węzła startowego. Na dużych siatkach rozmiar tej liczby węzłów staje się głównym czynnikiem decydującym o czasie działania. Algorytm A*, wprowadzony po raz pierwszy w latach 60. XX wieku, adresuje ten problem, kierując przeszukiwanie do obszarów prawdopodobnie zawierających tańszą ścieżkę dzięki funkcji oceny łączącej koszt już poniesiony z szacunkiem pozostałym do celu.

W algorytmie A* każdemu węzłowi $n$ przypisywana jest wartość oceny $f$, zdefiniowana jako suma dwóch składników:

\begin{equation}
f(n) = g(n) + h(n)\text{,}
\end{equation}

gdzie $g(n)$ oznacza koszt ścieżki od węzła startowego do węzła $n$ znanej na bieżąco — tę samą wielkość, którą posługuje się algorytm Dijkstry — a $h(n)$ jest heurystyczną funkcją oceny szacującą koszt najtańszej ścieżki od węzła $n$ do węzła celu. W kolejce priorytetowej algorytm A* porównuje węzły nie za pomocą samego $g(n)$, lecz wartości $f(n)$, co wyróżnia go na tle Dijkstry i sprawia, że węzły bliższe celowi (pod względem heurystycznego szacunku) mają wyższy priorytet.

Skuteczność algorytmu A* zależy w całości od jakości funkcji heurystycznej $h$. Dwa kluczowe pojęcia — dopuszczalność i monotonność — decydują o tym, czy algorytm zachowa właściwości pożądane w kontekście planowania ścieżek.

\textbf{Dopuszczalność.} Funkcja heurystyczna $h$ jest \emph{dopuszczalna}, jeśli dla każdego węzła $n$ zachodzi:

\begin{equation}
h(n) \leq h^{*}(n)\text{,}
\end{equation}

gdzie $h^{*}(n)$ oznacza rzeczywisty koszt najtańszej ścieżki od $n$ do celu. Dopuszczalność oznacza, że heurystyka nigdy nie przeszacowuje kosztu dojścia do celu. Jeśli $h$ jest dopuszczalna, algorytm A* gwarantuje znalezienie ścieżki optymalnej. Intuicyjnie: wartość $f(n)$ nigdy nie jest zawyżona, więc węzeł leżący na ścieżce optymalnej zawsze zostanie rozwinięty, zanim algorytm wyłoni węzeł docelowy.

\textbf{Monotonność.} Funkcja $h$ jest \emph{monotonna} (konsystentna), jeśli dla każdego węzła $n$ i każdego jego sąsiada $n'$ spełniona jest nierówność trójkąta:

\begin{equation}
h(n) \leq c(n, n') + h(n')\text{,}
\end{equation}

gdzie $c(n, n')$ oznacza koszt przejścia od $n$ do $n'$. Monotonność implikuje dopuszczalność, a dodatkowo zapewnia, że wartość $f$ wzdłuż jakiejkolwiek ścieżki od węzła startowego nie maleje. W konsekwencji każdy węzeł jest rozwijany co najwyżej raz — co eliminuje konieczność implementacji operacji zmniejszenia klucza w kolejce priorytetowej i upraszcza implementację.

\textbf{Metryka oktylowa.} Na siatce ośmierunkowej o kosztach prostych $c_{\text{prosty}} = 1$ i ukośnych $c_{\text{ukośny}} = \sqrt{2}$ naturalną heurystyką jest odległość oktylowa (ang.\ \emph{octile distance}). Niech $|\Delta x|$ i $|\Delta y|$ oznacza odpowiednio różnice współrzędnych poziomej i pionowej między węzłem $n$ a celem, przy czym bez straty ogólności przyjmuje się $|\Delta x| \leq |\Delta y|$. Odległość oktylowa wyraża się wzorem:

\begin{equation}
h_{\text{oct}}(n) = \sqrt{2}\,|\Delta x| + \bigl(|\Delta y| - |\Delta x|\bigr)\text{,}
\end{equation}


który odpowiada kosztowi $|\Delta x|$ kroków ukośnych (każdy po przekątnej, w kierunku mniejszego z dwóch wymiarów) oraz $|\Delta y| - |\Delta x|$ kroków prostych (wzdłuż drugiego wymiaru). Heurystyka ta odzwierciedla najkrótszą ewentualną ścieżkę bez przeszkód na siatce ośmierunkowej. Dla $|\Delta x| = |\Delta y|$ odległość oktylowa redukuje się do odległości euklidesowej $\sqrt{2}\,|\Delta x|$, natomiast dla $|\Delta x| = 0$ do odległości manhattańskiej $|\Delta y|$. W pozostałych przypadkach leży ona między tymi dwoma klasycznymi metrykami, stanowiąc najtańszy dopuszczalny estymator kosztu na regularnej siatce ośmierunkowej bez przeszkód.

Aby potwierdzić dopuszczalność metryki oktylowej, wystarczy zauważyć, że rzeczywista ścieżka na siatce z przeszkodami między węzłem $n$ a celem nie może być tańsza niż ścieżka bez przeszkód — przeszkody tylko wydłużają trasę, nigdy jej nie skracają. Ponieważ $h_{\text{oct}}$ dokładnie odpowiada kosztowi najtańszej ścieżki bez przeszkód, zachodzi $h_{\text{oct}}(n) \leq h^{*}(n)$ dla każdego węzła $n$, co spełnia warunek dopuszczalności. Monotonność wynika z faktu, że każdy krok na siatce zmniejsza różnicę współrzędnych o co najwyżej jeden, a koszt kroku jest nie mniejszy niż zmniejszenie odległości oktylowej o ten krok.

\textbf{Przejście od A* do ważonego A*.} Dopuszczalna heurystyka oktylowa gwarantuje optymalność, ale nie kontroluje stopnia skupienia przeszukiwania na kierunku celu. W praktyce czasem działa się korzystniej celowo przeszacować heurystykę, akceptując pewien kompromis na korzyść szybkości. Rozszerzenie algorytmu A* o parametr wagi $w > 1$ prowadzi do tzw. ważonego algorytmu A* (ang.\ \emph{weighted A*}), w którym funkcja oceny ma postać:

\begin{equation}
f_w(n) = g(n) + w \cdot h(n)\text{,}
\end{equation}

gdzie $w > 1$ steruje stopniem aggressywności przeszukiwania. Dla $w = 1$ ważony algorytm A* redukuje się do klassycznego algorytmu A* z dopuszczalną heurystyką i gwarantuje optymalność. Dla $w > 1$ heurystyka jest celowo przeszacowywana, co sprawia, że algorytm silniej faworyzuje węzły leżące w kierunku celu i rozwija ich mniej, kosztem możliwej suboptymalności znalezionej ścieżki. Parametr $w$ stanowi więc zmienną sterującą kompromisem między licznością rozwijanych węzłów a jakością znalezionej trasy — relację tę szczegółowo analizuje się w sekcji~2.3.

Schemat~\ref{fig:porownanie_kryteriow} porównuje kryterium wyboru węzła w kolejce priorytetowej dla obu rozważanych algorytmów: Dijkstry, opierającej się wyłącznie na koszcie dojścia $g(n)$, oraz ważonego A*, w którym decyduje suma $g(n) + w\,h(n)$.

Schemat: Porównanie kryterium wyboru węzła w Dijkstra i ważony A* {#fig:porownanie_kryteriow}
```diagram
Kolejka priorytetowa -> Dijkstra: kryterium g(n)
Kolejka priorytetowa -> Wag. A*: kryterium g(n) + w h(n)
Dijkstra -> Węzeł o minimalnym g
Wag. A* -> Węzeł o minimalnym f
Węzeł o minimalnym g -> Rozwinięcie węzła
Węzeł o minimalnym f -> Rozwinięcie węzła
```

## Rozdział 3: Metoda badawcza
Aby ocenić, czy ważony algorytm A* rozwija mniej węzłów niż algorytm Dijkstry bez nadmiernego pogorszenia jakości ścieżki, konieczne jest zbudowanie kontrolowanego środowiska eksperymentalnego. Rozdział ten opisuje architekturę eksperymentu w czterech warstwach: generowaniu siatek testowych, implementacji obu algorytmów wyszukiwania, metrykach pomiarowych oraz procedurze zapewniającej powtarzalność wyników. Każda warstwa zostałaby zaprojektowana tak, aby oba algorytmy operowały na dokładnie tych samych danych wejściowych, a różnice w wynikach mogły być przypisane wyłącznie zastosowanej metodzie przeszukiwania.

### 3.1 Generator siatek i konfiguracja eksperymentu
Istotą prowadzonych badań jest porównanie dwóch algorytmów wyszukiwania ścieżek na tych samych danych wejściowych, co wymaga wygenerowania repertoaru siatek odzwierciedlającego zróżnicowane warunki przestrzenne. Moduł generowania siatek tworzy kwadratowe plansze o boku $n$, na których komórki przyjmują jedną z dwóch wartości: wolna (oznaczona zerem) lub zablokowana przez przeszkodę (oznaczona jedynką). Przeszkody rozmieszczane są losowo z zadanym prawdopodobieństwem $p$, zwanym gęstością siatki. Każdy element macierzy jest niezależnie oznaczany jako przeszkoda z prawdopodobieństwem $p$, a jako pole wolne z prawdopodobieństwem $1-p$.

Aby zapewnić istnienie co najmniej jednej ścieżki między punktem początkowym a końcowym, górny wiersz i prawy kolumna siatki pozostawiane są zawsze wolne od przeszkód. Punkt startowy wybierany jest losowo z górnego wiersza, natomiast punkt docelowy — losowo z prawego kolumny. Obie pozycje ustalane są deterministycznie na podstawie ziarna losowości, co gwarantuje identyczność danych wejściowych przy wielokrotnym uruchomieniach z tym samym parametrem.

Generowanie siatek opiera się na generatorze liczb pseudolosowych biblioteki standardowej języka Python, inicjowanym ziarnem $s$. Dla danego $(n, p, s)$ uzyskana siatka jest zawsze identyczna, co umożliwia wiarygodne porównanie wyników obu algorytmów na dokładnie tych samych konfiguracjach przestrzennych. Ziarno wpływa jednocześnie na rozmieszczenie przeszkód oraz na wybór pozycji startu i celu.

Eksperyment obejmuje następujące poziomy parametrów:

- Rozmiar siatki $n$ z zakresu \ref_ast{params.py:GRID_SIZES_LEVELS}, obejmujący małe, średnie i duże plansze;
- Gęstość przeszkód $p$ z zakresu \ref_ast{params.py:DENSITY_LEVELS}, reprezentująca od rzadkiego do umiarkowanie gęstego rozproszenia przeszkód;
- Ziarno losowości $s$ z zakresu \ref_ast{params.py:SEEDS}, zapewniające odrębne, powtarzalne instancje siatek przy tej samej parze $(n, p)$.

Dla każdego zestawu $(n, p)$ uruchamianych jest \ref_ast{params.py:N_REPS} niezależnych powtórzeń, z których każde odpowiada innemu ziarnu. Łącznie powstaje pełna siatka kombinacji rozmiarów, gęstości i ziaren, co pozwala ocenić zarówno średnią, jak i rozrzut wyników wewnątrz każdej konfiguracji.

Schemat: Generator siatek z przeszkodami {#fig:generator_siatek}
```diagram
Ziarno losowania -> Inicjalizacja generatora
Inicjalizacja generatora -> Umieszczanie przeszkód: gęstość p
Umieszczanie przeszkód -> Czyszczenie krawędzi: wiersz i kolumna
Czyszczenie krawędzi -> Wybór punktu startu: górny wiersz
Wybór punktu startu -> Wybór punktu celu: prawy kolumna
Wybór punktu celu -> Siatka z przeszkodami
```

Rysunek~\ref{fig:generator_siatek} przedstawia sekwencję kroków prowadzących od ziarna losowego do ostatecznej postaci siatki gotowej do eksperymentu. Kluczowe znaczenie ma etap czyszczenia krawędzi, który eliminuje możliwość zaistnienia sytuacji, w której punkt startowy lub cel zostałby otoczony przeszkodami od wszystkich stron.

Wszystkie generowane siatki trafiają następnie do obu algorytmów wyszukiwania — bazowej implementacji Dijkstry oraz ważonego A* — które operują na identycznych macierzach, co zapewnia rzetelność porównania. Szczegóły implementacyjne obu algorytmów oraz protokół pomiaru opisano w dalszych podrozdziałach.

### 3.2 Implementacja ważonego A* i protokół porównania
Algorytm ważonego A* zrealizowano jako odrębną klasę \ref_ast{weighted_astar.py:WeightedAStar}, której jedyną odpowiedzialnością jest wyznaczenie ścieżki na ośmiokierunkowej siatce z przeszkodami przy zastosowaniu funkcji priorytetowej zależnej od konfigurowalnego współczynnika wagowego. Algorytm operuje na tej samej reprezentacji siatki — dwuwymiarowej liście liczb całkowitych, w której pole wolne oznaczone jest zerem, a pole zablokowane \ref_ast{weighted_astar.py:BLOCKED_CELL} — co eliminuje konieczność tłumaczenia danych między implementacjami i gwarantuje, że oba algorytmy widzą identyczne wejście. Główną procedurą wyszukiwania jest metoda \ref_ast{weighted_astar.py:WeightedAStar}, przyjmująca siatkę, współrzędne punktu startowego i końcowego oraz wagę, a zwracająca potrójną krotkę: listę kolejnych współrzędnych ścieżki, łączny koszt przejścia oraz liczbę rozwiniętych węzłów.

Koszty ruchu w modelu ośmierunkowym są dwurodzajowe: krok prosty w kierunku pionowym lub poziomym kosztuje \ref_ast{weighted_astar.py:STRAIGHT_COST}, natomiast krok po przekątnej — \ref_ast{weighted_astar.py:DIAGONAL_COST}, odpowiadający wartości $\sqrt{2}$. Ruch po przekątnej między dwoma komórkami jest dopuszczalny wyłącznie wtedy, gdy obie ortogonalne komórki pośrednie — te współdzielące wiersz oraz kolumnę z sąsiadem ukośnym — są wolne od przeszkód. Reguła ta zapobiega przeciskaniu się przez wąskie przejścia ukośne i jest zgodna z modelem zastosowanym w algorytmie bazowym, dzięki czemu oba algorytmy dysponują dokładnie tym samym zbiorem dozwolonych przejść.

Centralnym elementem odróżniającym ważony A* od czystego A* jest funkcja priorytetowa:

\begin{equation}
f(n) = g(n) + w \cdot h(n),
\end{equation}

gdzie $g(n)$ oznacza dotychczasowy koszt dojścia od węzła startowego do $n$ (suma kosztów kroków prostych i przekątnych na dotychczasowej ścieżce), $w$ jest współczynnikiem wagowym przyjmującym wartości z zakresu \ref_ast{params.py:WEIGHT_LEVELS}, a $h(n)$ to heurystyka oktylowa — dolna granica kosztu dojścia z węzła $n$ do celu. Waga $w$ musi spełniać warunek $w \geq 1$; wartość jedynkowa współczynnika odpowiada stanowi, w którym heurystyka pozostaje dopuszczalna i algorytm zachowuje się jak czysty A*, znajdując ścieżkę optymalną. Przy $w > 1$ priorytet heurystyczny jest celowo wzmacniany kosztem potencjalnej suboptymalności znalezionej ścieżki, co stanowi przedmiot badań niniejszej pracy.

Heurystyka oktylowa wyraża się wzorem:

\begin{equation}
\begin{split}
h(n) = \;& c_s \cdot (\Delta_x + \Delta_y) + (c_d - 2\,c_s) \cdot \min(\Delta_x,\, \Delta_y),
\end{split}
\end{equation}

w której $c_s$ to koszt kroku prostego, $c_d$ to koszt kroku przekątnego, a $\Delta_x$ i $\Delta_y$ to bezwzględne różnice współrzędnych wiersza i kolumny między węzłem bieżącym a celem. Stała oktylowa $c_d - 2\,c_s$ odpowiada dodatkowemu kosztowi kroków przekątnych w stosunku do dwóch kroków prostych. Wzór ten wynika z geometrii siatki: każda para ruchów — jeden krok poziomy i jeden pionowy — może zostać zastąpiona jednym krokiem przekątnym, a łączna liczba takich par wynosi $\min(\Delta_x, \Delta_y)$.

Wewnątrz pętli głównej algorytm utrzymuje kolejkę priorytetową strukturą kopcową, w której każdy element opisuje węzeł siatki wraz z jego kosztem dojścia i heurystyką. Wyłanianie z kolejki węzła o najniższym $f(n)$, sprawdzanie, czy jest on już rozszerzony, generowanie sąsiadów, weryfikacja wolności komórek oraz aktualizacja kosztów i dodawanie nowych węzłów do kolejki tworzą standardowy schemat przeszukiwania zachłannego. Licznik rozwiniętych węzłów jest inkrementowany przy każdym wyjęciu węzła z kolejki priorytetowej, niezależnie od tego, czy prowadzi on do znalezienia celu. Algorytm kończy działanie, gdy wyjęty węzeł jest węzłem docelowym lub gdy kolejka pozostaje pusta — w drugim przypadku zwracana jest pusta lista ścieżek i koszt równy zeru.

Schemat: Przebieg algorytmu ważonego A* {#fig:algorytm_wazonego_astar}
```diagram
Siatka i punkt startu -> Kolejka priorytetowa: węzeł startowy
Kolejka priorytetowa -> Wybór węzła: minimalne f(n)
Wybór węzła -> Cel osiągnięty?: sprawdzenie warunku
Wybór węzła -> Generacja sąsiadów: osiem kierunków
Generacja sąsiadów -> Filtracja przeszkód: sąsiedztwo wolne
Filtracja przeszkód -> Aktualizacja odległości: koszt i heurystyka
Aktualizacja odległości -> Kolejka priorytetowa: nowe węzły
Cel osiągnięty? -> Wynik: ścieżka i statystyki
```

Rysunek~\ref{fig:algorytm_wazonego_astar} ukazuje przepływ sterowania w algorytmie ważonego A*. Kluczowy jest etap aktualizacji odległości, w którym koszt dojścia do sąsiada powiększany jest o wagę heurystyki oktylowej, a nowo odkryty węzeł trafia do kolejki priorytetowej pod kluczem $f(n)$. Pętla ta powtarza się, aż cel zostanie wyjęty z kolejki lub kolejka się opróżni.

Protokół porównania obu algorytmów opiera się na wspólnej procedurze uruchomieniowej, która dla każdego zestawu parametrów $(n, p, s)$ wykonuje następujące kroki. Po wygenerowaniu siatki za pomocą funkcji \ref_ast{core.py:generate_obstacle_grid} wyznaczone zostają pozycje startowa i końcowa przy użyciu tego samego ziarna losowości, które sterowało rozmieszczeniem przeszkód. Następnie uruchamiana jest funkcja \ref_ast{core.py:search_grid} — implementacja algorytmu Dijkstry — która zwraca krotkę $(c_{\text{D}}, k_{\text{D}})$, gdzie $c_{\text{D}}$ oznacza koszt optymalnej ścieżki, a $k_{\text{D}}$ liczbę rozwiniętych węzłów. Dla każdego poziomu wagi $w \in$ \ref_ast{params.py:WEIGHT_LEVELS} wywoływana jest następnie metoda \ref_ast{weighted_astar.py:WeightedAStar} z parametrem wagowym, zwracając krotkę (ścieżka, $c_{\text{A}}$, $k_{\text{A}}$), w której $c_{\text{A}}$ to koszt znalezionej ścieżki, a $k_{\text{A}}$ to liczba rozwiniętych węzłów.

Poprawność implementacji ważonego A* zweryfikowano zestawem testów jednostkowych obejmujących następujące vlastliwości:

- Zgodność wartości kosztów kroków prostych i przekątnych z oczekiwanymi stałymi, a także wartość stałej oktylowej i wagy neutralnej;
- Reprezentacja komórek wolnych i zablokowanych;
- Znalezienie poprawnej ścieżki prostej, ścieżki po przekątnej oraz ścieżki omijającej przeszkodę — łącznie z przypadkiem wąskiego korytarza;
- Zwrócenie pustej ścieżki i zera przy braku drogi (cel otoczony przeszkodami) oraz przy identycznym punkcie startu i celu;
- Deterministyczność: dwa wywołania z tymi samymi argumentami dają identyczny wynik;
- Graniczna suboptymalność: koszt ścieżki ważonego A* nie przekracza $w$-krotności kosztu optymalnego;
- Monotoniczność: wzrost wagi nie może prowadzić do większej liczby rozwiniętych węzłów niż przy wadze neutralnej;
- Warunek dopuszczalności ruchu po przekątnej (obaj sąsiedzi ortogonalni muszą być wolni);
- Ciągłość zwróconej ścieżki (sąsiednie współrzędne różnią się o co najwyżej jeden w wierszu i kolumnie), brak komórek zablokowanych na ścieżce oraz zgodność kosztu z sumą kroków.

Wszystkie zebrane wyniki zapisywane są do ustrukturyzowanego pliku CSV przy wykorzystaniu biblioteki \emph{pandas}, z kolumnami opisującymi metodę, metrykę, wartość uśrednioną, odchylenie standardowe, liczbę ważnych powtórzeń oraz ustawienia eksperymentalne (rozmiar siatki, gęstość, waga). Oddzielenie logiki eksperymentalnej od implementacji algorytmów oraz od generowania wykresów (realizowanych z użyciem bibliotek matplotlib i seaborn) pozwala na niezależną modyfikację każdego z komponentów bez wpływu na pozostałe.

### 3.4 Powtarzalność eksperymentu — ziarna losowości i liczba powtórzeń
Wiarygodność wyników eksperymentalnych zależy od tego, czy każda instancja siatki jest generowana w sposób w pełni deterministyczny oraz czy procedura pomiarowa obejmuje wystarczającą liczbę niezależnych prób. W prezentowanym badaniu powtarzalność zapewniono na trzech wzajemnie powiązanych poziomach: deterministycznym ziarnie losowości sterującym każdym elementem generowania danych, zdefiniowanej liczbie powtórzeń dla każdej konfiguracji przestrzennej oraz jawnym sposobie agregacji i raportowania rozrzutu wyników.

Każda siatka oraz każda para pozycji start–cel powstaje na podstawie listy ziaren \ref_ast{params.py:SEEDS}. Ziarno jest przekazywane bezpośrednio do generatora liczb pseudolosowych w momencie tworzenia siatki, co sprawia, że rozmieszczenie przeszkód oraz wybór punktu startowego i końcowego są w pełni zdeterminowane przez tę jedną liczbę. Dla danego ziarna $s$ oraz zadanych rozmiaru $n$ i gęstości $p$ łańcuch losowych jest zawsze identyczny — powtórne uruchomienie eksperymentu odtwarza dokładnie te same warunki wejściowe. Lista ziaren została zdefiniowana z góry i nie jest modyfikowana w trakcie prowadzenia pomiarów, co wyklucza przypadkową zmienność danych między uruchomieniami. Ponieważ ziarno wpływa jednocześnie na strukturę przeszkód i na lokalizację punktu startu oraz celu, dwa uruchomienia z tym samym $s$ prowadzą do dosłownie tego samego problemu wyszukiwania — różnica wyników może więc pochodzić wyłącznie od algorytmów, nie z danych.

Dla każdego zestawu parametrów $(n, p)$ uruchamianych jest \ref_ast{params.py:N_REPS} niezależnych instancji siatek, z których każda odpowiada innemu ziarnu z listy \ref_ast{params.py:SEEDS}. Liczba powtórzeń dobrana została tak, aby pokrywała się z długością listy ziaren, dzięki czemu każde powtórzenie operuje na odrębnej, niepowtarzalnej konfiguracji przestrzennej. Pozwala to oszacować zarówno średnią wartość metryki (np. liczby rozwiniętych węzłów), jak i rozrzut między instancjami — istotny, gdy wyniki silnie zależą od konkretnego rozmieszczenia przeszkód. Każdy pomiar metryk (liczba rozwiniętych węzłów, koszt ścieżki, współczynnik suboptymalności) wykonywany jest osobno dla każdego ziarna, a uzyskane wartości zbierane są w strukturze danych opartej na bibliotece \emph{pandas}, z jawnym zapisem liczby ważnych powtórzeń ($n$\_runs) dla każdego zestawu $(n, p, w)$.

Agregacja wyników przebiega w dwóch krokach. Najpierw, dla danej konfiguracji $(n, p)$ oraz wagi $w$ (dla algorytmu ważonego A*), wyznaczana jest średnia arytmetyczna i odchylenie standardowe mierzonych wielkości spośród wszystkich ważnych powtórzeń. Jeśli w danym zestawie cel okazał się nieosiągalny — tj. algorytm zwrócił pustą ścieżkę — powtórzenie to jest wykluczane z obliczeń dla wszystkich metryk, co zapobiega zniekształceniu statystyk przez wartości skrajne. Po dokonaniu agregacji wewnątrz konfiguracji generowany jest dodatkowy wiersz podsumowujący, uśredniający wyniki ze wszystkich kombinacji $(n, p)$ dla danej pary algorytm–metryka, co pozwala na bezpośrednie porównanie metod w skali całego eksperymentu bez konieczności ręcznej ponownej agregacji danych.

Wyniki wszystkich pomiarów zapisywane są do pliku w formacie CSV z kolumnami opisującymi metodę, metrykę, wartość uśrednioną, odchylenie standardowe, liczbę ważnych powtórzeń oraz ustawienia eksperymentalne — rozmiar siatki, gęstość przeszkód i (dla ważonego A*) wagę. Taka postać danych umożliwia zarówno odtworzenie wykresów, jak i niezależną weryfikację obliczeń statystycznych bez ponownego uruchamiania eksperymentu. Cały tor od ziarna do końcowych statystyk jest odtwarzalny: wystarczy ponownie wywołać procedurę eksperymentalną z niezmienionymi stałymi konfiguracyjnymi, a otrzymane wyniki powinny być identyczne co do wartości. Brak zależności od czasu, kolejności uruchomień czy stanu zewnętrznego środowiska gwarantuje, że ewentualne rozbieżności między wynikami różnych badaczy lub wersji kodu wskazują na rzeczywistą różnicę w implementacji, a nie na niestabilność danych.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [rozdział] Brak rozdziału 4.
2. [rozdział] Brak rozdziału 5.
3. [ustalenie weryfikacji] Traceback (most recent call last):
4. [zadanie] T5 (FAILED): Implement experiment runner.py: Orchestrates the experiment: loads grids via core.generate obstacle grid, runs core.search grid (Dijkstra baseline) and weighted astar.WeightedAStar.find path (weighted A*), aggregates metrics i…
5. [zadanie] R1 1 (FAILED): Rewrite the seed-handling logic in run experiment(). Every attempt fails with TypeError: 'int' object is not iterable at seeds = list(SEEDS) . Root cause: the --smoke override sets num seeds from SMOKE OVERRIDES but the else…
6. [zadanie] R2 1 (FAILED): Fix crash in run experiment: SMOKE OVERRIDES['SEEDS'] is 1 (an int, not a list), so list(SEEDS) crashes with TypeError. When --smoke is in sys.argv, replace the SEEDS list entirely: use seeds = SEEDS[:SMOKE OVERRIDES['SEEDS'…
7. [błąd harnessu] R2 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: None
8. [zadanie] D1 1 (FAILED): Implement experiment runner.py: Orchestrates the experiment: loads grids via core.generate obstacle grid, runs core.search grid (Dijkstra baseline) and weighted astar.WeightedAStar.find path (weighted A*), aggregates metrics…
9. [błąd harnessu] D1 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: None
10. [zadanie] R3 1 (FAILED): Fix the smoke-test seed assignment that crashes with TypeError. SMOKE OVERRIDES['SEEDS'] is an int (1), but the current code does SEEDS[:n seeds] where n seeds = SMOKE OVERRIDES['SEEDS'] — that part is fine — however then n…
11. [błąd harnessu] R3 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: None
12. [zadanie] D2 1 (FAILED): Implement experiment runner.py: Orchestrates the experiment: loads grids via core.generate obstacle grid, runs core.search grid (Dijkstra baseline) and weighted astar.WeightedAStar.find path (weighted A*), aggregates metrics…
13. [błąd harnessu] D2 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: None
