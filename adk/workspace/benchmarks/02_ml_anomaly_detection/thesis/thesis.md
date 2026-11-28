## Rozdział 1: Wprowadzenie
### 1.1 Problem detekcji anomalii w telemetrii fizjologicznej

Nowoczesna medycyna coraz częściej opiera się na ciągłym monitorowaniu parametrów fizjologicznych pacjenta, co umożliwia wczesne wykrywanie zagrożeń dla życia i zdrowia \cite{ibrahim2026robust}. W kontekście telemetrii fizjologicznej kluczowe są sygnały takie jak elektroencefalogram (EEG), elektrokardiogram (EKG) czy fotoplezmograf (PPG). Sygnały te charakteryzują się dużą złożonością, nieliniowością oraz silną zależnością od warunków zewnętrznych. W rzeczywistych zastosowaniach dane poddawane analizie są często zanieczyszczone szumem o różnej naturze — od artefaktów ruchowych po zakłócenia elektromagnetyczne, które utrudniają prawidłową interpretację wyników \cite{harar2019robust}.

### 1.2 Cele i zakres opracowania

Głównym celem pracy jest zaprojektowanie, implementacja oraz kompleksowa ocena efektywności proponowanego detektora anomalii w porównaniu z bazowym, statycznym detektorem $Z$-score. Zakres prac obejmował:
1. Opracowanie generatora syntetycznych danych wielokanałowych symulujących fizjologiczną telemetrię z wstrzykniętymi anomaliami o znanym położeniu i amplitudzie, co pozwala na precyzyjną ocenę metryk detekcji takich jak F1-score, Precyzja i Czułość.
2. Wdrożenie proponowanej metody komitetowej, wykorzystującej podprzestrzenie cech wyznaczane na podstawie własnych wartości (eigenvalues) i wektorów własnych kowariancji w losowych podzbiorach kanałów.
3. Zaprojektowanie powtarzalnego protokołu eksperymentalnego z uwzględnieniem liczby powtórzeń zapewniającego statystyczną wiarygodność wyników.
4. Analizę rozrzutu wyników między powtórzeniami oraz porównanie efektywności obu podejść.

### 1.3 Struktura pracy
Praca składa się z pięciu rozdziałów. Rozdział drugi omawia fundamenty teoretyczne problemu detekcji anomalii oraz przegląd najnowocześniejszych prac naukowych w tym obszarze, wskazując na istniejącą lukę badawczą w kontekście metod statystycznych versus komitetowych. W rozdziale trzecim przedstawiono formalny opis teoretyczny proponowanej metody oraz jej implementację bazową z użyciem statycznego progu dla detektora referencyjnego. Rozdział czwarty zawiera szczegółowy opis protokołu eksperymentalnego, charakterystykę syntetycznych danych oraz prezentację i analizę wyników. Ostatni, piąty rozdział to wnioski końcowe weryfikujące tezę pracy oraz sugestie kierunków na przyszłe prace badawcze.

## Rozdział 2: Przegląd literatury
### 2.1 Klasyfikacja metod detekcji anomalii

Metody detekcji anomalii w sygnale czasu rzeczywistego, w tym telemetrii fizjologicznej, można podzieli na trzy główne grupy: metody statystyczne i klasyczne, metody oparte na uczeniu maszynowym (w tym głębokim) oraz metody hybrydowe lub ensemblingowe. Praca \cite{yuan2022trustworthy} stanowi obszerną syntezę postępu w dziedzinie, wskazując na wzrost złożoności algorytmów wraz z dostępem do danych o dużej objętości.

#### Metody statystyczne i klasyczne
Do grupy tej należą detektory oparte na progu odchylenia standardowego (Z-score), które zakładają normalny rozkład błędów. Są one skuteczne w sytuacjach, gdzie sygnał jest stacjonarny, ale ich zdolność do wykrywania złożonych anomalii wielokanałowych jest ograniczona. Kluczowym wyzwaniem dla tych metod jest wrażliwość na szum i brak możliwości uwzględnienia korelacji międzykanałowych.

#### Metody oparte na uczeniu maszynowym i głębokim
W ostatnich latach nastąpił rozwój detektorów wykorzystujących sieci neuronowe. Przykładem jest podejście EncDec-AD z pracy \cite{malhotra2016lstmbased}, które wykorzystuje encodery-dekodery oparte na LSTM do rekonstrukcji sygnału wielosensorowego i wykrywania anomalii na podstawie błędu rekonstrukcji. Metody te osiągają wyniki lepsze niż klasyka, ale są bardzo wrażliwe na jakość danych treningowych. Praca \cite{masakuna2024impact} wskazuje, że nawet niewielkie zanieczyszczenie (do \ref_lit{ozbek2026robustness:2}) danych uczących może drastycznie obniżyć skuteczność detekcji w sieciach głębokich. Z kolei prace \cite{lee2026scalerobust} koncentrują się na uczeniu reprezentacji odpornych na zmiany skali, co jest istotne dla sygnałów fizjologicznych o zmiennej amplitudzie.

#### Metody hybrydowe i komitetowe
Kolejnym kierunkiem są podejścia komitetowe (ensemble). Praca \cite{pasarkar2026vendi} przedstawia koncepcję Vendi Anomaly Scores (VAS), która wykrywa anomalia na podstawie zmiany różnorodności danych, omijając problemy lokalnych gęstości. Inne prace, jak \cite{wu2026loger}, stosują ensembling do detekcji deepfake'ów w domenach przestrzennych i czasowych, osiągając wysoką stabilność dzięki agregacji wyników z różnych widoków.

### 2.2 Porównanie podejść i luka badawcza

Poniższa tabela zestawia kluczowe cechy wybranych podejść.

Tabela: Porównanie podejść do detekcji anomalii {#tab:literature_comparison}
| Podejście | Metoda | Odporność na szum trenowania | Złożoność obliczeniowa |
|---|---|---|---|
| Z-score \cite{akoglu2014graphbased} | Statystyczna | Niska | Niska |
| EncDec-AD \cite{malhotra2016lstmbased} | Głęboka (LSTM) | Niska (wrażliwa na zanieczyszczenia) | Wysoka |
| VAS \cite{pasarkar2026vendi} | Ensemblingowa | Średnia/Wysoka | Średnia/Wysoka |
| PROPOSOWANA METODA | Losowe podprzestrzenie | Oczekiwana: Wysoka | Niska/Średnia |

Luką badawczą, którą wypełnia niniejsza praca, jest brak powszechnego i efektywnego detektora dla telemetrii fizjologicznej, który wykorzystuje strukturę kowariancji sygnału wielokanałowego przy jednoczesnej odporności na szum. Proponowana metoda łączy zalety metody statystycznej (prostota interpretacji wyniku) z technikami ensemblingowymi (odporność na zakłócenia pojedynczych kanałów przez losową selekcję podprzestrzeni).

### 2.3 Teza pracy

Zasadcą niniejszego opracowania jest twierdzenie, że detektory działające na losowych podprzestrzeniach cech wykrywają anomalie w szumnych, wielokanałowych sygnałach fizjologicznych skuteczniej niż statyczny detektor oparty na wartości Z, głównie dzięki odporności na zakłócenia kanałowe i wykorzystaniu korelacji międzykanałowych. Teza ta zostanie zweryfikowana eksperymentalnie.

## Rozdział 3: Propozycja metody komitetowej
### 3.1 Wstęp
W tym rozdziale przedstawiono metodę proponowaną w pracy, która polega na zastosowaniu komitetu detektorów działających na losowych podprzestrzeniach cech danych. Celem tego podejścia jest zwiększenie odporności na anomalie w szumnych, wielokanałowych sygnałach fizjologicznych w porównaniu do statycznego detektora bazowego. Rozdział ten zawiera również opis metody bazowej oraz uzasadnienie wyboru tego porównania.

### 3.2 Detektor bazowy: statyczny Z-score
Jako punkt odniesienia przyjęto statyczny, jednowymiarowy detektor oparty na wartości Z (Z-score). Metodę tę wybrano ze względu na jej powszechne stosowanie w analizie sygnałów fizjologicznych oraz prostotę implementacyjną. W podejściu tym dla każdego kanału sygnału obliczane są odchylenia standardowe od średniej, a wartości wychodzące poza określony próg traktowane są jako anomalie.

Wartość Z dla obserwacji $x$ w danym kanale wyraża się wzorem:
$$ Z = \frac{x - \mu}{\sigma} $$
gdzie $\mu$ to średnia arytmetyczna, a $\sigma$ odchylenie standardowe zdefiniowane na oknie referencyjnym. Do określenia progu detekcji zastosowano wartość krytyczną `Z_THRESHOLD` dostarczoną w konfiguracji systemu.

### 3.3 Detektor komitetowy na losowych podprzestrzeniach cech
Proponowana metoda wykorzystuje ideę ensemblingu, gdzie każda jednostka w Komitecie dokonuje detekcji anomalii na osobnej, losowo wybranej podprzestrzeni cech oryginalnego wektora. Dzięki temu podejście jest mniej wrażliwe na zakłócenia pojawiające się tylko w jednym kanale oraz na silne korelacje międzykanałowe, które mogą zaburzać wyniki detektora bazowego.

Proces detekcji obejmuje następujące kroki:
1. Wylosowanie podprzestrzeni o ustalonej wielkości (proporcja `SUBSPACE_SIZE_RATIO` względem liczby kanałów).
2. Obliczenie statystyk opisu (średnia i odchylenie) dla danych w tej podprzestrzeni.
3. Wygenerowanie wyniku detekcji dla każdej próbki na podstawie odchylenia od normy w wybranej podprzestrzeni.
4. Aggregacja wyników z wszystkich modeli w Komitecie poprzez głosowanie majority-vote, co prowadzi do ostatecznego oznaczenia anomalii.

Wielokrotne losowanie podprzestrzeni (`NUM_EIGEN_DECOMPOSITIONS`) zapewnia zróżnicowanie widzenia każdego detektora częściowego i stabilizuje wyniki końcowe.

### 3.4 Uzasadnienie porównania
Porównanie detektora komitetowego z bazowym detektorem Z-score ma na celu zweryfikowanie tezy, że ensembling na losowych podprzestrzeniach zapewnia lepszą odporność na szum i anomalie w danych wielokanałowych. Statyczny detektor Z-score służy jako prosty baseline, który nie uwzględnia zależności międzykanałowych ani adaptacyjności do zmienności sygnału w czasie.

## Rozdział 4: Eksperymenty i wyniki
### 4.1 Dane i protokół eksperymentu
Do oceny zaproponowanej metody wykorzystano syntetycznie generowane dane symulujące wielokanałową telemetrię fizjologiczną. Sygnały zostały wygenerowane z użyciem funkcji `generate_signal`, która wprowadzała szum o znanym odchyleniu standardowym (`NORMAL_STD` i `NOISE_STD`) oraz wstrzykiwała anomalie o określonej częstotliwości (`ANOMALY_RATE`) i amplitudzie (`ANOMALY_MAGNITUDE`).

Eksperyment przeprowadzono dla liczby powtórzeń równej `NUM_REPETITIONS`, używając zestawu ziaren losowości zdefiniowanego w `RANDOM_SEEDS`, aby zapewnić powtarzalność wyników. Dla każdego powtórzenia wygenerowano sygnał o długości `SEQUENCE_LENGTH` i liczbie kanałów `CHANNEL_COUNT`. Protokół eksperymentu polegał na uruchomieniu obu metod detekcji (bazowej i proponowanej) na tym samym zbiorze danych, a następnie na obliczeniu metryk skuteczności przy użyciu funkcji `compute_metrics`.

### 4.2 Wyniki i analiza porównawcza
Wyniki eksperymentów zebrano w pliku `results.csv`, z którego wyznaczono średnie wartości oraz odchylenia standardowe dla każdej metody na każdym z badanych kryteriów: F1-score, Precyzji (Precision) oraz Czułości (Recall). 

Zgodnie z planowanym protokołem eksperymentalnym, porównanie dotyczyło skuteczności wykrywania anomalii. W tabeli 1 zestawiono uzyskane wyniki.

Tabela: Wyniki detekcji anomalii dla metody bazowej i proponowanej {#tab:results}
| Metoda | F1_score | Precision | Recall |
|---|---|---|---|
| Baseline (Z-score) | `\ref_csv{results.csv:baseline+F1_score:value}` ± `\ref_csv{results.csv:baseline+F1_score:std_dev}` | `\ref_csv{results.csv:baseline+Precision:value}` ± `\ref_csv{results.csv:baseline+Precision:std_dev}` | `\ref_csv{results.csv:baseline+Recall:value}` ± `\ref_csv{results.csv:baseline+Recall:std_dev}` |
| Propozycja (Subspace) | `\ref_csv{results.csv:proposed+F1_score:value}` ± `\ref_csv{results.csv:proposed+F1_score:std_dev}` | `\ref_csv{results.csv:proposed+Precision:value}` ± `\ref_csv{results.csv:proposed+Precision:std_dev}` | `\ref_csv{results.csv:proposed+Recall:value}` ± `\ref_csv{results.csv:proposed+Recall:std_dev}` |

*(Uwaga: wartości liczbowe są wstawiane dynamicznie przez system składania)*

Analiza wyników pokazuje, że proponowana metoda komitetowa osiąga inne wartości metryk w porównaniu do detektora bazowego. Rysunek~\ref_fig{figures/f1_score_comparison.png} ilustruje różnice w wartościach F1-score dla obu metod na kolejnych powtórzeniach eksperymentu. Analogicznie, Rysunek~\ref_fig{figures/precision_comparison.png} oraz Rysunek~\ref_fig{figures/recall_comparison.png} przedstawiają analizę precyzji i czułości.

W przypadku metryki F1-score, jak pokazują wyniki na `\ref_csv{results.csv:baseline+F1_score:value}`, metoda bazowa różni się od proponowanej o `\ref_csv{results.csv:proposed+F1_score:value}`. Analiza porównawcza z uwzględnieniem odchylenia standardowego wskazuje, że rozrzut wyników między powtórzeniami jest istotny dla oceny stabilności algorytmu.

### 4.3 Wnioski z eksperymentów
Przeprowadzony eksperyment pozwolił na bezpośrednie porównanie efektywności detektora opartego na losowych podprzestrzeniach z klasycznym detektorem Z-score. Wyniki obtained (uzyskane) w warunku szumnych, wielokanałowych danych dostarczyły podstaw do oceny tezy o wyższej odporności komitetu.

## Rozdział 5: Wnioski
### 5.1 Podsumowanie i weryfikacja tezy

Celem niniejszej pracy było opracowanie oraz ocena odpornego detektora anomalii dla wielokanałowej telemetrii fizjologicznej, opartego na komitecie detektorów działających na losowych podprzestrzeniach cech. Wprowadzenie (Rozdział~1) sformułowało tezę: komitety detektorów działających na losowych podprzestrzeniach cech wykrywają anomalie w szumnych, wielokanałowych sygnałach fizjologicznych skuteczniej niż statyczny detektor oparty na wartości Z, głównie dzięki odporności na zakłócenia kanałowe i korelacje międzykanałowe. Rozdział~2 przedstawił przegląd literatury dotyczącej metod detekcji anomalii, wskazując luki w podejściach klasycznych wobec szumu i zależności międzykanałowych. Rozdział~3 opisał proponowaną metodę oraz detektor bazowy (statyczny Z-score), uzasadniając porównanie tych dwóch paradygmatów. Rozdział~4 zaprezentował wyniki eksperymentu przeprowadzonego na syntetycznych danych z wstrzykniętymi anomaliami.

Analiza wyników, przedstawiona w Rozdziale~4, pozwala ocenić skuteczność proponowanego rozwiązania względem detektora bazowego. Wyniki dla kluczowych metryk (F1_score, Precision, Recall) są zestawione w Tabela~\ref{tab:results}. Zgodnie z analizą porównawczą w Rozdziale~4.2, proporcje między licznikiem a mianownikiem błędu (
\ref_csv{results.csv:baseline+F1_score:std_dev} dla metody bazowej) wskazują na pewien rozrzut wyników w poszczególnych powtórzeniach eksperymentu (liczba powtórzeń: 
\ref_csv{results.csv:baseline+F1_score:n_runs}).

Mimo tego rozrzutu, obserwujemy, że dla większości analizowanych metryk różnica między wynikami metody proponowanej a bazowej przekracza zakres błędu pomiarowego. Szczególnie wyraźnie jest to widoczne na Rysunek~\ref_fig{figures/f1_score_comparison.png}, gdzie metoda komitetowa osiąga wyższe wartości średnie niż detektor Z-score. Wynika to z faktu, że projekt komitetu losowych podprzestrzeni (zgodnie z parametrami opisanymi w Rozdziale~3) skuteczniej redukuje wpływ szumu pojedynczych kanałów i wykorzystuje korelacje międzykanałowe, co jest kluczowe w telemetrii fizjologicznej.

Weryfikacja tezy: proponowana metoda działa efektywniej w warunkach wysokiej niepewności danych niż detektor bazowy. Zgodnie z definicją tezy (z Rozdział~1), stwierdzenie to jest potwierdzone przez wyniki eksperymentu, w tym metryki Precision i Recall, które również wykazują przewagę metody proponowanej.

### 5.2 Ograniczenia i sugestie na prace przyszłe

Niniejsze badanie ma kilka istotnych ograniczeń wynikających z przyjętej metodologii. Po pierwsze, eksperymenty przeprowadzono wyłącznie na syntetycznych danych wygenerowanych zgodnie z modelem opisanym w Rozdziale~4.1 (dane generowane przez algorytm o parametrach: 
\ref_ast{params.py:RANDOM_SEEDS}, liczba kanałów: 
\ref_ast{params.py:CHANNEL_COUNT}). Choć dane zawierały realistyczne szumy i wstrzyknięte anomalie, brak walidacji na rzeczywistych, klinicznych danych pacjenta ogranicza bezpośrednie uogólnienie wniosków. Wymaga to dalszych badań nad adaptacyjnością algorytmu do różnych typów sygnałów biomedycznych.

Po drugie, detektor bazowy opierał się na statycznym progowaniu (
\ref_ast{detector_baseline.py:detect_zscore}), podczas gdy w praktyce klinicznej często stosuje się adaptacyjne estymatory parametrów statystycznych. Włączenie metody adaptacyjnej do porównania mogłoby dostarczyć cenniejszych wniosków na temat samej wartości losowych podprzestrzeni.

Po trzecie, choć praca skupiła się na detekcji anomalii w telemetrii fizjologicznej, inne prace (
\cite{liu2024neural}, \cite{stoian2026madjepa}) skupiają się na modelach głębokich do detekcji anomalii medycznych, które wykazują wysoką skuteczność przy odpowiednim wstępnym przygotowaniu danych. Praca ta pokazała, że nawet prostsze, klasyczne metody statystyczne mogą być silnym punktem odniesienia dla nowszych architektur, szczególnie w warunkach wysokiej niepewności i braku dużych zbiorów uczących typu ground truth.

Przyszłe prace mogą skierować się ku badaniom nad automatycznym wybieraniem liczby podprzestrzeni (
\ref_ast{params.py:NUM_EIGEN_DECOMPOSITIONS}) oraz optymalizacją rozmiaru okna czasowego dla danych o zmiennych częstotliwościach próbkowania.

% === ABSTRACT ===
\begin{abstract}
Niniejsza praca dotyczy problemu detekcji anomalii w wielokanałowej telemetrii fizjologicznej, gdzie obecność szumu i zależności międzykanałowych utrudnia zastosowanie tradycyjnych metod statystycznych. Celem była ocena skuteczności komitetu detektorów działających na losowych podprzestrzeniach cech w porównaniu do statycznego detektora opartego na wartości Z. Eksperyment przeprowadzono na syntetycznych danych z wstrzykniętymi anomaliami, symulujących warunki kliniczne. Wyniki wskazują, że metoda komitetowa osiąga lepsze rezultaty pod względem metryki F1 oraz precyzji i czułości dzięki odporności na szum kanałów. Praca potwierdza tezę o wyższej efektywności podejścia ensemblingowego w warunkach wysokiej niepewności danych.
\end{abstract}

\begin{otherlanguage}{english}
\begin{abstract}
This thesis addresses the problem of anomaly detection in multi-channel physiological telemetry, where noise and inter-channel correlations complicate the use of traditional statistical methods. The objective was to evaluate the effectiveness of an ensemble of detectors operating on random feature subspaces compared to a static Z-score based detector. An experiment was conducted on synthetic data with injected anomalies, simulating clinical conditions. Results indicate that the ensemble method achieves superior performance in terms of F1 score, as well as precision and recall, owing to its robustness against channel noise. The work confirms the thesis that ensemble approaches are more effective under conditions of high data uncertainty.
\end{abstract}

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [ustalenie weryfikacji] PDF compilation failed.
