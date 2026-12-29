[DOCUMENT FORMAT: Artykuł Naukowy IEEE Conference Paper | thesis_type=paper | template_name=paper_ieee (IEEEtran.cls)]
Temat pracy w języku polskim
Heurystyczna optymalizacja ścieżek na siatkach przestrzennych: ważony algorytm A* z metryką oktylową
Temat pracy w języku angielskim
Heuristic Pathfinding Optimization on Spatial Grids: Weighted Octile A* vs. Dijkstra
Zakres pracy

Punktem wyjścia jest istniejący projekt wyszukiwania ścieżek na siatkach z przeszkodami, zawierający generator siatek oraz bazową implementację algorytmu Dijkstry dla ośmiu kierunków ruchu (krok prosty kosztuje 1, krok po przekątnej pierwiastek z 2). Projekt należy rozbudować, zachowując działanie wersji bazowej, i porównywać się z nią samą, a nie z jej ponowną implementacją.

Celem artykułu jest sprawdzenie, czy ważony algorytm A*, w którym priorytet węzła to dotychczasowy koszt dojścia powiększony o odległość oktylową do celu pomnożoną przez wagę, rozwija mniej węzłów niż algorytm bazowy i jakim kosztem w optymalności znalezionej ścieżki. Parametry, rozmiary i gęstość siatek, liczbę powtórzeń i ziaren losowości, metryki oraz kryterium sukcesu należy dobrać i uzasadnić samodzielnie. Nowy kod powinien składać się z małych modułów o jednym zadaniu, pokrytych testami jednostkowymi, a wszystkie wyniki powinny pochodzić z jednego, powtarzalnego eksperymentu.

Artykuł powinien przedstawić tło (algorytmy Dijkstry i A*, dopuszczalność heurystyki), opis eksperymentu, wyniki na wykresach oraz wnioski. Każda liczba podana w tekście musi wynikać z kodu albo z wyników eksperymentu.