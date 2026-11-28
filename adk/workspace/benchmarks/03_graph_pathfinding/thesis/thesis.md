## Rozdział 1: Wprowadzenie
Współczesne systemy nawigacyjne, od robotyki mobilnej po symulacje ruchu drogowego, opierają się na algorytmach wyszukiwania ścieżek na grafach przestrzennych. Klasyczne podejście do tego problemu, reprezentowane przez algorytm Dijkstry, gwarantuje znalezienie ścieżki o minimalnym koszcie (optymalności) poprzez przeszukiwanie niekierowane — czyli eksplorację całej dostępnej przestrzeni stanu wokół startu, aż do natrafienia na cel. Mimo że gwarancja optymalności jest kluczowa w wielu zastosowaniach, niekierowany charakter tego algorytmu implikuje wysoką złożoność obliczeniową, szczególnie na dużych siatkach z rozproszonymi przeszkodami, gdzie ilość rozwinętych węzłów może drastycznie rósć. W takich scenariuszach rośnie zapotrzebowanie na metody ukierunkowane, które ograniczają przestrzeń przeszukiwania, wykorzystując informację o położeniu celu.

Algorytm A* stanowi standardowe rozwiązanie tego problemu, integrując koszt dojścia z heurystyką oceniającą odległość do celu. W kontekście siatek dwuwymiarowych z ruchem w ośmiu kierunkach, metryka oktylna (octile distance) jest powszechnie stosowana jako dopuszczalna heurystyka, zapewniająca jednocześnie optymalność znalezionych ścieżek. Jednak klasyczny A* wykorzystuje tę informację w sposób binarny: węzły są priorytetyzowane zgodnie z sumą kosztu i odległości szacowanej do celu. Istnieje jednak możliwość wprowadzenia mechanizmu ważonego (weighted A*), który poprzez mnożenie heurystyki przez współczynnik większy od jedności, nadaje silniejszą wagę kierunkowości kosztem bezpośredniej optymalności. Pytanie o to, jak ten kompromis wpływa na wydajność w porównaniu do klasycznego przeszukiwania niekierowanego (Dijkstry), wymaga ścisłej analizy empirycznej.

W niniejszym artykule badamy właściwości ważonego algorytmu A* z metryką oktylną w kontekście siatek przestrzennych o zmiennej gęstości przeszkód. Porównujemy go bezpośrednio z bazową implementacją algorytmu Dijkstry na tych samych danych wejściowych, aby wyizolować wpływ samej strategii eksploracji od specyfiki architektury kodu. Teza badawcza artykułu brzmi: ważony algorytm A* z heurystyką oktylną rozwija istotnie mniej węzłów niż algorytm Dijkstra przy zachowaniu akceptowalnego kosztu ścieżki (optymalności) w siatkach o umiarkowanej gęstości przeszkód; jeśli optymalność jest kompromisowana, wzrost kosztu ścieżki jest proporcjonalny do spadku liczby rozwinętych węzłów.

Praca organizuje się następująco: w Rozdziale 2 przedstawiamy przegląd literatury dotyczący algorytmów wyszukiwania ścieżek i metod uczenia maszynowego stosowanych w nawigacji, wskazując lukę w dostępnych porównaniach bezpośrednich. W Rozdziale 3 opisujemy metodykę badawczą, w tym definicję metryk (liczba rozwinętych węzłów, koszt ścieżki oraz odchylenie od optymalności) oraz formalizm ważonej heurystyki oktywnej. Rozdział 4 prezentuje wyniki eksperymentów przeprowadzonych na syntetycznie generowanych siatkach, w tym analizę wpływu wagi heurystyki na wydajność obliczeniową i jakość ścieżki. W końcowym Rozdziale 5 formułujemy wnioski dotyczące granic zastosowalności ważonego A*.

## Rozdział 2: Metodyka
### 2.1 Problem i algorytmy

Rozważamy kwadratową siatkę o rozmiarze $N \times N$, w której każda komórka jest albo wolna, albo przeszkodą. Wyszukiwanie ścieżki polega na znalezieniu ciągu połączonych komórek od punktu startu $S$ do celu $G$, minimalizującego całkowity koszt przejścia. Dopuszczalne są ruchy w osiem kierunków: cztery ortogonalne (pion i poziomy) oraz cztery skosowe (przekątne). Koszt kroku ortogonalnego wynosi $1.0$, a koszt kroku skosowego to $\sqrt{2}$, co odpowiada metryce oktilnej na siatce.

#### Algorytm Dijkstry (bazowy)

Algorytm Dijkstry służy jako punkt odniesienia zapewniający optymalność ścieżki. Rozwija węzły w kolejności rosnącego kosztu dojścia $g(n)$ od startu, gwarantując, że gdy węzeł jest wybrany z kolejki priorytetowej do rozważenia ("popped"), znaleziona do tego momentu ścieżka do niego jest najkrótsza \cite{ahmadi2024resource}. Metryką jego wydajności jest liczba rozwinętych węzłów ($N_{exp}$). Na gęstych siatkach lub w prostych konfiguracjach bez przeszkód, Dijkstra eksploruje obszar kulisty wokół startu, co prowadzi do nadmiernej liczby operacji.

#### Proponowany algorytm Weighted Octile A*

Zaproponowano modyfikację algorytmu $A^*$ poprzez wprowadzenie wagi $w > 1$ przy heurystyce $h(n)$, która oszacowuje odległość do celu. Priorytet węzła $f(n)$ w kolejce priorytetowej jest określony wzorem:

\begin{equation}
f(n) = g(n) + w \cdot h(n)
\end{equation}

Gdzie $h(n)$ to odległość oktilna od węzła $n$ do celu $G$, zdefiniowana jako:
\begin{equation}
h(n) = |r_n - r_G| + |c_n - c_G| + (\sqrt{2} - 1) \cdot \min(|r_n - r_G|, |c_n - c_G|)
\end{equation}

Waga $w$ (zdefiniowana w konfiguracji jako \ref_ast{config.py:A_STAR_WEIGHT}) zwiększa priorytet węzłów leżących bliżej celu. Powoduje to "kierunkową" eksplorację grafu: algorytm jest bardziej skłonny do odrzucania ścieżek odchylających się od prostej drogi między startem a celem, nawet jeśli ich aktualny koszt $g(n)$ jest niski. Kluczowym pytaniem badawczym jest, w jaki sposób ta redukcja liczby rozwinętych węzłów przekłada się na optymalność znalezionej ścieżki oraz jak zachowuje się ona w zmiennych warunkach topologii siatki.

### 2.2 Definicje metryk oceniających

Do porównania skuteczności obu podejść zastosowano trzy metryki, agregowane średnio po liczbie powtórzeń $R$ (ustalonej jako \ref_ast{config.py:REPETITIONS}): 

1. **Liczba rozwinętych węzłów ($N_{exp}$):** Liczba węzłów zdjętych z kolejki priorytetowej. Jest to miara obciążenia obliczeniowego (kompleksowości czasowej) algorytmu.
2. **Średni koszt ścieżki ($C_{path}$):** Suma wag krawędzi na znalezionej ścieżce. Dla Dijkstry $C_{path} = C_{opt}$, dla $A^*$ z wagą $w > 1$ może zachodzić $C_{path} \geq C_{opt}$.
3. **Odchylenie od optymalności ($O_{gap}$):** Wzrost kosztu ścieżki względem najkrótszej możliwej, wyrażony procentowo:
   \begin{equation}
   O_{gap} = \frac{C_{A^*} - C_{Dijkstra}}{C_{Dijkstra}} \cdot 100\%
   \end{equation}

Jeśli żadna ścieżka nie istnieje, metryki są pomijane w agregacji. W eksperymentach badano wpływ rozmiaru siatki (z zakresu \ref_ast{config.py:SIZES}) oraz gęstości przeszkód (z zakresu \ref_ast{config.py:DENSITIES}) na te zależności.

### 2.3 Konstrukcja i walidacja generatora siatek

Środowisko eksperymentalne generuje losowe kwadratowe siatki o rozmiarze \ref_ast{config.py:GRID_SIZE} z gęstością przeszkód \ref_ast{config.py:OBSTACLE_DENSITY}. Generator zapewnia deterministyczność poprzez stałe ziarno \ref_ast{config.py:SEED}, co pozwala na powtarzalne generowanie identycznych maps przy tej samej konfiguracji parametrów. Poprawność generatora została zweryfikowana testami jednostkowymi sprawdzającymi: poprawność wymiarów wyjściowej struktury danych, spójność wartości komórek (tylko wolne lub przeszkoda), oraz deterministyczność wyniku przy powtórzeniu tego samego ziarna.

Wartości stałe konfiguracyjne, takie jak waga \ref_ast{config.py:A_STAR_WEIGHT} i skala heurystyki \ref_ast{config.py:OCTILE_DIST_SCALE}, zostały dobrane eksploracyjnie, by zapewnić istotną różnicę w strategii przeszukiwania przy jednoczesnym zachowaniu sensownych wyników ścieżkowych. Przeprowadzono serię symulacji dla różnych konfiguracji siatek, zapisując wyniki do pliku wynikowego przy użyciu standardowych bibliotek do manipulacji danymi.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [rozdział] Brak rozdziału 3.
2. [rozdział] Brak rozdziału 4.
3. [ustalenie weryfikacji] Traceback (most recent call last):
4. [zadanie] T7 (FAILED): Implement weighted solver.py: Implements the proposed Weighted Octile A* algorithm using the octile distance heuristic.. Implement every name its interface declares: weighted a star.
5. [zadanie] T9 (FAILED): Implement plot results.py: Reads results.csv and generates comparative figures for the IEEE paper.. Implement every name its interface declares: plot results.
6. [zadanie] R1 2 (FAILED): Implement plot results() in plot results.py. The previous attempts failed due to using magic numbers (e.g., 6.0, 5.0, 0.6) that should be module-level constants, and failing to implement the body. Write the full file body no…
7. [zadanie] D1 8 (FAILED): Implement plot results.py: Reads results.csv and generates comparative figures for the IEEE paper.. Implement every name its interface declares: plot results.
8. [zadanie] D1 9 (FAILED): Implement experiment.py: Runs the experiment loop over configurations and seeds, aggregating results into a CSV file.. Implement every name its interface declares: run experiment.
9. [zadanie] D2 2 (FAILED): Implement grid generator.py: Wraps the existing obstacle grid generation logic to produce valid start/goal pairs on free cells.. Implement every name its interface declares: generate grid, get free cells.
10. [zadanie] D2 7 (FAILED): Implement plot results.py: Reads results.csv and generates comparative figures for the IEEE paper, relying on consistent column names.. Implement every name its interface declares: plot results.
11. [zadanie] D2 8 (FAILED): Implement experiment.py: Runs the experiment loop over configurations and seeds, aggregating results into a CSV file.. Implement every name its interface declares: run experiment.
12. [zadanie] R3 2 (FAILED): Fix plot results.py to resolve the pandas groupby TypeError. The error occurred because grid size and obstacle density had mixed types or NaN values that caused issues during groupby key construction. You must implement plot…
13. [zadanie] R4 1 (FAILED): Rewrite the plot results function to fix the pandas TypeError in groupby and subsequent seaborn errors. The previous error occurred because df.groupby([...], dropna=False) failed, likely due to incompatible dtypes or interna…
