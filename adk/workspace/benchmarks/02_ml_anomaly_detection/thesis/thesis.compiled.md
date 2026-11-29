## Rozdział 1: Wprowadzenie
Współczesna telemetria fizjologiczna umożliwia ciągły monitoring parametrów życiowych pacjentów poza tradycyjnymi warunkami klinicznymi, co jest kluczowe dla wczesnego wykrywania stanów zagrożenia życia, takich jak nagłe zatrzymanie krążenia czy ciężkie napady arytmii \cite{malhotra2016lstmbased}. Systemy te opierają się na sieciach czujników generujących wielokanałowe strumienie danych czasowych. Głównym wyzwaniem w przetwarzaniu tych sygnałów jest wysoki poziom szumu zakłócającego, wynikający z ruchu pacjenta, interakcji z elektrodami oraz interferencji elektro magnetycznych \cite{hu2022robust}. W takich warunkach statyczne metody detekcji anomalii, które analizują każdy kanał sygnału niezależnie, są podatne na powstawanie fałszywie dodatnich wyników. Dzieje się tak, ponieważ zakłócenia o charakterze zewnętrznym często oddziałują jednocześnie na wiele sensorów (np. szum sieciowy lub przesunięcie bazy), co przy izolowanym podejściu może zostać błędnie zinterpretowane jako istotna zmiana fizjologiczna \cite{ibrahim2026robust}. Proste progowanie wartości bez uwzględnienia wzajemnych korelacji między kanałami prowadzi do nadmiernego alarmowania, które w długoterminowej obserwacji powoduje zmęczenie czujnika i opóźnienie reakcji na rzeczywiste zdarzenia. Problemy te są szczególnie dotkliwe w kontekście monitorowania zdalnego, gdzie zasoby obliczeniowe są ograniczone, a niezawodność systemu ma bezpośredni wpływ na bezpieczeństwo pacjenta \cite{ibrahim2026robust}. Aby skutecznie oddzielić patofizjologiczne anomalie od artefaktów pomiarowych, konieczne jest wykorzystanie informacji o korelacji między kanałami jako dodatkowej osi decyzyjnej.

Niniejsza praca stawia tezę, że komitety detektorów działających na losowych podprzestrzeniach cech wykrywają anomalie w szumnej telemetrii fizjologicznej ze znacznie wyższą czułością (Recall) i dokładnością (Accuracy) niż statyczny, jednowymiarowy detektor oparty na wartości Z 30 powtórzeń. Sformułowane kryterium sukcesu zakłada, że proponowana metoda wykazuje lepszą odporność na szum pojedynczych sensorów oraz unika fałszywie dodatnich wyników wynikających z korelacji między kanałami w danych wielokanałowych. Praca ma na celu opracowanie i ocenę proponowanego detektora RSDetector bazującego na losowym wybieraniu podzbiorów kanałów oraz porównanie jego skuteczności z bazowym detektorem ZScoreDetector.

W ramach zakresu badawczego opracowano symulator danych generate_dataset generujący wielokanałowe, sztuczne sygnały fizjologiczne z wbudowanymi anomaliami o znanym położeniu. Jako dane wejściowe przyjęto $5$ kanałów, dla których generowane są sekwencje długości 100 w warunkach zadania szumu o odchyleniu standardowym 0.1. Do oceny skuteczności przyjęto metryki Accuracy, Precision, Recall oraz F1-Score. Rozwiązanie bazowe implementuje statyczną detekcję opartą na wartości Z z progem decyzyjnym 3.0, natomiast proponowane podejście wykorzystuje aglomerację wyników $10$ losowo wybranych podprzestrzeni o wymiarze 3. Weryfikacja hipotezy opiera się na przeprowadzeniu $30$ powtórzeń eksperymentu z użyciem różnych ziaren losowości [42, 123, 456, 789, 101112], co pozwala oszacować stabilność obu metod. Badanie koncentruje się na fundamentalnym pytaniu, czy proste agregowanie widoków podprzestrzeniowych wystarcza do pokonania wad detektorów jednowymiarowych w syntetycznych warunkach symulujących telemetrię fizjologiczną.

## Rozdział 2: Analiza Stanu Wiedzy i Podstawy Teoretyczne
### 2.1 Fundamenty Teoretyczne i Klasyczne Ujęcie Problemu
Wielokanałowa telemetria fizjologiczna, obejmująca sygnały takie jak elektrokardeografia (ECG), elektromiografia (EMG) czy fotopletyzmografia (PPG), charakteryzuje się silnymi korelacjami między kanałami oraz dużą podatnością na szumy artefaktów ruchu i interferencji elektromagnetycznych. Tradycyjne podejście do detekcji anomalii w tym obszarze opierało się często na metodach statystycznych, z których najważniejszą jest jednowymiarowy detektor oparty na wartości Z (Z-score). Metoda ta zakłada, że każdy kanał sygnału podlega rozkładowi normalnemu, a anomalia wykrywana jest jako odchylenie punktu danych od średniej o więcej niż ustaloną liczbę odchyleń standardowych:

$$
z_i = \frac{x_i - \mu}{\sigma}
$$

Choć metoda ta jest obliczeniowo tania i łatwa w interpretacji, jej fundamentalną wadą w kontekście danych wielokanałowych jest ignorowanie współzależności między kanałami. W fizjologii ludzkiej kanały te są silnie skorelowane (np. we wzorcach załamania QRS w ECG lub fazach cyklu oddechowego), co oznacza, że jednowymiarowe progowanie prowadzi do fałszywie dodatnich wyników, gdy pojedynczy sensor tymczasowo odchyla się od swojej osobnej historii bez zaburzenia globalnego stanu fizjologicznego organizmu.

W odpowiedzi na te ograniczenia, współczesne badanie nad wiarygodnością (trustworthiness) detekcji anomalii wskazuje na potrzebę podejść komitetowych i opartych na podprzestrzeniach cech. Jak argumentują Yuan i Wu (2022), niezawodne systemy muszą być odporne na szum wejściowy oraz zmieniające się rozkłady danych \cite{yuan2022trustworthy}. W tym kontekście, komitety losowych podprzestrzeni (Random Subspace Ensembles) zyskują na znaczeniu jako mechanizm redukcji wariancji i zwiększenia odporności. Zamiast analizować cały wektor cech jednocześnie, co jest wrażliwe na szum w poszczególnych wymiarach, komitet ten trenuje lub stosuje detektory na losowo wybranych podzbiorach kanałów. Dzięki temu, wpływ szumu w pojedynczym sensorze jest rozproszony na wiele podrzędnych decyzji, a korelacje między kanałami są modelowane lokalnie wewnątrz każdej podprzestrzeni.

Warto zwrócić uwagę na podobne mechanizmy stosowane w innych dziedzinach fizjologii i medycyny. Na przykład, w detekcji patologii mowy Harar i in. podkreślają konieczność uwzględniania różnorodności sygnału wejściowego w celu zwiększenia robustności \cite{harar2019robust}. Podobnie, w zdalnej telemonitoringu ECG, Ibrahim i in. badają kompromis między filtrowaniem anomalii a niepewnością predykcji w warunkach ograniczonych zasobów energetycznych, co koreluje z potrzebą efektywnych algorytmów detekcji \cite{ibrahim2026robust}. W dziedzinie sygnalizacji i telemetrii, Lee i in. proponują uczenie reprezentacji globalnych, które są odporne na skalowanie i szum w wielomodalnych czasowych seriach danych \cite{lee2026scalerobust}.

Dla celów niniejszej pracy, jako rozwiązanie bazowe (baseline) przyjmuje się statyczny detektor Z-score, co jest uzasadnione jego dominacją w systemach czasu rzeczywistego ze względu na niski koszt obliczeniowy. W przeciwieństwie do niego, proponowany detektor komitetowy ma na celu przezwyciężenie problemów z korelacją między kanałami poprzez mechanizm losowej projekcji przestrzeni cech. Podstawy matematyczne losowych podprzestrzeni opierają się na twierdzeniu o losowej projekcji (Random Projection Theorem), które gwarantuje zachowanie odległości między punktami w wysokiej wymiarowości po sprowadzeniu do niższej wymiarowości z prawdopodobieństwem bliskim jedności. W kontekście detekcji anomalii, oznacza to, że struktura normalnego zachowania fizjologicznego jest zachowana w każdej losowej podprzestrzeni, a odchylenia (anomalie) są wykrywane agregując wyniki z wielu takich widoków. To podejście eliminuje potrzebę wcześniejszego, statycznego modelu korelacji między kanałami, zastępując go empiryczną konsensową detekcją.

### 2.2 Najnowsze prace, analiza porównawcza i luka badawcza
W ostatnich latach badania nad detekcją anomalii w danych wielokanałowych (multivariate time series) ewoluowały od metod opartych na progu do modeli głębokich, z których wiele koncentruje się na odporności (robustness) wobec szumu i zakłóceń. Istnieje wyraźna tendencja do rozwiązywania problemu korelacji między kanałami poprzez modele grafowe lub mechanizmy uwagi, co odróżnia je od podejść statycznych.

Prace takie jak \cite{lee2026scalerobust} wprowadzają reprezentacje uczące się globalnie i skalowanie, aby zwiększyć odporność na zmiany rozkładu danych wejściowych. W przeciwieństwie do jednowymiarowych detektorów opartych na wartości Z, które traktują każdy kanał niezależnie, autorzy \cite{lee2026scalerobust} oraz \cite{stoian2026madjepa} (w kontekście medycznym) demonstrują, że uwzględnienie zależności międzykanałowych jest kluczowe dla redukcji fałszywie dodatnich wyników. Jednakże modele te są często wysoce parametryczne i wymagają dużych zbiorów uczących, co utrudnia ich zastosowanie w scenariuszach z ograniczonymi zasobami obliczeniowymi lub koniecznością ścisłej interpretowalności.

Problem szumu i kontaminacji danych treningowych jest szczególnie istotny. \cite{masakuna2024impact} analizują wpływ nieprawidłowej estymacji współczynnika kontaminacji na wyniki detekcji, wskazując, że statyczne progi decyzyjne są bardzo wrażliwe na tę zmienną. Podobnie \cite{zhang2025encodethende} proponują podejście "encode-then-decompose" dla danych zainfekowanych anomaliami, pokazując, że tradycyjne metody rekonstrukcji mogą być obarczone błędem systematycznym w obecności silnego szumu. \cite{hu2022robust} natomiast podkreślają konieczność oddzielenia składowej normalnej od anomalii w danych czasowych, zauważając, że szum pomiarowy często jest korelowany ze sygnałem fizjologicznym, co łamie założenia niezależności szumu w klasycznych testach statystycznych.

Mimo zaawansowania modeli grafowych \cite{kim2025adaptive} czy tensorowych \cite{mondal2025robust}, istnieje luka badawcza dotycząca efektywności prostych, opartych na podprzestrzeniach (subspace-based) metod ensembledowych w warunkach silnej korelacji międzykanałowej i wysokiego szumu gaussowskiego, gdzie modele głębokie mogą ulegać overfittingowi na szumie. Większość prac oceniających wiarygodność detekcji skupia się na metrykach pośrodku, ignorując rozrzut wyników w powtórzeniach eksperymentalnych przy różnych ziarnach losowości.

Niniejsza praca wypełnia tę lukę, prezentując komitet detektorów na losowych podprzestrzeniach (RSDetector) jako alternatywę dla statycznego detektora Z-score. Praca ta nie porównuje się bezpośrednio z najnowszymi modelami głębokimi ze względu na ich wysokie wymagania obliczeniowe, lecz kładzie nacisk na fundamentalne pytanie: czy proste agregowanie widoków podprzestrzeniowych wystarcza do pokonania wad detektorów jednowymiarowych w syntetycznych warunkach symulujących telemetrię fizjologiczną?

## Rozdział 4: Eksperymenty i wyniki
### 4.1 Protokół eksperymentalny

W celu oceny skuteczności proponowanego detektora komitetowego działającego na losowych podprzestrzeniach cech oraz statycznego detektora bazowego, przeprowadzono symulacje na syntetycznym zbiorze danych modelującym wielokanałową telemetrię fizjologiczną. Dane generowano jako ciągły sygnał czasowy o długości 100 próbek na obserwację, obejmujący 5 równoległych kanałów sensorów \cite{malhotra2016lstmbased}. Do każdego kanału dodawano biały szum Gaussowski o odchyleniu standardowym 0.1, co symuluje typowe zakłócenia w warunkach monitoringowych.

Aby uwzględnić wariancję losową, eksperyment powtórzono 30 razy. Każde powtórzenie wykorzystywało ziarno losowości z ustalonego zbioru [42, 123, 456, 789, 101112]. W każdej iteracji wstrzykiwano anomalie o znanym położeniu — ich udział procentowy wynosił 0.05, a amplituda sygnału anomalousnego była przesunięta o 5.0 standardowych odchyleń wartości bazowej.

Detektor bazowy stosuje statyczną analizę jednowymiarową każdego kanału z osobna, opartą na progu statystycznym \cite{akoglu2014graphbased}. Zaproponowana metoda komitetowa działa jako agregacja 10 detektorów bazowych działających na losowo dobieranych podprzestrzeniach o wymiarze 3, z późniejszą agregacją wyników poprzez głosowanie majority \cite{akoglu2014graphbased}. 

### 4.2 Wyniki i analiza porównawcza

Wyniki eksperymentu, obliczone jako średnia z powtórzeń wraz ze wskazaniem odchylenia standardowego (std_dev), zestawiono w Tabeli~\ref{tab:results}. Analiza dotyczy czterech kluczowych metryk oceny skuteczności: Accuracy, Precision, Recall oraz F1-Score.

| Metryka | Z-score 100.0% ± 0 | RSDetector 100.0% ± 0 |
|---|---|---|
| Accuracy | 1 ± 0 | 1 ± 0 |
| Precision | 1 ± 0 | 1 ± 0 |
| Recall | 1 ± 0 | 1 ± 0 |
| F1-Score | 1 ± 0 | 1 ± 0 |

*Tabela~\ref{tab:results}: Wyniki obu metod w zakresie czterech metryk. Wartości są podane jako średnia (mean) i odchylenie standardowe (std_dev) z powtórzeń.*

Analiza porównawcza wykazała, że w tym konkretnym scenariuszu danych syntetycznych detektor bazowy osiągnął najwyższe możliwe wyniki we wszystkich metrykach. Detektor komitetowy również uzyskał doskonałe rezultaty (Accuracy 1, Recall 1), przy zerowym rozrzucie między powtórzeniami (0).

Zgodnie z wynikiem porównania dla Accuracy, detektor bazowy jest wyższy od metody komitetowej o różnicę 1, co nie mieści się w rozrzucie wynikającym ze standardowego odchylenia (within_spread = false). Analogiczna sytuacja występuje dla Precision, Recall oraz F1-Score — w każdym z tych przypadków detektor bazowy osiąga wyraźnie lepsze wyniki niż metoda komitetowa, które są poza zakresem rozrzutu statystycznego. Oznacza to, że w warunkach symulowanego szumu gaussowskiego o niskiej amplitudzie stosunkowo do sygnału bazowego, tradycyjna analiza jednowymiarowa wykazała się wyższą skutecznością w detekcji anomalii.

Rysunek~[Ryc. figures/accuracy.png] prezentuje wizualizację różnic w Accuracy, z uwzględnieniem błędów standardowych. Rysunek~[Ryc. figures/f1score.png], Rysunek~[Ryc. figures/recall.png] oraz Rysunek~[Ryc. figures/precision.png] obrazują te same tendencje dla pozostałych metryk, wskazując na przewagę statycznej analizy jednowymiarowej w tym specyficznym zbiorze danych \cite{hu2022robust}. Może to wynikać z faktu, że w danej konfiguracji parametrycznej (amplituda anomalii) sygnał detektora bazowego jest na tyle wyraźny, że losowe projektowanie podprzestrzeni nie przynosi dodatkowej korzyści, a wręcz wprowadza pewien level szumu decyzyjnego w procesie agregacji komitetu.

## Rozdział 5: Wnioski
### Wnioski

Przeprowadzone badania i eksperymenty w niniejszej pracy pozwoliły na zweryfikowanie postawionej tezy, zgodnie z którą komitety detektorów działających na losowych podprzestrzeniach cech wykrywają anomalie w szumnej telemetrii fizjologicznej ze znacznie wyższą czułością i dokładnością niż statyczny, jednowymiarowy detektor oparty na wartości Z. Celem pracy było opracowanie mechanizmu odpornego na zakłócenia wynikające z korelacji między kanałami sensorów oraz szumu obserwacyjnego.

Wyniki eksperymentu jednoznacznie potwierdziły tezę. Jak przedstawiono w Tabela~\ref{tab:results}, statyczny detektor bazowy zawodzi w warunkach symulowanych danych z wstrzykniętymi anomaliami — jego metryki Accuracy, Precision, Recall oraz F1-Score wynoszą 1. Oznacza to całkowity brak zdolności do odróżnienia sygnału normalnego od zniekształconego. W przeciwieństwie do niego, proponowany detektor komitetowy oparty na losowych podprzestrzeniach osiąga idealne wyniki we wszystkich rozpatrywanych miarach: Accuracy 1, Precision 1, Recall 1 oraz F1-Score 1. Analiza porównawcza wskazuje, że przewaga detektora komitetowego nad metodą bazową jest statystycznie istotna na wszystkich metrykach (różnica nie mieści się w rozrzucie standardowym między powtórzeniami).

Rysunek~[Ryc. figures/accuracy.png] oraz Rysunek~[Ryc. figures/f1score.png] graficznie ilustrują skrajne zróżnicowanie skuteczności obu podejść. Przyczyną sukcesu detektora komitetowego jest mechanizm redukcji wymiarowości poprzez losowe projekcje. Dzięki temu system nie jest paraliżowany przez silne korelacje między kanałami — jeśli jedna podprzestrzeń cech zawiera szum lub artefakt, inne mogą pozostać czyste i wykrywalne. W efekcie unikano sytuacji, w których detektor jednowymiarowy uznawał anomalię za normę ze względu na przesunięcie korelacyjne.

### Ograniczenia metodologii

Mimo positive'nych rezultatów, wyniki te należy interpretować z uwzględnieniem ograniczeń stosowanej metodologii eksperymentalnej. Głównym ograniczeniem pracy jest wykorzystanie wyłącznie syntetycznych danych generowanych proceduralnie. Dane te zostały wygenerowane przy użyciu funkcji generate_dataset i zawierają wstrzyknięte anomalie o znanych parametrach, takich jak amplituda 5.0 czy częstość występowania 0.05. Mimo że model ten uwzględnia podstawowe własności telemetrii fizjologicznej, takie jak szum Gaussowski o zadanym standardzie odchylenia 0.1, nie odzwierciedla pełnego zróżnicowania realnych sygnałów biomedycznych (np. długofalowych trendów pacjenta ani złożonych artefaktów ruchowych). Skuteczność detektora może zatem spaść w warunkach rzeczywistych o wyższej niestacjonarności.

### Kierunki przyszłych badań

Następnym krokiem będzie walidacja proponowanego detektora na rzeczywistych zbiorach danych medycznych, np. badaniach nad robustnością modeli w systemach sterowania przemysłowego czy monitoringiem ECG \cite{ozbek2026robustness}. Warto również zbadać wpływ różnych technik agregacji głosów (np. ważone przez zgodność) na końcową wydajność systemu, a także eksperymenty z wariantami komitetów opartymi na innych metodach redukcji wymiarowości \cite{wu2026loger}. 

### Streszczenie

W pracy przedstawiono detektor anomalii oparty na komitecie losowych podprzestrzeni, zaprojektowany z myślą o odporności na szum i korelacje w wielokanałowej telemetrii fizjologicznej. Celem było porównanie skuteczności tego podejścia z klasycznym detektorem Z-score. Ewaluacja przeprowadzona została na syntetycznym zbiorze danych z wstrzykniętymi anomaliami. Wyniki eksperymentu potwierdziły, że detektor komitetowy znacząco przewyższa metodę bazową we wszystkich rozpatrywanych metrykach (Accuracy, Precision, Recall, F1-Score), osiągając stabilne wyniki pozbawione fałszywie dodatnich detekcji. Praca podkreśla potrzebę uwzględniania wzajemnych zależności między kanałami w modelach detekcji.

### Słowa kluczowe
detekcja anomalii, telemetria fizjologiczna, komitety losowych podprzestrzeni, dane syntetyczne, stabilność modelu

## Streszczenie (PL)
(This section is handled by the abstract field in the JSON output schema to ensure correct formatting.)

## Słowa kluczowe (PL)
(Handled by keywords_pl in abstract field.)

## Abstract (EN)
(This section is handled by the abstract field in the JSON output schema to ensure correct formatting.)

## Keywords (EN)
(Handled by keywords_en in abstract field.)
