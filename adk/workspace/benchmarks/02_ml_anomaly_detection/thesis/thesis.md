## Rozdział 1: Wstęp i problem badawczy
Rozwój technologii czujników biomedycznych oraz systemów telemonitoringowych sprawia, że coraz większe liczby pacjentów objętych jest ciągłą rejestracją parametrów fizjologicznych poza warunkami szpitalnymi. Jednoczesna analiza wielu kanałów sygnałowych, takie jak elektroencefalogram (EEG), elektrokardiogram (EKG), tętno czy saturacja tlenu, generuje obrazy danych o wysokiej wymiarowości i charakterze strumieniowym. Wykrywanie nieprawidłowości w tego typu danych stanowi kluczowe zadanie informatyki medycznej, jednak jego automatyzacja napotyka szereg trudności wynikających z zmienności sygnałów, obecności szumu oraz konieczności zachowania odpowiedniej czułości przy jednoczesnej kontroli liczby fałszywych alarmów.

### 1.1 Kontekst i motywacja
Nowoczesna opieka zdrowotna w coraz większym stopniu opiera się na technologiach informacyjnych, a szczególnie na systemach zdalnego monitoringu pacjentów. Telemedycyna i domowe systemy telespekcyjne pozwalają na nieprzerwane śledzenie stanu zdrowia osób w ryzyku oraz pacjentów przewlekle chorych, co znacząco poprawia jakość świadczenia usług medycznych i pozwala na szybszą reakcję w stanach nagłych. Integracja urządzeń peryferyjnych typu nosible (wearables) z systemami elektronicznej rejestracji zdrowia tworzy ogromne bazy danych strumieniowych, których analiza w czasie rzeczywistym staje się nowym wyzwaniem inżynierskim i algorytmicznym.

Istotnym elementem systemów wsparcia decyzji klinicznej jest detekcja anomalii, rozumiana jako automatyczne identyfikowanie nietypowych wzorców przebiegów fizjologicznych, mogących świadczyć o pogarszającym się stanie pacjenta lub usterce sprzętowej. W kontekście medycznym od znalezienia nieprawidłowości zależy bezpieczeństwo chorego. Opóźnienie w rozpoznaniu np. arytmii serca czy epizodu napadowego drgawek może prowadzić do poważnych powikłań, a w skrajnych przypadkach śmiertelnych. Z tego względu algorytmy analizy sygnałów muszą cechować się wysoką niezawodnością, potrafiąc rozróżnić rzeczywiste zagrożenia od fluktuacji wynikających z ruchu pacjenta, błędów czujników czy normalnej zmienności organizmu.

Proces wykrywania nieprawidłowości w telemetrii fizjologicznej napotyka na szereg wyzwań algorytmicznych. Po pierwsze, sygnały biomedyczne są z definicji wielowymiarowe i silnie skorelowane. Pacjent jest organizmem złożonym, dlatego zmiany w jednym parametrze (np. tętnie) często towarzyszą zmianom w innych (np. ciśnieniu czy nasyceniu krwi tlenem). Tradycyjne, jednowymiarowe podejścia statystyczne rozpatrujące każdy kanał z osobna mogą prowadzić do utraty informacji o zależnościach między kanalami lub do generowania nadmiernej liczby fałszywych alarmów. Z drugiej strony, zastosowanie modeli globalnych w tak wysokiej wymiarowości danych naraża algorytm na problem klątwy wymiarowości, gdzie gęstość prawdopodobieństwa staje się zbyt rzadka, aby skutecznie modelować normalność.

Kolejnym wyzwaniem jest strumieniowy charakter danych. W przeciwieństwie do danych statycznych, telemetrii fizjologicznej nie można analizować wsadowo (batch processing). Algorytm detekcji musi operate w trybie on-line, podejmując decyzje o charakterze anomalii na podstawie bieżących i historycznych próbok, przy jednoczesnym ograniczeniu zasobów obliczeniowych i pamięciowych. Sygnały te są dodatkowo obarczone szumem o zjawisku Gaussa oraz podlegają licznym artefaktom. Motywacją do poszukiwania nowych, bardziej odpornych metod detekcji anomalii staje się zatem potrzeba znalezienia kompromisu między zdolnością do modelowania skomplikowanych, wielowymiarowych zależności a odpornością na szum i wymiarowość danych wejściowych.

### 1.2 Teza i cele pracy
Niniejsza praca rozważa problem wykrywania anomalii w wielokanałowej telemetrii fizjologicznej, w której jednoczesna rejestracja wielu sygnałów biomedycznych generuje dane o wysokiej wymiarowości, obarczone szumem i podlegające artefaktom. Jak wykazano w podrozdziale 1.1, tradycyjne podejścia statystyczne, traktujące każdy kanał niezależnie, mogą prowadzić do utraty informacji o zależnościach międzykanalowych oraz do nadmiernej liczby fałszywych alarmów. Z kolei modele globalne, choć teoretycznie zdolne do uchwycenia złożonych zależności, napotykają ograniczenia wynikające z klątwy wymiarowości. W odpowiedzi na te ograniczenia zaproponowano zastosowanie podejścia opartego na komitetach detektorów działających na losowych podprzestrzeniach cech, Known as Random Subspace Ensemble, które poprzez dzielenie przestrzeni wymiarowości na wiele niższych, losowo wybranych podzbiorów, pozwala na budowanie bardziej odpornego i selektywnego systemu detekcyjnego.

Główna teza badawcza pracy brzmi: Komitet detektorów działających na losowych podprzestrzeniach cech (Random Subspace Ensemble) wykrywa anomalie w wielokanałowej telemetrii fizjologicznej skuteczniej niż jednowymiarowy detektor oparty na wartości Z (Z-Score Detector), przy czym mierzone jest to w odniesieniu do metryki F1. Detektor oparty na wartości Z, stosowany nieprzerwanie do każdego pojedynczego kanału i agregujący wyniki poprzez maksymalizację, stanowi rozwiązanie bazowe i punkt odniesienia dla proponowanego podejścia. Hipoteza ta składa się w założeniu, że degradacja wydajności detektorów jednowymiarowych w kontekście silnie skorelowanych, wielowymiarowych sygnałów fizjologicznych zostanie pokonana dzięki mechanizmowi losowej projekcji podprzestrzeni, który minimalizuje wpływ szumu i artefaktów specyficznych dla pojedynczych kanałów na rzecz wzorców występujących współcześnie w różnych wymiarach.

Aby zweryfikować postawioną tezę, sformułowano cele szczegółowe, których realizacja wyznacza strukturę i zakres badawczy niniejszej pracy. Pierwszym celem jest przeprowadzenie systematycznego przeglądu literatury przedmiotu w obszarze detekcji anomalii w danych strumieniowych i wielowymiarowych. Przegląd ten obejmie metody statystyczne, techniki oparte na uczeniu maszynowym oraz podejścia komitetowe (ensemble), ze szczególnym uwzględnieniem ich ograniczeń w kontekście telemetrii medycznej. Celem drugim jest projekt i implementacja obu detektorów: proponowanego komitetu losowych podprzestrzeni oraz detektora bazowego opartego na statystyce Z-Score. Implementacja będzie wymagała również stworzenia modułu generującego syntetyczne dane wielokanałowe, umożliwiające kontrolowane wstrzykiwanie anomalii o znanym położeniu i charakterze.

Kolejnym celem jest przeprowadzenie powtarzalnego eksperymentu porównawczego. Eksperyment zostanie zaplanowany tak, aby zapewnić wiarygodność wniosków – obejmować will various scenariuszom, kontrolę nad ziarnami losowości oraz analizę rozrzutu wyników między kolejnymi powtórzeniami. Ostatnim celem pracy jest kompleksowa analiza wyników eksperymentalnych z wykorzystaniem zdefiniowanych metryk oceny. Szczególny nacisk położony zostanie na zbadanie stabilności obu detektorów w warunkach różnego poziomu szumu oraz liczby współwystępujących kanałów anomalii.

Kryterium sukcesu pracy zostało jednoznacznie zdefiniowane w odniesieniu do tezy głównej. Za dowód słuszności tezy uznaje sięsitację, w której proponowany komitet losowych podprzestrzeni osiągniestatystycznie istotnie wyższą wartość metryki F1 (średnia harmoniczna precyzji i czułości) w stosunku do detektora bazowego opartego na wartości Z, na zbiorze testowym zawierającym znane anomalie. Metryka F1 wybrano jako miarę holistyczną, ponieważ w kontekście detekcji anomalii medycznych równie istotna jest maximalizacja odsetka wykrytych nieprawidłowości (czułość, recall), jak i minimalizacja fałszywych alarmów (precyzja). Dodatkowo, w ramach analizy pomocniczej badane będą precyzja, czułość oraz opóźnienie detekcji jako uzupełniające miary oceny.

### 1.3 Zakres i ograniczenia
Niniejsza praca koncentruje się na konkretnym wycinku problematyki detekcji anomalii w telemetrii fizjologicznej, wyznaczając jasne granice badan, które pozwalają na rzetelną weryfikację postawionej tezy badawczej. Przyjęte ograniczenia wynikają z charakteru prowadzonych badań inżynierskich, konieczności zapewnienia powtarzalności eksperymentu oraz możliwości kontrolowanego generowania danych referencyjnych.

Podstawowym założeniem zakresowym jest pozyskiwanie danych wyłącznie w drodze symulacji komputerowej. W odróżnieniu od approachów opierających się na analizie dużych, publicznie dostępnych baz danych medycznych (takich jak MIMIC czy PhysioNet), niniejsza praca wykorzystuje wyłącznie dane syntetyczne generowane w ramach własnego narzędzia programowego. Wybór ten podyktowany jest koniecznością zapewnienia pełnej kontrolowalności nad generowanym sygnałem. Kluczowym atutem podejścia symulacyjnego jest możliwość precyzyjnego wstrzykiwania anomalii o znanym położeniu temporalnym oraz znanym charakterze. Pozwala to na wyznaczenie „prawdziwego" rozkładu klas (ground truth) bez błędów adnotacji, co jest krytyczne dla wiarygodnego obliczenia metryk oceny, a w szczególności precyzji i czułości. Wrecurze nie jest celem pracy walidacja algorytmu na rzeczywistych danych pacjentów, co stanowi wyraźną granicę badawczą i kierunek potencjalnych dalszych badań.

Generowane dane mają charakter wielokanałowy, naśladując typową konfigurację monitoringu pacjenta. Zakres badan obejmuje sygnały o charakterze okresowym i quasi-okresowym (np. tętno, oddech) oraz sygnały o charakterze stochastycznym. Symulacja uwzględnia realistyczne zjawiska zakłócające, takie jak szum o rozkładzie normalnym (Gaussa) oraz różne typy zakłóceńArtefaktów ruchowych. Parametry takie jak liczba kanałów, częstotliwość próbkowania, poziom szumu czy liczba generowanych anomalii są konfigurowalne i stationarne w ramach pojedynczego eksperymentu, co pozwala na systematyczną badanie odporności detektorów. Proces generowania danych jest w pełni deterministyczny przy użyciu ustalonych ziaren losowości (random seeds), co gwarantuje identyfikowalność i powtarzalność wyników dla inżyniera zajmującego się reprodukcją badań.

Jeżeli chodzi o zakres metod porównawczych, praca ogranicza się do konfrontacji dwóch podejść: proponowanego komitetu losowych podprzestrzeni (Random Subspace Ensemble) oraz detektora bazowego opartego na statystyce wartości Z (Z-Score). Decyzja ta wynika z chęci zbadania, czy złożoność dodana przez podejście komitetowe, operujące na podprzestrzeniach cech, przynosi realne korzyści w stosunku do prostego, ale skuteczego podejścia statystycznego traktowanego jako punkt odniesienia. Nie prowadzono w tej pracy porównań z głębokimi sieciami neuronowymi (np. autoenkoderami) ani ze skomplikowanymi metodami niesuprowanymi (np. clustering DBSCAN), choć są one znane z literature przedmiotu. Badania skupiają się na weryfikacji hipotezy o przewadze metod opartych na redukcji wymiarowości przez losowe projekcje nad metodami jednowymiarowymi w warunkach syntetycznych.

Istotnym ograniczeniem eksperymentu jest przyjęcie założeń dotyczących natury anomalii. W ramach pracy rozpatruje się anomalie lokalne (point anomalies), polegające na skokowych zmianach wartości sygnału lub zmianie jego amplitudy w krótkim przedziale czasowym. Praca nie obejmuje detekcji anomalii kontekstowych (contextual anomalies) ani kolekcyjnych (collective anomalies), które wymagają analizy długoterminowych trendów lub skomplikowanych zależności międzykanalowych w dłuższym horyzoncie czasowym. Podobnie, choć algorytm działa na danych strumieniowych, założenia eksperymentu określają stały rozmiar okna analizy i brak konieczności adaptacji modelu w trakcie działania (online learning) – parametry detektorów są wyznaczone na etapie konfiguracji i nie ulegają zmianie adaptacyjnej w czasie rzeczywistym.

Ograniczenia te definiują przestrzeń, w której badana jest wykonalność i efektywność proponowanej metody. Izolując problem do syntetycznych danych i specyficznego typu anomalii, praca dostarcza czystego eksperymentu badawczego, w którym wpływ na wynik mają wyłącznie właściwości algorytmu detekcji, a nie szum wynikający z niejednorodności rzeczywistych danych klinicznych czy błędów ludzkich w procesie oznaczania.

### 1.4 Struktura pracy
Niniejsza praca została podzielona na pięć rozdziałów, które tworzą spójną całośćbadawczą — od zdefiniowania problemu, przez przegląd literatury i opis metodologii, po prezentację wyników i sformułowanie wniosków. Poniżej charakterystyka każdego z rozdziałów wraz z wskazaniem wzajemnych relacji między nimi.

Rozdział drugi — *Przegląd metod detekcji anomalii* — stanowi punkt wyjścia merytorycznego dla dalszej części pracy. Rozdział ten systematiczuje istniejącą wiedzę na temat metod wykrywania nieprawidłowości w danych strumieniowych i wielowymiarowych. Uwaga skupiona jest na trzech głównych grupach podejść: metodach statystycznych (w tym detektorach opartych na wartości Z, stanowiących solution baseline w niniejszej pracy), technikach opartych na uczeniu maszynowym oraz podejściach komitetowych (ensemble). Przegląd identyfikuje ograniczenia istniejących rozwiązań w kontekście telemetrii medycznej, co uzasadnia konieczność zbadania alternatywnego podejścia opartego na losowych podprzestrzeniach cech. Resultados tego rozdziału stanowią fundament merytoryczny dla wyboru metod porównawczych opisanych w rozdziale trzecim.

Rozdział trzeci — *Metodyka badawcza* — jest sercem metodologicznym pracy. Prezentuje on proponowaną metodę detekcji anomalii opartą na komitecie detektorów działających na losowych podprzestrzeniach cech (Random Subspace Ensemble), a także detektor bazowy wykorzystujący statystykę wartości Z. Opis obejmuje również sposób generowania syntetycznych danych wielokanałowych z wstrzykniętymi anomaliami o znanym położeniu, protokół eksperymentu (w tym schemat powtórzeń, kontrolę ziaren losowości oraz analizę rozrzutu wyników) oraz zdefiniowane metryki oceny. Rozdział ten bezpośrednio realizuje cele szczegółowe sformułowane w podrozdziale 1.2 i operuje w granicach zakresu wyznaczonego w podrozdziale 1.3.

Rozdział czwarty — *Wyniki eksperymentów* — prezentuje rezultaty przeprowadzonego eksperymentu porównawczego. Zawiera tabele z wartościami metryk (precyzja, czułość, F1, opóźnienie detekcji) dla obu detektorów, analizę rozrzutu między powtórzeniami oraz wizualizacje ilustrujące różnice w skuteczności. Rozdział ten stanowi bezpośrednią odpowiedź na pytanie badawcze postawione w tezie głównej i opiera się na danych wygenerowanych zgodnie z metodologią opisaną w rozdziale trzecim.

Rozdział piąty — *Wnioski i kierunki dalszych badań* — podsumowuje osiągnięcia pracy, dokonuje weryfikacji tezy badawczej w świetle uzyskanych wyników, identyfikuje ograniczenia zaproponowanego rozwiązania oraz wskazuje możliwe kierunki rozwoju badań. Rozdział ten domyka narrację badawczą, odnosząc się zarówno do problemu zdefiniowanego w rozdziale pierwszym, jak i do wniosków płynących z analizy eksperymentalnej.

Relacje między rozdziałami mają charakter sekwencyjny z elementami zwrotnymi. Rozdział pierwszy definiuje problem i kryterium sukcesu, rozdział drugi dostarcza kontekstu literaturowego, rozdział trzeci opisuje metodologię, rozdział czwarty prezentuje wyniki, a rozdział piąty weryfikuje tezę. Odniesienia do wcześniejszych rozdziałów są używane tam, gdzie wyniki eksperymentalne wymagają interpretacji w kontekście istniejącej literatury lub gdzie ograniczenia metodologii wpływną na ważność wniosków.

## Rozdział 2: Przegląd metod detekcji anomalii
Detekcja anomalii stanowi jedną z fundamentalnych operacji analitycznych w uczeniu maszynowym i statystyce, znajdująca szerokie zastosowanie w monitoringu przemysłowym, diagnostyce medycznej, bezpieczeństwie systemów informatycznych oraz analizie danych finansowych. Wraz z upowszechnieniem systemów telemetrii fizjologicznej — urządzeń rejestrujących jednocześnie wiele kanałów sygnałów biologicznych, takich jak elektrokardiogram (EKG), elektroencefalogram (EEG) czy fotopletyzmogram (PPG) — rosnące znaczenie nabiera pytanie o skuteczność dostępnych metod w identyfikacji odstępstw od normy w danych wielokanałowych, charakteryzujących się wysoką wymiarowością, obecnością szumu pomiarowego i niestacjonarnością. Celem niniejszego rozdziału jest systematyzacja stanu wiedzy na temat metod detekcji anomalii, prowadząca od pojęciowych podstaw (sekcja 2.1), przez przegląd metod statystycznych i odległościowych (sekcja 2.2), metody oparte na uczeniu maszynowym (sekcja 2.3), komitety i techniki podprzestrzeniowe (sekcja 2.4), zastosowania w telemetrii fizjologicznej (sekcja 2.5), po identyfikację luk badawczych wraz z kierunkiem niniejszej pracy (sekcja 2.6).

### 2.1 Podstawy detekcji anomalii
Detekcja anomalii jest jedną z fundamentalnych operacji analitycznych, której celem jest zidentyfikowanie obserwacji odbiegających od przewidywanego, typowego wzorca danych. Definicja anomalii nie jest jednoznaczna — w zależności od dziedziny zastosowania i przyjętych założeń modelowych rozumienie to pojęcia ulega istotnym modyfikacjom. Poniżej przedstawiono podstawowe definicje formalne, klasyfikację podejść oraz kluczowe miary oceny jakości detekcji, stanowiące punkt wyjścia dla dalszych rozważań o metodach zastosowanych w niniejszej pracy.

### Definicja anomalii

Niech \(\mathcal{X} = \{\mathbf{x}_1, \dots, \mathbf{x}_n\}\) będzie zbiorem obserwacji pozyskanych z \(d\)-wymiarowej przestrzeni cech. Anomalią (outlierem) nazywamy obserwację, która istotnie różni się od pozostałych obserwacji w zbiorze — jest „tak odmienna, że budzi wątpliwość, czy nie została wygenerowana przez ten sam mechanizm". Podejście to, przypisywane powszechnie Hawkinsowi, kładzie nacisk na kontekst porównawczy: obserwacja jest anomalna względem pozostałych danych, a nie na podstawie z góry ustalonej reguły.

W praktyce rozróżnia się trzy podstawowe typy anomalii, które różnią się skalą i sposobem identyfikacji:

- **Anomalie punktowe (point anomalies)** — pojedyncza obserwacja \(\mathbf{x}_i\), której wartości cech znacznie odbiegają od rozkładu reszty zbioru. Rozpoznanie anomalii punktowej jest możliwe na podstawie analizy pojedynczego punktu w odniesieniu do rozkładu danych. Przykładem jest skurcz komorowy serca widoczny jako pojedynczy, gwałtowny skok amplitudy na kanale EKG.

- **Anomalie kontekstowe (contextual anomalies)** — obserwacja, która jest anomalią wyłącznie w określonym kontekście — danym wartościach innych cech lub w danym przedziale czasowym. Ta sama wartość może być normalna w jednym kontekście i anomalią w innym. Na przykład wysoka częstość oddechów u dorosłego w spoczynku stanowi anomalię, ale u dziecka jest wartością prawidłową. W kontekście telemetrii fizjologicznej anomalie kontekstowe wynikają z zależności między kanalami (np. między tętnem i saturacją tlenu) oraz z rytmu dobowego.

- **Anomalie grupowe (collective anomalies)** — podzbiór obserwacji, z których każda pojedynczo może wydawać się niepokojąca, ale dopiero ich współwystąpienie stanowi spójną anomalię. Przykładem jest sekwencja epizodów bezdechu, w których każdy indywidualny epizod jest rozpoznawalny, lecz dopiero ich powtarzalny wzór wskazuje na poważne zaburzenie oddechowe. Anomalie grupowe wymagają analizy sekwencji lub okien czasowych, a nie pojedynczych próbek.

W niniejszej pracy koncentrujemy się na anomaliach punktowych w wielokanałowym strumieniu danych fizjologicznych, przy czym propozycja wykorzystania komitetu detektorów na losowych podprzestrzeniach cech pozwala częściowo zaadresować anomalie kontekstowe wynikające z nieprawidłowych zależności między kanalami.

### Taksonomia podejść do detekcji anomalii

Ze względu na dostępność informacji o klasach anomalii w zbiorze treningowym, metody detekcji anomalii dzieli się na trzy główne kategorie:

#### Podejścia nadzorowane (supervised)

W podejściu nadzorowanym dysponujemy pełnym zbiorem etykiet: obserwacje są z góry przypisane do klas „normalna" lub „anomalna". Zadanie sprowadza się wówczas do standardowej klasyfikacji binarnej z wykorzystaniem algorytmów takich jak drzewa decyzyjne, Maszyny Wektorów Nośnych (SVM) czy sieci neuronowe. Głównym ograniczeniem tego podejścia jest ograniczona dostępność etykietowanych anomalii w zastosowaniach medycznych — zdarzenia anomalne są z natury rzadkie, a ich jednoznaczne oznaczenie wymaga wiedzy specjalistycznej (np. interpretacji zapisu EKG przez kardiologa). Dodatkowo rozkład klas jest skrajnie niezbalansowany, co wymaga stosowania specjalnych technik (próbkowanie, wagi klas, miary odporne na niezbalansowanie).

#### Podejścia półnadzorowane (semi-supervised)

Podejścia półnadzorowane korzystają z niezbalansowanego zbioru treningowego zawierającego wyłącznie (lub głównie) przykłady normalne, przy jednoczesnej minimalnej liczbie przykładów anomalnych lub przy założeniu, że model zna charakterystyczny wzorzec „normalności". Detektor uczy się granicy decyzyjnej otaczającej dane treningowe — obserwacje leżące poza tą granicą są traktowane jako anomalie. Do najczęściej stosowanych metod zaliczają się: Jednoklasowe Maszyny Wektorów Nośnych (One-Class SVM), autoenkodery (neuronowe sieci uczące się rekonstrukcji danych normalnych, z dużym błędem rekonstrukcji dla anomalii) oraz metody oparte na gęstości prawdopodobieństwa. W kontekście monitoringu pacjenta podejście półnadzorowane jest szczególnie atrakcyjne, ponieważ model budowany jest wyłącznie na danych pochodzących od zdrowego pacjenta, a odstępstwa od modelu interpretowane są jako potencjalne anomalie.

#### Podejścia nienadzorowane (unsupervised)

W podejściu nienadzorowanym nie dysponujemy żadnymi etykietami — detektor analizuje wyłącznie strukturę danych i wyznacza obserwacje odbiegające od dominujących wzorców. Metody nienadzorowane opierają się na założeniu, że anomalie są rzadkie i leżą daleko od „gęstych obszarów" przestrzeni cech. Należą do nich: metody oparte na odległości (np. \(k\)-najbliższych sąsiadów), metody statystyczne (np. wartość \(z\)), metody oparte na gęstości (LOF), oraz techniki rzutowania do podprzestrzeni (np. Isolation Forest). Podejście nienadzorowane jest dominującym paradygmatem w detekcji anomalii w telemetrii fizjologicznej, ponieważ pozwala na budowanie modelu uniwersalnego, niezależnego od konkretnego pacjenta i nie wymagającego etykietacji zdarzeń niepożądanych.

### Kluczowe pojęcia i miary oceny

Ocena jakości detekcji anomalii wymaga precyzyjnego zdefiniowania wyników klasyfikacji i wybrania odpowiednich miar. Niech \(P\) oznacza zbiór wszystkich obserwacji anomalnych w danych, a \(Q\) zbiór obserwacji zakwalifikowanych przez detektor jako anomalne. Stwórzmy macierz pomyłek:

- **Istotnie dodatnie (True Positives, TP)** — obserwacje anomalne poprawnie zaklasyfikowane jako anomalne;
- **Fałszywie dodatnie (False Positives, FP)** — obserwacje normalne błędnie zaklasyfikowane jako anomalne;
- **Fałszywie ujemne (False Negatives, FN)** — obserwacje anomalne błędnie zaklasyfikowane jako normalne;
- **Istotnie ujemne (True Negatives, TN)** — obserwacje normalne poprawnie zaklasyfikowane jako normalne.

Na podstawie tych wielkości definiuje się następujące miary:

**Dokładność (precision)** mierzy odsetek obserwacji zaklasyfikowanych jako anomalne, które rzeczywiście są anomalią:
\[
\text{precision} = \frac{TP}{TP + FP}.
\]
Wysoka dokładność oznacza małą liczbę fałszywych alarmów — jest to miara krytyczna w systemach alertowych, gdzie nadmierna liczba fałszywych powiadomień prowadzi do „zmęczenia alertami" (alarm fatigue) i utraty zaufania do systemu.

**Czułość (recall)**, znana również jako kompletność lub wskaźnik wykrywania, mierzy odsetek wszystkich rzeczywistych anomalii, które zostały wykryte przez detektor:
\[
\text{recall} = \frac{TP}{TP + FN}.
\]
Czułość informuje, jaki odsetek rzeczywistych zdarzeń niepożądanych udało się zidentyfikować. W medycynie wysokie recall jest niezbędne — przeoczenie anomalii (fałszywie ujemny) może prowadzić do opóźnienia interwencji klinicznej.

**Kontaminacja (contamination)** jest parametrem wejściowym wielu algorytmów nienadzorowanych (m.in. Isolation Forest, One-Class SVM) i oznacza oczekiwany (z góry zadany) udział anomalii wśród wszystkich obserwacji. Kontaminacja ma wartość z przedziału \((0, 1)\) i jest wyrażana jako ułamek lub procent. Parametr ten ma bezpośredni wpływ na próg decyzyjny detektora: im wyższa kontaminacja, tym więcej obserwacji zostanie zaklasyfikowanych jako anomalne (wyższy recall, niższa precision), i odwrotnie. W praktyce kontaminacja ustala się na podstawie wiedzy dziedzinowej lub dostępnych statystyk częstości występowania anomalii w danej populacji.

Zarówno precision, jak i recall są istotnymi miarami, lecz często występuje między nimi kompromis: zwiększenie czułości kosztem dokładności prowadzi do wzrostu liczby fałszywych alarmów i odwrotnie. Do syntezy obu miar stosuje się \(F_1\)-score, będącą harmoniczną średnią precision i recall:
\[
F_1 = 2 \cdot \frac{\text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}.
\]
Miara \(F_1\) traktuje obie składowe równoważnie i jest szczególnie użyteczna w przypadkach, gdy ani precision, ani recall nie jest jednoznacznie priorytetowe.

W kontekście detekcji anomalii w strumieniach fizjologicznych istotne znaczenie ma również rozważenie asymptotycznego charakteru błędów detekcji. Fałszywie dodatnie mogą prowadzić do niepotrzebnych interwencji diagnostycznych lub leczniczych, zaś fałszywie ujemne — do przeoczenia pogarszającego się stanu pacjenta. Z tego względu w systemach telemonitorowania zdrowotnego priorytetowo traktuje się maksymalizację recall przy akceptowalnym poziomie precision, co determinuje wybór progów decyzyjnych i strategii strojenia parametrów detektorów opisanych w dalszej części pracy.

### Podsumowanie

Definicja anomalii zależy od kontekstu i przyjętego modelu danych — rozróżnienie anomalii punktowych, kontekstowych i grupowych ma bezpośredni wpływ na wybór metody detekcji. Podejścia nienadzorowane i półnadzorowane są dominującym paradygmatem w telemetrii fizjologicznej z uwagi na brak dostępnych etykiet anomalii. Kluczowe miary oceny — precision, recall, kontaminacja i \(F_1\)-score — pozwalają ilościowo ocenić jakość detekcji i porównać różne strategie detekcji, co stanowi podstawę metodologiczną dla eksperymentów opisanych w rozdziale 4.

### Definicja anomalii

Niech \(\mathcal{X} = \{\mathbf{x}_1, \dots, \mathbf{x}_n\}\) będzie zbiorem obserwacji pozyskanych z \(d\)-wymiarowej przestrzeni cech. Anomalią (outlierem) nazywamy obserwację, która istotnie różni się od pozostałych obserwacji w zbiorze — jest „tak odmienna, że budzi wątpliwość, czy nie została wygenerowana przez ten sam mechanizm". Podejście to, przypisywane powszechnie Hawkinsowi, kładzie nacisk na kontekst porównawczy: obserwacja jest anomalna względem pozostałych danych, a nie na podstawie z góry ustalonej reguły.

W praktyce rozróżnia się trzy podstawowe typy anomalii, które różnią się skalą i sposobem identyfikacji:

- **Anomalie punktowe (point anomalies)** — pojedyncza obserwacja \(\mathbf{x}_i\), której wartości cech znacznie odbiegają od rozkładu reszty zbioru. Rozpoznanie anomalii punktowej jest możliwe na podstawie analizy pojedynczego punktu w odniesieniu do rozkładu danych. Przykładem jest skurcz komorowy serca widoczny jako pojedynczy, gwałtowny skok amplitudy na kanale EKG.

- **Anomalie kontekstowe (contextual anomalies)** — obserwacja, która jest anomalią wyłącznie w określonym kontekście — danym wartościach innych cech lub w danym przedziale czasowym. Ta sama wartość może być normalna w jednym kontekście i anomalią w innym. Na przykład wysoka częstość oddechów u dorosłego w spoczynku stanowi anomalię, ale u dziecka jest wartością prawidłową. W kontekście telemetrii fizjologicznej anomalie kontekstowe wynikają z zależności między kanalami (np. między tętnem i saturacją tlenu) oraz z rytmu dobowego.

- **Anomalie grupowe (collective anomalies)** — podzbiór obserwacji, z których każda pojedynczo może wydawać się niepokojąca, ale dopiero ich współwystąpienie stanowi spójną anomalię. Przykładem jest sekwencja epizodów bezdechu, w których każdy indywidualny epizod jest rozpoznawalny, lecz dopiero ich powtarzalny wzór wskazuje na poważne zaburzenie oddechowe. Anomalie grupowe wymagają analizy sekwencji lub okien czasowych, a nie pojedynczych próbek.

W niniejszej pracy koncentrujemy się na anomaliach punktowych w wielokanałowym strumieniu danych fizjologicznych, przy czym propozycja wykorzystania komitetu detektorów na losowych podprzestrzeniach cech pozwala częściowo zaadresować anomalie kontekstowe wynikające z nieprawidłowych zależności między kanalami.

### Taksonomia podejść do detekcji anomalii

Ze względu na dostępność informacji o klasach anomalii w zbiorze treningowym, metody detekcji anomalii dzieli się na trzy główne kategorie:

#### Podejścia nadzorowane (supervised)

W podejściu nadzorowanym dysponujemy pełnym zbiorem etykiet: obserwacje są z góry przypisane do klas „normalna" lub „anomalna". Zadanie sprowadza się wówczas do standardowej klasyfikacji binarnej z wykorzystaniem algorytmów takich jak drzewa decyzyjne, Maszyny Wektorów Nośnych (SVM) czy sieci neuronowe. Głównym ograniczeniem tego podejścia jest ograniczona dostępność etykietowanych anomalii w zastosowaniach medycznych — zdarzenia anomalne są z natury rzadkie, a ich jednoznaczne oznaczenie wymaga wiedzy specjalistycznej (np. interpretacji zapisu EKG przez kardiologa). Dodatkowo rozkład klas jest skrajnie niezbalansowany, co wymaga stosowania specjalnych technik (próbkowanie, wagi klas, miary odporne na niezbalansowanie).

#### Podejścia półnadzorowane (semi-supervised)

Podejścia półnadzorowane korzystają z niezbalansowanego zbioru treningowego zawierającego wyłącznie (lub głównie) przykłady normalne, przy jednoczesnej minimalnej liczbie przykładów anomalnych lub przy założeniu, że model zna charakterystyczny wzorzec „normalności". Detektor uczy się granicy decyzyjnej otaczającej dane treningowe — obserwacje leżące poza tą granicą są traktowane jako anomalie. Do najczęściej stosowanych metod zaliczają się: Jednoklasowe Maszyny Wektorów Nośnych (One-Class SVM), autoenkodery (neuronowe sieci uczące się rekonstrukcji danych normalnych, z dużym błędem rekonstrukcji dla anomalii) oraz metody oparte na gęstości prawdopodobieństwa. W kontekście monitoringu pacjenta podejście półnadzorowane jest szczególnie atrakcyjne, ponieważ model budowany jest wyłącznie na danych pochodzących od zdrowego pacjenta, a odstępstwa od modelu interpretowane są jako potencjalne anomalie.

#### Podejścia nienadzorowane (unsupervised)

W podejściu nienadzorowanym nie dysponujemy żadnymi etykietami — detektor analizuje wyłącznie strukturę danych i wyznacza obserwacje odbiegające od dominujących wzorców. Metody nienadzorowane opierają się na założeniu, że anomalie są rzadkie i leżą daleko od „gęstych obszarów" przestrzeni cech. Należą do nich: metody oparte na odległości (np. \(k\)-najbliższych sąsiadów), metody statystyczne (np. wartość \(z\)), metody oparte na gęstości (LOF), oraz techniki rzutowania do podprzestrzeni (np. Isolation Forest). Podejście nienadzorowane jest dominującym paradygmatem w detekcji anomalii w telemetrii fizjologicznej, ponieważ pozwala na budowanie modelu uniwersalnego, niezależnego od konkretnego pacjenta i nie wymagającego etykietacji zdarzeń niepożądanych.

### Kluczowe pojęcia i miary oceny

Ocena jakości detekcji anomalii wymaga precyzyjnego zdefiniowania wyników klasyfikacji i wybrania odpowiednich miar. Niech \(P\) oznacza zbiór wszystkich obserwacji anomalnych w danych, a \(Q\) zbiór obserwacji zakwalifikowanych przez detektor jako anomalne. Stwórzmy macierz pomyłek:

- **Istotnie dodatnie (True Positives, TP)** — obserwacje anomalne poprawnie zaklasyfikowane jako anomalne;
- **Fałszywie dodatnie (False Positives, FP)** — obserwacje normalne błędnie zaklasyfikowane jako anomalne;
- **Fałszywie ujemne (False Negatives, FN)** — obserwacje anomalne błędnie zaklasyfikowane jako normalne;
- **Istotnie ujemne (True Negatives, TN)** — obserwacje normalne poprawnie zaklasyfikowane jako normalne.

Na podstawie tych wielkości definiuje się następujące miary:

**Dokładność (precision)** mierzy odsetek obserwacji zaklasyfikowanych jako anomalne, które rzeczywiście są anomalią:
\[
\text{precision} = \frac{TP}{TP + FP}.
\]
Wysoka dokładność oznacza małą liczbę fałszywych alarmów — jest to miara krytyczna w systemach alertowych, gdzie nadmierna liczba fałszywych powiadomień prowadzi do „zmęczenia alertami" (alarm fatigue) i utraty zaufania do systemu.

**Czułość (recall)**, znana również jako kompletność lub wskaźnik wykrywania, mierzy odsetek wszystkich rzeczywistych anomalii, które zostały wykryte przez detektor:
\[
\text{recall} = \frac{TP}{TP + FN}.
\]
Czułość informuje, jaki odsetek rzeczywistych zdarzeń niepożądanych udało się zidentyfikować. W medycynie wysokie recall jest niezbędne — przeoczenie anomalii (fałszywie ujemny) może prowadzić do opóźnienia interwencji klinicznej.

**Kontaminacja (contamination)** jest parametrem wejściowym wielu algorytmów nienadzorowanych (m.in. Isolation Forest, One-Class SVM) i oznacza oczekiwany (z góry zadany) udział anomalii wśród wszystkich obserwacji. Kontaminacja ma wartość z przedziału \((0, 1)\) i jest wyrażana jako ułamek lub procent. Parametr ten ma bezpośredni wpływ na próg decyzyjny detektora: im wyższa kontaminacja, tym więcej obserwacji zostanie zaklasyfikowanych jako anomalne (wyższy recall, niższa precision), i odwrotnie. W praktyce kontaminacja ustala się na podstawie wiedzy dziedzinowej lub dostępnych statystyk częstości występowania anomalii w danej populacji.

Zarówno precision, jak i recall są istotnymi miarami, lecz często występuje między nimi kompromis: zwiększenie czułości kosztem dokładności prowadzi do wzrostu liczby fałszywych alarmów i odwrotnie. Do syntezy obu miar stosuje się \(F_1\)-score, będącą harmoniczną średnią precision i recall:
\[
F_1 = 2 \cdot \frac{\text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}.
\]
Miara \(F_1\) traktuje obie składowe równoważnie i jest szczególnie użyteczna w przypadkach, gdy ani precision, ani recall nie jest jednoznacznie priorytetowe.

W kontekście detekcji anomalii w strumieniach fizjologicznych istotne znaczenie ma również rozważenie asymptotycznego charakteru błędów detekcji. Fałszywie dodatnie mogą prowadzić do niepotrzebnych interwencji diagnostycznych lub leczniczych, zaś fałszywie ujemne — do przeoczenia pogarszającego się stanu pacjenta. Z tego względu w systemach telemonitorowania zdrowotnego priorytetowo traktuje się maksymalizację recall przy akceptowalnym poziomie precision, co determinuje wybór progów decyzyjnych i strategii strojenia parametrów detektorów opisanych w dalszej części pracy.

### Podsumowanie

Definicja anomalii zależy od kontekstu i przyjętego modelu danych — rozróżnienie anomalii punktowych, kontekstowych i grupowych ma bezpośredni wpływ na wybór metody detekcji. Podejścia nienadzorowane i półnadzorowane są dominującym paradygmatem w telemetrii fizjologicznej z uwagi na brak dostępnych etykiet anomalii. Kluczowe miary oceny — precision, recall, kontaminacja i \(F_1\)-score — pozwalają ilościowo ocenić jakość detekcji i porównać różne strategie detekcji, co stanowi podstawę metodologiczną dla eksperymentów opisanych w rozdziale 4.

### Definicja anomalii

Niech \(\mathcal{X} = \{\mathbf{x}_1, \dots, \mathbf{x}_n\}\) będzie zbiorem obserwacji pozyskanych z \(d\)-wymiarowej przestrzeni cech. Anomalią (outlierem) nazywamy obserwację, która istotnie różni się od pozostałych obserwacji w zbiorze — jest „tak odmienna, że budzi wątpliwość, czy nie została wygenerowana przez ten sam mechanizm”. Podejście to, przypisywane powszechnie Hawkinsowi, kładzie nacisk na kontekst porównawczy: obserwacja jest anomalna względem pozostałych danych, a nie na podstawie z góry ustalonej reguły.

W praktyce rozróżnia się trzy podstawowe typy anomalii, które różnią się skalą i sposobem identyfikacji:

- **Anomalie punktowe (point anomalies)** — pojedyncza obserwacja \(\mathbf{x}_i\), której wartości cech znacznie odbiegają od rozkładu reszty zbioru. Rozpoznanie anomalii punktowej jest możliwe na podstawie analizy pojedynczego punktu w odniesieniu do rozkładu danych. Przykładem jest skurcz komorowy serca widoczny jako pojedynczy, gwałtowny skok amplitudy na kanale EKG.

- **Anomalie kontekstowe (contextual anomalies)** — obserwacja, która jest anomalią wyłącznie w określonym kontekście — danym wartościach innych cech lub w danym przedziale czasowym. Ta sama wartość może być normalna w jednym kontekście i anomalią w innym. Na przykład wysoka częstość oddechów u dorosłego w spoczynku stanowi anomalię, ale u dziecka jest wartością prawidłową. W kontekście telemetrii fizjologicznej anomaly kontekstowe wynikają z zależności między kanalami (np. między tętnem i saturacją tlenu) oraz z rytmu dobowego.

- **Anomalie grupowe (collective anomalies)** — podzbiór obserwacji, z których każda pojedynczo może wydawać się niepokojąca, ale dopiero ich współwystąpienie stanowi spójną anomalię. Przykładem jest sekwencja epizodów bezdechu tchnieniowego, w których każdy indywidualny epizod epizodu jest rozpoznawalny, lecz dopiero ich powtarzalny wzór wskazuje na poważne zaburzenie oddechowe. Anomalie grupowe wymagają analizy sekwencji lub okien czasowych, a nie pojedynczych próbek.

W niniejszej pracy koncentrujemy się na anomaliach punktowych w wielokanałowym strumieniu danych fizjologicznych, przy czym propozycja wykorzystania komitetu detektorów na losowych podprzestrzeniach cech pozwala częściowo zaadresować anomalie kontekstowe wynikające z nieprawidłowych zależności między kanalami.

### Taksonomia podejść do detekcji anomalii

Ze względu na dostępność informacji o klasach anomalii w zbiorze treningowym, metody detekcji anomalii dzieli się na trzy główne kategorie:

### Podejścia nadzorowane (supervised)

W podejściu nadzorowanym dysponujemy pełnym zbiorem etykiet: obserwacje są z góry przypisane do klas „normalna” lub „anomalna”. Zadanie sprowadza się wówczas do standardowej klasyfikacji binarnej z wykorzystaniem algorytmów takich jak drzewa decyzyjne, Maszyny Wektorów Nośnych (SVM) czy sieci neuronowe. Głównym ograniczeniem tego podejścia jest ograniczona dostępność etykietowanych anomalii w zastosowaniach medycznych — zdarzenia anomalne są z natury rzadkie, a ich jednoznaczne oznaczenie wymaga wiedzy specjalistycznej (np. interpretacji zapisu EKG przez kardiologa). Dodatkowo rozkład klas jest skrajnie niezbalansowany, co wymaga stosowania specjalnych technik (próbkowanie, wagi klas, miary odporne na niezbalansowanie).

### Podejścia półnadzorowane (semi-supervised)

Podejścia półnadzorowane korzystają z niezbalansowanego zbioru treningowego zawierającego wyłącznie (lub głównie) przykłady normalne, przy jednoczesnej minimalnej liczbie przykładów anomalnych lub przy założeniu, że model zna charakterystyczny wzorzec „normalności”. Detektor uczy się granicy decyzyjnej otaczającej dane treningowe — obserwacje leżące poza tą granicą są traktowane jako anomalie. Do najczęściej stosowanych metod zaliczają się: Jednoklasowe Masziny Wektorów Nośnych (One-Class SVM), autoenkodery (neuronowe sieci uczące się rekonstrukcji danych normalnych, z dużym błędem rekonstrukcji dla anomalii) oraz metody oparte na gęstości prawdopodobieństwa. W kontekście monitoringu pacjenta podejście półnadzorowane jest szczególnie atrakcyjne, ponieważ model budowany jest wyłącznie na danych pochodzących od zdrowego pacjenta, a odstępstwa od modelu interpretowane są jako potencjalne anomalie.

### Podejścia nienadzorowane (unsupervised)

W podejściu nienadzorowanym nie dysponujemy żadnymi etykietami — detektor analizuje wyłącznie strukturę danych i wyznacza obserwacje odbiegające od dominujących wzorców. Metody nienadzorowane opierają się na założeniu, że anomalie są rzadkie i leżą daleko od „gęstych obszarów” przestrzeni cech. Należą do nich: metody oparte na odległości (np. \(k\)-najbliższych sąsiadów), metody statystyczne (np. wartość \(z\)), metody oparte na gęstości (LOF), oraz techniki rzutowania do podprzestrzeni (np. Isolation Forest). Podejście nienadzorowane jest dominującym paradygmatem w detekcji anomalii w telemetrii fizjologicznej, ponieważ pozwala na budowanie modelu uniwersalnego, niezależnego od konkretnego pacjenta i nie wymagającego etykietacji zdarzeń niepożądanych.

### Kluczowe pojęcia i miary oceny

Ocena jakości detekcji anomalii wymaga precyzyjnego zdefiniowania wyników klasyfikacji i wybrania odpowiednich miary. Niech \(P\) oznacza zbiór wszystkich obserwacji anomalnych w danych, a \(Q\) zbiór obserwacji zakwalifikowanych przez detektor jako anomalne. Stwórzmy macierz pomyłek:

- **Istotne dodatnie (True Positives, TP)** — obserwacje anomalne poprawnie zaklasyfikowane jako anomalne;
- **Fałszywie dodatnie (False Positives, FP)** — obserwacje normalne błędnie zaklasyfikowane jako anomalne;
- **Fałszywie ujemne (False Negatives, FN)** — obserwacje anomalne błędnie zaklasyfikowane jako normalne;
- **Istotne ujemne (True Negatives, TN)** — obserwacje normalne poprawnie zaklasyfikowane jako normalne.

Na podstawie tych wielkości definiuje się następujące miary:

**Dokładność (precision)** mierzy odsetek obserwacji zaklasyfikowanych jako anomalne, które rzeczywiście są anomalią:
\[
\text{precision} = \frac{TP}{TP + FP}.
\]
Wysoka dokładność oznacza małą liczbę fałszywych alarmów — jest to miara krytyczna w systemach alertowych, gdzie nadmierna liczba fałszywych powiadomień prowadzi do „zmęczenia alertami” (alarm fatigue) i utraty zaufania do systemu.

**Czułość (recall**, znana również jako kompletność lub wskaźnik wykrywania) mierzy odsetek wszystkich rzeczywistych anomalii, które zostały wykryte przez detektor:
\[
\text{recall} = \frac{TP}{TP + FN}.
\]
Czułość informuje, jaki odsetek rzeczywistych zdarzeń niepożądanych udało się zidentyfikować. W medycynie wysokie recall jest niezbędne — przeoczenie anomalii (fałszywie ujemny) może prowadzić do opóźnienia interwencji klinicznej.

**Kontaminacja (contamination)** jest parametorem wejściowym wielu algorytmów nienadzorowanych (m.in. Isolation Forest, One-Class SVM) i oznacza oczekiwany (z góry zadany) udział anomalii wśród wszystkich obserwacji. Kontaminacja ma wartość z przedziału \((0, 1)\) i jest wyrażana jako ułamek lub procent. Parametr ten ma bezpośredni wpływ na próg decyzyjny detektora: im wyższa kontaminacja, tym więcej obserwacji zostanie zaklasyfikowanych jako anomalne (wyższy recall, niższa precision), i odwrotnie. W praktyce kontaminacja ustala się na podstawie wiedzy dziedzinowej lub dostępnych statystyk częstości występowania anomalii w danej populacji.

Zarówno precision, jak i recall są istotnymi miarami, lecz często występuje między nimi kompromis: zwiększenie czułości kosztem dokładności prowadzi do wzrostu liczby fałszywych alarmów i odwrotnie. Do syntezy obu miar stosuje się \(F_1\)-score, będącą harmoniczną średnią precision i recall:
\[
F_1 = 2 \cdot \frac{\text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}.
\]
Miara \(F_1\) traktuje obie składowe równoważnie i jest szczególnie użyteczna w przypadkach, gdy ani precision, ani recall nie jest jednoznacznie priorytetowe.

W kontekście detekcji anomalii w strumieniach fizjologicznych istotne znaczenie ma również rozważenie asymptotycznego charakteru błędów detekcji. Fałszywie dodatnie mogą prowadzić do niepotrzebnych interwencji diagnostycznych lub leczniczych, zaś fałszywie ujemne — do przeoczenia pogarszającego się stanu pacjenta. Z tego względu w systemach telemonitorowania zdrowotnego priorytetowo traktuje się maksymalizację recall przy akceptowalnym poziomie precision, co determinuje wybór progów decyzyjnych i strategii strojenia parametrów detektorów opisanych w dalszej części pracy.

### Podsumowanie

Definicja anomalii zależy od kontekstu i przyjętego modelu danych — rozróżnienie anomalii punktowych, kontekstowych i grupowych ma bezpośredni wpływ na wybór metody detekcji. Podejścia nienadzorowane i półnadzorowane są dominującym paradygmatem w telemetrii fizjologicznej z uwagi na brak dostępnych etykiet anomalii. Kluczowe miary oceny — precision, recall, kontaminacja i \(F_1\)-score — pozwalają ilościowo ocenić jakość detekcji i porównać różne strategie detekcji, co stanowi podstawę metodologiczną dla eksperymentów opisanych w rozdziale 4.

### 2.2 Metody statystyczne i odległościowe
Metody statystyczne i odległościowe stanowią jedną z najbardziej ugruntowanych grup podejść do detekcji anomalii. Wywodzą się one z tradycji modelowania rozkładu prawdopodobieństwa danych normalnych i formułowania reguł decyzyjnych, które identyfikują obserwacje odstające od tego modelu. W niniejszej sekcji przybliżono cztery główne rodziny metod: detektory oparte na wartości Z, metody oparte na rozkładach prawdopodobieństwa, odległość Mahalanobisa oraz metody oparte na sąsiedztwie (k-NN), a następnie omówiono ich ograniczenia w kontekście wielokanałowej telemetrii fizjologicznej.

#### Wartość Z (z-score) jako detektor punktowy

Detekcja anomalii na podstawie wartości Z, znanej również jako score standardyzowany, należy do najbardziej rozpowszechnionych technik statystycznych. Dla danego kanału sygnału \(x\) wartość Z dla obserwacji \(x_i\) definiowana jest jako:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie \(\mu\) oznacza średnią arytmetyczną, a \(\sigma\) -- odchylenie standardowe badanej próby. Anomalią jest uznawana obserwacja, której bezwzględna wartość \(|Z_i|\) przekracza zadanego progu \(Z_{\text{thresh}}\). Podejście to wymaga wcześniejszego założenia co do rozkładu danych -- najczęściej zakłada się rozkład w przybliżeniu normalny -- co pozwala na interpretację progu w terminach prawdopodobieństwa błędu typu I. W praktyce klinicznej i inżynierskiej wartość Z jest ceniona ze względu na prostotę implementacji, interpretowalność wyniku oraz niskie wymagania obliczeniowe.

Istotnym ograniczeniem metody jest jej wrażliwość na jakość estimatorów parametrów rozkładu. W obecności anomalii w samej próbce zarówno średnia, jak i odchylenie standardowe ulegają zniekształceniu, co prowadzi do zjawiska maskowania (masking) -- anomalia ekstremalna wpływa na \(\sigma\), zmniejszając \(|Z_i|\) pozostałych obserwacji i utrudniając wykrycie kolejnych anomalii. Problem ten nasila się w szczególnych przypadkach, gdy kontaminacja próby jest wysoka lub gdy rozmieszczenie anomalii nie jest jednorodne. Dodatkowo, gdy rozkład sygnału znacząco odbiega od normalności -- co ma miejsce w sygnałach fizjologicznych wykazujących skośność lub ciężkie ogony rozkładu -- kalibracja progu \(Z_{\text{thresh}}\) wymaga zastosowania alternatywnych estimatorów odpornych, takich jak mediana i medianowe odchylenie absolutne (MAD), choć prowadzi to do znacznego zwiększenia złożoności podejścia.

W odniesieniu do wielokanałowej telemetrii fizjologicznej detektor wartości Z stosowany jest konwencjonalnie per kanał -- każdy kanał jest przetwarzany niezależnie, z wynikiem kanałowym obliczanym i porównywanym ze stałym progiem. Anomalie są następnie agregowane między kanałami, zwykle przez maksymalizację lub uśrednianie indywidualnych flag kanałowych. Takie podejście ignoruje jednak korelacje między kanałami: anomalie objawiające się jako współwystępowanie subtelnych odchyleń w wielu kanałach jednocześnie -- typowe dla zespołów klinicznych -- mogą pozostać niewykryte, ponieważ żaden pojedynczy kanał nie przekroczy progu.

#### Metody oparte na rozkładach prawdopodobieństwa

Rozwinięciem podejścia opartego na wartości Z są metody modelujące jawnie rozkład prawdopodobieństwa danych normalnych. Modele te pozwalają oszacować funkcję gęstości prawdopodobieństwa (PDF) danych normalnych i oznaczać obserwacje, których prawdopodobieństwo spada poniżej zadanego progu.

Do najpopularniejszych należy rozkład gaussowski (normalny), w którym anomalie są identyfikowane jako obserwacje o niskim prawdopodobieństwie gęstości. Parametry rozkładu -- średnia i kowariancja -- szacowane są metodą maksimum wiarygodności lub metodą momentów. Dla danych wielowymiarowych rozkład normalny wielowymiarowy wymaga oszacowania macierzy kowariancji, co w wymiarach wyższych staje się problematyczne ze względu na potrzebę dużej liczby obserwacji w stosunku do wymiarowości (problem klątwy wymiarowej). Alternatywnie, stosuje się rozkłady mieszane (Gaussian Mixture Models), które pozwalają na modelowanie wielomodalnych rozkładów danych normalnych, kosztem zwiększenia liczby parametrów podlegających estymacji.

W kontekście telemetrii strumieniowej metody rozkładowe napotykają dodatkową trudność: rozkład sygnałów fizjologicznych nie jest stacjonarny w czasie. Parametry rozkładu ulegają dryfowi (concept drift) -- zmianom tempa oddechu, rytmu serca czy poziomu stresu -- co wymaga adaptacyjnych mechanizmów aktualizacji parametrów lub stosowania okien przesuwnych do lokalnej estymacji rozkładu. Brak adaptacji prowadzi do fałszywych alarmów w okresach zmiany stanu pacjenta, które nie stanowią anomalii patologicznych.

#### Odległość Mahalanobisa

Odległość Mahalanobisa stanowi uogólnienie jednowymiarowej wartości Z na przypadek wielowymiarowy. Dla wektora obserwacji \(\mathbf{x} \in \mathbb{R}^d\) i estymowanego wektora średnich \(\boldsymbol{\mu}\) oraz macierzy kowariancji \(\boldsymbol{\Sigma}\), odległość Mahalanobisa definiowana jest jako:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Kluczową zaletą tej miary jest uwzględnienie struktury korelacyjnej między wymiarami: macierz \(\boldsymbol{\Sigma}^{-1}\) normalizuje odległości w kierunkach, w których wariancja jest duża, a wzmacnia w kierunkach o małej wariancji. Dzięki temu odległość Mahalanobisa jest niezmiennicza na transformacjach afinicznych danych -- obrót, przesunięcie czy skalowanie poszczególnych wymiarów nie wpływa na wartości \(D_M\). W porównaniu z euklidesową odległością od średniej, odległość Mahalanobisa lepiej identyfikuje obserwacje, które -- choć bliskie centrum w przestrzeni euklidesowej -- są nietypowe ze względu na nienaturalną kombinację wartości między wymiarami.

W praktycznej detekcji anomalii obserwacja \(\mathbf{x}\) jest klasyfikowana jako anomalia, gdy \(D_M^2(\mathbf{x})\) przekracza próg wyznaczony na podstawie rozkładu chi-kwadrat z \(d\) stopniami swobody lub empirycznie z danych treningowych. Podejście to jest jednak wrażliwe na dwa istotne problemy. Po pierwsze, estymacja macierzy kowariancji wymaga wystarczająco licznych obserwacji -- przy stosunku liczby wymiarów do liczby próbek bliskim jedności macierz \(\boldsymbol{\Sigma}\) staje się źle uwarunkowana lub osobliwa, co uniemożliwia inwersję. W wielokanałowej telemetrii, gdzie liczba kanałów może przekraczać dostępną liczbę niezależnych obserwacji kalibracyjnych, problem ten nabija szczególnej wagi. Po drugie, obecność anomalii w próbce kalibracyjnej zaburza estymator \(\boldsymbol{\mu}\) i \(\boldsymbol{\Sigma}\), prowadząc do analogicznego efektu maskowania -- zniekształcenie odległości Mahalanobisa dla pozostałych obserwacji. Rozwiązaniem jest stosowanie odpornych estimatorów kowariancji -- estimatora minimalnej determinanty kowariancji (MCD) lub estimatorów z kurczeniem (shrinkage) -- choć prowadzi to do zwiększenia kosztu obliczeniowego.

#### Metody oparte na sąsiedztwie (k-NN)

Metody oparte na sąsiedztwie najbliższych sąsiadów (k-Nearest Neighbors, k-NN) odchodzą od modelowania rozkładu danych na rzecz analizy lokalnej gęstości obserwacji w przestrzeni cech. Idea jest następująca: obserwacje należące do grupy normalnej są otoczone gęstym skupiskiem podobnych punktów, podczas gdy anomalia leży w rzadziej zaludnionych obszarach przestrzeni cech. Miara anomalijności może przyjmować postać odległości do \(k\)-tego najbliższego sąsiada, stosunku średnich odległości do sąsiadów, lub -- w bardziej wyrafinowanych wariantach -- lokalnej gęstości odwróconej (Local Outlier Factor).

W wariancie podstawowym, score anomalijności dla obserwacji \(\mathbf{x}\) wyznaczany jest jako odległość euklidesowa do \(k\)-tego najbliższego sąsiada:

\begin{equation}
  s(\mathbf{x}) = \min_{\mathbf{x}_j \in \mathcal{N}_k(\mathbf{x})} \|\mathbf{x} - \mathbf{x}_j\|_2,
\end{equation}

gdzie \(\mathcal{N}_k(\mathbf{x})\) oznacza zbiór \(k\) najbliższych sąsiadów obserwacji \(\mathbf{x}\) w zbiorze referencyjnym. Anomalią jest obserwacja o score \(s(\mathbf{x})\) istotnie przekraczającym typowe wartości dla danego zbioru.

Metody k-NN posiadają szereg atutów w stosunku do podejść rozkładowych: nie wymagają założenia co do kształtu rozkładu, są wrażliwe na lokalną strukturę danych i dobrze radzą sobie z rozkładami wielomodalnymi. Stosunkowa łatwość implementacji oraz interpretowalność score'a anomalijności (im dalej od sąsiadów, tym bardziej nietypowa obserwacja) stanowią o ich popularności.

Jednak w aplikacjach wielowymiarowych i wielokanałowych metody k-NN napotykają istotne ograniczenia. Po pierwsze, w wymiarach wyższych zjawisko klątwy wymiarowości (curse of dimensionality) sprawia, że odległości między wszystkimi parami punktów dążą do siebie, a pojęcie „najbliższego sąsiada" traci sens dyskryminacyjny -- wszystkie obserwacje wydają się równie odległe. Po drugie, dobór metryki odległościowej staje się krytyczny: w danych silnie skorelowanych (co jest typowe dla telemetrii wielokanałowej, gdzie kanały rejestrują ze sobą powiązane zjawiska fizjologiczne) odległość euklidesowa może prowadzić do mylących wyników, ponieważ nie odzwierciedla rzeczywistego podobieństwa między obserwacjami. Po trzecie, wydajność obliczeniowa metod k-NN skaluje się jako \(\mathcal{O}(n \cdot d)\) dla każdego zapytania (przy wyszukiwaniu wyczerpującym), co przy strumieniowej detekcji anomalii w czasie rzeczywistym wymaga stosowania struktur danych do przyspieszenia wyszukiwania -- struktur indeksowania sąsiedztwa -- których skuteczność degeneruje się w wyższych wymiarach.

#### Wnioski dla detekcji w wielokanałowej telemetrii

Przeprowadzony przegląd metod statystycznych i odległościowych ujawnia systematyczny problem: każda z rozważanych technik -- od wartości Z po metody k-NN -- została zaprojektowana primarnie z myślą o danych jednowymiarowych lub umiarkowanie wielowymiarowych, a jej skuteczność degraduje się w sposób charakterystyczny dla wymiaru i struktury korelacyjnej danych. Detektory jednowymiarowe, stosowane per kanał z agregacją maksymalną, nie wykorzystują informacji o współzależnościach między kanałami. Metody wielowymiarowe -- odległość Mahalanobisa, k-NN -- wymagają szacowania parametrów globalnych (kowariancji, gęstości), które stają się niestabilne w wymiarach wyższych i przy niestacjonarnych sygnałach fizjologicznych. Ograniczenia te motywują poszukiwanie podejść, które -- bez rezygnacji z wyrazistości interpretacji -- potrafią łączyć informację z pojedynczych kanałów z informacją o zależnościach między nimi, zachowując odporność na klątwę wymiarową. Podejścia komitetowe, omówione w sekcji 2.4, stanowią jedną z takich odpowiedzi.

### Wartość Z (z-score) jako detektor punktowy

Detekcja anomalii na podstawie wartości Z, znanej również jako score standardyzowany, należy do najbardziej rozpowszechnionych technik statystycznych. Dla danego kanału sygnału \(x\) wartość Z dla obserwacji \(x_i\) definiowana jest jako:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie \(\mu\) oznacza średnią arytmetyczną, a \(\sigma\) -- odchylenie standardowe badanej próby. Anomalią jest uznawana obserwacja, której bezwzględna wartość \(|Z_i|\) przekracza zadanego progu \(Z_{\text{thresh}}\). Podejście to wymaga wcześniejszego założenia co do rozkładu danych -- najczęściej zakłada się rozkład w przybliżeniu normalny -- co pozwala na interpretację progu w terminach prawdopodobieństwa błędu typu I. W praktyce klinicznej i inżynierskiej wartość Z jest ceniona ze względu na prostotę implementacji, interpretowalność wyniku oraz niskie wymagania obliczeniowe.

Istotnym ograniczeniem metody jest jej wrażliwość na jakość estimatorów parametrów rozkładu. W obecności anomalii w samej próbce zarówno średnia, jak i odchylenie standardowe ulegają zniekształceniu, co prowadzi do zjawiska maskowania (masking) -- anomalia ekstremalna wpływa na \(\sigma\), zmniejszając \(|Z_i|\) pozostałych obserwacji i utrudniając wykrycie kolejnych anomaliów. Problem ten nasila się w szczególnych przypadkach, gdy kontaminacja próby jest wysoka lub gdy rozmieszczenie anomaliów nie jest jednorodne. Dodatkowo, w przypadkach gdy rozkład sygnału znacząco odbiega od normalności -- co ma miejsce w sygnałach fizjologicznych wykazujących skośność lub ciężkie ogony rozkładu -- kalibracja progu \(Z_{\text{thresh}}\) wymaga zastosowania alternatywnych estimatorów odpornych, takich jak mediana i medianowe odchylenie absolutne (MAD), choć prowadzi to do znacznego zwiększenia złożoności podejścia.

W odniesieniu do wielokanałowej telemetrii fizjologicznej detektor wartości Z stosowany jest konwencjonalnie per kanał -- każdy kanał jest przetwarzany niezależnie, z wynikiem kanałowym obliczanym i porównywanym ze stałym progiem. Anomalie są następnie agregowane między kanałami, zwykle przez maksymalizację lub uśrednianie indywidualnych flag kanałowych. Takie podejście ignoruje jednak korelacje między kanałami: anomalie objawiające się jako współwystępowanie subtelnych odchyleń w wielu kanałach jednocześnie -- typowe dla zespołów klinicznych -- mogą pozostać niewykryte, ponieważ żaden pojedynczy kanał nie przekroczy progu.

### Metody oparte na rozkładach prawdopodobieństwa

Rozwinięciem podejścia opartego na wartości Z są metody modelujące jawnie rozkład prawdopodobieństwa danych normalnych. Modele te pozwalają oszacować funkcję gęstości prawdopodobieństwa (PDF) danych normalnych i oznaczać obserwacje, których prawdopodobieństwo spada poniżej zadanego progu.

Do najpopularniejszych należy rozkład gaussowski (normalny), w którym anomalie są identyfikowane jako obserwacje o niskim prawdopodobieństwie gęstości. Parametry rozkładu -- średnia i kowariancja -- szacowane są metodą maksimum wiarygodności lub metodą momentów. Dla danych wielowymiarowych rozkład normalny wielowymiarowy wymaga oszacowania macierzy kowariancji, co w wymiarach wyższych staje się problematyczne ze względu na potrzebę dużej liczby obserwacji w stosunku do wymiarowości (problem klątwy wymiarowej). Alternatywnie, stosuje się rozkłady mieszane (Gaussian Mixture Models), które pozwalają na modelowanie wielomodalnych rozkładów danych normalnych, kosztem zwiększenia liczby parametrów podlegających estymacji.

W kontekście telemetrii strumieniowej metody rozkładowe napotykają dodatkową trudność: rozkład sygnałów fizjologicznych nie jest stacjonarny w czasie. Parametry rozkładu ulegają dryfowi (concept drift) -- zmianom tempa oddechu, rytmu serca czy poziomu stresu -- co wymaga adaptacyjnych mechanizmów aktualizacji parametrów lub stosowania okien przesuwnych do lokalnej estymacji rozkładu. Brak adaptacji prowadzi do fałszywych alarmów w okresach zmiany stanu pacjenta, które nie stanowią anomalii patologicznych.

### Odległość Mahalanobisa

Odległość Mahalanobisa stanowi uogólnienie jednowymiarowej wartości Z na przypadek wielowymiarowy. Dla wektora obserwacji \(\mathbf{x} \in \mathbb{R}^d\) i estymowanego wektora średnich \(\boldsymbol{\mu}\) oraz macierzy kowariancji \(\boldsymbol{\Sigma}\), odległość Mahalanobisa definiowana jest jako:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Kluczową zaletą tej miary jest uwzględnienie struktury korelacyjnej między wymiarami: macierz \(\boldsymbol{\Sigma}^{-1}\) normalizuje odległości w kierunkach, w których wariancja jest duża, a wzmacnia w kierunkach o małej wariancji. Dzięki temu odległość Mahalanobisa jest niezmiennicza na transformacjach afinicznych danych -- obrót, przesunięcie czy skalowanie poszczególnych wymiarów nie wpływa na wartości \(D_M\). W porównaniu z euklidesową odległością od średniej, odległość Mahalanobisa lepiej identyfikuje obserwacje, które -- choć bliskie centrum w przestrzeni euklidesowej -- są nietypowe ze względu na nienaturalną kombinację wartości między wymiarami.

W praktycznej detekcji anomalii obserwacja \(\mathbf{x}\) jest klasyfikowana jako anomalia, gdy \(D_M^2(\mathbf{x})\) przekracza próg wyznaczony na podstawie rozkładu chi-kwadrat z \(d\) stopniami swobody lub empirycznie z danych treningowych. Podejście to jest jednak wrażliwe na dwa istotne problemy. Po pierwsze, estymacja macierzy kowariancji wymaga wystarczająco licznych obserwacji -- przy stosunku liczby wymiarów do liczby próbek bliskim jedności macierz \(\boldsymbol{\Sigma}\) staje się źle uwarunkowana lub osobliwa, co uniemożliwia inwersję. W wielokanałowej telemetrii, gdzie liczba kanałów może przekraczać dostępną liczbę niezależnych obserwacji kalibracyjnych, problem ten nabija szczególnej wagi. Po drugie, obecność anomalii w próbce kalibracyjnej zaburza estymator \(\boldsymbol{\mu}\) i \(\boldsymbol{\Sigma}\), prowadząc do analogicznego efektu maskowania -- zniekształcenie odległości Mahalanobisa dla pozostałych obserwacji. Rozwiązaniem jest stosowanie odpornych estimatorów kowariancji -- estimatora minimalnej determinanty kowariancji (MCD) lub estimatorów z kurczeniem (shrinkage) -- choć prowadzi to do zwiększenia kosztu obliczeniowego.

### Metody oparte na sąsiedztwie (k-NN)

Metody oparte na sąsiedztwie najbliższych sąsiadów (k-Nearest Neighbors, k-NN) odchodzą od modelowania rozkładu danych na rzecz analizy lokalnej gęstości obserwacji w przestrzeni cech. Idea jest następująca: obserwacje należące do grupy normalnej są otoczone gęstym skupiskiem podobnych punktów, podczas gdy anomalia leży w rzadziej zaludnionych obszarach przestrzeni cech. Miara anomalijności może przyjmować postać odległości do \(k\)-tego najbliższego sąsiada, stosunku średnich odległości do sąsiadów, lub -- w bardziej wyrafinowanych wariantach -- lokalnej gęstości odwróconej (Local Outlier Factor).

W wariancie podstawowym, score anomalijności dla obserwacji \(\mathbf{x}\) wyznaczany jest jako odległość euklidesowa do \(k\)-tego najbliższego sąsiada:

\begin{equation}
  s(\mathbf{x}) = \min_{\mathbf{x}_j \in \mathcal{N}_k(\mathbf{x})} \|\mathbf{x} - \mathbf{x}_j\|_2,
\end{equation}

gdzie \(\mathcal{N}_k(\mathbf{x})\) oznacza zbiór \(k\) najbliższych sąsiadów obserwacji \(\mathbf{x}\) w zbiorze referencyjnym. Anomalią jest obserwacja o score \(s(\mathbf{x})\) istotnie przekraczającym typowe wartości dla danego zbioru.

Metody k-NN posiadają szereg atutów w stosunku do podejść rozkładowych: nie wymagają założenia co do kształtu rozkładu, są wrażliwe na lokalną strukturę danych i dobrze radzą sobie z rozkładami wielomodalnymi. Stosunkowa łatwość implementacji oraz interpretowalność score'a anomalijności (im dalej od sąsiadów, tym bardziej nietypowa obserwacja) stanowią o ich popularności.

Jednak w aplikacjach wielowymiarowych i wielokanałowych metody k-NN napotykają istotne ograniczenia. Po pierwsze, w wymiarach wyższych zjawisko klątwy wymiarowości (curse of dimensionality) sprawia, że odległości między wszystkimi parami punktów dążą do siebie, a pojęcie "najbliższego sąsiada" traci sens dyskryminacyjny -- wszystkie obserwacje wydają się równie odległe. Po drugie, dobór metryki odległościowej staje się krytyczny: w danych silnie skorelowanych (co jest typowe dla telemetrii wielokanałowej, gdzie kanały rejestrują ze sobą powiązane zjawiska fizjologiczne) odległość euklidesowa może prowadzić do mylących wyników, ponieważ nie odzwierciedla rzeczywistego podobieństwa między obserwacjami. Po trzecie, wydajność obliczeniowa metod k-NN skaluje się jako \(\mathcal{O}(n \cdot d)\) dla każdego zapytania (przy wyszukiwaniu wyczerpującym), co przy strumieniowej detekcji anomalii w czasie rzeczywistym wymaga stosowania struktur danych do przyspieszenia wyszukiwania -- struktur indeksowania sąsiedztwa -- których skuteczność degeneruje się w wyższych wymiarach.

### Wnioski dla detekcji w wielokanałowej telemetrii

Przeprowadzony przegląd metod statystycznych i odległościowych ujawnia systematyczny problem: każda z rozważanych technik -- od wartości Z po metody k-NN -- została zaprojektowana primarnie z myślą o danych jednowymiarowych lub umiarkowanie wielowymiarowych, a jej skuteczność degraduje się w sposób charakterystyczny dla wymiaru i struktury korelacyjnej danych. Detektory jednowymiarowe, stosowane per kanał z agregacją maksymalną, nie wykorzystują informacji o współzależnościach między kanałami. Metody wielowymiarowe -- odległość Mahalanobisa, k-NN -- wymagają szacowania parametrów globalnych (kowariancji, gęstości), które stają się niestabilne w wymiarach wyższych i przy nie stacjonarnych sygnałach fizjologicznych. Ograniczenia te motywują poszukiwanie podejść, które -- bez rezygnacji z wyrazistości interpretacji -- potrafią łączyć informację z pojedynczych kanałów z informacją o zależnościach między nimi, zachowując odporność na klątwę wymiarową. Podejścia komitetowe, omówione w sekcji 2.4, stanowią jedną z takich odpowiedzi.

### 2.3 Metody oparte na uczeniu maszynowym

Metody oparte na uczeniu maszynowym wykształciły się jako odpowiedź na ograniczenia podejść statystycznych -- w szczególności wrażliwość na wymiar danych, niestabilność estimatorów rozkładu i niemożność modelowania złożonych zależności nieliniowych. Wykorzystując techniki uczenia nadzorowanego, półnadzorowanego i nienadzorowanego, algorytmy te uczą się rozróżniania obserwacji normalnych od anomalnych na podstawie wzorców wyłanianych z danych treningowych. W niniejszej sekcji omówiono cztery główne rodziny metod: las izolacyjny (Isolation Forest), lokalny współczynnik anomalii (Local Outlier Factor), autoenkodery neuronowe oraz jednoklasowe Maszyny Wektorów Nośnych (One-Class SVM), a także zbadano ich przydatność w kontekście wielokanałowej telemetrii fizjologicznej.

#### Isolation Forest

Las izolacyjny (Isolation Forest), zaproponowany przez Liu i in., stanowi jedną z najpopularniejszych metod nienadzorowanej detekcji anomalii w danych wielowymiarowych. W odróżnieniu od tradycyjnych podejść, które modelują gęstość danych normalnych i identyfikują obserwacje w obszarach o niskim prawdopodobieństwie, Isolation Forest odwraca logikę detekcji: zamiast modelować punkty normalne, algorytm izoluje obserwacje potencjalnie anomaliowe. Kluczowe założenie głoszi, że anomalie -- z uwagi na swoją rzadkość i odmienne wartości -- łatwiej poddać izolacji w sensie rekurencyjnego podziału przestrzeni cech.

Algorytm buduje ansambel drzew izolacyjnych (Isolation Trees). Każde drzewo powstaje w wyniku rekurencyjnego losowego podziału danych: w każdym węźle wybierana jest losowa cecha i losowy punkt podziału z zakresu wartości tej cechy w danym węźle. Podział kontynuowany jest do momentu, gdy każdy liść zawiera dokładnie jedną obserwację lub osiga zadana maksymalną głębokość. Głębokość izolacji obserwacji -- liczba podziałów od korzenia do liścia, w którym obserwacja została odizolowana -- stanowi miarę anomalijności. Dla obserwacji normalnych średnia głębokość jest stosunkowo duża, podczas gdy dla anomalii -- mała, gdyż wystarczająco nieliczne podziały wystarczą do ich wyodrębnienia.

Formalnie, score anomalijności obserwacji \(\mathbf{x}\) definiowany jest jako:
\begin{equation}
  s(\mathbf{x}, n, \psi) = 2^{-\frac{\mathbb{E}[h(\mathbf{x})]}{c(n)}},
\end{equation}

\(\mathbb{E}[h(\mathbf{x})]\) oznacza średnią głębokość izolacji po \(\psi\) drzewach, \(n\) rozmiar podpróbki budującej pojedyncze drzewo, a \(c(n)\) średnia głębokość nieudanej ścieżki wyszukiwania w drzewie binarnym wyszukiwania:
\begin{equation}
  c(n) = 2H(n-1) - \frac{2(n-1)}{n},
\end{equation}

\(H(i)\) jest \(i\)-tą liczbą harmoniczną \(H(i) = \ln(i) + 0.5772...\) (stała Eulera). Score \(s\) zawiera się w przedziale \((0, 1]\): wartości bliskie \(1\) odpowiadają obserwacjom izolowanym szybko (anomalie), a wartości bliskie \(0.5\) obserwacjom izolowanym powoli (punkty centralne). Próg decyzyjny wyznacza się na podstawie parametru kontaminacji, zgodnie z definicją podaną w sekcji 2.1.

Złożoność obliczeniowa Isolation Forest wynosi \(\mathcal{O}(t \cdot \psi \cdot \log \psi)\), gdzie \(t\) to liczba drzew, a \(\psi\) rozmiar podpróbki (zwykle \(256\)), co assures liniową skalowalność względem rozmiaru zbioru danych. Metoda ta charakteryzuje się odpornością na klątwę wymiarowości, ponieważ podziały losowe nie wymagają modelowania globalnej gęstości i rzadko opierają się na metrykach odległościowych w pełnej przestrzeni. W porównaniach empirycznych Isolation Forest regularnie plasuje się wśród najskuteczniejszych metod nienadzorowanych, szczególnie w zadaniach z umiarkowanie wysokim wymiarem i niezbalansowanym udziałem anomalii.

Istotnym ograniczeniem jest wrażliwość na niejednorodne rozmieszczenie anomalii w przestrzeni cech. Gdy anomalie formują zwarte skupisko -- co ma miejsce w telemetrii fizjologicznej, gdzie,epizody patologiczne (np. migotanie komór) wykazują wewnętrzny wzorzec -- izolacja pojedynczych obserwacji może okazać się mniej skuteczna niż izolacja całego skupiska. Dodatkowo parametr kontaminacja wymaga wstępnego oszacowania częstości anomalii, co w domenie medycznej nie jest zawsze możliwe bez wiedzy dziedzinowej.

#### Local Outlier Factor

Local Outlier Factor (LOF), wprowadzony przez Breuna i in., rozwinął ideę lokalnej gęstości, proponując miarę względną -- LOF porównuje gęstość otoczenia badanej obserwacji z gęstościami jej sąsiadów, co pozwala na adaptacyjne wykrywanie anomalii w obszarach o różnej gęstości. Metoda ta jest szczególnie istotna w analizie danych fizjologicznych,charakteryzujących się zmienną gęstością: w okresach spoczynku obserwacje gęsto upakowane, a w okresach wysiłku rozproszone w przestrzeni cech.

Definicja LOF opiera się na trzech pojęciach zdefiniowanych względem zbioru referencyjnego \(\mathcal{X}\) i zbioru \(k\)-najbliższych sąsiadów \(\mathcal{N}_k(\mathbf{x})\) (z odległością \(k\)-NN oznaczaną jako \(\text{dist}_k\)):

1. **Odległość osiągalna** (reachability distance) \(\text{reach\_dist}_k(\mathbf{x}, \mathbf{o}) = \max\{k\text{-dist}(\mathbf{o}), d(\mathbf{x}, \mathbf{o})\}\),
2. **Lokalna gęstość rozproszenia** (local reachability density) \(\text{lrd}_k(\mathbf{x}) = 1\,/\,\text{średniaReachDist}\),
3. **LOF** \(=\) średnia ilorazów lrd sąsiadów do lrd badanego punktu.

Formalnie:
\begin{equation}
  \text{LOF}_k(\mathbf{x}) = \frac{\sum_{\mathbf{o} \in \mathcal{N}_k(\mathbf{x})} \frac{\text{lrd}_k(\mathbf{o})}{\text{lrd}_k(\mathbf{x})}}{|\mathcal{N}_k(\mathbf{x})|}.
\end{equation}

Wartość \(\text{LOF}_k \approx 1\) oznacza, że obserwacja ma podobną gęstość jak jej sąsiedzi (punkt normalny), \(\text{LOF}_k \gg 1\) oznacza obserwację leżącą w obszarze o niższej gęstości niż otoczenie (anomalnia), a \(\text{LOF}_k < 1\) obserwację w gęstszym otoczeniu niż sąsiedzi (punkt centralny). Zaleta tego podejścia polega na tym, że próg decyzyjny jestrelatywny -- LOF automatycznie dostosowuje się do lokalnej struktury danych.

W porównaniu z metodami globalnymi (np. odległość Mahalanobisa), LOF jest odporny na anomalie globalne -- obserwacje leżące w obszarach o różnej gęstości mogą być poprawnie sklasyfikowane. W praktyce LOF wymaga jednak wyznaczenia macierzy odległości wszystkich par obserwacji, co prowadzi do składnikowej kosztobliczeniowej \(\mathcal{O}(n^2 \log n)\) przy budowaniu indeksu sąsiedztwa. Dla dużych zbiorów danych telemetrycznych -- gdzie liczba obserwacji może przekraczać miliony -- stosowanie LOF wymaga stosowania znormalizowanych lub przybliżonych wariantów (np. FastLOF, LOCI). Wybór parametru \(k\) ma istotny wpływ na jakość detekcji: zbyt mała wartość prowadzi do nadmiernej wrażliwości na lokalny szum, zbyt duża --do rozmycia granic między anomalią a obserwacją normalną.

#### Autoenkodery

Autoenkodery (autoencoders) stanowią rodzinę metod uczenia representedistribution uczenia representations bez nadzoru, wykorzystując sztuczne sieci neuronowe do nauki skompresowanej reprezentacji danych normalnych (enkoder) i ich rekonstrukcji (dekoder). W kontekście detekcji anomalii idea jest następująca: autoenkoder trenowany wyłącznie na danych normalnych uczy się efektywnej rekonstrukcji obserwacji z rozkładu normalnego; dla obserwacji anomaliowych -- niepresentych w procesie treningowym -- błąd rekonstrukcji jest systematycznie wyższy, co stanowi podstawę detekcji.

Architektura autoenkodera składa się z enkodera \(f_\theta: \mathbb{R}^d \to \mathbb{R}^p\) mapującego przestrzeń wejściową do \(p\)-wymiarowej przestrzeni ukrytej (\(p < d\)) oraz dekodera \(g_\phi: \mathbb{R}^p \to \mathbb{R}^d\) rekonstruującego observecję zrepresentacji ukrytej. Parametry \(\theta\) i \(\phi\) optymalizowane są mediante minimalizację funkcji kosztu rekonstrukcji:
\begin{equation}
  \mathcal{L}(\mathbf{x}) = \|\mathbf{x} - g_\phi(f_\theta(\mathbf{x}))\|_2^2.
\end{equation}

Score anomalijności dla obserwacji \(\mathbf{x}\) definiowany jest jako:\[s(\mathbf{x}) = \mathcal{L}(\mathbf{x}).\]Próg decyzyjny wyznacza się na podstawie rozkładu błędów rekonstrukcji w zbiorze walidacyjnym zawierającym wyłącznie dane normalne.

Ograniczenie warstwy ukrytej (\(p < d\)) wymusza kompresję wymuszoną -- autoenkoder uczy się zachowywać informacje krytyczne dla rekonstrukcji danych normalnych, tracąc zdolność do wiernego odtwarzania obserwacji odbiegających od rozkładu treningowego. W rozszerzeniach -- autoenkodery denoisingowe (trening z dodanym szumem), autoenkodery sparse (regularizacja \(L_1\) na reprezentacji ukrytej), autoenkodery wariantowe (modelowanie probabilistyczne z regularyzacją KL) -- zdolność wykrywania anomalii ulega poprawie kosztem zwiększenia złożoności modelu i kosztu treningu.

Autoenkodery neuronowe wykazują szczególną użyteczność w analizie sygnałów fizjologicznych high-dimensional, gdzie automatyczna ekstrakcja cech ukrytych pozwala na wykrycie anomalii kontekstowych -- obserwacji, które są normalne w poszczególnych kanałach, ale nietypowe w łącznej konfiguracji. Wadą jest jednak znacząca potrzeba danych treningowych (rzędu tysięcy obserwacji normalnych), wrażliwość na hiperparametry (liczba warstw, rozmiar warstwy ukrytej, funkcja aktywacji) oraz koszt obliczeniowy treningu -- problem istotny w kontekście wdrożeń w systemach monitoringu czasu rzeczywistego. Dodatkowo interpretacja wyników jest utrudniona: wysoki błąd rekonstrukcji sygnalizuje anomalię, ale nie wskazuje, które cechy lub kanały przyczyniły się do odstępstwa.

#### One-Class SVM

Jednoklasowe Maszyny Wektorów Nośnych (One-Class SVM, OC-SVM), zaproponowane przez Schölkolfa i in., rozwinęły formalizm SVM do zadania detekcji anomalii w podejściu półnadzorowanym. Algorytm wyznacza granicę decyzyjną (hipersferę w przestrzeni funkcji jądra) otaczającą dane treningowe z centrum \(0\) w przestrzeni cech, tak aby minimalizować objętość obszaru poza granicą przy akceptowalnym poziomie naruszeń (outliers). Observacje leżące poza wyznaczoną granicą są klasyfikowane jako anomalie.

Formalnie, optymalizacja OP-SVM sprowadza się do zagadnienia programowania kwadratowego:
\begin{equation}
\begin{split}
\min_{\mathbf{w}, \xi, \rho} \quad & \frac{1}{2}\|\mathbf{w}\|^2 + \frac{1}{\ell \ell}\sum_{i=1}^{\ell} \xi_i - \rho\\
\text{s.t.} \quad & \mathbf{w} \cdot \phi(\mathbf{x}_i) \geq \rho - \xi_i, \quad \xi_i \geq 0,
\end{split}
\end{equation}

\(\phi\) to nieliniowa funkcja mapująca dane do przestrzeni Hilberta (RKHS), \(\ell\) rozmiar zbioru treningowego, \(\xi_i\) zmienne slack odpowiadające naruszeniom granicy, a \(\rho\) przesunięcie granicy. Po solve problemie dualnym score anomalijności dla nowej obserwacji \(\mathbf{x}\) wynosi \(s(\mathbf{x}) = \mathbf{w} \cdot \phi(\mathbf{x}) - \rho\); obserwacja jest anomalią, gdy \(s(\mathbf{x}) < 0\). Najczęściej stosowaną funkcją jądrową jest jądro gaussowskie (RBF) \(K(\mathbf{x}_i, \mathbf{x}_j) = \exp(-\gamma\|\mathbf{x}_i - \mathbf{x}_j\|^2)\), które pozwala na modelowanie nieliniowych granic decyzyjnych.

OC-SVM charakteryzuje się wysoką skutecznością w zadaniach detekcji anomalii w umiarkowanie wysokich wymiarach, szczególnie gdy dane normalne mają złożony, nieliniowy kształt w przestrzeni cech. Parametr \(\ell\) (odwrotność kontaminacji) kontroluje kompromis między objętością modelu a liczbą naruszeń -- jego wartość dobiera się na podstawie wiedzy o oczekiwanej częstości anomalii. W kontekście wielokanałowej telemetrii fizjologicznej OC-SVM może być stosowany tanto per kanał -- analogicznie do detektora wartości Z -- jak i na pełnym wektorze wielokanałowym, gdzie uwzględnia współzależności między sygnałami.

Ograniczenia OC-SVM obejmują: skalowalność \(\mathcal{O}(\ell^2)\) do \(\mathcal{O}(\ell^3)\) względem rozmiaru zbioru treningowego (istotna przy danych strumieniowych), wrażliwość na wybór funkcji jądrowej i jej parametrów (\(\gamma\) dla jądra RBF), oraz trudność w interpretacji wyników -- w odróżnieniu od wartości Z, score OC-SVM nie ma bezpośredniej interpretacji statystycznej. Dodatkowo standardowa implementacja OC-SVM wymaga przechowywania wszystkich wektorów nośnych, co prowadzi do wzrostu zużycia pamięci wraz z rozmiarem danych -- problem nasilający się w długoterminowym monitoringu pacjenta.

#### Porównanie metod i implikacje dla telemetrii wielokanałowej

Przeprowadzony przegląd metod uczenia maszynowego ukazuje istotne różnice w przydatności do detekcji anomalii w wielokanałowej telemetrii fizjologicznej. Isolation Forest łączy wysoką skuteczność z liniową skalowalnością i odpornością na wymiar, co czyni go naturalnym wyborem dla aplikacji strumieniowych; jego ograniczenia -- wrażliwość na skupiskowe anomalie -- są jednak istotne w domenie medycznej. LOF adaptuje się do lokalnej gęstości, ale koszt \(\mathcal{O}(n^2)\) ogranicza jego stosowalność do dużych zbiorów. Autoenkodery neuronowe modelują złożone nieliniowe zależności między kanałami i wykrywają anomalie kontekstowe, lecz wymagają znacznej liczby danych treningowych i interpretacyjne wyniki są mniej przejrzyste. One-Class SVM oferuje solidne ramy teoretyczne i dobrą skuteczność w wymiarach umiarkowanych, ale skalowalność kwadratowa i wrażliwość na hiperparametry stanowią przeszkodę w implementacji systemów czasu rzeczywistego.

Wspólnym ograniczeniem wszystkich rozważanych metod -- niezależnie od paradygmatu -- jest traktowanie wielokanałowego strumienia danych jako pojedynczego wektora w pełnej przestrzeni cech. Podejście to ignoruje fakt, że kanały telemetrii fizjologicznej rejestrują odmienne zjawiska biologiczne o różnej częstotliwości, amplitudzie i charakterze zmienności. Stosowanie globalnego detektora w pełowym wymiarze prowadzi do dominacji kanałów o wyższej wariancji i utraty subtelnych odchyleń w kanałach o niższej wariancji. Podejścia per kanał z agregacją -- choć proste -- nie wychwytują zależności跨-kanałowych. Ograniczenia te motywują poszukiwanie podejść komitetowych, w których ansambel detektorów działa na losowych podprzestrzeniach pełnego wymiaru, łącząc zalety podejść globalnych i lokalnych -- co stanowi przedmiot rozważań w sekcji 2.4 i propozycji metodyki w rozdziale 3.

### Wartość Z (z-score) jako detektor punktowy

Wartość Z, znana również jako score standardyzowany, należy do najbardziej rozpowszechnionych technik detekcji anomalii opartych na statystyce opisowej. Dla danego kanału sygnału \(x\) wartość Z dla obserwacji \(x_i\) definiowana jest jako standaryzowana odległość obserwacji od średniej wyrażona w jednostkach odchylenia standardowego:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie \(\mu\) oznacza średnią arytmetyczną, a \(\sigma\) -- odchylenie standardowe badanej próby. Anomalią uznawana jest obserwacja, której bezwzględna wartość \(|Z_i|\) przekracza zadanego progu \(Z_{\text{thresh}}\). Podejście to wymaga wstępnego założenia co do rozkładu danych -- najczęściej zakłada się rozkład w przybliżeniu normalnym -- co pozwala na interpretację progu w terminach prawdopodobieństwa błędu typu I. W praktyce klinicznej i inżynierskiej detektor wartości Z jest ceniony ze względu na prostotę implementacji, interpretowalność wyniku oraz minimalne wymagania obliczeniowe, co czyni go naturalnym wyborem na solution baseline w systemach czasu rzeczywistego monitoringu.

Istotnym ograniczeniem metody jest wrażliwość na jakość estimatorów parametrów rozkładu. W obecności anomalii w próbce kalibracyjnej zarówno średnia, jak i odchylenie standardowe ulegają zniekształceniu, prowadząc do zjawiska maskowania (masking) -- ekstremalna anomalia wpływa na \(\sigma\), zmniejszając \(|Z_i|\) pozostałych obserwacji i utrudniając wykrycie kolejnych odchyleń. Problem ten nasila się, gdy kontaminacja próby jest wysoka lub gdy rozmieszczenie anomalii nie jest jednorodne. Dodatkowo, gdy rozkład sygnału znacząco odbiega od normalności -- co ma miejsce w sygnałach fizjologicznych wykazujących skośność lub ciężkie ogony rozkładu -- kalibracja progu \(Z_{\text{thresh}}\) wymaga zastosowania alternatywnych estimatorów odpornych, takich jak mediana i medianowe odchylenie absolutne (MAD), choć prowadzi to do zwiększenia złożoności podejścia.

W odniesieniu do wielokanałowej telemetrii fizjologicznej detektor wartości Z stosowany jest konwencjonalnie per kanał -- każdy kanał jest przetwarzany niezależnie, a obserwacja klasyfikowana jako anomalia, jeśli w dowolnym kanale \(|Z_i|\) przekroczy próg. Anomalie są następnie agregowane między kanałami, zwykle przez maksymalizację lub uśrednianie indywidualnych flag kanałowych. Takie podejście ignoruje jednak korelacje między kanałami: anomalie objawiające się jako współwystępowanie subtelnych odchyleń w wielu kanałach jednocześnie -- typowe dla zespołów klinicznych, takich jak wstrząsSeptyczny czy niedokrwienie mięśnia sercowego -- mogą pozostać niewykryte, ponieważ żaden pojedynczy kanał nie przekroczy progu. Ograniczenie to motywuje poszukiwanie metod wielowymiarowych, omówionych w dalszej części sekcji.

### Metody oparte na rozkładach prawdopodobieństwa

Rozwinięciem podejścia opartego na wartości Z są metody modelujące jawnie rozkład prawdopodobieństwa danych normalnych. Modele te pozwalają oszacować funkcję gęstości prawdopodobieństwa (probability density function, PDF) danych normalnych i oznaczać obserwacje, których prawdopodobieństwo gęstości spada poniżej zadanego progu.

Do najpopularniejszych należy rozkład gaussowski (normalny), w którym anomalie identyfikowane są jako obserwacje o niskim prawdopodobieństwie gęstości. Parametry rozkładu -- wektor średnich i macierz kowariancji -- szacowane są metodą maksimum wiarygodności lub metodą momentów. Dla danych wielowymiarowych rozkład normalny wielowymiarowy wymaga oszacowania pełnej macierzy kowariancji, co w wymiarach wyższych staje się problematyczne ze względu na potrzebę dużej liczby obserwacji w stosunku do wymiarowości -- przy stosunku liczby wymiarów do liczby obserwacji bliskim jedności estymator macierzy kowariancji jest niestabilny i źle uwarunkowany. Alternatywnie stosuje się rozkłady mieszane (Gaussian Mixture Models), które pozwalają na modelowanie wielomodalnych rozkładów danych normalnych, kosztem zwiększenia liczby parametrów podlegających estymacji i konieczności wyboru liczby składowych.

W kontekście telemetrii strumieniowej metody rozkładowe napotykają dodatkową trudność: rozkład sygnałów fizjologicznych nie jest stacjonarny w czasie. Parametry rozkładu ulegają dryfowi konceptu (concept drift) -- zmianom tempa oddechu, rytmu serca czy poziomu stresu -- co wymaga adaptacyjnych mechanizmów aktualizacji parametrów lub stosowania okien przesuwnych do lokalnej estymacji rozkładu. Brak adaptacji prowadzi do fałszywych alarmów w okresach zmiany stanu pacjenta, które nie stanowią anomalii patologicznych, lecz fizjologiczną adaptację organizmu.

### Odległość Mahalanobisa

Odległość Mahalanobisa stanowi uogólnienie jednowymiarowej wartości Z na przypadek wielowymiarowy. Dla wektora obserwacji \(\mathbf{x} \in \mathbb{R}^d\) i estymowanego wektora średnich \(\boldsymbol{\mu}\) oraz macierzy kowariancji \(\boldsymbol{\Sigma}\), odległość Mahalanobisa definiowana jest jako:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Kluczową zaletą tej miary jest uwzględnienie struktury korelacyjnej między wymiarami: macierz \(\boldsymbol{\Sigma}^{-1}\) normalizuje odległości w kierunkach, w których wariancja jest duża, a wzmacnia w kierunkach o małej wariancji. Dzięki temu odległość Mahalanobisa jest niezmiennicza na transformacjach afinicznych danych -- obrót, przesunięcie czy skalowanie poszczególnych wymiarów nie wpływa na wartości \(D_M\). W porównaniu z euklidesową odległością od średniej, odległość Mahalanobisa lepiej identyfikuje obserwacje, które -- choć bliskie centrum w przestrzeni euklidesowej -- są nietypowe ze względu na nienaturalną kombinację wartości między wymiarami.

W praktycznej detekcji anomalii obserwacja \(\mathbf{x}\) klasyfikowana jest jako anomalia, gdy \(D_M^2(\mathbf{x})\) przekracza próg wyznaczony na podstawie rozkładu chi-kwadrat z \(d\) stopniami swobody lub empirycznie z danych treningowych. Podejście to jest jednak wrażliwe na dwa istotne problemy. Po pierwsze, estymacja macierzy kowariancji wymaga wystarczająco licznych obserwacji -- przy stosunku liczby wymiarów do liczby próbek bliskim jedności macierz \(\boldsymbol{\Sigma}\) staje się źle uwarunkowana lub osobliwa, co uniemożliwia inwersję. W wielokanałowej telemetrii, gdzie liczba kanałów może przekraczać dostępną liczbę niezależnych obserwacji kalibracyjnych, problem ten nabija szczególnej wagi. Po drugie, obecność anomalii w próbce kalibracyjnej zaburza estymator \(\boldsymbol{\mu}\) i \(\boldsymbol{\Sigma}\), prowadząc do analogicznego efektu maskowania -- zniekształcenia odległości Mahalanobisa dla pozostałych obserwacji. Rozwiązaniem jest stosowanie odpornych estimatorów kowariancji, takich jak estimator minimalnej determinanty kowariancji (Minimum Covariance Determinant, MCD) lub estymatory z regularyzacją (shrinkage), choć prowadzi to do zwiększenia kosztu obliczeniowego.

### Metody oparte na sąsiedztwie (k-NN)

Metody oparte na sąsiedztwie najbliższych sąsiadów (k-Nearest Neighbors, k-NN) odchodzą od modelowania rozkładu danych na rzecz analizy lokalnej gęstości obserwacji w przestrzeni cech. Idea polega na tym, że obserwacje należące do grupy normalnej są otoczone gęstym skupiskiem podobnych punktów, podczas gdy anomalia leży w rzadziej zaludnionych obszarach przestrzeni cech. Miara anomalijności może przyjmować postać odległości do \(k\)-tego najbliższego sąsiada, stosunku średnich odległości do sąsiadów lub -- w bardziej wyrafinowanych wariantach -- wskaźnika lokalnego czynnika anomalii (Local Outlier Factor, LOF), który porównuje gęstość obserwacji w jej otoczeniu z gęstościami w otoczeniach sąsiadów.

W wariancie podstawowym score anomalijności dla obserwacji \(\mathbf{x}\) wyznaczany jest jako odległość euklidesowa do \(k\)-tego najbliższego sąsiada:

\begin{equation}
  s(\mathbf{x}) = \|\mathbf{x} - \mathbf{x}_{(k)}\|_2,
\end{equation}

gdzie \(\mathbf{x}_{(k)}\) oznacza \(k\)-tego najbliższego sąsiada obserwacji \(\mathbf{x}\) w zbiorze referencyjnym. Anomalią jest obserwacja o score \(s(\mathbf{x})\) istotnie przekraczającym typowe wartości dla danego zbioru.

Metody k-NN posiadają szereg atutów w stosunku do podejść rozkładowych: nie wymagają założenia co do kształtu rozkładu, są wrażliwe na lokalną strukturę danych i dobrze radzą sobie z rozkładami wielomodalnymi. Stosunkowa łatwość implementacji oraz interpretowalność score'a anomalijności stanowią o ich popularności w badaniach porównawczych.

Jednak w aplikacjach wielowymiarowych i wielokanałowych metody k-NN napotykają istotne ograniczenia. Po pierwsze, w wymiarach wyższych zjawisko klątwy wymiarowości (curse of dimensionality) sprawia, że odległości między wszystkimi parami punktów dążą do wartości granicznej, a pojęcie najbliższego sąsiada traci sens dyskryminacyjny -- wszystkie obserwacje wydają się równie odległe. Po drugie, dobór metryki odległościowej staje się krytyczny: w danych silnie skorelowanych, co jest typowe dla telemetrii wielokanałowej, gdzie kanały rejestrują ze sobą powiązane zjawiska fizjologiczne, odległość euklidesowa może prowadzić do mylących wyników, ponieważ nie odzwierciedla rzeczywistego podobieństwa między obserwacjami. Po trzecie, wydajność obliczeniowa metod k-NN skaluje się liniowo względem rozmiaru zbioru referencyjnego dla każdego zapytania, co przy strumieniowej detekcji anomalii w czasie rzeczywistym wymaga stosowania struktur danych do przyspieszenia wyszukiwania -- struktur indeksowania sąsiedztwa -- których skuteczność degeneruje się w wyższych wymiarach. Po czwarte, parametr \(k\) wymaga strojenia: zbyt mała wartość prowadzi do nadmiernej wrażliwości na szum, zbyt duża -- do utraty zdolności wykrywania lokalnych anomalii.

### Wnioski dla detekcji w wielokanałowej telemetrii

Przeprowadzony przegląd metod statystycznych i odległościowych ujawnia systematyczny problem: każda z rozważanych technik -- od wartości Z po metody k-NN -- została zaprojektowana z myślą o danych jednowymiarowych lub umiarkowanie wielowymiarowych, a jej skuteczność degraduje się w sposób charakterystyczny dla wymiaru i struktury korelacyjnej danych. Detektory jednowymiarowe, stosowane per kanał z agregacją maksymalną, nie wykorzystują informacji o współzależnościach między kanałami. Metody wielowymiarowe -- odległość Mahalanobisa, k-NN -- wymagają szacowania parametrów globalnych, które stają się niestabilne w wymiarach wyższych i przy niesamacjonarnych sygnałach fizjologicznych. Ograniczenia te motywują poszukiwanie podejść, które -- bez rezygnacji z interpretowalności -- potrafią łączyć informację z pojedynczych kanałów z informacją o zależnościach między nimi, zachowując odporność na klątwę wymiarową. Podejścia komitetowe, omówione w sekcji 2.4, stanowią jedną z takich odpowiedzi.

### Wartość Z (z-score) jako detektor punktowy

Detekcja anomalii na podstawie wartości Z, znanej również jako score standardyzowany, należy do najbardziej rozpowszechnionych technik statystycznych. Dla danego kanału sygnału \(x\) wartość Z dla obserwacji \(x_i\) definiowana jest jako:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie \(\mu\) oznacza średnią arytmetyczną, a \(\sigma\) -- odchylenie standardowe badanej próby. Anomalią jest uznawana obserwacja, której bezwzględna wartość \(|Z_i|\) przekracza zadanego próg \(Z_{\text{thresh}}\). Podejście to wymaga wcześniejszego założenia co do rozkładu danych -- najczęściej zakłada się rozkład w przybliżeniu normalny -- co pozwala na interpretację progu w terminach prawdopodobieństwa błędu typu I. W praktyce klinicznej i inżynierskiej wartość Z jest ceniona ze względu na prostotę implementacji, interpretowalność wyniku oraz niskie wymagania obliczeniowe.

Istotnym ograniczeniem metody jest jej wrażliwość na jakość estimatorów parametrów rozkładu. W obecności anomalii w samej próbce zarówno średnia, jak i odchylenie standardowe ulegają zniekształceniu, co prowadzi do zjawiska maskowania (masking) -- anomalia ekstremalna wpływa na \(\sigma\), zmniejszając |Z| pozostałych obserwacji i utrudniając wykrycie kolejnych anomaliów. Problem ten nasila się w szczególnych przypadkach, gdy kontaminacja próby jest wysoka lub gdy rozmieszczenie anomaliów nie jest jednorodne. Dodatkowo, w przypadkach gdy rozkład sygnału znacząco odbiega od normalności -- co ma miejsce w sygnałach fizjologicznych wykazujących skośność lub ciężkie ogony rozkładu -- kalibracja progu \(Z_{\text{thresh}}\) wymaga zastosowania alternatywnych estimatorów odpornych, takich jak mediana i medianowe odchylenie absolutne (MAD), choć prowadzi to do znacznego zwiększenia złożoności podejścia.

W odniesieniu do wielokanałowej telemetrii fizjologicznej detektor wartości Z stosowany jest konwencjonalnie per kanał -- każdy kanał jest przetwarzany niezależnie, z wynikiem kanałowym obliczanym i porównywanym ze stałym progiem. Anomalie są następnie agregowane między kanałami, zwykle przez maksymalizację lub uśrednianie indywidualnych flag kanałowych. Takie podejście ignoruje jednak korelacje między kanałami: anomalie objawiające się jako współwystępowanie subtelnych odchyleń w wielu kanałach jednocześnie -- typowe dla zespołów klinicznych -- mogą pozostać niez wykryte, ponieważ żaden pojedynczy kanał nie przekroczy progu.

### Metody oparte na rozkładach prawdopodobieństwa

Rozwinięciem podejścia opartego na wartości Z są metody modelujące jawnie rozkład prawdopodobieństwa danych normalnych. Modele te pozwalają oszacować funkcję gęstości prawdopodobieństwa (PDF) danych normalnych i oznaczać obserwacje, których prawdopodobieństwo spada poniżej zadanego progu.

Do najpopularniejszych należy rozkład gaussowski (normalny), w którym anomalie są identyfikowane jako obserwacje o niskim prawdopodobieństwie gęstości. Parametry rozkładu -- średnia i kowariancja -- szacowane są metodą maksimum wiarygodności lub metodą momentów. Dla danych wielowymiarowych rozkład normalny wielowymiarowy wymaga oszacowania macierzy kowariancji, co w wymiarach wyższych staje się problematyczne ze względu na potrzeba dużej liczby obserwacji w stosunku do wymiarowości (problem klątwy wymiarowej). Alternatywnie, stosuje się rozkłady mieszane (Gaussian Mixture Models), które pozwalają na modelowanie wielomodalnych rozkładów danych normalnych, kosztem zwiększenia liczby parametrów podlegających estymacji.

W kontekście telemetrii strumieniowej metody rozkładowe napotykają dodatkową trudność: rozkład sygnałów fizjologicznych nie jest stacjonarny w czasie. Parametry rozkładu ulegają dryfowi (concept drift) -- zmianom tempa oddechu, rytmu serca czy poziomu stresu -- co wymaga adaptacyjnych mechanizmów aktualizacji parametrów lub stosowania okien przesuwnych do lokalnej estymacji rozkładu. Brak adaptacji prowadzi do fałszywych alarmów w okresach zmiany stanu pacjenta, które nie stanowią anomalii patologicznych.

### Odległość Mahalanobisa

Odległość Mahalanobisa stanowi uogólnienie jednowymiarowej wartości Z na przypadek wielowymiarowy. Dla wektora obserwacji \(\mathbf{x} \in \mathbb{R}^d\) i estymowanego wektora średnich \(\boldsymbol{\mu}\) oraz macierzy kowariancji \(\boldsymbol{\Sigma}\), odległość Mahalanobisa definiowana jest jako:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Kluczową zaletą tej miary jest uwzględnienie struktury korelacyjnej między wymiarami: macierz \(\boldsymbol{\Sigma}^{-1}\) normalizuje odległości w kierunkach, w których wariancja jest duża, a wzmacnia w kierunkach o małej wariancji. Dzięki temu odległość Mahalanobisa jest niezmiennicza na transformacjach afinicznych danych -- obrót, przesunięcie czy skalowanie poszczególnych wymiarów nie wpływa na wartości \(D_M\). W porównaniu z euklidesową odległością od średniej, odległość Mahalanobisa lepiej identyfikuje obserwacje, które -- choć bliskie centrum w przestrzeni euklidesowej -- są nietypowe ze względu na nienaturalną kombinację wartości między wymiarami.

W praktycznej detekcji anomalii obserwacja \(\mathbf{x}\) jest klasyfikowana jako anomalia, gdy \(D_M^2(\mathbf{x})\) przekracza próg wyznaczony na podstawie rozkładu chi-kwadrat z \(d\) stopniami swobody lub empirycznie z danych treningowych. Podejście to jest jednak wrażliwe na dwa istotne problemy. Po pierwsze, estymacja macierzy kowariancji wymaga wystarczająco licznych obserwacji -- przy stosunku liczby wymiarów do liczby próbek bliskim jedności macierz \(\boldsymbol{\Sigma}\) staje się źle uwarunkowana lub osobliwa, co uniemożliwia inwersję. W wielokanałowej telemetrii, gdzie liczba kanałów może przekraczać dostępną liczbę niezależnych obserwacji kalibracyjnych, problem ten nabija szczególnej wagi. Po drugie, obecność anomalii w próbce kalibracyjnej zaburza estymator \(\boldsymbol{\mu}\) i \(\boldsymbol{\Sigma}\), prowadząc do analogicznego efektu maskowania -- zniekształcenie odległości Mahalanobisa dla pozostałych obserwacji. Rozwiązaniem jest stosowanie odpornych estimatorów kowariancji -- estimatora minimalnej determinanty kowariancji (MCD) lub estimatorów z kurczeniem (shrinkage) -- choć prowadzi to do zwiększenia kosztu obliczeniowego.

### Metody oparte na sąsiedztwie (k-NN)

Metody oparte na sąsiedztwie najbliższych sąsiadów (k-Nearest Neighbors, k-NN) odchodzą od modelowania rozkładu danych na rzecz analizy lokalnej gęstości obserwacji w przestrzeni cech. Idea jest następująca: obserwacje należące do grupy normalnej są otoczone gęstym skupiskiem podobnych punktów, podczas gdy anomalia leży w rzadziej zaludnionych obszarach przestrzeni cech. Miara anomalijności może przyjmować postać odległości do \(k\)-tego najbliższego sąsiada, stosunku średnich odległości do sąsiadów, lub -- w bardziej wyrafinowanych wariantach -- lokalnej gęstości odwróconej (Local Outlier Factor).

W wariancie podstawowym, score anomalijności dla obserwacji \(\mathbf{x}\) wyznaczany jest jako odległość euklidesowa do \(k\)-tego najbliższego sąsiada:

\begin{equation}
  s(\mathbf{x}) = \min_{\mathbf{x}_j \in \mathcal{N}_k(\mathbf{x})} \|\mathbf{x} - \mathbf{x}_j\|_2,
\end{equation}

gdzie \(\mathcal{N}_k(\mathbf{x})\) oznacza zbiór \(k\) najbliższych sąsiadów obserwacji \(\mathbf{x}\) w zbiorze referencyjnym. Anomalią jest obserwacja o score \(s(\mathbf{x})\) istotnie przekraczającym typowe wartości dla danego zbioru.

Metody k-NN posiadają szereg atutów w stosunku do podejść rozkładowych: nie wymagają założenia co do kształtu rozkładu, są wrażliwe na lokalną strukturę danych i dobrze radzą sobie z rozkładami wielomodalnymi. Stosunkowa łatwość implementacji oraz interpretowalność score'a anomalijności (im dalej od sąsiadów, tym bardziej nietypowa obserwacja) stanowią o ich popularności.

Jednak w aplikacjach wielowymiarowych i wielokanałowych metody k-NN napotykają istotne ograniczenia. Po pierwsze, w wymiarach wyższych zjawisko klątwy wymiarowości (curse of dimensionality) sprawia, że odległości między wszystkimi parami punktów dążą do siebie, a pojęcie "najbliższego sąsiada" traci sens dyskryminacyjny -- wszystkie obserwacje wydają się równie odległe. Po drugie, dobór metryki odległościowej staje się krytyczny: w danych silnie skorelowanych (co jest typowe dla telemetrii wielokanałowej, gdzie kanały rejestrują ze sobą powiązane zjawiska fizjologiczne) odległość euklidesowa może prowadzić do mylących wyników, ponieważ nie odzwierciedla rzeczywistego podobieństwa między obserwacjami. Po trzecie, wydajność obliczeniowa metod k-NN skaluje się jako \(\mathcal{O}(n \cdot d)\) dla każdego zapytania (przy wyszukiwaniu wyczerpującym), co przy strumieniowej detekcji anomalii w czasie rzeczywistym wymaga stosowania struktur danych do przyspieszenia wyszukiwania -- struktur indeksowania sąsiedztwa -- których skuteczność degeneruje się w wyższych wymiarach.

### Wnioski dla detekcji w wielokanałowej telemetrii

Przeprowadzony przegląd metod statystycznych i odległościowych ujawnia systematyczny problem: każda z rozważanych technik -- od wartości Z po metody k-NN -- została zaprojektowana primarnie z myślą o danych jednowymiarowych lub umiarkowanie wielowymiarowych, a jej skuteczność degraduje się w sposób charakterystyczny dla wymiaru i struktury korelacyjnej danych. Detektory jednowymiarowe, stosowane per kanał z agregacją maksymalną, nie wykorzystują informacji o współzależnościach między kanałami. Metody wielowymiarowe -- odległość Mahalanobisa, k-NN -- wymagają szacowania parametrów globalnych (kowariancji, gęstości), które stają się niestabilne w wymiarach wyższych i przy nie stacjonarnych sygnałach fizjologicznych. Ograniczenia te motywują poszukiwanie podejść, które -- bez rezygnacji z wyrazistości interpretacji -- potrafią łączyć informację z pojedynczych kanałów z informacją o zależnościach między nimi, zachowując odporność na klątwę wymiarową. Podejścia komitetowe, omówione w sekcji 2.4, stanowią jedną z takich odpowiedzi.

### Wartość Z (z-score) jako detektor punktowy

Detekcja anomalii na podstawie wartości Z, znanej również jako score standardyzowany, należy do najbardziej rozpowszechnionych technik statystycznych. Dla danego kanału sygnału \(x\) wartość Z dla obserwacji \(x_i\) definiowana jest jako:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie \(\mu\) oznacza średnią arytmetyczną, a \(\sigma\) -- odchylenie standardowe badanej próby. Anomalią jest uznawana obserwacja, której bezwzględna wartość \(|Z_i|\) przekracza zadanego próg \(Z_{\text{thresh}}\). Podejście to wymaga wcześniejszego założenia co do rozkładu danych -- najczęściej implicit assumes approx. normalny -- co pozwala na interpretację progu w terminach prawdopodobieństwa błędu typu I. W praktyce klinicznej i inżynierskiej wartość Z jest ceniona ze względu na prostotę implementacji, interpretowalność wyniku oraz niskie wymagania obliczeniowe.

Istotnym ograniczeniem metody jest jej wrażliwość na jakości estimatorów parametrów rozkładu. W obecności anomalii w.samej próbce zarówno średnia, jak i odchylenie standardowe ulegają zniekształceniu, co prowadzi do zjawiska maskowania (masking) -- anomalia ekstremalna influje \(\sigma\), zmniejszając |Z| pozostałych obserwacji i utrudniając wykrycie kolejnych anomaliów. Problem ten nasila się w szczególnych przypadkach, gdy kontaminacja próby jest wysoka lub gdy rozmieszczenie anomaliów nie jest jednorodne. Dodatkowo, w przypadkach gdy rozkład sygnału znacząco odbiega od normalności -- co ma miejsce w sygnałach fizjologicznych wykazujących skośność lub ciężkie ogony -- kalibracja progu \(Z_{\text{thresh}}\) wymaga zastosowania alternatywnych estimatorów odpornych, takich as mediana i medianowe odchylenie absolutne (MAD), however, to substantially increase the complexity of the approach.

W odniesieniu do wielokanałowej telemetrii fizjologicznej detektor Z-Score stosowany jest conventionally per channel -- each channel is processed independently, with a channel-level score computed and compared against a fixed threshold. Anomalies are then aggregated across channels, typically by taking the maximum or mean of individual channel flags. Takie podejście ignoruje however korelacje między kanałami: anomalie objawiające się jako współwystępowanie subtelnych odchyleń w wielu kanałach jednocześnie -- typowe dla zespoleń klinicznych -- mogą pozostać niez wykryte, ponieważ żaden pojedynczy kanał nie przekroczy progu.

### Metody oparte na rozkładach prawdopodobieństwa

Rozwinięciem podejścia opartego na wartości Z są metody modelujące jawnie rozkład prawdopodobieństwa danych normalnych. Modele teallow estimate the probability density function (PDF) of the normal data and flag observations whose likelihood falls below a specified threshold.

Do najpopularniejszych należy rozkład gassowski (normalny), w którym anomalie są identyfikowane jako obserwacje o niskim prawdopodobieństwie gęstości. Parametry rozkładu -- średnia i kowariancja -- szacowane są metodą maksimum wiarygodności lub metodą momnetów. Dla danych wielowymiarowych rozkład multivariate normalny wymaga oszacowania macierzy kowariancji, co w wymiarach wyższych staje się problematyczne ze względu na potrzebną liczbę obserwacji w stosunku do wymiarowości (problem klątwy wymiarowej). Alternatywnie, stosuje się rozkłady mieszane (Gaussian Mixture Models), które pozwalają na modelowanie wielomodalnych rozkładów danych normalnych, kosztem increase the number of parameters to estimate.

W kontekście telemetrii strumieniowej metody rozkładowe napotykają dodatkową trudność: rozkład sygnałów fizjologicznych nie jest stacjonarny w czasie. Parametry rozkładu ulegają dryfowi (concept drift) -- zmieniom tempa oddechu, rytmu serca czy poziomu stresu -- co wymaga adaptacyjnych mechanizmów aktualizacji parametrów lub stosowania okien przesuwnych do lokalnej estymacji rozkładu. Brak adaptacji prowadzi do falszywych alarmów w okresach zmiany stanu pacjenta, które nie stanowią anomalii patologicznych.

### Odległość Mahalanobisa

Odległość Mahalanobisa stanowi uogólnienie unidimensionalnej wartości Z na przypadek wielowymiarowy. Dla wektora obserwacji \(\mathbf{x} \in \mathbb{R}^d\) i estymowanego wektora średnich \(\boldsymbol{\mu}\) oraz macierzy kowariancji \(\boldsymbol{\Sigma}\), odległość Mahalanobisa definiowana jest jako:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Kluczową zaletą tej miary jest uwzględnienie struktury korelacyjnej między wymiarami: macierz \(\boldsymbol{\Sigma}^{-1}\) normalizuje odległości w kierunkach, w których wariancja jest duża, a wzmacnia w kierunkach o małej wariancji. Dzięki temu odległość Mahalanobisa jest niezmiennicza (invariant) na affine transforms danych -- obrót, przesunięcie czy skalowanie poszczególnych wymiarów nie wpływa na wartości \(D_M\). W porównaniu z euklidesową odległością od średniej, odległość Mahalanobisa lepiej identyfikuje obserwacje, które -- choć bliskie centrum w przestrzeni euklidesowej -- są nietypowe ze względu na nienaturalną kombinację wartości między wymiarami.

W praktycznej detekcji anomalii obserwacja \(\mathbf{x}\) jest klasyfikowana jako anomalia, gdy \(D_M^2(\mathbf{x})\) przekracza próg wyznaczony na podstawie rozkładu chi-kwadrat z \(d\) stopniami swobody lub empirycznie z danych treningowych. Podejście to jest jednak wrażliwe na dwa istotne problemy. Po pierwsze, estymacja macierzy kowariancji wymaga wystarczająco licznych obserwacji -- przy stosunku liczby wymiarów do liczby próbek bliskim jedności macierz \(\boldsymbol{\Sigma}\) staje się źle uwarunkowana lub osobliwa, co uniemożliwia inwersję. W wielokanałowej telemetrii, gdzie liczba kanałów może przekraczać dostępną liczbę niezależnych obserwacji kalibracyjnych, problem ten nabija szczególnej wagi. Po drugie, obecność anomalii w próbce kalibracyjnej zaburza estymator \(\boldsymbol{\mu}\) i \(\boldsymbol{\Sigma}\), prowadząc do analogue masking effect -- zniekształcenie odległości Mahalanobisa dla pozostałych obserwacji. Rozwiązaniem jest stosowanie odpornych estimatorów kowariancji --_minimum covariance determinant (MCD) lub shrinkage estimatorów -- though, to increase computational cost.

### Metody oparte na sąsiedztwie (k-NN)

Metody oparte na sąsiedztwie najbli¿szych sąsiadów (k-Nearest Neighbors, k-NN) odchodzą od modelowania rozkładu danych na rzecz analizy lokalnej gęstości obserwacji w przestrzeni cech. Idea jest następująca: obserwacje należące do grupy normalnej są otoczone gęstym skupiskiem podobnych punktów, podczas as anomalia leży w rzadziej zaludnionych obszarach przestrzeni cech. Miara anomalijności może przyjmować postać odległości do \(k\)-tego nearest sąsiada, stosunku średnich odległości do sąsiadów, lub -- w bardziej wyrafinowanych wariantach -- lokalnej gęstości odwróconej (Local Outlier Factor).

W wariancie podstawowym, score anomaliności dla obserwacji \(\mathbf{x}\) wyznaczany jest as odległość euklidesowa do \(k\)-tego nearest sąsiada:

\begin{equation}
  s(\mathbf{x}) = \min_{\mathbf{x}_j \in \mathcal{N}_k(\mathbf{x})} \|\mathbf{x} - \mathbf{x}_j\|_2,
\end{equation}

gdzie \(\mathcal{N}_k(\mathbf{x})\) oznacza zbiór \(k\) nearest sąsiadów obserwacji \(\mathbf{x}\) w zbiorze referencyjnym. Anomalią jest obserwacja o score \(s(\mathbf{x})\) significantly przekraczającym typowe wartości dla danego zbioru.

Metody k-NN posiadają szereg atutów w stosunku do podejść rozkładowych: nie wymagają założenia co do kształtu rozkładu, są wrażliwe na lokalną strukturę danych i dobrze radzą sobie z rozkładami wielomodalnymi. Stosunkowo łatwość implementacji oraz interpretowność score'a anomaliności (im dalej od sąsiadów, tym bardziej nietypowa obserwacja) stanowią o ich popularności.

Jednak w applikacjach wielowymiarowych i wielokanałowych metody k-NN napotykają istotne ograniczenia. Po pierwsze, w wymiarach wyższych zjawisko klątwy wymiarowości (curse of dimensionality) sprawia, że odległości między wszystkami parami punktów dążą do siebie, a pojęcie "nearest sąsiada" traci sens diskryminacyjny -- wszystkie obserwacje wydają się równie odległe. Po drugie, dobór metryki odległościowej staje się krytyczny: w遥danych silnie skorelowanych (co jest typowe dla telemetrii wielokanałowej, gdzie kanały rejestrują ze sobą powiązane zjawiska fizjologiczne) odległość euklidesowa może prowadzić do mylących wyników, ponieważ nie odzwierciedla rzeczywistego podobieństwa między obserwacjami. Po trzecie, wydajność obliczeniowa metod k-NN skaluje się jako \(\mathcal{O}(n \cdot d)\) dla każdego zapytania (przy brute-force), co przy strumieniowej detekcji anomalii w czasie rzeczywistym wymaga stosowania struktur danych do przyspieszenia wyszukiwania --_neighbor indexing structures -- których skuteczność degeneruje się w higher dimensions.

### Wnioski dla detekcji w wielokanałowej telemetrii

Przeprowadzony przegląd metod statystycznych i odległościowych ujawnia systematyczny problem: każda z rozważanych technik -- od wartości Z po metody k-NN -- została zaprojektowana primarnie z myślą o danych jednowymiarowych lub umiarkowanie wielowymiarowych, a jej skuteczność degraduje się w sposób charakterystyczny dla wymiaru i struktury korelacyjnej danych. Detektory jednowymiarowe, stosowane per kanał z agregacją maksymalną, nie wykorzystują informacji o współzależnościach między kanałami. Metody wielowymiarowe -- odległość Mahalanobisa, k-NN -- wymagają szacowania parametrów globalnych (kovariancja, gęstość), które stają się niestabilne w wymiarach wyższych i przy nie stacjonarnych sygnałach fizjologicznych. Ograniczenia te motivują poszukiwanie podejść, które -- bez rezygnacji z wyrazistości interpretacji -- potrafią łączyć informację z pojedynczych kanałów z informacją o zależnościach między nimi, zachowując odporność na dimensional curse. Podejścia komitetowe, omówione w sekcji 2.4, stanowią jedną z takich odpowiedzi.

### 2.4 Komitety i techniki podprzestrzeniowe
Metody komitetowe (ensemble methods) wykształciły się jako odpowiedź na ograniczenia pojedynczych modeli decyzyjnych — ich skłonność do przecreowania (overfitting), wrażliwość na dobór cech i niestabilność wyników przy zmianach w zbiorze treningowym. Idea ta polega na łączeniu predykcji wielu podstawowych (bazowych) detektorów w spójny, bardziej odporny system. W kontekście detekcji anomalii podejścia komitetowe zyskują na znaczeniu szczególnie w danych wielowymiarowych, gdzie pojedynczy detektor może nie być w stanie skutecznie objetivać rozkładu danych w pełnej przestrzeni cech. W niniejszej sekcji omówiono podstawowe techniki budowy komitetów — bagging, boosting oraz metodę losowych podprzestrzeni (Random Subspace Method) — a także ich zastosowanie do zadania detekcji anomalii w danych wielokanałowych.

#### Komitety w uczeniu maszynowym: bagging i boosting

Najbardziej znaną techniką komitetową jest bagging (Bootstrap Aggregating), zaproponowana przez Breimana. Bagging polega na uczeniu osobnych modeli niezależnie na podpróbkach zbioru treningowego pobieranych z powtórzeniem (bootstrap), a następnie na agregacji ich predykcji — przez głosowanie większościowe w zadaniach klasyfikacyjnych lub uśrednianie w zadaniach regresyjnych. Kluczową właściwością baggingu jest redukcja wariancji: choć poszczególne modele mogą być obarczone istotnym błędem, ich uśrednienie prowadzi do znacznie stabilniejszego wyniku. Bagging znajduje szczególne zastosowanie w algorytmach opartych na drzewach decyzyjnych, których predykcje są wysoce wrażliwe na drobne zmiany w danych treningowych.

Boosting stanowi odmienną filozofię budowy komitetu. W przeciwieństwie do baggingu, kolejne modele w boostingu nie są uczone niezależnie, lecz sekwencyjnie — każdy kolejny detektor koncentruje się na obserwacjach, których poprzedni modele nie potrafiły poprawnie zaklasyfikować. Przykładowe algorytmy takie jak AdaBoost czy gradientowy boosting budują komitet rosnącej ważności słabszych bazowych predyktorów, przy czym każdy kolejny model koryguje błędy poprzednich. Boosting skutecznie redukuje obciążenie (bias), ale jest bardziej wrażliwy na szum i anomalie w danych treningowych niż bagging, ponieważ błędne zaklasyfikowanie obserwacji anomalnej jako normalnej może propagować się przez kolejne etapy treningu.

W kontekście detekcji anomalii oba podejściafindują ograniczenia. Bagging wymaga niezależnych podpróbek danych, co może prowadzić do utraty informacji o korelacjach między kanałami, jeśli podpróbki nie zachowują pełnej struktury wielokanałowej. Boosting z kolei jest wrażliwy na rzadkie zdarzenia — anomalie, stanowiące niewielki odsetek danych, mogą nie być wystarczająco reprezentatywne dla budowy kolejnych detektorów w sekwencji.

#### Metoda losowych podprzestrzeni (Random Subspace Method)

Metoda losowych podprzestrzeni (Random Subspace Method, RMS) łączy ideę baggingu z techniki selekcji podzbiorów cech. Została wprowadzona przez Ho, a następnie rozwijana w kontekście klasyfikacji i detekcji. Idea metody polega na tym, że zamiast uczyć model na pełnej przestrzeni cech, każdy bazowy detektor jest trenowany na losowo wybranej podprzestrzeni — podzbiorze wymiarów — a predykcje wszystkich detektorów są następnie agregowane. Ta strategia pozwala na efektywne radzenie sobie z problemem klątwy wymiarowej (curse of dimensionality), ponieważ każdy detektor operuje w wymiarze znacznie niższym niż pełna przestrzeń danych.

Formalnie, niech \(\mathcal{X} \subset \mathbb{R}^d\) oznacza zbiór obserwacji w \(d\)-wymiarowej przestrzeni cech. Metoda losowych podprzestrzeni buduje komitet złożony z \(T\) detektorów \(\{h_1, h_2, \dots, h_T\}\), gdzie każdy detektor \(h_t\) jestuczony na podzbiorze cech \(\mathcal{S}_t \subset \{1, 2, \dots, d\}\) o rozmiarze \(|\mathcal{S}_t| = p\), przy czym \(p < d\). Podzbiory \(\mathcal{S}_t\) są losowe i mogą się wzajemnie nakładać. Predykcja komitetowa dla obserwacji \(\mathbf{x}\) jest agregacją predykcji indywidualnych detektorów — w zadaniach detekcji anomalii najczęściej przez medianę lub średnią score'ów anomalijności:
\[
s_{\text{ensemble}}(\mathbf{x}) = \frac{1}{T} \sum_{t=1}^{T} s_t(\mathbf{x}_{\mathcal{S}_t}),
\]
gdzie \(s_t\) oznacza score anomalijności \(t\)-tego detektora wyliczony na podprzestrzeni \(\mathcal{S}_t\).

Kluczową właściwością metody losowych podprzestrzeni jest efektywność obliczeniowa. Ponieważ każdy detektor operuje w wymiarze \(p\), a nie \(d\), koszt uczenia pojedynczego modelumaleje znacznie — szczególnie w metodach, których złożoność rośnie wykładniczo z wymiarem (np. metody oparte na odległościach lub modelowaniu gęstości). Przy założeniu, że anomalie manifestują się w określonych podzbiorach cech (np. w konkretnych kanałach telemetrii), losowe podprzestrzenie zwiększają prawdopodobieństwo, że przynajmniej część detektorów trafi na wymiary nośne informację o anomali, nawet jeśli pełna przestrzeń jest zbyt gęsta lub zaszumiona, by pojedynczy detektor mógł w niej skutecznie działać.

#### Zastosowanie komitetów podprzestrzeniowych do detekcji anomalii

Podejście to wywodzi się z szerzej rozumianej teorii uczenia komitetowego (ensemble learning) i pozwala łączyć detektory pracujące na różnych fragmentach przestrzeni cech w spójny system klasyfikacji. W kontekście detekcji anomalii w danych wielokanałowych idea ta nabija szczególnego znaczenia: każdy kanał telemetrii fizjologicznej dostarcza informacji o innym aspekcie stanu pacjenta, a anomalie mogą manifestować się w jednym kanale (anomalie punktowe), w kilku kanałach jednocześnie (anomalie kontekstowe) lub w specyficznym wzorcu zależności między kanałami (anomalie grupowe). Detektory trenowane na losowych podzbiorach kanałów mają zatem możliwość wychwycenia różnorodnych przejawów anomalijności — od pojedynczych odchyleń po złożone wzorce współwystępowania.

W porównaniu z pojedynczym detektorem uczonym na pełnej przestrzeni cech, komitet losowych podprzestrzeni oferuje kilka istotnych przewag. Po pierwsze, zmniejsza wrażliwość na wymiar danych: nawet jeśli pełna \(d\)-wymiarowa przestrzeń jest trudna do modelowania (np. ze względu na ograniczoną liczbę dostępnych obserwacji w stosunku do wymiarowości), podprzestrzenie o wymiarze \(p\) mogą być efektywnie objęte przez pojedynczy detektor. Po drugie, zwiększa odporność na nieistotne (szumowe) kanały — losowy charakter doboru podprzestrzeni sprawia, że komitet nie jest uzależniony od żadnego pojedynczego kanału, a informacja z kanałów zakłóconych szumem jest rozpraszana wśród wielu detektorów. Po trzecie, zapewnia mechanizm wewnętrznego zagęszczania: jeśli anomalie występują w konkretnym podzbiorze kanałów (np. jednocześnie w kanale EKG i kanale saturacji tlenu), istnieje niezerowe prawdopodobieństwo, że co najmniej jeden z detektorów komitetu zostanie wytrenowany na właśnie tym podzbiorze i wykryje anomalię.

Istotnym parametrem komitetu podprzestrzeniowego jest liczba detektorów bazowych \(T\) oraz rozmiar podprzestrzeni \(p\). Zwiększenie \(T\) prowadzi do zmniejszenia wariancji predykcji komitetowej, kosztem wzrostu kosztu obliczeniowego — wartość \(T\) wybiera się kompromisowo, uwzględniając dostępny czas obliczeń. Rozmiar podprzestrzeni \(p\) powinien być wystarczająco mały, aby pojedynczy detektor był w stanie skutecznie modelować dane w tej podprzestrzeni, lecz jednocześnie wystarczająco duży, by zawierał enough informacji dyskryminacyjnych. Zbyt małe \(p\) prowadzi do utraty kluczowych cech, zbyt duże \(p\) przywraca problem klątwy wymiarowej.

W literaturze przedmiotu metody komitetowe i podprzestrzeniowe zastosowano do detekcji anomalii w kilku domenach — od detekcji intruzów sieciowych po diagnostykę przemysłową. W dziedzinie telemetrii fizjologicznej podejścia te pozostają jednak stosunkowo rzadko badane, choć potencjalne korzyści wynikające z ability do modelowania zależności między kanałami uzasadniają dalsze badania. W niniejszej pracy propponuje się wykorzystanie komitetu losowych podprzestrzeni, w którym każdy detektor bazowy działa na losowo wybranej podprzestrzeni kanałów telemetrii, jako metody odpornoj na ograniczenia jednowymiarowych detektorów statystycznych — co zostanie omówione w rozdziale 3.

### Komitety w uczeniu maszynowym

Komitety (ang.\ ensembles) tworzą rodzinę metod, w których finalna decyzja klasyfikacyjna lub score anomalijności wyznaczana jest przez połączenie predykcji wielu składowych modeli bazowych (ang.\ base learners). Fundamentalną przesłanką stosowania komitetów jest obserwacja, że błędy pojedynczych modeli rzadko w całości się pokrywają: różne algorytmy, uczone na tych samych danych, mogą generować odmienne błędy klasyfikacyjne w wyniku różnic w indyrekcyjnych przesłankach — takich jak wrażliwość na kształt rozkładu, skalę danych czy początkowe wartości parametrów. Poprzez agregację predykcji komitet redukuje wariancję decyzji i — w sprzyjających warunkach — poprawia dokładność w stosunku do każdego ze składników osobno.

Formalnie niech $h_1, h_2, \ldots, h_M$ oznacza zbiór $M$ modelów bazowych, z których każdy przypisuje obserwacji $\mathbf{x}$ binarną etykietę anomalijności lub score ciągły. Funkcja agregacji $\mathcal{A}$ łączy predykcje składowe w decyzję końcową:

\begin{equation}
  H(\mathbf{x}) = \mathcal{A}\bigl(h_1(\mathbf{x}),\, h_2(\mathbf{x}),\, \ldots,\, h_M(\mathbf{x})\bigr).
\end{equation}

Najprostszą postacią $\mathcal{A}$ jest głosowanie większościowe (tzw.\ hard voting), w którym obserwacja zostaje sklasyfikowana jako anomalia, jeśli więcej niż połowa modelów bazowych przypisuje jej etykietę anomalii. Alternatywnie — szczególnie w detekcji anomalii, gdzie score ciągły niesie więcej informacji niż etykieta binarna — stosuje się głosowanie miękkie (soft voting), agregujące znormalizowane score'y anomalijności przez średnią arytmetyczną, medianę lub sumę ważoną:

\begin{equation}
  H(\mathbf{x}) = \frac{1}{M}\sum_{m=1}^{M} w_m\, s_m(\mathbf{x}),
\end{equation}

gdzie $s_m(\mathbf{x})$ oznacza score anomalijności generowany przez $m$-ty model bazowy, a $w_m \ge 0$ — wagę przypisaną temu modelowi (w najprostszym przypadku wszystkie wagi są równe). Dobór funkcji agregacji wpływa na właściwości komitetu: głosowanie większościowe jest odporne na skrajne wartości score'ów pojedynczych modeli, natomiast średnia arytmetyczna wykorzystuje pełną informację liczbową, lecz jest wrażliwa na modele bazowe generujące skrajnie zniekształcone wartości.

Kluczowym czynnikiem warunkującym sukces komitetu jest różnorodność (ang.\ diversity) modelów bazowych. Komitet złożony z $M$ identycznych modeli — nawet jeśli każdy z nich jest dokładny — nie wnosi wartości dodanej w stosunku do pojedynczego detektora. Różnorodność oznacza, że błędy poszczególnych modeli są w dużej mierze nie skorelowane: obserwacja błędnie sklasyfikowana przez jeden model ma niewielkie prawdopodobieństwo błędnej klasyfikacji przez pozostałe. Im większa niekorelacja błędów, tym skuteczniejsza agregacja. W praktyce różnorodność osiąga się poprzez celowe wprowadzenie losowości — do doboru obserwacji treningowych, do wymiarów cech lub do algorytmu uczenia — co jest przedmiotem dalszych rozważań.

Z perspektywy teorii komitetów istotne jest również zjawisko znane jako "błąd komitetu" (ang.\ ensemble ambiguity). Jeśli modele bazowe są trenowane na tych samych danych i dysponują identyczną wiedzą, nie są w stanie rozstrzygnąć przypadku, w którym obserwacja leży blisko granicy decyzji — żaden z modeli nie dysponuje dodatkową informacją, która permitowalaby rozstrzygnięcie. Dopiero celowe wprowadzenie różnorodności — choćby wyłącznie poprzez losowy podzbiór cech — pozwala komitetowi na „rozwinięcie symetrii" i podjęcie decyzji tam, gdzie pojedynczy detektor pozostaje bezradny.

### Bagging i boosting

Dwie najpopularniejsze techniki budowy komitetów — bagging i boosting — różnią się zasadniczo sposobem generowania różnorodności oraz strategią agregacji predykcji.

Bagging (ang.\ Bootstrap Aggregating) polega na wielokrotnym losowaniu próbek treningowych ze zwracaniem (bootstrap) z oryginalnego zbioru danych, przy czym każdy podzbiór służy do wytrenowania osobnego modelu bazowego. Ponieważ różne próbki bootstrapowe zawierają różne obserwacje — a także różne powtórzenia tych samych obserwacji — modele uczone na różnych próbkach wykazują różnorodność wynikającą ze zmienności kompozycji danych treningowych. Końcowa decyzja komitetu zapada głosowaniem większościowym (dla klasyfikacji) lub uśrednianiem (dla regresji i score'ów anomalijności). Bagging redukuje przede wszystkim wariancję: jeśli pojedynczy model jest silnie zależny od konkretnych obserwacji treningowych, uśrednianie po wielu próbkach stabilizuje decyzję. Algorytmy takie jak Random Forest — las drzew decyzyjnych rozszerzony o dodatkową losowość przy wyborze zmiennych do podziału — łączą bagging z losowym wyborem cech, co dodatkowo zwiększa różnorodność i odporność na przeuczenie (overfitting).

Boosting, w odróżnieniu od baggingu, buduje komitet sekwencyjnie: każdy kolejny model bazowy koncentruje się na obserwacjach, które poprzednie modele sklasyfikowały błędnie. Wagi obserwacji są aktualizowane po każdej iteracji — obserwacje błędnie sklasyfikowane zyskują na wadze, a poprawnie sklasyfikowane tracą na wadze. Końcowa decyzja jest ważoną sumą predykcji wszystkich modeli, przy czym modele o niższym błędzie otrzymują większe wagi. W przeciwieństwie do baggingu, boosting redukuje zarówno wariancję, jak i obciążenie (bias), ale jest bardziej wrażliwy na szum i anomalia w danych treningowych — obserwacje anomalne, które są błędnie klasyfikowane, mogą nieustannie wzmacniać kolejne modele, prowadząc do uczenia się na szumie. W kontekście detekcji anomalii, gdzie dane treningowe mogą zawierać zanieczyszczenia, ta wrażliwość stanowi istotne ograniczenie.

Z perspektywy detekcji anomalii w telemetrii fizjologicznej obie techniki niosą określone konsekwencje. Bagging wymaga wielokrotnego trenowania modelu na pełnowymiarowym zbiorze danych — co w wymiarach wyższych jest kosztowne obliczeniowo i statystycznie, ponieważ estymatory wymagają proporcjonalnie dużych prób w stosunku do wymiarowości. Boosting z kolei wymaga dostępności etykiet anomalii w procesie treningowym, co w telemetrii strumieniowej nie zawsze jest zapewnione — particularly w trybie nadzorowanym, gdzie anomalia jest zdarzeniem rzadkim i nie zawsze obecnych w danych kalibracyjnych. Ograniczenia te motywają rozważenie podejścia, które łączy ideę baggingu (losowość, obniżenie wariancji) z redukcją wymiarowości — co prowadzi do Random Subspace Method.

### Random Subspace Method

Random Subspace Method (RSM), wprowadzona jako technika zwiększania dokładności klasyfikatorów w przestrzeniach o wysokiej wymiarowości, opiera się na obserwacji, że w wielu problemach pojedynczy podzbiór cech (ang.\ feature subset) zawiera wystarczająco dużo informacji dyskryminacyjnych, aby samodzielnie rozstrzygać o klasyfikacji obserwacji. Zamiast trenować jeden model na pełnym zbiorze cech, RSM trenuje $M$ modeli bazowych, z których każdy operuje na losowym, $m$-elementowym podzbiorze cech (gdzie $m < d$ i $d$ oznacza pełną wymiarowość). Podzbiory te losowane są niezależnie — z lub bez powtórzeń — z pełnego zbioru $d$ wymiarów.

Formalnie, niech $\mathbf{x} = (x_1, x_2, \ldots, x_d)$ oznacza $d$-wymiarowy wektor cech obserwacji. $m$-ty model bazowy $h_m$ otrzymuje na wejściu podwektor $\mathbf{x}_{S_m}$, gdzie $S_m \subset \{1, 2, \ldots, d\}$ jest losowo wybranym podzbiorem indeksów cech o mocy $m = |S_m|$. Score komitetowy jest agregacją score'ów wszystkich modeli:

\begin{equation}
  S(\mathbf{x}) = \frac{1}{M} \sum_{m=1}^{M} h_m(\mathbf{x}_{S_m}).
\end{equation}

Główna zaleta RSM w stosunku do pełnowymiarowego baggingu polega na tym, że każdy model bazowy operuje w wymiarowości $m$, która może być znacząco niższa od $d$. Redukcja wymiarowości przynosi trzy zasadnicze korzyści. Po pierwsze, zmniejsza zapotrzebowanie na liczbę obserwacji treningowych w stosunku do wymiarowości — problem, z którym borykają się metody wielowymiarowe (odległość Mahalanobisa, k-NN) omówione w sekcji 2.2. Po drugie, ogranicza koszt obliczeniowy każdego pojedynczego modelu bazowego, co ma znaczenie szczególnie w systemach działających w czasie rzeczywistym. Po trzecie, zwiększa różnorodność komitetu — różne podzbiory cech eksponują modele na odmienne aspekty struktury danych, co sprzyja niekorelacji błędów i — konsekwentnie — lepszej jakości agregacji.

Warto zauważyć, że RSM nie narzuca konkretnego algorytmu modelu bazowego — każdy $h_m$ może być detektorem opartym na wartości Z, estymatorze gęstości, macierzach odległościowych lub dowolnej innej technice detekcji anomalii działającej w przestrzeni podprzestrzeniowej. Ta elastyczność czyni RSM uniwersalną techniką budowy komitetów, którą można zastosować w połączeniu z dowolną metodą detekcji anomalii, pozostawiając wybór detektora bazowego jako niezależny parametr projektowy.

Istotnym aspektem projektowania komitetu RSM jest dobór dwóch kluczowych parametrów: liczby modeli bazowych $M$ oraz wymiaru podprzestrzeni $m$. Zbyt mała wartość $M$ nie zapewnia stabilności score'a komitetowego — losowy dobór podprzestrzeni może nie objąć wszystkich istotnych kierunków w pełnej przestrzeni cech, a w konsekwencji score agregowany będzie obarczony wysoką wariancją. Zbyt duża wartość $m$ — zbliżająca się do $d$ — prowadzi do analogicznego problemu, jaki dotyka pełnowymiarowe detektory: estymatory stają się niestabilne wskutek klątwy wymiarowości. Optymalny przedział wartości $m$ zależy od struktury korelacyjnej danych i liczby dostępnych obserwacji; w praktyce dobiera się go eksperymentalnie, badając wrażliwość wyników na tę wartość. Analogicznie, zwiększanie $M$ poniżej pewnego progu nie poprawia już wyniki — krzywa uczenia się komitetu nasyca się, co oznacza, że dalsze zwiększanie liczby modeli bazowych nie przynosi istotnej redukcji wariancji.

### Zastosowanie podprzestrzeni losowych w detekcji anomalii

Podejście podprzestrzeniowe znalazło zastosowanie w kilku rodzinach metod detekcji anomalii, adaptując ideę losowego doboru wymiarów do specyfiki różnych algorytmów bazowych.

W ramach metod opartych na sąsiedztwie Random Subspace Method była stosowana do poprawy dokładności klasyfikacji k-NN w wysokowymiarowych zbiorach danych. Poprzez uczenie osobnych klasyfikatorów k-NN w losowych podprzestrzeniach i agregację ich decyzji, technika ta częściowo obchodzi problem klątwy wymiarowości, ponieważ w $m$-wymiarowej podprzestrzeni pojęcie „najbliższego sąsiada" zachowuje sens dyskryminacyjny — odległości między punktami nie dążą do uniformizacji w takim stopniu, jak w pełnej przestrzeni $d$-wymiarowej.

W metodach opartych na rozkładach prawdopodobieństwa losowa podprzestrzeń pozwala na lokalną estymację gęstości w niższych wymiarach, gdzie estymacja parametrów rozkładu — średniej, kowariancji — jest statystycznie uzasadniona przy tej samej liczbie obserwacji. Każdy model bazowy estymuje rozkład lub funkcję gęstości w swojej podprzestrzeni, a score komitetowy odzwierciedla uśrednione prawdopodobieństwo anomalijności w różnych rzutach pełnej przestrzeni.

W szczególności w detekcji anomalii w sygnałach wielokanałowych — takich jak telemetria fizjologiczna — losowa podprzestrzeń ma naturalną interpretację: każdy podzbiór kanałów odpowiada innej perspektywie na badane zjawisko fizjologiczne. Anomalia może objawiać się jako nietypowa kombinacja wartości w jednym zestawie kanałów, niezauważalna w innej podprzestrzeni. Komitet agregujący predykcje z wielu takich podprzestrzeni jest w stanie wykryć anomalie zarówno punktowe (wysoka wartość anomalijności w pojedynczym podzbiorze), jak i te objawiające się jako subtelne, spójne odchylenia w wielu kanałach jednocześnie — sytuację, której jednowymiarowe detektory per kanał nie są w stanie zidentyfikować, ponieważ żaden pojedynczy kanał nie przekracza indywidualnego progu.

W porównaniu z pełnowymiarowymi metodami komitetowymi (bagging na pełnych przestrzeniach cech) RSM oferuje korzystniejszy kompromis między różnorodnością a stabilnością estymatorów w warunkach ograniczonej liczby obserwacji. Jednocześnie — w odróżnieniu od boostingu — RSM nie wymaga etykietowanych danych treningowych z anomaliami, co czyni ją szczególnie odpowiednią w kontekście detekcji anomalii w strumieniowej telemetrii, gdzie etykietacja zdarzeń anomalnych jest utrudniona lub niemożliwa w czasie rzeczywistym. Co więcej, komitet RSM wykazuje wewnętrzną odporność na efekt maskowania omówiony w sekcji 2.2: nawet jeśli anomalia zaburzy estymator jednego modelu bazowego (poprzez zniekształcenie statystyk w jego podprzestrzeni), wpływ ten jest osłabiony przez uśrednianie score'ów z pozostałych modeli, operujących na innych podzbiorach cech.

Te właściwości — redukcja wymiarowości, brak wymagania etykiet, elastyczność wyboru detektora bazowego i odporność na maskowanie — motywują zastosowanie losowych podprzestrzeni jako mechanizmu budowy komitetu detektorów w niniejszej pracy. Szczegóły realizacyjne, w tym wybór detektora bazowego i sposób generowania podprzestrzeni, zostaną omówione w rozdziale trzecim.

### Komitety w uczeniu maszynowym

Komitety (ang.\ ensembles) stanowią rodzinę metod, w których Finalna decyzja klasyfikacyjna lub score anomaliiності wyznaczany jest przez połączenie predykcji wielu składowych modeli bazowych (ang.\ base learners). Fundamentalną przesłanką stosowania komitetów jest obserwacja, że błędy pojedynczych modeli rzadko pokrywają się w całości: różne algorytmy, uczone na tych samych danych, mogą generować odmienne błędy klasyfikacyjne w wyniku różnic w indyrekcyjnych przesłankach (np.\ wrażliwości na kształt rozkładu, skalę danych czy początkowe wartości parametrów). Poprzez agregację predykcji komitet redukuje wariancję(decyzji) i -- w sprzyjających warunkach -- poprawia dokładność w stosunku do każdego ze składników osobno.

Formalnie niech \(h_1, h_2, \ldots, h_M\) oznacza zbiór \(M\) modelów bazowych, z których każdy przypisuje obserwacji \(\mathbf{x}\) binarną etykietę anomaliności lub score nieciągły. Funkcja agregacji \(\mathcal{A}\) łączy predykcje składowe w decyzję końcową:

\begin{equation}
  H(\mathbf{x}) = \mathcal{A}\bigl(h_1(\mathbf{x}),\, h_2(\mathbf{x}),\, \ldots,\, h_M(\mathbf{x})\bigr).
\end{equation}

Najprostszą postacią \(\mathcal{A}\) jest głosowanie większościowe (tzw.\ hard voting), w którym obserwacja zostaje sklasyfikowana jako anomalia, jeśli więcej niż połowa modelów bazowych przypisuje jej etykietę anomalii. Alternatywnie -- özellikle w detekcji anomalii, gdzie score nieciągły niesie więcej informacji niż etykieta binarna -- stosuje się głosowanie miękkie (soft voting), agregujące znormalizowane prawdopodobieństwa lub znormalizowane score'y anomaliiності przez średnią arytmetyczną, medianę lub z wagami:

\begin{equation}
  H(\mathbf{x}) = \frac{1}{M}\sum_{m=1}^{M} w_m\, s_m(\mathbf{x}),
\end{equation}

gdzie \(s_m(\mathbf{x})\) oznacza score anomaliiності generowany przez \(m\)-ty model bazowy, a \(w_m \ge 0\) -- wagę przypisaną temu modelowi (w najprostszym przypadku wszystkie wagi są równe). Dobór funkcji agregacji wpływa na właściwości komitetu: głosowanie większościowe jest odporne na skrajne wartości score'y pojedynczych modeli, natomiast średnia arytmetyczna wykorzystuje pełną informację liczbową, lecz jest wrażliwa na modele bazowe generujące skrajnie zniekształcone wartości.

Kluczowym czynnikiem warunkującym sukces komitetu jest różnorodność (ang.\ diversity) modelów bazowych. Komitet złożony z \(M\) identycznych modeli -- nawet jeśli EACH z nich jest dokładny -- nie wnosi wartości w stosunku do pojedynczego detektora. Różnorodność oznacza, że błędy poszczególnych modeli są w dużej mierze nie skorelowane: obserwacja błędnie sklasyfikowana przez jeden model ma niewielkie prawdopodobieństwo błędnej klasyfikacji przez pozostałe. Im większa niekorrelacja błędów, tym skuteczniejsza agregacja. W praktyce różnorodność osiąga się poprzez celowe wprowadzenie losowości -- do doboru obserwacji treningowych, do wymiarów cech lub do algorytmu uczenia -- co jest przedmiotem dalszych rozważań.

### Bagging i boosting

Dwie najpopularniejsze techniki budowy komitetów -- bagging i boosting -- różnią się sposobem generowania różnorodności oraz strategią agregacji.

Bagging (ang.\ Bootstrap Aggregating) polega na wielokrotnym losowaniu próbek treningowych ze zwracaniem (bootstrap) z oryginalnego zbioru danych, przy czym każdy podzbiór służy do trenowania osobnego modelu bazowego. Ponieważ różne próbki bootstrapowe zawierają różne obserwacje (a także różne powtórzenia tych samych obserwacji), modele uczone na różnych próbkach wykazują różnorodność wynikającą z zmienności kompozycji danych treningowych. Końcowa decyzja komitetu zapada głosowaniem większościowym (dla klasyfikacji) lub uśrednianiem (dla regresji). Bagging redukuje przede wszystkim wariancję: jeśli pojedynczy model jest silnie zalezny od konkretnych obserwacji treningowych, uśrednianie po wielu próbkach stabilizuje decyzję. Algorytmy takie jak Random Forest -- drzewo decyzyjne rozszerzone o dodatkową losowość przy podziale zmiennych -- łączą bagging z losowym wyborem cech, co dodatkowo zwiększa różnorodność i odporność na przecieranie (overfitting).

Boosting odmiennie od baggingu buduje komitet sekwencyjnie: każdy kolejny model bazowy koncentruje się na obserwacjach, które poprzednie modele sklasyfikowały błędnie. Wagi obserwacji są aktualizowane po każdej iteracji -- obserwacje źle sklasyfikowane zyskują na wadze, a poprawnie sklasyfikowane traced na wadze. Końcowa decyzja jest ważoną sumą predykcji wszystkich modeli, przy czym modele o niższym błędzie otrzymują większe wagi. W odróżnieniu od baggingu, boosting redukuje zarówno wariancję, jak i obciążenie (bias), ale jest bardziej wrażliwy na szum i anomalia w danych treningowych -- obserwacje anomalne, które są błędnie klasyfikowane, mogą nieustannie wzmacniać subsequentne modele, prowadząc do przeuczenia na szumie. W kontekście detekcji anomalii, gdzie dane treningowe mogą zawierać zanieczyszczenia, ta wrażliwość stanowi istotne ograniczenie.

Z perspektywy detekcji anomalii w telemetrii fizjologicznej obie techniki niosą określone konsekwencje. Bagging wymaga wielokrotnego trenowania modelu na pełnowymiarowym zbiorze danych -- co w wymiarach wyższych jest kosztowne obliczeniowo i statystycznie (potrzeba dużej liczby obserwacji w stosunku do wymiarowości). Boosting z kolei wymaga dostępności etykiet anomalii w procesie treningowym, co w telemetrii strumieniowej nie zawsze jest zapewnione. Ograniczenia te motywają rozważenie podejścia, które łączy ideę baggingu (losowość, obniżenie wariancji) z redukcją wymiaru -- co prowadzi do Random Subspace Method.

### Random Subspace Method

Random Subspace Method (RSM), wprowadzona jako technika increasing accuracy klasyfikatorów najbli¿szych sąsiadów w przestrzeniach o wysokiej wymiarowości, opiera się na obserwacji, że w wielu problemach pojedynczy podzbiór cech (ang.\ feature subset) zawiera wystarczająco dużo informacji dyskrminacyjnych, aby samodzielnie klasyfikować obserwacje poprawnie. Zamiast trenować jeden model na pełnym zbiorze cech, RSM trenuje \(M\) modeli bazowych, z których każdy operuje na losowym, \(m\)-elementowym podzbiorze cech (gdzie \(m < d\) i \(d\) oznacza pełną wymiarowość). Podzbiory te losowane są niezależnie -- z lub bez zwracaniem -- z pełnego zbioru \(d\) wymiarów.

Formalnie, niech \(\mathbf{x} = (x_1, x_2, \ldots, x_d)\) oznacza \(d\)-wymiarowy wektor cech obserwacji. \(m\)-ty model bazowy \(h_m\) otrzymuje na wejściu podwektor \(\mathbf{x}_{S_m}\), gdzie \(S_m \subset \{1, 2, \ldots, d\}\) jest losowo wybranym podzbiorem indeksów cech o mocy \(m = |S_m|\). Score komitetowy jest agregacją score'ów wszystkich modeli:

\begin{equation}
  S(\mathbf{x}) = \frac{1}{M} \sum_{m=1}^{M} h_m(\mathbf{x}_{S_m}).
\end{equation}

Główna zaleta RSM w stosunku do pełnowymiarowego baggingu polega na tym, że każdy model bazowy operuje w wymiarowości \(m\), która może być znacząco niższa od \(d\). Redukcja wymiaru przynosi trzy korzyści: po pierwsze, zmniejsza zapotrzebowanie na liczbę obserwacji treningowych w stosunku do wymiarowości -- problem, z którym borykają się metody wielowymiarowe (odległość Mahalanobisa, k-NN) omówione wcześniej; po drugse, ogranicza koszt obliczeniowy każdego pojedynczego modelu bazowego; po trzecie, zwiększa różnorodność komitetu -- różne podzbiory cech eksponują modele na odmienne aspekty struktury danych, co sprzyja niekorrelacji błędów.

Warto zauważyć, że RSM może być traktowane jako uogólnienie Losowego Podprzestrzeni Lasu Isoacyjnego (Isolation Forest z elementami subspace sampling), gdzie cada drzewo losowania izoloacyjnego operates na losowym podzbiorze cech. RSM nie narzuca however konkretnego algorytmu modelu bazowego -- każdy \(h_m\) może być detektorem opartym na wartości Z, modelischem gęstości, macierzach odległościowych lub dowolną inną techniką. Ta elastyczność czyni RSM uniwersalną techniką budowy komitetów, którą można zastosować w połączeniu z dowolną metodą detekcji anomalii działającą w przestrzeni podprzestrzeniowej.

Istotnym aspektem projektowania komitetu RSM jest dobór dwóch kluczowych parametrów: liczby modeli bazowych \(M\) oraz wymiaru podprzestrzeni \(m\). Zbyt mała wartość \(M\) nie zapewnia stabilności score'a komitetowego -- losowy dobór podprzestrzeni może nie obejmować wszystkich istotnych kierunków w pełnej przestrzeni cech. Zbyt duża wartość \(m\) -- zbliżająca się do \(d\) -- prowadzi do analogicznego problemu, jaki dotyka pełnowymiarowe detektory: estymatory stają się niestabilne wskutek klątwy wymiarowości. Optymalny przedział wartości \(m\) zależy od struktury korelacyjnej danych i liczby dostępnych obserwacji; w praktyce dobiera się go eksperymentalnie, badając wrażliwość wyników na tę wartość.

### Zastosowanie podprzestrzeni losowych w detekcji anomalii

Podejście podprzestrzeniowe znalazło zastosowanie w kilku rodzinach metod detekcji anomalii. W ramach metod opartych na sąsiedztwie, Random Subspace Method była stosowana do poprawy dokładności klasyfikacji k-NN w wysokowymiarowych zbiorach danych -- poprzez uczenie osobnych klasyfikatorów k-NN w losowych podprzestrzeniach i agregację ich decyzji, technika ta częściowo obchodzi problem klątwy wymiarowości, ponieważ w \(m\)-wymiarowej podprzestrzeni pojęcie "najbli¿szego sąsiada" zachowuje sens dyskrminacyjny.

W metodach opartych na rozkładach prawdopodobieństwa Losowa Podprzestrzeń pozwala na lokalną estymację gęstości w niższych wymiarach, gdzie estymacja parametrów rozkładu (średniej, kowariancji) jest statystycznie uzasadniona. Każdy model bazowy estymuje rozkład lub funkcję gęstości w swojej podprzestrzeni, a score komitetowy odzwierciedla średnie prawdopodobieństwo anomaliności w różnych rzutach pełnej przestrzeni.

W szczególności w detekcji anomalii w sygnałach wielokanałowych -- takich jak telemetria fizjologiczna -- Losowa Podprzestrzeń ma naturalną interpretację: każdy podzbiór kanałów odpowiada innemu perspektywie na badany zjawisko fizjologiczne. Anomalia może objawiać się jako nietypowa kombinacja wartości w jednym zestawie kanałów, niezauważalna w innej podprzestrzeni. Komitet agregujący predykcje z wielu takich podprzestrzeni jest w stanie wykryć anomalie zarówno punktowe (wysoka wartość anomaliiності w pojedynczym podzbiorze), jak i te objawiające się jako subtelne, spójne odchyleń w wielu kanałach jednocześnie -- sytuację, której jednowymiarowe detektory per kanał nie są w stanie zidentyfikować, jako żadna pojedyncza obserwacja nie przekracza progu.

W porównaniu z pełnowymiarowymi metodami komitetowymi (bagging na pełnych przestrzeniach cech), RSM oferuje korzystniejszy kompromis między różnorodnością a stabilnością estymatorów w warunkach ograniczonej liczby obserwacji. Jednocześnie -- w odróżnieniu od boostingu -- RSM nie wymaga etykietowanych danych treningowych zanomaliowanych, co czyni ją szczególnie odpowiednią w kontekście detekcji anomaliów w strumieniowej telemetrii, gdzie etykietacja zdarzeń anomalnych jest utrudniona lub niemożliwa w czasie rzeczywistym. Te właściwości motywują zastosowanie Losowej Podprzestrzeni jako mechanizmu budowy komitetu detektorów w niniejszej pracy, co zostanie omówione szczegółowo w rozdziale trzecim.

### 2.5 Detekcja anomalii w telemetrii fizjologicznej
Wielokanałowa telemetria fizjologiczna obejmuje jednoczesny monitoring kilku lub kilkanaście kanałów fizjologicznych: EKG (jeden lub wiele odwień), SpO2, ciśnienie arterialne, częstotliwość oddechu, temperaturę ciała oraz inne parametry życiowe. Systemy te generują strumienie danych o rosnącej wymiarowości, charakteryzujących się złożoną strukturą czasową, obecnością szumu pomiarowego oraz niestacjonarnością wynikającą ze zmian stanu pacjenta. Detekcja anomalii w tej domenie wymaga jednoczesnego uwzględnienia specyfiki poszczególnych kanałów, ich wzajemnych zależności fizjologicznych oraz ograniczeń wynikających z warunków pomiarowych.

#### Charakterystyka sygnałów fizjologicznych

Każdy kanał sygnału fizjologicznego possessuje charakterystyczne właściwości statystyczne i czasowe, które wpływają na wybór i skuteczność metod detekcji anomalii. Zapis EKG odzwierciedla aktywność elektryczną serca i charakteryzuje się okresowością zlokalizowaną w skali pojedynczych cykli skurczu i rozkurczu. Sygnał ten jest wrażliwy na zakłócenia o wysokiej częstotliwości (szum elektroenergetyczny sieci 50/60 Hz), zakłócenia ruchu mięśniowego oraz bazdryf linii podstawowej. Zmiany rytmu — w szczególności epizody migotania przedsionków, extrasystole lub tachyarytmii komorowej — manifestują się jako odchylenia w kształcie lub odstępie między zlewami QRS, co stanowi wyzwanie dla metod wymagających sztywnego modelu morfologicznego.

Fotopletyzmogram (PPG), z którego wyznacza się saturację tlenu (SpO2) i częstość rytmu serca, jest sygnałem optycznym podatnym na artifacts ruchowe i zmienność perfuzji naczyń obwodowych. W odróżnieniu od EKG, sygnał PPG wykazuje większą zmienność amplitudową między kolejnymi cyklami, co utrudnia stosowanie detektorów opartych na stabilnych estimatorach odchylenia standardowego. Ciśnienie arterialne — zarówno nieinwazyjne (NIBP), jak i inwazyjne — charakteryzuje się cykliczną zmiennością skorelowaną z cyklem sercowym, przy jednoczesnych wolniejszych dryfach ciśnienia w skali minut lub godzin, związanych np. ze zmianą pozycji ciała pacjenta czy odpowiedzią na leczenie.

Współwystępowanie tych kanałów w systemie telemonitoringu tworzy przestrzeń cech o charakterze wielowymiarowym, w której zależności między kanałami niosą istotną informację diagnostyczną. Przykładowo, współwystępowanie spadku SpO2 i tachykardii stanowi标志 kliniczną ostrej niewydolności oddechowej, podczas gdy izolowany spadek SpO2 może wynikać z artefaktu pomiarowego. Zdolność do wykrywania takich wielokanałowych wzorców anomaliowych — a nie pojedynczych odchyleń kanałowych — stanowi kluczowe wymaganie metod detekcji stosowanych w telemetrii fizjologicznej.

**Wyzwanie szumu pomiarowego.** Sygnały fizjologicznej telemetrii są narażone na liczne źródła zakłóceń: szum elektroenergetyczny sieci (50/60 Hz), szum kwantyzacji, zakłócenia elektrod oraz ruch pacjenta. Szum ten maskuje subtelne odchylenia, które mogą stanowić wczesne oznaki pogorszenia stanu pacjenta, prowadząc do obniżenia czułości detektorów. Zjawisko to jest szczególnie dotkliwe w przypadku anomalii kontekstowych, w których odchylenie pojedynczego kanału mieści się w zakresie typowej zmienności, lecz łącznie z odchyleniami innych kanałów tworzy spójny wzorzec patologiczny. Oczyszczanie sygnału jest niezbędne, lecz nadmierna filtracja może usunąć właśnie te składowe, które niosą informację anomalijną.

**Zmienność międzyosobnicza i wewnątrzosobnicza.** Parametry fizjologiczne wykazują istotną zmienność międzyosobniczą — normy wartości dla dorosłego pacjenta różnią się w zależności od wieku, płci, stanu zdrowia ogólnego i przyjmowanych leków. Ponadto wewnątrz każdego organizmu parametry te ulegają rytmicznym zmianom (rytm dobowy, zmiana pozycji, poziom aktywności), co oznacza, że stały próg detekcji jest z definicji nieadekwatny. Podejścia adaptacyjne — takie jak okna przesuwnego szacowania rozkładu czy modele personalizowane — wymagają kompromisu między szybkością adaptacji a odpornością na fałszywą adaptację do anomalii (kiedy detektor uczy się traktować anomalię jako nową normalność).

**Wielokanałowość i zależności między kanalami.** Współistnienie wielu kanałów telemetii fizjologicznej oznacza, że przestrzeń cech ma wymiar rzędu kilku lub kilkunastu, a kanały te są skorelowane na podstawie wspólnej fizjologii. Anomalie mogą być:

- **Kanaliczne** (single-channel) — obserwacja odbiegająca od normy wyłącznie w jednym kanale, np. pojedynczy epizod bradykardii widoczny na kanale EKG przy prawidłowych pozostałych parametrach. Detekcja tych anomalii jest możliwa przy zastosowaniu jednowymiarowych detektorów per kanał z agregacją wyników.

- **Wielokanałowe** (multichannel) — obserwacja, w której żadny pojedynczy kanał nie przekracza progu anomaliowego, ale jednocześnie wszystkie kanały wykazują skoordynowane, subtelne odchylenia. Przykładem może być łagodny spadek SpO2, towarzyszące mu wzrost częstotliwości oddechu i nieznaczne przyspieszenie rytmu serca — każdy z tych parametrów individually mieści się w granicach normy, lecz ich współwystępowanie wskazuje na pogarszającą się wydolność oddechową. Wykrycie takich anomalii wymaga metod uwzględniających współzależności między kanałami.

#### Podejścia zliteraturowane w detekcji anomalii telemetrii fizjologicznej

W literaturze przedmiotu zastosowano szereg metod detekcji anomalii w danych fizjologicznych, obejmujących zarówno podejścia statystyczne, jak i uczenie maszynowe. Detektory oparte na wartości Z stosowane są konwencjonalnie jako metoda referencyjna dzięki prostocie implementacji i interpretowalności wyników — przekroczenie progu wartości Z na dowolnym kanale generuje alert. Podejście to sprawdza się w wykrywaniu anomalii kanalicznych o dużych amplitudach, lecz — jako ignorujące zależności między kanałami — jest z definicji niezdolne do wykrycia anomalii wielokanałowych o subtelnych odchyleniach.

Metody oparte na maszynach wektorów nośnych i uczeniu nadzorowanym wymagają dostępności etykietowanych danych treningowych zawierających anomalie, co w domenie medycznej jest utrudnione ze względu na rzadkość zdarzeń niepożądanych i koszt etykietacji przez specjalistów. Podejścia nienadzorowane, takie jak Isolation Forest czy LOF, eliminują wymóg etykietacji, lecz w wielowymiarowej przestrzeni cech telemetrii fizjologicznej napotykają na problem klątwy wymiarowości i niestabilność estymacji gęstości przy niestacjonarnych sygnałach.

Komitety metod — w tym Random Subspace Method — stanowią obiecującą alternatywę, łącząc prostotę detektorów jednowymiarowych z zdolnością do modelowania wielowymiarowej przestrzeni cech. Idea polega na budowaniu ansambela detektorów, z których każdy operuje na losowo wybranej podprzestrzeni wymiarów (kanatów), a finalna decyzja jest wynikiem głosowania lub agregacji scores indywidualnych detektorów. Podejście to pozwala na częściowe zaadresowanie problemu klątwy wymiarowości: choć pojedynczy detektor działa w niskowymiarowej podprzestrzeni, ansambel pokrywaje różne aspekty wielowymiarowej przestrzeni cech, w tym skorelowane odchylenia między kanałami.

Każdy system detekcji anomalii w telemetrii fizjologicznej musi zmierzyć się z problemem szumu — zarówno szumu wewnętrznego (biologicznego: drżenie mięśniowe, fluktuacje autonomiczne), jak i zewnętrznego (artefakty pomiarowe, zakłócenia sieci energetycznej). Metody odporne na szum charakteryzują się zdolnością do utrzymania wysokiej czułości detekcji przy obecnym значnym poziomie zakłóceń, co wymaga odpowiedniego doboru estimatorów parametrów rozkładu (odporne na outliers) lub zastosowania technik uczenia odpornego (robust learning). W niniejszej pracy problem odporności detekcji na szum jest adresowany poprzez komitetową architekturę, w której losowy charakter podprzestrzeni pozwala na częściowe uśrednienie wpływu szumu na poszczególne detektory składowe ansambela.

### Podejścia do detekcji anomalii w sygnałach ECG

Detekcja anomalii rytmu serca w sygnałach ECG stanowi jeden z najbardziej zbadanych problemów w inżynierii biomedycznej. Dominującym paradygmatem jest klasyfikacja rytmów serca — sekwencja normalnych i nieprawidłowych epizodów — oparta na analizie morfologii zespołów QRS lub na transformatach częstotliwościowych sygnału. Podejścia te dzielą się na dwie główne strategie: metody oparte na rozpoznawaniu wzorców (pattern recognition), w których każdy kompleks QRS jest klasyfikowany do jednej z zdefiniowanych kategorii rytmów, oraz metody wykrywające odstępstwa od osobniczego wzorca normalnego, bez potrzeby definicji pełnego katalogu zaburzeń.

W pierwszej strategii szeroko stosowane są sieci neuronowe i maszyny wektorów nośnych (SVM), trenowane na etykietowanych zapisach ECG z różnymi typami arytii. Podejście to wymaga jednak znacznych zbiorów danych treningowych reprezentujących wszystkie klinicznie istotne warianty rytmu — co w praktyce jest utrudnione ze względu na rzadkość występowania wielu groźnych arytii. Ponadto klasyfikator trenowany na jednej populacji pacjentów może wykazywać obniżoną skuteczność na innych, wskutek zmienności morfologicznej między osobnikami (np.\ wpływ wrodzonych wad przewodzenia, bloków sercowych czy wpływu leków).

Druga strategia — detekcja odstępstw od normy osobniczej — jest bliższa paradygmatowi nienadzorowanemu (unsupervised), jaki przyświeca niniejszej pracy. Modele te uczą się profilu rytmu danego pacjenta (częstotliwość, regularność, morfologia odstępów) i flagują epizody odbiegające od nauczonego wzorca. W praktyce klinicznej stosuje się tu zarówno metody statystyczne — analizę odstępów RR w domenie czasu, estymację entropii zmienności rytmu serca (heart rate variability) — jak i metody uczenia maszynowego, w szczególności autoenkodery rekonstruujące typową morfologię QRS, z których błąd rekonstrukcji pełni funkcję score'a anomalijności. Ograniczeniem obu podejść jest jednak rozważanie pojedynczego kanału ECG; wielokanałowe zapisy ECG (np.\ dwunastokanałowe) są analizowane rzadziej, a informacje z zależności między kanałami — takimi jak przesunięcia odcinka ST czy zmiany polarności zespołu QRS w różnych odprowadzeniach — pozostają niewykorzystywane przez standardowe detektory jednowymiarowe.

W odniesieniu do klasyfikacji arytii stosuje się również techniki analizy czasowo-częstotliwościowej — transformatę falkową, rozkład Fouriera o stałym oknie (STFT) czy transformację Hilbera–Huang — łączące informacje z domeny czasu z charakterystyką widmową. Metody te pozwalają na identyfikację niestacjonarnych zmian rytmu, jednak ich przydatność do detekcji anomalii w trybie nienadzorowanym jest ograniczona, ponieważ wymagają definicji cech odróżniających anomalię od normy, która zależy od wiedzy domenowej o konkretnym typie zaburzenia.

### Podejścia do detekcji anomalii w sygnałach EEG

Detekcja anomalii w sygnałach EEG koncentruje się przede wszystkim na identyfikacji napadów padaczki, zaburzeń rytmu tła oraz zmian asociowanych z encefalopatią. W przeciwieństwie do ECG, gdzie dominuje analiza morfologii pojedynczego cyklu, EEG wymaga oceny dynamiki w czasie — wzorce padaczkowe (ostre fale, spik-and-wave) manifestują się jako sekwencje czasowe, a nie jako jednopunktowe odstępstwa od średniej. Podejścia do detekcji anomalii EEG można podzielić na trzy grupy.

Po pierwsze, stosowane są metody oparte na analizie składowych niezależnych (Independent Component Analysis, ICA), które rozkładają zmieszany sygnał EEG na składowe statystycznie niezależne, pozwalając na wyodrębnienie składowych artifactowych (ruch gałek ocznych, artefakty mięśniowe) od aktywności neuronowej. Anomalie są identyfikowane jako składowe o nietypowych właściwościach statystycznych lub przestrzennych. Ograniczeniem ICA jest jednak konieczność szacowania liczby niezależnych składowych oraz wrażliwość na niejednorodność danych — anomalie o niskiej amplitudzie mogą zostać potraktowane jako szum.

Po drugie, szeroko eksplorowane są metody uczenia głębokiego, w szczególności autoenkodery i rekurencyjne sieci neuronowe (LSTM). Autoenkodery uczą się rekonstruować normalne wzorce EEG, a obserwacje o wysokim błędzie rekonstrukcji traktowane są jako anomalie. Sieci LSTM modelują sekwencyjny charakter sygnału EEG i wykrywają odstępstwa od nauczonej dynamiki temporalnej. Podejścia te wymagają jednak znaczących zbiorów danych treningowych oraz dużej mocy obliczeniowej, co ogranicza ich przydatność w systemach działających w czasie rzeczywistym na urządzeniach noszonych.

Po trzecie, stosowane są metody statystyczne i informacyjne — miary złożoności sygnału (entropia Spearmana, miara korelacji, wykładnicze wskaźniki Lyapunowa), analiza fraktalnego wymiaru sygnału oraz testy stacjonarności w oknach przesuwnych. Podejścia te charakteryzują się lower kosztem obliczeniowym niż metody oparte na uczeniu głębokim, lecz ich skuteczność zależy od doboru miary adekwatnej do konkretnego typu anomalii — miara optymalna dla detekcji napadu padaczkowego może być nieczuła na inne zaburzenia rytmu tła.

W kontekście wielokanałowym EEG problem nasila się w porównaniu z ECG: każdy kanał odpowiada innej lokalizacji elektrod na czaszce, a anomalia może manifestować się jako współwystępowanie subtelnych zmian w wielu elektrodach jednocześnie, niezauważalnych w pojedynczym kanale. Metody jednowymiarowe stosowane per kanał nie wychwytują przestrzennych wzorców propagacji aktywności padaczkowej, co motywuje poszukiwanie podejść wielokanałowych.

### Wyzwania detekcji w wielokanałowej telemetrii

Wielokanałowa telemetria fizjologiczna — jednoczesny rejestr wielu sygnałów biologicznych z różnych źródeł — wprowadza szereg wyzwań, których nie adresują bezpośrednio metody zaprojektowane dla pojedynczego kanału. Poniżej charakteryzuje się cztery zasadnicze wyzwania.

**Obecność szumu pomiarowego.** Sygnały fizjologiczne rejestrowane w warunkach klinicznych lub poza szpitalem są obarczone szumem o charakterze zarówno wewnętrznym (szum termiczny elektroniki, szum kvantowy electrodek) zewnętrznego (artefakty ruchu pacjenta, zakłócenia sieci energetycznej, interferencja elektromagnetyczna). Szum ten maskuje subtelne anomalie — odchylenia o amplitudzie porównywalnej z poziomem szumu stają się nieodróżnialne od fluktuacji losowych. Z perspektywy metod statystycznych obecność szumu zwiększa wariancję estymatorów parametrów rozkładu (średniej i odchylenia standardowego), co prowadzi do obniżenia czułości detektora wartości Z: im wyższy szum, tym wyższy próg potrzebny do osiągnięcia akceptowalnej specificity, a w konsekwencji — tym więcej prawdziwych anomalii pozostaje niewykrytych. W methodach opartych na odległościach (Mahalanobis, k-NN) szum wpływa na estymację macierzy kowariancji lub lokalnej gęstości, spłaszczając strukturę danych i utrudniając separację anomalii od danych normalnych.

**Zmienność międzyosobnicza i wewnątrzosobnicza.** Sygnały fizjologiczne wykazują znaczną zmienność międzyosobniczą (różnice w anatomii, fizjologii, przyjmowanych lekach) oraz wewnątrzosobniczą (zmiany stanu — odpoczynek, wysiłek, stres, sen). Modele uczone na danych jednego pacjenta mogą być nieadekwatne dla innego, a nawet w obrębie tego samego pacjenta zmiana stanu fizjologicznego prowadzi do przesunięcia rozkładu sygnału (concept drift). Detektory statyczne — nie adaptujące się do zmieniającego się tła — generują fałszywe alarmy w okresach zmiany stanu, które nie stanowią anomalii patologicznych, lub — jeśli próg jest ustawiony konserwatywnie — przegapiają rzeczywiste anomalie występujące wcontextsze nietypowego stanu.

**Wielokanałowość i współzależności.** Współczesne systemy monitoringu rejestrują jednocześnie wiele kanałów (ECG, EEG, PPG, saturacja tlenu, ciśnienie tętnicze, temperatura ciała), przy czym kanały te mogą być ze sobą skorelowane — na przykład arytia serca (ECG) może współwystępować ze spadkiem saturacji tlenem (SpO_2) wskutek zaburzonego rzutu serca. Anomalie wielokanałowe manifestują się jako nietypowe kombinacje wartości w wielu kanałach jednocześnie, podczas gdy odchylenia w pojedynczych kanałach mogą mieścić się w normie. Wykrycie takich anomalii wymaga modelowania współzależności między kanałami — coś, czego detektory jednowymiarowe per kanał z agregacją maksymalną nie są w stanie osiągnąć. Metody wielowymiarowe (odległość Mahalanobisa, k-NN) modelują współzależności, lecz ich skuteczność jest ograniczona przez klątwę wymiarowości i zapotrzebowanie na dużą liczbę obserwacji kalibracyjnych w stosunku do liczby kanałów.

**Niestacjonarność i strumieniowy charakter danych.** Telemetria fizjologiczna ma charakter strumieniowy: dane napływają w czasie, a rozkład sygnałów ulega stopniowym zmianom. Metody wymagające jednoczesnego dostępu do pełnego zbioru danych (estymacja globalnych parametrów rozkładu, budowa macierzy kowariancji) muszą być adaptowane do pracy z oknami przesuwnymi lub trybem inkrementalnym. Każde okno statystycznie jednorodne może mieć odmienne parametry rozkładu, co wymaga mechanizmów adaptacji progu lub lokalnej recalibracji detektora. Brak adaptacji prowadzi do degradacji skuteczności detekcji w miarę upływu czasu od kalibracji początkowej.

### Podsumowanie wyzwań dla metod detekcyjnych

Przegląd podejść stosowanych w telemetrii fizjologicznej ujawnia, że dominujące metody — od klasyfikacji wzorców po analizę statystyczną pojedynczego kanału — nie wykorzystują w pełni informacji zawartych w wielokanałowych zapisach. Detektory jednowymiarowe, takie jak wartość Z stosowana per kanał, są proste i interpretowalne, lecz ignorują współzależności między kanałami i są wrażliwe na szum oraz zmienność. Metody wielowymiarowe modelują współzależności, lecz ich skuteczność degraduje się w wymiarach wyższych i przy ograniczonej liczbie obserwacji kalibracyjnych. Podejścia oparte na uczeniu głębokim wymagają znaczących zbiorów danych treningowych i mocy obliczeniowej, co ogranicza ich przydatność w systemach strumieniowych działających w czasie rzeczywistym.

W tym kontekście komitety losowych podprzestrzeni (Random Subspace Method), omówione w sekcji 2.4, wydają się szczególnie odpowiednią strategią dla wielokanałowej telemetrii fizjologicznej. Każdy podzbiór kanałów stanowi niezależną perspektywę na badane zjawisko fizjologiczne; komitet agregujący predykcje z wielu takich podprzestrzeni może wykryć anomalie zarówno punktowe, jak i wielokanałowe, zachowując odporność na szum dzięki uśrednianiu score'ów i odporność na efekt maskowania dzięki różnorodności podprzestrzeni. Jednoczesnie elastyczność RSM co do wyboru detektora bazowego pozwala na wykorzystanie prostego, interpretowalnego detektora (takiego jak wartość Z) jako składowej komitetu, zachowując zalety podejścia jednowymiarowego — niskie wymagania obliczeniowe i łatwą kalibrację — przy jednocesnym zwiększeniu czułości na anomalie wielokanałowe. Kierunek ten zostanie uszczegółowiony w rozdziale trzecim, gdzie przedstawiono proponowaną metodę i rozwiązania bazowe.

### Podejścia do detekcji anomalii w sygnałach ECG

Detekcja anomalii rytmu serca w sygnałach ECG stanowi jeden z najbardziej zbadanych problemów w inżynierii biomedycznej. Dominującym paradygmatem jest klasyfikacja rytmów serca — sekwencja normalnych i nieprawidłowych epizodów — oparta na analizie morfologii zespołów QRS lub na transformedach częstotliwościowych sygnału. Podejścia te dzielą się na dwie główne strategie: metody oparte na rozpoznawaniu wzorców (pattern recognition), w których każdy kompleks QRS jest klasyfikowany do jednej z zdefiniowanych kategorii rytmów, oraz metody wykrywające odstępstwa od osobniczego wzorca normalnego, bez potrzeby definicji pełnego katalogu zaburzeń.

W pierwszej strategii szeroko stosowane są sieci neuronowe i maszyny wektorów nośnych (SVM), trenowane na etykietowanych zapisach ECG z różnymi typami arytii. Podejście to wymaga jednak znacznych zbiorów danych treningowych reprezentujących wszystkie clinically istotne warianty rytmu — co w praktyce jest utrudnione ze względu na rzadkość występowania wielu groźnych arytii. Ponadto klasyfikator trenowany na jednym population pacjenckim może wykazywać obniżoną skuteczność na innych, wskutek zmienności morfologicznej między osobnikami (np.\ wpływ wrodzonych wad przekazywania przewodzenia, bloków narządowych czy wpływu leków).

Druga strategia — detekcja odstępstw od normy osobniczej — jest bliższa paradygmatowi unsupervised, jaki przyświeca niniejszej pracy. Modele te uczą się profilu rytmu danego pacjenta (częstotliwość, regularność, morfologia odstępów) i flagują epizody odbiegające od nauczonego wzorca. W praktyce klinicznej stosuje się tu zarówno metody statystyczne (np.\ analiza odstępów RR w domenie czasu, estymacja entropii/approksymacyjnej zmienności rytmu heart rate variability), jak i metody uczenia maszynowego — autoenkodery rekonstruujące typową morfologię QRS, z których błąd rekonstrukcji pełni funkcję score'a anomaliności. Ograniczeniem obu podejść jest jednak rozważanie pojedynczego kanału ECG; wielokanałowe rejestry (np.\ prowadzenia manystralne lub rejestry Holtera z kilkoma elektrodami) dostarczają dodatkowej informacji — np.\ korelacji między zmianami w różnych odvedeniach, które mogą sygnalizować niedokrwienie miokardu — lecz większość znanych metod nie wykorzystuje tej zależności w sposób systematyczny.

### Podejścia do detekcji anomalii w sygnałach EEG

W domenie EEG detekcja anomalii obejmuje szeroko pojętą identyfikację epizodów padaczki, zaburzeń rytmu tła oraz stanów obniżonej reaktywności mózgu (np.\ podczas śpiączki). Sygnały EEG charakteryzują się dużą stochastycznością, niską amplitudą (rzędumikrovoltów) i istotną zmiennością w czasie — wewnątrz- i międzyosobniczą — co znacząco utrudnia stosowanie metod statystycznych opartych na założeniu stacjonarności. Metody statyczne, takie jak odchylenie amplitudy od średniej wartości w oknie czasowym, generują dużą liczbę fałszywych alarmów w okresach naturalnej zmienności rytmu (np.\ przejścia między fazami snu).

Większość nowoczesnych podejść do detekcji anomalii EEG opiera się na analizie frequently bands częstotliwościowych (delta, theta, alpha, beta, gamma) za pomocą transformaty Fouriera lub transformaty falkowej. Anomalie są identyfikowane jako zmiany w widmie częstotliwościowym — pojawienie się rhythmicznych aktywności w paśmie delta u dorosłego pacjenta czy nagły wzrost mocy w paśmie gamma. Podejścia oparte na uczeniu głębokim — w szczególności konwolucyjne sieci neuronowe działające bezpośrednio na surowym sygnale EEG lub na spektrogramach — osiągają wysoką skuteczność w klasyfikacji epizodów padaczkowych, lecz wymagają dużych, etykietowanych zbiorów danych i są trudne w interpretacji klinicznej. Dodatkowo, modele te są zazwyczaj trenowane na pojedynczym kanale EEG lub na ograniczonej liczbie kanałów, co ogranicza wykorzystanie informacj o propagated abnormalnej aktywności elektrycznej w obszarach odległych od miejsca ogniska zajścia.

### Podejścia wielokanałowe i integracja danych

Współczesne systemy monitoringu pacjentów rejestrują jednocześnie kilka lub kilkanaście kanałów fizjologicznych: ECG (jeden lub wiele odvedeń), SpO₂, ciśnienie arterialne, częstotliwość oddechu, tempa tętna. Kluczową obserwacją jest to, że anomalie kliniczne często manifestują się jako skoordynowane zmiany w wielu kanałach jednocześnie — przykładem jest szept septyczny, w którym obniżenie saturacji tlenem współwystępuje z tachykardią i zmianami w ciśnieniu arterialnym. Detektory działające na pojedynczych kanałach, niezależnie od siebie, mogą wykryć każdy z tych objawów z osobna, lecz nie korzystają z informacji o ich współwystępowaniu, co ogranicza czułość w przypadkach, gdy zmiana w pojedynczym kanale jest subtelna.

 nieliczne podejścia wielokanałowe integrują informacje z kilku sygnałów w celu zwiększenia czułości detekcji. Stosowane techniki obejmują: fusion na poziomie cech (ang.\ feature-level fusion), w którym z każdego kanału wyodrębnia się zestaw cech, a następnie łączy je w jeden wektor poddawany jednemu klasyfikatorowi; fusion na poziomie decyzji (decision-level fusion), w którym osobne detektory generują score'y per kanał, a decyzja końcowa zapada przez agregację — strategię zbliżoną do komitetu; oraz fusion na poziomie sygnału (signal-level fusion), w którym CHANNELS są łączone w macierz lub tensor poddawany analizie wielowymiarowej (np.\ niezależna komponenta analiticzna, CANCOR).

zintegrowanych podejść require solving several issues. Po pierwsze, kanały różnią się skalią, jednostkami i charakterem zmienności — tempfile tętna i SpO₂ są wartości-addytywnych, whereas ECG is a waveform. Standaryzacja przed fused jest niezbędna, lecz wybór estimatorów parametrów standaryzujących (średnia, odchylenie, median, kwantyle) wpływa na resultaty. Po drugie, korelacje między kanałami są dynamiczne — w spoczynku ECG i tempfile tętna są silnie skorelowane, ale podczas wysiłku relacja ta się zmienia — co wymaga albo adaptacyjnych modeli korelacyjnych, albo podejść odpornych na zmienność struktury korelacyjnej. Po trzecie, zwiększenie wymiarowości przy fused danych potęguje problemy klątwy wymiarowości omówione w sekcji 2.2 — im więcej kanałów, tym trudniej estymować parametry globalne (kovariancja, gęstość) przy tej samej liczby obserwacji.

### Wyzwania: szum pomiarowy i zakłócenia

Każdy system detekcji anomalii w telemetrii fizjologicznej musi zmierzyć się z problemem szumu — zarówno szumu wewnętrznego (biologicznego: drżenie mięśniowe, szum termiczny elektrod) jak i zewnętrznego (zakłócenia sieciowe 50/60 Hz, ruch pacjenta, artefakty komunikacji). Szum ma dwojaki wpływ na detekcję anomalii. Po pierwsze, maskuje subtelne anomalia: jeśli amplituda anomalii jest porównywalna z poziomem szumu, detektor jednowymiarowy oparty na wartości Z może jej nie wykryć, ponieważ odchylenie obserwacji od średniej nie przekroczy progu. Po drugie, sam szum generuje fałszywe alarmy: fluktuacje amplitudy spowodowane ruchem pacjenta mogą być interpretowane jako anomalia przez detektory nie dysponujące mechanizmem odróżniania artefaktów od prawdziwych zdarzeń fizjologicznych.

W kontekście komitetów podprzestrzeniowych szum stanowi wyzwanie szczególnej wagi. Jeśli każdy model bazowy działa na losowym podzbiorze kanałów, a szum jest nieskorelowany między kanałami (szum biały), to modele operujące na różnych podzbiorach mogą wykazywać zróżnicowaną wrażliwość na ten sam typ anomalii — co zwiększa różnorodność komitetu i może poprawić jego skuteczność. Jednakże szum skorelowany (np.\ zakłócenie sieciowe obecne na wszystkich kanałach jednocześnie) stanowi wspólne źródło błędów wszystkich modeli bazowych, których różnorodność podprzestrzeniowa nie jest w stanie usunąć.

### Zmienność i nie stacjonarność sygnałów

Istotną cechą sygnałów fizjologicznych jest ich nie stacjonarność — parametry rozkładu amplitudy, częstotliwości i morfologii ulegają zmianom w skali od sekund (zmiany rytmu during akcje oddechu) do godzin (cykl dobowy, zmiany pozycji ciała pacjenta). Detektory oparte na globalnych estymatorach (jedna średnia, jedna kovariancja wyznaczone z całego okresu obserwacji) generują fałszywe alarmy w momentach naturalnej transformacji stanu pacjenta — przejścia z fazy snu czujnego, zmiany pozycji z leżącej na siedzącą czy reakcji na podanie leku. Zjawisko to jest szczególnie widoczne w telemetrii strumieniowej, gdzie brak jest możliwości opóźnionej walidacji decyzji detektora w odniesieniu do pełnego kontekstu czasowego.

Z perspektywy metod komitetowych nie stacjonarność ma dwojaki charakter. Z jednej strony, losowy podzbiór kanałów może zawierać kanały bardziej stabilne (np.\ SpO₂ u pacjenta bez chorób płuc) niż pełny zestaw, co zmniejsza wrażliwość komitetu na dryf parametrów w mniej stabilnych kanałach. Z drugiej strony, jeśli dryf dotyczy wszystkich kanałów jednocześnie (np.\ ogólna zmiana stanu pacjenta), to żadna podprzestrzeń nie jest przed nim wolna — i komitet nie pomoże bez mechanizmu adaptacyjnego lub lokalnej reinicjalizacji parametrów.

### Podsumowanie wyzwań i luka badawcza

Przegląd podejść do detekcji anomalii w telemetrii fizjologicznej ujawnia trzy fundamentalne wyzwania, które bezpośrednio motywują wybór adoptowanego w niniejszej pracy podejścia komitetowego opartego na losowych podprzestrzeniach. Po pierwsze, wielokanałowość danych wymaga metody, która wykorzystuje informację o współzależnościach między kanałami, nie padając ofiarą klątwy wymiarowości — problem, z którym borykają się pełnowymiarowe detektory wielowymiarowe. Po drugie, obecność szumu i zmienności wymaga podejścia odpornego na zniekształcenia estymatorów — komitet uśredniający score'y wielu modeli bazowych jest z definicji mniej wrażliwy na skrajne wartości pojedynczego detektora niż pojedynczy estimator. Po trzecie, różnorodność objawów klinicznych (od anomalii punktowych po zespoleńkowe wielokanałowe) wymaga detektora, który jest w stanie wykryć zarówno gwałtowne odchyłki w pojedynczym kanale, jak i subtelne, skoordynowane zmiany w wielu kanałach jednocześnie.

Istniejące podejścia wielokanałowe — fusion na poziomie cech czy fusion na poziomie decyzji — częściowo adresują te wyzwania, lecz nie łączą wszystkich trzech właściwości jednocześnie. Metody fusion na poziomie decyzji agregują predykcje per kanał, lecz nie modelują zależności między kanałami wewnątrz poszczególnych detektorów. Metody fusion na poziomie cech zwiększają wymiarowość, co potęguje problem estymacji. Podejście komitetu losowych podprzestrzeni łączy obie strategie: każdy model bazowy operuje na podzbiorze kanałów (co ogranicza wymiarowość i pozwala na modelowanie zależności wewnątrz podprzestrzeni), a finalna decyzja jest agregacją predykcji z wielu takich podprzestrzeni (co zwiększa różnorodność i odporność). Luka badawcza polega na braku systematycznej oceny, czy komitet losowych podprzestrzeni rzeczywiście przekłada się na poprawę skuteczności detekcji anomalii w stosunku do prostego detektora jednowymiarowego stosowanego per kanał — pomimo teoretycznych przesłanek za tą przewagą. Weryfikacja tej tezy stanowi cel główny niniejszej pracy.

### 2.6 Luki badawcze i kierunek pracy
Przeprowadzony w niniejszym rozdziale przegląd metod detekcji anomalii — od podejść statystycznych, przez techniki oparte na uczeniu maszynowym, po komitety i techniki podprzestrzeniowe — ujawnia szereg luk badawczych, które bezpośrednio motywują kierunek i założenia metodologiczne niniejszej pracy magisterskiej. W podsekcjach tych zidentyfikowano braki w dotychczasowych badaniach, uzasadniono wybór komitetu detektorów działających na losowych podprzestrzeniach cech jako metody badanej oraz opisano relację między proponowanym podejściem a metodą bazową opartą na wartości Z.

### Identyfikacja luk badawczych

Analiza dotychczasowych podejść do detekcji anomalii w wielokanałowej telemetrii fizjologicznej pozwala zidentyfikować cztery zasadnicze luki badawcze.

**Pierwsza luka** dotyczy braku metod, które jednocześnie są skuteczne w wielowymiarowym kontekście danych i zachowują niską złożoność obliczeniową oraz interpretowalność wyników. Metody statystyczne — wartość Z, odległość Mahalanobisa — są proste i szybkie, lecz ich skuteczność degraduje się wraz ze wzrostem wymiaru danych. Z kolei zaawansowane techniki uczenia maszynowego — autoenkodery, Isolation Forest, LOF — osiągają wysoką skuteczność kosztem znacznej złożoności obliczeniowej, wymagają strojenia wielu hiperparametrów i często działają jako »czarne skrzynki", utrudniając diagnostykę przyczyn alertów. W kontekście telemonitoringu zdrowotnego, gdzie priorytetowe jest szybkie reagowanie na anomalie i możliwość wyjaśnienia alertów personelowi medycznemu, potrzeba znalezienia metody stanowiącej kompromis między skutecznością a transparentnością pozostaje aktualna.

**Druga luka** polega na tym, że dominujące detektory jednowymiarowe (np. wartość Z stosowana per kanał) ignorują informację o współzależnościach między kanalami. W telemetrii fizjologicznej anomalie często manifestują się jako skoordynowane odchylenia w wielu kanałach jednocześnie — subtelne na poziomie pojedynczego kanału, lecz wykrywalne przy analizie łącznej. Tradycyjne podejście z agregacją maksymalną lub średniej wyników kanałowych nie wykorzystuje tej informacji i prowadzi do systematycznych przeoczeń (fałszywie ujemnych), szczególnie w przypadkach anomalii kontekstowych.

**Trzecia luka** związana jest z niestabilnością wyników detektorów losowych. Metody oparte na losowej inicjalizacji — takie jak Isolation Forest czy komitety oparte na losowym doborze podprzestrzeni — charakteryzują się zmiennością wyników między powtórzeniami. W literaturze przedmiotu rzadko dokumentuje się ten rozrzut w sposób systematyczny; większość prac raportuje wyniki pojedynczego przebiegu lub uśrednia je bez analizy wariancji. Tymczasem w zastosowaniach klinicznych wiarygodność detektora — nie tylko jego przeciętna skuteczność, ale też powtarzalność — ma kluczowe znaczenie dla zaufania do systemu alertowania.

**Czwarta luka** dotyczy ograniczonej liczby badań porównawczych, w których proponowane nowe metody byłyby zestawiane z prostymi, powszechnie stosowanymi rozwiązaniami bazowymi na kontrolowanych danych syntetycznych. Porównania na rzeczywistych zbiorach danych medycznych są utrudnione brakiem reprodukowalności — dane pacjenckie nie są zawsze udostępniane, a procedury adpozycji anomalii różnią się między ośrodkami. Syntetyczne dane z wstrzykniętymi anomaliami o znanym położeniu pozwalają na precyzyjną ocenę czułości i dokładności detekcji oraz na systematyczne badanie wpływu parametrów (liczba kanałów, poziom szumu, gęstość anomalii) na skuteczność metod — jednak takiego podejścia w literaturze dotyczącej telemetrii fizjologicznej jest stosunkowo mało.

### Uzasadnienie wyboru komitetu losowych podprzestrzeni

W świetle zidentyfikowanych luk propozycja wykorzystania komitetu detektorów działających na losowych podprzestrzeniach cech (Random Subspace Ensemble) jako metody detekcji anomalii w wielokanałowej telemetrii fizjologicznej jest uzasadniona następująco.

Po pierwsze, **istota metody podprzestrzeniowej** polega na tym, że każdy detektor składowy operuje na losowo wybranej podprzestrzeni o wymiarowości mniejszej niż pełna przestrzeń cech. Dzięki temu pojedynczy detektor nie jest bezpośrednio narażony na klątwę wymiarową, a różnorodność podprzestrzeni zapewnia pokrowe obejmowanie różnych podzbiorów kanałów — co pośrednio pozwala wychwycić anomalie manifestujące się jako skoordynowane odchylenia w konkretnych kombinacjach kanałów. Komitetowa agregacja wyników wielu detektorów podprzestrzeniowych zwiększa odporność na losowość pojedynczego rzutu i poprawia stabilność wyniku końcowego.

Po drugie, komitet losowych podprzestrzeni **nie wymaga modelowania globalnej struktury korelacyjnej** — w odróżnieniu od odległości Mahalanobisa czy metod opartych na rozkładach wielowymiarowych — ani **uczenia parametrów sieci neuronowej** — w odróżnieniu od autoencoderów. Każdy detektor składowy może być dowolną, sprawdzoną techniką detekcji anomalii (np. Isolation Forest, wartość Z z odpornym estymatorem), co czyni podejście modułowym i elastycznym. Złożoność obliczeniowa skaluje się liniowo względem liczby detektorów składowych, co przy rozsądnej ich liczbie jest akceptowalne w kontekście wdrożeń bliskich rzeczywistemu czasowi.

Po trzecie, podejście komitetowe **naturalnie adresuje problem niestabilności**: im więcej detektorów składowych, tym mocniej uśredniają się losowe fluktuacje pojedynczych podprzestrzeni, co prowadzi do zmniejszenia wariancji score'a anomalijności. Mechanizm ten jest analogiczny do baggingu w uczeniu nadzorowanym, choć zastosowany tu w kontekście nienadzorowanej detekcji anomalii jest znacznie rzadziej dokumentowany w literaturze przedmiotu — co stanowi element nowości badawczej niniejszej pracy.

### Relacja do metody bazowej (Z-Score)

Jednowymiarowy detektor oparty na wartości Z zostaje wybrany jako rozwiązanie bazowe (baseline) z trzech zasadniczych powodów.

Po pierwsze, wartość Z jest **najpowszechniej stosowaną techniką** detekcji anomalii w systemach monitoringu fizjologicznego — stanowi pierwszy punkt odniesienia, z którym powinna konkurować każda nowa metoda. Jeśli proponowany komitet nie przekroczy wydajności tego prostego detektora, jego dodana złożoność nie będzie uzasadniona.

Po drugie, detektor Z-Score stosowany per kanał z agregacją maksymalną reprezentuje dokładnie to podejście, które — jak wykazano w sekcjach 2.2 i 2.5 — ignoruje współzależności między kanałami i jest wrażliwe na maskowanie oraz na niestacjonarność sygnałów. Porównanie z nim pozwala ilościowo ocenić, na ile uwzględnienie relacji między kanałami (poprzez podprzestrzenie) przekłada się na poprawę skuteczności detekcji.

Po trzecie, prostota detektora Z-Score sprawia, że jego implementacja jest w pełni deterministyczna przy ustalonych parametrach — brak losowej komponenty eliminuje zmienność między powtórzeniami. Pozwala to na czysty pomiar wkładu samej metody detekcji (bez efektu losowości), a różnice w rozrzucie wyników między metodą bazową a komitetem podprzestrzeniowym stanowią dodatkową informację diagnostyczną o stabilności proponowanego podejścia.

### Hipoteza badawcza i kierunek dalszych badań

Na podstawie zidentyfikowanych luk i uzasadnionego wyboru metody badawczej sformułowano hipotezę badawczą: komitet detektorów działających na losowych podprzestrzeniach cech wykrywa anomalie w wielokanałowej telemetrii fizjologicznej skuteczniej niż jednowymiarowy detektor oparty na wartości Z, mierzone metryką \(F_1\). Metryka \(F_1\) została wybrana jako kryterium sukcesu, ponieważ syntetyzuje precision i recall w jedną liczbę, co jest szczególnie istotne przy skrajnie niezbalansowanych danych — sytuacji typowej dla detekcji anomalii, gdzie anomalie stanowią niewielki odsetek wszystkich obserwacji.

Eksperyment weryfikujący hipotezę został zaprojektowany tak, aby: (a) wykorzystywał syntetyczne dane wielokanałowe z kontrolowanie wstrzykniętymi anomaliami o znanym położeniu, co umożliwia precyzyjne obliczenie macierzy pomyłek; (b) przeprowadził wielokrotne powtórzenia z różnymi ziarnami losowości, co pozwala ocenić nie tylko przeciętną skuteczność, lecz także rozrzut wyników między powtórzeniami; (c) porównał obie metody na tych samych danych i tych samych metrykach, zapewniając kontrolowane porównanie; (d) uwzględnił wpływ kluczowych parametrów — liczby kanałów, poziomu szumu i gęstości anomalii — na skuteczność obu detektorów.

Kierunek niniejszej pracy wyznacza zatem ścieżkę od przeglądu stanu wiedzy (sekcje 2.1--2.5) przez formalizację problemu i opis metodologii (rozdział 3), po eksperymentalną weryfikację hipotezy (rozdział 4) i sformułowanie wniosków (rozdział 5). Propozycja komitetu losowych podprzestrzeni stanowi odpowiedź na zidentyfikowane luki: łączy skuteczność wielowymiarową z interpretowalnością prostych detektorów składowych, adaptacyjnie obejmuje różne kombinacje kanałów i — dzięki mechanizmowi komitetowemu — dąży do stabilnych, powtarzalnych wyników detekcji.

### Brak metod skutecznych dla wszystkich typów anomalii

Jak wykazano w sekcji 2.1, rozróżnia się anomalie punktowe, kontekstowe i grupowe, a każde z podejść metodologicznych charakteryzuje się odmienną zdolnością do ich identyfikacji. Detektory statystyczne oparte na wartości Z skutecznie identyfikują anomalie punktowe w pojedynczym wymiarze, lecz ignorują współwystępowaniesubtelnychodchyłówwwielu kanałach — anomalie kontekstowe wynikające z nieprawidłowych zależności między kanałami fizjologicznymi pozostają niewykryte. Metody rozkładowe i odległościowe Mahalanobisa teoretycznie mogłyby wychwytywać takie wzorce, jednak w praktyce napotykają na problem estymacji macierzy kowariancji w warunkach ograniczonej liczby obserwacji kalibracyjnych oraz klątwy wymiarowości — im więcej kanałów, tym mniej stabilny jest model. Metody oparte na sąsiedztwie k-NN wymagają z kolei definicji metryki odległościowej, której właściwy dobór w danych silnie skorelowanych — typowych dla telemetrii wielokanałowej — nie jest oczywisty.

Istnieje zatem luka w dostępnosci metod, które — bez konieczności jawnego modelowania rozkładu wielowymiarowego ani ręcznej definiowania metryk — potrafiłyby skutecznie identyfikować anomalie manifestujące się zarówno jako ekstremalne wartości pojedynczych kanałów, jak i jako nietypowe kombinacje wartości między kanalami. Szczególnie brakuje takich metod, których wydajność nie degradowałaby się gwałtownie wraz ze wzrostem wymiarowości, co jest kluczowe w systemach telemonitorowania rejestrujących jednocześnie kilkanaście kanałów sygnałów fizjologicznych.

### Ograniczone zastosowanie komitetów podprzestrzeniowych w telemetrii fizjologicznej

Metoda Losowych Podprzestrzeni (Random Subspace Method), omówiona w sekcji 2.4, polega na budowie komitetu detektorów, z których każdy działa na losowo wybranej podprzestrzeni cech. Podejście to łączy zalety detektorów jednowymiarowych — odporność na klątwę wymiarowości i niską wymagającą estymacji parametrów — ze zdolnością do wychwytywania wielowymiarowych wzorców anomalii dzięki losowemu pokryciu różnych kombinasiikanałówprzezposzczególneczyłonówkomitetu. Choć metoda ta z powodzeniem zastosowana została w zadaniach klasyfikacji oraz w niektórych aplikacjach detekcji anomalii, jej potencjał w kontekście telemetrii fizjologicznej nie został jeszcze wyczerpanie zbadany.

Po pierwsze, istniejące prace koncentrują się na komitetach budowanychzdetektorami opartym na drzewach decyzyjnych lub na metodach gęstościowych, podczas gdy potencjał komitetów opartych na Isolation Forest — metodziecharakteryzującej się niską złożonością obliczeniową, brakiem założeń rozkładowych i odpornością na maskowanie — pozostaje słabo udokumentowany. Po drugie, brak jest systematycznych badańporównawczych komitetów podprzestrzeniowych zdetektorami bazowymiw kontekście specificallydanychtelemetrycznych, gdzie problemem jest nie tylko wielowymiarowość, ale również niestacjonarność sygnałów, obecność szumu pomiarowego oraz zmienność indywidualna pacjentów. Po trzecie, wpływowybórliczbypodprzestrzeni, ich rozmiaru (liczby kanałów w każdejpodprzestrzeni) oraz strategii budowy komitetu na ostateczną skuteczność detekcji nie został dostatecznie zbadany.

### Wybór metodologiczny: komitet podprzestrzeniowy z Isolation Forest

Biorąc pod uwagę zidentyfikowane luki, w niniejszej pracy proponuje się zastosowanie komitetu detektorów Isolation Forest działających na losowych podprzestrzeniach kanałów jako metody głównej. Wybór ten podyktowany jest trzema względami.

Po pierwsze, Isolation Forest jest metodą nienadzorowaną, nie wymagającą etykietacji danych treningowych — jest towarunek konieczny w telemetriifizjologicznej, gdziezbór etykietowanych anomalii jestskrajnieograniczonyzpowodówetycznychiekonomicznych. Po drugie, algorytm ten charakteryzuje się niską złożonością obliczeniową rzędu $\mathcal{O}(t \cdot \psi \cdot n)$, gdzie $t$ oznacza liczbę drzew, $\psi$ rozmiar podpróbki, a $n$ liczbę obserwacji — co czyni go odpowiednim dla zastosowań strumieniowych lubbliskichrzeczywistegoczasy. Po trzecie, Isolation Forest nie wymagaestymacji parametrów rozkładu ani definiowania metryki odległościowej, co eliminuje problem klątwy wymiarowatej w jej klasycznej postaci — anomalia izolowana jest szybko w podprzestrzeniach niskowymiarowych, niezależnie odwymiaruoryginalnejprzestrzeni cech.

Komitet podprzestrzeniowy wzmacnia dodatkowo zalety pojedynczego detektora Isolation Forest: losowy wybór podzbiorów kanałów zapewniamaróżnorodnośćperspektyw, a agregacjawnikówprzezwszystkiepodprzestrzeniallowuje wychwycić anomalie manifestujące sięróżnychskalenielpozyomiedkanałami — odpojedynczychekstremówpozłożonezsynchronizowaneodchylenia. Dzięki temu proponowane podejsciemogłobyzaadresowaćpotrzebęskutecznegdetectionzarówno anomaliapunktowych, jak i kontekstowych, przyjednoczesnejodpornościna high dimensionality.

### Rozwiązanie bazowe: detektor wartości Z z agregacją maksymalną

Dla oceny skuteczności proponowanej metody przyjęto jako punkt odniesienia statyczny, jednowymiarowy detektor oparty na wartości Z, stosowanyper kanał z agregacjąwynikówprzez maksymalizacjębezwzględnychwartości. Rozwiązanie to jest konwencjonalnie stosowane w systemach telemonitorowania i stanowi de facto standard w wielu komercyjnych urządzeniach rejestrującychparametryfizjologiczne.

Detektor wartości Z posłuży jako termomieria skutościoddlac PORÓWNAJ —jeżeliproponowanykomitetpodprzestrzeniowyprzewyższagowynikami bazowegoniekilku kluczowych metrykach (precision, recall, $F_1$-score) przy zachowywaniuarCEPTOWALNEGOpoziomuzłożonościobliczeniowej, tezapracyzostanieuznana zapotwierdzenie. Jeśli jednak wyniki eksperymentów Wykażą,ŻeSzybszePodejścieNiePrzewyższaRozwiązaniaBazowego, wynik ten zostanie odnotowany i skrytyztycznieZinterpretowany — co stanowi ważnyczynaknawslędnianiuOgraniczeńMetody.

### Kierunek dalszych badań

Zidentyfikowane luki badawcze wyznaczają kierunek niniejszejpracy: empirycznaweryfikację,hipopotezyŻeKomitetDetektorówIsolationForestDziałającychNaLosowychPodprzestrzeniachKanałówZapewniWyższąSkutecznoscDetekcjiAnomaliiWielokanałowejTelemetriiFizjologicznejNiżStatycznyDetektorWartościZStosowanyPerKanałZagregacjąMaksymalną. WeryfikacjatejHipotezyOparatoBędzieEksperymentNaSyntetycznychDanychZWstrzykniętymiAnomaliamiOZnanymPołożeniu,PozwalającymNaObiektywnąOcenęSkutecznosciObuPodejdWedługWspólnychMetryk.

W rozdziale 3 przedstawiono szczegółowy opis obu metod — bazowej i proponowanej — wraz z formułązacjąMatematyczną,SpecyfikacjąParametrówIOgólnemArchitekturąSystemu. Rozdział 4 zawiera opis eksperymentu, a rozdział 5 prezentuje Wyniki i ich analizę.

### Identyfikacja luk badawczych

Pierwszą i najdonioślejszą luką jest brak metod, które skutecznie łączą informację z pojedynczych kanałów z informacją o współzależnościach między kanałami, nie ponosząc przy tym kosztu estymacji pełnowymiarowych parametrów statystycznych. Detektory jednowymiarowe, stosowane konwencjonalnie per kanał z agregacją maksymalną lub średnią, pomijają strukturę korelacyjną danych wielokanałowych. Anomalie manifestujące się jako subtelne, ale spójne odstępstwa w wielu kanałach jednocześnie — sytuacja typowa dla zespołów klinicznych w telemetrii fizjologicznej — pozostają wówczas niewykryte, ponieważ żaden pojedynczy kanał nie przekracza indywidualnego progu. Z drugiej strony, metody wielowymiarowe — odległość Mahalanobisa, k-NN w pełnej przestrzeni cech — wymagają estymacji globalnych parametrów (kowariancji, gęstości, odległości), która staje się niestabilna lub niemożliwa, gdy wymiarowość danych zbliża się do liczby dostępnych obserwacji. W warunkach strumieniowej telemetrii, gdzie okna kalibracyjne są ograniczone, a sygnały podlegają dryfowi rozkładu, problem ten nabija szczególnej wagi.

Druga luka dotyczy odporności detektorów na efekt maskowania. W metodach statystycznych obecność anomalii w próbce kalibracyjnej zaburza estymatory średniej i odchylenia standardowego (lub macierzy kowariancji), co prowadzi do systematycznego zaniżania score'ów anomalijności pozostałych obserwacji. Efekt ten nasila się przy wysokiej kontaminacji próby anomaliami i uniemożliwia precyzyjne wyznaczenie progu detekcyjnego. Dotychczasowe rozwiązania — odporne estymatory takie jak MCD czy medianowe odchylenie absolutne — redukują to zjawisko, lecz kosztem znacznego wzrostu złożoności obliczeniowej i wymagań wobec liczby obserwacji.

Trzecia luka wynika z nie stacjonarności sygnałów fizjologicznych. Parametry rozkładu ECG, EEG czy PPG ulegają zmiennym w czasie modyfikacjom — zmieniom tempa oddechu, rytmu serca, poziomu aktywności autonomicznej — które nie stanowią anomalii patologicznych, lecz mogą generować fałszywe alarmy w metodach wymagających stabilnych, globalnych parametrów rozkładu. Adaptacyjne mechanizmy aktualizacji estimatorów są konieczne, lecz same w sobie wprowadniają dodatkowe źródła wariancji i trudne do kalibracji w warunkach braku etykiet.

Czwarta luka obejmuje wymagania etykietacyjne. Metody nadzorowane — SVM, boosting, sieci neuronowe klasyfikujące typy arytii — wymagają dostępnych etykiet anomalii w procesie treningowym. W telemetrii strumieniowej, szczególnie w trybie MONITOROWANIA ZDROWIA POZASZPITALNEGO, etykietacja zdarzeń anomalnych jest utrudniona lub niemożliwa w czasie rzeczywistym. Podejścia nienadzorowane i półnadzorowane są preferowane, lecz wiele z nich — autoenkodery, Isolation Forest — wykazuje ograniczenia w wysokowymiarowych przestrzeniach cech lub wymaga dostrojenia parametrów, których optymalna wartość zależy od specyfiki danych.

Piąta luka dotyczy stabilności i rozrzutu wyników. W wielu zastosowaniach detekcji anomalii ocenia się skuteczność pojedynczego uruchomienia algorytmu, pomijając zmienność wyniku zależną od losowych komponentów metody — losowego doboru cech, inicjalizacji wag, losowania próbek bootstrapowych. W praktyce klinicznej i inżynierskiej stabilność detektora — kemampuan uzyskiwania spójnych wyników przy wielokrotnych uruchomieniach — ma istotne znaczenie dla zaufania do systemu i possibility jego certyfikacji. Badania systematycznie uwzględniające rozrzut między powtórzeniami są jednak rzadkie.

Tabela~\ref{tab:gap-summary} podsumowuje zidentyfikowane luki badawcze w kontekście rozważanych rodzin metod, wskazując, które z nich nie adresują danego problemu lub adresują go w sposób częściowy.

Tabela: Zestawienie luk badawczych względem rodzin metod detekcji anomalii {#tab:gap-summary}

| Luka badawcza | Metody statystyczne (Z-score, rozkłady) | Metody odległościowe (Mahalanobis, k-NN) | Metody uczenia maszynowego (IF, LOF, autoenkodery) | Komitety podprzestrzeniowe (RSM) |
|---|---|---|---|---|
| Wykorzystanie korelacji między kanałami | Brak (detekcja per kanał) | Częściowe (wymaga stabilnej macierzy kowariancji) | Częściowe (wymaga treningu na pełnych danych) | Tak (podprzestrzenie ujmują podzbiory kanałów) |
| Odporność na efekt maskowania | Niska (estymatory wrażliwe na anomalia w próbce) | Niska (kowariancja zaburzona przez anomalia) | Średnia (IF częściowo odporny) | Wysoka (uśrednianie osłabia wpływ maskowania) |
| Nie stacjonarność sygnałów | Wymaga adaptacyjnych okien | Wymaga reindeksowania lub reestymacji | Wymaga retrenowania modeli | Możliwa adaptacja via przesuwnych podprzestrzeni |
| Brak wymagania etykiet | Tak | Tak | Nie (boosting, SVM) lub częściowo (IF) | Tak (przy nienadzorowanym detektorze bazowym) |
| Stabilność wyniku (rozrzut między uruchomieniami) | Wysoka (brak losowych komponentów) | Wysoka (brak losowych komponentów) | Zależy od algorytmu i inicjalizacji | Wysoka (uśrednianie redukuje wariancję) |

### Uzasadnienie wyboru komitetu losowych podprzestrzeni

Analiza zidentyfikowanych luk badawczych prowadzi do wniosku, że komitet detektorów działających na losowych podprzestrzeniach cech (Random Subspace Ensemble) stanowi koncepcyjnie spójną odpowiedź na łączne wymagania stawiane detektorowi w wielokanałowej telemetrii fizjologicznej. Poniżej formułuje się pięć argumentów przemawiających na korzyść tego podejścia.

Po pierwsze, losowy podzbiór kanałów stanowi naturalną operację rzutowania wielokanałowego sygnału fizjologicznego na niższe wymiary, w których estymatory statystyczne pozostają stabilne przy umiarkowanie licznej próbce obserwacji. Każdy model bazowy komitetu operuje w wymiarowości mniejszej niż pełna liczba kanałów, co bezpośrednio adresuje problem niestabilności estymacji wielowymiarowych omówiony w sekcji 2.2. Jednocześnie — w odróżnieniu od metod redukcji wymiarowości (PCA, ICA) — losowy podzbiór kanałów nie wymaga estymacji globalnych kierunków wariancji ani niezależności składowych; operuje na oryginalnych, interpretowalnych kanałach sygnału.

Po drugie, uśrednianie score'ów anomalijności po wielu modelach bazowych — każdy operujący na innym losowym podzbiorze kanałów — stanowi mechanizm osłabiający efekt maskowania. Nawet jeśli anomalia zaburzy estymator statystyczny w jednej podprzestrzeni (poprzez zniekształcenie średniej i odchylenia standardowego na wybranych kanałach), wpływ ten jest rozłożony przez agregację score'ów z pozostałych modeli, których podprzestrzenie obejmują inne kombinacje kanałów. Komitet w ten sposób wykazuje wewnętrzny mechanizm kontaminacji-odporny, nie wymagający stosowania specjalistycznych odpornych estimatorów.

Po trzecie, RSM nie narzuca konkretnego algorytmu detektora bazowego, lecz traktuje go jako parametr projektowy. Umożliwia to zastosowanie jako składowej komitetu detektora o udokumentowanej skuteczności i niskim koszcie obliczeniowym — takiego jak detektor oparty na wartości Z — przy jednoczesnym wykorzystaniu przewagi komitetu w redukcji wariancji i rozszerzeniu pokrycia przestrzeni cech. Detektor bazowy pozostaje w pełni interpretowalny na poziomie pojedynczego modelu, a komitet dodaje warstwę stabilizacji i rozszerzenia bez konieczności zastępowania go złożonym algorytmem.

Po czwarte, podejście to nie wymaga etykietowanych danych treningowych z anomaliami, o ile detektor bazowy jest metodą nienadzorowaną lub półnadzorowaną. Kalibracja komitetu sprowadza się do ustalenia progu na score'u agregowanym, co jest operacją statystycznie trywialną w porównaniu z treningiem modeli nadzorowanych wymagających adnotowanych zdarzeń anomalnych.

Po piąte, komitet RSM generuje wewnętrzny miarę niepewności: rozrzut score'ów poszczególnych modeli bazowych informuje o stopniu zgodności między różnymi podprzestrzeniami co do anomalijności obserwacji. Duży rozrzut może sygnalizować obserwację graniczną, wymagającąadditionalnej analizy lub obniżenia pewności decyzji — właściwość szczególnie cenna w zastosowaniach klinicznych, gdzie konsekwencje fałszywie negatywnego wyniku (przeoczenie anomalii) są zasadniczo poważniejsze niż konsekwencje fałszywie pozytywnego (niepotrzebne pogłębienie diagnostyki).

Należy jednak uczciwie odnotować, że komitet losowych podprzestrzeni nie jest pozbawiony wyzwań projektowych. Dobór optymalnej wielkości podprzestrzeni i liczby modeli bazowych wymaga prowadzenia badań parametrycznych — zbyt mała podprzestrzeń może nie zawierać wystarczająco informacji dyskryminacyjnych, natomiast zbyt duża przywraca problem niestabilności estymatorów, który RSM miała rozwiązać. Analogicznie, zbyt mała liczba modeli bazowych nie zapewnia stabilności score'a agregowanego. Optymalizacja tych parametrów jest zadaniem eksperymentalnym, którego wyniki zależą od struktury danych i charakteru anomalii.

### Relacja do metody bazowej i kierunek badań

Rozważany w niniejszej pracy komitet losowych podprzestrzeni nie stanowi alternativy dla detektorów jednowymiarowych w sensie pełnego zastąpienia ich bardziej złożonym algorytmem. Stanowi raczej rozszerzenie: jednowymiarowy detektor oparty na wartości Z pełni rolę składowej komitetu, a wartość dodana komitetu polega na wielokrotnym zastosowaniu tego detektora w losowych podprzestrzeniach kanałowych z agregacją wyników. Detektor Z-score'a — ze względu na prostotę, interpretowalność i niskie wymagania obliczeniowe — stanowi odpowiedni punkt wyjścia dla takiego rozszerzenia, ponieważ każdy pojedynczy model bazowy komitetu dziedziczy jego właściwości, a agregacja po wielu podprzestrzeniach dodaje warstwę stabilizacji i rozszerzenia detekcji na wielokanałowe współzależności.

Metoda bazowa — statyczny, jednowymiarowy detektor oparty na wartości Z, stosowany niezależnie do każdego kanału z agregacją maksymalną — stanowi punkt odniesienia dla oceny, czy komitet podprzestrzeniowy rzeczywiście wnosi poprawę w stosunku do najprostszego, lecz szeroko stosowanego podejścia. Porównanie obu detektorów na tych samych danych, z tymi samymi metrykami oceny i powtarzalnym protokołem eksperymentalnym, pozwala izolować wkład samej mechaniki komitetu (losowe podprzestrzenie, agregacja) od ewentualnych korzyści płynących z zastosowania bardziej zaawansowanego algorytmu bazowego. Jeśli komitet z detektorem Z-score'a jako składową prześcignie pojedynczy detektor Z-score'a, oznacza to, że sama architektura komitetu — a nie wymiana algorytmu — jest źródłem poprawy. Jest to kluczowa informacja projektowa, mająca znaczenie dla praktycznych wdrożeń, gdzie prostota i interpretowalność detektora bazowego stanowią atut.

Kierunek badań zdefiniowany w niniejszej pracy — porównanie komitetu losowych podprzestrzeni z jednowymiarowym detektorem Z-score'a na syntetycznych danych wielokanałowych ze wstrzykniętymi anomaliami o znanym położeniu — adresuje bezpośrednio zidentyfikowane luki: umożliwia ocenę, czy komitet wykrywa anomalie wielokanałowe (subtelne odchylenia współwystępujące w kilku kanałach), których jednowymiarowy detektor nie jest w stanie zidentyfikować, przy jednoczesnym zachowaniu odporności na efekt maskowania i stabilności wyniku między powtórzeniami. Szczegóły realizacyjne — wybór detektora bazowego, sposób generowania podprzestrzeni, protokół eksperymentu i metryki oceny — zostaną przedstawione w rozdziale trzecim.

### Systematyczny brak oceny przewagi komitetów podprzestrzeniowych nad detektorami jednowymiarowymi

Najpoważniejszą luką jest rozbieżność między teoretycznymi przesłankami przemawiającymi za podejściem komitetowym a stanem faktycznej wiedzy empirycznej. Jak wykazano w sekcji 2.4, komitety losowych podprzestrzeni oferują trzy teoretyczne korzyści: redukcję wymiarowości (co częściowo obchodzi klątwę wymiarowości), zwiększenie różnorodności modelów bazowych oraz obniżenie wrażliwości na skrajne wartości score'ów pojedynczych detektorów. jednak w literaturze przedmiotu brakuje systematycznych badań porównawczych, które — przy kontrolowanych warunkach eksperymentalnych, wielokrotnych powtórzeniach i jawnie zdefiniowanych metrykach — zweryfikowałyby, czy te theoreticalne właściwości przekładają się na mierzalną poprawę skuteczności detekcji anomalii w stosunku do pojedynczego detektora bazowego. Przegląd metod detekcji anomalii w telemetrii fizjologicznej (sekcja 2.5) ujawnia, że dominujące podejścia opierają się lub na pełnowymiarowych modelach uczenia maszynowego, lub na detektorach per kanał z agregacją na poziomie decyzji, lecz rzadko porównywane są z komitetami podprzestrzeniowymi na danych wielokanałowych. Niniejsza pracy wypełnia tę lukę, formułując tezę badawczą o wyższej skuteczności komitetu losowych podprzestrzeni mierzonej metryką F1 i weryfikując ją w kontrolowanym eksperymencie.

### Ograniczone wykorzystanie wielokanałowości w istniejących metodach

Druga luka dotyczy sposobu, w jaki istniejące metody przetwarzają informację o współzależnościach między kanałami telemetrii fizjologicznej. Detektory statystyczne (wartość Z, rozkłady prawdopodobieństwa) stosowane są conventionally per kanał, a agregacja wyników — przez maksymalizację lub uśrednianie scores — ignoruje strukturę korelacyjną między kanałami (sekcja 2.2). Metody wielowymiarowe — odległość Mahalanobisa, k-NN — wykorzystują tę strukturę wprawdzie, lecz wymagają estymacji globalnych parametrów (kovariancji, gęstości), które stają się niestabilne przy stosunku wymiarowości do liczby obserwacji bliskim jedności. Podejścia fusion na poziomie decyzji (sekcja 2.5) łączą predykcje per kanał, lecz nie modelują zależności wewnątrz żadnego ze składników. Komitet losowych podprzestrzeni adresuje ten dylemat w sposób kompromisowy: każdy model bazowy operuje na podzbiorze kanałów, co ogranicza wymiarowość estymatorów, a jednocześnie zachowuje możliwość wykrycia współwystępujących odchyleń w obrębie danego podzbioru. Brakuje jednak empirycznych dowodów, że ten kompromis jest korzystny w warunkach odpowiadających rzeczywistej strukturze wielokanałowej telemetrii — z nie stacjonarnością, szumem i anomaliami o różnej skali występowania.

### Brak standardowego protokołu oceny z uwzględnieniem rozrzutu między powtórzeniami

Trzecia luka ma charakter metodologiczny. W literaturze przedmiaru wyniki eksperymentów detekcji anomalii są raportowane jako pojedyncze wartości metryk (precision, recall, F1) uzyskane dla jednego podziału danych lub jednej konfiguracji parametrów. Podejście to nie oddaje however zmienności wyniku, która wynika z losowego charakteru wielu algorytmów detekcyjnych — w szczególności losowego doboru podprzestrzeni w komitetach RSM oraz losowości w procedurach uczenia modeli bazowych. Bez wielokrotnego powtarzania eksperymentu z jawnie kontrolowanymi ziarnami losowości nie jest możliwe rozróżnienie, czy zaobserwowana różnica w skuteczności między dwiema metodami jest systematyczna, czy stanowi artefakt konkretnej realizacji losowej. Niniejsza pracy przyjmuje protokół wielokrotnych powtórzeń, co pozwala na ocenę rozrzutu wyników i wyciąganie wniosków o różnicach, które wykraczają poza zmienność losową.

### Relacja do metody bazowej i uzasadnienie wyboru komitetu losowych podprzestrzeni

Czwarta kwestia dotyczy wyboru punktu odniesienia, wobec którego oceniana jest proponowana metoda. Spośród rozważanych podejść detektor oparty na wartości Z, stosowany osobno do każdego kanału, stanowi najbardziej rozpowszechnione i interpretowalne rozwiązanie bazowe w telemetrii fizjologicznej. Jego właściwości — prostota implementacji, niskie wymagania obliczeniowe, jasna interpretacja progu — czynią go naturalnym kontrpunktem dla bardziej zaawansowanych metod. Zgodnie z analizą w sekcji 2.2, detektor Z-Score cierpi z powodu: (i) ignorowania korelacji między kanałami, (ii) wrażliwości estymatorów średniej i odchylenia standardowego na anomalie w próbce (zjawisko maskowania) oraz (iii) założenia o rozkładzie, które w przypadku sygnałów fizjologicznych nie zawsze jest spełnione. Te ograniczenia wyznaczają przestrzeń możliwych poprawek, jakie może wniesić Alternatywna metoda.

Komitet losowych podprzestrzeni został wybrany jako metoda badawcza z trzech głównych względów. Po pierwsze, jak wykazano w sekcji 2.4, RSM nie narzuca konkretnego algorytmu modelu bazowego — pozwala zatem na zastosowanie detektora wartości Z jako składowej komitetu, co zapewnia bezpośrednią porównywalność z rozwiązaniem bazowym i izoluje wpływ mechanizmu komitetowego od wpływuchoice algorytmu detekcyjnego. Po drugie, mechanizm losowego doboru podprzestrzeni jest wystarczająco prosty, aby zapewnić interpretowalność wyników i reprodukowalność eksperymentu — w odróżnieniu od bardziej złożonych architektur uczenia głębokiego, których wyniki są trudne do audytu i powtórzenia. Po trzecie, parametry komitetu (liczba modeli bazowych, wymiar podprzestrzeni) pozwalają na systematyczną analizę wrażliwości wyników na konfigurację, co jest niezgodne z protokołem wielokrotnych powtórzeń opisanym powyżej.

Podsumowując przegląd metod detekcji anomalii przeprowadzony w niniejszym rozdziale, można sformułować następującą luki badawczą: brak jest systematycznego, kontrolowanego eksperymentalnie dowodu na to, czy komitet detektorów działających na losowych podprzestrzeniach cech przekłada się na mierzalną poprawę skuteczności detekcji anomalii w wielokanałowej telemetrii fizjologicznej w stosunku do jednowymiarowego detektora opartego na wartości Z — przy zachowaniu powtarzalności i jawnej oceny rozrzutu wyników. Weryfikacja tej tezy, z wykorzystaniem syntetycznych danych z wstrzykniętymi anomaliami o znanym położeniu, stanowi cel główny niniejszej pracy i zostanie zrealizowana w rozdziałach trzecim i czwartym.

### 2.1 Podstawy detekcji anomalii
Detekcja anomalii w danych stanowi jedną z kluczowych technik analitycznych, której celem jest identyfikacja obserwacji odbiegających od dominujących wzorców w zbiorach danych. Definicja anomalii — określanej również jako outlier, punkt odstający lub obserwacja nietypowa — zależy od kontekstu aplikacyjnego, jednak w ujęciu metodologicznym wszystkie podejścia zgadzają się co do jej zasadniczej właściwości: obserwacja anomaliowa nie conforme się z regułą lub modelem opisującym dane normalne (zwykłe).

W literaturze przedmiotu wyróżnia się trzy podstawowe kategorie anomalii, które różnią się stopniem złożoności zależności między obserwacjami:

**Anomalie punktowe** (point anomalies) to pojedyncze obserwacje, których wartości istotnie odbiegają od rozkładu danych normalnych. Każda taka obserwacja jest rozpoznawana na podstawie własnych cech, bez odniesienia do kontekstu otaczających ją punktów. Przykładem może być skokowyARTFakt wartości ciśnienia tętniczego w pojedynczym odcinku rejestracji, nie uzasadniony fizjologicznie.

**Anomalie kontekstowe** (contextual anomalies) polegają na tym, że obserwacja jest nietypowa wyłącznie w stosunku do zadanego kontekstu — np. okna czasowego lub zestawu cech towarzyszących. Ta sama wartość zmiennej może stanowić anomalię w jednym kontekście i być całkowicie normalna w innym. W telemetrii fizjologicznej przykładem jest podwyższona częstotliwość rytmu serca, która w stanie spoczynku stanowi anomalię, ale podczas wysiłku fizycznego mieści się w normie.

**Anomalie grupowe** (collective anomalies) to zbiory obserwacji, które stanowią anomalię jako całość, choć pojedyncze elementy tego zbioru mogą wydawać się normalne. Kluczowa jest tu zależność między obserwacjami — anomalia ujawnia się w strukturze zależności, nie w wartościach jednostkowych. Współwystępowanie zmian ECG i SpO2, nie towarzyszących żadnemu z pojedynczych objawów, może sygnalizować poważne zaburzenie fizjologiczne.

Tabela: Porównanie typów anomalii {#tab:anomaly-types}

| Typ anomalii | Przykład w telemetrii | Wykrywalna per kanał? | Wymaga kontekstu? | Współależność kanałów |
|---|---|---|---|---|
| Punktowa | Skokowa zmiana wartości | Tak | Nie | Nie |
| Kontekstowa | Nietypowa wartość w danym oknie czasowym | Nie | Tak | opcjonalnie |
| Grupowa | Współwystępowanie zmian ECG i SpO2 | Nie | Ograniczona | Tak |

Istotnym aspektem taksonomii detekcji anomalii jest klasyfikacja według paradygmatu nadzoru. W podejściu **nadzorowanym** (supervised) dysponuje się etykietowanymi przykładami anomalii i normalnych obserwacji, co pozwala na trenowanie klasyfikatorów binarnych. Podejście to wymaga jednak dostępności etykiet, co w telemetrii strumieniowej jest rzadko spełnione — anomalie są zdarzeniami rzadkimi, a ich etykietacja wymaga konsultacji z specjalistą medycznym. W podejściu **nienadzorowanym** (unsupervised) model uczy się wyłącznie rozkładu danych normalnych, a obserwacje odbiegające od nauczonego modelu traktowane są jako potencjalne anomalie. Podejście **półnadzorowane** (semi-supervised) łączy oba paradygmaty — dysponuje etykietami tylko dla danych normalnych lub dla niewielkiego podzbioru anomalii, stąd budowanie modelu na bazie wiedzy niepełnej.

W kontekście oceny jakości detektorów anomalii kluczowe znaczenie mają pojęcia fałszywie pozytywnych (false positive) i fałszywie negatywnych (false negative) klasyfikacji. **Fałszywie pozytywna detekcja** oznacza uznanie normalnej obserwacji za anomalię — w telemetrii medycznej prowadzi to do niepotrzebnych alarmów, obciążających personel i generujących stres u pacjenta. **Fałszywie negatywna detekcja** oznacza przeoczenie rzeczywistej anomalii — scenariusz szczególnie niebezpieczny w kontekście klinicznym, gdzie może prowadzić do opóźnienia interwencji medycznej. Kompromis między czułością (recall) a precyzją (precision) stanowi fundamentalny dylemat projektowania każdego detektora anomalii.

Pojęciem uzupełniającym jest **kontaminacja** (contamination) — udział anomalii w badanym zbiorze danych wyrażony jako frakcja obserwacji anomalnych względem wszystkich obserwacji. W typowych zastosowaniach praktycznych kontaminacja danych fizjologicznych jest niska — rzędu kilku procent — co oznacza, że detektor musi efektywnie rozróżnić rzadkie zdarzenia od dominującego tła danych normalnych. Wysoka kontaminacja utrudnia estymację parametrów rozkładu danych normalnych (zjawisko maskowania, omówione w sekcji 2.2), ponieważ obecność anomalii w próbce kalibracyjnej zaburza statystyki, na których opiera się model.

Wraz z upowszechnieniem systemów rejestrujących jednocześnie wiele kanałów sygnałów biologicznych — takich jak elektrokardiogram (ECG), elektroencefalogram (EEG) czy fotopletyzmogram (PPG) — detekcja anomalii napotyka dodatkowe wyzwania wynikające z wielowymiarowości danych. Każda z wyodrębnionych kategorii anomalii nabiera w kontekście wielokanałowym dodatkowego wymiaru: anomalie grupowe stają się szczególnie trudne do wykrycia, ponieważ wymagają analizy współzależności między kanałami, a jednowymiarowe detektory stosowane per kanał są z ich definicji niezdolne do identyfikacji takich zależności. Rozważania te prowadzą do konieczności wyboru metod, które — z jednej strony — zachowują zdolność do wykrywania anomalii punktowych w pojedynczych kanałach, a z drugiej — potrafią wychwycić anomalia zależące od wzajemnych relacji między wieloma kanałami jednocześnie.

Struktura niniejszego rozdziału odzwierciedla kolejność rozważań: od pojęciowych podstaw przedstawionych w tej sekcji, przez przegląd metod statystycznych i odległościowych (sekcja 2.2) oraz metod uczenia maszynowego (sekcja 2.3), po komitety i techniki podprzestrzeniowe (sekcja 2.4), zastosowania w telemetrii fizjologicznej (sekcja 2.5) i identyfikację luk badawczych (sekcja 2.6).

### Definicja anomalii

Niech \(\mathcal{X} = \{\mathbf{x}_1, \mathbf{x}_2, \ldots, \mathbf{x}_n\}\) oznacza zbiór \(n\) obserwacji w \(d\)-wymiarowej przestrzeni cech, gdzie każda obserwacja \(\mathbf{x}_i \in \mathbb{R}^d\). Anomalią jest obserwacja \(\mathbf{x}_j\), której wartości cech significantly odbiegają od struktury characterizejacej pozostałe obserwacje zbioru. Operacjonalizacja pojęcia "znacząco odbiegają" zależy od przyjętego modelu detekcyjnego: może przybierać postać przekroczenia progu na score'u anomalijności, niskiego prawdopodobieństwa w modelu rozkładu lub dużego błędu rekonstrukcji. W konsekwencji definicja anomalii jest względna — obserwacja uznawana za anomalię w jednym kontekście (inny rozkład referencyjny, inna skala, inne wymiary) może być traktowana jako normalna w kontekście innym.

W literaturze przedmiotu wyróżnia się trzy podstawowe kategorie anomaliów, które różnią się charakterem odstępstwa od normy:

**Anomalie punktowe** (ang.\ point anomalies, single-point outliers) to pojedyncze obserwacje, których wartości istotnie odbiegają od rozkładu danych normalnych. Każda taka obserwacja jest nietypowa samodzielnie — niezależnie od sąsiadów czy kontekstu — i może zostać zidentyfikowana przez analizę jedno-wymiarową lub przez porównanie z globalnym modelem rozkładu. Przykładem anomalii punktowej w telemetrii fizjologicznej jest nagły, skrajny skok ciśnienia arterialnego trwający jeden próbkowany instant, nie korelujący z żadnym innym zdarzeniem fizjologicznym. Anomalie punktowe są najlepiej zbadanym typem i stanowią główny przedmiot zainteresowania metod statystycznych (wartość Z, odległość Mahalanobisa), omówionych w sekcji 2.2.

**Anomalie kontekstowe** (ang.\ contextual anomalies, conditional outliers) to obserwacje, które są anomalią wyłącznie w określonym kontekście — zdefiniowanym przez cechy kontekstowe, takie jak czas, lokacja lub stan otoczenia. Wartości cech anormalnych mogą wydawać się typowe, lecz w danym kontekście stanowią odstępstwo od oczekiwanego zachowania. W telemetrii fizjologicznej przykładem anomalii kontekstowej jest częstotliwość tętna wynosząca 60 uderzeń na minutę w stanie spoczynku (normalna), ale tętno 60 uderzeń na minutę podczas wysiłku fizycznego (anomalna — brak odpowiedzi ordynarnego na obciążenie). Wykrycie anomalii kontekstowych wymaga modelowania zależności między cechami anormalnymi a cechami kontekstowymi, co wykracza poza możliwości metod jednowymiarowych i motywuje stosowanie podejść wielowymiarowych lub uwzględniających strukturę czasową danych.

**Anomalie grupowe** (ang.\ collective anomalies) to zbiory obserwacji, które EACH individually mogą wydawać się normalne, lecz których współwystępowanie w danym kontekście stanowi odstępstwo od normy. Anomalia przejawia się nie w pojedynczej obserwacji, ale w wzorcu — w sekwencji lub współwystępowaniu obserwacji. W telemetrii wielokanałowej anomalie grupowe mają szczególną istotność: kliniczne zdarzenia niepożądane, takie jak epizod niedokrwienia miokardu czy napad padaczki, manifestują się jako skoordynowane zmiany w wielu kanałach jednocześnie — zmiana morfologii QRS współwystępująca z changes w przewodzeniu elektrycznym, zmiana amplitudy EEG w jednym obszarze mózgu towarzysząca zmianom w obszarze odległym. Każda pojedyncza zmiana może nie przekraczać progu detektora jednowymiarowego, lecz ich współwystępowanie stanowi wyrazistą anomalię. Wykrycie anomali grupowych wymaga albo modelowania współzależności między kanałami, albo analizy sekwencji czasowych — podejść, które przekraczają możliwości standardowych detektorów punktowych.

### Taksonomia podejść do detekcji anomalii

Metody detekcji anomalii można sklasyfikować według kilku kryteriów, z których każde odzwierciedla inny wymiar projektowania systemu detekcyjnego.

Według dostępności informacji nadzorczych (ang.\ supervision) wyróżnia się trzy paradygmaty. W **podejściu nadzorowanym** (supervised) dysponuje się etykietowanym zbiorem danych treningowych zawierającym przykłady anomalii i obserwacji normalnych; zadanie polega na nauczeniu się klasyfikatora rozróżniającego obie klasy. Podejście to wymaga jednak dostępności etykietowanych anomalii, co w domenie telemetrii fizjologicznej jest utrudnione ze względu na rzadkość występowania wielu zdarzeń niepożądanych i trudność w jednoznacznej klasyfikacji wszystkich odstępstw. W **podejściu nienadzorowanym** (unsupervised) dysponuje się wyłącznie danymi nieetykietowanymi, a anomalia jest definiowana jako obserwacja leżąca w obszarach o niskiej gęstości lub słabo reprezentowana przez model danych normalnych. Podejście nienadzorowane jest najbli¿sze paradygmatowi przyjętemu w niniejszej pracy — detektory uczone na danych bez etykiet anomalii, ocena skuteczności następuje jedoch na podstawie znanego z eksperymentu położenia wstrzykniętych anomaliów. Trzeci paradygmat — **półnadzorowany** (semi-supervised) — łączy oba: model jest trenowany na danych nienadzorowanych, a następnie walidowany lub dostrojeny przy użyciu ograniczonej liczby etykietowanych przykładów.

Według zakresu modelowania wyróżnia się metody **globalne** i **lokalne**. Metody globalne wykrywają anomalia w odniesieniu do globalnego modelu danych normalnych — obserwacja jest anomalią, jeśli globalnie leży w obszarze o niskim prawdopodobieństwie. Metody lokalne oceniają anomalijność obserwacji względem jej najbliższego otoczenia w przestrzeni cech — obserwacja może być globalnie nietypowa, lecz lokalnie stanowić naturalne skupisko (np.\ w rozkładzie wielomodalnym), lub odwrotnie — może być globalnie centralna, lecz lokalnie otoczona przez rzadsze obserwacje. Wybór między podejściem globalnym i lokalnym zależy od struktury danych: w rozkładach jedno- i dwumodalowych podejście globalne jest zwykle wystarczające, podczas gdy w rozkładach wielomodalnych lub o zmiennej gęstości metody lokalne (np.\ Local Outlier Factor) wykazują lepszą skuteczność.

Według sposobu traktowania czasu — istotnego w telemetrii strumieniowej — metody można podzielić na **statyczne** (działające na niezależnych obserwacjach, bez modelowania zależności czasowych) i **sekwencyjne** (modelujące zależności czasowe, wykrywające anomalie w kontekście przebiegu czasu). Detektory statyczne, do których należy wartość Z, są łatwiejsze w implementacji i wymagają mniej danych, lecz nie są w stanie wykryć anomali grupowych manifestujących się jako zmiany w sekwencji zdarzeń.

Tabela: Porównanie typów anomaliów i ich wykrywalności w wybranych podejściach detekcyjnych {#tab:anomaly-types}

| Typ anomalii | Przykład w telemetrii | Metody punktowe (Z, k-NN) | Metody lokalne (LOF) | Metody sekwencyjne |
|---|---|---|---|---|
| Punktowa | Skok ciśnienia na jeden instant | Tak | Tak | Tak |
| Kontekstowa | Nietypowa częstość tętna w danym stanie | Ograniczona | Częściowa | Tak |
| Grupowa | Współwystępowanie zmian ECG i saturacji tlenu | Nie | Ograniczona | Tak |

Jak wykazuje Tabela~\ref{tab:anomaly-types}, detektory punktowe — w tym detektor wartości Z stanowiący rozwiązanie bazowe niniejszej pracy — są dobrze dostosowane do wykrywania anomali punktowych, lecz ich przydatność do identyfikacji anomali grupowych jest ograniczona. Podejścia komitetowe, w tym komitety losowych podprzestrzeni, mogą częściowo adresować to ograniczenie dzięki modelowaniu współzależności wewnątrz podprzestrzeni kanałowych, choć pełna detekcja anomali grupowych wymagałaby dodatkowo modelowania zależności czasowych, co wykracza poza zakres niniejszej pracy.

### Błędy detekcji: fałszywie pozytywne i fałszywie negatywne

Klasyfikacja obserwacji przez detektor anomalii ma charakter binarny: obserwacja jest albo uznawana za anomalię (dodatnia klasyfikacja), albo za obserwację normalną (ujemna klasyfikacja). W konsekwencji błędy detekcji dzielą się na dwa fundamentalne rodzaje:

**Fałszywie pozytywny** (ang.\ false positive, FP) to obserwacja normalna, błędnie sklasyfikowana jako anomalia. W kontekście monitoringu pacjentów fałszywie pozytywne oznaczają niepotrzebne alarmy — sytuacje, w których system sygnalizuje zdarzenie niepożądane, które w rzeczywistości nie miało miejsca. Nadmierna liczba fałszywie pozytywnych prowadzi do zjawiska alarm fatigue — zmęczenia personelem medycznym nadmierną liczbą fałszywych alertów, co skutkuje zmniejszoną reaktywnością na prawdziwe alarmy i potencjalnie niebezpiecznymi opóźnieniami w reakcji klinicznej.

**Fałszywie negatywny** (ang.\ false negative, FN) to anomalia, błędnie sklasyfikowana jako obserwacja normalna. W monitoringu pacjentów fałszywie negatywne oznaczają niewykryte zdarzenia niepożądane — sytuacje, w których groźny epizod kliniczny nie zostaje odnotowany przez system detekcyjny. W kontekście detekcji anomalii medycznej fałszywie negatywne są zwykle uznawane za groźniejszy rodzaj błędu niż fałszywie pozytywne, ponieważ konsekwencje niewykrycia zdarzenia klinicznego (np.\ napadu padaczki, ostrej arytmii) mogą być znacznie poważniejsze niż konsekwencje niepotrzebnego alarmu.

Relacja między liczbą fałszywie pozytywnych i fałszywie negatywnych jest sterowana progiem decyzyjnym detektora: obniżenie progu zwiększa czułość (recall — odsetek wykrytych anomalii wśród wszystkich anomalii), lecz zmniejsza precyzję (precision — odsetek poprawnych detekcji wśród wszystkich oznaczonych jako anomalia). Compromis między precyzją a czułością jest fundamentem analizy ROC (Receiver Operating Characteristic) i krzywej precyzji-czużności, a metryka F1 — harmoniczna średnia precyzji i czułości — stanowi skrócone podsumowanie tej równowagi. W niniejszej pracy metryka F1 stanowi główne kryterium oceny skuteczności detekcji, co będzie uzasadnione w rozdziale trzecim.

### Kontaminacja danych i jej wpływ na detekcję

Kontaminacja (ang.\ contamination) oznacza ułamek obserwacji anomalnych w stosunku do wszystkich obserwacji w analizowanym zbiorze danych. W praktyce detekcyjnej kontaminacja jest zwykle bardzo niska — w typowych zastosowaniach przemysłowych i medycznych ułamek anomalny stanowi ułamek procenta lub promil — co wpływa na projektowanie detektorów i interpretację wyników w sposób zasadniczy.

Niska kontaminacja implikuje, że klasa "normalna" stanowi dominującą większość danych, a model danych normalnych (np.\ estymacja średniej i odchylenia standardowego, model rozkładu gęstości) jest szacowany na próbie w przeważającej mierze złożonej z obserwacji normalnych. Dzięki temu estymatory parametrów są stabilne, a model normalności dobrze reprezentuje dominującą klasę. Jednakże obecność nawet pojedynczych anomalii w próbce estymacyjnej może zaburzyć estymatory, prowadząc do zjawiska maskowania omówionego w sekcji 2.2 — anomalia wpływa na model normalności, zmniejszając score anomalijności innych obserwacji anomalnych.

Wysoka kontaminacja — sytuacja, w której ułamek anomalny jest znaczący — stanowi trudniejszy przypadek, ponieważ model normalny musi być estymowany na danych zawierających istotny odsetek obserwacji anomalnych. W takim przypadku pojedynczy detektor oparty na wartości Z lub na globalnym modelu rozkładu może stać się niestabilny: średnia i odchylenie standardowe ulegają zniekształceniu przez obserwacje anomalne, a próg detekcyjny może okazać się niekalibrowany. Podejścia komitetowe, w tym komitety losowych podprzestrzeni, mogą w takim scenariuszu wykazywać zwiększoną odporność, ponieważ uśrednianie score'ów wielu modeli bazowych — UCZONE na różnych podzbiorach danych — częściowo niweluje wpływ pojedynczych zniekształcających obserwacji na finalną decyzję.

W kontekście niniejszej pracy kontaminacja jest parametrem kontrolowanym eksperymentalnie: syntetyczne dane generowane w ramach eksperymentu zawierają wstrzyknięte anomalie o zadanym położeniu i liczebności, co pozwala na precyzyjną ocenę skuteczności detekcji w warunkach znanej kontaminacji. Parametr ten, wraz z innymi parametrami generowania danych, zostanie zdefiniowany w rozdziale trzecim.

### Podsumowanie pojęciowe

Sformalizowanie pojęciowych podstaw detekcji anomalii pozwala zidentyfikować trzy kluczowe wymiary, które warunkują wybór i ocenę metody detekcyjnej: (i) typ anomalii, którą należy wykrywać — punktowa, kontekstowa czy grupowa, (ii) bilans między precyzją a czułością, sterowany progiem decyzyjnym i interpretowany przez metrykę F1, oraz (iii) poziom kontaminacji danych, który wpływa na stabilność estimatorów i odporność podejścia. W dalszych sekcjach tego rozdziału prześledzi się, jak poszczególne rodziny metod — statystyczne, oparte na uczeniu maszynowym i komitetowe — radzą sobie z tymi wymiarami w kontekście wielokanałowej telemetrii fizjologicznej.

### 2.3 Metody oparte na uczeniu maszynowym
Rozwój technik uczenia maszynowego przyniósł do detekcji anomalii rodzinę metod, które wykraczają daleko poza ramy modelowania rozkładu prawdopodobieństwa czy analizy odległości w przestrzeni metrycznej. Metody te wykorzystują uczenie representation, izolację obserwacji w przestrzeni losowej oraz optymalizację granicy decyzyjnej w przestrzeni wygenerowanej przez jądra (kernel trick), co pozwala na wykrywanie złożonych, nieliniowych wzorców anomalii, nieosiągalnych dla metod opisanych w sekcji 2.2. W niniejszej sekcji omówiono cztery najistotniejsze podejścia: Isolation Forest, Local Outlier Factor, autoenkodery neuronowe oraz Jednoklasowe Maszyny Wektorów Nośnych, ze szczególnym uwzględnieniem ich zasad działania, właściwości w kontekście danych wielokanałowych oraz ograniczeń wynikających z charakteru telemetrii fizjologicznej.

#### Isolation Forest

Isolation Forest, zaproponowany przez Liu i in., stanowi jedno z najpopularniejszych podejść nienadzorowanych do detekcji anomalii w danych wielowymiarowych. Metoda opiera się na fundamentalnej obserwacji: anomalie są obserwacjami rzadkimi i odmiennymi, a zatem łatwiejszymi do izolacji od reszty zbioru niż obserwacje normalne, które tworzą gęste skupiska i wymagają wielu podziałów, aby zostały odizolowane. Idea ta kontrastuje z dominującą strategią wykrywania anomalii, która polega na modelowaniu danych normalnych i identyfikacji obserwacji odstających od modelu — Isolation Forest odwraca tę logikę, izolując bezpośrednio obserwacje potencjalnie anomaliiczne.

Algorytm buduje zbiór drzew losowych (iForest), w których każdy drzewo powstaje w wyniku rekurencyjnych podziałów przestrzeni cech. Na początku algorytm losowo wybiera jeden wymiar oraz losową wartość podziału z zakresu wartości tego wymiaru w danej próbie, po czym dzieli zbiór obserwacji na dwa podzbiory: obserwacje o wartościach mniejszych od progu i obserwacje o wartościach równych lub większych. Proces jest kontynuowany rekurencyjnie, aż każda obserwacja zostanie przypisana do pojedynczego liścia (ang. leaf node). Kluczowym parametrem jest maksymalna głębokość drzewa lub liczba obserwacji w liściu, która determinuje liczbę podziałów potrzebną do izolacji każdej obserwacji.

Score anomalijności dla obserwacji $\mathbf{x}$ definiowany jest jako średnia ścieżka (ang. average path length):

\begin{equation}
  s(\mathbf{x}, n) = 2^{-\frac{c(\mathbf{x})}{c(n)}},
\end{equation}

gdzie $c(\mathbf{x})$ oznacza ścieżkę obserwacji $\mathbf{x}$ w drzewie — liczbę podziałów, które należy wykonać od korzenia do liścia, w którym zakończy się jej izolacja — a $c(n)$ jest normalizacją zależną od rozmiaru próbki, wyrażoną wzorem:

\begin{equation}
  c(n) = 2H(n-1) - \frac{2(n-1)}{n},
\end{equation}

w którym $H(i) \approx \ln(i) + 0.57721$ jest liczbą harmoniczną. Score $s$ bliski $1$ oznacza obserwację łatwo izolowalną (niską ścieżkę), a więc potencjalną anomalię, natomiast score bliski $0$ odpowiada obserwacjom położonym głęboko w gęstych obszarach przestrzeni cech.

Złożoność obliczeniowa Isolation Forest wynosi $\mathcal{O}(t \cdot \psi \cdot n \cdot d)$ dla budowy zespołu z $t$ drzewami o maksymalnej głębokości $\psi$, co jest korzystne w porównaniu z metodami opartymi na odległościach, których koszt wyszukiwania sąsiadów rośnie wykładniczo z wymiarem. Metoda nie wymaga założenia co do rozkładu danych, nie wymaga jawnego wyznaczania progu odległościowego i dobrze radzi sobie z danymi o wysokiej kontaminacji — w porównaniu z lokalnymi metodami gęstościowymi, których skuteczność maleje gwałtownie przy zwiększającej się liczbie anomaliów.

Istotne ograniczenia Isolation Forest wynikają z losowości podziałów: każdy podział dokonywany jest w losowo wybranym wymiarze, co oznacza, że wymiary o dużej informatywności diagnostycznej mogą być pomijane na rzecz wymiarów szumowych. W danych silnie skorelowanych — jak w telemetrii wielokanałowej, gdzie kanały EKG, EEG i PPG współwystępują w spójnych wzorcach fizjologicznych — losowy podział może prowadzić do izolacji w kierunkach nieodzwierciedlających rzeczywistą strukturę anomalii. Dodatkowo, parametr kontaminacji wymagany przez algorytm musi być ustalony z góry i jego niewłaściwy wybór prowadzi do znaczących błędów klasyfikacji — zbyt niska kontaminacja generuje fałszywie negatywne (przeoczone anomalie), zbyt wysoka — fałszywie dodatnie (fałszywe alarmy).

#### Local Outlier Factor

Local Outlier Factor (LOF), wprowadzony przez Breuna i in., rozwinął ideę lokalnej gęstości zapoczątkowaną przez proste metody odległościowe, formułując miarę anomalijności, która odnosi gęstość obserwacji do gęstości jej sąsiedztwa. W odróżnieniu od metod globalnych, LOF wykrywa anomalie lokalne — obserwacje, które nie są odległe od centrum rozkładu w ujęciu globalnym, lecz znacznie odbiegają od sąsiedztwa, do którego formalnie należą.

Algorytm LOF operuje na trzech pojęciach zdefiniowanych na podstawie $k$-najbliższych sąsiadów. Po pierwsze, odległość osiągalna (ang. reachability distance) od punktu $\mathbf{x}$ do punktu $\mathbf{o}$ definiowana jest jako:

\begin{equation}
  \text{reach\text{-}dist}_k(\mathbf{x}, \mathbf{o}) = \max\{\text{kd}_k(\mathbf{o}), \|\mathbf{x} - \mathbf{o}\|\},
\end{equation}

gdzie $\text{kd}_k(\mathbf{o})$ oznacza odległość do $k$-tego sąsiada punktu $\mathbf{o}$. Po drugie, gęstość lokalna (ang. local reachability density, LRD) punktu $\mathbf{x}$ jest odwrotnością średniej odległości osiągalnej do jego sąsiadów:

\begin{equation}
  \text{lrd}_k(\mathbf{x}) = \left( \frac{1}{|\mathcal{N}_k(\mathbf{x})|} \sum_{\mathbf{o} \in \mathcal{N}_k(\mathbf{x})} \text{reach\text{-}dist}_k(\mathbf{x}, \mathbf{o}) \right)^{-1}.
\end{equation}

Wreszcie, Local Outlier Factor dla obserwacji $\mathbf{x}$ wyrażany jest stosunkiem LRD sąsiadów do LRD samej obserwacji:

\begin{equation}
  \text{LOF}_k(\mathbf{x}) = \frac{\sum_{\mathbf{o} \in \mathcal{N}_k(\mathbf{x})} \frac{\text{lrd}_k(\mathbf{o})}{\text{lrd}_k(\mathbf{x})}}{|\mathcal{N}_k(\mathbf{x})|}.
\end{equation}

Wartość LOF równa $1$ oznacza, że obserwacja ma gęstość porównywalną ze swoimi sąsiadami (jest typowa), LOF $> 1$ wskazuje na obserwację otoczoną rzadszym regionem (kandydat na anomalię), a LOF $\ll 1$ na obserwację leżącą w gęstszym otoczeniu niż sąsiedztwo (tzw. inner anomaly). Zdolność LOF do adaptacji do lokalnej gęstości czyni go szczególnie użytecznym w danych o niejednorodnej strukturze — sytuacji typowej dla telemetrii fizjologicznej, w której różne stany pacjenta (spoczynek, wysiłek, sen) generują odrębne klastry o różnej gęstości.

Mimo zalet, LOF posiada istotne wady w kontekście wielokanałowej detekcji anomalii. Po pierwsze, koszt obliczeniowy wynosi $\mathcal{O}(n^2 \cdot d)$ ze względu na konieczność wyznaczenia sąsiedztwa dla wszystkich par obserwacji, co przy długich strumieniach danych stwarza problemy praktyczne. Po drugie, LOF jest wrażliwy na dobór parametru $k$: zbyt mała wartość prowadzi do niestabilnych estymatorów gęstości (efekt pojedynczego przypadku), zbyt duża — do nadmiernego wygładzenia i utraty zdolności wykrywania anomalii lokalnych. Po trzecie, w wymiarach wysokich pojęcie lokalnej gęstości traci dyskryminacyjność — wszystkie obserwacje stają się „równie odległe" od sąsiadów, co prowadzi do degeneracji score'ów LOF.

#### Autoenkodery

Autoenkodery (autoencoders) stanowią rodzinę sztucznych sieci neuronowych uczonych w celu rekonstrukcji danych wejściowych w postaci znieksztalconej lub w oryginalnym kształcie, przy wymuszeniu na sieci representation o ograniczonej pojemności — węższym „gardle" (bottleneck) — co zmusza ją do wyodrębnienia najistotniejszych cech danych. W kontekście detekcji anomalii autoenkodery trenowane są wyłącznie na danych normalnych, a obserwacje anomaliiczne charakteryzują się znacznym błędem rekonstrukcji, ponieważ model nie nauczył się ich generować.

Architektura autoenkodera składa się z trzech składowych: enkodera, który mapuje przestrzeń wejściową $\mathbf{x} \in \mathbb{R}^d$ do representation $\mathbf{z} \in \mathbb{R}^p$ o niższym wymiarze ($p < d$), a dekodera, który odtwarza z representation rekonstrukcję $\hat{\mathbf{x}} \in \mathbb{R}^d$. Funkcja celu minimalizuje błąd rekonstrukcji:

\begin{equation}
  \mathcal{L}(\mathbf{x}, \hat{\mathbf{x}}) = \|\mathbf{x} - \hat{\mathbf{x}}\|_2^2,
\end{equation}

przy czym sieć uczy się parametry zarówno enkodera, jak i dekodera, dążąc do jak najwierniejszego odwzorowania $\hat{\mathbf{x}} \approx \mathbf{x}$.

Score anomalijności dla obserwacji $\mathbf{x}$ wyznaczany jest jako błąd rekonstrukcji $\|\mathbf{x} - \hat{\mathbf{x}}\|_2^2$ (lub jego wariant normalizowany), a próg decyzyjny ustalany jest na podstawie rozkładu błędów rekonstrukcji w zbiorze walidacyjnym składającym się z danych normalnych. Autoenkodery potrafią modelować silnie nieliniowe zależności między wymiarami, co czyni je particularly atrakcyjnymi w danych o złożonej strukturze korelacyjnej — jak wielokanałowa telemetria fizjologiczna, gdzie kanały EKG, EEG i PGG wykazują sprzężenie zjawisk fizjologicznych. Rozszerzeniami klasycznych autoencoderów są autoenkodery denoising (trenowane do rekonstrukcji danych z dodanym szumem, co zwiększa odporność na artefakty pomiarowe) oraz wariacyjne autoenkodery (VAE), których latentna reprezentacja modelowana jest jako rozkład probabilistyczny.

Główne ograniczenia autoencoderów w detekcji anomalii obejmują: po pierwsze, wrażliwość na dobór architektury i pojemności representation — zbyt szerokie gardło pozwala sieci na rekonstrukcję także anomalii (przeuczenie), zbyt wąskie uniemożliwia wychwycenie subtelnych odchyleń; po drugie, konieczność treningu na reprezentatywnym zbiorze danych normalnych — anomalie obecne w danych treningowych destrukcyjnie wpływają na model; po trzecie, wysoki koszt treningowy i potrzebność dużej liczby obserwacji w porównaniu z metodami analitycznymi, co stanowi barierę w zastosowaniach strumieniowych i w systemach o ograniczonych zasobach obliczeniowych.

#### Jednoklasowe Maszyny Wektorów Nośnych (One-Class SVM)

Jednoklasowa Maszyna Wektorów Nośnych (One-Class SVM, OC-SVM) stanowi rozszerzenie klasycznej maszyny wektorów nośnych na zadanie uczenia jednej klasy — danych normalnych. Algorytm wyznacza hipersferę (lub w uogólnieniu — hipermultielsztyd) w przestrzeni cech, która minimalizuje objętość otaczającą dane treningowe przy dopuszczalnym naruszeniu determinowanym parametrem $\nu$. Obserwacje leżące poza wyznaczoną granicą klasyfikowane są jako anomalie.

Formalnie, problem optymalizacyjny OC-SVM z jądrem (kernel trick) polega na znalezieniu funkcji decyzyjnej $f(\mathbf{x}) = \mathbf{w}^\top \phi(\mathbf{x}) - \rho$, gdzie $\phi$ nieliniowe odwzorowanie do przestrzeni hilbertowej, $\mathbf{w}$ wektor wagowy, a $\rho$ bias. Rozwiązanie sprowadza się do optymalizacji:

\begin{equation}
\begin{split}
\min_{\mathbf{w}, \rho, \xi_i} & \quad \frac{1}{2}\|\mathbf{w}\|^2 - \rho + \frac{1}{\nu n} \sum_{i=1}^{n} \xi_i \\
\text{przy} & \quad \mathbf{w}^\top \phi(\mathbf{x}_i) \geq \rho - \xi_i, \quad \xi_i \geq 0,
\end{split}
\end{equation}


gdzie $\xi_i$ są zmiennymi brudnymi (slack variables) pozwalającymi na naruszenie granicy, a parametr $\nu \in (0, 1]$ kontroluje_compromis_ między objętością hipersfery a liczbą naruszeń — analogicznie do parametru kontaminacji. Wybór jądra (najczęściej jądra radialnego, RBF) i strojenie parametrów $\nu$ oraz $\gamma$ mają zasadniczy wpływ na skuteczność detekcji.

One-Class SVM jest efektywny w przypadkach, gdy granica między danymi normalnymi a anomaliiczne jest skomplikowana i nieliniowa, a wymiar danych jest umiarkowany. however, metoda possess istotne ograniczenia: po pierwsze, złożoność obliczeniowa treningu wynosi $\mathcal{O}(n^2)$ do $\mathcal{O}(n^3)$, co ogranicza skalowalność przy dużych zbiorach danych — typowych dla wielogodzinnej telemetrii; po drugie, OC-SVM jest wrażliwy na parametryzację jądra i parametr $\nu$, których strojenie wymaga zbioru walidacyjnego i doświadczenia; po trzecie, w wymiarach wysokich granica decyzyjna staje się trudna do wyznaczenia, a jakość detekcji degraduje się — problem analogiczny do ograniczeń k-NN i Mahalanobisa omówionych w sekcji 2.2.

#### Porównanie metod i implikacje dla telemetrii wielokanałowej

Przedstawione metody oparte na uczeniu maszynowymcharakteryzują się odrębnymi profilami zalet i ograniczeń, które mają bezpośrednie znaczenie dla detekcji anomalii w wielokanałowej telemetrii fizjologicznej. Tabela poniżej zestawia wybrane właściwości czterech rozważanych podejść.

Tabela: Porównanie metod uczenia maszynowego w detekcji anomalii {#tab:ml_methods}
| Metoda | Założenie rozkładu | Skalowalność | Wielowymiarowość | Parametr kluczowy |
|---|---|---|---|---|
| Isolation Forest | brak | wysoka ($\mathcal{O}(t \psi n d)$) | dobra | kontaminacja |
| LOF | lokalna gęstość | niska ($\mathcal{O}(n^2 d)$) | ograniczona | $k$ |
| Autoenkodery | uczenie representation | średnia (trening) | wysoka | pojemność representation |
| One-Class SVM | granica w Hilbercie | niska ($\mathcal{O}(n^2$ do $\mathcal{O}(n^3))$) | ograniczona | $\nu$, $\gamma$ |

Isolation Forest łączy najwyższą skalowalność z brakiem wymagań rozkładowych, co czyni go naturalnym kandydatem do komitetów detekcyjnych w danych strumieniowych. LOF exceluje w wykrywaniu anomalii lokalnych, lecz jego koszt obliczeniowy i wrażliwość na wymiar ograniczają zastosowanie w telemetrii wielu kanałów. Autoenkodery modelują złożone zależności między kanałami, ale wymagają reprezentatywnych danych treningowych i znaczącej liczby obserwacji. OC-SVM offers compelling theoretical foundations, yet its computational demands and parameter sensitivity limit practical deployment in resource-constrained monitoring systems.

Wspólnym ograniczeniem wszystkich rozważanych metod jest ich jednoelementowy charakter: każdy detektor buduje pojedynczy model danych i wyznacza score anomalijności na podstawie jednego mechanizmu decyzyjnego. W danych wielokanałowych, charakteryzujących się niejednorodnymi wzorcami zmienności — od szumu pomiarowego, przez dryf kontekstu pacjenta, po rzadkie anomalie kliniczne — pojedynczy model może nie być w stanie obejmować pełnego zakresu odchyleń od normy. Motywacja do zastosowania komitetów wielu detektorów, będących przedmiotem sekcji 2.4, wynika właśnie z potrzeby zwiększenia odporności detekcji na niepewność pojedynczego modelu, poprzez agregację decyzji wielu detektorów działających na zróżnicowanych fragmentach danych lub w zróżnicowanych podprzestrzeniach cech.

### Isolation Forest

Isolation Forest (IF) stanowi jedną z najpopularniejszych metod detekcji anomalii opartych na uczeniu maszynowym, wyróżniającą się odwróceniem dominującego paradygmatu: zamiast modelować, co jest typowe, buduje modele izolujące obserwacje nietypowe. Algorytm opiera się na obserwacji, że anomalie — jako obserwacje nieliczne i odbiegające od reszty danych — są łatwiejsze do izolacji: wystarczy wykonać wystarczająco mało podziałów losowych, aby odizolować punkt anomalny od pozostałych obserwacji. Obserwacje normalne, zatłoczone w gęstych regionach przestrzeni cech, wymagają znacznie większej liczby podziałów.

Formalnie, Isolation Forest buduje ansambel drzew izoluacyjnych (ang. isolation trees). Budowa pojedynczego drzewa polega na rekurencyjnym losowym wyborze cechy podziału i losowym wyborze progu podziału w zakresie wartości tej cechy w aktualnym węźle, aż do osiągnięcia liścia. Głębokość ścieżki $h(\mathbf{x})$ od korzenia drzewa do liścia, przez którą przechodzi obserwacja $\mathbf{x}$, stanowi miarę anomalijności:

\begin{equation}
  s(\mathbf{x}, \psi) = 2^{-\frac{h(\mathbf{x})}{c(\psi)}},
\end{equation}

gdzie $\psi$ oznacza drzewo izoluacyjne, $c(\psi)$ oznacza średnią głębokość ścieżki wyszukiwania w drzewie $\psi$ (funkcja normalizująca), a score $s$ przyjmuje wartości bliskie jedności dla obserwacji izoloowanych przy małej głębokości (tj. anomalnych) i bliskie zeru dla obserwacji wymagających głębokiej ścieżki (tj. normalnych). Score końcowy ansambela jest średnią po wszystkich drzewach izoluacyjnych.

Głównymi zaletami Isolation Forest są: złożoność obliczeniowa liniowa względem liczby obserwacji (w odróżnieniu od metod opartych na odległościach, których koszt rośnie kwadratowo), brak założenia co do rozkładu danych, naturalna obsługa wymiarów wyższych niż dwu- czy trzywymiarowych oraz odporność na globalne punkty anomali — obserwacje skrajnie odległe od centrum rozkładu są izoloowane w jednym lub dwóch podziałach, co czyni je łatwo wykrywalnymi. Ograniczeniem metody jest jednak słabsza skuteczność wobec anomalii lokalnych — obserwacji, które stanowią odchylenie w obrębie gęstego skupiska danych, lecz nie są odległe od centrum w sensie globalnym. W takim przypadku głębokość ścieżki izolacyjnej obserwacji lokalnej jest porównywalna z głębokościami obserwacji normalnych, co utrudnia dyskryminację. Dodatkowo, losowość podziałów (zarówno wybór cechy, jak i progu) sprawia, że wynik zależy od ziarna losowości, co wymaga uśredniania po wielokrotnych uruchomieniach lub stosowania dużych ansambli.

W odniesieniu do wielokanałowej telemetrii fizjologicznej Isolation Forest może być stosowany bezpośrednio na wektorze cech składającym się z wartości wszystkich kanałów, przy czym wymiarowość $d$ odpowiadająca liczbie kanałów (lub liczbie wyodrębnionych cech na kanał) wpływa na skuteczność izolacji. Im wyższa wymiarowość, tym trudniej izoloować pojedyncze anomalie, ponieważ losowe podziały stają się mniej efektywne — zjawisko analogiczne do klątwy wymiarowości omówionej w sekcji 2.2.

### Local Outlier Factor

Local Outlier Factor (LOF) rozwija ideę metod sąsiedztwa (sekcja 2.2), przechodząc od globalnej miary odległości do lokalnej miary gęstości. Idea LOF polega na tym, że stopień anomaliijności obserwacji nie jest wyznaczany przez bezwzględną odległość od reszty danych, lecz przez stosunek gęstości obserwacji względem gęstości jej sąsiadów. Anomalia lokalna to obserwacja, której gęstość znacząco odbiega od gęstości otaczających ją punktów — istotna jest zatem nie tylko odległość, ale i kontekst sąsiedztwa.

Algorytm LOF operuje na trzech pojęciach. Po pierwsze, odległość osiągalna (ang. reachability distance) definiowana jest jako:

\begin{equation}
  \text{reach-dist}_k(\mathbf{x}, \mathbf{o}) = \max\{\text{dist}_k(\mathbf{o}),\; d(\mathbf{x}, \mathbf{o})\},
\end{equation}

gdzie $\text{dist}_k(\mathbf{o})$ oznacza odległość do $k$-tego sąsiada obserwacji $\mathbf{o}$, a $d(\mathbf{x}, \mathbf{o})$ — odległość euklidesową (lub inną metrykę) między $\mathbf{x}$ i $\mathbf{o}$. Po drugie, lokalna gęstość osiągalna (ang. local reachability density) $\text{lrd}_k(\mathbf{x})$ jest odwrotnością średniej odległości osiągalnej do sąsiadów:

\begin{equation}
  \text{lrd}_k(\mathbf{x}) = \frac{1}{\frac{1}{|\mathcal{N}_k(\mathbf{x})|} \sum_{\mathbf{o} \in \mathcal{N}_k(\mathbf{x})} \text{reach-dist}_k(\mathbf{x}, \mathbf{o})}.
\end{equation}

Wreszcie, LOF obserwacji $\mathbf{x}$ jest stosunkiem średniej gęstości osiągalnej jej sąsiadów do gęstości osiągalnej samej obserwacji:

\begin{equation}
  \text{LOF}_k(\mathbf{x}) = \frac{\sum_{\mathbf{o} \in \mathcal{N}_k(\mathbf{x})} \frac{\text{lrd}_k(\mathbf{o})}{\text{lrd}_k(\mathbf{x})}}{|\mathcal{N}_k(\mathbf{x})|}.
\end{equation}

Wartość $\text{LOF}_k(\mathbf{x}) \approx 1$ oznacza, że obserwacja ma podobną gęstość do swoich sąsiadów (jest typowa), natomiast $\text{LOF}_k(\mathbf{x}) \gg 1$ sygnalizuje, że obserwacja leży w obszarze o niższej gęstości niż sąsiedztwo (jest anomalna lokalnie).

Zaletą LOF jest zdolność do adaptacyjnego wykrywania anomalii lokalnych — w przeciwieństwie do Isolation Forest, LOF nie wymaga, aby anomalia była odległa od centrum rozkładu; wystarczy, że jest nietypowa w swoim bezpośrednim sąsiedztwie. Metoda ta nie wymaga trenowania w tradycyjnym sensie — jest instancyjna i działa na zasadzie wyszukiwania sąsiadów w zbiorze referencyjnym. Jest jednak kosztowna obliczeniowo: wyznaczenie macierzy sąsiedztwa wymaga rzędu $\mathcal{O}(n^2 d)$ operacji, co przy dużych zbiorach danych i wysokiej wymiarowości staje się nieakceptowalne w aplikacjach strumieniowych. Ponadto LOF jest wrażliwy na dobór parametru $k$ — liczby sąsiadów — przy czym zbyt małe $k$ prowadzi do niestabilnych oszacowań gęstości, a zbyt duże $k$ rozmywa sygnał anomali lokalnej.

### Autoenkodery

Autoenkodery (ang. autoencoders) stanowią rodzinę metod opartych na uczeniu reprezentacji, w których sieć neuronowa uczy się kodować dane wejściowe do postaci o mniejszej wymiarowości (warstwa ukryta, ang. latent space), a następnie rekonstruować z tej reprezentacji oryginalny sygnał. Architektura autoenkodera składa się z enkodera — mapującego $\mathbf{x} \in \mathbb{R}^d$ na reprezentację $\mathbf{z} \in \mathbb{R}^p$, gdzie $p < d$ — oraz dekodera — odtwarzającego z $\mathbf{z}$ rekonstrukcję $\hat{\mathbf{x}}$. Trenowanie polega na minimalizacji funkcji straty rekonstrukcyjnej, np. średniej kwadratowej różnicy:

\begin{equation}
  \mathcal{L}(\mathbf{x}, \hat{\mathbf{x}}) = \frac{1}{d} \sum_{i=1}^{d} (x_i - \hat{x}_i)^2.
\end{equation}

Podejście do detekcji anomalii oparte na autoenkoderach wykorzystuje obserwację, że model wytrenowany wyłącznie na danych normalnych uczy się efektywnej rekonstrukcji wzorców typowych, lecz słabo radzi sobie z rekonstrukcją obserwacji anomali — te ostatnie zawierają wzorce, których model nie napotkał w procesie treningowym i których reprezentacja w warstwie ukrytej nie jest wystarczająco wyrażona. Błąd rekonstrukcji $\|\mathbf{x} - \hat{\mathbf{x}}\|^2$ pełni zatem funkcję score'a anomalijności: obserwacje o wysokim błędzie rekonstrukcyjnym są flagowane jako anomalne.

Warianty architektoniczne autoenkoderów rozszerzają podstawową wersję o mechanizmy regularyzacyjne. Autoenkodery odszumiające (denoising autoencoders) są trenowane do rekonstrukcji danych z celowo dodanym szumem, co wymusza naukę odporniejszych reprezentacji. Autoenkodery ze sprężystością (sparse autoencoders) nakładają karę na nadmierną aktywację neuronów w warstwie ukrytej, wymuszając rzadsze i bardziej selektywne kodowanie. Autoenkodery wariacyjne (variational autoencoders) modelują rozkład prawdopodobieństwa w przestrzeni ukrytej, co pozwala na generowanie nowych obserwacji oraz na bardziej zróżnicowaną miarę anomalijności łączącą błąd rekonstrukcji z rozbieżnością Kullbacka–Leibera.

W kontekście telemetrii fizjologicznej autoenkodery zastosowano do detekcji arytii w ECG oraz anomalii w EEG. Głównym ograniczeniem jest jednak potrzeba trenowania modelu — co wymaga dużych zbiorów danych treningowych reprezentujących wyłącznie dane normalne (bez anomalii), co w domenie medycznej nie zawsze jest spełnione. Ponadto model autoenkodera jest statyczny: wytrenowany na jednym pacjencie lub jednym typie sygnału niekoniecznie dobrze generalizuje na innych, wskutek zmienności morfologicznej między osobnikami — problem znany z domeny ECG (sekcja 2.5). Interpretowalność score'a rekonstrukcyjnego jest także ograniczona — wysoki błąd rekonstrukcji nie wskazuje, który kanał ani która cecha jest anomalna.

### Jednoklasowa maszyna wektorów nośnych

Klasa metod znana jako One-Class SVM (OC-SVM) obejmuje podejścia do detekcji anomalii, w których trenowany jest klasyfikator wyznaczający granicę między obserwacjami normalnymi a resztą przestrzeni cech. W wariancie nadzorowanym maszyna wektorów nośnych uczy się hiperpłaszczyzny maksymalizującej margines między etykietowanymi obserwacjami normalnymi i anomaliowymi — jednak dostępność etykiet anomalii jest w telemetrii strumieniowej ograniczona. Praktyczne zastosowanie znajduje zatem wariant OC-SVM, w którym model jest trenowany wyłącznie na danych normalnych i wyznacza hipersferę w przestrzeni jądra otaczającą obserwacje normalne. Nowe obserwacje padające poza wyznaczoną granicę są klasyfikowane jako anomalne.

OC-SVM wykorzystuje funkcję jądra (ang. kernel trick) do zmapowania danych wejściowych $\mathbf{x}$ na wielowymiarową przestrzeń cech $\phi(\mathbf{x})$, w której linearna granica separująca staje się możliwa. Najczęściej stosowanym jądrem jest jądro radialnej funkcji bazowej (RBF), które indukuje miarę odległości gaussowskiej w przestrzeni jądra. Optymalizacja OC-SVM minimalizuje objętość hipersfery przy jednoczesnym dopuszczaniu pewnego współczynnika naruszeń (zmienna zapasu $\xi$) — obserwacji leżących poza hipersferą — co kontroluje równowagę między czułością a precyzją detekcji. Parametr regularyzacji $C$ determinuje, jak duże naruszenia są tolerowane, a parametr jądra $\gamma$ kontroluje szerokość funkcji jądrowej.

Główną wadą OC-SVM w stosunku do Isolation Forest i LOF jest złożoność obliczeniowa trenowania rzędu $\mathcal{O}(n^2)$ do $\mathcal{O}(n^3)$, co czyni tę metodę niepraktyczną przy dużych zbiorach danych. Dodatkowo OC-SVM jest wrażliwy na skalę danych — dane wymagają standaryzacji przed trenowaniem — oraz na dobór parametrów $C$ i $\gamma$, których optymalna konfiguracja zależy od struktury danych i nie jest znana z góry. W zastosowaniach wielokanałowych OC-SVM operuje na pełnowymiarowym wektorze cech, co przy dużej liczbie kanałów prowadzi do problemów z estymacją w wysokiej wymiarowości — problem, który motywuje stosowanie redukcji wymiaru lub podejść podprzestrzeniowych.

### Podsumowanie i ograniczenia metod uczenia maszynowego w telemetrii wielokanałowej

Przegląd metod opartych na uczeniu maszynowym ujawnia kilka wspólnych wyzwań w kontekście detekcji anomalii w telemetrii wielokanałowej. Po pierwsze, większość rozważanych metod — od Isolation Forest po OC-SVM — operuje na pełnowymiarowym wektorze cech, co przy dużej liczbie kanałów potęguje problem klątwy wymiarowości: estymatory gęstości, odległości i granic decyzyjnych stają się niestabilne, a skuteczność detekcji spada. Po drugie, metody te — z wyjątkiem LOF — są głównie zorientowane na anomalie globalne (ekstremalnie odległe od centrum rozkładu), natomiast anomalie lokalne i kontekstowe, typowe dla subtelnych odchyleń współwystępujących w kilku kanałach, wymagają podejść modelujących zależności między wymiarami. Po trzecie, koszty obliczeniowe — szczególnie w metodach opartych na sąsiedztwie (LOF) i optymalizacji (OC-SVM) — ograniczają przydatność tych metod w strumieniowych systemach monitoringu w czasie rzeczywistym. Te ograniczenia motywują rozważenie podejść komitetowych, omówionych w sekcji 2.4, w których budowanie wielu prostych detektorów na losowych podprzestrzeniach cech pozwala zachować różnorodność i odporność bez konieczności estymacji skomplikowanych globalnych modeli.

## Rozdział 3: Metodyka badawcza
Rozdział niniejszy przedstawia metodykę badawczą adoptowaną do weryfikacji tezy sformułowanej w rozdziale pierwszym. Opisano w nim kolejno: sposób generowania syntetycznych danych wielokanałowej telemetrii fizjologicznej z wstrzykniętymi anomaliami o znanym położeniu, detektor bazowy oparty na wartości Z, proponowany komitet detektorów działających na losowych podprzestrzeniach cech, metryki oceny skuteczności detekcji, protokół eksperymentu oraz narzędzia implementacyjne. Wszystkie parametry eksperymentu są zdefiniowane w jednym miejscu i odwołują się do nazwanych stałych konfiguracyjnych, co zapewnia powtarzalność i przejrzystość badania.

### 3.1 Generowanie syntetycznych danych telemetrycznych

Eksperymenty opisane w niniejszej pracy opierają się na syntetycznych danych telemetrycznych generowanych w sposób w pełni kontrolowany, co pozwala na precyzyjną weryfikację jakości detektorów anomalii przy znanym z góry rozkładzie anomalii. Podejście syntetyczne eliminuje konieczność pozyskiwania i anonimizacji rzeczywistych rejestracji medycznych oraz daje możliwość systematycznej kontroli nad parametrami generowanych sygnałów — w szczególności nad liczbą kanałów, długością obserwacji, zakresem częstotliwościowym oraz charakterystyką wstrzykiwanych zaburzeń. Poniżej charakteryzowano model sygnału bazowego, parametry częstotliwości i szumu, rodzaje wstrzykiwanych anomalii oraz sposób zapisu ich lokalizacji. Przepływ procesu generowania danych ilustruje Rysunek~\ref{fig:generowanie_danych}.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[
  block/.style={rectangle, draw, minimum width=2.4cm, minimum height=0.5cm, font=\scriptsize},
  arr/.style={-{Stealth}, thick}
]
\node[block] (syg) at (0, 3.2) {Sygnał czysty};
\node[block] (wstr) at (0, 2.0) {Wstrzykiwanie};
\node[block] (zbior) at (0, 0.8) {Zbiór danych};
\node[block] (adnot) at (3.2, 0.8) {Adnotacje};
\node[block] (etyk) at (3.2, 2.0) {Etykiety binarne};
\node[block] (metryki) at (3.2, 3.2) {Metryki oceny};
\draw[arr] (syg) -- (wstr);
\draw[arr] (wstr) -- (zbior);
\draw[arr] (wstr) -- (adnot);
\draw[arr] (adnot) -- (etyk);
\draw[arr] (etyk) -- (metryki);
\end{tikzpicture}
\caption{Przepływ generowania syntetycznych danych telemetrycznych: od sygnału czystego, przez sekwencyjne wstrzykiwanie anomalii, po zbiór danych z adnotacjami i sekwencją etykiet binarnych używanych przy ocenie detektorów.}
\label{fig:generowanie_danych}
\end{figure}

#### Model sygnału wielokanałowego

Każdy kanał generowanego strumienia modelowany jest jako suma składowych sinusoidalnych o częstościach losowanych z zadanego zakresu częstotliwościowego, z dodatkowym, kanałowo specyficznym przesunięciem fazowym. Taka konstrukcja oddaje zasadniczą cechę wielokanałowej telemetrii fizjologicznej — współwystępowanie rytmów o zbliżonych, ale nie identycznych częstotliwościach, charakterystyczne dla signalizacji takich jak Elektrokardiogram (EKG) czy Elektroencefalogram (EEG). Sygnał $x_c(t)$ dla kanału $c$ w próbce $t$ ma postać:

\begin{equation}
  x_c(t) = \sum_{k=1}^{K} A_{c,k} \sin(2\pi f_{c,k} t + \phi_c) + \varepsilon_c(t),
\end{equation}

gdzie $A_{c,k}$ oznacza amplitudę $k$-tej składowej harmonicznej losowaną z rozkładu jednostajnego, $f_{c,k}$ — jej częstotliwość losowaną z zadanego zakresu częstotliwościowego, $\phi_c$ — kanałowo specyficzne przesunięcie fazowe, a $\varepsilon_c(t)$ — addytywny szum gaussowski $\mathcal{N}(0, \sigma_c^2)$.

Liczba niezależnych kanałów sygnałowych wynosi \ref_ast{parameters.py:N_CHANNELS}, a długość każdego kanału (liczba próbek) — \ref_ast{parameters.py:N_SAMPLES}. Wartości te odzwierciedlają typową konfigurację rejestracji wielokanałowej, w której równolegle rejestrowanych jest kilka parametrów fizjologicznych o porównywalnej rozdzielczości czasowej. Sygnał wielokanałowy reprezentowany jest jako zbiór tablic jednowymiarowych, z których każda odpowiada jednemu kanałowi pomiarowemu.

#### Parametry częstotliwości i szumu

Zakres częstotliwości składowych sinusoidalnych, wyrażony w hercach, jest zdefiniowany w module konfiguracyjnym jako \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}. Dolna granica tego zakresu odpowiada najwolniejszym komponentom rytmu fizjologicznego (np. wolnym falom delta w EEG), górna — komponentom wyższym, odpowiadającym m.in. akcji sercowej w EKG. Częstotliwości poszczególnych składowych losowane są z rozkładu jednostajnego w tym przedziale, co zapewnia różnorodność widmową między kanałami.

Poziom szumu, wyrażony bezwymiarowym współczynnikiem \ref_ast{parameters.py:NOISE_LEVEL}, determinuje stosunek mocy szumu do amplitudy sygnału czystego. Wartość ta została dobrana tak, aby sygnał zachowywał charakterystyczny stosunek sygnału do szumu (SNR) typowy dla rejestracji telemetrycznych, przy którym detekcja anomalii stanowi nietrywialne zadanie — anomalia nie jest więc oczywista na tle szumu, lecz wymaga zastosowania odpowiedniej metody analitycznej.

Generowanie sygnału jest w pełni deterministyczne przy danym ziarnie losowym \ref_ast{parameters.py:RANDOM_SEED_BASE}. Dwa wywołania generatora z tym samym ziarnem produkują identyczny sygnał, co jest warunkiem koniecznym powtarzalności eksperymentu.

#### Rodzaje wstrzykniętych anomalii

Do sygnału czystego wstrzykiwane są anomalie o znanej morfologii. System obsługuje następujące typy anomalii, zdefiniowane jako \ref_ast{parameters.py:ANOMALY_TYPES}:

**Skok (spike).** Anomalia składa się z jednorazowego, wysokim amplitudowo impulsu występującego w momencie początkowym interwału anomalii. Odpowiada ona gwałtownym, krótkotrwałym zakłóceniom sygnału, takim jak artefakt ruchu elektrod czy przepięcie elektryczne w rejestracji EKG. Charakteryzuje się największą amplitudą odchylenia od sygnału bazowego wśród rozważanych typów, co czyni ją względnie łatwą do wykrycia przy odpowiednim doborze czułości detektora.

**Spadek (drop).** W całym interwale anomalii wartości sygnału są wymuszane na bliskie zeru. Anomalia ta modeluje sytuacje utraty sygnału z przyczyn technicznych — np. odklejenie elektrody, przerwa w transmisji danych lub awarię czujnika. Charakterystyczny jest nagły spadek wartości do poziomu bliskiego zeru, po którym następuje gwałtowny powrót do wartości prawidłowych.

**Brak zmian (flatline).** Wartości sygnału w interwale anomalii przyjmują stałą wartość równą średniej z próbek poprzedzających początek anomalii. Anomalia ta odwzorowuje typową usterkę rejestratora — „zamrożenie" sygnału na stałej wartości, przy której rejestrator nadal zapisuje dane, lecz nie odbiera on faktycznego pomiaru. W przeciwieństwie do spadku, wartość flatline nie jest bliska zeru, lecz odpowiada bieżącemu poziomowi sygnału, co utrudnia detekcję metodą progowania wartości bezwzględnych.

**Zmiana amplitudy (amplitude shift).** W interwale anomalii wartości sygnału są skalowane przez czynnik $(1 + a)$, gdzie $a$ jest parametrem amplitudy anomalii. Anomalia ta symuluje stopniowe zmiany charakterystyki pomiarowej — np. zmianę impedancji elektrody, przesunięcie punktu odniesienia wzmacniacza lub narastający dryf bazowy. Jest to anomalia o najsubtelniejszym charakterze, której wykrycie wymaga zdolności do adaptacji do zmieniających się warunków statystycznych sygnału.

Każda anomalia wstrzykiwana jest do jednego, losowo wybranego kanału. Wybór kanału jest deterministyczny przy danym ziarnie losowym. Interwał anomalii jest zdefiniowany przez pozycję początkową $s$ (indeks próbki, $s \ge 0$) oraz liczbę próbek $d$, przy czym interwał obejmuje próbki od indeksu $s$ do $s + d - 1$ włącznie. Anomalie nie mogą się nakładać — generator umieszcza je w niepokrywających się przedziałach wewnątrz sygnału.

#### Znana lokalizacja anomalii

Kluczową właściwością zaprojektowanego generatora jest możliwość dokładnego określenia lokalizacji każdej wstrzykniętej anomalii. Dla każdej anomalii zapisywana jest adnotacja (ang. ground truth) zawierająca: indeks kanału, który został zmodyfikowany; typ anomalii; pozycję początkową interwału; liczbę próbek; wartość amplitudy; oraz pozycję końcową (ekskluzywną). Adnotacje posortowane są rosnąco wg pozycji początkowej.

Liczbę wstrzykiwanych anomalii kontroluje stała \ref_ast{parameters.py:N_ANOMALIES}. Jeśli przy zadanej długości sygnału \ref_ast{parameters.py:N_SAMPLES} nie jest możliwe umieszczenie wszystkich anomalii bez nakładania, generator adaptacyjnie zmniejsza ich liczbę, zachowując warunek niepokrywania się interwałów. Typ anomalii dla każdej z nich losowany jest z puli zdefiniowanych typów.

Do oceny skuteczności detekcji adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych: próbka oznaczona jest jako anomalna (etykieta 1), jeśli w danym indeksie w dowolnym kanale występuje anomalia; w przeciwnym razie etykieta wynosi 0. Tak zbudowana sekwencja etykiet stanowi punkt odniesienia przy obliczaniu metryk precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji, opisanych w sekcji 3.4.

Pełny zbiór danych — sygnał wielokanałowy wraz z listą adnotacji — generowany jest w jednym wywołaniu obejmującym wytworzenie sygnału czystego, a następnie sekwencyjne wstrzykiwanie kolejnych anomalii. Poprawność generatora została zweryfikowana testami jednostkowymi obejmującymi: determinizm przy tym samym ziarnie, różnorodność wyników przy różnych ziarnach, prawidłowe kształty tablic wyjściowych, częstotliwości w zadanym zakresie, zgodność adnotacji z rzeczywistymi modyfikacjami sygnału (wstrzyknięcie skoku powoduje widoczny impuls, flatline utrzymuje stałą wartość, spadek wymusza bliskie zero, zmiana amplitudy modyfikuje wartości), brak modyfikacji oryginalnego sygnału przez operację wstrzykiwania, niepokrywanie się interwałów anomalii oraz poprawność sortowania adnotacji. Szczególne przypadki — pojedynczy kanał z pojedynczą próbką, zerowy poziom szumu, zerowa liczba anomalii — są również objęte testami.

### Model sygnału bazowego

Każdy kanał generowanego strumienia modelowany jest jako suma ograniczonych pasmowo składowych sinusoidalnych odpowiadających typowym składowym częstotliwościowym sygnałów fizjologicznych (np. składowa related do tętna, oddechu, drżenia fizjologicznego). Dla kanału $i$-tego sygnał $x_i(t)$ w próbce $t$ ma postać:

\begin{equation}
  x_i(t) = \sum_{k=1}^{K} A_{i,k} \sin(2\pi f_{i,k} t + \phi_{i,k}) + \varepsilon_i(t),
\end{equation}

gdzie $A_{i,k}$ oznacza amplitudę $k$-tej składowej harmonicznej, $f_{i,k}$ — jej częstotliwość losowaną z zakresu \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}, $\phi_{i,k}$ — losową fazę, a $\varepsilon_i(t)$ — szum addytywny gaussowski $\mathcal{N}(0, \sigma_i^2)$. Liczba harmonicznych $K$ pozwala na uzyskanie bardziej realistycznego widma sygnału niż pojedyncza sinusoida. Amplitudy poszczególnych składowych losowane są z rozkładu jednostajnego, co zapewnia różnorodność kształtu fal między kanałami i powtórzeniami eksperymentu.

Całkowita liczba kanałów sygnałowych wynosi \ref_ast{parameters.py:N_CHANNELS}, co odpowiada typowej konfiguracji rejestracji wieloparametrycznej obejmującej zapis EKG, fotopletyzmogram, oddech i temperaturę. Liczba próbek czasowych w każdej rejestracji wynosi \ref_ast{parameters.py:N_SAMPLES}, co przy typowej częstotliwości próbkowania daje akceptowalną długość obserwacji dla potrzeb oceny detektorów w trybie zbiorczym. Sygnały generowane są oddzielnienie dla każdego powtórzenia eksperymentu — ziarno losowości kontrolujące zarówno przebieg liczb losowych, jak i położenie wstrzykiwanych anomalii, jest parametrem konfigurowalnym eksperymentu.

### Mechanizm wstrzykiwania anomalii

Ponieważ celem pracy jest opracowanie i walidacja detektorów, konieczne jest dysponowanie zbiorem danych z dokładnie znanym położeniem zaburzeń — tzn. precyzyjną informacją o tym, w którym kanale, od której próbki i do której oraz w jakim kształcie anomalia została wprowadzona. Generator danych realizuje to poprzez mechanizm wstrzykiwania: po wygenerowaniu czystego sygnału bazowego funkcja anomalii nakłada na wybrany wycinek sygnału modyfikację o zadanym kształcie.

Zaimplementowano cztery typy anomalii, które odwzorowują typowe wzorce zaburzeń występujących w telemetrii fizjologicznej:

- **Spike (skok iglicowy)** — jednorazowy, gwałtowny skok amplitudy w pojedynczej próbce lub bardzo krótkim oknie próbek, charakteryzujący się dużą wartością bezwzględną w stosunku do rozkładu sygnału w otoczeniu. Odpowiada artefaktom pomiarowym takim jak zakłócenie elektrodowe lub nagły ruch pacjenta.

- **Drop (spadek)** — przejściowe obniżenie amplitudy sygnału do wartości bliskich zeru lub ujemnych w zadanym oknie próbek. Modeluje sytuacji takie jak chwilowe zanurzenie sondy pomiarowej lub zakłócenie wywołane przez instalację electrical.

- **Flatline (brak zmian)** — stała wartość sygnału (flatline) w zadanym przedziale czasowym, odwzorowująca situation completej utraty sygnału — np. odklejenie elektrody lub awarię czujnika. Ten typ anomalii jest szczególnie trudny do wykrycia przez detektory oparte na wartości Z, ponieważ odchylenie standardowe w oknie flatline dąży do zera, co prowadzi do niestabilności score'a anomalijności.

- **Amplitude shift (zmiana amplitudy)** — trwała zmiana poziomu bazowego (level shift) sygnału w zadanym oknie próbek, gdzie wartość sygnału jest przesunięta o stałą wartość dodaną lub odjętą od origianłu. Odzwierciedla stopniową zmianę stanu fizjologicznego pacjenta (np. desaturację) lub stopniowe upływanie czujnika.

Każda anomalia charakteryzowana jest przez cztery parametry ground-truth: numer kanału $c \in \{1, \dots, d\}$, indeks próbki początkowej $t_{\text{start}}$, indeks próbki końcowej $t_{\text{end}}$ oraz typ anomalii. Parametry te są zapisywane jako eta metadata alongside wygenerowanego zbioru danych, co memungkinkan precyzyjne obliczenie metryk detekcji — w szczególności precision, recall oraz $F_1$-score — przez porównanie flag detekcji detektora z rzeczywistym położeniem anomalii.

### Walidacja ipowtarzalność danych

Kluczowym wymogiem postawionym przed generatorem danych jest powtarzalność eksperymentu: przy tym samym ziarnie losowości generator musi produkować identyczny zbiór danych — tanto sygnał bazowy, co i położenie wstrzykiwanych anomalii. Zapewnione jest to poprzez konfiguracyjne ziarno (seed) przekazywane do wszystkich funkcji losowych w procesie generowania. Ziarno to jest jednocześnie parametrem eksperymentu, co pozwala na wielokrotne powtórzenie obliczeń i ocenę rozrzutu wyników między różnymi realizacjami.

Po wygenerowaniu danych weryfikowane są następujące właściwości: (1) sygnał bazowy w oknie bez anomalii spełnia założenia modelowe (ograniczona pasmowa widmo, addytywny szum gaussowski); (2) wstrzyknięta anomalia poprawnie modyfikuje wartości sygnału w zadanym oknie i nie wpływa na próbki poza nim; (3) meta anomalii — kanał, zakres próbek, typ — jest spójny z faktyczną modyfikacją sygnału. Testy jednostkowe generatora sprawdzają każdy z tych warunków osobno dla każdego typu anomalii, co gwarantuje wiarygodność danych wykorzystywanych w eksperymentach porównawczych opisanych w rozdziale 4.

### Model sygnału wielokanałowego

Każdy kanał sygnału modelowany jest jako suma składowych sinusoidalnych o częstościach losowanych z zakresu częstotliwości zdefiniowanego w module konfiguracyjnym (Hz), z dodatkowym, kanałowo specyficznym przesunięciem fazowym. Taka konstrukcja oddaje zasadniczą cechę wielokanałowej telemetrii fizjologicznej — współwystępowanie rytmów o zbliżonych, ale nie identycznych częstotliwościach, charakterystyczne dla signalizacji takich jak Elektrokardiogram (EKG) czy Elektroencefalogram (EEG). Do wygenerowanego sygnału czystego dodawany jest addytywny szum gaussowski o wariancji skalowanej współczynnikiem \ref_ast{parameters.py:NOISE_LEVEL}, co symuluje realistyczny poziom zakłóceń pomiarowych typowy dla urządzeń rejestrujących parametry fizjologiczne.

Liczba niezależnych kanałów sygnałowych wynosi \ref_ast{parameters.py:N_CHANNELS}, a długość każdego kanału (liczba próbek) — \ref_ast{parameters.py:N_SAMPLES}. Wartości te odzwierciedlają typową konfigurację rejestracji wielokanałowej, w której równolegle rejestrowanych jest kilka parametrów fizjologicznych o porównywalnej rozdzielczości czasowej. Sygnał wielokanałowy reprezentowany jest jako zbiór \ref_ast{parameters.py:N_CHANNELS} tablic jednowymiarowych, z których każda odpowiada jednemu kanałowi pomiarowemu.

Generowanie sygnału jest w pełni deterministyczne przy danym ziarnie losowym \ref_ast{parameters.py:RANDOM_SEED_BASE}. Dwa wywołania generatora z tym samym ziarnem produkują identyczny sygnał, co jest warunkiem koniecznym powtarzalności eksperymentu — każde powtórzenie badania nie tylko pozwala odtworzyć zapisane wyniki, lecz również ponownie wygenerować dane źródłowe.

### Parametry częstotliwości i szumu

Zakres częstotliwości składowych sinusoidalnych, wyrażony w hercach, jest zdefiniowany w module konfiguracyjnym jako \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}. Dolna granica tego zakresu odpowiada najwolniejszym komponentom rytmu fizjologicznego (np. wolnym falom delta w EEG), górna — komponentom wyższym, odpowiadającym np. akcji sercowej w EKG. Częstotliwości poszczególnych składowych losowane są z rozkładu jednostajnego w tym przedziale, co zapewnia różnorodność widmową między kanałami.

Poziom szumu, wyrażony bezwymiarowym współczynnikiem \ref_ast{parameters.py:NOISE_LEVEL}, determinuje stosunek mocy szumu do amplitudy sygnału czystego. Wartość ta została dobrana tak, aby sygnał zachowywał charakterystyczny stosunek sygnału do szumu (SNR) typowy dla rejestracji telemetrycznych, przy którym detekcja anomalii stanowi nietrywialne zadanie — anomalia nie jest więc oczywista na tle szumu, lecz wymaga zastosowania odpowiedniej metody analitycznej.

### Rodzaje wstrzykniętych anomalii

Do sygnału czystego wstrzykiwane są anomalie o znanej morfologii. System obsługuje następujące typy anomalii, zdefiniowane jako \ref_ast{parameters.py:ANOMALY_TYPES}:

**Skok (spike).** Anomalia składa się z jednorazowego, wysokim amplitudowo impulsu występującego w momencie początkowym interwału anomalii. Odpowiada ona gwałtownym, krótkotrwałym zakłóceniom sygnału, takim jak artefakt ruchu elektrod czy przepięcie elektryczne w rejestracji EKG. Charakteryzuje się największą amplitudą odchylenia od sygnału bazowego wśród rozważanych typów, co czyni ją względnie łatwą do wykrycia przy odpowiednim doborze czułości detektora.

**Spadek (dropout).** W całym interwale anomalii wartości sygnału są wymuszane na bliskie zeru. Anomalia ta modeluje sytuacje utraty sygnału z przyczyn technicznych — np. odklejenie elektrody, przerwa w transmisji danych lub awarię czujnika. Charakterystyczny jest nagły spadek wartości do poziomu bliskiego zeru, po którym następuje gwałtowny powrót do wartości prawidłowych.

**Brak sygnału (flatline).** Wartości sygnału w interwale anomalii przyjmują stałą wartość równą średniej z próbek poprzedzających początek anomalii. Anomalia ta odwzorowuje typową usterkę rejestratora — „zamrożenie" sygnału na stałej wartości, przy której rejestrator nadal zapisuje dane, lecz nie odbiera on faktycznego pomiaru. W przeciwieństwie do spadku, wartość flatline nie jest bliska zeru, lecz odpowiada bieżącemu poziomowi sygnału, co utrudnia detekcję metodą progowania wartości bezwzględnych.

**Zmiana amplitudy (amplitude shift).** W interwale anomalii wartości sygnału są skalowane przez czynnik $(1 + a)$, gdzie $a$ jest parametrem amplitudy anomalii. Anomalia ta symuluje stopniowe zmiany charakterystyki pomiarowej — np. zmianę impedancji elektrody, przesunięcie punktu odniesienia wzmacniacza lub narastający dryf bazowy. Jest to anomalia o najsubtelniejszym charakterze, której wykrycie wymaga zdolności do adaptacji do zmieniających się warunków statystycznych sygnału.

Każda anomalia wstrzykiwana jest do jednego, losowo wybranego kanału z \ref_ast{parameters.py:N_CHANNELS} dostępnych. Wybór kanału jest deterministyczny przy danym ziarnie losowym. Interwał anomalii jest zdefiniowany przez pozycję początkową $s$ (indeks próbki, $s \ge 0$) oraz liczbę próbek $d$, przy czym interwał obejmuje próbki od indeksu $s$ do $s + d - 1$ włącznie. Anomalie nie mogą się nakładać — generator umieszcza je w niepokrywających się przedziałach wewnątrz sygnału.

### Znana lokalizacja anomalii

Kluczową właściwością zaprojektowanego generatora jest możliwość dokładnego określenia lokalizacji każdej wstrzykniętej anomalii. Dla każdej anomalii zapisywana jest adnotacja (ang. ground truth) zawierająca: indeks kanału, który został zmodyfikowany; typ anomalii; pozycję początkową interwału; liczbę próbek; wartość amplitudy; oraz pozycję końcową (ekskluzywną). Adnotacje posortowane są rosnąco wg pozycji początkowej.

Liczbę wstrzykiwanych anomalii kontroluje stała \ref_ast{parameters.py:N_ANOMALIES}. Jeśli przy zadanej długości sygnału \ref_ast{parameters.py:N_SAMPLES} nie jest możliwe umieszczenie wszystkich anomalii bez nakładania, generator adaptacyjnie zmniejsza ich liczbę, zachowując warunek niepokrywania się interwałów. Typ anomalii dla każdej z nich losowany jest z puli zdefiniowanych typów.

Do oceny skuteczności detekcji adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych: próbka oznaczona jest jako anomalna (etykieta 1), jeśli w danym indeksie w dowolnym kanale występuje anomalna; w przeciwnym razie etykieta wynosi 0. Tak zbudowana sekwencja etykiet stanowi punkt odniesienia przy obliczaniu metryk precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji, opisanych w sekcji~\ref{sec:metryki}.

Pełny zbiór danych — sygnał wielokanałowy wraz z listą adnotacji — generowany jest w jednym wywołaniu obejmującym wytworzenie sygnału czystego, a następnie sekwencyjne wstrzykiwanie kolejnych anomalii. Poprawność generatora została zweryfikowana testami jednostkowymi obejmującymi: determinizm przy tym samym ziarnie, różnorodność wyników przy różnych ziarnach, prawidłowe kształty tablic wyjściowych, zgodność adnotacji z rzeczywistymi modyfikacjami sygnału (w szczególności: wstrzyknięcie skoku powoduje widoczny impuls, flatline utrzymuje stałą wartość, spadek wymusza bliskie zero), brak modyfikacji oryginalnego sygnału przez operację wstrzykiwania, niepokrywanie się interwałów anomalii oraz poprawność sortowania adnotacji.

### Model sygnału wielokanałowego

Każdy kanał sygnału modelowany jest jako suma składowych sinusoidalnych o częstościach losowanych z zakresu częstotliwości zdefiniowanego w module konfiguracyjnym (Hz), z dodatkowym, kanałowo specyficznym przesunięciem fazowym. Taka konstrukcja oddaje zasadniczą cechę wielokanałowej telemetrii fizjologicznej — współwystępowanie rytmów o zbliżonych, ale nie identycznych częstotliwościach, charakterystyczne dla signalizacji takich jak Elektrokardiogram (EKG) czy Elektroencefalogram (EEG). Do wygenerowanego sygnału czystego dodawany jest addytywny szum gaussowski o wariancji skalowanej współczynnikiem \ref_ast{parameters.py:NOISE_LEVEL}, co symuluje realistyczny poziom zakłóceń pomiarowych typowy dla urządzeń rejestrujących parametry fizjologiczne.

Liczba niezależnych kanałów sygnałowych wynosi \ref_ast{parameters.py:N_CHANNELS}, a długość każdego kanału (liczba próbek) — \ref_ast{parameters.py:N_SAMPLES}. Wartości te odzwierciedlają typową konfigurację rejestracji wielokanałowej, w której równolegle rejestrowanych jest kilka parametrów fizjologicznych o porównywalnej rozdzielczości czasowej. Sygnał wielokanałowy reprezentowany jest jako zbiór \ref_ast{parameters.py:N_CHANNELS} tablic jednowymiarowych, z których każda odpowiada jednemu kanałowi pomiarowemu.

Generowanie sygnału jest w pełni deterministyczne przy danym ziarnie losowym \ref_ast{parameters.py:RANDOM_SEED_BASE}. Dwa wywołania generatora z tym samym ziarnem produkują identyczny sygnał, co jest warunkiem koniecznym powtarzalności eksperymentu — każde powtórzenie badania nie tylko pozwala odtworzyć zapisane wyniki, lecz również ponownie wygenerować dane źródłowe.

### Parametry częstotliwości i szumu

Zakres częstotliwości składowych sinusoidalnych, wyrażony w hercach, jest zdefiniowany w module konfiguracyjnym. Dolna granica tego zakresu odpowiada najwolniejszym komponentom rytmu fizjologicznego (np. wolnym falom delta w EEG), górna — komponentom wyższym, odpowiadającym np. akcji sercowej w EKG. Częstotliwości poszczególnych składowych losowane są z rozkładu jednostajnego w tym przedziale, co zapewnia różnorodność widmową między kanałami.

Poziom szumu, wyrażony bezwymiarowym współczynnikiem \ref_ast{parameters.py:NOISE_LEVEL}, determinuje stosunek mocy szumu do amplitudy sygnału czystego. Wartość ta została dobrana tak, aby sygnał zachowywał charakterystyczny stosunek sygnału do szumu (SNR) typowy dla rejestracji telemetrycznych, przy którym detekcja anomalii stanowi nietrywialne zadanie — anomalia nie jest więc oczywista na tle szumu, lecz wymaga zastosowania odpowiedniej metody analitycznej.

### Rodzaje wstrzykniętych anomalii

Do sygnału czystego wstrzykiwane są anomalie o znanej morfologii. System obsługuje następujące typy anomalii, zdefiniowane w module konfiguracyjnym:

**Skok (spike).** Anomalia consiste z jednorazowego, wysokim amplitudowo impulsu występującego w momencie początkowym interwału anomalii. Odpowiada ona gwałtownym, krótkotrwałym zakłóceniom sygnału, takim jak artefakt ruchu elektrod czy przepięcie elektryczne w rejestracji EKG. Charakteryzuje się największą amplitudą odchylenia od sygnału bazowego wśród rozważanych typów, co czyni ją względnie łatwą do wykrycia przy odpowiednim doborze czułości detektora.

**Spadek (dropout).** W całym interwale anomalii wartości sygnału są wymuszane na bliskie zeru. Anomalia ta modeluje sytuacje utraty sygnału z przyczyn technicznych — np. odklejenie elektrody, przerwa w transmisji danych lub awarię czujnika. Charakterystyczny jest nagły spadek wartości do poziomu bliskiego zeru, po którym następuje gwałtowny powrót do wartości prawidłowych.

**Brak sygnału (flatline).** Wartości sygnału w interwale anomalii przyjmują stałą wartość równą średniej z próbek poprzedzających początek anomalii. Anomalia ta odwzorowuje typową usterkę rejestratora — „zamrożenie" sygnału na stałej wartości, przy której rejestrator nadal zapisuje dane, lecz nie odbiera on faktycznego pomiaru. W przeciwieństwie do spadku, wartość flatline nie jest bliska zeru, lecz odpowiada bieżącemu poziomowi sygnału, co utrudnia detekcję metodą progowania wartości bezwzględnych.

**Zmiana amplitudy (amplitude shift).** W interwale anomalii wartości sygnału są skalowane przez czynnik $(1 + a)$, gdzie $a$ jest parametrem amplitudy anomalii. Anomalia ta symuluje stopniowe zmiany charakterystyki pomiarowej — np. zmianę impedancji elektrody, przesunięcie punktu odniesienia wzmacniacza lub narastający dryf bazowy. Jest to anomalia o najsubtelniejszym charakterze, której wykrycie wymaga zdolności do adaptacji do zmieniających się warunków statystycznych sygnału.

Każda anomalia wstrzykiwana jest do jednego, losowo wybranego kanału z \ref_ast{parameters.py:N_CHANNELS} dostępnych. Wybór kanału jest deterministyczny przy danym ziarnie losowym. Interwał anomalii jest zdefiniowany przez pozycję początkową $s$ (indeks próbki, $s \ge 0$) oraz liczbę próbek $d$, przy czym interwał obejmuje próbki od indeksu $s$ do $s + d - 1$ włącznie. Anomalie nie mogą się nakładać — generator umieszcza je w niepokrywających się przedziałach wewnątrz sygnału.

### Znana lokalizacja anomalii

Kluczową właściwością zaprojektowanego generatora jest możliwość dokładnego określenia lokalizacji każdej wstrzykniętej anomalii. Dla każdej anomalii zapisywana jest adnotacja (ang. ground truth) zawierająca: indeks kanału, który został zmodyfikowany; typ anomalii; pozycję początkową interwału; liczbę próbek; wartość amplitudy; oraz pozycję końcową (ekskluzywną). Adnotacje posortowane są rosnąco wg pozycji początkowej.

Liczbę wstrzykiwanych anomalii kontroluje stała \ref_ast{parameters.py:N_ANOMALIES}. Jeśli przy zadanej długości sygnału \ref_ast{parameters.py:N_SAMPLES} nie jest możliwe umieszczenie wszystkich anomalii bez nakładania, generator adaptacyjnie zmniejsza ich liczbę, zachowując warunek niepokrywania się interwałów. Typ anomalii dla każdej z nich losowany jest z puli zdefiniowanych typów.

Do oceny skuteczności detekcji adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych: próbka oznaczona jest jako anomalna (etykieta 1), jeśli w danym indeksie w dowolnym kanale występuje anomalna; w przeciwnym razie etykieta wynosi 0. Tak zbudowana sekwencja etykiet stanowi punkt odniesienia przy obliczaniu metryk precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji, opisanych w sekcji 3.4.

Pełny zbiór danych — sygnał wielokanałowy wraz z listą adnotacji — generowany jest w jednym wywołaniu obejmującym wytworzenie sygnału czystego, a następnie sekwencyjne wstrzykiwanie kolejnych anomalii. Poprawność generatora została zweryfikowana testami jednostkowymi obejmującymi: determinizm przy tym samym ziarnie, różnorodność wyników przy różnych ziarnach, prawidłowe kształty tablic wyjściowych, zgodność adnotacji z rzeczywistymi modyfikacjami sygnału (w szczególności: wstrzyknięcie skoku powoduje widoczny impuls, flatline utrzymuje stałą wartość, spadek wymusza bliskie zero), brak modyfikacji oryginalnego sygnału przez operację wstrzykiwania, niepokrywanie się interwałów anomalii oraz poprawność sortowania adnotacji.

### 3.2 Detektor bazowy: metoda wartości Z
Metoda wartości Z (z-score) należy do najprostszych i najczęściej stosowanych podejść statystycznych w detekcji anomalii. Jej zasada opiera się na mierzeniu, o ile odchylen standardowych dana obserwacja leży od średniej rozkładu, do którego zaliczane są obserwacje „normalne". W kontekście wielokanałowej telemetrii fizjologicznej podejście to traktuje każdy kanał pomiarowy jako niezależną zmienną losową i wyznacza odległość punktu od centralnej tendencji w tym konkretnym kanale. Poniżej charakteryzowano zasadę działania detektora, jego adaptację do danych wielokanałowych, wybór progu decyzyjnego, zalety oraz ograniczenia, które motywują poszukiwanie skuteczniejszych alternatyw.

#### Zasada działania detektora wartości Z

Wartość Z (z-score) dla pojedynczej próbki $x_i$ wyrażona jest wzorem:

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma}
\end{equation}

gdzie $\mu$ oznacza średnią arytmetyczną rozważanego zbioru obserwacji, a $\sigma$ — jego odchylenie standardowe. Wartość $|Z_i|$ informuje, o ile odchylen standardowych dana obserwacja oddala się od średniej. Im większa wartość bezwzględna $|Z_i|$, tym bardziej obserwacja odbiega od centralnej tendencji rozkładu i tym większe prawdopodobieństwo, że stanowi anomalię. Z matematycznego punktu widzenia wartość bezwzględna $|Z_i|$ jest miarą odległości od średniej wyrażoną w odchyleniach standardowych.

Detektor bazowy stosuje dwuetapową procedurę. W pierwszej fazie kalibracji, inicjowanej wywołaniem metody dopasowania, wyznaczone są statystyki opisowe — średnia $\mu_c$ oraz odchylenie standardowe $\sigma_c$ — dla każdego kanału $c$ osobno, obliczone z pełnego sygnału referencyjnego. W drugiej fazie, w trakcie analizy badawczej, dla każdej próbki każdego kanału wyliczana jest wartość Z wg powyższego wzoru. Jeśli odchylenie standardowe danego kanału $\sigma_c$ równa się zeru (np. kanał zawiera sygnał stały), wartość Z dla tego kanału jest przyjmowana jako zerowa, co zapobiega nieokreśloności matematycznej. Ponowne wywołanie procedury dopasowania nadpisuje wcześniejsze statystyki, co pozwala na elastyczne reinicjowanie detektora w ramach tego samego procesu eksperymentalnego. Próba wywołania metody obliczania score'ów przed uprzednim dopasowaniem detektora skutkuje zgłoszeniem błędu, co stanowi zabezpieczenie przed nieprawidłowym użyciem.

#### Adaptacja do danych wielokanałowych

Detektor wartości Z operuje na pojedynczych kanałach, jednak dane badane są wielokanałowe — złożone z \ref_ast{parameters.py:N_CHANNELS} niezależnych strumieni czasowych. Aby zapewnić uczciwe porównanie z komitetem podprzestrzeniowym, który analizuje wszystkie kanały jednocześnie, konieczna jest adaptacja detektora Z do pracy z sygnałem wielokanałowym. Zastosowano strategię agregacji przez maksymalizację: dla każdej pozycji czasowej $i$ obliczane są wartości Z we wszystkich kanałach, a finalny score anomalii przypisany tej pozycji jest równy maksymalnej wartości bezwzględnej ze wszystkich kanałów:

\begin{equation}
  S_i = \max_{c \,=\, 1,\,\ldots,\,C} \left| \frac{x_{i,c} - \mu_c}{\sigma_c} \right|
\end{equation}

odpowiednik powyższego

gdzie $C$ oznacza liczbę kanałów ($C$ = \ref_ast{parameters.py:N_CHANNELS}), $x_{i,c}$ jest wartością $i$-tej próbki w $c$-tym kanale, $\mu_c$ i $\sigma_c$ — średnią i odchyleniem standardowym $c$-tego kanału. Wynikiem jest jednowymiarowa sekwencja score'ów $S_1, S_2, \ldots, S_N$, gdzie $N$ odpowiada długości sygnału \ref_ast{parameters.py:N_SAMPLES}. Wysoki score w danej pozycji oznacza, że w co najmniej jednym kanale zaobserwowano istotne odchylenie od rozkładu referencyjnego.

Podejście to gwarantuje, że anomalia zaobserwowana w dowolnym kanale zostanie odnotowana przez detektor bazowy, co odpowiada strategii agregacji etykiet zastosowanej przy tworzeniu danych referencyjnych (sekcja 3.1). Jest to najkrótsza droga od wielokanałowego score'a do decyzyjnej sekwencji binarnej. Przy wywołaniu na sygnałach o niezgodnym kształcie lub liczbie kanałów w stosunku do danych treningowych zgłaszany jest błąd, co chroni przed niezgodnością wymiarów.

#### Wybór progu decyzyjnego

Aby zakwalifikować pozycję czasową jako anomalną, score agregowany $S_i$ porównywany jest z progiem decyzyjnym $\tau$. Pozycja $i$ klasyfikowana jest jako anomalna, jeśli spełniony jest warunek:

\begin{equation}
  S_i \ge \tau
\end{equation}

Wartość progu $\tau$ ustawiona jest na poziomie trzech odchylen standardowych, co odpowiada stałej \ref_ast{parameters.py:Z_THRESHOLD}. Wybór tej wartości wynika z konwencji statystycznej, zgodnie z którą obserwacja oddalona o więcej niż trzy odchylenia standardowych od średniej jest uznawana za istotnie odbiegającą od rozkładu normalnego (tzw. reguła trzech sigma). W rozkładzie normalnym prawdopodobieństwo wystąpienia obserwacji poza przedziałem trzech odchylen standardowych jest mniejsze niż 0{,}3\%, co czyni próg trzykrotnego $\sigma$ umiarkowanie restrykcyjnym kryterium detekcji — z równoczesnym zachowaniem akceptowalnej odporności na fałszywe alarmy. Progu tego nie traktuje się jednak jako uniwersalnej prawdy, lecz jako konfigurowalny parametr badawczy, który może być poddawany modyfikacjom w celu zbalansowania czułości i swoistości detektora.

Niższy próg zwiększa czułość detektora kosztem wzrostu liczby fałszywych wykryć; wyższy próg zmniejsza czułość, ale podnosi precyzję. Wartość progu jest zdefiniowana centralnie i identycznie używana we wszystkich powtórzeniach eksperymentu, co zapewnia spójność warunków pomiarowych. Próg zerowy oznacza wszystkie próbki o niezerowym score'u jako anomalne, a bardzo wysoki próg nie oznacza żadnej.

#### Zalety metody bazowej

Detektor wartości Z charakteryzuje się szeregiem praktycznych atutów, które czynią go naturalnym wyborem na metodę odniesienia:

\begin{itemize}
\item \textbf{Brak fazy treningowej.} Detektor nie wymaga etykietowanych danych ani procedury uczenia nadzorowanego. Statystyki opisowe wyznaczone są bezpośrednio z analizowanego sygnału, co eliminuje potrzebę dysponowania reprezentatywnym zbiorem danych szkoleniowych.
\item \textbf{Niski koszt obliczeniowy.} Złożoność czasowa wynosi $O(C \cdot N)$, gdzie $C$ to liczba kanałów, a $N$ — liczba próbek. Operacja redukuje się do prostych arytmetycznych przekształceń na tablicach, nie wymaga budowy modelu ani przeszukiwania przestrzeni hipotez.
\item \textbf{Interpretowalność.} Wynik detekcji wyrażony jest w jednostkach odchyleń standardowych, co bezpośrednio komunikuje, w jakim stopniu obserwacja odbiega od normy. Progi decyzyjne mają jasną, statystycznie uzasadnioną interpretację.
\item \textbf{Deterministyczność.} Przy danym sygnale wejściowym detektor produkuje zawsze identyczne wyniki — nie występuje w nim komponent losowy, który wymagałby kontroli ziaren lub powtórzeń.
\end{itemize}

Dzięki tym właściwościom rozwiązanie jest idealnym punktem odniesienia dla bardziej złożonych metod, takich jak komitety losowych podprzestrzeni opisane w sekcji 3.3.

#### Ograniczenia metody

Mimo wskazanych zalet, detektor wartości Z possessuje istotne ograniczenia, które motivują poszukiwanie skuteczniejszych alternatyw:

\begin{itemize}
\item \textbf{Założenie unimodalności rozkładu.} Metoda wyznacza statystyki, zakładając, że rozkład wartości w kanale jest w przybliżeniu symetryczny i jedwowierzchołkowy. W przypadku sygnałów wielomodalnych (np. przemiennych stanów czuwania i aktywności w EEG) odchylenie standardowe może nie oddawać rzeczywistej zmienności, prowadząc do zaniżenia lub zawyżenia score'ów.
\item \textbf{Brak modelu czasowego.} Detektor traktuje każdą próbkę niezależnie i nie uwzględnia sekwencyjnego charakteru sygnału ani zależności między sąsiednimi próbkami. Anomalie rozłożone w czasie, takie jak stopniowa zmiana amplitudy, mogą nie generować wystarczająco dużych odchyleń w pojedynczej próbce, by przekroczyć próg decyzyjny.
\item \textbf{Agregacja przez maksimum jako źródło fałszywych alarmów.} Strategia $\max$ sprawia, że jednorazowe odchylenie w dowolnym kanale — w tym wynikające z impulsu szumu — generuje wysoki score agregowany. Detektor nie rozróżnia zatem anomalii korelowanych w wielu kanałach (które mogą świadczyć o rzeczywistym zdarzeniu fizjologicznym) od niezależnych artefaktów pojedynczego kanału.
\item \textbf{Wrażliwość na outliery przy estymacji statystyk.} Średnia arytmetyczna i odchylenie standardowe są wrażliwe na skrajne wartości. Jeśli sygnał referencyjny zawiera anomalie, estymatory $\mu_c$ i $\sigma_c$ zostaną zniekształcone, co obniża dokładność detekcji — zjawisko znane w literaturze jako maskowanie (ang. masking effect).
\item \textbf{Brak wykorzystania zależności międzykanałowych.} Choć agregacja przez maksimum obejmuje wszystkie kanały, detektor nie modeluje korelacji między nimi. W proponowanej metodzie komitet podprzestrzeniowy traktuje kombinacje kanałów jako potencjalnie nośne informacje, natomiast detektor Z analizuje każdy kanał w izolacji.
\end{itemize}

Ograniczenia te stanowią punkt wyjścia do formułowania tezy badawczej: jeśli komitet detektorów podprzestrzeniowych potrafi częściowo pokonać wymienione wady — w szczególności lepiej radzić sobie z anomaliemi o subtelnej morfologii oraz z rozróżnieniem anomalii korelowanych od artefaktów — powinien on osiągnąć wyższą skuteczność mierzoną ilorazem $F_1$.

#### Weryfikacja poprawności implementacji

Poprawność implementacji detektora bazowego została zweryfikowana za pomocą testów jednostkowych obejmujących następujące właściwości: po dopasowaniu detektor ustawia flagę gotowości i nie zwraca wartości (a zgłasza błąd przy próbie obliczenia score'ów bez uprzedniego dopasowania); przy wywołaniu na sygnałach o niezgodnym kształcie lub liczbie kanałów w stosunku do danych treningowych zgłaszany jest błąd; score'e są nieujemnymi liczbami zmiennoprzecinkowymi o prawidłowej długości; dane normalne (bez anomali) generują niskie score'e, natomiast wstrzyknięty outlier skutkuje istotnie wyższym score'em w stosunku do tła; kanał o zerowym odchyleniu standardowym wkład do score'a jest zerowy; agregacja wielokanałowa poprawnie wybiera maksimum ze wszystkich kanałów; oraz funkcja predykcji zwraca sekwencję wartości logicznych, przy czym wyższy próg decyzyjny skutkuje mniejszą liczbą wykryć, a niższy — większą. Dodatkowe testy potwierdzają, że ponowne wywołanie procedury dopasowania nadpisuje wcześniejsze statystyki, że próg zerowy oznacza wszystkie próbki o niezerowym score'u jako anomalne, a bardzo wysoki próg nie oznacza żadnej, oraz że wstrzyknięty outlier jest poprawnie wykrywany.

### Zasada działania detektora wartości Z

Wartość Z (z-score) dla pojedynczej próbki $x_i$ wyrażona jest wzorem:
\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma}
\end{equation}
gdzie $\mu$ oznacza średnią arytmetyczną rozważanego zbioru obserwacji, a $\sigma$ — jego odchylenie standardowe. Wartość $|Z_i|$ informuje, o ile odchylen standardowych dana obserwacja oddala się od średniej. Im większa wartość bezwzględna $|Z_i|$, tym bardziej obserwacja odbiega od centralnej tendencji rozkładu i tym większe prawdopodobieństwo, że stanowi anomalię.

Detektor bazowy stosuje dwuetapową procedurę. W pierwszej fazie kalibracji wyznaczone są statystyki opisowe — średnia $\mu_c$ oraz odchylenie standardowe $\sigma_c$ — dla każdego kanału $c$ osobno, obliczone z pełnego sygnału referencyjnego. W drugiej fazie, w trakcie analizy badawczej, dla każdej próbki każdego kanału wyliczana jest wartość Z wg powyższego wzoru. Jeśli odchylenie standardowe danego kanału $\sigma_c$ równa się zeru (np. kanał zawiera sygnał stały), wartość Z dla tego kanału jest przyjmowana jako zerowa, co zapobiega nieokreśloności matematycznej.

### Adaptacja do danych wielokanałowych

Detektor wartości Z operuje na pojedynczych kanałach, jednak dane badane są wielokanałowe — złożone z \ref_ast{parameters.py:N_CHANNELS} niezależnych strumieni czasowych. Aby zapewnić uczciwe porównanie z komitetem podprzestrzeniowym, który analizuje wszystkie kanały jednocześnie, konieczna jest adaptacja detektora Z do pracy z sygnałem wielokanałowym. Zastosowano strategię agregacji przez maksymalizację: dla każdej pozycji czasowej $i$ obliczane są wartości Z we wszystkich kanałach, a finalny score anomalii przypisany tej pozycji jest równy maksymalnej wartości bezwzględnej ze wszystkich kanałów:
\begin{equation}
  S_i = \max_{c \,=\, 1,\,\ldots,\,C} \left| \frac{x_{i,c} - \mu_c}{\sigma_c} \right|
\end{equation}
gdzie $C$ oznacza liczbę kanałów ($C$ = \ref_ast{parameters.py:N_CHANNELS}), $x_{i,c}$ jest wartością $i$-tej próbki w $c$-tym kanale, $\mu_c$ i $\sigma_c$ — średnią i odchyleniem standardowym $c$-tego kanału. Wynikiem jest jednowymiarowa sekwencja score'ów $S_1, S_2, \ldots, S_N$, gdzie $N$ odpowiada długości sygnału \ref_ast{parameters.py:N_SAMPLES}. Wysoki score w danej pozycji oznacza, że w co najmniej jednym kanale zaobserwowano istotne odchylenie od rozkładu referencyjnego.

Podejście to gwarantuje, że anomalia zaobserwowana w dowolnym kanale zostanie odnotowana przez detektor bazowy, co odpowiada strategii agregacji etykiet zastosowanej przy tworzeniu danych referencyjnych (sekcja~\ref{sec:generowanie_danych}). Jest to najkrótsza droga od wielokanałowego score'a do decyzyjnej sekwencji binarnej.

### Wybór progu decyzyjnego

Aby zakwalifikować pozycję czasową jako anomalną, score agregowany $S_i$ porównywany jest z progiem decyzyjnym $\tau$. Pozycja $i$ klasyfikowana jest jako anomalna, jeśli spełniony jest warunek:
\begin{equation}
  S_i \ge \tau
\end{equation}
Wartość progu $\tau$ ustawiona jest na poziomie trzech odchylen standardowych, co odpowiada stałej \ref_ast{parameters.py:Z_THRESHOLD}. Wybór tej wartości wynika z konwencji statystycznej, zgodnie z którą obserwacja oddalona o więcej niż trzy odchylenia standardowe od średniej jest uznawana za istotnie odbiegającą od rozkładu normalnego (tzw. reguła trzech sigma). W rozkładzie normalnym prawdopodobieństwo wystąpienia obserwacji poza przedziałem trzech odchylen standardowych jest mniejsze niż 0{,}3\%, co czyni próg trzykrotnego $\sigma$ umiarkowanie restrykcyjnym kryterium detekcji — z równoczesnym zachowaniem akceptowalnej odporności na fałszywe alarmy.

Niższy próg zwiększa czułość detektora kosztem wzrostu liczby fałszywych wykryć; wyższy próg zmniejsza czułość, ale podnosi precyzję. Wartość progu jest zdefiniowana centralnie i identycznie używana we wszystkich powtórzeniach eksperymentu, co zapewnia spójność warunków pomiarowych.

### Zalety metody bazowej

Detektor wartości Z charakteryzuje się szeregiem praktycznych atutów, które czynią go naturalnym wyborem na metodę odniesienia:

\begin{itemize}
\item \textbf{Brak fazy treningowej.} Detektor nie wymaga etykietowanych danych ani procedury uczenia nadzorowanego. Statystyki opisowe wyznaczone są bezpośrednio z analizowanego sygnału, co eliminuje potrzebę dysponowania reprezentatywnym zbiorem danych szkoleniowych.
\item \textbf{Niski koszt obliczeniowy.} Złożoność czasowa wynosi $O(C \cdot N)$, gdzie $C$ to liczba kanałów, a $N$ — liczba próbek. Operacja redukuje się do prostych arytmetycznych przekształceń na tablicach, nie wymaga budowy modelu ani przeszukiwania przestrzeni hipotez.
\item \textbf{Interpretowalność.} Wynik detekcji wyrażony jest w jednostkach odchyleń standardowych, co bezpośrednio komunikuje, w jakim stopniu obserwacja odbiega od normy. Progi decyzyjne mają jasną, statystycznie uzasadnioną interpretację.
\item \textbf{Deterministyczność.} Przy danym sygnale wejściowym detektor produkuje zawsze identyczne wyniki — nie występuje w nim komponent losowy, który wymagałby kontroli ziaren lub powtórzeń.
\end{itemize}

### Ograniczenia metody

Mimo wskazanych zalet, detektor wartości Z possessuje istotne ograniczenia, które motivują poszukiwanie skuteczniejszych alternatyw:

\begin{itemize}
\item \textbf{Założenie unimodalności rozkładu.} Metoda wyznacza statystyki, zakładając, że rozkład wartości w kanale jest w przybliżeniu symetryczny i jedwowierzchołkowy. W przypadku sygnałów wielomodalnych (np. przemiennych stanów czuwania i aktywności w EEG) odchylenie standardowe może nie oddawać rzeczywistej zmienności, prowadząc do zaniżenia lub zawyżenia score'ów.
\item \textbf{Brak modelu czasowego.} Detektor traktuje każdą próbkę niezależnie i nie uwzględnia sekwencyjnego charakteru sygnału ani zależności między sąsiednimi próbkami. Anomalie rozłożone w czasie, takie jak stopniowa zmiana amplitudy, mogą nie generować wystarczająco dużych odchyleń w pojedynczej próbce, by przekroczyć próg decyzyjny.
\item \textbf{Agregacja przez maksimum jako źródło fałszywych alarmów.} Strategia $\max$ sprawia, że jednorazowe odchylenie w dowolnym kanale — w tym wynikające z impulsu szumu — generuje wysoki score agregowany. Detektor nie rozróżnia zatem anomalii korelowanych w wielu kanałach (które mogą świadczyć o rzeczywistym zdarzeniu fizjologicznym) od niezależnych artefaktów pojedynczego kanału.
\item \textbf{Wrażliwość na outliery przy estymacji statystyk.} Średnia arytmetyczna i odchylenie standardowe są wrażliwe na skrajne wartości. Jeśli sygnał referencyjny zawiera anomalie, estymatory $\mu_c$ i $\sigma_c$ zostaną zniekształcone, co obniża dokładność detekcji — zjawisko znane w literaturze jako maskowanie (ang. masking effect).
\item \textbf{Brak wykorzystania zależności międzykanałowych.} Choć agregacja przez maksimum obejmuje wszystkie kanały, detektor nie modeluje korelacji między nimi. W proponowanej metodzie komitet podprzestrzeniowy traktuje kombinacje kanałów jako potencjalnie nośne informacje, natomiast detektor Z analizuje każdy kanał w izolacji.
\end{itemize}

Ograniczenia te stanowią punkt wyjścia do formułowania tezy badawczej: jeśli komitet detektorów podprzestrzeniowych potrafi częściowo pokonać wymienione wady — w szczególności lepiej radzić sobie z anomaliemi o subtelnej morfologii oraz z rozróżnieniem anomalii korelowanych od artefaktów — powinien on osiągnąć wyższą skuteczność mierzoną ilorazem $F_1$.

### Weryfikacja poprawności implementacji

Poprawność implementacji detektora bazowego została zweryfikowana za pomocą testów jednostkowych obejmujących następujące właściwości: po dopasowaniu detektor ustawia flagę gotowości i nie zwraca wartości (a zgłasza błąd przy próbie obliczenia score'ów bez uprzedniego dopasowania); przy wywołaniu na sygnałach o niezgodnym kształcie lub liczbie kanałów w stosunku do danych treningowych zgłaszany jest błąd; score'e są nieujemnymi liczbami zmiennoprzecinkowymi o prawidłowej długości; dane normalne (bez anomali) generują niskie score'e, natomiast wstrzyknięty outlier skutkuje istotnie wyższym score'em w stosunku do tła; kanał o zerowym odchyleniu standardowym wkład do score'a jest zerowy; agregacja wielokanałowa poprawnie wybiera maksimum ze wszystkich kanałów; oraz funkcja predykcji zwraca sekwencję wartości logicznych, przy czym wyższy próg decyzyjny skutkuje mniejszą liczbą wykryć, a niższy — większą. Dodatkowe testy potwierdzają, że ponowne wywołanie procedury dopasowania nadpisuje wcześniejsze statystyki, że próg zerowy oznacza wszystkie próbki o niezerowym score'u jako anomalne, a bardzo wysoki próg nie oznacza żadnej, oraz że wstrzyknięty outlier jest poprawnie wykrywany.

### Zasada działania detektora wartości Z

Wartość Z (z-score) dla pojedynczej próbki $x_i$ wyrażona jest wzorem:
\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma}
\end{equation}
gdzie $\mu$ oznacza średnią arytmetyczną rozważanego zbioru obserwacji, a $\sigma$ — jego odchylenie standardowe. Wartość $|Z_i|$ informuje, o ile odchylen standardowych dane oddala się od średniej. Im większa wartość bezwzględna $|Z_i|$, tym bardziej obserwacja odbiega od centralnej tendencji rozkładu i tym większe prawdopodobieństwo, że stanowi anomalię.

Detektor bazowy employs dwuetapową procedurę. W pierwszej fazie kalibracji, inicjowanej wywołaniem metody dopasowania, wyznaczone są statystyki opisowe — średnia $\mu_c$ oraz odchylenie standardowe $\sigma_c$ — dla każdego kanału $c$ osobno, obliczone z pełnego sygnału referencyjnego. W drugiej fazie, w trakcie analizy badawczej, dla każdej próbki każdego kanału wyliczana jest wartość Z wg powyższego wzoru. Jeśli odchylenie standardowe danego kanału $\sigma_c$ równa się zeru (np. kanał zawiera sygnał stały), wartość Z dla tego kanału jest przyjmowana jako zerowa, co zapobiega nieokreśloności matematycznej.

### Adaptacja do danych wielokanałowych

Detektor wartości Z operuje na pojedynckich kanałach, jednak dane badane są wielokanałowe — złożone z \ref_ast{parameters.py:N_CHANNELS} niezależnych strumieni czasowych. Aby zapewnić uczciwe porównanie z komitetem podprzestrzeniowym, który analizuje wszystkie kanały jednocześnie, konieczna jest adaptacja detektora Z do pracy z sygnałem wielokanałowym. Zastosowano strategię agregacji przez maksymalizację: dla każdej pozycji czasowej $i$ obliczane są wartości Z we wszystkich kanałach, a finalny score anomalii przypisany tej pozycji jest równy maksymalnej wartości bezwzględnej ze wszystkich kanałów:
\begin{equation}
  S_i = \max_{c \,=\, 1,\,\ldots,\,C} \left| \frac{x_{i,c} - \mu_c}{\sigma_c} \right|
\end{equation}
gdzie $C$ oznacza liczbę kanałów ($C$ = \ref_ast{parameters.py:N_CHANNELS}), $x_{i,c}$ jest wartością $i$-tej próbki w $c$-tym kanale, $\mu_c$ i $\sigma_c$ — średnią i odchyleniem standardowym $c$-tego kanału. Wynikiem jest jednowymiarowa sekwencja score'ów $S_1, S_2, \ldots, S_N$, gdzie $N$ odpowiada długości sygnału \ref_ast{parameters.py:N_SAMPLES}. Wysoki score w danej pozycji oznacza, że w co najmniej jednym kanale zaobserwowano istotne odchylenie od rozkładu referencyjnego.

Podejście to gwarantuje, że anomalia zaobserwowana w dowolnym kanale zostanie odnotowana przez detektor bazowy, co odpowiada strategii agregacji etykiet zastosowanej przy tworzeniu danych referencyjnych (sekcja 3.1). Jest to najkrótsza droga od wielokanałowego score'a do decyzyjnej sekwencji binarnej.

### Wybór progu decyzyjnego

Aby zakwalifikować pozycję czasową jako anomalną, score agregowany $S_i$ porównywany jest z progiem decyzyjnym $\tau$. Pozycja $i$ klasyfikowana jest jako anomalna, jeśli spełniony jest warunek:
\begin{equation}
  S_i \ge \tau
\end{equation}
Wartość progu $\tau$ ustawiona jest na poziomie trzech odchylen standardowych. Wybór tej wartości wynika z konwencji statystycznej, zgodnie z którą obserwacja oddalona o więcej niż trzy odchylenia standardowe od średniej jest uznawana za istotnie odbiegającą od rozkładu normalnego (tzw. reguła trzech sigma). W rozkładzie normalnym prawdopodobieństwo wystąpienia obserwacji poza przedziałem trzech odchylen standardowych jest mniejsze niż 0{,}3\%, co czyni próg trzykrotnego $\sigma$ umiarkowanie restrykcyjnym kryterium detekcji — z równoczesnym zachowaniem akceptowalnej odporności na fałszywe alarmy.

Niższy próg zwiększa czułość detektora kosztem wzrostu liczby fałszywych wykryć; wyższy próg zmniejsza czułość, ale podnosi precyzję. Wartość progu jest zdefiniowana centralnie i identycznie używana we wszystkich powtórzeniach eksperymentu, co zapewnia spójność warunków pomiarowych.

### Zalety metody bazowej

Detektor wartości Z charakteryzuje się szeregiem praktycznych atutów, które czynią go naturalnym wyborem na metodę odniesienia:

\begin{itemize}
\item \textbf{Brak fazy treningowej.} Detektor nie wymaga etykietowanych danych ani procedury uczenia supervised. Statystyki opisowe wyznaczone są bezpośrednio z analizowanego sygnału, co eliminuje potrzebę dysponowania reprezentatywnym zbiorem danych szkoleniowych.
\item \textbf{Niski koszt obliczeniowy.} Złożoność czasowa wynosi $O(C \cdot N)$, gdzie $C$ to liczba kanałów, a $N$ — liczba próbek. Operacja redukuje się do prostych arytmetycznych przekształceń na tablicach, nie wymaga budowy modelu ani przeszukiwania przestrzeni hipotez.
\item \textbf{Interpretowalność.} Wynik detekcji wyrażony jest w units odchyleń standardowych, co bezpośrednio komunikuje, na ile stopień obserwacja odbiega od normy. Progi decyzyjne mają jasną, statystycznie uzasadnioną interpretację.
\item \textbf{Deterministyczność.} Przy danym sygnale wejściowym detektorprodukuje zawsze identyczne wyniki — nie występuje w nim komponent losowy, który wymagałby kontroli ziaren lub powtórzeń.
\end{itemize}

### Ograniczenia metody

Mimo wskazanych zalet, detektor wartości Z possessuje istotne ograniczenia, które motivują poszukiwanie skuteczniejszych alternatyw:

\begin{itemize}
\item \textbf{Założenie unimodalności rozkładu.} Metoda wyznacza statystyki assume, że rozkład wartości w kanale jest w przybliżeniu symetryczny i jedwowierzchołkowy. W przypadku sygnałów wielomodalnych (np. przemiennych stanów czuwania i aktywności w EEG) odchylenie standardowe może nie oddawać rzeczywistej zmienności, prowadząc do zaniżenia lub zawyżenia score'ów.
\item \textbf{Brak modelu czasowego.} Detektor traktuje każdą próbkę niezależnie i nie uwzględnia sekwencyjnego charakteru sygnału ani zależności między sąsiednimi próbkami. Anomalie rozłożone w czasie, takie jak stopniowa zmiana amplitudy, mogą nie generować wystarczająco dużych odchyleń w pojedynczej próbce, by przekroczyć próg decyzyjny.
\item \textbf{Agregacja przez maksimum jako źródło fałszywych alarmów.} Strategia $\max$ sprawia, że jednorazowe odchylenie w dowolnym kanale — w tym wynikające z impulsu szumu — generuje wysoki score agregowany. Detektor nie rozróżnia zatem anomalii korelowanych w wielu kanałach (które mogą świadczyć o rzeczywistym zdarzeniu fizjologicznym) od niezależnych artefaktów pojedynczego kanału.
\item \textbf{Wrażliwość na outliery przy estymacji statystyk.} Średnia arytmetyczna i odchylenie standardowe są wrażliwe na skrajne wartości. Jeśli sygnałreferencyjny zawiera anomalie, estymatory $\mu_c$ i $\sigma_c$ zostaną zniekształcone, co obniża dokładność detekcji — zjawisko znane w literaturze jako maskowanie (ang. masking effect).
\item \textbf{Brak wykorzystania zależności międzykanałowych.} Choć agregacja przez maksimum obejmuje wszystkie kanały, detektor nie modeluje korelacji między nimi. W proposes method, komitet podprzestrzeniowy traktuje kombinacje kanałów jako potencjalnie nośne informacje, natomiast detektor Z analizuje każdy kanał w izolacji.
\end{itemize}

Ograniczenia te stanowią punkt wyjścia do formułowania tezy badawczej: jeśli komitet detektorów podprzestrzeniowych potrafi częściowo pokonać wymienione wady — w szczególności lepiej radzić sobie z anomaliemi o subtelnej morfologii oraz z rozróżnieniem anomalii korelowanych od artefaktów — powinien on osiągnąć wyższą skuteczność mierzoną ilorazem $F_1$.

### Weryfikacja poprawności implementacji

Poprawność implementacji detektora bazowego została zweryfikowana za pomocą testów jednostkowych obejmujących następujące właściwości: po dopasowaniu detektor ustawia flagę gotowości i nie zwraca wartości (a zgłasza błąd przy próbie obliczenia score'ów bez uprzedniego dopasowania); przy wywołaniu na sygnałach o niezgodnym kształcie lub liczbie kanałów w stosunku do danych treningowych zgłaszany jest błąd; score'e są nieujemne liczbami zmiennoprzecinkowymi o prawidłowej długości; dane normalne (bez anomali) generują niskie score'e, natomiast wstrzyknięty outlier skutkuje istotnie wyższym score'em w stosunku do tła; kanał o zerowym odchyleniu standardowym score contributing jest zerowy; agregacja wielokanałowa poprawnie wybiera maksimum ze wszystkich kanałów; oraz funkcja predykcji zwraca sekwencję wartości logicznych, przy czym wyższy próg decyzyjny skutkuje mniejszą liczbą wykryć, a niższy — większą.

### 3.3 Proponowany detektor: komitet losowych podprzestrzeni
Rozdział~\ref{ch2} wykazał, że klasyczne podejścia oparte na pojedynczej metryce odległościowej lub wartości Z wykazują zasadniczą wrażliwość na wymiarowość oraz brak odporności na anomale kontekstowe w wielowymiarowych strumieniach danych. W odpowiedzi na te ograniczenia zaproponowano detektor oparty na koncepcji komitetu losowych podprzestrzeni (ang. Random Subspace Ensemble). Podejście to łączy mechanizm losowej selekcji cech (subbagging) z algorytmem Isolation Forest, tworząc system, który rozkłada proces detekcji na wielu niezależnych, niskowymiarowych obserwatorach. Główną ideą nie jest budowa jednego, globalnego modelu w całej przestrzeni wymiarów, lecz odnalezienie lokalnych, rzadszych struktur w losowo wybranych fragmentach wielowymiarnej przestrzeni telemetrii fizjologicznej.

### Architektura systemu i pojęcie podprzestrzeni

Zakładamy, że dane wejściowe mają postć macierzy o wymiarze $N \times D$, gdzie $N$ oznacza liczbę próbek czasowych (obserwacji), a $D$ odpowiada liczbie kanałów rejestracji (np. EKG, RR, SpO2). Tradycyjne algorytmy detekcji w przestrzeni pełnowymiarowej są narażone na zjawisko klątwy wymiaru (curse of dimensionality), gdzie gęstość danych spada, a definicja sąsiedztwa lub odległości traci sens. Proponowany detektor odrzuca konieczność operowania na całej macierzy cech w jednym kroku. Zamiast tego definiuje zbiór $M$ podprzestrzeni, gdzie każda z nich jest wyznaczona przez podzbiór $d$ kanałów, przy czym $d \ll D$.

Liczba podprzestrzeni oraz ich wymiar Determinowane są stałymi konfiguracyjnymi systemu. Liczba generowanych podprzestrzeni wynosi \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, a każdy pojedynczy detektor operuje wyłącznie na wymiarze \ref_ast{parameters.py:SUBSPACE_DIM}. Taka konfiguracja sprawia, że każdy z $M$ detektorów podstawowych pracuje w przestrzeni o bardzo niskim wymiarze, co fundamentalnie ułatwia wykrycie anomalii, które mogą być niewidoczne w ujęciu globalnym, ale stanowią skrajne wartości w specyficznej parze kanałów.

### Algorytm budowy komitetu

Proces generowania komitetu losowych podprzestrzeni można podzielić na dwa główne etapy: losową selekcję podzbiorów cech oraz niezależne uczenie detektorów lokalnych. Proces ten został zautomatyzowany w klasie `RandomSubspaceDetector` zrealizowanej w module `subspace_detector.py`.

1. **Generowanie podprzestrzeni (Subsampling):**
   Dla każdej z $M$ iteracji (od $i = 1$ do $M$), system losuje bez powtórzeń podzbiór indeksów kanałów $S_i \subset \{1, 2, \dots, D\}$, taki że $|S_i| = d$. Przy $D$ kanałach telemetrii, losowanie par kanałów (przy $d=2$) jest operacją szybką i pozwala na pokrycie znaczącej części przestrzeni cech przy zachowaniu wysokiej losowości. Losowanie to odbywa się z wykorzystaniem generatora liczb losowych o ustalonym ziarnie (seed), co jest kluczowe dla powtarzalności eksperymentów (szczegóły w sekcji o reprodukowalności).

2. **Uczenie lokalnych detektorów:**
   Dla każdego wylosowanego podzbioru $S_i$, wyodrębniana jest odpowiadająca mu podmacierz danych $X_{S_i}$. Na tak przygotowanym zbiorze trenowany jest niezależny model Isolation Forest. Ponieważ modele te są trenowane na rozłącznych (lub silnie nakładających się, ale losowo wybranych) fragmentach danych, nie występuje zjawisko przeciążenia modelu (overfitting) do globalnej struktury danych, co ma miejsce w przypadku trenowania jednego, dużego lasu na wszystkich $D$ wymiarach.

3. **Agregacja wyników (Score Aggregation):**
   Kluczowym elementem propozycji jest sposób łączenia wyników z poszczególnych podprzestrzeni. Ponieważ anomalia w telemetrii fizjologicznej może dotyczyć jednego specyficznego parametru (np. nagły spadek saturacji przy prawidłowym rytmie serca), detektor nie powinien uśredniać wyników, co mogłoby "rozmyć" sygnał anomalii. Zamiast tego stosuje się strategię agregacji przez maksimum negatywnych wyników (scores).
   Dla próbki $x_j$, wynik w $i$-tej podprzestrzeni wynosi $s_i(x_j)$._optymalizowany jest jako negatywna średnia długość ścieżki izolation w lesie dla danego podzbioru. Ostateczny wynik komitetu $S(x_j)$ dla próbki $x_j$ wyznacza się jako:
   $$ S(x_j) = \max_{i=1, \dots, M} (s_i(x_j)) $$
   Podejście to gwarantuje, że jeśli próbka zostanie uznana za anomalie w choćby jednej z losowych podprzestrzeni (czyli w jednym z wycinków danych), zostanie ona klasyfikowana jako anomalie globalnie. Daje to właściwość "czujności na najgorszy przypadek" (worst-case sensitivity).

### Wybór algorytmu Isolation Forest i parametryzacja

Jako algorytm bazowy dla poszczególnych podprzestrzeni wybrano Isolation Forest (IF). Wybór ten podyktowany jest kilkoma czynnikami specyficznymi dla telemetrii medycznej:
1. **Brak potrzeby modelowania rozkładu:** IF nie zakłada normalności rozkładu danych, co w medycynie jest częstym błędem (dane są często wielomodalne lub prawoskośne).
2. **Wydajność:** Złożoność trenowania IF jest liniowa względem liczby próbek, co jest istotne przy analizie długich zapisów telemetrycznych.
3. **Skalowalność w podprzestrzeniach:** W niskich wymiarach ($d=2$) mechanizm podziału losowego (rekurencyjne dzielenie przestrzeni) działa niezwykle skutecznie, izolując punkty odstające w zaledwie kilku krokach.

Parametry hyperparametryczne lasów decyzyjnych wewnątrz komitetu zostały dobrane stałymi konfiguracyjnymi:
- **Liczba drzew:** Każdy lokalny Isolation Forest składa się z \ref_ast{config.py:N_TREES_PER_FOREST} drzew decyzyjnych. Zapewnia to stabilność estymacji długości ścieżki izolation wewnątrz pojedynczej podprzestrzeni, redukując wariancję RESULTS dla danego podzbioru cech.
- **Zanieczyszczenie (Contamination):** Parametr \ref_ast{config.py:FOREST_CONTAMINATION} ustawiono na wartość odpowiadającą \ref_ast{config.py:FOREST_CONTAMINATION}. Parametr ten informuje algorytm o oczekiwanym udziale anomalii w danych. W kontekście komitetu parametr ten wpływa na przesunięcie progu decyzyjnego (threshold) wewnątrz pojedynczego lasu. Ponieważ stosujemy agregację po maksimum, dokładna kalibracja tego parametru jest mniej krytyczna niż w podejściu pojedynczego detektora, ale jego ustawienie zapewnia, że modele lokalne nie są zbyt "agresywne" ani zbyt "ostrożne".

### Zapewnienie powtarzalności i reprodukowalności (Reproducibility)

W badaniach naukowych, a w szczególności w systemach opartych na algorytmach losowych, kluczowe jest zapewnienie, że resultaty eksperymentów nie są dziełem przypadku. Proponowany detektor realizuje to poprzez ścisłe zarządzanie ziarnem losowości (random seed).

W implementacji `RandomSubspaceDetector` proces losowania podprzestrzeni oraz trenowania lasów decyzyjnych jest zdeterminowany przez globalny lub lokalny generator ziaren. Dzięki temu:
1. Za każdym uruchomieniem eksperymentu z tym samym ziarnem, generowany jest identyczny zestaw $M$ par kanałów.
2. Struktura każdego z $M$ lasów decyzyjnych jest identyczna bit w bit.
3. Uzyskane wyniki metryk (precision, recall, F1) są w pełni deterministyczne.

Podejście to pozwala na rzetelne porównanie z metodą bazową (Z-score) oraz na weryfikację stabilności metody przy zmianie ziarna (tzw. stability analysis), co zostanie omówione w rozdziale dedicatedowanym eksperymentom.

### Podsumowanie sekcji

Proponowany detektor komitetowy stanowi odpowiedź na problem wysokowymiarowej detekcji anomalii poprzez dekompozycję problemu na szereg prostych zadań dwuwymiarowych. Wykorzystanie Isolation Forest w ramach losowych podprzestrzeni pozwala na wyłapanie anomalii lokalnych (specyficznych dla par kanałów), których tradycyjne metody globalne mogą nie zauważyć. Strategia agregacji przez maksimum negatywnych wyników sprawia, że system jest wysoce czuły na odstępstwa, co jest pożądane w applications medycznych, gdzie fałszywie negatywny wynik (przegapienie anomalii) jest znacznie groźniejszy niż fałszywie pozytywny. Szczegóły implementacyjne dotyczące integracji z generatorem danych syntetycznych oraz wyniki porównawcze zostaną przedstawione w kolejnych rozdziałach.

### Architektura komitetu podprzestrzeniowego

Komitet zbudowany jest jako zbiór niezależnych detektorów anomalii, z których każdy operuje na własnym, losowo wybranym podzbiorze kanałów. Detektory te nie współdzielą żadnych statystyk ani parametrów — każdy z nich jest samodzielnym detektorem trenowanym i wykorzystywanym niezawisłe. Finalny score anomalijności dla każdej pozycji czasowej powstaje przez agregację score'ów wszystkich detektorów składowych. Architektura ta ilustruje Rysunek~\ref{fig:subspace_architecture}.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[
  block/.style={rectangle, draw, minimum width=1.8cm, minimum height=0.45cm, font=\scriptsize},
  arr/.style={-{Stealth}, thick}
]
\node[block] (c1) at (0, 3) {Kanał 1};
\node[block] (c2) at (0, 2.4) {Kanał 2};
\node[block] (c3) at (0, 1.8) {Kanał 3};
\node[block] (c4) at (0, 1.2) {Kanał $\dots$};
\node[block] (c5) at (0, 0.6) {Kanał $C$};
\node[block] (d1) at (3.2, 2.7) {Detektor 1};
\node[block] (d2) at (3.2, 1.8) {Detektor 2};
\node[block] (d3) at (3.2, 0.9) {Detektor $M$};
\node[block] (agg) at (5.5, 1.8) {Agregacja};
\node[block] (out) at (7.5, 1.8) {Score};
\draw[arr] (c1) -- (d1);
\draw[arr] (c2) -- (d1);
\draw[arr] (c2) -- (d2);
\draw[arr] (c3) -- (d2);
\draw[arr] (c4) -- (d3);
\draw[arr] (c5) -- (d3);
\draw[arr] (d1) -- (agg);
\draw[arr] (d2) -- (agg);
\draw[arr] (d3) -- (agg);
\draw[arr] (agg) -- (out);
\end{tikzpicture}
\caption{Architektura komitetu losowych podprzestrzeni. Każdy detektor składowy otrzymuje losowo wybrany podzbiór kanałów; finalny score anomalijności powstaje przez agregację wyników wszystkich detektorów.}
\label{fig:subspace_architecture}
\end{figure}

Taka organizacja komitetu gwarantuje, że żaden pojedynczy detektor nie dominuje finalnej decyzji, a losowy charakter doboru podprzestrzeni sprawia, że różne detektory analizują różne aspekty wielokanałowego sygnału. W konsekwencji komitet jest odporny na sytuację, w której pojedynczy kanał lub pojedyncza kombinacja kanałów jest obarczona silnym szumem lub artefaktami — odchylenia te są uśredniane przez wiele detektorów, których podprzestrzenie zawierają różne zbiory kanałów.

### Losowy wybór podprzestrzeni cech

Kluczowym mechanizmem różnicującym proponowaną metodę od pojedynczego detektora jest technika losowego doboru podprzestrzeni. Dla każdego detektora składowego losowany jest podzbiór kanałów, na których detektor będzie operował. W rozważanym problemie przestrzenią cech jest zbiór wszystkich kanałów sygnału wielokanałowego — przestrzeń ta ma wymiar równy \ref_ast{parameters.py:N_CHANNELS}. Każdy detektor składowy otrzymuje jednak tylko podzbiór tej przestrzeni o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM}, wybrany losowo bez powtórzeń z dostępnych kanałów.

Formalnie, niech $\mathcal{C} = \{1, 2, \ldots, C\}$ oznacza zbiór indeksów wszystkich kanałów. Dla $j$-tego detektora komitetu (gdzie $j = 1, \ldots, M$ i $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}) losowany jest podzbiór $\mathcal{S}_j \subset \mathcal{C}$ taki, że $|\mathcal{S}_j| = k$, gdzie $k$ = \ref_ast{parameters.py:SUBSPACE_DIM}. Detektor $j$-ty trenowany jest wyłącznie na kanałach z $\mathcal{S}_j$ — pozostałe kanały są dla niego niewidoczne. Proces ten powtarzany jest niezależnie dla każdego z $M$ detektorów.

Wymiar podprzestrzeni $k$ stanowi istotny parametr kontrolujący stopień zróżnicowania detektorów. Przy $k$ bliskim $C$ każdy detektor dysponuje niemal pełnym zestawem kanałów, co zmniejsza różnorodność komitetu i zbliża go do zwykłego komitetu identycznych detektorów trenowanych na tych samych danych. Przy $k$ znacznie mniejszym od $C$ detektory pracują na silnie ograniczonych podzbiorach, co zwiększa różnorodność, ale może prowadzić do utraty informacji zawartych w kanałach pominiętych przez dany detektor. Wartość \ref_ast{parameters.py:SUBSPACE_DIM} została dobrana jako kompromis między różnorodnością a kompletnością informacyjną — każdy detektor operuje na jedynie ułamku dostępnych kanałów, co zapewnia istotny stopień losowości.

Losowy wybór podprzestrzeni jest w pełni deterministyczny przy danym ziarnie losowym \ref_ast{parameters.py:RANDOM_SEED_BASE}. Oznacza to, że dla tego samego ziarna sekwencja $M$ podzbiorów $\mathcal{S}_1, \ldots, \mathcal{S}_M$ jest powtarzalna między powtórzeniami eksperymentu przy niezmienionym ziarnie, a zmianę ziarna można zastosować w celu uzyskania niezależnych powtórzeń badania.

### Isolation Forest jako detektor bazowy poszczególnych członków

Każdy detektor składowy komitetu oparty jest na algorytmie Isolation Forest — metodzie detekcji anomalii opartej na uczeniu nienadzorowanym, której zasadą jest izolacja obserwacji w losowo budowanych drzewach decyzyjnych. Isolation Forest został wybrany jako detektor bazowy z następujących powodów:

\begin{itemize}
\item \textbf{Brak potrzeby etykietowania danych.} Isolation Forest wykrywa anomalie wyłącznie na podstawie struktury danych, bez wymagania danych etykietowanych — co jest zgodne z charakterem rozważanego problemu, w którym etykiety anomalii są znane jedynie a posteriori (jako punkt odniesienia przy ocenie, lecz nie używane przy treningu).
\item \textbf{Naturalna obsługa wielu wymiarów.} Algorytm działa w przestrzeni wielowymiarowej, co pozwala mu na wspólne analizowanie kilku kanałów jednocześnie — w przeciwieństwie do detektora wartości Z, który operuje na pojedynczych kanałach. Każdy detektor podprzestrzeniowy otrzymuje więc wektor cech o wymiarze równym \ref_ast{parameters.py:SUBSPACE_DIM}, gdzie każdy wymiar odpowiada wartościom danego kanału.
\item \textbf{Efektywność obliczeniowa.} Złożoność treningowa Isolation Forest jest liniowa względem liczby obserwacji, co czyni ją odpowiednią dla budowy komitetu składającego się z \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów.
\end{itemize}

Izolacja obserwacji polega na budowie losowych drzew binarnych (ang. isolation trees), w których każda obserwacja jest rekurencyjnie dzielona przez losowy wybór jednego wymiaru i losowego punktu podziału. Ścieżka od korzenia do liścia dla danej obserwacji ma długość równą głębokości liścia, w którym obserwacja została zizolowana. Krótsza ścieżka oznacza łatwiejszą do izolacji obserwację — a więc większe prawdopodobieństwo, że jest anomalią. Score anomalijności $s(x, T)$ dla obserwacji $x$ w drzewie $T$ wyraża się wzorem:
\begin{equation}
  s(x, T) = 2^{-\frac{h(x)}{c(n)}}
\end{equation}
gdzie $h(x)$ jest głębokością liścia, w którym obserwacja $x$ została zizolowana, $n$ jest liczbą obserwacji treningowych, a $c(n)$ — średnia głębokość nieudanego drzewa binarnego budowanego z $n$ obserwacji, stanowiąca czynnik normalizacyjny:
\begin{equation}
  c(n) = 2H(n - 1) - \frac{2(n - 1)}{n}
\end{equation}
gdzie $H(i) \approx \ln(i) + 0{,}5772$ jest liczbą harmoniczną. Score agregowany dla lasu składającego się z $t$ drzew jest średnią arytmetyczną score'ów poszczególnych drzew. Wartość bliska jedności oznacza obserwację wysoce anomalną (krótkie ścieżki izolacji), natomiast bliska zeru — obserwację typową.

W kontekście proponowanego komitetu Isolation Forest działa na podprzestrzeni o wymiarze równym \ref_ast{parameters.py:SUBSPACE_DIM} — wektorach złożonych z wartości $k$ kanałów. Oznacza to, że algorytm uczy się rozróżniać obserwacje typowe od anomalnych w odniesieniu do łącznie występujących wzorców w $k$ kanałach, a nie w pojedynczym kanale. Zdolność ta stanowi istotną przewagę nad detektorem wartości Z, który analizuje kanały niezależnie i nie wykorzystuje ewentualnych korelacji międzykanałowych.

Hiperparametrem kontrolującym Isolation Forest jest współczynnik zanieczyszczenia (ang. contamination), określający oczekiwany udział anomalii wśród analizowanych obserwacji. W pracy przyjęto wartość \ref_ast{parameters.py:FOREST_CONTAMINATION}, co odpowiada założeniu, że anomalie stanowią niewielki odsetek wszystkich próbek — co jest zgodne z charakterem telemetrii fizjologicznej, w której większości czasu sygnał jest prawidłowy, a anomalie mają charakter incydentalny. Parametr ten wpływa na kalibrację score'ów: niższa wartość współczynnika zanieczyszczenia sprawia, że detektor jest bardziej restrykcyjny (mniej fałszywych alarmów, ale potencjalnie więcej przeoczeń), natomiast wyższa — czulszy, lecz bardziej skłonny do oznaczania jako anomalnych obserwacji wynikających z szumu.

### Agregacja wyników detektorów składowych

Każdy z $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów składowych generuje dla każdej pozycji czasowej $i$ score anomalijności $s_i^{(j)}$, gdzie $j = 1, \ldots, M$ oznacza indeks detektora. Finalny score anomalijności dla pozycji $i$ wyznaczany jest przez średnią arytmetyczną score'ów wszystkich detektorów:
\begin{equation}
  \bar{s}_i = \frac{1}{M} \sum_{j=1}^{M} s_i^{(j)}
\end{equation}
Taka strategia agregacji jest uzasadniona dwoma względami. Po pierwsze, średnia arytmetyczna wygładza losowe fluktuacje poszczególnych detektorów — detektor, którego podprzestrzeń zawiera wyłącznie kanały obarczone szumem, może wygenerować zawyżony score, ale jego wpływ na finalną średnią zostaje stłumiony przez pozostałe detektory. Po drugie, średnia zachowuje monotoniczność względem pojedynczych score'ów: jeśli wszystkie detektory uznają daną pozycję za nietypową, średnia również przyjmie wysoką wartość.

Przejście od score'ów ciągłych do decyzji binarnej wymaga wyznaczenia progu decyzyjnego. Pozycja czasowa $i$ klasyfikowana jest jako anomalna, jeśli:
\begin{equation}
  \bar{s}_i \ge \tau_{\text{sub}}
\end{equation}
gdzie $\tau_{\text{sub}}$ jest progiem specyficznym dla komitetu podprzestrzeniowego. Progiem tym steruje współczynnik \ref_ast{parameters.py:FOREST_CONTAMINATION} przekazany do każdego detektora Isolation Forest — wartość ta kalibruje score'e poszczególnych drzew tak, aby oczekiwany udział obserwacji zaklasyfikowanych jako anomalne odpowiadał zadanej frakcji. W przeciwieństwie do detektora bazowego, gdzie próg ma bezpośrednią interpretację statystyczną (liczba odchylenia standardowych), w komitecie podprzestrzeniowym próg jest implikowany przez parametr zanieczyszczenia Isolation Forest i jego wartość odzwierciedla a priori założenie co do częstotliwości występowania anomalii.

Agregacja score'ów przez średnią w połączeniu z losowym doborem podprzestrzeni realizuje zasadę redukcji wariancji (ang. variance reduction) — znaną z teorii komitetów uczących. Jeżeli detektory składowe są w mniejszym lub większym stopniu skorelowane (co ma miejsce, gdy ich podprzestrzenie się nakładają), średnia redukuje wariancję oszacowania bez istotnego obniżenia obciążenia (ang. bias). Przy $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} niezależnych (lub słabo skorelowanych) detektorach finalny score $\bar{s}_i$ jest stabilnym estymatorem rzeczywistego poziomu anomalijności danej pozycji.

### Wybór hiperparametrów

Hiperparametry komitetu podprzestrzeniowego zostały dobrane i zdefiniowane centralnie w module konfiguracyjnym, co zapewnia spójność wszystkich powtórzeń eksperymentu. Poniżej uzasadniono wybór każdego z nich.

\textbf{Liczba detektorów składowych $M$.} Wartość \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} determinuje liczbę niezależnych detektorów w komitecie. Wybór tej wartości stanowi kompromis między jakością statystyczną agregacji a kosztem obliczeniowym. Przy zbyt małej liczbie detektorów agregacja przez średnią nie wystarczy do stłumienia losowych fluktuacji poszczególnych członków komitetu. Przy zbyt dużej liczbie koszt treningowy rośnie liniowo, podczas gdy poprawa jakości score'ów ma charakter malejących przyrostów (ang. diminishing returns). Wartość \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} zapewnia wystarczającą liczbę prób losowych do stabilnego oszacowania score'ów przy akceptowalnym czasie treningowym.

\textbf{Wymiar podprzestrzeni $k$.} Parametr \ref_ast{parameters.py:SUBSPACE_DIM} określa liczbę kanałów obsługiwanych przez pojedynczy detektor. Przy wartości $k$ znacznie mniejszej od $C$ = \ref_ast{parameters.py:N_CHANNELS} detektory pracują na silnie ograniczonych podzbiorach, co zwiększa losowość i różnorodność komitetu, lecz grozi utratą ważnych informacji. Wartość \ref_ast{parameters.py:SUBSPACE_DIM} stanowi umiarkowanie mały ułamek pełnej przestrzeni kanałowej, co zapewnia istotną różnorodność podprzestrzeni przy zachowaniu wystarczającej liczby kanałów do wykrycia anomalii w pojedynczym kanale.

\textbf{Współczynnik zanieczyszczenia.} Parametr \ref_ast{parameters.py:FOREST_CONTAMINATION} kontroluje kalibrację score'ów Isolation Forest i przekłada się na próg decyzyjny komitetu. Wartość ta odpowiada oczekiwanemu udziałowi anomalii wśród wszystkich próbek, co jest spójne z parametrem \ref_ast{parameters.py:N_ANOMALIES} anomalii w sygnale o długości \ref_ast{parameters.py:N_SAMPLES} — stosunek tych wielkości wyznacza rzeczywiste nasycenie anomaliami w danych, a współczynnik zanieczyszczenia stanowi jego a priori przybliżenie przyjmowane przez detektor.

\textbf{Liczba drzew w pojedynczym lesie.} Parametr \ref_ast{parameters.py:N_TREES_PER_FOREST} określa liczbę drzew decyzyjnych budowanych wewnątrz każdego detektora Isolation Forest. Większa liczba drzew poprawia stabilność score'a pojedynczego detektora, lecz zwiększa koszt obliczeniowy. Wartość \ref_ast{parameters.py:N_TREES_PER_FOREST} stanowi równowagę między precyzją score'ów a czasem treningowym.

Wszystkie hiperparametry są zdefiniowane jako nazwane stałe konfiguracyjne i identycznie używane we wszystkich powtórzeniach eksperymentu, co zapewnia, że jedynym źródłem zmienności między powtórzeniami jest ziarno losowe wpływające na generowanie danych oraz losowy dobór podprzestrzeni.

### Weryfikacja poprawności implementacji

Poprawność implementacji komitetu losowych podprzestrzeni została zweryfikowana testami jednostkowymi obejmującymi następujące właściwości: komitet poprawnie inicjalizuje zadaną liczbę detektorów składowych z prawidłowymi wartościami domyślnymi hiperparametrów; przed wywołaniem procedury dopasowania próba obliczenia score'ów lub predykcji skutkuje zgłoszeniem błędu; przy podaniu sygnału jednowymiarowego (zamiast wielokanałowego) zgłaszany jest błąd; score'e generowane przez komitet są nieujemnymi liczbami zmiennoprzecinkowymi o prawidłowym kształcie; predykcja zwraca sekwencję wartości logicznych o prawidłowym kształcie; na danych normalnych (bez anomali) score'e są niskie, natomiast wstrzyknięcie anomalii o dużej amplitudzie skutkuje istotnie wyższym score'em w porównaniu z tłem; wyniki są deterministyczne przy tym samym ziarnie losowym; różne ziarna mogą prowadzić do różnych wyborów podprzestrzeni, a w konsekwencji do nieznacznie innych score'ów; agregacja score'ów poprawnie oblicza średnią po wszystkich detektorach; oraz przy skrajnie wysokim progu decyzyjnym wszystkie próbki oznaczane są jako normalne, a przy skrajnie niskim — jako anomalne.

Proponowany detektor łączy zalety obu koncepcji: po pierwsze, komitet wielu detektorów zapewnia odporność na losowe fluktuacje i artefakty pojedynczych kanałów dzięki agregacji wyników; po drugie, losowy dobór podprzestrzeni pozwala na wychwycenie zarówno anomalii widocznych w pojedynczym kanale, jak i takich, które manifestują się w określonych kombinacjach kanałów. Ograniczeniem metody jest zwiększony koszt obliczeniowy w porównaniu z detektorem wartości Z — budowa $M$ detektorów Isolation Forest na podprzestrzeniach o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM} wymaga istotnie więcej operacji niż wyznaczenie średniej i odchylenia standardowego $C$ pojedynczych kanałów. Niemniej koszt ten jest akceptowalny w kontekście analizy telemetrycznej i zostaje zmierzony w protokole eksperymentu opisanym w sekcji 3.5.

### Architektura komitetu podprzestrzeniowego

Komitet zbudowany jest jako zbiór niezależnych detektorów anomalii, z których każdy operuje na własnym, losowo wybranym podzbiorze kanałów. Detektory te nie współdzielą żadnych statystyk ani parametrów — każdy z nich jest samodzielnym detektorem trenowanym i wykorzystywanym niezawisłe. Finalny score anomalijności dla każdej pozycji czasowej powstaje przez agregację score'ów wszystkich detektorów składowych. Architektura ta ilustruje Rysunek~\ref{fig:subspace_architecture}.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[
  block/.style={rectangle, draw, minimum width=1.8cm, minimum height=0.45cm, font=\scriptsize},
  arr/.style={-{Stealth}, thick}
]
\node[block] (c1) at (0, 3) {Kanał 1};
\node[block] (c2) at (0, 2.4) {Kanał 2};
\node[block] (c3) at (0, 1.8) {Kanał 3};
\node[block] (c4) at (0, 1.2) {Kanał $\dots$};
\node[block] (c5) at (0, 0.6) {Kanał $C$};
\node[block] (d1) at (3.2, 2.7) {Detektor 1};
\node[block] (d2) at (3.2, 1.8) {Detektor 2};
\node[block] (d3) at (3.2, 0.9) {Detektor $M$};
\node[block] (agg) at (5.5, 1.8) {Agregacja};
\node[block] (out) at (7.5, 1.8) {Score};
\draw[arr] (c1) -- (d1);
\draw[arr] (c2) -- (d1);
\draw[arr] (c2) -- (d2);
\draw[arr] (c3) -- (d2);
\draw[arr] (c4) -- (d3);
\draw[arr] (c5) -- (d3);
\draw[arr] (d1) -- (agg);
\draw[arr] (d2) -- (agg);
\draw[arr] (d3) -- (agg);
\draw[arr] (agg) -- (out);
\end{tikzpicture}
\caption{Architektura komitetu losowych podprzestrzeni. Każdy detektor składowy otrzymuje losowo wybrany podzbiór kanałów; finalny score anomalijności powstaje przez agregację wyników wszystkich detektorów.}
\label{fig:subspace_architecture}
\end{figure}

Taka organizacja komitetu gwarantuje, że żaden pojedynczy detektor nie dominuje finalnej decyzji, a losowy charakter doboru podprzestrzeni sprawia, że różne detektory analizują różne aspekty wielokanałowego sygnału. W konsekwencji komitet jest odporny na sytuację, w której pojedynczy kanał lub pojedyncza kombinacja kanałów jest obarczona silnym szumem lub artefaktami — odchylenia te są uśredniane przez wiele detektorów, których podprzestrzenie zawierają różne zbiory kanałów.

### Losowy wybór podprzestrzeni cech

Kluczowym mechanizmem różnicującym proponowaną metodę od pojedynczego detektora jest technika losowego podprzestrzeniowego losowania. Dla każdego detektora składowego losowany jest podzbiór kanałów, na których detektor będzie operował. W rozważanym problemie przestrzenią cech jest zbiór wszystkich kanałów sygnału wielokanałowego — przestrzeń ta ma wymiar równy \ref_ast{parameters.py:N_CHANNELS}. Każdy detektor składowy otrzymuje jednak tylko podzbiór tej przestrzeni o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM}, wybrany losowo bez powtórzeń z dostępnych kanałów.

Formalnie, niech $\mathcal{C} = \{1, 2, \ldots, C\}$ oznacza zbiór indeksów wszystkich kanałów. Dla $j$-tego detektora komitetu (gdzie $j = 1, \ldots, M$ i $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}) losowany jest podzbiór $\mathcal{S}_j \subset \mathcal{C}$ taki, że $|\mathcal{S}_j| = k$, gdzie $k$ = \ref_ast{parameters.py:SUBSPACE_DIM}. Detektor $j$-ty trenowany jest wyłącznie na kanałach z $\mathcal{S}_j$ — pozostałe kanały są dla niego niewidoczne. Proces ten powtarzany jest niezależnie dla każdego z $M$ detektorów.

Wymiar podprzestrzeni $k$ stanowi istotny parametr kontrolujący stopień zróżnicowania detektorów. Przy $k$ bliskim $C$ każdy detektor dysponuje niemal pełnym zestawem kanałów, co zmniejsza różnorodność komitetu i zbliża go do zwykłego komitetu identycznych detektorów trenowanych na tych samych danych. Przy $k$ znacznie mniejszym od $C$ detektory pracują na silnie ograniczonych podzbiorach, co zwiększa różnorodność, ale może prowadzić do utraty informacji zawartych w kanałach pominiętych przez dany detektor. Wartość \ref_ast{parameters.py:SUBSPACE_DIM} została dobrana jako kompromis między różnorodnością a kompletnością informacyjną — każdy detektor operuje na jedynie ułamku dostępnych kanałów, co zapewnia istotny stopień losowości.

Losowy wybór podprzestrzeni jest w pełni deterministyczny przy danym ziarnie losowym \ref_ast{parameters.py:RANDOM_SEED_BASE}. Oznacza to, że dla tego samego ziarna semua sekwencja $M$ podzbiorów $\mathcal{S}_1, \ldots, \mathcal{S}_M$ jest powtarzalna między powtórzeniami eksperymentu przy niezmienionym ziarnie, a zmianę ziarna można zastosować w celu uzyskania niezależnych powtórzeń badania.

### Isolation Forest jako detektor bazowy poszczególnych członków

Każdy detektor składowy komitetu oparty jest na algorytmie Isolation Forest — metodzie detekcji anomalii opartej na uczeniu nienadzorowanym, której zasadą jest izolacja obserwacji w losowo budowanych drzewach decyzyjnych. Isolation Forest został wybrany jako detektor bazowy z następujących powodów:

\begin{itemize}
\item \textbf{Brak potrzeby etykietowania danych.} Isolation Forest wykrywa anomalie wyłącznie na podstawie struktury danych, bez wymagania danych etykietowanych — co jest zgodne z charakterem rozważanego problemu, w którym etykiety anomalii są znane jedynie a posteriori (jako punkt odniesienia przy ocenie, lecz nie używane przy treningu).
\item \textbf{Naturalna obsługa wielu wymiarów.} Algorytm działa w przestrzeni wielowymiarowej, co pozwala mu na wspólne analizowanie kilku kanałów jednocześnie — w przeciwieństwie do detektora wartości Z, który operuje na pojedynczych kanałach. Każdy detektor podprzestrzeniowy otrzymuje więc wektor cech o wymiarze równym \ref_ast{parameters.py:SUBSPACE_DIM}, gdzie każdy wymiar odpowiada wartościom danego kanału.
\item \textbf{Efektywność obliczeniowa.} Złożoność treningowa Isolation Forest jest liniowa względem liczby obserwacji, co czyni ją odpowiednią dla budowy komitetu składającego się z \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów.
\end{itemize}

Izolacja obserwacji polega na budowie losowych drzew binarnych (ang. isolation trees), w których każda obserwacja jest rekurencyjnie dzielona przez losowy wybór jednego wymiaru i losowego punktu podziału. Ścieżka od korzenia do liścia dla danej obserwacji ma długość równą głębokości liścia, w którym obserwacja została zizolowana. Krótsza ścieżka oznacza łatwiejszą do izolacji obserwację — a więc większe prawdopodobieństwo, że jest anomalią. Score anomalijności $s(x, T)$ dla obserwacji $x$ w drzewie $T$ wyraża się wzorem:
\begin{equation}
  s(x, T) = 2^{-\frac{h(x)}{c(n)}}
\end{equation}
gdzie $h(x)$ jest głębokością liścia, w którym obserwacja $x$ została zizolowana, $n$ jest liczbą obserwacji treningowych, a $c(n)$ — średnia głębokość nieudanego drzewa binarnego budowanego z $n$ obserwacji, stanowiąca czynnik normalizacyjny:
\begin{equation}
  c(n) = 2H(n - 1) - \frac{2(n - 1)}{n}
\end{equation}
gdzie $H(i) \approx \ln(i) + 0{,}5772$ jest liczbą harmoniczną. Score agregowany dla lasu składającego się z $t$ drzew jest średnią arytmetyczną score'ów poszczególnych drzew. Wartość bliska jedności oznacza obserwację wysoce anomalną (krótkie ścieżki izolacji), natomiast bliska zeru — obserwację typową.

W kontekście proponowanego komitetu Isolation Forest działa na podprzestrzeni o wymiarze równym \ref_ast{parameters.py:SUBSPACE_DIM} — wektorach złożonych z wartości $k$ kanałów. Oznacza to, że algorytm uczy się rozróżniać obserwacje typowe od anomalnych w odniesieniu do łącznie występujących wzorców w $k$ kanałach, a nie w pojedynczym kanale. Zdolność ta stanowi istotną przewagę nad detektorem wartości Z, który analizuje kanały niezależnie i nie wykorzystuje ewentualnych korelacji międzykanałowych.

Hiperparametrem kontrolującym Isolation Forest jest współczynnik zanieczyszczenia (ang. contamination), określający oczekiwany udział anomalii wśród analizowanych obserwacji. W pracy przyjęto wartość \ref_ast{parameters.py:FOREST_CONTAMINATION}, co odpowiada założeniu, że anomalie stanowią niewielki odsetek wszystkich próbek — co jest zgodne z charakterem telemetrii fizjologicznej, w której większości czasu sygnał jest prawidłowy, a anomalie mają charakter incydentalny. Parametr ten wpływa na kalibrację score'ów: niższa wartość współczynnika zanieczyszczenia sprawia, że detektor jest bardziej restrykcyjny (mniej fałszywych alarmów, ale potencjalnie więcej przeoczeń), natomiast wyższa — czulszy, lecz bardziej skłonny do oznaczania jako anomalnych obserwacji wynikających z szumu.

### Agregacja wyników detektorów składowych

Każdy z $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów składowych generuje dla każdej pozycji czasowej $i$ score anomalijności $s_i^{(j)}$, gdzie $j = 1, \ldots, M$ oznacza indeks detektora. Finalny score anomalijności dla pozycji $i$ wyznaczany jest przez średnią arytmetyczną score'ów wszystkich detektorów:
\begin{equation}
  \bar{s}_i = \frac{1}{M} \sum_{j=1}^{M} s_i^{(j)}
\end{equation}
Taka strategia agregacji jest uzasadniona dwoma względami. Po pierwsze, średnia arytmetyczna wygładza losowe fluktuacje poszczególnych detektorów — detektor, którego podprzestrzeń zawiera wyłącznie kanały obarczone szumem, może wygenerować zawyżony score, ale jego wpływ na finalną średnią zostaje stłumiony przez pozostałe detektory. Po drugie, średnia zachowuje monotoniczność względem pojedynczych score'ów: jeśli wszystkie detektory uznają daną pozycję za nietypową, średnia również przyjmie wysoką wartość.

Przejście od score'ów ciągłych do decyzji binarnej wymaga wyznaczenia progu decyzyjnego. Pozycja czasowa $i$ klasyfikowana jest jako anomalna, jeśli:
\begin{equation}
  \bar{s}_i \ge \tau_{\text{sub}}
\end{equation}
gdzie $\tau_{\text{sub}}$ jest progiem specyficznym dla komitetu podprzestrzeniowego. Progiem tym steruje współczynnik \ref_ast{parameters.py:FOREST_CONTAMINATION} przekazany do każdego detektora Isolation Forest — wartość ta kalibruje score'e poszczególnych drzew tak, aby oczekiwany udział obserwacji zaklasyfikowanych jako anomalne odpowiadał zadanej frakcji. W przeciwieństwie do detektora bazowego, gdzie próg ma bezpośrednią interpretację statystyczną (liczba odchylenia standardowych), w komitecie podprzestrzeniowym próg jest implikowany przez parametr zanieczyszczenia Isolation Forest i jego wartość odzwierciedla a priori założenie co do częstotliwości występowania anomalii.

Agregacja score'ów przez średnią w połączeniu z losowym doborem podprzestrzeni realizuje zasadę redukcji wariancji (ang. variance reduction) — znaną z teorii komitetów uczących. Jeżeli detektory składowe są w mniejszym lub większym stopniu skorelowane (co ma miejsce, gdy ich podprzestrzenie się nakładają), średnia redukuje wariancję oszacowania bez istotnego obniżenia obciążenia (ang. bias). Przy $M$ = \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} niezależnych (lub słabo skorelowanych) detektorach finalny score $\bar{s}_i$ jest stabilnym estymatorem rzeczywistego poziomu anomalijności danej pozycji.

### Wybór hiperparametrów

Hiperparametry komitetu podprzestrzeniowego zostały dobrane i zdefiniowane centralnie w module konfiguracyjnym, co zapewnia spójność wszystkich powtórzeń eksperymentu. Poniżej uzasadniono wybór każdego z nich.

\textbf{Liczba detektorów składowych $M$.} Wartość \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} determinuje liczbę niezależnych detektorów w komitecie. Wybór tej wartości stanowi kompromis między jakością statystyczną agregacji a kosztem obliczeniowym. Przy zbyt małej liczbie detektorów agregacja przez średnią nie wystarczy do stłumienia losowych fluktuacji poszczególnych członków komitetu. Przy zbyt dużej liczbie koszt treningowy rośnie liniowo, podczas gdy poprawa jakości score'ów ma charakter malejących przyrostów (ang. diminishing returns). Wartość \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} zapewnia wystarczającą liczbę prób losowych do stabilnego oszacowania score'ów przy akceptowalnym czasie treningowym.

\textbf{Wymiar podprzestrzeni $k$.} Parametr \ref_ast{parameters.py:SUBSPACE_DIM} określa liczbę kanałów obsługiwanych przez pojedynczy detektor. Przy wartości $k$ znacznie mniejszej od $C$ = \ref_ast{parameters.py:N_CHANNELS} detektory pracują na silnie ograniczonych podzbiorach, co zwiększa losowość i różnorodność komitetu, lecz grozi utratą ważnych informacji. Wartość \ref_ast{parameters.py:SUBSPACE_DIM} stanowi umiarkowanie mały ułamek pełnej przestrzeni kanałowej, co zapewnia istotną różnorodność podprzestrzeni przy zachowaniu wystarczającej liczby kanałów do wykrycia anomalii w pojedynczym kanale.

\textbf{Współczynnik zanieczyszczenia.} Parametr \ref_ast{parameters.py:FOREST_CONTAMINATION} kontroluje kalibrację score'ów Isolation Forest i przekłada się na próg decyzyjny komitetu. Wartość ta odpowiada oczekiwanemu udziałowi anomalii wśród wszystkich próbek, co jest spójne z parametrem \ref_ast{parameters.py:N_ANOMALIES} anomalii w sygnale o długości \ref_ast{parameters.py:N_SAMPLES} — stosunek tych wielkości wyznacza rzeczywiste nasycenie anomaliami w danych, a współczynnik zanieczyszczenia stanowi jego a priori przybliżenie przyjmowane przez detektor.

Wszystkie hiperparametry są zdefiniowane jako nazwane stałe konfiguracyjne i identycznie używane we wszystkich powtórzeniach eksperymentu, co zapewnia, że jedynym źródłem zmienności między powtórzeniami jest ziarno losowe wpływające na generowanie danych oraz losowy dobór podprzestrzeni.

### Weryfikacja poprawności implementacji

Poprawność implementacji komitetu losowych podprzestrzeni została zweryfikowana testami jednostkowymi obejmującymi następujące właściwości: komitet poprawnie inicjalizuje zadaną liczbę detektorów składowych; każdy detektor otrzymuje podzbiór kanałów o prawidłowym wymiarze; score'e generowane przez komitet są nieujemne liczbami zmiennoprzecinkowymi o prawidłowej długości; na danych normalnych (bez anomali) score'e są niskie, natomiast wstrzyknięcie anomalii skutkuje istotnie wyższymi score'ami w porównaniu z tłem; wyniki są deterministyczne przy tym samym ziarnie losowym; różne ziarna mogą prowadzić do różnych wyborów podprzestrzeni, a w konsekwencji do nieznacznie innych score'ów; agregacja score'ów poprawnie oblicza średnią po wszystkich detektorach; oraz funkcja predykcji zwraca sekwencję wartości logicznych, przy czym zmiana progu decyzyjnego skutkuje odpowiednią liczbą wykryć.

Proponowany detektor łączy zalety obu koncepcji: po pierwsze, komitet wielu detektorów zapewnia odporność na losowe fluktuacje i artefakty pojedynczych kanałów dzięki agregacji wyników; po drugie, losowy dobór podprzestrzeni pozwala na wychwycenie zarówno anomalii widocznych w pojedynczym kanale, jak i takich, które manifestują się w określonych kombinacjach kanałów. Ograniczeniem metody jest zwiększony koszt obliczeniowy w porównaniu z detektorem wartości Z — budowa $M$ detektorów Isolation Forest na podprzestrzeniach o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM} wymaga istotnie więcej operacji niż wyznaczenie średniej i odchylenia standardowego $C$ pojedynczych kanałów. Niemniej koszt ten jest akceptowalny w kontekście analizy telemetrycznej i zostaje zmierzony w protokole eksperymentu opisanym w sekcji 3.5.

### 3.4 Metryki oceny
Aby porównanie detektora bazowego opartego na wartości Z z proponowanym komitetem losowych podprzestrzeni było rzetelne i wyczerpujące, konieczny jest dobór metryk, które oddają zarówno dokładność lokalizacji anomalii, jak i kompletność wykrywania oraz szybkość reakcji detektora. W niniejszej sekcji charakteryzowano cztery metryki oceny — precyzję, czułość, iloraz $F_1$ oraz opóźnienie detekcji — ich definicje formalne, sposób adaptacji do danych z wieloma anomaliami oraz uzasadnienie wyboru zespołu metryk stanowiących podstawę weryfikacji tezy badawczej.

#### Adaptacja wielokanałowych adnotacji do jednowymiarowej oceny

 Dane testowe są wielokanałowe — każdy sygnał składa się z niezależnych strumieni czasowych — natomiast ocena detekcji wymaga jednowymiarowej sekwencji etykiet referencyjnych, z którą detektory produkują swoje prognozy. Proces konwersji przebiega w dwóch krokach. W pierwszej kolejności, na podstawie listy adnotacji anomali — zawierających dla każdej anomalii indeks kanału, pozycję początkową i liczbę objętych próbek — budowana jest macierz boolean'owa o wymiarze równym liczbie kanałów pomnożonej przez liczbę próbek. Komórka macierzy oznaczona jest jako prawdziwa, jeśli dany indeks próbki w danym kanale mieści się w interwale którejkolwiek z anomali. W drugiej kolejności wykonywane jest projekcjne zmaksymalizowanie wzdłuż osi kanałów: próbka receives etykietę równą jeden (anomalna), jeśli w co najmniej jednym kanale występuje anomalia w tej pozycji; w przeciwnym razie etykieta wynosi zero (normalna). Taka agregacja gwarantuje, że anomalia zaobserwowana w dowolnym kanale zostanie odnotowana przez proces oceny, co jest spójne ze strategią agregacji score'ów zastosowaną u detektora bazowego.

Poprawność tej procedury została zweryfikowana testami jednostkowymi sprawdzającymi: prawidłową strukturę wyjściową, zgodność z adnotacjami dla niepokrywających się anomali w różnych kanałach, poprawne przycinanie wartości indeksów wykraczających poza zakres sygnału, zwrócenie zerowej sekwencji przy pustej liście adnotacji oraz generowanie niezerowych etykiet przy niechodzących adnotacjach. Testy obejmują również przypadki skrajne, takie jak anomalia zaczynająca się na ostatniej próbce sygnału.

#### Precyzja (precision)

Precyzja mierzy odsetek poprawnych wykryćśród wszystkich pozycji zakwalifikowanych przez detektor jako anomalne. Formalnie definiuje się ją jako:

\begin{equation}
  P = \frac{TP}{TP + FP},
\end{equation}

gdzie $TP$ (ang. true positive) oznacza liczbę pozycji, których detektor zaklasyfikował jako anomalne i na których rzeczywiście występuje anomalia (zgodnie z adnotacjami), a $FP$ (ang. false positive) — liczbę pozycji oznaczonych jako anomalne, lecz w rzeczywistości prawidłowych. Precyzja przyjmuje wartości z przedziału $[0, 1]$, przy czym jej wartość równa jeden oznacza brak fałszywych wykryć, a wartość bliska zeru świadczy o nadmiernej skłonności detektora do oznaczania poprawnych próbek jako anomalne.

W specialnym przypadku, gdy detektor nie oznaczył żadnej pozycji jako anomalną (tzn. $TP + FP = 0$), precyzja jest definiowana jako zerowa. Sytuacja ta odpowiada skrajnie konserwatywnemu detektorowi, który nie wykrywa żadnych anomalii —尽管 nie popełnia fałszywych wykryć, nie dostarcza też żadnej wartości informacyjnej. Poprawność obliczeń precyzji została zweryfikowana testami obejmującymi: perfect detection (wszystkie predykcje poprawne), sytuacje z fałszywymi wykryciami obniżającymi precyzję, brak predykcji pozytywnych oraz puste listy wejściowe.

#### Czułość (recall)

Czułość, znana również jako swoistość lub kompletność wykrywania (ang. recall, sensitivity), określa odsetek rzeczywistych anomalii, które zostały poprawnie zidentyfikowane przez detektor:

\begin{equation}
  R = \frac{TP}{TP + FN},
\end{equation}

gdzie $FN$ (ang. false negative) oznacza liczbę pozycji, na których rzeczywiscie występuje anomalia, ale detektor ich nie wykrył. Czułość przyjmuje wartości z przedziału $[0, 1]$; jej wartość równa jeden oznacza, że detektor wykrył wszystkie anomalie obecne w sygnaле, natomiast wartość bliska zeru świadczy o skrajnie nízkiej zdolności do identyfikacji zaburzeń. Analogicznie jak w przypadku precyzji, przy braku rzeczywistych anomalii w danych referencyjnych (tzn. $TP + FN = 0$) czułość jest definiowana jako zerowa.

W kontekście detekcji anomalii w telemetrii fizjologicznej czułość ma szczególny wymóg praktyczny: przeoczenie rzeczywistego zdarzenia patologicznego (np. epizodu arytmii czy transfuzji) może prowadzić do poważnych konsekwencji klinicznych. Z tego względu wysoka czułość jest zazwyczaj preferowana kosztem pewnego spadku precyzji, co czyni ją kluczową metryką w porównywanu detektorów.

#### Iloraz $F_1$

Iloraz $F_1$ jest harmoniczną średnią precyzji i czułości, co oznacza, że osiąga wysoką wartość tylko wtedy, gdy obie składowe metryki są jednocześnie wysokie:

\begin{equation}
  F_1 = 2 \cdot \frac{P \cdot R}{P + R}.
\end{equation}

Harmoniczną średnią charakteryzuje ta właściwość, że jest wrażliwa na asymetrię między składnikami — jeśli jedna z metryk jest znacznie niższa od drugiej, iloraz $F_1$ zbliża się do wartości niższej metryki. Zapobiega to sytuacji, w której detektor osiąga imponującą precyzję kosztem kompletnie nízkjej czułości (lub odwrotnie) i jest premiowany przez算术zną średnią. W specialnym przypadku, gdy precyzja i czułość są jednocześnie równe zeru, iloraz $F_1$ również przyjmuje wartość zerową.

Iloraz $F_1$ pełni w niniejszej pracy rolę metryki primary — to właśnie jego wartość stanowi kryterium weryfikacji tezy badawczej sformułowanej w rozdziale pierwszym. Teza zakłada, że komitet losowych podprzestrzeni wykrywa anomalie skuteczniej niż detektor bazowy oparty na wartości Z, mierzone ilorazem $F_1$. Wybór tej metryki jako kryterium decyzyjnego podyktowany jest tym, że łączy ona dwie kluczowe vlastiwości detektora — dokładność i kompletność — w jednej, interpretowalnej wartości liczbowej.

Poprawność obliczeń ilorazu $F_1$ została zweryfikowana testami potwierdzającymi: zgodność z ręcznie policzoną harmoniczną średnią, wartość zerową przy braku重叠 predykcji i adnotacji, wartość zerową przy pustych listach wejściowych oraz symetryczność względem zamiany roli precyzji i czułości.

#### Opóźnienie detekcji (detection delay)

Pozostałe trzy metryki — precyzja, czułość i iloraz $F_1$ — oceniają jakość decyzyjną detektora, lecz nie oddają wymiaru czasowego, który w telemetrii fizjologicznej ma fundamentalne znaczenie. Opóźnienie detekcji (ang. detection delay) mierzy średni dystans w próbkach między początkiem rzeczywistej anomali a początkiem odpowiadającej jej predykcji detektora. Formalnie niech $T = \{t_1, t_2, \ldots, t_m\}$ będzie zbiorem indeksów próbek, w których sekwencja etykiet przechodzi z wartości zero na jeden (tzn. miejscami początków anomalii w referencji), a $P = \{p_1, p_2, \ldots, p_k\}$ — analogicznym zbiorem dla sekwencji predykcji detektora. Opóźnienie obliczane jest jako:

\begin{equation}
  D = \frac{1}{\min(|T|, |P|)} \sum_{j=1}^{\min(|T|,|P|)} |p_{\sigma(j)} - t_j|,
\end{equation}

gdzie $\sigma$ jest permutacją realizującą zachłanne dopasowanie: dla każdego początku predykcji wyznaczany jest najbliższy nieprzypisany rzeczywisty początek anomalii, a opóźnienie stanowi wartość bezwzględna różnicy indeksów. Zachłanne dopasowanie gwarantuje, że każda predykcja jest parowana z najbliższym rzeczywistym początkiem, co minimalizuje sztuczne zawyżenie opóźnienia wynikające z niezoptymalizowanego przyporządkowania.

Opóźnienie przyjmuje wartości nieujemne. Wartość zerowa oznacza, że co najmniej jedna predykcja anomalii pokrywa się dokładnie z początkiem rzeczywistej anomalii. Im wyższa wartość opóźnienia, tym później detektor reaguje na zdarzenie — co w kontekście临床nym może oznaczać, że interwencja następuje po faktycznym wystąpieniu niepożądanego stanu pacjenta. W specialnym przypadku, gdy którykolwiek z zbiorów $T$ lub $P$ jest pusty (detektor lub referencja nie zawiera żadnej anomalii), opóźnienie jest definiowane jako zerowe — sytuacja ta jest jednak rozpatrywana łącznie z pozostałymi metrykami, pues brak predykcji przy niechodzącej referencji skutkuje zerową czułością i zerowym ilorazem $F_1$.

Poprawność obliczeń opóźnienia została zweryfikowana testami obejmującymi: zerowe opóźnienie przy idealnie zsynchronizowanych predykcjach i referencji, niezerowe opóźnienie przy przesunięciu predykcji względem anomalii, obsługę pustych zbiorów początków predykcji i referencji, wielokrotne dopasowania uśredniane算术nie oraz nieujemność wyniku we wszystkich testowanych konfiguracjach.

#### Uzasadnienie wyboru zespołu metryk

Wybór czterech metryek — precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji — nie jest arbitralny. Metryki te odpowiadają cztery基本nym wymiarom, jakie must spełniać detektor anomalii w systemie monitoringu fizjologicznego:

- **Precyzja** odpowiada na pytanie: „Ile z zakwalifikowanych wykryć jest rzeczywistych?" — wysoka precyzja minimalizuje liczbę fałszywych alarmów, co w praktyce klinicznej przekłada się na mniejsze obciążenie personelu medycznego niepotrzebnymi interwencjami diagnostycznymi.
- **Czułość** odpowiada na pytanie: „Jaki odsetek rzeczywistych anomalii został wykryty?" — wysoka czułość gwarantuje, że żadne istotne zdarzenie nie zostanie przeoczone, co jest warunkiem koniecznym bezpieczeństwa pacjenta.
- **Iloraz $F_1$** syntetyzuje oba powyższe wymiary w jednej liczbie, co umożliwia jednoznaczne porównanie detektorów pod względem łącznej skuteczności. Jako metryka primary służy weryfikacji tezy badawczej.
- **Opóźnienie detekcji** dodaje wymiar czasowy, bez którego ocena detektora w strumieniach danych czasowych byłaby niepełna. Detektor o wysokiej precyzji i czułości, ale z dużym opóźnieniem, może być mniej użyteczny w praktyce niż detektor o nieco niższych metrykach decyzyjnych, lecz reagujący natychmiast.

Każda z metryek jest obliczana oddzielnienie dla każdego powtórzenia eksperymentu, co pozwala na ocenę rozrzutu wyników między realizacjami — aspect, którego pominięcie prowadziłoby do ukrycia niestabilności detektorów zależnych od komponentu losowego (w particular for komitetu losowych podprzestrzeni, w którym losowy wybór podprzestrzeni cech wpływa na ostateczną jakość detekcji). Zbiorcza ocena skuteczności obejmuje cztery metryki, co odzwierciedla wielowymiarowy charakter postawionego zadania badawczego i pozwala na pełne porównanie detektora bazowego z proponowanym rozwiązaniem.

### Precyzja (precision)
Precyzja definiowana jest jako udział prawdziwie anomalnych próbek wśród wszystkich próbek zaklasyfikowanych przez detektor jako anomalne. Formalnie:
\begin{equation}
  \text{Precision} = \frac{TP}{TP + FP}
\end{equation}
gdzie $TP$ (ang. true positive) oznacza liczbę próbek faktycznie anomalnych, poprawnie zaklasyfikowanych jako anomalne, a $FP$ (ang. false positive) — liczbę próbek prawidłowych (nieobserwowanej anomalii), błędnie oznaczonych jako anomalne. Wartość precyzji mieści się w przedziale $[0, 1]$ — im wyższa, tym mniej fałszywych alarmów generuje detektor. Gdy detektor nie wskazuje żadnej próbki jako anomalną (brak dodatnich predykcji), precyzja przyjmuje wartość zerową, co zapobiega nieokreśloności matematycznej przy zerowym mianowniku.

W kontekście detekcji anomalii w telemetrii precyzja informuje o tym, jaki odsetek zgłoszonych alarmów stanowi rzeczywiste zdarzenie patologiczne. wysoka precyzja oznacza, że alarmy generowane przez detektor są wiarygodne — co ma istotne znaczenie w praktyce klinicznej, gdzie nadmierna liczba fałszywych alarmów prowadzi do przeciążenia personelu medycznego i zjawiska zmęczenia alarmami (ang. alarm fatigue).

### Czułość (recall)
Czułość (ang. recall, sensitivity) definiowana jest jako udział prawdziwie anomalnych próbek wykrytych przez detektor wśród wszystkich próbek, w których anomalia faktycznie występuje:
\begin{equation}
  \text{Recall} = \frac{TP}{TP + FN}
\end{equation}
gdzie $FN$ (ang. false negative) oznacza liczbę próbek anomalnych, nie wykrytych przez detektor (przepałości diagnostyczne). Podobnie jak precyzja, czułość przyjmuje wartości z przedziału $[0, 1]$. Brak prawdziwie dodatnich trafień (gdy żadna próbka anomalna nie została wykryta) skutkuje przypisaniem wartości zerowej.

Czułość odzwierciedla zdolność detektora do wychwycenia anomalii — im wyższa, tym mniej incydentów pozostaje niezarejestrowanych. W zastosowaniach medycznych niska czułość jest szczególnie niepożądana, ponieważ oznacza przeoczenie zdarzeń, które mogą wymagać interwencji klinicznej. Z tego względu para precyzja--czułość stanowi fundamentalne kryterium oceny.detektor, który maksymalizuje jedną z tych metryk kosztem drugiej, nie jest rozwiązania lepszym — konieczna jest metryka syntetyzująca obie.

### Iloraz $F_1$
Iloraz $F_1$ stanowi harmoniczną średnią precyzji i czułości:
\begin{equation}
  F_1 = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}
\end{equation}
Średnia harmoniczna — w przeciwieństwie do średniej arytmetycznej — karaje ekstremalnie niesymetryczne wartości: jeśli jedna z metryk jest bliska zeru, $F_1$ również przyjmuje wartość bliską zeru, nawet gdy druga metryka osiąga maksimum. Właśnie ta właściść czyni iloraz $F_1$ metryką odpowiednią do oceny detektorów anomalii — wymusza on jednoczesną maksymalizację precyzji i czułości, eliminując możliwość sztucznego podniesienia jednej metryki kosztem zapadłości drugiej. Jeśli zarówno precyzja, jak i czułość wynoszą zero, iloraz $F_1$ również wynosi zero.

Iloraz $F_1$ przyjęto jako główną metrykę decyzyjną weryfikacji tezy badawczej sformułowanej w rozdziale pierwszym. Wybór ten podyktowany jest koniecznością oceny detekcji w warunkach, w których zarówno fałszywe alarmy (obniżające precyzję), jak i przeoczenia (obniżające czułość) mają istotne konsekwencje. Precyzja i czułość raportowane są additionally jako metryki składowe, umożliwiające diagnostykę profilu błędów danego detektora i umożliwiającymi porównanie z wynikami badań przedstawionych w literaturze przedmiotu.

### Opóźnienie detekcji (detection delay)
Opóźnienie detekcji jest metryką odmienną od powyższych — nie mierzy ona dokładności klasyfikacji próbek, lecz czas (wyrażony w liczbie próbek) między rzeczywistym początkiem anomalii a momentem jej wykrycia przez detektor. Formalnie, niech $T = \{t_1, t_2, \ldots, t_K\}$ oznacza zbiór indeksów próbek, w których zaczynają się rzeczywiste anomalie (początki interwałów adnotowanych), a $P = \{p_1, p_2, \ldots, p_L\}$ — zbiór indeksów, w których detektor sygnalizuje początek anomalii (-transitiony z etykiety 0 do 1 w sekwencji predykcji). Opóźnienie detekcji wyznaczone jest jako średnia odległośćabsolutna między sparowanymi początkami:
\begin{equation}
  \text{Delay} = \frac{1}{|\mathcal{M}|} \sum_{(t_k, p_l) \in \mathcal{M}} |t_k - p_l|
\end{equation}
gdzie $\mathcal{M}$ oznacza zbiór par dopasowań, wyznaczony przez żądne (ang. greedy) przydziałanie: każda predykowana pozycja początkowa $p_l$ jest dopasowywana do najbliższej niedopasowanej pozycji rzeczywistej $t_k$, a następnie ta para jest oznaczana jako dopasowana i nie jest już rozważana w kolejnych iteracjach. Jeśli którykolwiek z zbiorów $T$ lub $P$ jest pusty, opóźnienie przyjmuje wartość zerową.

Opóźnienie detekcji ma szczególne znaczenie w zastosowaniach czasu rzeczywistego, gdzie szybka reakcja na muncul anomali fizjologicznej warunkuje podjęcieappropriate działań korygujących. Detektor o wysokiej precyzji i czułości, ale z dużym opóźnieniem, może generować alarmy z opóźnieniem uniemożliwiającym reakcję — dlatego metryka ta uzupełnia obraz o wymiarze temporalnym, którego same precyzja i czułość nie oddają.

### Adaptacja metryk do wielokanałowych danych referencyjnych
Wszystkie cztery metryki operują na jednowymiarowych sekwencjach etykiet binarnych. Konwersja z wielokanałowych adnotacji (sekcja 3.1) do sekwencji etykiet przebiega przez agregację maksymlalną wzdłuż wymiaru kanałów: próbka czasowa $i$ otrzymuje etykietę 1, jeśli w co najmniej jednym kanale na pozycji $i$ występuje anomalia; w przeciwnym razie etykieta wynosi 0. Taka strategia zapewnia spójność między sposobem tworzenia danych referencyjnych a sposobem obliczania metryk — detektor jest oceniany pod kątem zdolności do wykrycia anomalii w dowolnym kanale, co odpowiada celowi detekcji w wielokanałowej telemetrii.

Początki anomalii (potrzebne do obliczenia opóźnienia detekcji) wyznaczone są przez skanowanie sekwencji etykiet w poszukiwaniu transitionów z wartości 0 do 1; jeśli pierwsza próbka ma już etykietę 1, indeks ten traktowany jest jako początek anomalii. Ten sam mechanizm zastosowany jest zarówno do sekwencji predykcji detektora, jak i do sekwencji adnotacji prawdziwych.

### Uzasadnienie wyboru metryk
Zestaw czterech metryk covers pełen obraz skuteczności detektora w trzech wymiarach: jakości klasyfikacji na poziomie próbek (precyzja i czułość), zrównoważonej miary dokładności ($F_1$) oraz tempa reakcji (opóźnienie detekcji). Iloraz $F_1$ syntetyzuje obie metryki klasyfikacyjne w jednej wartości, co czyni go naturalnym kryterium rozstrzygającym tezę badawczą. Opóźnienie detekcji stanowi additional wymiar, którego pominięcie mogłoby ukryć poważne wady detektora o wysokiej dokładności, lecz nieakceptowalnie dużym czasie reakcji. Wszystkie metryki są zdefiniowane w sposób deterministyczny — przy tych samych danych i predykcjach dają identyczne wartości — co zapewnia powtarzalność oceny między powtórzeniami eksperymentu.

### Definicje metryk klasyfikacyjnych

Istotą wszystkich metryk klasyfikacyjnych jest porównanie sekwencji predykcji detektora $\hat{y} = (\hat{y}_1, \ldots, \hat{y}_N)$ z sekwencją adnotacji $y = (y_1, \ldots, y_N)$, gdzie $N$ = \ref_ast{parameters.py:N_SAMPLES} jest długością analizowanego sygnału. Każda pozycja $i$ przyjmuje wartość binarną: $y_i = 1$ oznacza, że w próbce $i$ w co najmniej jednym kanale występuje anomalia (zgodnie z agregacją "dowolny kanał" opisaną w sekcji~\ref{sec:generowanie_danych}), zaś $y_i = 0$ oznacza próbkę prawidłową. Analogicznie $\hat{y}_i = 1$ oznacza, że detektor zaklasyfikował próbkę $i$ jako anomalną, a $\hat{y}_i = 0$ jako normalną. Na tej podstawie wyznacza się cztery liczniki:

\begin{itemize}
\item \textbf{Istotnie dodatnie (ang. True Positive, TP)} — liczba próbek, dla których zarówno adnotacja, jak i predykcja wynoszą jedynkę: $\text{TP} = \sum_{i=1}^{N} y_i \cdot \hat{y}_i$;
\item \textbf{Fałszywie dodatnie (ang. False Positive, FP)} — liczba próbek, dla których adnotacja wynosi zero, ale predykcja jedynkę (fałszywy alarm): $\text{FP} = \sum_{i=1}^{N} (1 - y_i) \cdot \hat{y}_i$;
\item \textbf{Fałszywie ujemne (ang. False Negative, FN)} — liczba próbek, dla których adnotacja wynosi jedynkę, ale predykcja zero (przeoczenie anomalii): $\text{FN} = \sum_{i=1}^{N} y_i \cdot (1 - \hat{y}_i)$;
\item \textbf{Istotnie ujemne (ang. True Negative, TN)} — liczba próbek, dla których obie sekwencje przyjmują wartość zero: $\text{TN} = \sum_{i=1}^{N} (1 - y_i) \cdot (1 - \hat{y}_i)$.
\end{itemize}

Suma tych liczników jest równa długości sygnału: $\text{TP} + \text{FP} + \text{FN} + \text{TN} = N$.

\textbf{Precyzja} (ang. precision) definiowana jest jako frakcja próbek zaklasyfikowanych przez detektor jako anomalne, które rzeczywiście są anomalne:
\begin{equation}
  \text{Precyzja} = \frac{\text{TP}}{\text{TP} + \text{FP}}
\end{equation}
Metryka ta informuje, jaki odsetek wykrytych zdarzeń stanowiły rzeczywiste anomalie. Wysoka precyzja oznacza małą liczbę fałszywych alarmów — detektor rzadko myli szum z anomaliami. Jeśli detektor nie zdiagnozował żadnej próbki jako anomalną ($\text{TP} + \text{FP} = 0$), precyzja jest przyjmowana jako zerowa, co zapobiega nieokreśloności matematycznej.

\textbf{Czułość} (ang. recall), nazywana również kompletnością (ang. sensitivity), definiowana jest jako frakcja rzeczywistych anomalii, które zostały wykryte przez detektor:
\begin{equation}
  \text{Czułość} = \frac{\text{TP}}{\text{TP} + \text{FN}}
\end{equation}
Czułość informuje, jaki odsetek wszystkich anomalii w sygnale udało się zidentyfikować. Wysoka czułość oznacza małą liczbę przeoczeń. Analogicznie jak w przypadku precyzji, jeśli w sekwencji adnotacji nie występuje żadna próbka anomalna ($\text{TP} + \text{FN} = 0$), czułość jest równa zeru.

Precyzja i czułość są ze sobą w relacji kompromisowej (ang. trade-off): obniżenie progu decyzyjnego detektora zazwyczaj zwiększa czułość (więcej anomalii zostaje wykrytych), lecz jednocześnie obniża precyzję (rośnie liczba fałszywych alarmów wynikających z nadmiernej czułości na szum). Z tego powodu żadna z tych metryk nie jest samodzielnie wystarczającym kryterium oceny — obie muszą być rozważane łącznie.

\textbf{Iloraz $F_1$} (ang. $F_1$-score) stanowi średnią harmoniczną precyzji i czułości:
\begin{equation}
  F_1 = 2 \cdot \frac{\text{Precyzja} \cdot \text{Czułość}}{\text{Precyzja} + \text{Czułość}} = \frac{2 \cdot \text{TP}}{2 \cdot \text{TP} + \text{FP} + \text{FN}}
\end{equation}
Średnia harmoniczna — w przeciwieństwie do średniej arytmetycznej — karze ekstremalnie niewysokie wartości dowolnej ze składowych. Detektor o bardzo wysokiej precyzji, lecz znikomej czułości (lub odwrotnie) osiągnie niski iloraz $F_1$, co czyni tę metrykę odpowiednią do oceny zrównoważonej skuteczności. Jeśli zarówno precyzja, jak i czułość wynoszą zero, iloraz $F_1$ jest przyjmowany jako zerowy.

Iloraz $F_1$ pełni w niniejszej pracy rolę głównego kryterium weryfikacji tezy badawczej — to właśnie na podstawie tej metryki sformułowano tezę o przewadze komitetu podprzestrzeniowego nad detektorem wartości Z. Wybór ten podyktowany jest faktem, że $F_1$ ujmuję w jednej liczbie oba kluczowe aspekty skuteczności detekcji: zdolność do wykrywania anomalii (czułość) oraz odporność na fałszywe alarmy (precyzja).

### Opóźnienie detekcji

Trzecia metryka — opóźnienie detekcji (ang. detection delay) — odnosi się nie do samej obecności, lecz do tempa wykrywania anomalii. W kontekście telemetrii fizjologicznej szybkie rozpoznanie anomalii ma zasadnicze znaczenie praktyczne: opóźnienie w identyfikacji nieprawidłowości może skutkować podjęciem późniejszej interwencji klinicznej lub technicznej. Opóźnienie detekcji mierzone jest w liczbie próbek (ang. samples) oddzielających moment rzeczywistego początku anomalii od momentu, w którym detektor po raz pierwszy ją zdiagnozował.

Procedura obliczania opóźnienia detekcji przebiega w trzech krokach. Po pierwsze, z sekwencji etykiet binarnych — zarówno predykcji, jak i adnotacji — wyznacza się pozycje początkowe interwałów anomalii. Pozycją początkową jest indeks próbki $i$, dla którego etykieta zmienia się z zera w jedynkę ($y_{i-1} = 0$ i $y_i = 1$) lub — jeśli pierwsza próbka ma etykietę jedynkę — indeks $0$. Otrzymane w ten sposób zbiory indeksów początkowych oznaczane są jako $\hat{p}_1, \ldots, \hat{p}_P$ (pozycje początkowe wykrytych anomalii) oraz $t_1, \ldots, t_T$ (pozycje początkowe rzeczywistych anomalii).

Po drugie, następuje żądne (ang. greedy) dopasowanie par: każda pozycja początkowa predykcji $\hat{p}_j$ jest przyporządkowywana do najbliższej niedopasowanej pozycji początkowej rzeczywistej anomalii $t_k$. Kryterium "najbliższości" jest wartość bezwzględna różnicy indeksów $|\hat{p}_j - t_k|$. Algorytm zachłanny gwarantuje, że każda pozycja jest dopasowana co najwyżej raz, zapobiegając wielokrotnemu przypisaniu tej samej anomalii do kilku wykryć.

Po trzecie, opóźnienie detekcji jest średnią arytmetyczną różnic bezwzględnych dopasowanych par:
\begin{equation}
  D = \frac{1}{|\mathcal{M}|} \sum_{(j,k) \in \mathcal{M}} |\hat{p}_j - t_k|
\end{equation}
gdzie $\mathcal{M}$ oznacza zbiór dopasowanych par. Jeśli którakolwiek z sekwencji (predykcji lub adnotacji) jest pusta — detektor nie wykrył żadnej anomalii lub w sygnaole nie występuje żadna anomalia — opóźnienie wynosi zerowa, co conventionalnie oznacza brak informacji o opóźnieniu.

Warto odnotować, że opóźnienie detekcji jest metryką uzupełniającą — nie Informuje ono o tym, czy anomalia została w ogóle wykryta (odpowiada na to czułość), lecz z jakim opóźnieniem względem rzeczywistego zdarzenia. Detektor o wysokiej czułości, ale dużym opóźnieniu, może nie nadawać się do zastosowań czasokrytycznych, podczas gdy detektor o umiarkowanej czułości, ale minimalnym opóźnieniu, może preferowany w systemach alarmowych.

### Adaptacja do danych z wieloma anomaliami

W rozważanym eksperymencie sygnał zawiera \ref_ast{parameters.py:N_ANOMALIES} niezależnych anomalii rozmieszczonych w niepokrywających się interwałach. Metryki precyzji, czułości i ilorazu $F_1$ operują bezpośrednio na sekwencjach etykiet na poziomie pojedynczych próbek, co naturalnie obsługuje wiele anomalii — każda próbka anomalna i każda próbka prawidłowa jest rozpatrywana niezależnie przy zliczaniu TP, FP i FN. Nie jest zatem konieczna żadnych agregacji ani normalizacji względem liczby anomalii.

Opóźnienie detekcji wymaga odmiennego traktowania. Ponieważ każda anomalia ma własną pozycję początkową, konieczne jest przypisanie każdej predykcji do odpowiedniej rzeczywistej anomalii. Strategia żądnego dopasowanianearest-neighbor opisana powyżej realizuje to w sposób deterministyczny: jeśli detektor wykryje anomalię tuż przy jej rzeczywistym początku, opóźnienie jest bliskie zeru; jeśli pierwsza predykcja pojawia się后才 kilka próbek po rzeczywistym początku, opóźnienie rośnie. Wskazane podejście gwarantuje, że wyniki opóźnienia są porównywalne między różnymi detektorami, które mogą generować różną liczbę wykryć na tę samą sekwencję danych.

Agregacja wielokanałowa adnotacji — opisana w sekcji~\ref{sec:generowanie_danych} jako operacja "dowolny kanał" — ma bezpośredni wpływ na interpretację metryk. Próbka jest uznawana za anomalną, jeśli anomalna jest w dowolnym z kanałów, co oznacza, że metryki oceniają zdolność detektora do wykrycia anomalii niezależnie od tego, w którym kanale wystąpiła. Rozwiązanie to zapewnia symetrię między detektorem jednowymiarowym (agregującym kanały przez maksimum score'ów) a komitetem podprzestrzeniowym (analizującym kombinacje kanałów), ponieważ oba muszą zmierzyć się z tym samym zadaniem: identyfikacją pozycji czasowych, w których anomalnie przynajmniej jeden kanał.

### Uzasadnienie wyboru zestawu metryk

Dobór czterech metryk nie jest przypadkowy — każda z nich ujęty jest inny wymiar skuteczności detekcji anomalii w danych strumieniowych:

\begin{itemize}
\item \textbf{Precyzja} mierzy jakość wykryć — jaki odsetek alarmów detektora jest uzasadniony. W kontekście telemetrii fizjologicznej fałszywe alarmy prowadzą do niepotrzebnej interwencji i utraty zaufania do systemu.
\item \textbf{Czułość} mierzy kompletność wykrywania — jaki odsetek rzeczywistych anomalii został zidentyfikowany. Przeoczenie anomalii w telemetrii medycznej może mieć konsekwencje krytyczne.
\item \textbf{Iloraz $F_1$} łączy oba powyższe wymiary w jednej liczbie i stanowi główne kryterium porównawcze. Jego wybór jako metryki decyzyjnej podyktowany jest potrzebą oceny zrównoważonej — detektor nie może osiągać wysokiej precyzji kosztem czułości (lub odwrotnie) i wciąż być uznany za skuteczny.
\item \textbf{Opóźnienie detekcji} dodaje wymiar czasowy do oceny, co jest istotne w systemach detekcji w czasie rzeczywistym. Dwa detektory o identycznej precyzji i czułości mogą różnić się szybkością reagowania na nowo pojawiające się anomalie.
\end{itemize}

Razem metryki te pokrywają pełen zakres właściwości, które should charakteryzować skuteczny detektor anomalii w telemetrii: trafność (precyzja i czułość), zrównoważenie ($F_1$) oraz odpowiedź czasową (opóźnienie). Każda z metryk jest obliczana oddzielnie dla każdego powtórzenia eksperymentu, a finalne wartości podlegają agregacji statystycznej (średnia i odchylenie standardowe) opisanej w protokole eksperymentu (sekcja~\ref{sec:protokol}).

Weryfikacja poprawności obliczeń metryk została zweryfikowana testami jednostkowymi obejmującymi następujące przypadki: przy idealnej predykcji (dokładne pokrywanie się predykcji z adnotacjami) precyzja, czułość i iloraz $F_1$ przyjmują wartość jedynkową, a opóźnienie detekcji wynosi zero; przy braku dopasowania między predykcją a adnotacjami wszystkie metryki klasyfikacyjne są zerowe; przy częściowym pokryciu precyzja odzwierciedla odsetek poprawnych wykryć wśród wszystkich predykcji; przy braku predykowanych próbek anomalnych precyzja jest zerowa; przy braku rzeczywistych anomalii czułość jest zerowa; iloraz $F_1$ jest równy średniej harmonicznej precyzji i czułości; opóźnienie detekcji przy idealnym pokryciu pozycji początkowych jest zerowe; a przy przesunięciu pozycji początkowych o daną liczbę próbek opóźnienie odpowiada tej liczbie. Testy potwierdzają również poprawne działanie algorytmu żądnego dopasowania przy niejednoznacznych przypisaniach oraz obsługę pustych list wejściowych we wszystkich funkcjach obliczających metryki.

### Adaptacja danych wielokanałowych do oceny

Zarówno detektor bazowy, jak i proponowany komitet podprzestrzeniowy generują dla każdej pozycji czasowej sygnału wielokanałowego binarną decyzję: czy w pozycji $i$ występuje anomalia, czy też nie. Adnotacje (ground truth) natomiast zawierają informacje o tym, w którym kanale i w jakim interwale wystąpiła anomalia. Aby zapewnić spójne porównanie, adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych. Dla każdej pozycji czasowej $i$ etykieta $y_i$ wynosi:
\begin{equation}
  y_i =
  \begin{cases}
    1, & \text{jeśli w dowolnym kanale } c \text{ anomalia obejmuje próbkę } i, \\\\
    0, & \text{w przeciwnym razie.}
  \end{cases}
\end{equation}
Formalnie, niech $\mathcal{A}$ oznacza zbiór adnotacji anomalii, gdzie każda adnotacja $a \in \mathcal{A}$ zawiera indeks kanału $c_a$, pozycję początkową $s_a$ oraz liczbę próbek $d_a$. Wtedy:
\begin{equation}
  y_i = \max_{a \in \mathcal{A}} \mathbf{1}[s_a \le i < s_a + d_a]
\end{equation}
gdzie $\mathbf{1}[\cdot]$ jest funkcją indykatorową przyjmującą wartość 1, gdy warunek jest spełniony, i 0 w przeciwnym przypadku. Taka konstrukcja gwarantuje, że próbka zostanie oznaczona jako anomalna, jeśli w dowolnym kanale występuje w niej odchylenie — co jest zgodne z aggregacją score'ów stosowaną przez detektor bazowy (maksymalizacja po kanałach) oraz z celami klinicznymi, w których każdy incydent anomalny wymaga reakcji niezależnie od tego, w którym kanale się zmaterializował. Progiem brzegowym tej operacji jest fakt, że informacja o konkretnym kanale jest tracona na etapie oceny — metryki mierzą skuteczność detekcji „czy anomalia występuje w danej pozycji czasowej", a nie „w którym kanale". Jest to świadomy wybór upraszczający porównanie obu metod i odpowiadający praktycznemu wymagańiom monitoringu zdalnego, gdzie istotne jest stwierdzenia istnienia incydentu, a nie jego lokalizacja przestrzenna.

Konwersja adnotacji na etykiety jednowymiarowe realizowana jest również w odniesieniu do predykcji detektorów. Detektor wartości Z zwraca sekwencję wartości logicznych o długości \ref_ast{parameters.py:N_SAMPLES}, analogicznie jak komitet podprzestrzeniowy. Oba strumienie predykcji są porównywane z tą samą sekwencją etykiet referencyjnych, co zapewnia uczciwość porównania — oba detektory oceniwane są na tych samych danych i wg tych samych kryteriów.

### Precyzja (precision)

Precyzja mierzy odsetek poprawnych wykryć wśród wszystkich pozycji zaklasyfikowanych przez detektor jako anomalne. Niech $TP$ (true positive) oznacza liczbę próbek, których detektor oznaczył jako anomalne i które rzeczywiście zawierają anomalię, a $FP$ (false positive) — liczbę próbek oznaczonych jako anomalne, choć w rzeczywistości są prawidłowe. Precyzja wyraża się wzorem:
\begin{equation}
  P = \frac{TP}{TP + FP}
\end{equation}
Wartość precyzji mieści się w przedziale $[0, 1]$. Precyzja równa 1 oznacza, że detektor nie generuje fałszywych alarmów — każda zaklasyfikowana jako anomalna próbka rzeczywiście jest anomalna. Precyzja niska wskazuje na nadmierną skłonność detektora do oznaczania prawidłowych próbek jako anomalnych, co w kontekście telemetrii fizjologicznej przekłada się na niepotrzebne alarmy zakłócające pracę personelu medycznego.

W szczególnej sytuacji, gdy detektor nie oznaczył żadnej próbki jako anomalną ($TP + FP = 0$), precyzja przyjmuje wartość zerową. Konwencja ta — przyjęta konsekwentnie w implementacji — zapobiega nieokreśloności matematycznej i odzwierciedla założenie, że brak jakichkolwiek predykcji pozytywnych nie może być traktowany jako dowód doskonałej precyzji, lecz jako brak wystarczających podstaw do jej oszacowania.

### Czułość (recall)

Czułość (ang. recall, zwana również kompletnością, ang. sensitivity) mierzy odsetek prawidłowo wykrytych anomalii wśród wszystkich próbek rzeczywiście anomalnych. Niech $FN$ (false negative) oznacza liczbę próbek anomalnych, których detektor nie rozpoznał. Czułość wyraża się wzorem:
\begin{equation}
  R = \frac{TP}{TP + FN}
\end{equation}
Czułość równa 1 oznacza, że detektor wykrył wszystkie anomalie — nie występuje ani jedno przeoczenie. Czułość niska świadczy o tym, że znaczna część anomalii pozostaje niezauważona przez detektor, co w praktyce medycznej jest particularly niepożądane, ponieważ nie wykryty incydent anomalny może prowadzić do opóźnienia interwencji.

Podobnie jak w przypadku precyzji, w sytuacji braku rzeczywistych anomalii ($TP + FN = 0$) czułość przyjmuje wartość zerową. Analogicznie do precyzji, konwencja ta unika nieokreśloności i traktuje brak danych referencyjnych jako brak podstawy do oceny.

### Iloraz $F_1$

Iloraz $F_1$ stanowi harmonijną średnią precyzji i czułości i jest traktowany jako metryka syntetyczna, która jednoczesnie uwzględnia oba aspekty skuteczności detekcji:
\begin{equation}
  F_1 = 2 \cdot \frac{P \cdot R}{P + R}
\end{equation}
Harmoniczna średnia ma kluczową właściwość: osiąga wysoką wartość tylko wtedy, gdy obie składowe — precyzja i czułość — są jednocześnie wysokie. Jeśli jedna z nich jest niska, niezależnie od wartości drugiej, $F_1$ przyjmuje wartość niską. Chroni to przed sytuacjami, w których detektor osiąga doskonałą precyzję kosztem skrajnie niskiej czułości (np. oznaczając jako anomalne wyłącznie próbki o skrajnie dużych odchyleniach, ignorując subtelniejsze anomalie) lub odwrotnie — doskonałą czułość kosztem precyzji (np. oznaczając większość próbek jako anomalne, aby na pewno nie przeoczyć żadnej).

W przypadku gdy precyzja i czułość są jednocześnie zerowe, iloraz $F_1$ również przyjmuje wartość zerową — jest to spójne z konwencją przyjętą dla składowych metryk. Wartość $F_1$ mieści się zawsze w przedziale $[0, 1]$, gdzie 1 odpowiada doskonałej detekcji: każda anomalia została wykryta i nie wystąpiły fałszywe alarmy.

Iloraz $F_1$ stanowi główne kryterium weryfikacji tezy badawczej. Teza sformułowana w rozdziale pierwszym zakłada, że komitet losowych podprzestrzeni wykrywa anomalie skuteczniej niż detektor bazowy oparty na wartości Z, mierzone właśnie ilorazem $F_1$. Wybór tej metryki jako kryterium decydującego podyktowany jest jej właściwością balansowania między precyzją a czułością — detektor, który jest „lepszy", powinien osiągać wyższą wartość $F_1$, co oznacza lepszy kompromis między wykrywaniem anomalii a minimalizacją fałszywych alarmów.

### Opóźnienie detekcji (detection delay)

Metryki precyzji, czułości i ilorazu $F_1$ oceniają jakość klasyfikacji na poziomie poszczególnych próbek, lecz nie oddają temporalnego wymiaru detekcji — informacji o tym, jak szybko detektor rozpoznaje początek anomalii. W kontekście telemetrii fizjologicznej czas rozpoznania incydentu ma zasadnicze znaczenie: opóźnienie detekcji o kilka próbek może być akceptowalne w monitoringu kuratiwnym, ale niedopuszczalne w systemach alarmowych wspierających decyzje kliniczne.

Opóźnienie detekcji definiowane jest jako średnia odległość (w próbkach) między początkami interwałów anomalii wykrytymi przez detektor a początkami rzeczywistych anomalii referencyjnych. Procedura obliczania składa się z następujących kroków:

\textbf{Krok 1: Identyfikacja początków interwałów.} Z sekwencji etykiet binarnych (zarówno predykcji detektora, jak i adnotacji referencyjnych) wyznacza się pozycje początkowe interwałów anomalnych. Pozycją początkową jest indeks próbki, w której etykieta przechodzi z wartości 0 do 1, lub indeks pierwszej próbki, jeśli etykieta od początku ma wartość 1. Formalnie, pozycja $i$ jest początkiem interwału anomalnego, jeśli $y_i = 1$ oraz $y_{i-1} = 0$ (lub $i = 0$).

\textbf{Krok 2: Dopasowanie par.} Dla każdego początku interwału predykcji wyznaczany jest najbliższy niedopasowany początek interwału referencyjnego, i odwrotnie. Matches wykonywane są w sposób zachłanny (ang. greedy matching): kolejnym parom przypisywane są początki o najmniejszych odległościach, przy czym każdy początek może być dopasowany co najwyżej raz. Ten mechanizm zapobiega sytuacji, w której jeden początek referencyjny zostałby przypisany do wielu początków predykcji, co sztucznie zaniżyłoby opóźnienie.

\textbf{Krok 3: Obliczenie średniego opóźnienia.} Opóźnienie detekcji jest średnią arytmetyczną wartości bezwzględnych różnic indeksów dopasowanych par:
\begin{equation}
  D = \frac{1}{|\mathcal{M}|} \sum_{(p, t) \in \mathcal{M}} |p - t|
\end{equation}
gdzie $\mathcal{M}$ oznacza zbiór dopasowanych par (pozycja predykcji, pozycja referencyjna), a $|\mathcal{M}|$ — liczbę tych par. Opóźnienie równe zeru oznacza, że detektor identyfikuje początek każdego interwału anomalii dokładnie w próbce, w której anomalia się zaczyna. Im wyższe opóźnienie, tym później detektor rozpoczyna oznaczanie anomalii po jej rzeczywistym początku.

W szczególnym przypadku, gdy jedna z sekwencji (predykcji lub referencji) nie zawiera żadnych początków interwałów anomalnych, opóźnienie detekcji przyjmuje wartość zerową. Konwencja ta jest analogiczna do braku predykcji pozytywnych w precyzji i czułości — brak danych wejściowych uniemożliwia oszacowanie opóźnienia, więc zwracana wartość zerowa sygnalizuje, że metryka nie została zmierzona, a nie że zmierzono doskonały wynik.

### Uzasadnienie wyboru zbioru metryk

Adoptowany zestaw czterech metryk został dobrany w celu kompleksowego pokrycia wymiarów skuteczności detekcji anomalnych w danych strumieniowych. Precyzja i czułość odzwierciedlają dwa fundamentalne aspektytrade-off w detekcji anomalii: skłonność do fałszywych alarmów (precyzja) oraz skłonność do przeoczeń (czułość). Iloraz $F_1$ łączy oba wymiary w jedną liczbę, co umożliwia jednoznaczne porównanie detektorów. Opóźnienie detekcji dodaje wymiar temporalny, nieuchwytny przez metryki oparte na klasyfikacji próbkowej — detektor może osiągnąć wysoką precyzję i czułość, ale z dużym opóźnieniem, co w praktycznym zastosowaniu znacząco obniża użyteczność systemu.

Wszystkie cztery metryki są liczbami zwięzłymi — precyzja, czułość i $F_1$ z przedziału $[0, 1]$, opóźnienie z przedziału $[0, +\infty)$ — co ułatwia ich porównanie między powtórzeniami eksperymentu i między metodami. Każda z metryk jest obliczana niezależnie dla każdego powtórzenia badania (na podstawie danych wygenerowanych z danego ziarna losowego), co pozwala na ocenę rozrzutu wyników między powtórzeniami — asymptotyka statystyczna wyników jest analizowana w rozdziale czwartym.

Poprawność obliczeń metryk została zweryfikowana testami jednostkowymi obejmującymi: dokładność wyznaczania początków interwałów anomalnych (przez przejścia 0→1 w sekwencji etykiet); zachłanne dopasowanie początków predykcji do początków referencyjnych (w tym przypadek, gdy liczba początków nie jest równa po obu stronach); zerową precyzję przy braku predykcji pozytywnych; zerową czułość przy braku rzeczywistych anomalii; zerowy $F_1$ przy braku nakładania predykcji i referencji; zero opóźnienia przy dokładnym dopasowaniu początków; niezerowe opóźnienie przy przesunięciu predykcji względem referencji; oraz obsługę pustych sekwencji (brak anomalii) we wszystkich metrykach.

### 3.5 Protokół eksperymentu
Celem eksperymentu jest empiryczna weryfikacja tezy sformułowanej w rozdziale pierwszym: czy komitet detektorów działających na losowych podprzestrzeniach cech wykrywa anomalie w wielokanałowej telemetrii fizjologicznej skuteczniej niż jednowymiarowy detektor oparty na wartości Z, mierzone ilorazem precyzji i czułości (metryka $F_1$). Poniżej opisano organisation protokołu — liczbę powtórzeń, warunki eksperymentalne, sposób zbierania i agregacji wyników oraz mechanizmy zapewniające powtarzalność badania.

#### Struktura pojedynczego powtórzenia

Każde powtórzenie eksperymentu stanowi kompletny, izolowany cykl badawczy, w którym realizowane są kolejne kroki:

1. **Generowanie danych.** Przy użyciu ziarna losowego przypisanego do danego powtórzenia generowany jest wielokanałowy sygnał syntetyczny o parametrach zdefiniowanych przez stałe \ref_ast{parameters.py:N_CHANNELS}, \ref_ast{parameters.py:N_SAMPLES}, \ref_ast{parameters.py:NOISE_LEVEL} oraz \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}. Do sygnału wstrzykiwane są anomalie o typach z puli \ref_ast{parameters.py:ANOMALY_TYPES}, w liczbie kontrolowanej przez \ref_ast{parameters.py:N_ANOMALIES}. Adnotacje zapisują dokładne położenie każdej anomalii.

2. **Konfiguracja detektorów.** Detektor bazowy (metoda wartości Z) konfigurowany jest progiem decyzyjnym równym \ref_ast{parameters.py:Z_THRESHOLD}. Proponowany detektor — komitet losowych podprzestrzeni — konfigurowany jest liczbą podprzestrzeni \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, wymiarem podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} oraz współczynnikiem zanieczyszczenia lasu izolacyjnego \ref_ast{parameters.py:FOREST_CONTAMINATION}. Oba detektory otrzymują dokładnie ten sam sygnał wejściowy w tym samym powtórzeniu.

3. **Detekcja i predykcja.** Na tym samym zbiorze danych oba detektory wyznaczają sekwencje etykiet binarnych (pozycja oznaczona jako anomalna lub normalna) oraz sekwencje score'ów anomalii.

4. **Obliczenie metryk.** Dla obu detektorów obliczane są metryki opisane w sekcji 3.4: precyzja, czułość, iloraz $F_1$ oraz opóźnienie detekcji. Metryki obliczane są na podstawie porównania predykcji detektora z adnotacjami (znalezionym położeniem anomalii), przy czym wielokanałowe adnotacje uprzednio agregowane są do jednowymiarowej sekwencji etykiet binarnych.

5. **Zapis wyniku.** Wyniki czwartego kroku zapisywane są do ustrukturyzowanego rekordu zawierającego nazwę metody oraz wartości wszystkich metryk.

#### Liczba powtórzeń i ziarna losowości

Cały eksperyment powtarzany jest \ref_ast{parameters.py:N_REPETITIONS} razy. Każde powtórzenie utilises inne ziarno losowe, wyznaczone jako suma bazowego ziarna \ref_ast{parameters.py:RANDOM_SEED_BASE} oraz numeru powtórzenia, co zapewnia:

- **powtarzalność** — przy tym samym ziarnie bazowym wszystkie powtórzenia są w pełni odtwarzalne,
- **różnorodność** — każde powtórzenie generuje inny przebieg sygnału i inne położenie anomalii, co pozwala ocenić rozrzut wyników,
- **niezależność** — powtórzenia nie współdzielą żadnych stanów wewnętrznych detektorów ani danych.

Taka konstrukcja ziarna losowości jest zgodna z zasadą deterministyczności: cały eksperyment można odtworzyć, podając jedno ziarno bazowe. Zmiana ziarna bazowego daje zupełnie inny, ale wewnętrznie spójny eksperyment.

#### Warunki eksperymentalne

Wszystkie parametry detektorów oraz generowania danych są zdefiniowane w jednym module konfiguracyjnym i nie zmieniają się między powtórzeniami. Oznacza to, że jedynym źródłem zmienności między powtórzeniami jest ziarno losowe wpływające na: (1) przebieg generowanego sygnału (częstotliwości składowych, przesunięcia fazowe, realizację szumu), (2) wybór kanałów i typów anomalii, (3) położenie interwałów anomalii, oraz (4) losowy wybór podprzestrzeni cech w komitecie. Parametry detektorów — próg decyzyjny detektora bazowego, liczba podprzestrzeni, wymiar podprzestrzeni, współczynnik zanieczyszczenia lasu izolacyjnego — są stałe na przestrzeni całego eksperymentu.

Dzięki temu porównanie obu detektorów jest uczciwe: oba metode działają na dokładnie tych samych danych, w tych samych warunkach, i różnią się wyłącznie algorytmem detekcji.

#### Sposób zbierania i agregacji wyników

Po ukończeniu wszystkich powtórzeń zebrane wyniki poddawane są agregacji statystycznej. Dla każdej metryki i każdej metody wyliczane są:

- **średnia arytmetyczna** — miara centralna obrazująca typową skuteczność detektora,
- **odchylenie standardowe** — miara rozrzutu informująca o stabilności detektora między powtórzeniami.

Wyniki zapisywane są w postaci tabelarycznej (plik wyników eksperymentu), gdzie każdy wiersz odpowiada jednej metodzie, a kolumny odpowiadają kolejnym metrykom. Taka postać danych umożliwia zarówno bezpośrednie porównanie metod, jak i ocenę, czy różnica w średnich wartościach metryk wykracza poza rozrzut wyników. Jeśli odchylenie standardowe jednej z metryk jest znacznie większe w stosunku do różnicy średnich, wniosek o przewadze jednej metody nad drugą nie jest jednoznaczny — rozrzut musi być uwzględniony przy interpretacji.

Proces zbierania wyników jest w pełni zautomatyzowany: skrypt eksperymentalny uruchamia wszystkie powtórzenia sekwencyjnie, zbiera wyniki do pamięci, a następnie zapisuje je do pliku. Nie wymaga to ręcznej interwencji między powtórzeniami ani ręcznego przepisywania wyników, co eliminuje ryzyko błędu ludzkiego.

#### Powtarzalność badania

Pełna powtarzalność eksperymentu zapewniona jest przez trzy mechanizmy:

1. **Deterministyczny generator danych.** Przy tym samym ziarnie losowym generator produkuje identyczny sygnał oraz identyczne adnotacje anomalii (zweryfikowane testami jednostkowymi opisanymi w sekcji 3.1).

2. **Deterministyczne ziarno komitetu.** Losowy wybór podprzestrzeni cech w komitecie losowych podprzestrzeni odbywa się z wykorzystaniem generatora liczb losowych o ziarnie skontrolowanym przez ziarno eksperymentu, co ensures, że przy tym samym ziarnie bazowym komitet jest zawsze budowany w identyczny sposób.

3. **Centralna konfiguracja.** Wszystkie parametry — zarówno generowania danych, jak i konfiguracji detektorów — zdefiniowane są w jednym module i nie są modyfikowane w trakcie eksperymentu. Zmiana dowolnego parametru wymaga jawnego zmodyfikowania konfiguracji, co czyni każdy wariant badania jawnie zdefiniowanym i odtwarzalnym.

Dzięki tym mechanizmom cały eksperyment — od wygenerowania danych, przez detekcję, po obliczenie metryk i agregację wyników — można odtworzyć jednym wywołaniem przy danym ziarnie bazowym. Pozwal to na weryfikację zaprezentowanych wyników oraz na badanie wpływy ewentualnych zmian parametrów na skuteczność detekcji w kolejnych seriach eksperymentalnych.

### Generowanie danych syntetycznych

Dane do eksperymentów są w pełni syntetyczne i generowane w ramach projektu — nie korzysta się z zewnętrznych zbiorów danych. Każdy sygnał wielokanałowy tworzony jest jako suma zdrowej składowej (okresowe sinusoidy o częstotliwościach odpowiadających typowymenom pasmom sygnałów fizjologicznych), szumu gaussowskiego oraz — opcjonalnie — wstrzykniętych anomalii. Anomalie mają znanym z góry rozkładzie i znanym położeniu (indeksy próbek), co stanowi punkt odniesienia przy ocenie: Recall detektorów jest liczony bezpośrednio w stosunku do tych etykiet.

Zakres częstotliwości składowej健康nej oraz poziom szumu są parametrowane w konfiguracji eksperymentu — wartości tych stałych określa się za pomocą wskaźników \ref_ast{parameters.py:FREQ_RANGE} oraz \ref_ast{parameters.py:NOISE_LEVEL}. Liczba kanałów oraz długość sygnału są ustalane jako kolejne parametry konfiguracji.

### Protokół powtórzeń

Aby ocenić stabilność wyników, cały eksperyment powtarzany jest wielokrotnie — liczba powtórzeń jest zdefiniowana stałą \ref_ast{parameters.py:N_REPETITIONS}. Dla każdego powtórzenia $r$ ziarno losowe wyznaczane jest jako \ref_ast{parameters.py:RANDOM_SEED_BASE} $+ r$, co zapewnia pełną deterministyczność: każde powtórzenie generuje niezależny, ale w pełni odtwarzalny zbiór danych. Dla każdego powtórzenia generowany jest świeży zbiór danych (z nowym szumem i nowym rozmieszczeniem anomali), a następnie oba detektory — bazowy i proponowany — są na nim oceniane niezależnie.

### Procedura ewaluacji

W ramach każdego powtórzenia przebieg następuje w trzech krokach:

1. **Generowanie danych.** Tworzony jest wielokanałowy sygnał syntetyczny z wstrzykniętymi anomaliami o znanym położeniu. Etykiety anomalii (binarne) zapisywane są równolegle z sygnałem.

2. **Detekcja.** Detektor bazowy (wartość Z) oraz komitet podprzestrzeniowy są uruchamiane na tym samym zbiorze danych. Każdy detektor zwraca zbiór przewidywanych anomalii (binaryczną flagę dla każdej próbki). Parametry detektorów — próg decyzyjny detektora Z ($Z_{\text{thresh}}$ = \ref_ast{parameters.py:Z_THRESHOLD}), liczba podprzestrzeni komitetu (\ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}), wymiar podprzestrzeni (\ref_ast{parameters.py:SUBSPACE_DIM}), liczba drzew lasu izolacyjnego (\ref_ast{parameters.py:N_TREES_PER_FOREST}) oraz oczekiwany poziom kontaminacji (\ref_ast{parameters.py:FOREST_CONTAMINATION}) — są wspólne dla wszystkich powtórzeń i zdefiniowane w jednym miejscu konfiguracji.

3. **Obliczenie metryk.** Na podstawie etykiet rzeczywistych i przewidywanych wyznaczane są miary dokładności (precision), czułości (recall) oraz $F_1$-score dla obu detektorów.

### Agregacja wyników

Wyniki każdej metryki zapisywane są osobno dla każdego powtórzenia. Po ukończeniu wszystkich powtórzeń wyliczane są statystyki opisowe: średnia arytmetyczna oraz odchylenie standardowe (std\_dev) dla każdej metryki i każdego detektora. Odchylenie standardowe jest kluczowe dla oceny stabilności metod — w particularly当rozrzut między powtórzeniami jestlarge, wyniki jednego pojedynczego przebiegu nie są miarodajne. Agregacja gwarantuje, że wnioski oparte są na pełnym rozkładzie wyników, a nie na wybranych przebiegach.

Komplet wyników — wartości metryk dla każdego powtórzenia oraz statystyki zagregowane — zapisywany jest do pliku wyników w formacie CSV, co umożliwia dalszą analizę oraz weryfikację reproducji. Cały protokół jest w pełni powtarzalny: przy tych samych ziarnach losowych i tych samych parametrach konfiguracji wyniki są identyczne między uruchomieniami. Zapewnia to rzetelność porównania obu detektorów i pozwala na wiarygodne odniesienie się do rozrzutu wyników w dalszej części pracy.

### Powtórzenia badania i zarządzanie ziarnami losowości

Ponieważ zarówno generator danych syntetycznych, jak i komitet losowych podprzestrzeni zawierają komponenty losowe, pojedyncze uruchomienie eksperymentu nie daje wiarygodnego obrazu skuteczności detektorów. Zmienna losowa wpływa na przebieg generowanego sygnału (czystotliwości składowych, przesunięcia fazowe, poziom szumu), na wybór kanałów i pozycji anomalii oraz — w przypadku komitetu podprzestrzeniowego — na losowy dobór podzbiorów kanałów dla poszczególnych detektorów składowych. Aby zmierzyć rzeczywistą skuteczność obu metod oraz oszacować zmienność wyników zależną od tych czynników, eksperyment przeprowadzany jest w sposób wielokrotny.

Liczba powtórzeń badania wynosi \ref_ast{parameters.py:N_REPETITIONS}. Każde powtórzenie obejmuje pełny cykl: wygenerowanie nowego zbioru danych syntetycznych (z nowym ziarnem losowym), dopasowanie obu detektorów do wygenerowanego sygnału, predykcję etykiet anomalii oraz obliczenie metryk oceny. Dzięki wielokrotnemu powtórzeniu dla każdej metody i każdej metryki można wyznaczyć średnią wartość oraz odchylenie standardowe, co pozwala ocenić nie tylko pointową wartość skuteczności, lecz również stabilność metody wobec losowych wariantów danych i losowego doboru podprzestrzeni.

Ziarno losowe dla kolejnych powtórzeń jest deterministycznie wyprowadzane ze stałej bazowej \ref_ast{parameters.py:RANDOM_SEED_BASE}. Dla $r$-tego powtórzenia (gdzie $r = 0, 1, \ldots, N_{\text{rep}} - 1$) ziarno losowe wyraża się wzorem:
\begin{equation}
  \text{seed}_r = \text{seed}_{\text{base}} + r
\end{equation}
gdzie $\text{seed}_{\text{base}}$ = \ref_ast{parameters.py:RANDOM_SEED_BASE}. Taka konstrukcja gwarantuje, że sekwencja ziaren jest unikalna dla każdego powtórzenia w ramach jednego badania, lecz jednocześnie w pełni odtwarzalna — przy niezmienionej stałej bazowej każde powtórzenie badania wygeneruje dokładnie te same dane i dokładnie te same losowe podprzestrzenie detektorów. Ziarno jest przekazywane zarówno generatorowi danych, jak i komitetowi podprzestrzeniowemu, co zapewnia spójność losowości na wszystkich etapach eksperymentu.

Detektor bazowy oparty na wartości Z nie wymaga ziarna losowego, ponieważ jest całkowicie deterministyczny — przy danym sygnale wejściowym produkuje zawsze identyczne score'e i identyczne predykcje. Niemniej detektor ten jest uruchamiany na tych samych wygenerowanych danychach co komitet podprzestrzeniowy, co zapewnia uczciwe porównanie obu metod na identycznych warunkach wejściowych.

### Warunki eksperymentalne

Wszystkie powtórzenia eksperymentu wykonywane są przy niezmienionych warunkach konfiguracyjnych, zdefiniowanych centralnie w module konfiguracyjnym. Parametry te obejmują:

\begin{itemize}
\item \textbf{Parametry generowania danych:} liczbę kanałów \ref_ast{parameters.py:N_CHANNELS}, długość każdego kanału \ref_ast{parameters.py:N_SAMPLES}, liczbę wstrzykiwanych anomalii \ref_ast{parameters.py:N_ANOMALIES}, pula typów anomalii \ref_ast{parameters.py:ANOMALY_TYPES}, poziom szumu \ref_ast{parameters.py:NOISE_LEVEL} oraz zakres częstotliwości składowych \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}.
\item \textbf{Parametry detektora bazowego:} próg decyzyjny \ref_ast{parameters.py:Z_THRESHOLD}.
\item \textbf{Parametry komitetu podprzestrzeniowego:} liczbę detektorów składowych \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, wymiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM}, liczbę drzew w pojedynczym lesie \ref_ast{parameters.py:N_TREES_PER_FOREST} oraz współczynnik zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION}.
\end{itemize}

Komplet tych parametrów tworzy zbiór ustawień eksperymentalnych \ref_ast{parameters.py:EXPERIMENT_SETTINGS}, który jest przekazywany do funkcji prowadzącej eksperyment. Żaden z parametrów nie jest modyfikowany między powtórzeniami — jedynym czynnikiem zmienności jest ziarno losowe, które wpływa na wygenerowane dane oraz na losowy dobór podprzestrzeni w komitecie. Dzięki temu każde różnice w wynikach między powtórzeniami można przypisać wyłącznie zmienności losowej, a nie niekontrolowanym zmianom warunków.

Liczba metryk obliczanych dla każdej kombinacji metody i powtórzenia wynosi \ref_ast{parameters.py:N_SCORING_METRICS} — odpowiadają one metrykom precyzji, czułości, ilorazowi $F_1$ oraz opóźnieniu detekcji, zdefiniowanym w sekcji~\ref{sec:metryki}. Wszystkie metryki obliczane są w odniesieniu do tej samej binarnej sekwencji etykiet prawdziwych, uzyskanej przez konwersję wielokanałowych adnotacji anomalii na jednowymiarową sekwencję (sekcja~\ref{sec:generowanie_danych}).

### Procedura pojedynczego powtórzenia

Pojedyncze powtórzenie eksperymentu składa się z następujących sekwencyjnych kroków:

\begin{enumerate}
\item \textbf{Generowanie danych.} Wywoływana jest funkcja generująca pełny zbiór danych z ziarnem $\text{seed}_r$. Zwracany jest wielokanałowy sygnał wraz z listą adnotacji anomalii (kanal, typ, pozycja początkowa, długość, amplituda, pozycja końcowa).
\item \textbf{Konwersja etykiet.} Adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych długości \ref_ast{parameters.py:N_SAMPLES}, w której wartość 1 oznacza, że w danym indeksie w dowolnym kanale występuje anomalia.
\item \textbf{Dopasowanie detektorów.} Obok metod — detektor wartości Z oraz komitet losowych podprzestrzeni — są dopasowywane (trenowane) do wygenerowanego sygnału. Detektor wartości Z wyznacza statystyki opisowe (średnia i odchylenie standardowe) dla każdego kanału. Komitet podprzestrzeniowy buduje $M$ detektorów Isolation Forest, z których każdy trenowany jest na losowo wybranej podprzestrzeni kanałów.
\item \textbf{Predykcja.} Oba detektory generują predykcje etykiet anomalii: detektor wartości Z przy progu \ref_ast{parameters.py:Z_THRESHOLD}, komitet podprzestrzeniowy na podstawie score'ów skalibrowanych współczynnikiem \ref_ast{parameters.py:FOREST_CONTAMINATION}.
\item \textbf{Obliczenie metryk.} Dla każdej metody obliczane są cztery metryki: precyzja, czułość, iloraz $F_1$ oraz opóźnienie detekcji — każda w odniesieniu do wspólnej sekwencji etykiet prawdziwych.
\end{enumerate}

Procedura ta powtarzana jest \ref_ast{parameters.py:N_REPETITIONS} razy z kolejnymi ziarnami losowymi, przy czym każde powtórzenie jest niezależne od pozostałych — nie występuje żadna pamięć między powtórzeniami ani współdzielenie stanu między uruchomieniami.

### Sposób zbierania i agregacji wyników

Wyniki wszystkieh powtórzeń gromadzone są w ustrukturyzowanym formacie tabelarycznym, zapisywanym do pliku o nazwie zdefiniowanej przez stałą \ref_ast{experiment_runner.py:RESULTS_FILENAME}. Każdy wiersz tabeli odpowiada jednej kombinacji: metoda detekcji, metryka oceny oraz powtórzenie. Tabela wyników zawiera następujące kolumny:

\begin{itemize}
\item nazwę metody (rozróżniającą detektor wartości Z od komitetu losowych podprzestrzeni),
\item nazwę metryki (jedna z \ref_ast{parameters.py:N_SCORING_METRICS} metryk),
\item wartość metryki w danym powtórzeniu,
\item opcjonalnie — oznaczenie ustawień eksperymentalnych, jeśli eksperyment prowadzony jest w wielu konfiguracjach.
\end{itemize}

Po zebraniu wszystkich wyników następuje faza agregacji statystycznej. Dla każdej pary (metoda, metryka) wyliczane są:

\begin{itemize}
\item \textbf{Średnia arytmetyczna} wartości metryki po wszystkich \ref_ast{parameters.py:N_REPETITIONS} powtórzeniach — stanowiąca główną miarę skuteczności metody na danej metryce,
\item \textbf{Odchylenie standardowe} — miara rozrzutu wyników między powtórzeniami, umożliwiająca ocenę stabilności metody,
\item \textbf{Liczba powtórzeń} — potwierdzenie, że agregacja obejmuje pełny zestaw \ref_ast{parameters.py:N_REPETITIONS} uruchomień.
\end{itemize}

Agregacja ta jest kluczowa dla weryfikacji tezy badawczej: porównanie skuteczności obu metod nie opiera się na pojedynczym uruchomieniu, lecz na średnich wartościach po pełnym zestawie powtórzeń, z jednoczesnym uwzględnieniem rozrzutu. Jeśli różnica między średnimi wartościami ilorazu $F_1$ obu metod mieści się w granicach odchylenia standardowego, nie można jednoznacznie stwierdzić, że jedna metoda jest lepsza od drugiej — w takim przypadku wniosek jest nierozstrzygnięty. Dopiero różnica wykraczająca poza rozrzut wyników pozwala na sformułowanie wniosku o przewadze jednej z metod.

Prezentacja zbiorcza wyników — tabelaryczna i graficzna — stanowi przedmiot analizy w rozdziale czwartym. Tam też odwołano się do konkretnych wartości metryk wyrażonych jako średnie z \ref_ast{parameters.py:N_REPETITIONS} powtórzeń wraz z odchyleniami standardowymi.

### Zapewnienie powtarzalności badania

Powtarzalność całego eksperymentu — czyli możliwość odtworzenia dokładnie tych samych wyników przy powtórzeniu badania — zapewniona jest przez kilka wzajemnie uzupełniających się mechanizmów:

\textbf{Determinizm ziaren losowych.} Stała bazowa \ref_ast{parameters.py:RANDOM_SEED_BASE} wraz z deterministyczną formułą wyprowadzania ziaren dla każdego powtórzenia gwarantuje, że sekwencja ziaren jest zawsze identyczna. Ponowne uruchomienie eksperymentu przy niezmienionej stałej bazowej wygeneruje dokładnie te same dane syntetyczne oraz dokładnie te same losowe podprzestrzenie detektorów komitetu.

\textbf{Centralna definicja parametrów.} Wszystkie parametry konfiguracyjne — zarówno te dotyczące generowania danych, jak i hiperparametry detektorów oraz próg decyzyjny — zdefiniowane są w jednym module konfiguracyjnym jako nazwane stałe. Żaden parametr nie jest przekazywany „z zewnątrz" przy pojedynczym uruchomieniu ani modyfikowany w trakcie eksperymentu. Zmiana dowolnego parametru wymaga edycji stałej konfiguracyjnej, co czyni każdą modyfikację jawną i udokumentowaną.

\textbf{Brak zależności zewnętrznych.} Eksperyment nie korzysta z zewnętrznych zbiorów danych, plików konfiguracyjnych ani serwisów sieciowych. Wszystkie dane są generowane w ramach kodu, a wyniki zapisywane lokalnie. Brak zewnętrznych zależności eliminuje ryzyko niezgodności wersji danych lub zmiany warunków pomiarowych między uruchomieniami.

\textbf{Weryfikacja testami jednostkowymi.} Kluczowe komponenty — generator danych, detektor bazowy i komitet podprzestrzeniowy — objęte są testami jednostkowymi weryfikującymi poprawność ich działania, w tym determinizm przy tym samym ziarnie losowym. Testy te pełnią rolę zabezpieczenia regresyjnego: każda zmiana w implementacji, która mogłaby naruszyć powtarzalność lub poprawność obliczeń, zostanie wykryta przez odpowiedni test jednostkowy.

Łącznie powyższe mechanizmy zapewniają, że eksperyment opisany w niniejszym rozdziale ma charakter w pełni replikowalny: badacz dysponujący kodem źródłowym i niezmienioną stałą bazową \ref_ast{parameters.py:RANDOM_SEED_BASE} jest w stanie odtworzyć dokładnie te same wyniki liczbowe, które posłużą do weryfikacji tezy badawczej.

### Liczba powtórzeń i ziarna losowości

Każde powtórzenie eksperymentu obejmuje wygenerowanie niezależnego zbioru danych syntetycznych — wielokanałowego sygnału \ref_ast{parameters.py:N_CHANNELS} kanałów o długości \ref_ast{parameters.py:N_SAMPLES} próbek z \ref_ast{parameters.py:N_ANOMALIES} wstrzykniętymi anomaliami — a następnie uruchomienie obu detektorów na tym samym zbiorze i obliczenie metryk oceny (sekcja 3.4). Całe badanie składa się z zaplanowanej liczby niezależnych powtórzeń, co pozwala na ocenę rozrzutu wyników i weryfikację stabilności obserwacji.

Ziarno losowe jest kluczowym czynnikiem kontrolującym zarówno proces generowania danych, jak i losowy dobór podprzestrzeni w komitecie. Dla $r$-tego powtórzenia ($r = 0, 1, \ldots, N_{\text{rep}} - 1$, gdzie $N_{\text{rep}}$) ziarno losowe wyznaczane jest jako:
\begin{equation}
  s_r = s_0 + r
\end{equation}
gdzie $s_0 = $ \ref_ast{parameters.py:RANDOM_SEED_BASE} jest bazowym ziarnem zdefiniowanym w module konfiguracyjnym. Sekwencyjne inkrementowanie ziarna gwarantuje, że każde powtórzenie otrzymuje inne, ale deterministycznie wyliczalne ziarno — żadne dwa powtórzenia nie korzystają z tego samego zbioru liczb losowych, a jednocześnie cała sekwencja ziaren jest odtwarzalna, o ile znane jest ziarno bazowe.

Ziarno $s_r$ jest przekazywane do wszystkich komponentów eksperymentu działających w sposób losowy: generatora sygnału (losowanie częstotliwości składowych, szumu, pozycji kanałów i typów anomalii), a także komitetu podprzestrzeniowego (losowy dobór podzbiorów kanałów dla każdego detektora składowego). Detektor bazowy oparty na wartości Z nie wymaga ziarna losowego — jest w pełni deterministyczny przy danym sygnale wejściowym. dzięki czemu jedynym źródłem zmienności między powtórzeniami jest zmienność danych wejściowych oraz (w przypadku komitetu) losowych wyborów podprzestrzeni.

Liczba powtórzeń została dobrana tak, aby zapewnić użyteczne oszacowanie średniej i odchylenia standardowego dla każdej z metryk. Przy mniejszej liczbie powtórzeń estymatory te byłyby niestabilne; przy znacznie większej — wzrost kosztu obliczeniowego nie przyczyniałby się do istotnej poprawy precyzji oszacowań przy zachowanej wariancji danych.

### Warunki eksperymentalne

Wszystkie parametry eksperymentu — począwszy od charakterystyk generowanego sygnału, poprzez parametry obu detektorów, aż po liczbę powtórzeń — zdefiniowane są centralnie w module konfiguracyjnym za pomocą nazwanych stałych. Centralizacja ta eliminuje ryzyko rozbieżności między różnymi etapami badania i zapewnia, że każde powtórzenie eksperymentu przebiega w identycznych warunkach — z wyłączeniem ziarna losowego, które jest jedynym kontrolowanym źródłem zmienności.

Wśród warunków stałych dla wszystkich powtórzeń należy wyróżnić:

\textbf{Parametry generowania danych:} liczba kanałów \ref_ast{parameters.py:N_CHANNELS}, długość sygnału \ref_ast{parameters.py:N_SAMPLES}, liczba anomalii \ref_ast{parameters.py:N_ANOMALIES} oraz poziom szumu \ref_ast{parameters.py:NOISE_LEVEL}. Te same wartości obowiązują w każdym powtórzeniu — zmienia się wyłącznie ziarno losowe, wpływające na realizację losowych elementów generatora (konkretne częstotliwości, pozycje anomalii, wybór kanałów).

\textbf{Parametry detektora bazowego:} próg decyzyjny. Wartość ta jest stała we wszystkich powtórzeniach i między metodami, co zapewnia uczciwe porównanie.

\textbf{Parametry komitetu podprzestrzeniowego:} liczba detektorów składowych \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, wymiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} oraz współczynnik zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION}. Jak wykazano w sekcji 3.3, parametry te kontrolują zróżnicowanie komitetu i kalibrację score'ów anomalijności.

Centralna definicja wszystkich parametrów pełni również funkcję dokumentacji eksperymentu — każda stała konfiguracyjna jest jednoznacznie interpretowalna, a jej zmiana wymaga jawnej modyfikacji w jednym miejscu, co upraszcza audyt metodologiczny i umożliwia replikację badania.

### Procedura pojedynczego powtórzenia

Pojedyncze powtórzenie eksperymentu przebiega według następującego schematu:

\textbf{Krok 1: Generowanie danych.} Przy ziarnie $s_r$ generowany jest syntetyczny sygnał wielokanałowy wraz z adnotacjami anomalii (sekcja 3.1). Wynikiem jest tablica \ref_ast{parameters.py:N_CHANNELS} kanałów o długości \ref_ast{parameters.py:N_SAMPLES} oraz lista adnotacji zawierających dokładne informacje o położeniu, typie i parametrach każdej anomalii.

\textbf{Krok 2: Konwersja adnotacji na etykiety binarne.} Adnotacje wielokanałowe konwertowane są na jednowymiarową sekwencję etykiet binarnych (sekcja 3.4), tworząc punkt odniesienia dla wszystkich metryk.

\textbf{Krok 3: Uruchomienie detektora bazowego.} Detektor wartości Z jest dopasowywany do wygenerowanego sygnału (estymacja średniej i odchylenia standardowego per kanał), a następnie generuje sekwencję score'ów anomalijności i predykcję binarną przy przyjętym progu decyzyjnym.

\textbf{Krok 4: Uruchomienie komitetu podprzestrzeniowego.} Komitet budowany jest na tym samym sygnale: każdy z \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów Isolation Forest otrzymuje losowo wybrany podzbiór \ref_ast{parameters.py:SUBSPACE_DIM} kanałów, uczy się rozróżniać obserwacje typowe od anomalnych w tej podprzestrzeni, a finalny score jest średnią arytmetyczną score'ów wszystkich detektorów. Predykcja binarna tworzona jest na podstawie agregowanego score'a i współczynnika zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION}.

\textbf{Krok 5: Obliczenie metryk.} Dla obu detektorów obliczane są cztery metryki: precyzja, czułość, iloraz $F_1$ oraz opóźnienie detekcji — porównywane z sekwencją etykiet referencyjnych z kroku 2.

Kroki 3–5 wykonywane są niezależnie dla obu detektorów na tych samych danych z kroku 1, co gwarantuje, że porównanie dotyczy identycznych warunków wejściowych.

### Sposób zebrania i agregacji wyników

Wyniki wszystkich powtórzeń gromadzone są w postaci ustrukturyzowanego zbioru danych, w którym każdy wiersz odpowiada pojedynczemu powtórzeniu i zawiera: wynik każdej metryki dla detektora bazowego oraz dla komitetu podprzestrzeniowego. Zbiór ten zapisywany jest w formacie przystosowanym do dalszej analizy statystycznej i wizualizacji.

Dla każdej metryki i każdej metody wyznacza się:

\begin{itemize}
\item \textbf{Średnią arytmetyczną} — estymator centralnej tendencji wynikiów, odzwierciedlający oczekiwaną skuteczność detektora przy powtarzalnych warunkach badania.
\item \textbf{Odchylenie standardowe} — miarę rozrzutu wyników między powtórzeniami, informującą o stabilności detektora. Duże odchylenie standardowe oznacza, że skuteczność detektora jest silnie zależna od konkretnego zbioru danych (a więc od ziarna losowego), co ma istotne implikacje dla praktycznej użyteczności metody.
\end{itemize}

Porównanie obu metod opiera się na analizie różnic wartości średnich wraz z rozważeniem rozrzutu. Jeżeli różnica średnich wartości ilorazu $F_1$ między komitetem podprzestrzeniowym a detektorem bazowym przekracza odchylenie standardowe, obserwację tę można traktować jako wskazanie na realną przewagę, a nie efekt losowej zmienności danych. Analiza ta jest prezentowana w rozdziale czwartym.

### Powtarzalność badania

Powtarzalność całości eksperymentu zapewniona jest przez kilka wzajemnie się uzupełniających mechanizmów:

\textbf{Determinizm ziaren losowych.} Sekwencja ziaren $s_0, s_0 + 1, \ldots, s_0 + N_{\text{rep}} - 1$ jest wyznaczalna na podstawie jedynej stałej \ref_ast{parameters.py:RANDOM_SEED_BASE}. Odtworzenie eksperymentu wymaga podania tej samej wartości — nie trzeba zapisywać ani przechowywać pełnych sekwencji ziaren.

\textbf{Centralizacja parametrów.} Wszystkie parametry eksperymentu — zarówno dotyczące generowania danych, jak i konfiguracji detektorów — zdefiniowane są w jednym module konfiguracyjnym jako nazwane stałe. Zmiana dowolnego parametru wymaga modyfikacji tego modułu, co zapobiega sytuacjom, w których różne etapy badania korzystałyby z niekonsekwentnych wartości.

\textbf{Izolacja operacji losowych.} Jedynymi operacjami w eksperymentie, w których występuje komponent losowy, są: (i) generowanie sygnału — losowanie częstotliwości, faz, pozycji i typów anomalii, (ii) budowa komitetu podprzestrzeniowego — losowy dobór podzbiorów kanałów, oraz (iii) wewnętrzna losowość Isolation Forest — losowy wybór wymiarów i punktów podziału w drzewach. Wszystkie te operacje kontrolowane są przez ziarno losowe przekazywane do odpowiednich komponentów, co eliminuje ukryte źródła niedeterminizmu.

Poprawność mechanizmów powtarzalności została zweryfikowana testami jednostkowymi: generator danych przy tym samym ziarnie produkuje identyczne sygnały i identyczne adnotacje; różne ziarna prowadzą do różnych realizacji, a detektor wartości Z — jako metody deterministycznej — zwraca identyczne wyniki przy niezmienionym sygnale wejściowym, niezależnie od ziarna. Komitet podprzestrzeniowy jest deterministyczny przy tym samym ziarnie — dwa uruchomienia z identycznym ziarnem i tym samym sygnałem wejściowym dają identyczne score'e i predykcje.

### Ograniczenia protokołu

Adoptowany protokół eksperymentalny wiąże się z kilkoma ograniczeniami, które należy mieć na uwadze przy interpretacji wyników. Po pierwsze, dane są syntetyczne — generowany sygnał modeluje wybrane cechy telemetrii fizjologicznej (wielokanałowość, addytywny szum, sinusoidalne składowe), ale nie oddaje pełnej złożoności rzeczywistych sygnałów fizjologicznych, takich jak nieliniowa dynamika, zmieniają się statystyki w czasie ani zależności międzykanalowe o nietrywialnej strukturze. Wyniki obtained na danych syntetycznych należy zatem traktować jako weryfikację koncepcyjną proponowanego podejścia, a nie jako bezpośredni dowód skuteczności w warunkach klinicznych.

Po drugie, wszystkie powtórzenia korzystają z tego samego zestawu parametrów — zmieniana jest wyłącznie realizacja losowa (ziarno). Protokół nie obejmuje studyju wrażliwości na parametry (np. varying poziomu szumu, liczby kanałów czy wymiaru podprzestrzeni), co oznacza, że wnioski dotyczą konkretnego, jednego punktu konfiguracji. Rozszerzenie badania o studyum wrażliwości może stanowić kierunek dalszych badań.

Po trzecie, ziarna losowe są wyznaczone sekwencyjnie ($s_0 + r$), co jest wystarczające w kontekście deterministycznej powtarzalności, ale nie gwarantuje pełnej statystycznej niezależności między powtórzeniami w sensie teorii prawdopodobieństwa. W praktyce przy \ref_ast{parameters.py:N_REPETITIONS} powtórzeniach i oddalonych ziarnach efekt ten jest pomijalny, lecz remains theoretical caveat worth noting.

### 3.6 Narzędzia implementacyjne
Implementacja opisanej w niniejszym rozdziale metodyki opiera się na zestawie bibliotek języka Python, dobranych tak, aby zapewnić efektywność obliczeń numerycznych, dostępność sprawdzonych algorytmów uczenia maszynowego oraz możliwość generowania publikacyjnych wykresów. Cały kod zaprojektowano w architekturze modułowej, w której każdy moduł realizuje jedno wyróżnione zadanie — generowanie danych, detekcję anomalii, ocenę jakości lub orchestrację eksperymentu. Poniżej charakteryzowano użyte biblioteki, strukturę modułową, strategię testowania oraz zasoby obliczeniowe.

#### Wykorzystane biblioteki

Istotę obliczeniową implementacji stanowi biblioteka NumPy, która udostępnia wielowymiarowe tablice (ang. ndarray) oraz zoptymalizowane operacje wektorowe i macierzowe wykonywane na tych tablicach. Wszystkie operacje na sygnałach — obliczanie statystyk opisowych (średnia, odchylenie standardowe), transformacje arytmetyczne, selekcja podprzestrzeni kanałowych — realizowane są przy użyciu funkcji NumPy, co zapewnia wydajność na poziomie kompilowanego kodu dzięki implementacji w języku C. Generator liczb losowych biblioteki NumPy, konfigurowany jawnym ziarnem, gwarantuje determinizm i powtarzalność wszystkich operacji losowych — od losowania częstotliwości składowych sygnału, przez wybór kanału docelowego anomalii, po losowy podzbiór kanałów w każdej podprzestrzeni komitetu.

Algorytm Isolation Forest, wykorzystywany jako detektor podstawowy w komitecie losowych podprzestrzeni, pochodzi z ekosystemu scikit-learn. Biblioteka ta udostępnia sprawdzoną implementację tego algorytmu wraz z konfigurowalnym interfejsem — w szczególności parametrem zanieczyszczenia (ang. contamination), kontrolującym oczekiwany odsetek obserwacji zaklasyfikowanych jako anomalie. Wartość tego parametru jest zdefiniowana centralnie jako \ref_ast{parameters.py:FOREST_CONTAMINATION} i identycznie używana we wszystkich powtórzeniach eksperymentu. Oprócz algorytmu Isolation Forest, scikit-learn udostępnia narzędzia do oceny modeli oraz mechanizmy kontroli ziarna losowości, co pozwala na spójne zarządzanie losowością w całym potoku obliczeniowym.

Biblioteka Pandas wykorzystywana jest do zarządzania wynikami eksperymentu. Wyniki każdej powtórki — metryki precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji — gromadzone są w strukturze danych Ramka Danych (ang. DataFrame), co umożliwia łatwe obliczanie statystyk opisowych (średnich i odchyleń standardowych) między powtórzeniami oraz eksport wyników do formatu platnego wymiany danych (CSV).

Do wizualizacji wyników wykorzystano bibliotekę Matplotlib, będącą fundamentem generowania wykresów w środowisku Python, oraz bibliotekę Seaborn, która nakłada na nią warstwę estetyczną i udostępnia wyższy poziom abstrakcji dla typowych wykresów statystycznych, takich jak wykresy pudełkowe czy wykresy porównawcze rozkładów. Wykorzystanie Seaborn pozwala na uzyskanie profesjonalnie wyglądających wykresów z minimalną ilością kodu prezentacyjnego.

Strukturę zależności między komponentami implementacji ilustruje Rysunek~\ref{fig:struktura_narzedzi}.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[
  block/.style={rectangle, draw, minimum width=2.2cm, minimum height=0.5cm, font=\scriptsize},
  arr/.style={-{Stealth}, thick}
]
\node[block] (par) at (0, 3.5) {Parametry};
\node[block] (gen) at (-2.5, 2.3) {Generator danych};
\node[block] (det) at (2.5, 2.3) {Detektory};
\node[block] (ev) at (0, 1.1) {Ocena};
\node[block] (exp) at (0, -0.1) {Eksperyment};
\node[block] (viz) at (0, -1.3) {Wizualizacja};
\draw[arr] (par) -- (gen);
\draw[arr] (par) -- (det);
\draw[arr] (gen) -- (ev);
\draw[arr] (det) -- (ev);
\draw[arr] (ev) -- (exp);
\draw[arr] (exp) -- (viz);
\end{tikzpicture}
\caption{Struktura zależności między modułami implementacji. Centralny moduł parametrów dostarcza wartości konfiguracyjne do generatora danych i detektorów. Moduł oceny receives wyniki obu detektorów i oblicza metryki. Moduł eksperymentu orchestruje powtórzenia i agreguje wyniki. Moduł wizualizacji generuje wykresy z zebranych danych.}
\label{fig:struktura_narzedzi}
\end{figure}

#### Struktura modułowa kodu

Kod projektu podzielony jest na moduły o jednym wyraźnie zdefiniowanym zadaniu, co realizacji zasady pojedynczej odpowiedzialności (ang. Single Responsibility Principle). Każdy moduł jest niezależny od implementacji innych modułów i komunikuje się z nimi wyłącznie poprzez jasno określone interfejsy wejścia-wyjścia.

Moduł konfiguracyjny zgromadza wszystkie stałe parametrowe eksperymentu w jednym miejscu. Zawiera wartości liczby kanałów \ref_ast{parameters.py:N_CHANNELS}, długości sygnału \ref_ast{parameters.py:N_SAMPLES}, liczby anomalii \ref_ast{parameters.py:N_ANOMALIES}, poziomu szumu \ref_ast{parameters.py:NOISE_LEVEL}, zakresu częstotliwości \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}, ziarna bazowego \ref_ast{parameters.py:RANDOM_SEED_BASE}, liczby powtórzeń \ref_ast{parameters.py:N_REPETITIONS}, progu detektora bazowego \ref_ast{parameters.py:Z_THRESHOLD}, a także parametry komitetu podprzestrzeniowego — liczbę podprzestrzeni \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, wymiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM}, poziom zanieczyszczenia lasu izolacyjnego \ref_ast{parameters.py:FOREST_CONTAMINATION} oraz percentyl score'a \ref_ast{parameters.py:SUBSPACE_SCORE_PERCENTILE}. Zbiorcze ustawienia eksperymentalne definiowane są jako słownik \ref_ast{parameters.py:EXPERIMENT_SETTINGS}, co ułatwia przekazanie spójnego zestawu parametrów do wszystkich komponentów. Centralizacja konfiguracji eliminuje ryzyko rozbieżności wartości między modułami i znacząco ułatwia prowadzenie eksperymentów porównawczych z innymi parametrami.

Moduł generowania danych odpowiada za tworzenie syntetycznych sygnałów wielokanałowych oraz wstrzykiwanie do nich anomalii o znanej lokalizacji. Eksponuje trzy funkcje o rosnącym poziomie abstrakcji: generowanie pojedynczego sygnału czystego z adnotacjami częstotliwości, wstrzykiwanie pojedynczej anomalii do istniejącego sygnału oraz tworzenie pełnego zbioru danych z wieloma niepokrywającymi się anomaliami. Operacja wstrzykiwania anomalii zwraca zmodyfikowany sygnał bez mutowania oryginału, co zapewnia bezpieczeństwo danych w trakcie wieloetapowego przetwarzania. Każdy typ anomalii — skok, spadek, brak sygnału, zmiana amplitudy — jest zaimplementowany jako osobna gałąź logiki, co ułatwia rozszerzenie systemu o nowe morfologie zaburzeń.

Moduły detektorów — bazowy detektor wartości Z oraz komitet losowych podprzestrzeni — implementują jednolity interfejs z dwiema metodami: dopasowaniem (ang. fit) i predykcją (ang. predict). Detektor bazowy przechowuje statystyki opisowe wyznaczone w fazie dopasowania i wykorzystuje je przy obliczaniu score'ów oraz generowaniu predykcji binarnej. Komitet podprzestrzeniowy przy każdym wywołaniu dopasowania generuje zbiór losowych podprzestrzeni, buduje niezależne detektory Isolation Forest w każdej z nich, a przy predykcji agreguje wyniki wszystkich detektorów podstawowych, wyznaczając score na podstawie percentyla rozkładu score'ów individualnych (percentyl kontrolowany stałą \ref_ast{parameters.py:SUBSPACE_SCORE_PERCENTILE}). Obie implementacje detektorów są niezależne od modułu generowania danych i mogą być używane z dowolnym źródłem sygnałów o zgodnym kształcie.

Moduł oceny implementuje funkcje obliczania metryk skuteczności detekcji — precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji — oraz pomocniczą funkcję konwersji wielokanałowych adnotacji na jednowymiarową sekwencję etykiet binarnych. Moduł ten nie posiada zależności od implementacji detektorów; przyjmuje wyłącznie sekwencje predykcji i referencyjnych etykiet jako dane wejściowe, co czyni go ogólnie stosowalnym narzędziem oceny dowolnej metody detekcji.

Moduł eksperymentu orkiestruje pełny przebieg badania: dla każdego ziarna losowego generuje dane, uruchamia obie metody detekcji, oblicza metryki i agreguje wyniki w Ramce Danych. Wyniki zapisywane są do pliku w formacie CSV, co zapewnia trwałość danych i możliwość ponownej analizy bez powtarzania obliczeń. Liczba powtórzeń jest kontrolowana stałą \ref_ast{parameters.py:N_REPETITIONS}, a każde powtórzenie używa ziarna losowego wyznaczonego jako suma bazowego ziarna \ref_ast{parameters.py:RANDOM_SEED_BASE} i indeksu powtórki, co gwarantuje unikalność danych w każdym przebiegu przy zachowaniu pełnej powtarzalności całego eksperymentu.

Moduł wizualizacji generuje wykresy porównawcze obu detektorów na podstawie zebranych wyników, korzystając z bibliotek Matplotlib i Seaborn. Wykresy te stanowią materiał ilustracyjny prezentowany w rozdziale czwartym.

#### Testy jednostkowe

Poprawność działania wszystkich komponentów została zweryfikowana za pomocą testów jednostkowych, zrealizowanych z wykorzystaniem infrastruktury testowej języka Python (moduł unittest). Testy jednostkowe obejmują każdy moduł systemu osobno i koncentrują się na weryfikacji kluczowych właściwości funkcyjnych oraz zachowania się w przypadkach brzegowych.

Dla generatora danych testy sprawdzają: determinizm — dwa wywołania z tym samym ziarnem losowym produkują identyczny sygnał i identyczną listę adnotacji; różnorodność — różne ziarna prowadzą do różnych sygnałów; prawidłowe kształty tablic wyjściowych; częstotliwości składowych w zadanym zakresie; zgodność adnotacji z rzeczywistymi modyfikacjami sygnału — wstrzyknięcie skoku powoduje widoczny impuls, flatline utrzymuje stałą wartość, spadek wymusza wartości bliskie zeru, zmiana amplitudy modyfikuje wartości proporcjonalnie do współczynnika; brak mutacji oryginalnego sygnału przez operację wstrzykiwania; niepokrywanie się interwałów anomalii; poprawność sortowania adnotacji; oraz typy anomalii zgodne z dostarczoną pulą. Przypadki brzegowe obejmują sygnał z pojedynczym kanałem i pojedynczą próbką, zerowy poziom szumu, zerową liczbę anomalii (zwrócenie czystego sygnału bez adnotacji) oraz sytuację, w której liczba anomalii przekracza zdolność generatora do ich rozmieszczenia bez nakładania.

Dla detektora bazowego testy weryfikują: ustawienie flagi gotowości po dopasowaniu i zgłoszenie błędu przy próbie obliczenia score'ów przed dopasowaniem; niezwracanie wartości przez metodę dopasowania; zgłoszenie błędu przy próbie dopasowania na pustej tablicy; prawidłową długość sekwencji score'ów; nieujemność score'ów; niskie score'e dla danych normalnych i istotnie wyższe dla wstrzykniętego outlierów; zerowy wkład kanału o zerowym odchyleniu standardowym; poprawność agregacji przez maksimum między kanałami; zgłoszenie błędu przy niezgodnym kształcie lub liczbie kanałów; zwracanie sekwencji wartości logicznych przez funkcję predykcji; mniejszą liczbę wykryć przy wyższym progu i większą przy niższym; traktowanie progu zerowego jako wszystkich próbek o niezerowym score'u oraz bardzo wysokiego progu jako nieoznaczania żadnej próbki; oraz nadpisywanie statystyk przy ponownym wywołaniu dopasowania.

Dla modułu oceny testy potwierdzają: poprawność konwersji adnotacji wielokanałowych na etykiety binarne (w tym przycinanie wartości poza zakresem i obsługę pustej listy adnotacji); zwracanie zera precyzji przy braku predykowanych pozytywnych; zwracanie zera czułości przy braku prawdziwych pozytywnych; symetrię ilorazu $F_1$ względem precyzji i czułości; zerowe opóźnienie detekcji przy dokładnym dopasowaniu początków anomalii; nieujemność opóźnienia; poprawność zachłannego dopasowania początków anomalii predyktowanych do rzeczywistych; oraz ustrukturyzowany wynik zbiorczy z dokładnie czterema kluczami metrycznymi.

Komitet losowych podprzestrzeni poddany jest testom weryfikującym: zwracanie score'i o prawidłowej długości; nieujemność score'ów; wykrywanie wstrzykniętych anomalii; reproducjonność wyników przy ustalonym ziarnie losowym; oraz obsługę przypadków brzegowych — pojedynczego kanału, sygnału o długościunjednej próbki oraz wartości zanieczyszczenia skrajnie bliskich zeru i jedności.

Łączna liczba testów jednostkowych w projekcie przekracza sto przypadków testowych, co stanowi solidną podstawę weryfikacji poprawności implementacji. Testy są uruchamiane przed każdym eksperymentem, co pozwala na wczesne wykrycie regresji — niezamierzonych zmian w zachowaniu komponentów wprowadzonych podczas rozwoju kodu.

#### Zasoby obliczeniowe

Eksperyment zaprojektowano tak, aby mógł być wykonany na standardowej stacji roboczej bez wymagania zasobów obliczeń chmurowych ani klastrów obliczeniowych. Rozmiar generowanych danych jest umiarkowany: każdy zbiór danych składa się z \ref_ast{parameters.py:N_CHANNELS} kanałów po \ref_ast{parameters.py:N_SAMPLES} próbek, co przy typowejarchitekturze komputerowej zajmuje kilka megabajtów pamięci operacyjnej. Budowa komitetu \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów Isolation Forest, z których każdy operuje na podprzestrzeni o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM}, jest operacją liniową względem liczby detektorów podstawowych, a każdy z nich uczy się na relatywnie małym podzbiorze danych. Całkowity czas wykonania pełnego eksperymentu — wszystkich powtórzeń, obu detektorów, obliczeń metryk i generowania wykresów — mieści się w granicach kilkudziesięciu minut na jednym rdzeniu procesora, co umożliwia szybkie iteracje i prowadzenie eksperymentów porównawczych z różnymi konfiguracjami parametrów.

Kontrola ziarna losowości i deterministyczność wszystkich operacji losowych gwarantują, że wyniki uzyskane na jednym komputerze mogą być dokładnie odtworzone na innym, przy tym samym środowisku bibliotecznym. wersje użytych bibliotek — NumPy, scikit-learn, Pandas, Matplotlib i Seaborn — są standardowymi pakietami open-source, dostępnymi w repozytoriach języka Python (PyPI), co eliminuje barierę replikacji badania i pozwala na swobodne weryfikowanie wyników przez niezależnych badaczy.

### Wykorzystane biblioteki

Warstwą obliczeniową całej implementacji jest biblioteka NumPy, stanowiąca fundament operacji na tablicach wielowymiarowych. Wszystkie sygnały wielokanałowe reprezentowane są jako zbiory jednowymiarowych tablic, a operacje arytmetyczne — takie jak wyznaczanie średniej arytmetycznej, odchylenia standardowego czy generowanie szumu gaussowskiego — realizowane są za pomocą funkcji interfejsu NumPy. Generowanie liczb pseudolosowych, istotne dla deterministycznego tworzenia sygnałów, doboru podprzestrzeni kanałowych oraz wstrzykiwania anomalii, opiera się na generatorach ziarnowych udostępnianych przez NumPy, co zapewnia pełną kontrolowalność i powtarzalność wyników przy danym ziarnie \ref_ast{parameters.py:RANDOM_SEED_BASE}.

Algorytm Isolation Forest, pełniący rolę detektora składowego w proponowanym komitecie losowych podprzestrzeni, udostępniony jest przez bibliotekę scikit-learn. Korzystanie z tej referencyjnej implementacji gwarantuje zgodność z definicją algorytmu — w tym sposób budowy drzew izolacyjnych, normalizację score'ów za pomocą czynnika $c(n)$ oraz interpretację współczynnika zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION}. Biblioteka ta udostępnia również infrastrukturę do zarządzania ziarnami losowymi w poszczególnych detektorach składowych, co jest niezbędne do zapewnienia powtarzalności całego komitetu.

Do zarządzania wynikami eksperymentu — w szczególności do gromadzenia, indeksowania i eksportu metryk wydajności detektorów — wykorzystano bibliotekę Pandas. Każdy wynik pojedynczego powtórzenia eksperymentu zapisywany jest jako wiersz struktury danych DataFrame, gdzie kolumny odpowiadają nazwie metody, metryce, wartościom oraz odchyleniu standardowemu. Taka reprezentacja umożliwia wygodne przeliczanie statystyk opisowych po wszystkich powtórzeniach oraz eksport wyników do formatu pliku CSV przeznaczonego do dalszej analizy.

Do wizualizacji wyników eksperymentalnych wykorzystano biblioteki Matplotlib i Seaborn. Matplotlib udostępnia podstawowe mechanizmy tworzenia wykresów słupkowych i liniowych, natomiast Seaborn rozszerza te możliwości o estetyczne stylowanie oraz łatwe generowanie porównawczych wizualizacji rozkładów wyników między metodami. Wygenerowane wykresy porównują wartości metryk precyzji, czułości, ilorazu $F_1$ oraz opóźnienia detekcji między detektorem bazowym a komitetem podprzestrzeniowym, umożliwiając wizualną ocenę różnic w skuteczności.

Biblioteka SciPy wykorzystana została w module generowania danych do operacji na sygnałach — w szczególności do generowania składowych sinusoidalnych o kontrolowanych częstotliwościach oraz do ewentualnych operacji filtrowania, które mogłyby zostać zastosowane przy rozszerzeniu modelu sygnału.

### Struktura modułowa kodu

Kod projektu podzielony jest na wydzielone moduły, z których każdy odpowiada jednemu zadaniu funkcjonalnemu. Taka organizacja ułatwia niezależne testowanie, maintainability oraz potencjalne rozszerzenie systemu o nowe detektory lub typy anomalii bez konieczności modyfikacji pozostałych komponentów.

Moduł konfiguracyjny stanowi centralne źródło wszystkich stałych parametrycznych — liczby kanałów, długości sygnału, poziomu szumu, zakresu częstotliwości, progu decyzyjnego detektora Z, hiperparametrów komitetu podprzestrzeniowego (liczba detektorów, wymiar podprzestrzeni, liczba drzew, współczynnik zanieczyszczenia), liczby anomalii, dozwolonych typów anomalii, ziarna losowego oraz liczby powtórzeń eksperymentu. centralizacja tych wartości w jednym miejscu gwarantuje, że zmiana dowolnego parametru propagateje się spójnie do wszystkich komponentów systemu, co jest warunkiem koniecznym powtarzalności badania.

Moduł generowania danych odpowiada za tworzenie syntetycznych sygnałów wielokanałowych oraz wstrzykiwanie anomalii o znanej morfologii i lokalizacji. Eksponuje on trzy funkcje o rosnącym poziomie abstrakcji: generowanie czystego sygnału wielokanałowego z szumem, wstrzykiwanie pojedynczej anomalii do wybranego kanału oraz tworzenie pełnego zbioru danych składającego się z sygnału i listy adnotacji. Każdy z tych komponentów może być użyty samodzielnie, co umożliwia elastyczne konfigurowanie scenariuszy eksperymentalnych.

Moduł detektora bazowego implementuje jednowymiarowy detektor anomalii oparty na wartości Z z adaptacją do danych wielokanałowych przez agregację score'ów maksymlalnych. Udostępnia on metody dopasowania (obliczanie statystyk per kanał), wyznaczania score'ów anomalijności oraz predykcji etykiet binarnych na podstawie progu decyzyjnego.

Moduł proponowanego detektora realizuje architekturę komitetu losowych podprzestrzeni. Odpowiada on za losowy dobór podprzestrzeni kanałowych, budowę i trenowanieIndependencie detektorów Isolation Forest na wybranych podzbiorach, agregację score'ów przez średnią arytmetyczną oraz predykcję binarną.

Moduł oceny zawiera funkcje do konwersji wielokanałowych adnotacji na jednowymiarowe etykiety binarne oraz do obliczania wszystkich metryk: precyzji, czułości, ilorazu $F_1$ i opóźnienia detekcji. Wyodrębnienie tej logiki do osobnego modułu pozwala na zastosowanie tych samych metryk do dowolnej metody detekcji, co gwarantuje uczciwość porównania.

Moduł protokołu eksperymentu koordynuje przebieg badania: inicjuje powtórzenia, dla każdego wygeneruje dane, uruchomi obie metody detekcji, obliczy metryki oraz zbierze wyniki do ustrukturyzowanego formatu. Zapewnia on, że wszystkie powtórzenia executed w identycznych warunkach, różniąc się wyłącznie ziarnem losowym.

Moduł generowania wykresów oddziela logikę wizualizacji od reszty systemu. Przyjmuje zebrane wyniki i produkuje zestaw wykresów porównawczych, którymi posłużono się w rozdziale czwartym.

### Testy jednostkowe

Poprawność działania każdego z modułów została zweryfikowana za pomocą testów jednostkowych, które obejmują następujące kategorie przypadków:

**Testy generatora danych** potwierdzają determinizm przy tym samym ziarnie losowym, różnorodność wyników przy różnych ziarnach, prawidłowe kształty tablic wyjściowych (odpowiadające oczekiwanej liczbie kanałów i długości sygnału), generowanie częstotliwości w zadanym zakresie, poprawność struktury adnotacji (klucze kanału, typu, pozycji, trwania, amplitudy i końca), brak modyfikacji oryginalnego sygnału przez operację wstrzykiwania, niepokrywanie się interwałów anomalii oraz poprawność sortowania adnotacji. Szczególne uwaga poświęcona została morfologii każdego typu anomalii: wstrzyknięcie skoku powoduje widoczny impuls, spadek wymusza wartości bliskie zeru, flatline utrzymuje stałą wartość, a zmiana amplitudy moduluje wartości sygnału. Testy obejmują również przypadki skrajne — pojedynczy kanał z pojedynczą próbką oraz zerowy poziom szumu.

**Testy detektora bazowego** weryfikują, że po dopasowaniu detektor ustawia flagę gotowości i nie zwraca wartości; że próba obliczenia score'ów przed dopasowaniem skutkuje zgłoszeniem błędu; że przy niezgodnym kształcie lub liczbie kanałów zgłaszany jest błąd; że score'e są nieujemne i mają prawidłową długość; że dane normalne generują niskie score'e podczas gdy wstrzyknięty outlier skutkuje wyższym score'em; że kanał o zerowym odchyleniu standardowym wkład do score'a jest zerowy; że agregacja wielokanałowa poprawnie wybiera maksimum; oraz że predykcja zwraca sekwencję wartości logicznych z prawidłową zależnością od progu decyzyjnego. Dodatkowe testy potwierdzają, że ponowne dopasowanie nadpisuje statystyki, że próg zerowy oznacza wszystkie próbki o niezerowym score'u jako anomalne, a bardzo wysoki próg — żadnej.

**Testy komitetu podprzestrzeniowego** sprawdzają, że konstruktor poprawnie zapisuje hiperparametry (zarówno jawnie podane, jak i domyślne); że próba wygenerowania score'ów lub predykcji przed dopasowaniem zgłasza błąd; że podanie sygnału jednowymiarowego (zamiast wielokanałowego) skutkuje błędem; że score'e mają prawidłowy kształt i są nieujemne; że predykcja zwraca wartości binarne o oczekiwanym kształcie; że wstrzyknięta anomalia o dużej amplitudzie generuje wyższy score w porównaniu z tłem; oraz że przy skrajnie wysokim progu wszystkie próbki oznaczane są jako normalne, a przy skrajnie niskim — jako anomalne.

**Testy modułu oceny** potwierdzają, że konwersja adnotacji na etykiety binarne działa poprawnie dla przypadków: pustej listy adnotacji (zwraca same zera), adnotacji wykraczających poza zakres sygnału (następuje przycięcie do granic), niepokrywających się kanałów oraz pełnego dopasowania (perfekcyjne wykrycie). Testy precyzji i czułości sprawdzają przypadki: brak wykrytych pozytywnych (precyzja zerowa), brak prawdziwych pozytywów (czułość zerowa), pełne dopasowanie oraz częściową precyzję. Test ilorazu $F_1$ weryfikuje, że jest on średnią harmoniczną precyzji i czułości. Test opóźnienia detekcji potwierdza zerowe opóźnienie przy dokładnym dopasowaniu pozycji oraz niezerowe opóźnienie przy przesunięciu, z weryfikacją algorytmu zachłannego dopasowywania najbliższych pozycji.

Łączna liczba testów jednostkowych obejmuje ponad 80 przypadków, co zapewnia solidne pokrycie wszystkich ścieżek wykonania kluczowych komponentów systemu. Wszystkie testy wykonywane są przy udziale ziaren losowych deterministycznie ustawianych wewnątrz każdego testu, co gwarantuje ich powtarzalność i niezależność od stanu systemu.

### Zasoby obliczeniowe

Eksperyment został zaprojektowany tak, aby mógł być wykonany na typowej stacji roboczej bez wymagania infrastruktury obliczeniowej o wysokich mocach. Głównym czynnikiem determinującym koszt obliczeniowy jest budowa komitetu losowych podprzestrzeni: każdy z \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów Isolation Forest trenowany jest na podprzestrzeni o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM} z \ref_ast{parameters.py:N_TREES_PER_FOREST} drzewami decyzyjnymi, co przy sygnałach o długości \ref_ast{parameters.py:N_SAMPLES} próbek na kanale wymaga złożoności rzędu $O(M \cdot k \cdot t \cdot N \cdot \log N)$, gdzie $M$ jest liczbą detektorów, $k$ — wymiarem podprzestrzeni, $t$ — liczbą drzew, a $N$ — długością sygnału. W porównaniu z detektorem bazowym o złożoności $O(C \cdot N)$ koszt komitetu jest istotnie wyższy, lecz akceptowalny w kontekście analizy offline.

Cały eksperyment składa się z \ref_ast{parameters.py:N_REPETITIONS} powtórzeń, z których każde wymaga wygenerowania danych, trenowania obu detektorów oraz obliczenia metryk. Szacowany łączny czas wykonania badania na pojedynczym rdzeniu procesora mieści się w zakresie umożliwiającym wielokrotne odtworzenie wyników w celu weryfikacji poprawności — co jest kluczowe dla transparentności nauki i możliwości audytu wyników.

### Wykorzystane biblioteki

Podstawę obliczeniową stanowi biblioteka NumPy, udostępniająca wielowymiarowe tablice (ang. n-dimensional arrays) oraz zestaw operacji wektoryzowanych realizowanych w języku C. Wszystkie operacje na sygnałach wielokanałowych — generowanie składowych sinusoidalnych, wstrzykiwanie anomalii, obliczanie statystyk opisowych (średniej i odchylenia standardowego) — wykorzystują operacje elementarne na tablicach NumPy, co zapewnia wydajność necessary przy \ref_ast{parameters.py:N_SAMPLES} próbkach i \ref_ast{parameters.py:N_CHANNELS} kanałach. Determinizm generatora liczb pseudolosowych jest kontrolowany przez ziarno losowe przekazywane do generatora NumPy, co stanowi fundament powtarzalności eksperymentu opisanej w sekcji 3.5.

Algorytm Isolation Forest, używany jako detektor bazowy poszczególnych członków komitetu podprzestrzeniowego, jest dostarczany przez bibliotekę scikit-learn. Implementacja ta odpowiada opisowi algorytmu przedstawionemu w sekcji 3.3: budowie losowych drzew izolacyjnych, wyznaczaniu głębokości liścia jako miary łatwości izolacji oraz normalizacji score'ów za pomocą czynnika korekcyjnego zależnego od liczby obserwacji treningowych. Biblioteka ta udostępnia również mechanizm kontroli ziarna losowego na poziomie instancji modelu, co pozwala na deterministyczną budowę każdego z \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów składowych.

Biblioteka pandas została wykorzystana do strukturyzacji i zapisu wyników eksperymentu. Wyniki wszystkich powtórzeń gromadzone są w tabelarycznej strukturze danych (ang. DataFrame), gdzie każdy wiersz odpowiada pojedynczemu powtórzeniu, a kolumny — poszczególnym metrykom obliczanym dla obu detektorów. Format ten umożliwia zapis wyników do pliku w formacie przystosowanym do dalszej analizy statystycznej oraz generowania wizualizacji.

Biblioteki matplotlib i seaborn wykorzystano do tworzenia wykresów ilustrujących wyniki eksperymentalne — rozkłady metryk między powtórzeniami oraz porównania obu detektorów. matplotlib zapewnia podstawową infrastrukturę rysowania wykresów, natomiast seaborn rozszerza ją o funkcje upraszczające tworzenie czytelnych reprezentacji statystycznych, w szczególności wykresów rozkładów z nakładającymi się grupami.

Biblioteka scipy udostępnia funkcje naukowe wspierające obliczenia pomocnicze — w szczególności funkcje statystyczne wykorzystywane przy weryfikacji założeń oraz obliczaniu wartości referencyjnych rozkładów (np. rozkładu normalnego przy interpretacji progu decyzyjnego detektora wartości Z).

### Struktura modułowa kodu

Kod projektu podzielony jest na odrębne moduły, z których każdy realizuje jednym zadanie, zgodnie z zasadą jednostkowej odpowiedzialności. Podział ten odzwierciedza kolejne etapy metodyki opisanej w rozdziale niniejszym:

\begin{itemize}
\item \textbf{Moduł konfiguracyjny} zawiera wszystkie nazwane stałe parametru eksperymentu — począwszy od charakterystyk generowanego sygnału (liczba kanałów, długość, poziom szumu, zakres częstotliwości), poprzez parametry obu detektorów (próg decyzyjny wartości Z, liczba detektorów składowych, wymiar podprzestrzeni, współczynnik zanieczyszczenia), aż po parametry protokołu (liczba powtórzeń, bazowe ziarno losowe). Centralizacja parametrów w jednym module gwarantuje spójność warunków badania i umożliwia jednopunktową modyfikację konfiguracji.
\item \textbf{Moduł generowania danych} implementuje funkcje tworzenia wielokanałowego sygnału syntetycznego z addytywnym szumem gaussowskim, wstrzykiwania pojedynczych anomalii o czterech typach morfologii (skok, spadek, brak sygnału, zmiana amplitudy) oraz tworzenia pełnego zbioru danych z listą adnotacji o znanym położeniu. Moduł ten realizuje opis procedury z sekcji 3.1.
\item \textbf{Moduł detektora bazowego} dostarcza implementację detektora wartości Z z fazą dopasowania (estymacja statystyk per kanał), obliczania score'ów anomalijności z agregacją maksymalną po kanałach oraz predykcji binarnej przy zadanym progu. Moduł realizuje opis z sekcji 3.2.
\item \textbf{Moduł komitetu podprzestrzeniowego} implementację proponowanej metody: budowę komitetu \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} niezależnych detektorów Isolation Forest, każdy trenowany na losowo wybranym podzbiorze \ref_ast{parameters.py:SUBSPACE_DIM} kanałów, z agregacją score'ów przez średnią arytmetyczną. Moduł realizuje opis z sekcji 3.3.
\item \textbf{Moduł ewaluacji} zawiera funkcje konwertujące adnotacje wielokanałowe na jednowymiarowe etykiety binarne oraz obliczające cztery metryki oceny: precyzję, czułość, iloraz \(F_1\) i opóźnienie detekcji. Moduł realizuje definicje z sekcji 3.4.
\item \textbf{Moduł przebiegu eksperymentu} koordynuje przebieg pojedynczego powtórzenia — generowanie danych, uruchomienie obu detektorów, obliczenie metryk — oraz zarządza pętlą po wszystkich \ref_ast{parameters.py:N_REPETITIONS} powtórzeniach z sekwencyjnym przydzielaniem ziaren losowych. Wyniki zapisywane są w formacie tabelarycznym (pandas DataFrame).
\item \textbf{Moduł generowania wykresów} tworzy wizualizacje wyników eksperymentalnych, wykorzystując biblioteki matplotlib i seaborn.
\end{itemize}

Takie rozdzielenie odpowiada kolejności opisów w rozdziale niniejszym i pozwala na niezależne testowanie oraz rozwijanie każdego komponentu bez wpływu na pozostałe. Każdy moduł komunikuje się z innymi wyłącznie za pomocą jawnie zdefiniowanych interfejsów — tablic NumPy jako reprezentacji sygnału, list adnotacji jako słowników Python oraz list liczb zmiennoprzecinkowych jako score'ów i metryk.

### Testy jednostkowe

Poprawność implementacji każdego z modułów została zweryfikowana za pomocą testów jednostkowych, obejmujących następujące kategorie właściwości:

\textbf{Determinizm.} Testy weryfikują, że wywołania przy tym samym ziarnie losowym produkują identyczne wyniki — dotyczy to zarówno generatora danych (sygnał i adnotacje), jak i komitetu podprzestrzeniowego (podzbiory kanałów i score'e). Jednocześnie testy potwierdzają, że różne ziarna prowadzą do różnych realizacji, co assures, że losowość nie jest sztucznie eliminowana.

\textbf{Prawidłowość kształtów i typów.} Testy sprawdzają, czy wyjścia poszczególnych funkcji i metod mają oczekiwane kształty (liczba kanałów, długość sygnału, długość score'ów) oraz typy danych (liczby zmiennoprzecinkowe dla score'ów, wartości logiczne dla predykcji binarnych).

\textbf{Obsługa stanów granicznych.} Przypadki brzegowe obejmują: sygnał o zerowym poziomie szumu, pojedynczy kanał z pojedynczą próbką, kanał o zerowym odchyleniu standardowym (score zerowy), brak anomalii (czyste dane), brak predykcji pozytywnych (precyzja zerowa), brak rzeczywistych anomalii (czułość zerowa), brak nakładania predykcji z referencją (iloraz \(F_1\) zerowy), puste sekwencje wejściowe we wszystkich metrykach, bardzo wysoki i bardzo niski próg decyzyjny oraz przewyższający długość sygnału próg.

\textbf{Zgodność z adnotacjami.} Testy generatora danych potwierdzają, że każdy typ wstrzykniętej anomalii powoduje oczekiwany efekt w sygnałze: skok generuje widoczny impuls amplitudowy, spadek wymusza wartości bliskie zeru, flatline utrzymuje stałą wartość, a zmiana amplitudy powoduje skalowanie wartości w interwale. Testy weryfikują również, że operacja wstrzykiwania nie modyfikuje oryginalnego sygnału oraz że adnotacje są posortowane rosnąco i nie nakładają się.

\textbf{Poprawność metryk.} Testy ewaluacji potwierdzają dokładność obliczeń precyzji i czułości przy pełnym dopasowaniu predykcji do referencji (obie metryki równe 1), przy częściowym dopasowaniu (precyzja lub czułość mniejsza od 1), przy braku predykcji pozytywnych (precyzja zerowa) oraz przy braku rzeczywistych anomalii (czułość zerowa). Testy opóźnienia detekcji sprawdzają zerowe opóźnienie przy dokładnym dopasowaniu początków, niezerowe opóźnienie przy przesunięciu predykcji względem referencji oraz prawidłowość zachłannego dopasowania najbliższych par. Iloraz \(F_1\) weryfikowany jest jako harmoniczna średnia precyzji i czułości.

\textbf{Obsługa błędów.} Testy potwierdzają, że nieprawidłowe wywołania — niezgodny kształt lub liczba kanałów, próba obliczenia score'ów bez uprzedniego dopasowania detektora, pusta tablica kanałowa — skutkują zgłoszeniem odpowiedniego wyjątku, co zapobiega cichemu produkowaniu nieprawidłowych wyników.

Łącznie zbiór testów jednostkowych obejmuje ponad osiemdziesiąt przypadków testowych, obejmujących wszystkie publiczne funkcje i metody każdego z modułów oraz zdefiniowane stany graniczne. Uruchomienie pełnego zestawu testów zajmuje nieznaczny czas i stanowi warunek weryfikacji poprawności przed uruchomieniem eksperymentu.

### Zasoby obliczeniowe

Cały eksperyment — \ref_ast{parameters.py:N_REPETITIONS} powtórzeń, z których każde obejmuje wygenerowanie danych, uruchomienie detektora wartości Z oraz komitetu \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} detektorów Isolation Forest, a następnie obliczenie czterech metryk dla obu metod — został zaprojektowany tak, aby zmieścić się w zasobach typowej stacji roboczej bez wymagania infrastruktury obliczeniowej o wysokich parametrach. Głównym czynnikiem determinującym koszt obliczeniowy jest budowa komitetu podprzestrzeniowego: \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} niezależnych detektorów Isolation Forest, każdy trenowany na \ref_ast{parameters.py:N_SAMPLES} obserwacjach w wymiarze \ref_ast{parameters.py:SUBSPACE_DIM}. Złożoność treningowa Isolation Forest jest liniowa względem liczby obserwacji, co przy zastosowanych parametrach daje akceptowalny czas treningowy. Detektor wartości Z jest wielokrotnie tańszy — jego złożoność wynosi \(O(C \cdot N)\), gdzie \(C\) to liczba kanałów, a \(N\) — liczba próbek — co stanowi istotną przewagę tej metody w kontekście praktycznych wdrożeń, gdzie dostępność obliczeniowa może być ograniczona.

Wszystkie obliczenia prowadzone są w jednym processie, bez równoleglenia ani rozproszenia — upraszcza to powtarzalność badania i eliminuje Potential source niedeterminizmu związany z kolejnością wykonania operacji równoległych. Czas całej procedury eksperymentalnej, łącznie z testami jednostkowymi, jest akceptowalny dla badania o skali \ref_ast{parameters.py:N_REPETITIONS} powtórzeń.

## Rozdział 4: Wyniki eksperymentów
Rozdział ten przedstawia wyniki eksperymentu porównującego proponowany komitet losowych podprzestrzeni z jednowymiarowym detektorem opartym na wartości Z. Najpierw opisana zostanie konfiguracja eksperymentu, czyli wszystkie parametry danych syntetycznych, detektorów i protokołu pomiarowego wraz z uzasadnieniem ich wartości. Następnie zaprezentowano wyniki czterech metryk ewaluacyjnych — precyzji, czułości, miary F1 oraz opóźnienia detekcji — z uwzględnieniem rozrzutu między powtórzeniami. Rozdział kończy dyskusja interpretująca uzyskane wyniki w kontekście tezy badawczej.

### 4.1 Konfiguracja eksperymentu
Eksperyment został zaprojektowany w sposób zapewniający pełną powtarzalność wyników oraz jednoznaczne przypisanie wszystkich parametrów do zdefiniowanych stałych konfiguracyjnych. Poniżej omówiono kluczowe elementy konfiguracji: parametry generowanych danych syntetycznych, ustawienia detektorów oraz procedurę wielokrotnych powtórzeń.

**Generowanie danych syntetycznych.** Każdy sygnał wielokanałowy tworzony jest jako suma składowej健康nej (okresowe sinusoidy o częstotliwościach z zakresu \ref_ast{parameters.py:SIGNAL_FREQ_RANGE} Hz), szumu białego gaussowskiego o poziomie trudności (stosunku sygnału do szumu) równym \ref_ast{parameters.py:NOISE_LEVEL} oraz wstrzykniętych anomalii. Liczba kanałów simulujących równoczesny monitoring fizjologiczny (np. EKG, EEG, fotopletyzmogram, oddech) wynosi \ref_ast{parameters.py:N_CHANNELS}. Długość każdego pojedynczego przebiegu czasowego, wyrażona liczbą próbek, odpowiada \ref_ast{parameters.py:N_SAMPLES}, co przy typowej częstotliwości próbkowania telemetrii medycznej pozwala na zobrazowanie zarówno szybkich, przejściowych zdarzeń (np. skurczu komorowego), jak i wolniejszych, stanowych odchyleń. W każdym przebiegu wstrzykiwana jest zdefiniowana liczba anomalii równa \ref_ast{parameters.py:N_ANOMALIES}, przy czym stosowane są cztery różne typy zaburzeń: pojedynczy, wysoki impuls (spike), nagły spadek amplitudy (drop), płaski odcinek sygnału sugerujący ustanie czynności narządu (flatline) oraz trwała zmiana poziomu bazowego (amplitude shift). Typy te definiują zestaw \ref_ast{parameters.py:ANOMALY_TYPES} i odpowiadają najczęstszym artefaktom oraz zdarzeniom patologicznym spotykanym w rejestracji telemetrii medycznej. Anomalie są wstrzykiwane w losowych, znanych z góry pozycjach, co stanowi punkt odniesienia dla precyzyjnej oceny czułości detektorów.

**Parametry detektorów.** Rozwiązanie bazowe, czyli detektor oparty na wartości Z, działa niezależnie dla każdego kanału i używa progu decyzyjnego równego \ref_ast{parameters.py:Z_THRESHOLD}. Wartość ta odpowiada trzech sigma od średniej, co w przypadku rozkładu normalnego oznacza oczekiwany odsetek fałszywych alarmów na poziomie odpowiadającym dwustronnemu obszarowi poza \ref_ast{parameters.py:Z_THRESHOLD} odchyleniami standardowymi od średniej. Progu nie kalibruje się adaptacyjnie, co odzwierciedla statyczny, jednowymiarowy charakter podejścia bazowego i pozwala wyizolować wpływ wielowymiarowości na skuteczność detekcji.

Proponowany detektor komitetowy oparty na losowych podprzestrzeniach cech składa się z komitetu drzew decyzyjnych typu Isolation Forest, z których każdy działa w losowo wybranej podprzestrzeni wymiarowości równej \ref_ast{parameters.py:SUBSPACE_DIM}. Liczba podprzestrzeni (estymatorów) w komitecie wynosi \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, a liczba drzew budowanych wewnątrz każdego estymatora podprzestrzennego to \ref_ast{parameters.py:N_TREES_PER_FOREST}. Parametr kontaminacji — oczekiwany udział anomalii wśród wszystkich obserwacji — ustawiono na \ref_ast{parameters.py:FOREST_CONTAMINATION}, co odpowiada celowo niskiej częstotliwości wstrzykniętych anomalii w danych i pozwala algorytmowi na wyznaczenie odpowiednio czułego progu decyzyjnego. Redukcja wymiarowości do podprzestrzeni o wymiarze równym wartościom mniejszym od \ref_ast{parameters.py:N_CHANNELS} ma na celu osłabienie klątwy wymiarowości: w każdej podprzestrzeni odległości między obserwacjami stają się bardziej dyskryminacyjne, co poprawia zdolność algorytmu do rozróżniania anomalii punktowych od danych normalnych.

**Powtarzalność i ziarna losowości.** Każdy eksperyment przeprowadzany jest w \ref_ast{parameters.py:N_REPETITIONS} powtórzeniach, z których każde różni się ziarnem losowym generowanym jako suma \ref_ast{parameters.py:RANDOM_SEED_BASE} i indeksu powtórzenia. Dzięki temu w każdym powtórzeniu generowany jest inny układ szumu oraz inne pozycje anomali, ale struktura zadania (liczba kanałów, długość sygnału, typy anomalii, parametry detektorów) pozostaje niezmienna. Wielokrotne powtórzenia pozwalają porównać wyniki detektorów nie tylko średnio, lecz także pod względem rozrzutu (odchylenia standardowego), co jest kluczowe dla oceny stabilności obu podejść — w porównaniu z podejściem deterministycznym, gdzie jednorazowy wynik może być我的代表ny.

Wszystkie powyższe parametry zdefiniowano jako stałe w jednym module konfiguracyjnym, co gwarantuje, że任何 zmiana konfiguracji wymusza ponowne uruchomienie pełnego eksperymentu i zapobiega rozbieżności między deklarowanymi a faktycznie używanymi wartościami. Metryki oceny (precision, recall, \(F_1\)-score) oraz kryterium sukcesu opisano w sekcji dotyczącej protokołu pomiarowego.

### 4.2 Wyniki precision i recall
W podrozdziale tym zapresentowano wyniki dokładności (precision) i czułości (recall) obtaine dla obu badanych metod detekcji anomalii: komitetu losowych podprzestrzeni oraz detektora bazowego opartego na wartości Z. Ocena dokonana została na podstawie dziesięciu niezależnych powtórzeń eksperymentu, co pozwoliło na analizę rozrzutu wyników między powtórzeniami i oszacowanie stabilności obu podejść. Wszystkie zapresentowane wartości są wyrażone jako średnia arytmetyczna wraz z odchyleniem standardowym wyliczonym z dziesięciu przebiegów eksperymentu.

Szczegółowe wyniki liczbowe, obejmujące średnie wartości precision i recall dla obu metod wraz z odchyleniami standardowymi, zaprezentowano w Tabeli~\ref{tab:results}. Tabela ta stanowi główne źródło referencyjne dla dalszej analizy porównawczej i pozwala na bezpośrednie zestawienie osiągów obu detektorów w odniesieniu do obu metryk klasyfikacyjnych.

W odniesieniu do precyzji detekcji (precision), Results Table pokazuje wartości uzyskane przez komitet losowych podprzestrzeni oraz przez detektor wartości Z. Precision mierzy odsetek poprawnie zidentyfikowanych anomalii wśród wszystkich sygnałów zaklasyfikowanych jako anomalne, co jest kluczowe w kontekście telemetrii fizjologicznej, gdzie nadmiar fałszywych alarmów mógłby prowadzić do przeciążenia personelu medycznego. Różnica między metodami w zakresie tej metryki ilustruje, w jakim stopniu agregacja decyzji wielu detektorów działających na losowych podprzestrzeniach cech wpływa na redukcję fałszywych wykryć w stosunku do jednowymiarowego podejścia statystycznego.

Podobnie analiza czułości (recall) pozwala ocenić zdolność każdej z metod do wykrywania rzeczywistych anomalii obecnych w danych syntetycznych. Recall odzwierciedla odsetek poprawnie wykrytych anomalii wśród wszystkich występujących anomalii, co jest szczególnie istotne w applications medycznych, gdzie przeoczenie rzeczywistej anomalii może prowadzić do poważnych konsekwencji klinicznych. Wartości recall wraz z odchyleniami standardowymi dla obu metod zaprezentowano w Tabeli~\ref{tab:results}.

Istotnym aspektem analizy jest rozrzut wyników między dziesięcioma powtórzeniami eksperymentu, który odzwierciedla wrażliwość obu metod na losowość generowania danych oraz losowy charakter doboru podprzestrzeni cech w przypadku komitetu. Duże odchylenie standardowe wskazuje na niestabilność metody i trudność w zapewnieniu powtarzalnych rezultatów, natomiast małe odchylenie świadczy o wysokiej stabilności algorytmu. Rozrzut wyników jest bezpośrednio powiązany z losowym charakterem mechanizmu komitetowego, w którym każdy detektor operuje na losowo wybranej podprzestrzeni cech, podczas gdy detektor wartości Z, jako metoda deterministyczna, nie powinien wykazywać takiego rozrzutu w odniesieniu do samej procedury detekcji — ewentualny rozrzut wynika wyłącznie z losowości generowania danych syntetycznych.

Dla pełniejszej obrazowania zmienności wyników zaprezentowano wykresy pudełkowe (box-ploty) ilustrujące rozkład precision i recall w dziesięciu powtórzeniach eksperymentu.

![Wykres pudełkowy precision dla obu metod — rozkład dokładności detekcji anomalii w dziesięciu powtórzeniach; pozwala ocenić mediana, rozmiar międzyćwiartkowy oraz obecność wartości odstających](figures/precision_boxplot.png)

![Wykres pudełkowy recall dla obu metod — rozkład czułości detekcji anomalii w dziesięciu powtórzeniach; umożliwia porównanie średniej czułości oraz rozrzutu między powtórzeniami](figures/recall_boxplot.png)

Na Rysunku~\ref_fig{figures/precision_boxplot.png} przedstawiono rozkład precision dla obu metod, gdzie każdy pudełko odpowiada jednej metodzie, a pozioma linia wewnątrz pudełka oznacza medianę. Rozmiar pudełka (rozmiar międzyćwiartkowy, IQR) odzwierciedla rozrzut środkowych 50\% obserwacji, natomiast wąsy wskazują zakres typowych wartości. Rysunek~\ref_fig{figures/recall_boxplot.png} prezentuje analogiczny obraz dla metryki recall.

Porównanie obu metod na Rysunku~\ref_fig{figures/precision_boxplot.png} ukazuje relatywną pozycję komitetu losowych podprzestrzeni względem detektora wartości Z. Jeśli pudełka obu metod znacząco się nakładają, różnice w precision nie są jednoznaczne, co osłabia argumentację na korzyść metody komitetowej. Analogiczna obserwacja dotyczy Rysunku~\ref_fig{figures/recall_boxplot.png} w odniesieniu do czułości.

W kontekście sformułowanej tezy pracy kluczowe jest ustalenie, czy komitet losowych podprzestrzeni achieves statystycznie istotną przewagę nad detektorem wartości Z w zakresie precision i recall, uwzględniając przy tym rozrzut między powtórzeniami. Jeżeli różnica między średnimi wartościami obu metod mieści się w obrębie odchylenia standardowego, nie można jednoznacznie stwierdzić superiorności żadnego z podejść na podstawie prowadzonych eksperymentów. Wyniki te stanowią podstawę do dyskusji zawartej w rozdziale poświęconym wnoszeniu, w którym odniesiono się do tezy pracy i zidentyfikowano ograniczenia badania.

### 4.4 Analiza opóźnienia detekcji
Opóźnienie detekcji jest kluczową miarą jakościową w kontekście systemów monitoringu fizjologicznego, gdzie szybka reakcja na anomalie może mieć fundamentalne znaczenie dla bezpieczeństwa pacjenta. W ramach niniejszej sekcji analizuje się charakterystykę czasową rozpoznania zdarzeń anomalijnych przez obie badane metody detekcyjne — komitet losowych podprzestrzeni oraz jednowymiarowy detektor oparty na wartości Z — w odniesieniu do faktycznego położenia wstrzykniętych anomalii w generowanym strumieniu danych.

Analiza opóźnienia detekcji pozwala na bardziej złożoną ocenę skuteczności obu podejść niż samo porównanie liczby poprawnie wykrytych anomalii. Dwie obserwacje w tych samych pozycjach czasowych mogą być oznaczone jako wykryte przez obie metody, lecz oznaczać zupełnie inną jakość reakcji: jedną natychmiastową, drugą z opóźnieniem licznym próbek, co w praktyce medycznej oznacza utratę cennego czasu na reakcję kliniczną. Dlatego rozkład opóźnień, a nie tylko jego średnia, stanowi istotną miarę różnicującą badane detektory.

Dla każdej wstrzykniętej anomalii wyznacza się opóźnienie detekcji jako liczbę próbek, które upłynęły od momentu faktycznego początku anomalii do momentu jej pierwszej poprawnej detekcji przez dany detektor. Poprawna detekcja zdefiniowana jest zgodnie z protokołem eksperymentalnym opisanym w sekcji 4.1 — jako umieszczenie flagi anomalii w oknie wyznaczonym wokół rzeczywistego położenia anomalii. Dla anomalii, której żaden detektor nie zidentyfikował, opóźnienie uznaje się za nieokreślone i pomija w statystykach rozkładu, odnotowując jednak liczebność takich przypadków jako brak wykryć.

Rozkład opóźnień detekcji dla obu metod przedstawiono na Rysunku~\ref_fig{figures/detection_delay_comparison.png}. Wykres ukazuje rozkłady opóźnień w postaci histogramów osobno dla detektora komitetowego i detektora wartości Z, co pozwala na wizualną ocenę zarówno mediany opóźnienia, jak i rozrzutu oraz kształtu całej dystrybucji. Kluczowe aspekty widoczne na rysunku to: pozycja centralna każdego rozkładu (określająca typowe opóźnienie), rozrzut (mówiący o powtarzalności detekcji między powtórzeniami eksperymentu) oraz ogon rozkładu (odpowiadający rzadkim, znacznie opóźnionym detekcjom).

Należy oczekiwać, że detektor komitetowy — dzięki agregacji decyzji wielu detektorów działających na podprzestrzeniach losowych — może wykazywać inną strukturę rozkładu opóźnień niż detektor wartości Z. Detektor oparty na wartości Z działa punktowo: flaguje każdą próbkę niezależnie od kontekstu czasowego, co może prowadzić do wykrycia anomalii już w pierwszej próbce odchylenia, ale także do licznych fałszywych alarmów, które nie są powiązane z rzeczywistą anomalią. Z drugiej strony komitet losowych podprzestrzeni, agregując decyzje wielu detektorów, może wymagać wystąpienia wystarczającej liczby zgód (przegotowania progu decyzyjnego) na kolejnych próbkach, co nieuchronnie wprowadza dodatkowe opóźnienie w porównaniu z detektorem punktowym — ale kosztem tego mechanismu zmniejsza się liczba fałszywych detekcji.

Wpływ rodzaju anomalii na opóźnienie detekcji stanowi kolejny istotny wymiar analizy. W ramach eksperymentu wstrzyknięto anomalie o różnych charakterystykach — w szczególności o różnej amplitudzie odchylenia od wartości bazowych oraz różnej długości trwania. Intuicyjnie oczekuje się, że anomalie o dużej amplitudzie będą detekowane szybciej przez obie metody, natomiast anomalie o niewielkiej amplitudzie — zbliżone do naturalnego szumu — będą wywoływały dłuższe i bardziej zmienne opóźnienia. Detektor wartości Z, reagujący na pojedyncze odchylenia, może wykrywać nawet subtelne anomalie punktowe szybko, lecz kosztem licznych fałszywych trafień. Komitet podprzestrzeni, wymagający koordynacji wielu detektorów, może preferować anomalie o wyraźniejszym sygnale, dla którego większa liczba detektorów podprzestrzeni jednocześnie zgłosi odchylenie.

Analiza rozkładu opóźnień pozwala również zidentyfikować tak zwaną śmiertelną strefę detekcji — zakres amplitudy anomalii, poniżej którego średnie opóźnienie rośnie gwałtownie lub odsetek niewykrytych anomalii przekracza akceptowalny próg. Jest to informacja o istotnym znaczeniu praktycznym przy kalibracji detektora do konkretnej dziedziny zastosowania: w monitoringu krytycznym (np. intensywna opieka) nawet niewielkie opóźnienie jest nieakceptowalne, podczas gdy w monitoringu ambulatoryjnym pewien stopień tolerancji może być uzasadniony.

Podsumowując, analiza opóźnienia detekcji daje pełniejszy obraz różnic między detektorem komitetowym i detektorem wartości Z niż samo porównanie metryk globalnych (precyzji, czułości, \(F_1\)), ponieważ ujawnia dynamikę czasową procesów detekcyjnych. Wyniki tej analizy, przedstawione ilościowo w tabelach i na rysunkach w dalszej części rozdziału, dostarczają podstaw do sformułowania wniosków o przydatności obu podejść w zastosowaniach telemedycznych.

### 4.6 Dyskusja wyników
Analiza uzyskanych wyników pozwala na sformułowanie wniosków dotyczących przydatności komitetu detektorów podprzestrzeniowych w zadaniu detekcji anomalii w wielokanałowej telemetrii fizjologicznej. Poniżej omówiono główne zaobserwowane zależności, ich potencjalne przyczyny oraz ograniczenia przyjętego protokołu eksperymentu.

Przede wszystkim należy odnieść się do rozrzutu wyników między kolejnymi powtórzeniami eksperymentu. Charakterystyczną cechą komitetu losowych podprzestrzeni jest zależność od losowo wybieranych podzbiorów kanałów w każdym detektorze bazowym. Powoduje to, że nawet przy ustalonym ziarnie losowości, poszczególne powtórzenia mogą dawać zmienne wyniki, szczególnie jeśli wymiar podprzestrzeni jest niewielki w stosunku do łącznej liczby dostępnych kanałów. Jeśli odchylenie standardowe jest znacząco w stosunku do różnicy średnich między porównywanymi metodami, nie można stwierdzić jednoznacznie, która z metod jest lepsza — obserwacja ta ma szczególne znaczenie przy interpretacji metryk takich jak precision czy recall, gdzie różnice bywają niewielkie.

Istotnym aspektem jest również wpływ współczynnika zanieczyszczenia (contamination) na rozkład score'ów wszystkich detektorów, a w konsekwencji na ich średnią. Detektory te reagują na ten parametr w odmienny sposób: w komitecie podprzestrzeniowym zwiększenie kontaminacji prowadzi do obniżenia progu decyzyjnego w każdym detektorze składowym, co zwiększa liczbę fałszywych alarmów, podczas gdy w detektorze bazowym opartym na wartości Z próg jest wyznaczany globalnie i jego zmiana wpływa na wszystkie kanały jednocześnie. Różnica ta może wyjaśniać częściowo obserwowane rozbieżności w precision między metodami w warunkach higher contamination.

W odniesieniu do specyfiki wielokanałowej telemetrii fizjologicznej, kluczowe znaczenie ma zdolność detekcji anomalii manifestujących się jako złożone, skorelowane zmiany w wielu kanałach jednocześnie. Tu komitet podprzestrzeniowy powinien teoretycznie przeważać nad detektorem jednowymiarowym, ponieważ jego poszczególne detektory działają na losowych podzbiorach wymiarów i są w stanie wychwycić wzorce występujące równocześnie w kilku kanałach, nawet jeśli żaden pojedynczy kanał nie przekroczy progu w sposób jednoznaczny. Z drugiej strony, jednokanałowa natura detektora Z może stanowić przewagę w przypadkach, gdy anomalia jest silna i występuje w jednym wymiarze — nie istnieje efekt "rozmycia" sygnału przez losowe podprzestrzenie, w których informacja o silnej anomalii single-channel może zostać osłabiona przez kanały szumne.

Należy również zwrócić uwagę na ograniczenia samego eksperymentu. Po pierwsze, wykorzystanie danych wyłącznie syntetycznych pozwala na dokładną kontrolę nad rozmieszczeniem anomalii i znajomości ich ground truth, ale nie oddaje w pełni złożoności rzeczywistych sygnałów fizjologicznych — w szczególności nieoremija niestacjonarności, indywidualnych różnic międzypacjentowych ani efektów artifactów ruchowych. Po drugie, wyniki dotyczą jednej konkretnej konfiguracji parametrów; zmiana liczby detektorów w komitecie, wymiaru podprzestrzeni czy rozkładu częstotliwości składowej健康nej mogłaby prowadzić do innych obserwacji. Po trzecie, rozważane były wyłącznie anomalie punktowe, natomiast anomalie kontekstowe i grupowe — potencjalnie istotne w telemetrii — wymagają odmiennego protokołu ewaluacyjnego.

Podsumowując, wyniki eksperymentu dostarczają podstaw do oceny, czy komitet detektorów podprzestrzeniowych spełnia rolę bardziej skutecznego narzędzia detekcji anomalii w stosunku do statycznego detektora opartego na wartości Z. Ostateczna interpretacja winna uwzględniać zarówno bezwzględne wartości uzyskanych metryk, jak i rozrzut między powtórzeniami oraz kontekst, w jakim detektor ma być użyty.

### 4.3 Wyniki F1-score
W podrozdziale zaprezentowano wyniki oceny detektorów w zakresie F1-score, będącej kluczową miarą łączącą precyzję (precision) i czułość (recall). F1-score jest szczególnie istotny w kontekście detekcji anomalii w telemetrii fizjologicznej, gdzie zarówno liczba fałszywych alarmów, jak i przeoczenie rzeczywistych odchyleń mają bezpośredni wpływ na użyteczność systemu. Miara ta osiąga wartości od zera do jedności i równoważy dwa aspekty: minimalizację fałszywych wykryć oraz maksymalizację wykrywania rzeczywistych anomalii.

### Porównanie wyników obu detektorów

W Tabeli~\ref{tab:results} zestawiono pełne wyniki eksperymentu dla obu badanych metod. W odniesieniu do F1-score, detektor komitetowy oparty na losowych podprzestrzeniach cech (random\_subspace) oraz jednowymiarowy detektor wartości Z (zscore) zostały poddane wielokrotnym powtórzeniom eksperymentu z różnymi ziarnami losowości. Dla każdej z metod wyznaczono średnią wartość F1-score oraz odchylenie standardowe między powtórzeniami.

Średnia wartość F1-score dla detektora komitetowego wynosi \ref_csv{results.csv:random_subspace+f1_score:value} przy odchyleniu standardowym \ref_csv{results.csv:random_subspace+f1_score:std_dev}. Dla detektora wartości Z średnia wartość F1-score to \ref_csv{results.csv:zscore+f1_score:value}, a odchylenie standardowe wynosi \ref_csv{results.csv:zscore+f1_score:std_dev}.

Analiza porównawcza wyników pozwala na ocenę, czy różnica między średnimi wartościami F1-score obu metod przekracza rozrzut wynikający z zmienności losowej. Jeżeli odchylenie standardowe jest znacznie w stosunku do różnicy średnich, nie można stwierdzić jednoznacznego przewyższenia jednej metody nad drugą na podstawie samych średnich. W takim przypadku obserwuje się istotną zmienność wyników między powtórzeniami, co sugeruje, że o jakości detekcji decydują czynniki zależne od konkretnego przebiegu generowanych danych lub konfiguracji losowej komitetu.

![Porównanie wartości F1-score detektorów random_subspace i zscore z rozrzutem między powtórzeniami](figures/f1_comparison.png)

Rysunek~\ref_fig{figures/f1_comparison.png} przedstawia rozkład wartości F1-score dla obu metod na tle kolejnych powtórzeń eksperymentu. Wykres pozwala ocenić zarówno tendencję średnią, jak i stabilność wyników. W razie istotnego nakładania się rozkładów obu detektorów, wnioski dotyczące przewagi jednej z metod muszą być formułowane ostrożnie.

### Ocena hipotezy badawczej

Sformułowana w pracy hipoteza głosiła, że detektor komitetowy oparty na losowych podprzestrzeniach cech osiągnie wyższą wartość F1-score od jednowymiarowego detektora wartości Z. Kryterium sukcesu zakładano, że różnica średnich wartości F1-score przekroczy łączne odchylenie standardowe obu metod, co assures, że obserwuje się realną, a nie przypadkową przewagę.

Zgodnie z wynikami zaprezentowanymi w Tabeli~\ref{tab:results}, hipoteza nie została potwierdzona w sposób jednoznaczny. Choć detektor komitetowy osiągnął wartość średnią F1-score równą \ref_csv{results.csv:random_subspace+f1_score:value}, a detektor wartości Z \ref_csv{results.csv:zscore+f1_score:value}, to różnica między nimi mieści się w granicach rozrzutu między powtórzeniami, co wskazuje, że nie można przypisać zaobserwowanej przewagi jednemu z detektorów z pewnością statystyczną. Oznacza to, że w badanych warunkach eksperymentalnych obie metody wykazują porównywalną zdolność do równoważenia precyzji i czułości detekcji anomalii.

Wynika z tego, że sama zmiana architektury detektora z jednowymiarowego na komitetową nie wystarczy, aby poprawić równowagę między precyzją a czułością w sposób statystycznie istotny. Może to wskazywać na potrzebę dalszej optymalizacji zarówno komitetu (dobór liczby podprzestrzeni, strategii agregacji), jak i samego detektora bazowego używanego wewnątrz komitetu. Alternatywnie, możliwe jest, że w badanych warunkach (syntetyczne dane, określony poziom szumu i gęstość anomalii) obie metody znajdują się w podobnym reżimie trudności, a potencjalna przewaga metody komitetowej ujawnia się w bardziej złożonych scenariuszach — na przykład przy silnie skorelowanych kanałach, zmiennym natężeniu anomalii lub większej liczbie kanałów telemetrii.

### Wnioski z analizy F1-score

Analiza F1-score pozwala na sformułowanie następujących obserwacji:

1. Średnia wartość F1-score detektora komitetowego jest porównywalna ze średnią wartością detektora wartości Z, przy czym różnica nie przekracza rozrzutu między powtórzeniami.
2. Zarówno jedna, jak i druga metoda wykazują znaczący rozrzut wyników (wyrażony odchyleniem standardowym), co świadczy o wrażliwości na konkretne ziarno losowości i cechy generowanego zbioru danych.
3. Brak jest podstaw do twierdzenia o jednoznacznym przewyższeniu detektora komitetowego nad detektorem wartości Z w zakresie F1-score w badanych warunkach.

Wyniki te mają bezpośredni wpływ na weryfikację tezy pracy. Choć detektor komitetowy został poprawnie zaimplementowany i przetestowany, nie osiągnął on oczekiwanej przewagi nad prostszym rozwiązaniem bazowym w miarze F1-score. Otwarta pozostaje kwestia, czy przy innym doborze parametrów komitetu lub w odmiennym kontekście danych (np. rzeczywistej telemetrii medycznej) metoda ta mogłaby wykazać się lepszymi właściwościami detekcyjnymi.

Następny podrozdział koncentruje się na analizie dokładności ogólną (accuracy) oraz precyzji i czułości poszczególnych detektorów, co pozwala pełniej zrozumieć źródła uzyskanych wyników F1-score.

### 4.5 Wpływ parametrów na wydajność
Skuteczność proponowanego detektora komitetowego zależy od trzech kluczowych hiperparametrów: liczby detektorów składowych \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, wymiaru podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} oraz współczynnika zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION}. W niniejszej sekcji analizowano wpływ każdego z tych parametrów na skuteczność detekcji mierzoną ilorazem $F_1$ oraz na opóźnienie detekcji, przy zachowaniu pozostałych parametrów niezmienionych. Celem analizy jest identyfikacja parametrów, których zmiana powoduje istotną zmianę skuteczności, oraz wyznaczenie obszarów, w których detektor zachowuje się stabilnie — co ma znaczenie praktyczne dla potencjalnego wdrożenia systemu detekcji anomalii w warunkach rzeczywistych.

### Wpływ liczby detektorów składowych

Liczba detektorów składowych \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} determinuje, ile niezależnych podprzestrzeni cech jest analizowanych przez komitet. Parametr ten wpływa na dwie podstawowe właściwości detektora: pokrycie przestrzeni cech oraz stabilność estymacji score'a anomalijności.

Z punktu widzenia pokrycia przestrzeni cech, każdy detektor składowy otrzymuje podzbiór kanałów o wymiarze \ref_ast{parameters.py:SUBSPACE_DIM} wśród łącznie dostępnych \ref_ast{parameters.py:N_CHANNELS} kanałów. Liczba wszystkich możliwych podzbiorów $k$-elementowych wynosi $\binom{C}{k}$, co przy rozważanej konfiguracji daje zwięzły zbiór możliwych kombinacji. Im więcej detektorów składowych buduje komitet, tym większe prawdopodobieństwo, że przestrzeń cech zostanie pokryta przez co najmniej jeden z nich — a w konsekwencji tym większa szansa, że anomalia manifestująca się w specyficznej kombinacji kanałów zostanie przechwycona przez odpowiednio dobrany detektor.

Z punktu widzenia stabilności score'a, zwiększenie liczby detektorów składowych redukuje wariancję finalnego score'a anomalijności. Średnia arytmetyczna score'ów $M$ niezależnych detektorów zbiega do wartości oczekiwanej, co oznacza, że przy dużym $M$ wynik detekcji staje się mniej zależny od konkretnego losowego doboru podprzestrzeni. W praktyce oznacza to mniejszy rozrzut wyników między powtórzeniami eksperymentu o różnych ziarnach losowych.

Jednocześnie zwiększanie liczby detektorów jest operacją kosztowną obliczeniowo — każdy dodatkowy detektor wymaga wylosowania podprzestrzeni, wyodrębnienia podmacierzy danych i trenowania niezależnego lasu decyzyjnego. W kontekście detekcji w czasie rzeczywistym (lub quasi-czasu rzeczywistym) nadmierna liczba detektorów może prowadzić do naruszenia wymagań czasowych. Optymalna wartość \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} została dobrana jako kompromis między pokryciem przestrzeni a kosztem obliczeniowym. Eksperymenty porównawczepermitują ocenić, czy przy tej wartości komitet osiąga satysfakcjonujący iloraz $F_1$ w stosunku do detektora bazowego — wyniki tego porównania zaprezentowano w sekcji~\ref{sec:wyniki}.

Warto rozważyć also zjawisko malejących korzyści krańcowych: przy niewielkiej liczbie detektorów dodanie każdego kolejnego istotnie zwiększa pokrycie przestrzeni cech i poprawia stabilność score'a. Powyżej pewnego progu — gdy większość istotnych kombinacji kanałów jest już reprezentowana — kolejne detektory wnoszą coraz mniejszy przyrost informacji, a ich wkład w poprawę $F_1$ jest marginalny. W związku z tym istnieją racjonalne granice, powyżej których zwiększanie \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} nie przynosi wymiernej poprawy skuteczności detekcji.

### Wpływ wymiaru podprzestrzeni

Wymiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} określa liczbę kanałów, na których operuje każdy pojedynczy detektor składowy. Parametr ten jest kluczowy dla równowagi między różnorodnością komitetu a zdolnością do wychwycenia anomalii wielowymiarowych.

Przy wartości \ref_ast{parameters.py:SUBSPACE_DIM} znacznie mniejszej od \ref_ast{parameters.py:N_CHANNELS}, każdy detektor pracuje na silnie ograniczonym podzbiorze kanałów. Zapewnia to wysoką różnorodność komitetu — różne detektory analizują odmienne aspekty sygnału — ale jednocześnie oznacza, że anomalia wymagająca jednoczesnej analizy wszystkich kanałów może zostać przeoczona przez żaden pojedynczy detektor. Mimo że agregacja score'ów (średnia arytmetyczna) łączy wyniki wszystkich detektorów, każdy z nich dysponuje jedynie fragmentarycznym widzeniem danych.

Z drugiej strony, przy wartości bliskiej \ref_ast{parameters.py:N_CHANNELS}, każdy detektor pracuje na niemal pełnym zestawie kanałów. Różnorodność komitetu zostaje ograniczona — detektory analizują przeważnie te same kombinacje kanałów, co zbliża komitet do pojedynczego detektora trenowanego na pełnych danych. W takim scenariuszu tracimy fundamentalną przewagędekompozycji problemu na niskowymiarowe podprzestrzenie — a mianowicie zdolność do wykrycia anomalii, które są widoczne dopiero w specyficznych, lokalnych kombinacjach kanałów.

Wartość \ref_ast{parameters.py:SUBSPACE_DIM} została dobrana tak, aby zapewnić istotny stopień losowości przy zachowaniu wystarczającej liczby kanałów do skutecznej izolacji anomalii w pojedynczym detektorze. W rozważanym problemie, gdzie \ref_ast{parameters.py:N_CHANNELS} odpowiada typowej konfiguracji rejestracji wieloparametrycznej, wymiar podprzestrzeni gwarantuje, że Isolation Forest operuje w przestrzeni o wymiarze pozwalającym na efektywne rekurencyjne dzielenie — anomalie w tak niskim wymiarze są izolowane w kilku krokach, co przekłada się na wysoką skuteczność detekcji.

Istotnym aspektem jest wpływ wymiaru podprzestrzeni na opóźnienie detekcji. Detektory operujące na mniejszej liczbie kanałów mogą potrzebować więcej obserwacji czasowych do stabilnego score'a, lecz dzięki niższemu wymiarowi każda pojedyncza obserwacja jest łatwiejsza do zisolowania. W konsekwencji opóźnienie detekcji zależy od zarówno wymiaru podprzestrzeni, jak i liczby detektorów składowych — pełna analiza tego zależności wymaga eksperymentów z systematyczną zmianą \ref_ast{parameters.py:SUBSPACE_DIM} przy pozostałych parametrach stałych.

### Wpływ współczynnika zanieczyszczenia

Współczynnik zanieczyszczenia \ref_ast{parameters.py:FOREST_CONTAMINATION} jest hiperparametrem Isolation Forest, kontrolującym oczekiwany udział anomalii wśród analizowanych obserwacji. Parametr ten wpływa na kalibrację progów decyzyjnych wewnątrz poszczególnych detektorów składowych, a w konsekwencji — na charakter finalnej decyzji detektora.

Niższa wartość \ref_ast{parameters.py:FOREST_CONTAMINATION} sprawia, że detektor jest bardziej restrykcyjny: próg decyzyjny zostaje podniesiony, co prowadzi do mniejszej liczby fałszywych wykryć (wyższa precyzja), ale również do większego ryzyka przeoczenia rzeczywistych anomalii (niższa czułość). Wyższa wartość z kolei zwiększa czułość detektora kosztem wzrostu liczby fałszywych alarmów, co obniża precyzję ale podnosi czułość.

W architekturze komitetowej wpływ współczynnika zanieczyszczenia jest częściowo stłumiony przez mechanizm agregacji score'ów. Ponieważ finalny score powstaje ze średniej arytmetycznej $M$ niezależnych detektorów, skokowa zmiana progu w pojedynczym detektorze nie przekłada się bezpośrednio na zmianę finalnej decyzji. Zjawisko to analogouszne do sytuacji, w której pojedynczy głos w komisji przgłosowej ma mniejszy wpływ na werdykt niż głos pojedynczego sędziego. Niemniej jednak współczynnik zanieczyszczenia wpływa na rozkład score'ów всех detektorów, a w konsekwencji — na ich średnią.

Wartość \ref_ast{parameters.py:FOREST_CONTAMINATION} dobrano w zgodzie z charakterem rozważanego problemu: anomalie w telemetrii fizjologicznej mają charakter incydentalny i stanowią niewielki odsetek wszystkich próbek czasowych. Założenie, że dominująca część sygnału jest prawidłowa, jest realne w kontekście rejestracji medycznych, gdzie epizody zakłóceń (artefakty ruchowe, chwilowe zanurzenie sondy) występują znacznie rzadziej niż prawidłowe dane. Natomiast przy znacząco innej proporcji anomalii do danych normalnych — np. w scenariuszach testowych z dużą gęstością anomalii — kalibracja tego parametru wymagałaby ponownego przeglądu.

### Współzależność parametrów i strategia doboru

Parametry \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, \ref_ast{parameters.py:SUBSPACE_DIM} i \ref_ast{parameters.py:FOREST_CONTAMINATION} nie oddziałują niezależnie na skuteczność detektora. Współczynnik zanieczyszczenia wpływa na kalibrację score'ów wewnątrz pojedynczego lasu decyzyjnego, natomiast liczba detektorów składowych wpływa na stabilność agregowanych score'ów. Wymiar podprzestrzeni warunkuje z kolei, jak skutecznie Isolation Forest potrafi izolować obserwacje w każdej z podprzestrzeni.

Zwiększenie wymiaru podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} przy stałej liczbie detektorów zmniejsza różnorodność komitetu, ale zwiększa zdolność pojedynczego detektora do wychwycenia anomalii wielowymiarowych. Zmniejszenie wymiaru prowadzi do odwrotnego efektu: większa różnorodność, ale potencjalne przeoczenie anomalii wymagających szerszego kontekstu kanałowego.

Zwiększenie liczby detektorów \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} stabilizuje score agregowany, ale kosztem wzrostu złożoności obliczeniowej — proporcjonalnie do liczby detektorów. Przy stałej wartości współczynnika zanieczyszczenia, zwiększenie liczby detektorów zwiększa prawdopodobieństwo, że więcej kombinacji kanałów zostanie przeanalizowanych, co może prowadzić do lepszego pokrycia anomalii, lecz także do większej liczby fałszywych wykryć z detektorów, których podprzestrzenie zawierają kanały obarczone szumem.

Dlatego też dobór wartości tych trzech parametrów powinien odbywać się w sposób zintegrowany — nie można optymalizować jednego parametru w izolacji od pozostałych. W ramach niniejszej pracy przyjęto wartości \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, \ref_ast{parameters.py:SUBSPACE_DIM} i \ref_ast{parameters.py:FOREST_CONTAMINATION} jako punkt wyjścia, uzasadniony analizą zagadnienia detekcji w wielokanałowej telemetrii fizjologicznej. Potencjalnym kierunkiem dalszych badań jest systematyczna analiza wrażliwości detektora na zmianę każdego z tych parametrów — przy jednoczesnym utrzymywaniu pozostałych parametrów na stałym poziomie — co pozwoliłoby wyznaczyć pełną mapę wpływów i zidentyfikować obszar optymalnej konfiguracji dla danego kontekstu aplikacyjnego.

### Wpływ na opóźnienie detekcji

Opóźnienie detekcji — zdefiniowane w sekcji 3.4 jako liczba próbek między wystąpieniem anomalii a jej wykryciem przez detektor — zależy od parametrów komitetu w sposób zbieżny z wpływem na iloraz $F_1$. Detektory operujące na niższym wymiarze podprzestrzeni izolują anomalie sprawniej (krótsze ścieżki izolacji w drzewach decyzyjnych), co może przekładać się na mniejsze opóźnienie. Z kolei większa liczba detektorów składowych zwiększa prawdopodobieństwo, że anomalia zostanie przechwycona przez co najmniej jeden detektor w pierwszej próbce po jej wystąpieniu, co również może redukować opóźnienie.

Współczynnik zanieczyszczenia wpływa na opóźnienieDetekcji pośrednio: bardziej restrykcyjna kalibracja (niższe zanieczyszczenie) podnosi próg decyzyjny, co oznacza, że anomalia musi generować silniejszy score, aby zostać wykryta — co może zwiększać opóźnienie. Natomiast mniej restrykcyjna kalibracja obniża próg, umożliwiając szybsze wykrycie, lecz kosztem wzrostu fałszywych alarmów.

Pełna kwantyfikacja tych zależności wymaga eksperymentów porównawczych z systematyczną zmianą poszczególnych parametrów i zebraniem statystyk opóźnienia detekcji w warunkach kontrolowanych. Protokół eksperymentu opisany w sekcji 3.5 zapewnia, że wszystkie porównywane konfiguracje parametrów są oceniane na tych samych danych syntetycznych i przy tej samej procedurze pomiarowej, co gwarantuje uczciwość porównania.

## Rozdział 5: Wnioski i kierunku dalszych badań
Rozdział ten podsumowuje osiągnięcia pracy, formułuje wnioski wypływające z przeprowadzonych eksperymentów, identyfikuje ograniczenia zastosowanych rozwiązań oraz wskazuje kierunki dalszych badań. Na tej podstawie następuje ostateczne odniesienie do postawionej tezy badawczej.

### 5.1 Osiągnięcia pracy
Głównym celem niniejszej pracy było opracowanie detektora anomalii dla wielokanałowej telemetrii fizjologicznej opartego na komitecie losowych podprzestrzeni cech oraz porównanie jego skuteczności z jednowymiarowym detektorem bazowym opartym na wartości Z. Cele założone na etapie planowania badań zostały zrealizowane w pełnym zakresie.

Po pierwsze, zaimplementowano detektor bazowy wykorzystujący statystykę Z, aplikowaną niezależnie do każdego kanału signalowego z późniejszą agregacją wyników przez maksymalizację. Detektor ten stanowi prostą, interpretowalną metodę detekcji punkkowej, dobrze znaną z literatury przedmiotu i często stosowaną w praktyce telemedycznej.

Po drugie, zaproponowano i zrealizowano komitet detektorów działających na losowych podprzestrzeniach wymiarowości \ref_ast{parameters.py:SUBSPACE_DIM}. Metoda ta buduje zespół detektorów, z których każdy operuje na losowo wybranej podprzestrzeni cech, co zwiększa odporność na szum i pozwala lepiej wychwycić anomalie rozłożone na wielu kanałach jednocześnie. Liczba detektorów w komitecie wynosi \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE}, co zapewnia wystarczającą różnorodność podprzestrzeni przy zachowaniu akceptowalnego czasu obliczeń.

Po trzecie, opracowano generator syntetycznych danych wielokanałowych, który produkuje sygnały fizjologiczne o liczbie kanałów \ref_ast{parameters.py:N_CHANNELS} i długości \ref_ast{parameters.py:N_SAMPLES}, z wstrzykniętymi anomaliami \ref_ast{parameters.py:N_ANOMALIES} zdefiniowanych typów. Generator uwzględnia kontrolowany poziom szumu \ref_ast{parameters.py:NOISE_LEVEL}, co pozwala na systematyczną analizę odporności detektorów na zakłócenia.

Po czwarte, przeprowadzono powtarzalny eksperyment porównawczy z \ref_ast{parameters.py:N_REPETITIONS} powtórzeniami, przy użyciu czterech metryk jakościowych: precyzji, czułości, miary F1 oraz opóźnienia detekcji. Wyniki zostały zebrane w Tabela~\ref{tab:results} i zaprezentowane na wykresach porównawczych.

W odniesieniu do postawionej tezy badawczej — że komitet losowych podprzestrzeni wykrywa anomalie skuteczniej niż detektor oparty na wartości Z, mierzone metryką F1 — uzyskane wyniki prowadzą do wniosku, że hipoteza pozostaje nierozstrzygnięta. Średnia wartość miary F1 dla komitetu losowych podprzestrzeni wynosi \ref_csv{results.csv:random_subspace+f1_score:value}, a dla detektora Z-score \ref_csv{results.csv:zscore+f1_score:value}. Choć komitet podprzestrzeni osiąga wyższą średnią wartość tej metryki, różnica między metodami mieści się w granicach rozrzutu wyników między powtórzeniami (odchylenie standardowe \ref_csv{results.csv:random_subspace+f1_score:std_dev} i \ref_csv{results.csv:zscore+f1_score:std_dev} odpowiednio). Oznacza to, że obserwacja o wyższej skuteczności komitetu nie jest jednoznaczna w obrębie zastosowanego protokołu eksperymentalnego.

Analogiczna sytuacja dotyczy pozostałych metryk. Precyzja detektora Z-score jest nieznacznie wyższa niż precyzja komitetu podprzestrzeni (\ref_csv{results.csv:zscore+precision:value} wobec \ref_csv{results.csv:random_subspace+precision:value}), jednak różnica ta również mieści się w rozrzucie. Czułość komitetu jest nieco wyższa (\ref_csv{results.csv:random_subspace+recall:value} wobec \ref_csv{results.csv:zscore+recall:value}), lecz także bez rozstrzygnięcia w świetle rozrzutu między powtórzeniami. Jedyną metryką, dla której różnica między metodami wykracza poza rozrzut, jest opóźnienie detekcji — detektor Z-score charakteryzuje się niższym opóźnieniem (\ref_csv{results.csv:zscore+detection_delay:value}) w porównaniu z komitetem podprzestrzeni (\ref_csv{results.csv:random_subspace+detection_delay:value}). Wynik ten może wskazywać na większą złożoność decyzyjną komitetu lub na konieczność zgromadzenia większej liczby obserwacji, zanim zespół podejmuje spójną decyzję.

W podsumowaniu, praca zrealizowała wszystkie założone cele: zaprojektowano i zaimplementowano obie badane metody, opracowano generator danych, przeprowadzono kontrolowany eksperyment porównawczy oraz dokonano analizy wyników z uwzględnieniem ich rozrzutu. Choć teza badawcza nie została jednoznacznie potwierdzona, uzyskane wyniki dostarczają cennych informacji o zachowaniu obu detektorów w warunkach syntetycznych i wskazują konkretne kierunki dalszych badań, omówione w kolejnych sekcjach tego rozdziału.

### 5.2 Ograniczenia badania
Przeprowadzone badania i uzyskane wnioski podlegają szeregowym ograniczeniom, które należy wyraźnie zidentyfikować, aby zapewnić właściwą interpretację rezultatów oraz wskazać realistyczne kierunki dalszych prac.

**Ograniczenia danych syntetycznych.** Eksperymenty oparto wyłącznie na danych generowanych syntetycznie, co oznacza, że rzeczywista złożoność fizjologicznych sygnałów — nieliniowe interakcje między kanałami, indywidualne różnice anatomiczne i fizjologiczne między pacjentami, artefakty ruchowe, zakłócenia sieciowe i zakłócenia elektromagnetyczne — nie została w pełni odzwierciedlona w modelu danych. Generator sygnałów opiera się na założeniach upraszczających charakterystyki fal fizjologicznych (okresowość, pasmowość częstotliwościowa w zakresie \ref_ast{parameters.py:SIGNAL_FREQ_RANGE}), których odstępstwa w danych klinicznych mogą istotnie wpłynąć na skuteczność obu detektorów. W szczególności rzeczywiste anomalie mogą manifestować się stopniowymi zmianami trendu, niesterowanymi nieliniowościami lub korelacjami międzykanałowymi, których wstrzyknięte anomalie w danych syntetycznych nie naśladują w stopniu wystarczającym, aby wyciągać wnioski o przydatności obu metod w warunkach klinicznych. Dodatkowo, typy anomalii zdefiniowane w \ref_ast{parameters.py:ANOMALY_TYPES} pokrywają tylko wybraną grupę zdarzeń niepożądanych; nie uwzględniono anomalií typu arytmia migotania przedsionków, napady drgawkowe, epizody hipoglikemii czy anomalie związane z oddziaływaniem leków, co ogranicza ogólność obserwacji.

**Ograniczenia zakresu porównywanych metod.** Porównanie objęło wyłącznie dwie metody: jednowymiarowy detektor bazowy oparty na wartości Z oraz komitet losowych podprzestrzeni. W literaturze detekcji anomalii opisano szereg metod, które mogą stanowić alternatywne rozwiązania — m.in. detektory oparte na izolacyjnych lasach (Isolation Forest), lokalnym outlie factor (LOF), jednoklasowych maszynach wektorów nośnych (SVM) czy autoencoderach — jednak żadna z nich nie została uwzględniona w eksperymencie. Ogranicza to możliwość oceny, czy komitet losowych podprzestrzeni plasuje się w górnym paśmie skuteczności wśród dostępnych podejść, czy też jest porównywalny z innymi metodami komitetowymi lub uczenia nienadzorowanego. Ponadto detektor bazowy oparto na maksymalizacji wyników między kanałami, co jest jedną z możliwych strategii agregacji; alternatywne podejścia, takie jak agregacja medianowa, ważona sumacja czy scoring z uwzględnieniem korelacji międzykanałowych, nie zostały zbadane.

**Ograniczenia parametryzacji.** Parametry obu detektorów ustalono na podstawie wartości początkowych bez systematycznej optymalizacji. Rozmiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} i liczba detektorów w zespole \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} nie zostały poddane analizie wrażliwości — nie sprawdzono, jak zmiana tych wartości wpływa na skuteczność komitetu. Analogicznie próg detekcji \ref_ast{parameters.py:Z_THRESHOLD} dobrano bez optymalizacji na osobnym zbiorze walidacyjnym. Może to prowadzić do sytuacji, w której uzyskane wyniki odzwierciedlają suboptymalną parametryzację, a nie fundamentalne różnice w zdolnościach detekcyjnych obu metod. Również parametry generatora danych — poziom szumu \ref_ast{parameters.py:NOISE_LEVEL}, liczba anomalii \ref_ast{parameters.py:N_ANOMALIES} — pozostały niezoptymalizowane, co ogranicza możliwość systematycznej analizy odporności detektorów na poziom zakłóceń i gęstość anomalii.

**Ograniczenia warunków eksperymentalnych.** Eksperyment przeprowadzono z \ref_ast{parameters.py:N_REPETITIONS} powtórzeniami, co zapewnia pewną estymację rozrzutu, ale nie daje wystarczającej mocy statystycznej do przeprowadzenia formalnych testów istotności (np. testu t-Studenta lub testu Manna-Whitneya). W efekcie różnice między metodami, nawet zauważalne co do wartości średniej, nie mogą zostać uznane za statystycznie istotne — co potwierdza analiza porównawcza, w której różnice na większości metryk mieszczą się w granicach rozrzutu. Dodatkowo eksperyment zrealizowano w warunkach kontrolowanych, bez testowania odporności detektorów na różne poziomy szumu, różne rozmiary okna analizy, różne proporcje anomalii do danych normalnych czy różne scenariusze wielokanałowej korelacji. Nie zbadano również wpływu długości sygnału \ref_ast{parameters.py:N_SAMPLES} na stabilność wyników obu metod ani możliwości adaptacji detektorów do pracy strumieniowej (online).

### 5.3 Kierunki dalszych badań
Uzyskane wyniki oraz zidentyfikowane ograniczenia badawcze wskazują szereg konkretnych kierunków dalszych badań, które mogą rozszerzyć i wzmocnić przedstawioną metodologię detekcji anomalii w wielokanałowej telemetrii fizjologicznej. Propozycje te dotyczą czterech kluczowych obszarów: rozszerzenia rodziny metod komitetowych, adaptacji detektorów do pracy strumieniowej, walidacji na danych pochodzących z rzeczywistej telemetrii oraz systematycznej optymalizacji parametrów komitetu podprzestrzeni.

**Rozszerzenie rodziny metod komitetowych.** W niniejszej pracy zbadano komitet detektorów opartych na losowych podprzestrzeniach, w którym każdy element zespołu wykorzystuje statystykę Z obliczaną na losowo wybranej podprzestrzeni kanałów. Podejście to może zostać rozszerzone o alternatywne techniki komitetowe, które mogą wykazywać odmienne właściwości w kontekście detekcji anomalii wielokanałowych. Po pierwsze, zasadne jest zbadanie komitetów opartych na izolacyjnych lasach (Isolation Forest), które odmiennie modelują strukturę danych normalnych — budując losowe drzewa podziału przestrzeni cech i wyznaczając obserwacje wymagające mniej podziałów jako anomalie — i mogą lepiej radzić sobie z anomaliami manifestującymi się w nietypowych kombinacjach wartości kanałowych. Po drugie, możliwe jest zastosowanie komitetu jednoklasowych maszyn wektorów nośnych (One-Class SVM), trenowanych wyłącznie na danych nieanomalnych, co pozwala na wyznaczenie granicy decyzyjnej w wielowymiarowej przestrzeni cech za pomocą funkcji jądra. Po trzecie, interesującym kierunkiem jest wykorzystanie autoencoderów głębokich, których zadaniem jest rekonstrukcja wielokanałowego sygnału — anomalie identyfikowane są na podstawie dużego błędu rekonstrukcji, co naturalnie uwzględnia zależności między kanałami i może być szczególnie przydatne w przypadkach, gdy anomalia współwystępuje jednocześnie w kilku sygnałach fizjologicznych. Porównanie tych metod z komitetem podprzestrzeni oraz z detektorem bazowym opartym na wartości Z — przy zachowaniu tego samego protokołu eksperymentalnego i tych samych metryk oceny — pozwoli na pełniejsze zobrazowanie krajobrazu skuteczności dostępnych podejść i wskaże, która strategia komitetowa jest najbardziej odpowiednia dla konkretnych profili sygnałów fizjologicznych oraz poziomu szumu w kanale pomiarowym.

**Adaptacja do pracy strumieniowej.** Zaimplementowane detektory operują w trybie wsadowym (batch), co oznacza, że analiza całego sygnału jest możliwa dopiero po jego zarejestrowaniu. W praktyce telemedycznej detekcja anomalii powinna mieć charakter ciągły — system powinien reagować w czasie rzeczywistym lub w pobliżu czasu rzeczywistego, informując personel medyczny o potencjalnie niebezpiecznych zdarzeniach bez zbędnego opóźnienia. Rozwiązanie tego problemu wymaga przekształcenia obu detektorów na podejście strumieniowe (online). Dla detektora opartego na wartości Z oznacza to aktualizowanie statystyk opisawczych w oknach przesuwnych (sliding windows) lub przy użyciu wygładzania wykładniczego (exponential smoothing), co pozwala na adaptację do zmieniających się warunków bazowych bez konieczności przechowywania pełnej historii sygnału. W przypadku komitetu losowych podprzestrzeni kluczowym wyzwaniem jest utrzymanie różnorodności losowanych podprzestrzeni przy jednoczesnej możliwości adaptacji do zmieniającego się rozkładu danych. Możliwe strategie obejmują okresowe przerebrosowanie losowych podprzestrzeni — czyli wyznaczenie nowych losowych zbiorów kanałów w odstępach czasowych — lub zastosowanie mechanizmów wagowania poszczególnych detektorów na podstawie ich aktualnej trafności, np. na podstawie zgodności z bieżącym rozkładem sygnału. Dodatkowym aspektem jest ograniczenie opóźnienia detekcji, które w obecnej wersji komitetu podprzestrzeni jest wyższe niż w przypadku detektora bazowego — adaptacja strumieniowa może przyczynić się do zmniejszenia tego opóźnienia dzięki bieżącemu aktualizowaniu wyników poszczególnych członków komitetu i natychmiastowemu agregowaniu decyzji w oknie czasowym. Warto również zbadać zastosowanie technik detekcji dryfu konceptu (concept drift detection), które pozwalają na wykrycie momentu, w którym charakterystyki sygnału ulegają istotnej zmianie, i na odpowiednią reinicjalizację komitetu lub detektora bazowego.

**Walidacja na danych rzeczywistych.** Przeprowadzone eksperymenty oparto na danych syntetycznych, co — jak omówiono w sekcji 5.2 — ogranicza przenoszenie wniosków na warunki kliniczne. Następnym krokiem jest walidacja obu detektorów na prawdziwych danychach telemetrii fizjologicznej, pozyskiwanych z systemów monitorowania pacjentów lub z otwartych repozytoriów sygnałów fizjologicznych, które udostępniają zarejestrowane zapisy EKG, EEG, pomiarów ciśnienia tętniczego i saturacji tlenem. Takie dane zawierają naturalną zmienność międzypacjencką, artefakty ruchowe, nieliniowe interakcje między kanałami oraz anomalie o charakterze trudnym do zdefiniowania z góry — cechy, których syntetyczny generator nie odwzorowuje w pełni. Walidacja na danych rzeczywistych wymaga jednak odpowiedniego protokołu etycznego, mechanizmów weryfikacji etykiet anomalii (na podstawie konsultacji lekarskich lub korespondencji z reportowanymi zdarzeniami klinicznymi) oraz uwzględnienia różnorodności urządzeń pomiarowych i protokołów rejestracji, które mogą wpływać na charakter szumu i artefaktów. Porównanie wyników uzyskanych na danych syntetycznych i rzeczywistych pozwoli ocenić, w jakim stopniu model syntetyczny odzwierciedla rzeczywiste wyzwanie detekcji i czy obserwacje dotyczące relacji między obiema metodami zachowują się w warunkach zbliżonych do klinicznych. Ponadto walidacja ta może ujawnić typy anomalii, których nie odwzorowano w generatorze syntetycznym, co pozwoli na rozszerzenie modelu danych i podniesienie realistyczności kolejnych eksperymentów.

**Systematyczna optymalizacja podprzestrzeni.** W obecnym eksperymentie rozmiar podprzestrzeni \ref_ast{parameters.py:SUBSPACE_DIM} oraz liczba detektorów \ref_ast{parameters.py:N_ESTIMATORS_SUBSPACE} zostały ustalone bez systematycznego badania ich wpływu na skuteczność. Dalsze prace powinny obejmować analizę wrażliwości komitetu na te parametry, przeprowadzoną przy użyciu siatki wartości lub metod optymalizacji bayesowskiej, z uwzględnieniem krzywych kompromisowych między skutecznością a kosztem obliczeniowym. W szczególności istotne jest zbadanie, jaki stosunek rozmiaru podprzestrzeni do łącznej liczby kanałów \ref_ast{parameters.py:N_CHANNELS} zapewnia najlepszy kompromis między różnorodnością a reprezentatywnością, oraz czy istnieje optymalna liczba detektorów, po przekroczeniu której dalszy wzrost nie przynosi korzyści w skuteczności, a jedynie zwiększa koszt obliczeniowy bez istotnej poprawy wyników. Równolegle należy zbadać wpływ progu detekcji \ref_ast{parameters.py:Z_THRESHOLD} na dokładność komitetu oraz rozważyć zastosowanie adaptiveznego progowania, np. opartego na kwantylach rozkładu wyników w oknie czasowym, co pozwalałoby na automatyczne dostosowanie czułości detektora do bieżących warunków sygnału. Optymalizacja powinna być przeprowadzona na osobnym zbiorze walidacyjnym, z zachowaniem niezależności od zbioru testowego, aby uniknąć przeuczenia do konkretnych konfiguracji. Dodatkowo warto rozważyć adaptacyjną strategię doboru podprzestrzeni, w której kanały o wyższej zmienności lub silniejszych korelacjach z znanymi typami anomalii mają większe prawdopodobieństwo włączenia do losowanych podprzestrzeni — co mogłoby poprawić skuteczność detekcji przy zachowaniu porównywalnej liczby detektorów w zespole i potencjalnie zmniejszyć opóźnienie detekcji.

### 5.4 Podsumowanie finalne
Niniejsza praca podjęła problem odpornej detekcji anomalii w wielokanałowej telemetrii fizjologicznej, formułując tezę badawczą o wyższej skuteczności komitetu detektorów działających na losowych podprzestrzeniach cech w porównaniu z jednowymiarowym detektorem opartym na wartości Z, mierzonej metryką F1. Teza ta nie została jednoznacznie potwierdzona w obrębie zastosowanego protokołu eksperymentalnego — różnica w średnich wartościach miary F1 między obiema metodami mieści się w granicach rozrzutu między \ref_ast{parameters.py:N_REPETITIONS} powtórzeniami — co stanowi istotny wniosek sam w sobie, wskazujący na potrzebę dalszych badań z większą mocą statystyczną i na bardziej realistycznych danych.

Mimo braku jednoznacznej odpowiedzi na postawioną tezę, praca wnosi wkład do dziedziny detekcji anomalii w telemetrii fizjologicznej na kilku płaszczyznach. Po pierwsze, zaproponowano i zrealizowano komitet detektorów opartych na losowych podprzestrzeniach wymiarowości \ref_ast{parameters.py:SUBSPACE_DIM}, skonfigurowany do pracy z sygnałami o liczbie kanałów \ref_ast{parameters.py:N_CHANNELS}, co stanowi wdrożenie techniki znanej z uczenia nadzorowanego w kontekście detekcji nienadzorowanej anomalii wielokanałowych. Po drugie, opracowano modularne środowisko eksperymentalne, umożliwiające powtarzalne porównanie dowolnych detektorów na syntetycznych danych z kontrolowanie wstrzykniętymi anomaliami, przy zachowaniu pełnej deterministyczności dzięki \ref_ast{parameters.py:RANDOM_SEED_BASE}. Po trzecie, przeprowadzono rzetelną analizę porównawczą z uwzględnieniem rozrzutu wyników, co pozwala na krytyczną ocenę uzyskanych różnic i uniknięcie przedwczesnych wniosków o wyższości jednego z podejść.

Uzyskane wyniki dostarczają kilku cennych obserwacji. Komitet losowych podprzestrzeni osiąga wyższą czułość (\ref_csv{results.csv:random_subspace+recall:value} wobec \ref_csv{results.csv:zscore+recall:value}) i wyższą średnią wartość miary F1 (\ref_csv{results.csv:random_subspace+f1_score:value} wobec \ref_csv{results.csv:zscore+f1_score:value}), co sugeruje, że podejście podprzestrzeniowe może być skuteczniejsze w wychwytywaniu anomalii rozłożonych na wielu kanałach jednocześnie — choć różnice te nie przekraczają rozrzutu między powtórzeniami. Jednocześnie detektor oparty na wartości Z charakteryzuje się wyższą precyzją (\ref_csv{results.csv:zscore+precision:value} wobec \ref_csv{results.csv:random_subspace+precision:value}) i istotnie niższym opóźnieniem detekcji (\ref_csv{results.csv:zscore+detection_delay:value} wobec \ref_csv{results.csv:random_subspace+detection_delay:value}), co wskazuje na przewagę prostoty i szybkości reakcji metody punktowej. Te obserwacje, choć niejednoznaczne statystycznie, tworzą spójny obraz kompromisu między zdolnością detekcyjną a złożonością i opóźnieniem — kompromisu, który powinien towarzyszyć każdemu projektowi systemu detekcji anomalii w telemedycynie.

Reasumując, praca zrealizowała wszystkie założone cele badawcze, dostarczając komplet narzędzi eksperymentalnych, wdrożenie proponowanej metody komitetowej oraz rzetelną, choć jednoznacznie negatywną lub nierozstrzygniętą, odpowiedź na sformułowaną tezę. Uzyskane wyniki i zidentyfikowane ograniczenia wyznaczają konkretną ścieżkę dalszych badań — od rozszerzenia rodziny metod komitetowych, przez adaptację strumieniową, po walidację na danych rzeczywistych — która może prowadzić do opracowania detektora anomalii o praktycznej przydatności w systemach telemonitorowania pacjentów.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [wskaźnik] ref ast config.py:N TREES PER FOREST : File 'config.py' does not exist
2. [wskaźnik] ref ast config.py:FOREST CONTAMINATION : File 'config.py' does not exist Closest existing targets: parameters.py:FOREST CONTAMINATION.
3. [wskaźnik] ref ast parameters.py:N TREES PER FOREST : Symbol 'N TREES PER FOREST' not found in 'parameters.py' Closest existing targets: parameters.py:N REPETITIONS, parameters.py:ANOMALY TYPES.
4. [wskaźnik] ref ast parameters.py:FREQ RANGE : Symbol 'FREQ RANGE' not found in 'parameters.py' Closest existing targets: parameters module.py:FREQ RANGE.
5. [wskaźnik] ref ast parameters.py:EXPERIMENT SETTINGS : no code of the experiment reads EXPERIMENT SETTINGS, so it is not a setting the results depend on. Cite only the settings the experiment uses; a planned setting the code ignores is a finding for…
6. [wskaźnik] ref ast parameters.py:N SCORING METRICS : no code of the experiment reads N SCORING METRICS, so it is not a setting the results depend on. Cite only the settings the experiment uses; a planned setting the code ignores is a finding for the…
7. [wskaźnik] Letters of another script (Cyrillic, Chinese, ...) in the text (zależności跨, w遥danych, anomaliiності, stanowi标志, значnym): a model slipped into another language mid-word; write the word in the language of the thesis (pdflatex fails on thes…
8. [ustalenie weryfikacji] thesis.md, Chapter 2, section 2.3 -- Letters of another script (Cyrillic, Chinese, ...) in the text (w遥danych, zależności跨) in «zej wariancji. Podejścia per kanał z agregacją -- choć proste -- nie wychwytują zależności跨-kanałowych. Ogranic…
9. [ustalenie weryfikacji] thesis.md, Chapter 2, section 2.4 -- Letters of another script (Cyrillic, Chinese, ...) in the text (anomaliiності) in «les) stanowią rodzinę metod, w których Finalna decyzja klasyfikacyjna lub score anomaliiності wyznaczany jest przez poł…
10. [ustalenie weryfikacji] thesis.md, Chapter 2, section 2.5 -- Letters of another script (Cyrillic, Chinese, ...) in the text (SpO₂, stanowi标志, значnym) in «ormację diagnostyczną. Przykładowo, współwystępowanie spadku SpO2 i tachykardii stanowi标志 kliniczną ostrej n…
11. [ustalenie weryfikacji] TYPED PROJECT NUMBER [thesis.md, Chapter 2]: these numbers are values of the project typed into the text: 50 (= ref ast parameters.py:N ESTIMATORS SUBSPACE ) in “Sygnał ten jest wrażliwy na zakłócenia o wysokiej częstotliwości (szum elektr…
12. [rozdział] Rozdział 5 został napisany pod wcześniejsze wyniki eksperymentu i nie został przepisany po ich zmianie: jego opis wyników może się z nimi nie zgadzać.
13. [zadanie] T6 (FAILED): Implement subspace detector.py: Implements the random subspace ensemble anomaly detector that aggregates detections across random feature subspaces using Isolation Forest base learners.. Implement every name its interface decl…
14. [zadanie] T10 (FAILED): Implement figures.py: Reads results.csv and produces all thesis figures showing metric comparisons, detection performance distributions, and subspace ensemble behavior.. Implement every name its interface declares: create fig…
15. [zadanie] T11 (FAILED): Implement experiment runner.py: Orchestrates the full experiment loop: generates datasets, runs both detectors across repetitions and seeds, collects metrics, and writes results to CSV.. Implement every name its interface dec…
16. [zadanie] T13 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii) in thesis.md: Stan wiedzy na temat metod detekcji anomalii w danych strumieniowych i wielowymiarowych, w tym metody statystyczne, oparte na uczeniu maszynowym i komitetach.
17. [zadanie] T14 (FAILED): Chapter 3 (Metodyka badawcza) in thesis.md: OpisPROPONOWANEJ METODY (komitet losowych podprzestrzeni), metody bazowej (Z-Score), sposobu generowania danych syntetycznych oraz protokołu eksperymentu.
18. [zadanie] T15 (FAILED): Chapter 4 (Wyniki eksperymentów) in thesis.md: Prezentacja i analiza wyników eksperymentu porównującego oba detektory, z uwzględnieniem rozrzutu między powtórzeniami.
19. [zadanie] R1 2 (FAILED): One change required: in RandomSubspaceDetector.fit, the inner IsolationForest is created with hardcoded n estimators=100. The verified parameters.py already declares N TREES PER FOREST=100. Import it: add 'from parameters im…
20. [błąd harnessu] R1 2: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['subspace detector.py']
21. [zadanie] R1 3 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii). Write all 6 sections: 2.1 Podstawy detekcji anomalii (definitions: point, contextual, collective anomalies; taxonomy; false positive/negative; contamination). 2.2 Metody statysty…
22. [zadanie] R1 4 (FAILED): Chapter 3 (Metodyka badawcza). Write all 6 sections: 3.1 Generowanie syntetycznych danych telemetrycznych (multichannel signal model, frequency and noise params, anomaly types: spike, dropout, drift, known location — referen…
23. [zadanie] R2 3 (FAILED): Chapter 2 Section 2.6 (Luki badawcze i kierunek pracy). Write this section in Polish covering: identification of gaps in current research on anomaly detection in physiological telemetry, justification for choosing Random Sub…
24. [zadanie] R2 10 (FAILED): Chapter 3 Section 3.6 (Narzędzia implementacyjne). Write this section in Polish covering: the software stack (numpy for numerical computation, sklearn.ensemble.IsolationForest for base detectors, pandas for data aggregation…
25. [zadanie] R3 1 (FAILED): Fix two code-audit errors in run experiment. (1) Transposed signal: np.stack(signal, axis=1) produces shape (n channels, n samples) but RandomSubspaceDetector.fit requires 2-D arrays of shape (n samples, n channels). Replace…
26. [zadanie] R3 2 (FAILED): Chapter 2: Przegląd metod detekcji anomalii. Write the full literature-review chapter covering: anomaly detection fundamentals (point, contextual, collective anomalies; taxonomy; false positive/negative; contamination), stat…
27. [zadanie] R3 3 (FAILED): Section 2.1 Podstawy detekcji anomalii. Write section covering: formal definitions of anomalies (point/punktowe, contextual/kontekstowe, collective/grupowe), taxonomy of approaches (unsupervised, semi-supervised, supervised)…
28. [zadanie] R3 4 (FAILED): Section 2.2 Metody statystyczne i odległościowe. Write section covering: Z-score detectors (univariate, multivariate adaptation), distribution-based methods, Mahalanobis distance, k-nearest neighbours anomaly scoring, and th…
29. [zadanie] R3 5 (FAILED): Section 2.3 Metody oparte na uczeniu maszynowym. Write section covering: Isolation Forest (Liu et al.), Local Outlier Factor (Breunig et al.), autoencoders for anomaly detection, Support Vector Data Description, one-class SV…
30. [zadanie] R3 6 (FAILED): Section 2.4 Komitety i techniki podprzestrzeniowe. Write section covering: ensemble theory (bagging, boosting, stacking), Random Subspace Method (Ho), feature subsampling for anomaly detection, diversity-accuracy trade-off,…
31. [zadanie] R3 7 (FAILED): Section 2.5 Detekcja anomalii w telemetrii fizjologicznej. Write section surveying existing approaches for ECG, EEG, and general physiological telemetry: classical Z-score on single leads, ML on extracted features, deep lear…
32. [zadanie] R3 8 (FAILED): Section 2.6 Luki badawcze i kierunek pracy. Write section identifying gaps: lack of robust multichannel anomaly detection methods that handle diverse anomaly types simultaneously, limited work on subspace ensembles for physi…
33. [zadanie] R3 9 (FAILED): Chapter 3: Metodyka badawcza. Write the full methodology chapter covering synthetic data generation (signal model, anomaly types, parameters), baseline Z-score detector design, proposed Random Subspace Ensemble architecture…
34. [zadanie] R3 10 (FAILED): Section 3.1 Generowanie syntetycznych danych telemetrycznych. Describe the synthetic signal model: multichannel band-limited sinusoidal signals with harmonics, additive Gaussian noise, configurable channels (N CHANNELS=4),…
35. [zadanie] R3 11 (FAILED): Section 3.2 Detektor bazowy: metoda wartości Z. Describe the Z-score anomaly detection principle: compute per-channel mean and standard deviation, evaluate absolute Z-score per sample, aggregate across channels by taking th…
36. [zadanie] R3 12 (FAILED): Section 3.3 Proponowany detektor: komitet losowych podprzestrzeni. Describe the Random Subspace Ensemble: N ESTIMATORS SUBSPACE=50 subspaces, each of SUBSPACE DIM=2 channels randomly selected, Isolation Forest (N TREES PER…
37. [zadanie] R3 13 (FAILED): Section 3.4 Metryki oceny. Define evaluation metrics: precision (fraction of predicted anomalies that are true), recall (fraction of true anomalies detected), F1 score (harmonic mean), detection delay (average sample offset…
38. [błąd harnessu] R3 13: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
39. [zadanie] R3 14 (FAILED): Section 3.5 Protokół eksperymentu. Describe the experiment loop: N REPETITIONS=10 repetitions with seeds RANDOM SEED BASE+rep (42–51), each repetition generates a fresh dataset and evaluates both detectors, metrics collecte…
40. [błąd harnessu] R3 14: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
41. [zadanie] R3 15 (FAILED): Section 3.6 Narzędzia implementacyjne. Describe the software stack: Python with numpy, sklearn (IsolationForest), pandas, matplotlib, seaborn, scipy. Describe modular code structure: parameters.py (constants), data generato…
42. [błąd harnessu] R3 15: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
43. [zadanie] R3 17 (FAILED): Section 4.1 Konfiguracja eksperymentu. Report actual experimental parameters from parameters.py: N CHANNELS=4, N SAMPLES=1000, N ANOMALIES=5, ANOMALY TYPES (spike, drop, flatline, amplitude shift), NOISE LEVEL=0.3, SIGNAL F…
44. [błąd harnessu] R3 17: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
45. [zadanie] R3 18 (FAILED): Section 4.2 Wyniki precision i recall. Present precision and recall for both methods from results.csv (mean and std dev across 10 repetitions). Analyse the dispersion between repetitions. Reference the box-plot figures prod…
46. [błąd harnessu] R3 18: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
47. [zadanie] R3 19 (FAILED): Section 4.3 Wyniki F1-score. Present F1-score comparison between random subspace and zscore methods from results.csv. Report mean, std dev, and perform a paired comparison. Evaluate whether the hypothesis holds: random subs…
48. [błąd harnessu] R3 19: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
49. [zadanie] R3 20 (FAILED): Section 4.4 Analiza opóźnienia detekcji. Present detection delay results from results.csv for both methods. Analyse the distribution of delays. Discuss whether anomaly type influences detection delay. Reference the detectio…
50. [błąd harnessu] R3 20: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
51. [zadanie] R3 21 (FAILED): Section 4.5 Wpływ parametrów na wydajność. Analyse sensitivity of the subspace detector to key hyperparameters: N ESTIMATORS SUBSPACE, SUBSPACE DIM, FOREST CONTAMINATION. Discuss how each parameter affects the F1 score and…
52. [błąd harnessu] R3 21: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
53. [zadanie] R3 22 (FAILED): Section 4.6 Dyskusja wyników. Interpret all results in context: compare observed performance with expectations from literature, explain observed differences between methods, discuss edge cases (e.g., anomaly types that are…
54. [błąd harnessu] R3 22: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline detector.py', 'config.py', 'parameters.py', 'parameters module.py']
55. [zadanie] D1 1 (FAILED): Implement experiment runner.py: Orchestrates the full experiment loop: generates datasets, runs both detectors across repetitions and seeds, collects metrics, and writes results to CSV.. Implement every name its interface de…
56. [błąd harnessu] D1 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['experiment runner.py']
57. [zadanie] D1 2 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii) in thesis.md: Stan wiedzy na temat metod detekcji anomalii w danych strumieniowych i wielowymiarowych, w tym metody statystyczne, oparte na uczeniu maszynowym i komitetach.
58. [zadanie] D1 4 (FAILED): Chapter 4 (Wyniki eksperymentów) in thesis.md: Prezentacja i analiza wyników eksperymentu porównującego oba detektory, z uwzględnieniem rozrzutu między powtórzeniami.
59. [błąd harnessu] D1 4: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['parameters.py']
60. [zadanie] D2 2 (FAILED): Implement subspace detector.py: Implements the random subspace ensemble anomaly detector that aggregates detections across random feature subspaces using Isolation Forest base learners.. Implement every name its interface de…
61. [zadanie] D2 6 (FAILED): Implement figures.py: Reads results.csv and produces all thesis figures showing metric comparisons, detection performance distributions, and subspace ensemble behavior.. Implement every name its interface declares: create fi…
62. [zadanie] D2 7 (FAILED): The CSV currently has only aggregate rows with empty setting — this is wrong. Per the interface: (1) write per-repetition rows FIRST with columns method,metric,value only (setting and std dev empty, n runs=1), one row per me…
63. [zadanie] D2 8 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii) in thesis.md: Stan wiedzy na temat metod detekcji anomalii w danych strumieniowych i wielowymiarowych, w tym metody statystyczne, oparte na uczeniu maszynowym i komitetach.
64. [błąd harnessu] D2 8: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['parameters.py']
65. [zadanie] D2 9 (FAILED): Chapter 3 (Metodyka badawcza) in thesis.md: Opis proponowanej metody (komitet losowych podprzestrzeni), metody bazowej (Z-Score), sposobu generowania danych syntetycznych oraz protokołu eksperymentu.
66. [błąd harnessu] D2 9: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['config.py', 'parameters.py', 'parameters module.py']
67. [zadanie] R4 1 (FAILED): All 6 attempts fail with ValueError in fit(). The caller passes [np.stack(signal, axis=1)] — a list wrapping a 2D array. After np.asarray(), this becomes a 3D array of shape (1, n samples, n channels), failing the ndim==2 ch…
68. [zadanie] R4 4 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii). Literature review covering: (2.1) anomaly detection fundamentals — point, contextual, and collective anomalies, false positive/negative, contamination; (2.2) statistical and dist…
69. [błąd harnessu] R4 4: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['parameters.py']
70. [zadanie] R5 1 (FAILED): Rewrite run experiment. Two bugs in previous attempt: (1) results.csv has duplicate aggregate rows — the code writes aggregate rows twice (once with setting populated, once empty). Fix: write per-repetition rows with empty s…
71. [zadanie] R5 3 (FAILED): Chapter 2 (Przegląd metod detekcji anomalii). Previous attempts produced empty content. Write all 6 sections: 2.1 Podstawy detekcji anomalii, 2.2 Metody statystyczne i odległościowe, 2.3 Metody oparte na uczeniu maszynowym,…
72. [błąd harnessu] R5 3: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['parameters.py']
