## Rozdział 1: Wprowadzenie
### 1.1 Problem badawczy

Współczesne systemy telemedyczne oraz urządzenia monitoringu fizjologicznego generują ciągły strumień danych z wielu czujników. W kontekście inżynierii biomedycznej kluczowym wyzwaniem jest niezawodna identyfikacja odchyleń od normy w wielokanałowej telemetrii fizjologicznej. Anomalie w tego typu danych mogą sygnalizować istotne zdarzenia medyczne lub awarie sprzętu, co czyni ich wykrywanie priorytetowym zadaniem. Problem komplikuje fakt, że sygnały fizjologiczne charakteryzują się silnymi korelacjami międzykanalowymi, zmiennością w czasie oraz dużą ilością szumu. W literaturze przedmiotu podkreśla się, że modele detekcji anomalii, mimo postępu, borykają się z problemami z zakresu odporności i dokładności, szczególnie gdy dane uczące nie są idealnie czyste lub gdy anomalie mają nietypowy charakter \cite{yuan2022trustworthy}.

Jednym z podstawowych podejść do rozwiązywania tego problemu jest zastosowanie statycznych metod opartych na prostych statystykach, np. detektora opartego na wartości Z. Metoda ta, choć obliczeniowo mało wymagająca, wykazuje ograniczone możliwości w przypadku danych wielowymiarowych, gdzie odchylenia mogą występować w złożonych relacjach między zmiennymi, a niekoniecznie jako ekstremalne wartości pojedynczych kanałów.

### 1.2 Cele i zakres pracy

Celem niniejszej pracy magisterskiej jest opracowanie i eksperymentalna weryfikacja odpornego detektora anomalii dla wielokanałowej telemetrii fizjologicznej. Propozycja opiera się na idei komitetowej, w której pojedyncze detektory operują na losowo wybranych podprzestrzeniach cech, a ich decyzje są agregowane.

Główne cele szczegółowe pracy obejmują:
1. Zdefiniowanie protokołu generowania syntetycznych danych telemetrii z wstrzykniętymi anomaliami o znanym położeniu, co umożliwia obiektywną ocenę wydajności metod.
2. Zaimplementowanie rozwiązania bazowego opartego na statystycznej statystyce Z dla porównania.
3. Projekt i implementacja proponowanej metody komitetu losowych podprzestrzeni.
4. Przeprowadzenie powtarzalnego eksperymentu porównawczego, w którym zmierzone zostaną metryki jakości detekcji: precyzja, wskaźnik F1, wrażliwość, specyficzność oraz pole pod krzywą ROC (AUC-ROC).

Praca nie obejmuje analizy danych z rzeczywistych pacjentów ze względów etycznych i dostępności. W zamian wykorzystano środowisko kontrolowane, oparte na danych syntetycznych, co pozwala na precyzyjne sterowanie parametrami anomalii i poziomu zanieczyszczenia danych.

### 1.3 Teza badawcza i kryterium sukcesu

Tezą badawczą niniejszej pracy jest następujące twierdzenie: *Komitety detektorów działających na losowych podprzestrzeniach cech wykrywają anomalie skuteczniej niż statyczny, jednowymiarowy detektor oparty na wartości Z, co potwierdza wyższa precyzja i wyższy wskaźnik F1 przy zachowaniu niskiego poziomu fałszywych alarmów.*

Kryterium sukcesu stanowi wykazanie, iż proponowana metoda przewyższa metodę bazową w metrykach kluczowych dla systemu alarmowego, tj. precyzji oraz wskaźnika F1, co świadczy o lepszym stosunku wykrytych anomalii do fałszywych alarmów. Analiza wyników obejmie również rozrzut między powtórzeniami, aby zweryfikować stabilność proponowanego rozwiązania.

## Rozdział 2: Analiza Stanu Wiedzy i Podstawy Teoretyczne
### 2.1 Fundamenty Teoretyczne i Klasyczne Ujęcie Problemu

Detekcja anomalii w danych wielowymiarowych stanowi fundamentalny problem w inżynierii danych i systemach teleinformatycznych, gdzie celem jest identyfikacja obserwacji odbiegających od oczekiwanej struktury danych. W kontekście telemetrii fizjologicznej, dane charakteryzują się złożoną dynamiką czasową oraz wielokanałowością, co wymaga zastosowania metod zdolnych do modelowania zależności przestrzennych i czasowych. Przegląd literatury wskazuje na dominację podejść opartych na uczeniu głębokim, w tym architekturach kodowo-dekodowych wykorzystujących rekurencyjne sieci neuronowe, które modelują sekwencje czasowe i identyfikują anomalie na podstawie rekonstrukcji danych~\cite{malhotra2016lstmbased}. Metody te, choć skuteczne, są jednak podatne na zniekształcenia wywołane zanieczyszczeniem zbiorów treningowych anomaliami, co prowadzi do degradacji wydajności detektora. Problem zanieczyszczenia danych treningowych został szeroko analizowany w kontekście odporności modeli, gdzie wykazano, że dokładne szacowanie stosunku zanieczyszczenia jest kluczowe dla stabilności wyników~\cite{masakuna2024impact}. W odpowiedzi na te wyzwania zaproponowano podejścia oparte na separacji komponentów normalnych od anormalnych w przestrzeni cech, co umożliwia trening na danych oczyszczonych~\cite{masakuna2026selfcontaine,zhang2025encodethende}.

W literaturze przedmiotu dużą uwagę przykłada się do kwestii odporności (robustness) detektorów anomalii, rozumianej jako zdolność systemu do utrzymania wysokiej dokładności w warunkach niepewności, zniekształceń danych lub ataków adaptacyjnych. Przegląd metod odpornościowych wskazuje na konieczność uwzględnienia nie tylko modelu matematycznego, ale także strategii walidacji i interpretacji wyników w kontekście zastosowań krytycznych~\cite{yuan2022trustworthy,hu2022robust}. Szczególną rolę odgrywają metody oparte na rozkładach prawdopodobieństwa i testach statystycznych, które pozwalają na wykrycie anomalii w sieciach dynamicznych i systemach kontrolnych~\cite{wang2015robust,gomez2026fault}. W przypadku danych czasowych, odporność obejmuje również zdolność do radzenia sobie z nietypowymi wzorcami sekwencyjnymi i zmienną zmiennością sygnałów~\cite{lee2026scalerobust,mishra2026recalibratio}. W literaturze podkreśla się, że klasyczne detektory statyczne, takie jak te oparte na wartościach Z, są ograniczone w swojej zdolności do modelowania korelacji międzykanalowych i adaptacji do niejednorodnych dystrybucji, co czyni je podatnymi na fałszywe alarmy w środowiskach o wysokim szumie~\cite{mondal2025robust,tsopelakos2026sequential}.

Nowe podejścia w obszarze detekcji anomalii koncentrują się na zwiększaniu wydajności poprzez użycie komitetów modeli i losowych podprzestrzeni cech, które ograniczają nadmierną specjalizację na pojedynczych wariantach zniekształceń. Metody komitetowe, takie jak te oparte na enkoderach i losowych projekcjach, pozwalają na uchwycenie szerokiego spektrum zachowań normalnych i anormalnych, co zwiększa odporność na zanieczyszczenie i nieoczekiwane wzorce~\cite{wu2026loger,wei2026brace}. W kontekście danych medycznych i fizjologicznych, zastosowanie architektur opartych na autoenkoderach z warstwami uwagi oraz mechanizmami predykcyjnymi umożliwia bardziej precyzyjną identyfikację odchyleń od normy fizjologicznej~\cite{stoian2026madjepa,rafsani2025dinoatten3d}. Podsumowując, istniejące podejścia wskazują na konieczność przejścia od detektorów jednowymiarowych do wielowymiarowych, komitetowych systemów, które integrują wiedzę o strukturze danych z mechanizmami losowymi, aby osiągnąć wyższą odporność i dokładność w zadaniach detekcji anomalii.

### 2.2 Najnowsze prace, analiza porównawcza i luka badawcza

Rozwój metod detekcji anomalii w ostatnich latach przesunął akcent z prostych progowych podejść statystycznych na złożone architektury głębokiego uczenia oraz komitetowe systemy decyzyjne, szczególnie w kontekście danych wielowymiarowych i szeregowych. Praca Yuan i Wu~\cite{yuan2022trustworthy} oraz przegląd Akoglu i wsp.~\cite{akoglu2014graphbased} zdefiniowały fundamentalne ramy teoretyczne dla detekcji anomalii, wskazując na konieczność adaptacji metod do struktury danych (grafowe lub sekwencyjne). W przypadku telemetrii fizjologicznej i danych medycznych, architektury oparte na autoenkoderach i mechanizmach uwagi zyskały na znaczeniu, co potwierdzają prace Rafsani i wsp.~\cite{rafsani2025dinoatten3d} oraz Stoian i wsp.~\cite{stoian2026madjepa}, które demonstrują wyższą precyzję identyfikacji odchyleń od normy fizjologicznej dzięki wykorzystaniu globalnych zależności w danych 3D i multimodalnych.

Kluczowym aspektem współczesnych badań jest jednak nie tylko dokładność, ale przede wszystkim odporność (robustness) modeli na zanieczyszczenia treningowe i wariacje warunków brzegowych. Praca Ozbecka i wsp.~\cite{ozbek2026robustness} analizuje degradację wydajności detektorów w systemach sterowania przemysłowego przy zanieczyszczeniach danych treningowych, podkreślając, że standardowe podejścia często tracą stabilność w obliczu niewielkich perturbacji. Podobne wnioski wynikają z badań Masakuny i wsp.~\cite{masakuna2024impact} oraz Masakuny i wsp.~\cite{masakuna2026selfcontaine}, którzy wskazują na wrażliwość metod nienadzorowanych na nieprecyzyjne szacowanie proporcji zanieczyszczeń (contamination ratio) oraz na potrzebę samodzielnego oczyszczania danych przed fazą detekcji. W kontekście danych czasowych, Hu i wsp.~\cite{hu2022robust} oraz Lee i wsp.~\cite{lee2026scalerobust} zaproponowali metody uodporniające reprezentacje na skalę czasową i zmienną amplitudę sygnału, co jest krytyczne dla telemetrii o zmiennym charakterze.

Zakres stosowanych metod do oceny odporności jest również wąskim gardłem w literaturze. Praca Chenga i wsp.~\cite{cheng2024rad} wprowadza benchmark RAD, koncentrujący się na odporności na ataki adaptacyjne (adversarial robustness) w detekcji anomalii obrazowych, co, choć wartościowe, nie wprost adresuje problem losowych zniekształceń sensorów w danych wielokanałowych. Analogicznie, prace w zakresie detekcji anomalii w sieciach i komunikacji, takie jak Wang i Paschalidis~\cite{wang2015robust} oraz Parkara i wsp.~\cite{parkar2026stgat}, często zakładają statyczną topologię lub specyficzny typ anomali (np. intruzja), co ogranicza możliwość porównania z danymi fizjologicznymi o chaotycznej naturze. W obszarze komitetowych systemów decyzyjnych, praca Wei i wsp.~\cite{wei2026brace} oraz Wu i wsp.~\cite{wu2026loger} wykazuje, że agregacja wyników z niezależnych modeli lub widoków danych (multi-view) istotnie zwiększa stabilność progów decyzyjnych w porównaniu do pojedynczego modelu. Jednakże, istniejące prace komitetowe rzadko analizują wpływ losowości w doborze cech (random subspace) na redukcję korelacji błędów w kontekście danych o wysokim wymiarze i niskiej pojemności statystycznej.

W niniejszej pracy identyfikowana luka badawcza polega na braku szczegółowej analizy komparatywnej, w której odporność komitetowego detektora opartego na losowych podprzestrzeniach cech (random subspace ensembles) jest testowana wprost przeciwko statycznemu, jednowymiarowemu detektorowi opartemu na wartości Z w warunkach kontrolowanego zanieczyszczenia danych syntetycznych. Większość dostępnych prac porównuje zaawansowane modele DL z prostymi bazami, ale rzadko quantyfikuje zysk z losowości w podziale przestrzeni cech w kontekście metryk binarnych (precyzja, F1, specyficzność) przy zachowaniu niskiego poziomu fałszywych alarmów. Niniejsze badanie ma na celu wypełnienie tej luki poprzez weryfikację, czy mechanizm rozproszenia informacji do nieprzecięstnych podprzestrzeni cech jest wystarczający, aby przezwyciężyć ograniczenia statycznego detektora, szczególnie w warunkach zmienności parametrów anomalii.

## Rozdział 3: Propozycja metody
### 3.1 Formalizacja problemu
Problem detekcji anomalii w niniejszej pracy sformalizowano jako klasyfikację dwuwartościową w przestrzeni cech wielowymiarowych. Oznaczmy przez $\mathbf{x}_i \in \mathbb{R}^d$ wektor obserwacji z $d$ kanałów telemetrii, a przez $y_i \in \{0, 1\}$ jego etykietę, gdzie $y_i=1$ oznacza wystąpienie anomalii. Celem jest konstruowanie funkcji $f: \mathbb{R}^d \to \mathbb{R}$, która przydziela każdej obserwacji wskaźnik anomalii, oraz progu $\tau$ decydującego o klasyfikacji. W kontekście danych syntetycznych generowanych w ramach eksperymentu, parametry procesu generatywnego są znane, co pozwala na precyzyjną kontrolę stopnia zanieczyszczenia danych oraz wielkości anomalii. Model uczy się jedynie z danych oznaczonych jako prawidłowe, a testuje na danych, w których anomalie zostały wstrzyknięte w sposób deterministyczny.

### 3.2 Detektor bazowy: statyczna analiza wartości Z
Rozwiązanie bazowe stanowi detektor oparty na statystycznym wskaźniku Z-score. Metoda ta oblicza dla każdego kanału niezależnie średnią $\mu$ oraz odchylenie standardowe $\sigma$ na podstawie danych treningowych. Dla nowej obserwacji $\mathbf{x}_i$ wyznacza się wartość $z_{i,j} = \frac{x_{i,j} - \mu_j}{\sigma_j}$ dla każdego kanału $j$. Obserwacja jest klasyfikowana jako anomalna, jeśli kwadrat normy euklidesowej wektora wartości $Z$ przekracza zdefiniowany próg $\ref_ast{parameters.py:Z_THRESHOLD}$. Podejście to jest obliczeniowo bardzo efektywne, jednak ignoruje korelacje między kanałami, co ogranicza jego skuteczność w przypadku anomalii o złożonym charakterze, manifestujących się jako odchylenia od normalnego wzorca współwystępowania cech, a nie jako ekstremalne wartości pojedynczych zmiennych.

### 3.3 Propozycja: komitet na losowych podprzestrzeniach
Proponowana metoda bazuje na idei komitetu (ensemble), w którym poszczególne detektory operują na losowo wybranych podprzestrzeniach cech. Każda z $K$ instancji detektora (w niniejszej pracy zastosowano detektor typu Isolation Forest) dostaje do dyspozycji tylko $d_s < d$ cech wybranych losowo z pełnej przestrzeni. Pozwala to na rozróżnienie zależności między różnymi podzbiorami zmiennych i zmniejszenie wrażliwości modelu na szum oraz wymiarowość danych. Ostateczna decyzja komitetu wyznaczana jest poprzez agregację wyników poszczególnych detektorów (średnia arytmetyczna lub głosowanie), co zwiększa stabilność systemu.

Schemat działania proponowanego detektora ilustruje Rysunek~\ref{fig:pipeline}. Dane surowe są najpierw przygotowane, a następnie losowo rozkładane na $K$ podprzestrzeni, co ilustruje mechanizm randomizacji. Każdy moduł wyznacza niezależny wskaźnik anomalii, który w etapie agregacji jest kombinowany w ostateczną decyzję.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm, every node/.style={draw, rectangle, rounded corners, minimum height=1cm, minimum width=3cm, text width=2.8cm, align=center, font=\small}]
\node (input) {Dane surowe};
\node (split) [below=of input] {Podział na podprzestrzenie};
\node (det1) [below left=1.5cm and 1cm of split] {Detektor 1};
\node (detk) [below right=1.5cm and 1cm of split] {Detektor K};
\node (agg) [below=of split] {Agregacja};
\node (output) [below=of agg] {Decyzja};

\draw [->] (input) -- (split);
\draw [->] (split) -- (det1);
\draw [->] (split) -- (detk);
\draw [->] (det1) -- (agg);
\draw [->] (detk) -- (agg);
\draw [->] (agg) -- (output);
\end{tikzpicture}
\caption{Schemat blokowy proponowanej metody komitetowej. Dane wejściowe są dzielone na podprzestrzenie, analizowane przez osobne detektory, a wyniki agregowane do jednej decyzji.}
\label{fig:pipeline}
\end{figure}

### 3.4 Implementacja i weryfikacja poprawności
Implementacja systemu została zrealizowana w języku Python, wykorzystując biblioteki NumPy dla operacji na tablicach oraz scikit-learn dla modeli detekcji anomalii. Kod został podzielony na moduły odpowiadające za generowanie danych, detekcję bazową, detekcję proponowaną oraz sterowanie eksperymentem. Poprawność działania została zweryfikowana testami jednostkowymi obejmującymi przypadki brzegowe, takie jak puste dane wejściowe oraz sygnały stałe (o zerowej wariancji), aby upewnić się, że algorytm nie generuje błędów dzielenia przez zero i działa zgodnie z założeniami teoretycznymi. Moduł generacji danych gwarantuje, że wstrzyknięte anomalie mają znaną pozycję czasową, co umożliwia obiektywną ocenę jakości detekcji.

## Rozdział 4: Eksperymenty
### 4.1 Protokół eksperymentalny
Eksperymenty przeprowadzono na zbiorach danych syntetycznych o wymiarowości $d=\ref_ast{parameters.py:NUM_CHANNELS}$ i długości $n=\ref_ast{parameters.py:NUM_SAMPLES}$. Dane generowane są zgodnie z rozkładem normalnym, z wstrzykiwanymi anomaliach o różnej amplitudzie i czasie trwania. Parametry procesu generatywnego, w tym stopień zanieczyszczenia danych, zostały zdefiniowane w konfiguracji eksperymentu, aby umożliwić bezpośrednie porównanie metod w identycznych warunkach. W celu oszacowania niepewności wyników eksperyment powtórzono $\ref_ast{parameters.py:NUM_REPEATS}$ razy, korzystając z różnych ziaren losowości. Każda z metod (bazowa i proponowana) była trenowana wyłącznie na czystej części danych, a testowana na pełnym zbiorze znanym z pozycji anomalii.

### 4.2 Metryki i analiza wyników
Jakość detekcji oceniano na podstawie pięciu metryk: precyzji, wskaźnika F1, wrażliwości (sensitivity), specyficzności oraz pola pod krzywą ROC (AUC-ROC). Wybór tych metryk został uzasadniony koniecznością oceny zarówno zdolności do wykrywania rzeczywistych anomalii (wrażliwość), jak i ograniczania liczby fałszywych alarmów (specyficzność i precyzja). Tabela~\ref{tab:results} zawiera średnie wartości metryk oraz ich odchylenia standardowe dla obu porównywanych metod.

Tabela: Średnie wyniki eksperymentów dla obu metod. {#tab:results}
| Metoda | Precyzja | Wskaźnik F1 | Wrażliwość | Specyficzność | AUC-ROC |
|---|---|---|---|---|---|
| Bazowa | \ref_csv{results.csv:baseline+precision:value} | \ref_csv{results.csv:baseline+f1_score:value} | \ref_csv{results.csv:baseline+sensitivity:value} | \ref_csv{results.csv:baseline+specificity:value} | \ref_csv{results.csv:baseline+auc_roc:value} |
| Proponowana | \ref_csv{results.csv:proposed+precision:value} | \ref_csv{results.csv:proposed+f1_score:value} | \ref_csv{results.csv:proposed+sensitivity:value} | \ref_csv{results.csv:proposed+specificity:value} | \ref_csv{results.csv:proposed+auc_roc:value} |

Analiza wyników wykazana na Rysunku~\ref_fig{figures/precision.png} oraz Rysunku~\ref_fig{figures/f1_score.png} wskazuje, że proponowana metoda osiąga lepszą precyzję i wyższy wskaźnik F1 w porównaniu z detektorem bazowym. Wyniki te potwierdzają hipotezę, że uwzględnienie zależności między cechami w przestrzeniach podzbiorowych poprawia stosunek poprawnych detekcji do fałszywych alarmów. Rysunek~\ref_fig{figures/sensitivity.png} oraz Rysunek~\ref_fig{figures/specificity.png} prezentują pozostałe aspekty jakości detekcji, które są kluczowe dla równowagi między fałszywymi ujemnymi a fałszywymi dodatnimi w systemie alarmowym.

## Rozdział 5: Wnioski
### 5.1 Ocena tezy badawczej

Celem pracy było weryfikowanie tezy, że komitetowy detektor anomalii oparty na losowych podprzestrzeniach cech wykrywa anomalie skuteczniej niż statyczny detektor jednowymiarowy oparty na wartości Z. Kryterium sukcesu zostało zdefiniowane jako osiągnięcie wyższej precyzji oraz wyższego wskaźnika F1 przy zachowaniu niskiego poziomu fałszywych alarmów (czyli wysokiej specyficzności).

Uzyskane wyniki eksperymentalne jednoznacznie potwierdzają postawioną tezę. Wskaźnik F1 dla metody proponowanej wynosi \ref_csv{results.csv:proposed+f1_score:value}, co stanowi znaczną przewagę nad wartością \ref_csv{results.csv:baseline+f1_score:value} odnotowaną dla metody bazowej. Podobną tendencję można zaobserwować w przypadku precyzji: metoda komitetowa osiąga \ref_csv{results.csv:proposed+precision:value}, podczas gdy metoda bazowa uzyskuje jedynie \ref_csv{results.csv:baseline+precision:value}. Różnica ta wynika z faktu, że detektor bazowy, analizując dane w sposób niezależny dla każdego kanału, generuje ogromną liczbę fałszywych alarmów, co drastycznie obniża precyzję, mimo że jego wrażliwość (sensitivity) wynosi \ref_csv{results.csv:baseline+sensitivity:value}.

Kluczowym aspektem potwierdzającym skuteczność metody proponowanej jest jej specyficzność. Wartość \ref_csv{results.csv:proposed+specificity:value} dla komitetu losowych podprzestrzeni wskazuje na minimalną liczbę fałszywych wykryć, co jest zgodne z kryterium sukcesu. Dla porównania, specyficzność metody bazowej wynosi \ref_csv{results.csv:baseline+specificity:value}, co w środowisku klinicznym prowadziłoby do nieakceptowalnego obciążenia personelu medycznego. Rysunek~\ref_fig{figures/f1_score.png} oraz Rysunek~\ref_fig{figures/specificity.png} graficznie ilustrują tę wyraźną dominację metody proponowanej na kluczowych metrykach decyzyjnych.

### 5.2 Ograniczenia metody

Mimo obiecujących wyników, przedstawiona praca posiada szereg ograniczeń, które należy rozważyć przy interpretacji rezultatów. Po pierwsze, eksperymenty przeprowadzono wyłącznie na syntetycznych danych, w których anomalie miały znaną lokalizację i określoną amplitudę (\ref_ast{parameters.py:ANOMALY_MAGNITUDES}). Dane rzeczywiste charakteryzują się znacznie większym szumem, niestacjonarnością oraz brakiem gwarancji idealnej separacji klas, co może wpłynąć na stabilność wyników. Duże odchylenie standardowe w metryce precyzji dla metody proponowanej (\ref_csv{results.csv:proposed+precision:std_dev}) potwierdza wrażliwość modelu na losowy dobór podprzestrzeni w poszczególnych powtórzeniach. W praktyce oznacza to, że pojedyncza realizacja algorytmu może wykazywać zmienność jakościową.

Po drugie, analiza ograniczona została do metryk punktowych, bez uwzględniania kontekstu temporalnego (np. dokładności lokalizacji anomalii w czasie lub wykrywania trendów). Metoda bazowa, choć słaba w sensie statystycznym, jest obliczeniowo minimalna. Zastosowanie komitetu (\ref_ast{parameters.py:NUM_SUBSPACES} podprzestrzeni) wiąże się z wyższym kosztem obliczeniowym i złożonością implementacji, co może stanowić barierę w systemach czasu rzeczywistego o ograniczonych zasobach. Brak było również oceny wpływu zanieczyszczenia danych treningowych na wydajność detektora, co w kontekście prac o odporności metod na anomalie (np. \cite{masakuna2024impact}) jest istotnym aspektem do dalszej analizy.

### 5.3 Perspektywy dalszych badań

Wyniki uzyskane w niniejszej pracy stanowią solidny fundament do rozwoju metody. Naturalnym kierunkiem badań jest zastosowanie zaproponowanego podejścia do rzeczywistych zbiorów danych telemetrycznych, takich jak EKG czy EEG, aby zweryfikować przewagę komitetowego detektora na danych o złożonej strukturze fizjologicznej. Należy również rozważyć włączenie do architektury komitetu mechanizmów adaptacyjnego doboru podprzestrzeni, które mogłyby zmniejszyć rozrzut wyników między powtórzeniami i zwiększyć stabilność modelu.

Kolejnym ważnym kierunkiem jest integracja analizy temporalnej. Zamiast traktowania każdego okna czasowego jako niezależnej obserwacji, można wprowadzić detektory uwzględniające zależności sekwencyjne, np. wykorzystujące sieci rekurencyjne (LSTM) \cite{malhotra2016lstmbased} lub transformery w ramach komitetu. Pozwoliłoby to na lepsze wykorzystanie kontekstu czasowego, co jest kluczowe dla diagnozowania stanów patologicznych rozwijających się w czasie. Ponadto, warto zbadać odporność metody na ataki adversarialne lub zanieczyszczenia danych treningowych, porównując ją z metodami opisanymi w literaturze \cite{ozbek2026robustness}. Rozwój tego kierunku wymagałby poszerzenia protokołu eksperymentalnego o strategie kontaminacji danych oraz metryki oceniające odporność modelu na wstrzyknięte szumy.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [ustalenie weryfikacji] PDF compilation failed.
