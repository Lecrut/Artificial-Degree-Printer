Aktywne uczenie w klasyfikacji przy ograniczonym budżecie etykiet: porównanie strategii wyboru próbek

Praca magisterska. Celem pracy jest zbadanie, czy aktywne uczenie pozwala osiągnąć jakość klasyfikatora uczonego na pełnym zbiorze przy znacznie mniejszej liczbie etykiet.

Hipoteza: strategia uncertainty sampling (wybór próbek o najmniejszym marginesie pewności) osiąga co najmniej 95% dokładności modelu uczonego na wszystkich etykietach, wykorzystując nie więcej niż 40% etykiet, podczas gdy losowy wybór próbek potrzebuje do tego istotnie więcej etykiet.

Metody do porównania:
- random sampling (punkt odniesienia),
- uncertainty sampling (najmniejszy margines),
- query-by-committee (niezgodność komitetu kilku klasyfikatorów).

Eksperyment: zbiory wbudowane w scikit-learn (digits, breast_cancer, wine), bez pobierania danych z sieci. Klasyfikator bazowy: regresja logistyczna. Start od małej puli etykiet, potem kolejne rundy dobierania próbek w stałych porcjach aż do wyczerpania budżetu. Każda konfiguracja powtórzona dla kilku ziaren losowości.

Metryki: dokładność i F1 (macro) w funkcji liczby etykiet, pole pod krzywą uczenia, liczba etykiet potrzebna do osiągnięcia 95% dokładności pełnego modelu.

Wymagania: Python, numpy, scikit-learn, matplotlib; obliczenia na CPU w kilka minut. Wykresy krzywych uczenia dla każdej metody i zbioru.

The thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):
- Praca dyplomowa powinna zawierać schematy poglądowe (diagramy illustrujące algorytmy, procesy i architekturę) oraz wyniki eksperymentów wizualizowane na wykresach.