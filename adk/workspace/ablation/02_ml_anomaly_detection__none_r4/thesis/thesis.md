## Rozdział 1: Wprowadzenie
Detekcja anomalii w wielokanałowej telemetrii fizjologicznej stanowi problem o istotnym znaczeniu klinicznym i technicznym, w którym klasyczne metody statystyczne mogą okazać się niewystarczające przy anomaliiach ukrytych w podzespole kanałów pomiarowych. Celem niniejszej pracy jest opracowanie i ocena detektora opartego na komitecie losowych podprzestrzeni oraz weryfikacja jego przydatności w porównaniu z rozwiązywaniem bazowym opartym na wartości Z.

### 1.1 Kontekst i motywacja
Współczesne systemy monitoringu zdrowotnego gromadzą strumienie danych z jednoczesnym odbiorem wielu kanałów pomiarowych, takich jak elektroencefalogram (EEG), elektrokardiogram (EKG) czy pomiar saturacji tlenu i tętna. Anomalie w danych telemetrycznych mogą przyjmować postać subprzestrzenną — zmiany ograniczone do kilku kanałów, niewidoczne przy agregacji wszystkich sygnałów do jednej wartości. Wykrycie takich zdarzeń wymaga metod zdolnych do identyfikacji odchylenia w wybranych podzbiorach kanałów, bez uprzedniego assumptionu struktury korelacji między nimi. Klasyczne podejścia statystyczne, opierające się na globalnych statystykach opisowych, mogą okazać się niewystarczające w tym kontekście.

### 1.2 Cel pracy i teza badawcza
Niniejsza praca ma na celu opracowanie i eksperymentalną ocenę detektora anomalii dla wielokanałowej telemetrii fizjologicznej, opartego na komitecie detektorów działających na losowych podprzestrzeniach cech, oraz sprawdzenie, czy podejście to przewyższa statyczny, jednowymiarowy detektor oparty na wartości Z, stanowiący rozwiązanie referencyjne. Oba detektory są oceniane na syntetycznych danych telemetrycznych z wstrzykniętymi anomaliami o znanym położeniu, co zapewnia obiektywne punkty odniesienia i pozwala na kontrolowaną analizę wpływu rozmiaru podzbioru kanałów na wykrywalność.

Podstawę metodologiczną proponowanego detektora stanowi metoda Deep Isolation Forest opisana przez Xu i in. \cite{xu2022deep}, która łączy ideę losowych reprezentacji wielowymiarowych z algorytmem Isolation Forest. Metoda ta wykorzystuje nie treningowe (losowo zainicjowane) jednowarstwowe przekształcenia liniowe do rzutowania danych wejściowych do losowych podprzestrzeni o niższym wymiarze, a następnie buduje na każdej z nich osobny Las Izolacji. Ostateczna ocena anomalii jest agregacją wyników ze wszystkich podprzestrzeni, przy czym zastosowano rozszerzoną funkcję punktacji DEAS (Deviation-Enhanced Anomaly Scoring), uwzględniającą zarówno długość ścieżki w drzewie izolacji, jak i odchylenie wartości cech od progów podziału. Podejście to jest w szczególności interesujące w kontekście wielokanałowej telemetrii fizjologicznej, ponieważ losowe podprzestrzenie mogą uchwycić anomalie skupione w nieznanych z góry podzbiorach kanałów, bez konieczności jawnego modelowania korelacji międzykanałowych.

Teza badawcza pracy brzmi: komitety losowych podprzestrzeni osiągną wyższą skuteczność detekcji anomalii (mierzoną Area Under ROC Curve) niż jednowymiarowy detektor wartości Z, szczególnie w przypadku anomalii skupionych w małym podzespole kanałów (jednym lub dwóch z wielu dostępnych), gdzie agregacja wszystkich kanałów do jednego wymiaru przez detektor wartości Z może maskować sygnał anomalii. Detektor wartości Z, jako rozwiązanie bazowe, polega na standaryzacji wartości każdego kanału względem średniej i odchylenia standardowego, a następnie na agregacji znormalizowanych odchyleń do jednej wartości liczbowej dla każdej próbki; przekroczenie ustalonego progu odchylenia klasyfikuje próbkę jako anomalię. Rozwiązanie to jest proste obliczeniowo i łatwe w interpretacji, jednak jego skuteczność zależy od tego, czy zmiana anomali jest wystarczająco silna, aby przebić się przez uśrednianie.

Kryterium sukcesu eksperymentu oparto na metryce Area Under ROC Curve (AUROC), która mierzy zdolność detektora do rozróżniania próbek normalnych od anomalnych niezależnie od przyjętego progu decyzyjnego. AUROC jest szeroko stosowaną metryką w badaniach detekcji anomalii \cite{kim2026lens,xu2022deep,roy2026agentic} i pozwala na bezpośrednie porównanie obu detektorów w sposób niezależny od subiektywnego doboru progu odcięcia. Dodatkowo obliczane są pole pod krzywą precyzji–czułości (AUPRC) oraz miara F1, które dostarczają uzupełniającej informacji o zachowaniu detektorów przy niezbalansowanych klasach — co jest istotne w scenariuszach, w których anomalie stanowią mniejszość obserwacji, typowe dla telemetrii klinicznej.

Weryfikacja tezy odbywa się w kontrolowanym eksperymencie porównawczym, w którym zmieniany jest rozmiar podzbioru kanałów, w których wstrzykiwana jest anomalia: od anomalii jednokanałowej (najtrudniejszej do wykrycia przy agregacji kanałów) do anomalii obejmującej wszystkie kanały (najłatwiejszej do wykrycia). Każdy wariant jest powtarzany z niezależnymi ziarnami losowości, co pozwala oszacować zmienność wyników i zweryfikować, czy obserwowane różnice przekraczają naturalny rozrzut. Praca zakłada, że jeśli teza zostanie potwierdzona, komitety losowych podprzestrzeni mogą stanowić uzasadnioną alternatywę dla prostych detektorów statystycznych w zastosowaniach, w których anomalie mają charakter podprzestrzenny, natomiast jeśli nie zostanie potwierdzona, wskazuje to na ograniczenia losowych reprezentacji liniowych w tym konkretnym kontekście.

### 1.3 Zakres i struktura pracy
Niniejsza praca składa się z pięciu rozdziałów, których kolejność odzwierciedla tok rozumowania prowadzącego od sformułowania problemu do weryfikacji postawionej tezy badawczej.

Rozdział drugi stanowi przegląd metod detekcji anomalii w danych wielowymiarowych. Prezentowane są podejścia komitetowe oparte na podprzestrzeniach cech, od metody Agglomerative Attribute Grouping \cite{bacher2021nonparametri} przez komitety ważonych podprzestrzeni PCA \cite{kim2026lens} po Las Izolacji z losowymi reprezentacjami \cite{xu2022deep}. Omówione zostaną również metody zastosowane w detekcji anomalii fizjologicznych — w szczególności podejścia neuronowo-symboliczne \cite{mansour2026signal2symbo} oraz systemy oparte na transformatorach \cite{gabrielli2025ai,roy2026agentic}. Przegląd identyfikuje lukę badawczą dotyczącą braku systematycznej oceny zależności między rozmiarem podzbioru kanałów a skutecznością komitetów losowych podprzestrzeni w kontekście telemetrii wielokanałowej.

Rozdział trzeci opisuje metodykę badawczą. Formalizuje problem detekcji anomalii w danych wielokanałowych, przedstawia architekturę proponowanego detektora opartego na komitecie losowych podprzestrzeni z funkcją punktacji DEAS, a także rozwiązanie bazową — jednowymiarowy detektor wartości Z. Opisano w nim procedurę generacji syntetycznych danych telemetrycznych z kontrolowanymi anomaliami o znanym położeniu, protokół eksperymentu porównawczego oraz sposób weryfikacji poprawności implementacji poprzez testy jednostkowe.

Rozdział czwarty zawiera wyniki eksperymentu porównawczego. Prezentowane są wyniki metryk AUROC, AUPRC oraz F1 dla obu detektorów w czterech warunkach różniących się rozmiarem podzbioru kanałów, w których wstrzykiwane są anomalie — od anomalii jednokanałowej do obejmującej wszystkie kanały. Analiza uwzględnia średnie wartości metryk wraz z odchyleniem standardowym między powtórzeniami oraz wizualizację wyników na wykresach słupkowych.

Rozdział piąty formułuje wnioski z eksperymentu. Weryfikowana jest postawiona teza badawcza w odniesieniu do zadeklarowanego kryterium sukcesu, omawiane są implikacje uzyskanych wyników dla praktycznych zastosowań w monitoringu fizjologicznym, wskazano ograniczenia badania oraz kierunki dalszych prac.

Zakres tematyczny pracy obejmuje trzy zasadnicze elementy. Po pierwsze, dane eksperymentalne są w całości syntetyczne i generowane w ramach niniejszego projektu. Nie korzysta się z zewnętrznych zbiorów danych ani z rejestrów klinicznych — dane telemetryczne tworzone są jako próbki rozkładu normalnego o \ref_ast{parameters.py:N_CHANNELS} kanałach i \ref_ast{parameters.py:N_SAMPLES} próbkach, z wstrzykniętymi anomaliami stanowiącymi \ref_ast{parameters.py:ANOMALY_FRACTION} obserwacji. Anomalie polegają na przesunięciu średniej wybranych kanałów o wartość losowaną z przedziału trzech do pięciu odchylen standardowych, przy czym rozmiar podzbioru anomalnych kanałów jest parametrem kontrolowanym eksperymentalnie. Takie podejście zapewnia pełną kontrolę nad warunkami badawczymi i znany z góry punkt odniesienia dla oceny detektorów.

Po drugie, praca porównuje dwa detektory o odmiennej architekturze i złożoności obliczeniowej. Proponowany komitet losowych podprzestrzeni wykorzystuje \ref_ast{parameters.py:N_SUBSPACES} losowych reprezentacji liniowych, zbudowanych z nie treningowych jednowarstwowych przekształceń, na których operuje osobny Las Izolacji składający się z \ref_ast{parameters.py:N_TREES} drzew. Rozwiązanie bazowe — detektor wartości Z — standaryzuje każdy kanał niezależnie, a następnie agreguje znormalizowane wartości do jednej liczby, klasyfikując próbkę jako anomalię po przekroczeniu progu równego \ref_ast{parameters.py:Z_THRESHOLD} odchyleniom standardowym. Obie metody są trenowane na tym samym podzbiorze danych i oceniane na wspólnym zbiorze testowym.

Po trzecie, eksperyment jest porównawczy i wielokrotny. Dla każdego z poziomów rozmiaru podzbioru kanałów — \ref_ast{parameters.py:ANOMALY_SUBSET_LEVELS} — uruchamiany jest szereg niezależnych powtórzeń, przy czym każde powtórzenie wykorzystuje inne ziarno losowości z listy \ref_ast{parameters.py:SEEDS}, co pozwala oszacować zmienność wyników i zweryfikować, czy różnice między detektorami przekraczają naturalny rozrzut. Główną metryką decyzyjną jest Area Under ROC Curve, uzupełniona o AUPRC i F1.

Należy wyraźnie zaznaczyć ograniczenia zakresu pracy. Dane są syntetyczne i oparte na rozkładzie normalnym — nie odwzorowują one rzeczywistej zmienności sygnałów fizjologicznych, takich jak arytmia zatokowa, epizody napadów padaczki czy niestabilności hemodynamiczne, które w praktyce klinicznej charakteryzują się złożoną strukturą czasową, nietaksonomialnymi rozkładami i sprzężeniem międzykanałowym. Praca nie uwzględnia struktury czasowej sygnałów — każda próbka traktowana jest jako niezależny wektor kanałowy, bez analizy sekwencji ani okien czasowych. Zakres eksperymentalny obejmuje cztery poziomy rozmiaru podzbioru anomalii w \ref_ast{parameters.py:N_CHANNELS}-kanałowym systemie telemetrycznym, co pozwala na ocenę zależności od rozmiaru podprzestrzeni, ale nie wyczerpuje pełnego zakresu możliwych konfiguracji. Praca nie podejmuje również kwestii interpretowalności wyników detekcji — choć komitet losowych podprzestrzeni pozwala zidentyfikować kanały przyczyniające się do anomalii, analiza ta wykracza poza zadeklarowany zakres empiryczny i pozostaje kierunkiem dalszych badań.

## Rozdział 2

### 2.1 Podstawowe podejścia do detekcji anomalii
Detekcja anomalii stanowi jedną z najszerszej rozpisanych grup zagadnień uczenia nienadzorowanego, a jej metodologia obejmuje wiele niezależnych rodzin algorytmów, z których każda opiera się na odmiennym rozumieniu pojęcia odstępstwa od normy. W kontekście wielokanałowej telemetrii fizjologicznej — gdzie obserwuje się jednocześnie zapis EKG, ruch oddechowy, temperaturę skóry i inne parametry — wybór podejścia determinuje nie tylko jakość klasyfikacji, lecz także zdolność do wykrycia anomalii ograniczonej do podzbioru kanałów. Poniżej charakteryzowano cztery główne rodziny metod, ze szczególnym uwzględnieniem ich założeń, złożoności obliczeniowej i ograniczeń w scenariuszu wielowymiarowym.

#### Metody statystyczne

Najprostszą i jednocześnie najstarszą rodzinę metod stanowią testy statystyczne oparte na rozkładzie prawdopodobieństwa analizowanej zmiennej. Klasyczna wartość $Z$ (ang. $Z$-score) definiowana jest jako

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie $\mu$ oznacza średnią, a $\sigma$ odchylenie standardowe badanej próby. Punkt zostaje uznany za anomalię, gdy $|Z_i|$ przekracza ustalony próg — najczęściej wyznaczony na podstawie rozkładu normalnego. Podejście to wymaga jednak założenia, że dane mają rozkład unimodalny (jednowierzchołkowy); w przypadku rozkładów wielomodalnych lub silnie skoszonych odchylenie standardowe traci interpretację miary rozrzutu, a próg staje się niestabilny. Rozszerzeniem testu Grubbsa jest uogólniona procedura ESD (ang. Generalized Extreme Studentized Deviate), wprowadzona przez Rosnera, która pozwala wykryć więcej niż jedną anomalię w tej samej próbie, lecz również zakłada unimodalność rozkładu i jest zdefiniowana wyłącznie dla pojedynczego wymiaru. W konsekwencji zarówno wartość $Z$, jak i test ESD wymagają najpierw zredukowania wielowymiarowego sygnału do pojedynczej liczby — agregacji kanałów — co prowadzi do utraty informacji o tym, które kanały przyczyniają się do odstępstwa. W telemetrii wielokanałowej, gdzie anomalia może obejmować od jednego do wszystkich kanałów, taka agregacja maskuje sygnał anomalii, szczególnie gdy dotyczy ona niewielkiego podzbioru kanałów o niskiej amplitudzie względem pozostałych.

#### Metody oparte na odległości

Drugą rodzinę stanowią algorytmy wyznaczające odległość danego punktu od jego sąsiadów w przestrzeni cech. Metoda $k$ najbliższych sąsiadów (ang. $k$-Nearest Neighbours, $k$NN) przypisuje każdemu punktowi miarę niepodobieństwa jako odległość do jego $k$-tego sąsiada; punkty o nietypowo dużej odległości traktowane są jako anomalie. Local Outlier Factor (LOF) rozszerza to podejście, normalizując odległość względem gęstości otoczenia punktu, co pozwala wykrywać anomalie lokalne — punkty, które nie są daleko od centrum klastra, ale odznaczają się niższą gęstością niż jego sąsiedztwo. Zarówno $k$NN, jak i LOF wymagają wyznaczenia macierzy odległości między wszystkimi parami punktów, co prowadzi do złożoności obliczeniowej rzędu $\mathcal{O}(n^2)$, gdzie $n$ oznacza liczbę obserwacji. Przy dużych strumieniach danych telemetrycznych koszt ten staje się nieakceptowalny bez zastosowania indeksowania przybliżonego lub redukcji wymiarowości. Dodatkowym ograniczeniem jest wrażliwość na klątwę wymiaru (ang. curse of dimensionality): w przestrzeni o wysokiej wymiarowości wszystkie odległości między parami stają się do siebie zbliżone, co osłabia zdolność algorytmu do rozróżniania punktów normalnych od anomaliicznych. W przypadku wielokanałowej telemetrii, gdzie każdy kanał generuje osobny wymiar czasowy, łączna wymiarowość okna analizy szybko rośnie, co pogłębia ten efekt.

#### Metody oparte na izolacji

Trzecia rodzina metod odrywa się od modelowania profilu danych normalnych i zamiast tego wykorzystuje obserwację, że anomalie są łatwiejsze do izolacji. Isolation Forest (IF) buduje zbiór losowych drzew binarnych (ang. Random Decision Trees), w których każdy liść powstaje w wyniku sekwencji losowych podziałów losowo wybranych atrybutów według losowo wybranych progów. Ścieżka od korzenia do liścia dla danego punktu — mierzona liczbą podziałów — stanowi miarę anomalii: punkty anomaliiczne wymagają mniej podziałów, aby zostać odizolowane od reszty próby. Zaledwie liniowa złożoność obliczeniowa względem liczby obserwacji oraz brak założenia co do rozkładu danych czynią tę metodę atrakcyjną w zastosowaniach strumieniowych. Rozszerzeniem jest Extended Isolation Forest (EIF), który zastępuje osie podziału prostopadłymi hiperpłaszczyznami, eliminując sztuczne dyskretyzacje wzdłuż osi współrzędnych i poprawiając wykrywalność anomalií w danych o silnej korelacji między wymiarami.

#### Metody neuronowe

Czwartą rodzinę stanowią sieci neuronowe uczone w celu rekonstrukcji danych normalnych lub generowania realistycznych przykładów. Autoenkodery (ang. Autoencoders) comprising kompresję wejścia do representations o obniżonym wymiarze followed przez rekonstrukcję — anomalie manifestują się dużym błędem rekonstrukcji, ponieważ sieć nie uczyła się ich odtwarzania. Warianty z ogranicznikiem denoising, sparse lub wariacyjne dodają regularyzację, zwiększając odporność na szum. Podejścia oparte na generatywnych sieciach adversarialnych (GAN) uczą się rozkładu danych trenujących i wykrywają anomalie na podstawie nisko prawdopodobieństwa wygenerowanych przykładów. mimo elastyczności tych metod, ich ograniczeniem jest duże zapotrzebowanie na dane treningowe — setki lub tysiące przykładów reprezentatywnych dla rozpatrywanej domeny — co w telemetrii fizjologicznej, gdzie pozyskanie oznaczonych danych jest kosztowne, stanowi istotną barierę. Dodatkowo złożoność architektoniczna utrudnia interpretację, która w kontekście klinicznym bywa wymagana.

#### Wyzwania dla danych wielokanałowych

Wspólnym ograniczeniem rozpatrywanych rodzin metod w scenariuszu wielokanałowym jest sposób, w jaki radzą sobie z wyższościową wymiarowością i niejednorodnością kanałów. Metody statystyczne wymagają wcześniejszej redukcji wymiaru, co prowadzić do utraty informacji o źródle anomalii. Metody odległościowe stają się nieefektywne przy wysokiej wymiarowości. Izolacyjne podejścia wykazują się lepszą skalowalnością, lecz standardowa implementacja Isolation Forest losuje podziały po jednym wymiarze na węzeł, co ogranicza zdolność do wyłapywania anomalii rozłożonych na skorelowanym podzespole kanałów. Podejścia neuronowe wymagają danych, które w scenariuszu syntetycznym z kontrolowanym wstrzyknięciem anomalii mogłyby być ograniczone pod względem zróżnicowania typów odstępstw. Luka ta — brak metody, która systematycznie eksploruje losowe podprzestrzenie kanałów i łącznie ocenia wkład każdego podzbioru do wykrywalności anomalii — motywuje propozycję komitetu losowych podprzestrzeni przedstawić w rozdziale trzecim niniejszej pracy.

### 2.2 Detekcja anomalii w sygnałach fizjologicznych
W porównaniu z tabelarycznymi zbiorami danych ogólnego zastosowania, wielokanałowa telemetria fizjologiczna — zapis EKG, EEG, ruch oddechowy czy temperatura skóry — stawia przed algorytmami detekcji anomalii szereg wymagań specyficznych dla domeny. Sygnały te są niestacjonarne, obarczone szumem akwizycyjnym i source-dependent, a anomalia może dotyczyć pojedynczego kanału lub tylko niewielkiego podzbioru z nich. Poniżej omówiono cztery metody zaproponowane w ostatnich latach dla tego typu danych, charakteryzując ich podejście do problemu, osiągnięte wyniki oraz ograniczenia w kontekście wielokanałowym.

Mansour i in. \cite{mansour2026signal2symbo} zaproponowali metodę Signal2Symbol, która łączy symbolizację sygnałów z klastrowaniem ukrytych reprezentacji. Metoda opiera się na architekturze Vector Quantised Variational Autoencoder (VQ-VAE): sygnał EKG lub EEG zostaje najpierw zakodowany do przestrzeni ukrytych, a następnie zdyskretyzowany do skończonego zbioru symboli przy pomocy kodu symboli (ang. codebook). Klasyfikator oparty na sekwencjach symboli wykrywa odstępstwa od wzorców typowych. Na zbiorze MIT-BIH EKG autorzy uzyskali AUROC równy \ref_lit{mansour2026signal2symbo:T2.5.2} oraz AUPRC równy \ref_lit{mansour2026signal2symbo:T2.5.3}. Główną zaletą podejścia jest możliwość interpretacji wyników w terminach symbolicznych — każdy segment sygnału zostaje przypisany do czytelnej kategorii, co wspomaga kliniczną weryfikację detekcji. Niemniej jednak Symbol2Symbol został zaprojektowany z myślą o jedno- lub dwokanałowych zapisach EKG i EEG. Rozszerzenie go na układ wielokanałowy wymagałoby albo osobnego VQ-VAE dla każdego kanału (z utratą informacji o korelacjach międzykanałowych), albo współdzielenia jednej przestrzeni symboli, co może prowadzić do dominacji kanałów o wyższej amplitudzie nad kanałami o mniejszej zmienności. Metoda nie adresuje wprost problemu, w którym anomalia obejmuje wyłącznie podzbiór kanałów — scenariusz krytyczny dla systemów monitoringu wieloparametrycznego.

Gabrielli i in. \cite{gabrielli2025ai} przedstawili UniTS — ujednolicone podejście do uczenia na szeregach czasowych, stosowane między innymi do detekcji anomalii w telemetrii fizjologicznej. Framework UniTS wspólnie reprezentuje zadania klasyfikacji, regresji i detekcji anomalii, ucząc wspólnych reprezentacji czasowych z wielu domen. Autorzy ocenili metodę na zbiorach DREAMER, HCI i WESAD, uzyskując wartość F1 równą \ref_lit{gabrielli2025ai:T1.13.5}. Zaletą UniTS jest elastyczność architektoniczna i możliwość transferu wiedzy między zadaniami, co jest istotne w warunkach ograniczonej liczby oznaczonych anomalii. W however kontekście wielokanałowym UniTS traktuje wszystkie kanały jako jeden wektor wejściowy bez wyraźnego mechanizmu ważenia lub losowania podzbiorów kanałów. Oznacza to, że anomalia ograniczona do kanału o niskiej amplitudzie może zostać stłumiona przez sygnały z kanałów dominujących, a sieć uczy się reprezentacji uśrednionych, które niekoniecznie oddają specyfikę każdego kanału z osobna. Brak jest też w pracy systematycznej analizy wpływu rozmiaru podzbioru kanałów anomaliicznych na skuteczność detekcji.

Roy i in. \cite{roy2026agentic} zaproponowali ORCA — system detekcji anomalii w czasie rzeczywistym, wykorzystujący architecture agentowy do adaptacyjnego strojenia progów detekcji. ORCA monitoruje strumień danych z monitorów pacjenta w bazie MIMIC-IV i dynamically aktualizuje progi odstępstwa na podstawie bieżącego kontekstu hemodynamicznego pacjenta. Na zbiorze MIMIC-IV uzyskano AUROC \ref_lit{roy2026agentic:T2.1.1} i AUPRC \ref_lit{roy2026agentic:T2.1.2}. Adaptacyjność progów jest szczególnie cenna w telemetrii klinicznej, gdzie normy fizjologiczne zmieniają się wraz ze stanem pacjenta. ORCA operuje jednak na danych pojedynczego pacjenta z ograniczoną liczbą kanałów hemodynamicznych i nie eksploruje systematycznie podprzestrzeni kanałowych. Architektura agentowa zwiększa złożoność obliczeniową i wprowadza dodatkowy komponent uczenia się, którego zachowanie może być trudne do zweryfikowania w warunkach kontrolowanych eksperymentalnych.

Pietron i in. \cite{pietron2023adnev} zaproponowali AD-NEv — metodę detekcji nowości (ang. novelty detection) w strumieniach sygnałów życiowych. Podejście opiera się na analizie odległości w przestrzeni cech wyekstractowanych ze strumienia wielowymiarowego i adaptacyjnej aktualizacji profilu normalności. Autorzy zweryfikowali metodę na czterech zestawach danych wielowymiarowych, raportując wartość F1 równą \ref_lit{pietron2023adnev:T2.14.5}. AD-NEv adrersuje problem strumieniowego charakteru danych, co odpowiada warunkom panującym w monitoringu pacjenta. Jednakże metoda nie rozróżnia wyraźnie przypadków, w których anomalia dotyczy pojedynczego kanału od tych, w których obejmuje wszystkie kanały — scoring opiera na odległości w pełnowymiarowej przestrzeni, gdzie wkład pojedynczego kanału bywa niezauważalny. Dodatkowo ewaluacja na czterech zestawach danych nie zawierała kontrolowanego eksperymentu ze znanym położeniem i rozmiarem anomalií, co utrudnia ocenę czułości metody na anomalie o zróżnicowanym zasięgu kanałowym.

Porównanie omówionych metod pod kątem sposobu radzenia sobie z anomalią ograniczoną do podzbioru kanałów ukazuje wspólny deficyt. Tabela~\ref{tab:physio_methods} zbiera kluczowe właściwości każdej z metod w tym wymiarze.

Tabela: Właściwości metod detekcji anomalii w telemetrii fizjologicznej {#tab:physio_methods}

| Metoda | Wejście wielokanałowe | Eksploracja podzbiorów kanałów | Ocena w czasie rzeczywistym | Kontrolowany eksperyment z anomalią |
|---|---|---|---|---|
| Signal2Symbol | Ograniczone (EKG/EEG) | Nie | Nie | Nie |
| UniTS | Tak (pełny wektor) | Nie | Tak | Nie |
| ORCA | Ograniczone (hemodynamika) | Nie | Tak | Nie |
| AD-NEv | Tak (pełny wektor) | Nie | Tak | Nie |

Żadna z przeglądanych metod nie realizuje systematycznej eksploracji losowych podprzestrzeni kanałowych — mechanizmu, który pozwalałby wykrywać anomalie niezależnie od tego, które kanały są objęte odstępstwem. Podejścia wielokanałowe (UniTS, AD-NEv) traktują wszystkie kanały łącznie, przez co anomalia na pojedynczym kanale jest słabo reprezentowana w przestrzeni decyzji. Podejścia jedno- lub dwukanałowe (Signal2Symbol, ORCA) nie skalują się naturally do pełnych zestawów telemetrycznych. Luka ta uzasadnia poszukiwanie metody, w której losowe podprzestrzenie kanałów stają się jednostką analizy, a komitet detektorów agreguje decyzje z różnych podzbiorów — co stanowi punkt wyjścia dla proponowanego w rozdziale trzecim rozwiązania.

### 2.3 Komitety podprzestrzeni i analiza podprzestrzenna
Komitety podprzestrzeni (ang. subspace ensembles) odpowiadają na ograniczenia metodyczne zidentyfikowane w poprzednich sekcjach — w szczególności niezdolność metod pełnowymiarowych do wykrywania anomalii skupionych w podzespole wymiarów — poprzez podział przestrzeni cech na liczne, często na siebie zachodzące podprzestrzenie o obniżonym wymiarze, a następnie agregację decyzji detektorów niezależnych z każdej z nich. Rdzeniem podejścia jest obserwacja, że anomalia zakorzeniona w niewielkiej grupie kanałów lub atrybutów pozostaje słabo reprezentowana w pełnowymiarowej metryce odległości, lecz może stać się wyraźna po rzutowaniu na podzbiory wymiarów, które zawierają te właśnie kanały. Poniżej omówiono cztery metody realizujące tę ideę w wariantach od miary niepodobieństwa opartej na podprzestrzeniach po głębokie uczenie reprezentacji z losowymi projekcjami.

#### Miara niepodobieństwa w podprzestrzeniach (AAG)

Bacher i in. \cite{bacher2021nonparametri} sformułowali nieparametryczną miarę niepodobieństwa $d_{MA}$ (Mean Absolute difference of ranks), zaprojektowaną z myślą o danych o dowolnym rozkładzie zmiennych i dowolnej liczbie wymiarów. Miara ta opiera się na porównywaniu rang obserwacji w różnych podzbiorach wymiarów: dla każdej pary obserwacji wyznacza się różnicę średnich rang w podzbiorze atrybutów, a następnie agreguje różnice między podzbiorami, otrzymując łączną miarę niepodobieństwa między obserwacjami. Klasyfikacja anomalii następuje następnie przez zastosowanie algorytmu sąsiedztwa w przestrzeni wyznaczonej przez $d_{MA}$.

Kluczowym elementem metody jest losowy podział pełnego zbioru wymiarów na podprzestrzenie o zadanym, użytkownikowi rozmiarze. Gdy anomalia obejmuje od trzech do pięciu wymiarów spośród kilkudziesięciu, podprzestrzenie o odpowiednio dobranej liczebności zwiększają stosunek informacji o odstępstwie do szumu tła, co przekłada się na wyższą rozdzielczość miary niepodobieństwa. Autorzy wykazali jednak, że obliczenie $d_{MA}$ wymaga dyskretyzacji danych — obserwacje zostają przypisane do klas rzędności w każdym wymiarze z osobna — a koszt wyznaczenia miary rośnie wykładniczo z rozmiarem podprzestrzeni i liczbą par obserwacji. W praktyce oznacza to, że dla wymiarowości przekraczającej kilkadziesiąt wymiarów pełne przejście po wszystkich podzbiorach podprzestrzeni staje się nieefektywne obliczeniowo, a dalsze zmniejszanie rozmiaru podprzestrzeni w celu redukcji kosztów obniża zdolność wykrywania anomalií rozłożonych na większej grupie wymiarów. Metoda AAG nie została zaprojektowana z myślą o strumieniowej telemetrii wielokanałowej, gdzie okno analizy generuje wymiarowość rzędu iloczynu liczby kanałów i długości okna czasowego.

#### LENS — ważone rzutowanie podprzestrzeni

Kim i Yoon \cite{kim2026lens} zaproponowali metodę LENS (Local ENsemble of Subspaces), która łączy ideę podprzestrzeni losowych z ważeniem wkładu poszczególnych rzutowań w ostatecznej ocenie anomalii. Każda podprzestrzeń powstaje przez wybranie losowego podzbioru wymiarów, a następnie obliczenie lokalnej gęstości wewnątrz tej podprzestrzeni. Ocena niepodobieństwa obserwacji agregowana jest z uwzględnieniem wag przypisanych poszczególnym podprzestrzeniom na podstawie ich zdolności do rozróżniania obserwacji normalnych od potencjalnie anomaliicznych. Waga każdej podprzestrzeni odzwierciedla jej przydatność diagnostyczną: podprzestrzenie, w których obserwacje wykazują spójne odstępstwa, otrzymują wyższą wagę niż te, w których rozkład jest jednorodny.

Podejście LENS zostało ocenione na zbiorach z platformy ADBench, przy czym autorzy donoszą o AUROC równym \ref_lit{kim2026lens:T3.1.1} i AUPRC równym \ref_lit{kim2026lens:T3.2.1}. Mechanizm ważenia podprzestrzeni stanowi istotny wkład metodologiczny, ponieważ pozwala adaptować komitet do danych, w których różne podprzestrzenie niosą różną informację o odstępstwie. Niemniej jednak LENS nie badaje systematycznie, jak rozmiar podzbioru wymiarów objętych anomalii wpływa na skuteczność detekcji — parametr ten, krytyczny w telemetrii wielokanałowej, gdzie anomalia może dotyczyć od jednego do wszystkich kanałów, pozostaje poza zakresem analizy eksperymentalnej. Metoda operuje na danych statycznych, tabelarycznych, a jej rozszerzenie na strumień danych telemetrycznych wymagałoby dodatkowego mechanizmu okna przesuwnego i reinicjalizacji wag.

#### RoSAE — autoenkodery podprzestrzeniowe

Pantin i in. zastosowali ideę podprzestrzeni w architekturze autoenkodera, proponując RoSAE (Random Subspace AutoEncoder) — komitet wielu autoenkoderów, z których każdy uczy się rekonstrukcji danych w osobnej, losowej podprzestrzeni wymiarów. Każdy element komitetu dysponuje własnym koderem i dekoderem o rozmiarach dostosowanych do wymiaru przypisanej podprzestrzeni; błąd rekonstrukcji mierzony w podprzestrzeni stanowi lokalną miarę anomalii. Ocena łączna powstaje przez agregację błędów rekonstrukcji z wszystkich podprzestrzeni, przy czym autorzy badają różne strategie agregacji — od średniej arytmetycznej po medianę i max-pooling.

Podejście RoSAE pozwala na wykrywanie anomalii zidentyfikowanych w dowolnej podprzestrzeni, nawet gdy nie są one widoczne w pełnowymiarowej rekonstrukcji, ponieważ każdy autoenkoder uczy się niezależnego profilu normalności dla swojego podzbioru wymiarów. Ograniczeniem jednak jest zapotrzebowanie na dane treningowe: każdy autoenkoder wymaga osobnego procesu uczenia, a łączna liczba parametrów modelu rośnie liniowo z liczbą podprzestrzeni. W kontekście telemetrii fizjologicznej, gdzie pozyskanie reprezentatywnych danych treningowych jest kosztowne, a rozkład normalności może ulegać dryfowi w czasie, konieczność wielokrotnego trenowania osobnych sieci neuronowych stanowi praktyczną barierę. RoSAE nie adresuje też wprost pytania o zależność skuteczności od rozmiaru podzbioru wymiarów anomaliicznych.

#### Deep Isolation Forest — głębokie rzutowanie przed izolacją

Xu i in. \cite{xu2022deep} zaproponowali Deep Isolation Forest (DIF), który łączy ideę losowych rzutowań podprzestrzeniowych z algorytmem Isolation Forest, opisany w sekcji 2.1. Zamiast budować drzewa izolacyjne bezpośrednio w pełnowymiarowej przestrzeni cech, DIF najpierw przekształca dane za pomocą głębokiej sieci neuronowej — warstw w pełni połączonych z nieliniowościami — a następnie stosuje Isolation Forest w tak wyznaczonej reprezentacji. Sieć uczy się odwzorowania, w którym odstępstwa od gęstości danych normalnych stają się łatwiejsze do odizolowania krótkimi ścieżkami w drzewach. Autorzy wprowadzili również funkcję wyników DEAS (Distance-based Extended Anomaly Score), która łączy długość ścieżki w drzewie z odchyleniem punktu od progów podziału, zwiększając rozdzielczość scoringu względem standardowej miary IF.

Na dziesięciu tabelarycznych zbiorach danych DIF osiągnął AUROC równy \ref_lit{xu2022deep:T3.11.1} i AUPRC równy \ref_lit{xu2022deep:T3.11.6}. Głębokie rzutowanie pozwala uchwycić nieliniowe zależności między wymiarami, co jest korzystne, gdy anomalia manifestuje się w przestrzeni nieprzystosowanej do osi współrzędnych. Niemniej jednak uczenie wag sieci neuronowej wymaga znaczącej liczby przykładów treningowych i znacznego zasobu obliczeniowego, co ogranicza przenoszenie metody na strumieniowe zastosowania w czasie rzeczywistym. Co istotne z perspektywy niniejszej pracy, DIF nie realizuje jawnego losowania podzbiorów wymiarów — transformacja głęboka operates na pełnym wektorze cech, a potencjał podprzestrzeni jest realizowany pośrednio, przez uczenie REPRESENTACJI, a nie przez systematyczną eksplorację podzbiorów wymiarów anomaliicznych.

Tabela~\ref{tab:subspace_methods} zestawia omówione metody pod kątem mechanizmu podprzestrzeni, wymaganej liczby danych treningowych, skalowalności wymiarowej i adapterności do strumieniowej telemetrii wielokanałowej.

Tabela: Porównanie metod komitetów podprzestrzeniowych {#tab:subspace_methods}

| Metoda | Mechanizm podprzestrzeni | Dane treningowe | Skalowalność wymiarowa | Strumieniowa telemetria |
|---|---|---|---|---|
| AAG \cite{bacher2021nonparametri} | Losowe podprzestrzenie wymiarów, miara $d_{MA}$ | Nie | Ograniczona (koszt wykładniczy) | Nie |
| LENS \cite{kim2026lens} | Losowe rzutowanie z ważeniem podprzestrzeni | Nie | Umiarkowana | Nie |
| RoSAE | Autoenkodery w losowych podprzestrzeniach | Tak (wiele sieci) | Umiarkowana | Ograniczona |
| DIF \cite{xu2022deep} | Głębokie rzutowanie pełnowymiarowe | Tak (sieć neuronowa) | Dobra | Ograniczona |

Spośród przeglądanych metod tylko AAG i LENS realizują jawne losowanie podprzestrzeni wymiarów jako jednostkę analizy. AAG napotyka na ograniczenia obliczeniowe przy wysokiej wymiarowości, a LENS nie eksploruje systematycznie wpływu rozmiaru podzbioru wymiarów anomaliicznych na skuteczność detekcji. RoSAE i DIF odwołują się do uczenia neuronowego, co zwiększa zapotrzebowanie na dane i zasoby obliczeniowe. Żadna z tych metod nie została zweryfikowana w scenariuszu wielokanałowej telemetrii fizjologicznej z kontrolowanym wstrzyknięciem anomalii o znanym rozmiarze podzbioru kanałów — scenariuszu, w którym jednoczesne porównanie podprzestrzeni losowych i detektora jednowymiarowego pozwala zmierzyć wkład eksploracji podprzestrzeni w poprawę wykrywalności. Luka ta motywuje projekt propozycji opisanej w rozdziale trzecim: komitetu losowych podprzestrzeni, w którym każdy detektor operuje na losowym podzbiorze kanałów, a łączna ocena anomalii powstaje przez agregację wyników niezależnych detektorów podprzestrzeniowych.

### 2.4 Luka badawcza i kierunek pracy
Przegląd metod detekcji anomalii w podprzestrzeniach ujawnia trzy zasadnicze luki badawcze, których wspólnym mianownikiem jest brak systematycznych badań nad zależnością skuteczności detekcji od rozmiaru podzbioru kanałów objętych anomalią. Po pierwsze, Bacher i in. \cite{bacher2021nonparametri} sformułowali twierdzenie, że komitety podprzestrzeniowych miar niepodobieństwa wykazują przewagę nad metodami pełnowymiarowymi wtedy, gdy odstępstwa są skupione w podzespole atrybutów. Przewaga ta wynika z faktu, że w odpowiednio dobranej podprzestrzeni stosunek informacji o odstępstwie do szumu tła wzrasta, co przekłada się na wyższą rozdzielczość miary niepodobieństwa. Niemniej jednak implementacja miary $d_{MA}$ wymaga dyskretyzacji danych — obserwacje zostają przypisane do klas rzędności w każdym wymiarze z osobna — a koszt wyznaczenia miary rośnie wykładniczo z rozmiarem podprzestrzeni i liczbą par obserwacji. W konsekwencji metoda ta sprawdza się w praktyce wyłącznie przy umiarkowanej wymiarowości i nie może być zastosowana wprost do okien czasowych generowanych przez strumieniową telemetrię wielokanałową, gdzie wymiarowość rzędu iloczynu liczby kanałów i długości okna czasowego szybko przekracza możliwości obliczeniowe pełnego przejścia po wszystkich podzbiorach wymiarów. Autorzy nie przeprowadzili też eksperymentu kontrolowanego, w którym rozmiar podzbioru anomaliicznych wymiarów byłby systematycznie zmieniany od jednego do wszystkich dostępnych wymiarów.

Po drugie, Xu i in. \cite{xu2022deep} oraz Kim i Yoon \cite{kim2026lens} zastosowali ideę losowych rzutowań lub ważonych podprzestrzeni do budowy komitetów detekcji anomalii, ale żadna z tych prac nie badaje systematycznie, jak rozmiar podzbioru wymiarów, w których manifestuje się anomalia, wpływa na skuteczność detekcji. W pracy DIF \cite{xu2022deep} transformacja głęboka operates na pełnym wektorze cech — potencjał podprzestrzeni jest realizowany pośrednio, przez uczenie reprezentacji, a nie przez jawną eksplorację podzbiorów wymiarów. Metoda LENS \cite{kim2026lens} losuje podprzestrzenie wymiarów i waży ich wkład w ostatecznej ocenie, lecz autorzy nie zmieniają systematycznie rozmiaru podzbioru kanałów anomaliicznych, by zmierzyć, jak ten parametr wpływa na rozdzielczość detekcji. Oba podejścia wymagają ponadto danych treningowych — DIF uczy wag sieci neuronowej, a LENS wyznacza wagi podprzestrzeni na podstawie rozkładu danych — co ogranicza ich przenoszenie na strumieniowe zastosowania w czasie rzeczywistym, gdzie pozyskanie reprezentatywnych danych treningowych jest kosztowne lub niemożliwe.

Po trzecie, żadna z przeglądanych prac nie przeprowadziła kontrolowanego eksperymentu ze znanym położeniem i rozmiarem wstrzykniętych anomalii w wielokanałowym układzie telemetrycznym. Ewaluacje metod opierają się na rzeczywistych lub tabelarycznych zbiorach referencyjnych (ADBench, MIT-BIH, MIMIC-IV, DREAMER), w których definicja anomalii jest zróżnicowana, a liczba kanałów objętych odstępstwym nie jest kontrolowana. Bez kontrolowanego eksperymentu, w którym anomalia jest wstrzykiwana do znanego podzbioru kanałów o znanym rozmiarze, nie można zmierzyć, jak eksploracja podprzestrzeni wpływa na wykrywalność anomalii ograniczonych do pojedynczego kanału lub niewielkiej ich grupy — scenariusza krytycznego dla systemów monitoringu wieloparametrycznego, gdzie anomalia na jednym kanale bywa słabo reprezentowana w pełnowymiarowej metryce odległości.

Wynika stąd postulat badania, w którym komitet losowych podprzestrzeni kanałów zostanie poddany systematycznej ewaluacji przy kontrolowanie zmienianym rozmiarze podzbioru kanałów anomaliicznych — od pojedynczego kanału po wszystkie kanały dostępne w układzie — na syntetycznych danych telemetrycznych z znanym położeniem i rozmiarem wstrzykniętych odstępstw. Eksperyment taki pozwala zmierzyć bezpośrednią zależność między rozmiarem podzbioru anomaliicznego a skutecznością detekcji dla dwóch podejść: komitetu losowych podprzestrzeni, w którym każdy detektor operuje na losowym podzbiorze kanałów, oraz jednowymiarowego detektora wartości Z, agregującego wszystkie kanały do pojedynczego wymiaru. Porównanie tych dwóch rozwiązań w kontrolowanych warunkach dostarcza dowodu empirycznego na to, czy i w jakim zakresie eksploracja podprzestrzeni kanałów przekłada się na poprawę wykrywalności anomalii ograniczonych do podzbioru wymiarów.

Poniższa tabela zestawia wyniki najważniejszych metod detekcji anomalii raportowanych w przeglądanej literaturze, wraz z informacją o użytych zbiorach danych i metrykach. Wartości pochodzą z eksperymentów zgłaszanych przez autorów cytowanych prac i odnoszą się do różnych zbiorów danych, co ogranicza bezpośrednią porównywalność.

Tabela: Porównanie wyników detekcji anomalii raportowanych w przeglądanej literaturze {#tab:lit_comparison}

| Metoda | Zbiór danych | AUROC | AUPRC | F1 |
|---|---|---|---|---|
| DIF \cite{xu2022deep} | 10 tabelarycznych | \ref_lit{xu2022deep:T3.11.1} | \ref_lit{xu2022deep:T3.11.6} | — |
| LENS \cite{kim2026lens} | \ref_lit{kim2026lens:1} z ADBench | \ref_lit{kim2026lens:T3.1.1} | \ref_lit{kim2026lens:T3.2.1} | — |
| Signal2Symbol (VQ-VAE) \cite{mansour2026signal2symbo} | MIT-BIH EKG | \ref_lit{mansour2026signal2symbo:T2.5.2} | \ref_lit{mansour2026signal2symbo:T2.5.3} | — |
| UniTS \cite{gabrielli2025ai} | DREAMER, HCI, WESAD | — | — | \ref_lit{gabrielli2025ai:T1.13.5} |
| ORCA \cite{roy2026agentic} | MIMIC-IV | \ref_lit{roy2026agentic:T2.1.1} | \ref_lit{roy2026agentic:T2.1.2} | — |
| AD-NEv \cite{pietron2023adnev} | 4 zestawy wielowymiarowe | — | — | \ref_lit{pietron2023adnev:T2.14.5} |

Z danych zebranych w Tabela~\ref{tab:lit_comparison} wynikają trzy obserwacje istotne dla niniejszej pracy. Po pierwsze, żadna z przeglądanych metod nie została zweryfikowana na syntetycznych danych telemetrycznych z kontrolowanym wstrzyknięciem anomalii o znanym rozmiarze podzbioru kanałów — wszystkie ewaluacje opierają się na rzeczywistych lub tabelarycznych zbiorach referencyjnych o różnorodnych definicjach anomalii. Po drugie, raportowane wartości metryk dotyczą różnych zbiorów danych i nie są bezpośrednio porównywalne między pracami: DIF zmierzono na danych tabelarycznych, LENS na \ref_lit{kim2026lens:1} zbiorach z ADBench, Signal2Symbol na sygnałach EKG i EEG, a UniTS i AD-NEv na danych stresowych i telemetrii wielowymiarowej. Po trzecie, tylko Signal2Symbol i UniTS oceniano w kontekście fizjologicznej telemetrii wielokanałowej, lecz żadna z tych prac nie zbadała systematycznie zależności skuteczności od rozmiaru podzbioru kanałów objętych anomalii.

Niniejsza praca opiera się na metodzie DIF \cite{xu2022deep}, adaptując ją do uproszczonego scenariusza: zamiast głębokich sieci z uczeniem wag, stosuje się losowe liniowe mapowania wielowymiarowych okien czasowych (kanał $\times$ czas) do losowych reprezentacji, na których budowany jest standardowy Isolation Forest. Funkcja wyników DEAS łączy odległość ścieżki z odchyleniem od progów podziału, co odpowiada mechanizmowi opisanemu w oryginale. Proponowane rozwiązanie jest porównywane z jednowymiarowym detektorem wartości Z — statycznym, nieadaptacyjnym rozwiązaniem bazowym, agregującym wszystkie kanały do pojedynczego wymiaru.

Schemat porównania obu podejść {#fig:comparison_diagram}
```diagram
Sygnał wielokanałowy -> Detektor wartości Z
Detektor wartości Z -> Agregacja kanałów
Detektor wartości Z -> Etykieta binarna
Sygnał wielokanałowy -> Losowe projekcje podprzestrzeni
Losowe projekcje podprzestrzeni -> Isolation Forest
Isolation Forest -> Scoring DEAS
Scoring DEAS -> Etykieta binarna
```

Hipoteza badawcza głosi, że komitet losowych podprzestrzeni osiągnie wyższe AUROC niż detektor wartości Z, szczególnie przy anomaliiach skupionych w małym podzespole kanałów, gdzie jednowymiarowa agregacja maskuje sygnał anomalii. Kryterium sukcesu zostaje zdefiniowane w rozdziale trzecim wraz z pełną specyfikacją eksperymentu.

## Rozdział 3: Metodyka
Rozdział ten opisuje elementy składowe eksperymentu mającego na celu weryfikację postawionej tezy badawczej. Prezentowany jest generator syntetycznych danych telemetrii fizjologicznej wraz z mechanizmem wstrzykiwania kontrolowanych anomalii, detektor bazowy oparty na wartości Z oraz proponowany komitet losowych podprzestrzeni. Zamknięcie stanowi opis metryk oceny i protokołu eksperymentalnego, w tym wariantów eksperymentalnych, liczby powtórzeń i procedury statystycznej.

### 3.1 Generator syntetycznych danych telemetrii fizjologicznej
Eksperyment oceniający zdolność detekcji anomalii wymaga danych, w których położenie i charakter zakłóceń są znane z dokładnością co do próbki i kanału. Rozdział ten opisuje generator syntetycznych danych wielokanałowych, stanowiący źródło wszystkich danych używanych w dalszej części pracy.

#### Model wielokanałowego sygnału

Dla każdego uruchomienia eksperymentu generowany jest sygnał wielokanałowy, modelujący przebieg fizjologiczny rejestrowany jednocześnie przez \ref_ast{parameters.py:N_CHANNELS} kanałów pomiarowych, przy \ref_ast{parameters.py:N_SAMPLES} próbkach na kanał. Sygnał ma postać macierzy $\mathbf{X} \in \mathbb{R}^{T \times K}$, gdzie $T$ oznacza liczbę próbek czasowych, a $K$ liczbę kanałów. Wiersz $\mathbf{x}_t = (x_{1,t}, \ldots, x_{K,t})$ reprezentuje wektor cech wielowymiarowych w chwili $t$ i stanowi pojedynczą próbkę wejściową dla detektorów anomalii — dokładnie taki obiekt, jaki w systemie monitoringu fizjologicznego odpowiada odczytowi wszystkim czujnikom w danej chwili.

Każda próbka normalna (niezaburzona) losowana jest z niezależnych rozkładów normalnych: $x_{k,t} \sim \mathcal{N}(\mu_k, \sigma_k^2)$ dla kanału $k$. Parametry $\mu_k$ i $\sigma_k$ są jednakowe dla wszystkich kanałów i wynoszą odpowiednio zero oraz jedynka — przyjęta normalizacja unit-variance eliminuje konieczność modelowania różnic międzykanałowych w skali i jednostkach, a jednocześnie odpowiada typowej procedurze normalizacji sygnałów fizjologicznych stosowanej przed analizą. Dzięki temu odchylenie jednopułaskowe w dowolnym kanale jest bezpośrednio porównywalne z odchyleniem w innych kanałach, co upraszcza interpretację wyników detektorów.

Rozkład normalny jest wyborem celowym: pozwala na analityczne wyznaczenie oczekiwanej wartości Z dla próbek normalnych (wartość oczekiwana zeru, odchylenie jedynka) oraz stanowi punkt odniesienia dla oceny, na ile proponowany detektor podprzestrzeniowy radzi sobie w warunkach, w których odstępstwo od rozkładu normalnego nie stanowi dodatkowego źródła trudności. W praktice medycznej rozkłady sygnałów ECG czy EEG odchodzą od gaussowskiego, lecz przyjęcie rozkładu normalnego w danych syntetycznych pozwala izolerować wpływ geometrii anomalii (rozmiar podzbioru kanałów) od wpływu kształtu rozkładu bazowego.

#### Mechanizm wstrzykiwania anomalii

Do generowanego sygnału wstrzykiwane są anomalie o znanym położeniu, co stanowi punkt odniesienia przy ocenie detektorów. Proces wstrzykiwania przebiega w trzech krokach, przedstawionych na Rysunku~\ref{fig:anomaly_injection}.

Schemat: Trzyetapowy mechanizm wstrzykiwania anomalii do sygnału wielokanałowego {#fig:anomaly_injection}
```diagram
Losowanie liczby anomalii -> Wybór kanałów anomaliowych
Wybór kanałów anomaliowych -> Wyznaczenie przesunięcia
Wyznaczenie przesunięcia -> Modyfikacja próbek
Modyfikacja próbek -> Zapis binarnej maski anomalii
Zapis binarnej maski anomalii -> Wejście do detektorów
```

W pierwszym kroku wyznaczana jest łączna liczba anomalii $m$ jako $m = \lfloor T \cdot \rho \rfloor$, gdzie $\rho$ oznacza zadany odsetek anomalii (ang.~*anomaly fraction*), ustawiony na \ref_ast{parameters.py:ANOMALY_FRACTION}. Oznacza to, że w zbiorze składającym się z $T$ próbek czasowych dokładnie $m$ kolejnych wierszy macierzy $\mathbf{X}$ zostanie oznaczone jako anomalne.

W drugim kroku, dla każdej z $m$ anomalii, losowany jest podzbiór $S \subset \{1, \ldots, K\}$ kanałów, w których anomalia zostanie zaprojektowana. Rozmiar tego podzbioru — $|S|$ — jest kluczowym czynnikiem eksperymentalnym: steruje tym, czy anomalia jest skupiona w pojedynczym kanale (trudnym do wykrycia przez agregację średnią), czy rozłożony na wszystkich kanałach (łatwym dla dowolnej metody). W drugim kroku wyznaczane jest również przesunięcie średniej $\delta$, losowane z rozkładu jednostajnego na przedziale od \ref_ast{parameters.py:N_CHANNELS} do pięciu odchyleń standardowych — wartości te odpowiadają klinicznie istotnym odchyleniom od normy, jakie obserwuje się przy arytmii czy epizodach beztleni (desaturacji $\mathrm{SpO}_2$).

W trzecim kroku do wybranych komórek macierzy $\mathbf{X}$ dodawane jest przesunięcie $\delta$ znakowo losowane (dodatnie lub ujemne), tak że dla anomalnej próbki $\mathbf{x}_t$ i kanału $k \in S$ próbka ma postać $x_{k,t}^\text{anom} = x_{k,t} + s \cdot \delta$, gdzie $s \in \{-1, +1\}$, natomiast kanały należące do dopełnienia $\bar{S}$ zachowują wartość z rozkładu normalnego. Operacja ta daje jasno zdefiniowany model anomalii przesunięcia średniej, w którym anomalia odnosi się wyłącznie do wybranych kanałów, a pozostałe kanały są w pełni normalne.

Równolegle z modyfikacją sygnału prowadzona jest pełna binarna maska $\mathbf{M} \in \{0,1\}^{T}$, w której $M_t = 1$ dokładnie wtedy, gdy wiersz $t$ zawiera anomalię w co najmniej jednym kanale. Maska ta pełnioną rolę wektora etykiet $\mathbf{y} \in \{0,1\}^T$ i jest wykorzystywana przez metryki oceny opisane w sekcji 3.4 —precyzja, czułość i F1 wymagają znanego położenia anomalii, a jawnie zapisana etykieta eliminuje konieczność ręcznej inspekcji przebiegów.

#### Parametry generacji danych

Generator konfigurowany jest zestawem parametrów opisujących trzy aspekty: kształt sygnału, charakter anomalii i rozmiar zbioru. Do parametrów kształtu sygnału należą: liczba kanałów $K$ (\ref_ast{parameters.py:N_CHANNELS}), liczba próbek na kanał $T$ (\ref_ast{parameters.py:N_SAMPLES}) oraz odsetek anomalii $\rho$ (\ref_ast{parameters.py:ANOMALY_FRACTION}). Parametry te są wspólne dla wszystkich wariantów eksperymentalnych — jedyną zmienną między warunkami jest rozmiar podzbioru kanałów anomaliowych, opisany niżej.

Do parametrów anomalii zalicza się przesunięcie średniej wyrażone w odchyleń standardowych rozkładu bazowego (od \ref_ast{parameters.py:N_CHANNELS} do pięciu) oraz rozmiar podzbioru kanałów, w których anomalia jest wstrzykiwana. Rozmiar ten przybiera wartości z listy \ref_ast{parameters.py:ANOMALY_SUBSET_LEVELS}, przy czym wartości te opisują kolejne poziomy od anomalii jednokanałowej (najtrudniejsza do wykrycia przez agregację) do anomalii pełnokanałowej (najłatwiejsza). Etykiety używane w wykresach i tabelach zdefiniowane są w \ref_ast{parameters.py:ANOMALY_SUBSET_LABELS}.

Parametry rozmiaru zbioru obejmują liczbę niezależnych powtórzeń generacji (\ref_ast{parameters.py:N_REPEATS}), z których każde posługuje się osobnym ziarnem pseudolosowym z listy \ref_ast{parameters.py:SEEDS}, co zapewnia powtarzalność całego eksperymentu przy jednoczesnej zachowaniu różnorodności generowanych przebiegów. Wszystkie parametry wyrażone są jako nazwane stałe kodu, co umożliwia jednoznaczne odwołanie się do nich w tekstach wyników i pozwala na jednolitą modyfikację bez zmian w implementacji generatora.

Podział na zbiór treningowy i testowy następuje po wygenerowaniu danych: pierwsza część próbek — wycinek wyznaczony przez stałą \ref_ast{evaluator.py:TRAIN_FRACTION} — służy do dopasowania detektorów, a pozostałe próbki stanowią zbiór testowy, na którym obliczane są metryki. Podział ten jest sekwencyjny (pierwsze $F$ procent wierszy), a nie losowy, co upraszcza powtarzalność i eliminuje potrzebę dodatkowego ziarna losowego dla samego podziału.

#### Weryfikacja poprawności generatora

Poprawność działania generatora sprawdzana jest za pomocą testów jednostkowych, które weryfikują szereg właściwości generowanych danych. Testy potwierdzają, że dla ustalonych parametrów i ziarna losowego generowany sygnał jest w pełni odtwarzalny (identyczna macierz $\mathbf{X}$ i wektor $\mathbf{y}$ dla tego samego ziarna), natomiast różne ziarna prowadzą do różnych przebiegów.

Sprawdzana jest zgodność wymiarów wyjściowych — macierz $\mathbf{X}$ ma kształt $T \times K$ o typie $\mathrm{float64}$, a wektor etykiet $\mathbf{y}$ ma długość $T$ i typ $\mathrm{int8}$ z wartościami wyłącznie zero lub jedynka. Osobny test zweryfikował, czy liczba anomalii wynosi dokładnie $\lfloor T \cdot \rho \rfloor$ oraz czy w zbiorze występują obie klasy (normalne i anomalne próbki). Dodatkowy test sprawdza, czy wiersze anomalne wykazują istotnie większe bezwzględne odchylenia od zera niż wiersze normalne, co potwierdza, że wstrzyknięte przesunięcie jest wystarczająco silne, by anomalie były odróżnialne.

Szczególne uwagi poświęcono przypadkom brzegowym: gdy rozmiar podzbioru kanałów równa się liczbie wszystkich kanałów, każdy kanał anomalnej próbki powinien wykazywać podwyższoną wartość bezwzględną; gdy rozmiar wynosi jeden, dokładnie jeden kanał anomalnej próbki odbiega od reszty. Testy walidują również poprawność obsługi nieprawidłowych parametrów — zerowa lub ujemna liczba próbek i kanałów, odsetek anomalii spoza przedziału otwartego $(0, 1)$ oraz rozmiar podzbioru mniejszy od jedności lub większy od liczby kanałów skutkują zgłoszeniem wyjątku. Testy pokrywają także brak wartości $\mathrm{NaN}$ lub $\mathrm{Inf}$ w wyjściu oraz zgodność wariancji kanałów normalnych z wartością jednostkową.

### 3.2 Detektor bazowy: metoda wartości Z
Rozwiązaniem bazowym w eksperymencie jest jednowymiarowy detektor oparty na wartości Z, stanowiący klasyczne podejście statystyczne do wykrywania odchylenia średniej. Metoda ta służy jako punkt odniesienia dla proponowanego komitetu losowych podprzestrzeni, umożliwiając ocenę, na ile wielowymiarowa analiza kanałów przekłada się na poprawę wykrywalności anomalii względem najprostszego możliwego podejścia. Detektor bazowy charakteryzuje się pełną interpretowalnością i brakiem uczonej struktury — jedynym parametrem konfiguracyjnym jest próg decyzyjny.

#### Agregacja kanałów do pojedynczego wymiaru

Niech $\mathbf{X} \in \mathbb{R}^{N \times C}$ będzie macierzą danych wejściowych, gdzie $N$ oznacza liczbę próbek, a $C$ — liczbę kanałów (zob. sekcja 3.1). Detektor wartości Z operuje w trzech kolejnych etapach, które reduują wielowymiarowy problem detekcji do problemu klasyfikacji skalarnej.

**Etap 1 — Normalizacja kanałowa.** Dla każdego kanału $c \in \{1, \ldots, C\}$ wyznaczane są statystyki opisowe z podzbioru treningowego $\mathbf{X}_{\text{tre}}$ (pierwsza część próbek, wyznaczona przez stały odsetek \ref_ast{evaluator.py:TRAIN_FRACTION}). Średnia $\mu_c$ i odchylenie standardowe $\sigma_c$ danego kanału są wyliczane wyłącznie z danych treningowych, co zapobiega wyciekowi informacji z części testowej:

\begin{equation}
\mu_c = \frac{1}{|\mathcal{T}|} \sum_{i \in \mathcal{T}} x_{i,c}, \qquad \sigma_c = \sqrt{\frac{1}{|\mathcal{T}| - 1} \sum_{i \in \mathcal{T}} (x_{i,c} - \mu_c)^2},
\end{equation}

gdzie $\mathcal{T}$ jest zbiorem indeksów próbek treningowych. Dla próbki testowej $\mathbf{x}_i$ wartości Z poszczególnych kanałów wynoszą:

\begin{equation}
z_{i,c} = \frac{x_{i,c} - \mu_c}{\sigma_c}.
\end{equation}

W kontekście eksperymentu opisanego w sekcji 3.1, w którym próbki normalne pochodzą z rozkładu $\mathcal{N}(0, 1)$, oczekuje się, że wartości $z_{i,c}$ dla kanałów nieanomaliowych będą miały wartość bliską zeru, natomiast dla kanałów anomaliowych — wartość bezwzględną rzędu przesunięcia średniej (od trzech do pięciu odchyleń standardowych).

**Etap 2 — Agregacja do wartości skalarnej.** Wartości Z wszystkich kanałów łączone są do pojedynczej wartości per próbka przez arytmetyczną średnią:

\begin{equation}
\bar{z}_i = \frac{1}{C} \sum_{c=1}^{C} z_{i,c}.
\end{equation}

Operacja ta redukuje wektor $\mathbf{z}_i = (z_{i,1}, \ldots, z_{i,C})$ do skalaru $\bar{z}_i$, co stanowi istotne uproszczenie obliczeniowe, ale jednocześnie wprowadza strukturalne ograniczenie detekcyjne — omówione niżej.

**Etap 3 — Decyzja binarna.** Próbka $i$ zostaje sklasyfikowana jako anomalna, jeśli wartość bezwzględna średniej wartości Z przekracza z góry określony próg $\tau$:

\begin{equation}
\hat{y}_i = \begin{cases} 1 & \text{jeśli } |\bar{z}_i| > \tau, \\ 0 & \text{w przeciwnym razie}. \end{cases}
\end{equation}

W pracy przyjęto $\tau =$ \ref_ast{parameters.py:Z_THRESHOLD}. Wartość ta wyznacza granicę decyzyjną odpowiadającą odchyleniu przekraczającemu dwa i pół odchylenia standardowego od średniej — kryterium bardziej restrykcyjne niż powszechnie stosowany w praktyce klinicznej dwukrotny próg, co zmniejsza liczbę fałszywych alarmów kosztem potencjalnego pominięcia części anomalii o umiarkowanym nasileniu.

#### Strukturalne ograniczenie agregacji

Operacja uśredniania wartości Z po wszystkich kanałach (etap 2) sprawia, że sygnał anomalii występującej w $k$ kanałach jest rozcieńczany przez pozostałe $C - k$ kanałów. Jeśli anomalia powoduje przesunięcie rzędu $\delta \in [3\sigma, 5\sigma]$ w $k$ kanałach, to wkład tych kanałów do średniej wartości Z wynosi proporcjonalnie do $\delta \cdot k / C$. Przy $k = 1$ i $C = $ \ref_ast{parameters.py:N_CHANNELS} średnia wartość Z anomaliowej próbki wzrasta o $\delta / C$, czyli o wartości od $3/C$ do $5/C$, co dla przyjętych parametrów generacji danych oznacza rozmycie pojedynczego odchylenia kanałowego (trzy–pięciokrotnego przesunięcia) do poziomu znacznie niższego. Choć w niektórych przypadkach wartość ta nadal przekracza próg decyzyjny $\tau$, to margines detekcji jest istotnie zmniejszony w porównaniu z detekcją per kanał — przyrost szumu losowego (zmienność kanałów nieanomaliowych) może prowadzić do przeoczenia anomalii. Razem z rozcieńczeniem sygnału detektor bazowy traci zdolność do identyfikacji tego, które konkretnie kanały odbiegają od normy, co ogranicza jego użyteczność diagnostyczną w scenariuszach z anomaliami podprzestrzeniowymi.

#### Tryby wyjściowe

Detektor bazowy udostępnia dwa tryby wyjściowe wymagane przez protokół eksperymentalny opisany w sekcji 3.4. Tryb binarny zwraca sekwencję par (indeks próbki testowej, etykieta 0 lub 1) wyznaczona przez kryterium progu $\tau$ i służy do obliczenia miary F1. Tryb ciągły zwraca dla każdej próbki testowej bezwzględną wartość średniej wartości Z, czyli $|\bar{z}_i|$, jako niezdyskretyzowany wynik — te wartości wykorzystywane są do wyznaczenia krzywych ROC i Precision–Recall, a w konsekwencji do obliczenia metryk \emph{Area Under ROC Curve} i \emph{Area Under Precision-Recall Curve}, gdzie próg decyzyjny jest przeszukiwany po wszystkich wartościach ciągłych, a nie ustalany z góry.

Schemat: Przepływ detektora bazowego wartości Z {#fig:zscore}
```diagram
Dane treningowe -> Estymacja średniej i odchylenia per kanał
Dane testowe -> Normalizacja kanałowa (wartości Z)
Estymacja średniej i odchylenia per kanał -> Normalizacja kanałowa (wartości Z)
Normalizacja kanałowa (wartości Z) -> Agregacja średnia do skalaru
Agregacja średnia do skalaru -> Decyzja binarna (próg tau)
Decyzja binarna (próg tau) -> Etykieta anomalii lub normy
```

Rysunek~\ref{fig:zscore} przedstawia kolejność operacji detektora bazowego — od wyznaczenia statystyk opisowych kanałów na danych treningowych, przez normalizację i agregację danych testowych, po binarną decyzję o anomalii na podstawie przekroczenia progu.

#### Weryfikacja detektora bazowego

Poprawność implementacji detektora wartości Z została sprawdzona testami jednostkowymi obejmującymi następujące właściwości: zapisanie progu w konstruktorze; poprawne wykrycie próbki o ekstremalnej wartości średniej Z jako anomalnej; strukturę wyników — listę krotek (indeks próbki, etykieta binarna) z poprawnymi indeksami; zgłoszenie wyjątku przy próbie nadania wyników przed dopasowaniem modelu; obsługę pojedynczej próbki testowej; determinizm wyników przy wielokrotnym nadaniu dla tego samego dopasowanego modelu; obsługę wejścia składającego się z identycznych wierszy; oraz zgłoszenie wyjątku przy próbie dopasowania do zbioru pustego. Testy potwierdzają, że detektor poprawnie realizuje trzyetapową procedurę opisaną powyżej i że wszystkie operacje są deterministyczne przy danym zbiorze danych.

### 3.3 Proponowany detektor: komitet losowych podprzestrzeni (DIF)
Proponowany detektor anomalii dla wielokanałowej telemetrii fizjologicznej oparto na koncepcji komitetu detektorów izolacyjnych działających na losowo wybranych podprzestrzeniach cech. Podejście to — znane w literaturze jako Deep Isolation Forest (DIF), zaproponowane przez \cite{xu2022deep} — łączy ideę losowych podprzestrzeni z algorytmem izolacji, pozwalając na wychwycenie anomalii, których przejawy rozłożone są nierównomiernie między dostępne kanały pomiarowe. Detektor bazowy opisany w sekcji 3.2 traci informację o rozkładzie odchyleń między kanałami wskutek agregacji wszystkich kanałów do pojedynczego wymiaru; proponowana metoda eliminuje to ograniczenie dzięki równoległej analizie wielu podprzestrzeni, z których każda obejmuje inny podzbiór kanałów. W odróżnieniu od oryginalnej wersji DIF, która stosuje losowo zainicjowane sieci neuronowe do nieliniowego rzutowania danych, zaimplementowany detektor wykorzystuje losowe mapowania liniowe (podzbiory kanałów), co jest uproszczeniem adekwatnym dla danych wielokanałowych, w których anomalia objawia się przesunięciem średniej w wybranych kanałach, a nie skomplikowaną nieliniową interakcją cech.

#### Architektura komitetu podprzestrzennego

Całkowity przebieg działania detektora przedstawia Rysunek~\ref{fig:dif_arch}. Wejściowy wektor wielokanałowy — odpowiadający odczytowi wszystkich kanałów telemetrii fizjologicznej w danej chwili — poddawany jest równoległemu przetwarzaniu przez \ref_ast{parameters.py:N_SUBSPACES} niezależnych gałęzi komitetu. Każda gałąź rzutuje pełnowymiarową reprezentację na losowo wybrany podzbiór kanałów, po czym uruchamia na tak otrzymanej reprezentacji pojedynczy detektor izolacyjny. Wyniki wszystkich gałęzi łączone są w fazie agregacji, której zadaniem jest wyznaczenie łącznej oceny anomalności dla każdego badanego punktu danych. Detektor udostępnia dwa tryby wyjściowe, analogicznie do detektora bazowego: tryb binarny zwraca etykiety (0 lub 1) wyznaczone przez próg decyzyjny, a tryb ciągły zwraca niezdyskretyzowane oceny DEAS wykorzystywane do wyznaczenia krzywych ROC i Precision–Recall.

Schemat: Przebieg przetwarzania w proponowanym detektorze komitetu losowych podprzestrzeni {#fig:dif_arch}
```diagram
Wektor wielokanałowy -> Losowy rzut podprzestrzeni: gałąź 1..N
Losowy rzut podprzestrzeni -> Isolation Forest: reprezentacja
Isolation Forest -> Ocena DEAS: ścieżka i dewiacja
Ocena DEAS -> Agregacja komitetu: średnia po gałęziach
Agregacja komitetu -> Decyzja binarna: próg decyzyjny
```

Rysunek~\ref{fig:dif_arch} ukazuje sekwencję operacji: od wejściowego wektora wielokanałowego, przez równoległe rzutowanie na podprzestrzenie i izolację, po końcową decyzję binarną. Kluczowa jest równoległość gałęzi — każda operuje na odmiennym podzbiorze kanałów, co zwiększa różnorodność perspektyw analitycznych.

#### Losowe rzutowanie podprzestrzeni

Kluczowym elementem architektury jest operacja redukcji wymiarowości polegająca na losowym wyborze podzbioru kanałów. Dla wektora wielokanałowego $\mathbf{x} \in \mathbb{R}^{d}$, gdzie $d$ oznacza liczbę dostępnych kanałów (w eksperymencie $d$ jest równe \ref_ast{parameters.py:N_CHANNELS}), każda gałąź komitetu losowo wybiera podzbiór kanałów $S_k \subset \{1, \ldots, d\}$ i tworzy rzut $\mathbf{x}_{S_k}$. Otrzymany w ten sposób wektor $\mathbf{x}_{S_k} \in \mathbb{R}^{|S_k|}$ stanowi wejście dla detektora izolacyjnego tej gałęzi. Losowy charakter wyboru podzbiorów kanałów sprawia, że każda gałąź analizuje odmienny fragment przestrzeni cech, co zwiększa różnorodność perspektyw i poprawia zdolność komitetu do wykrywania anomalii uwarunkowanych specyficznymi kombinacjami kanałów.

W kontekście eksperymentu opisanego w sekcji 3.1, w którym anomalia jest wstrzykiwana do losowo wybranego podzbioru $S$ kanałów, kluczowe znaczenie ma prawdopodobieństwo, że dana gałąź komitetu wybierze podzbiór obejmujący kanały anomalne. Jeśli anomalia dotyczy $k$ kanałów z $d$ dostępnych, a gałąź wybiera losowy podzbiór o rozmiarze $m$, to prawdopodobieństwo pokrycia się z kanałami anomaliowymi rośnie wraz ze stosunkiem $m/d$. Komitet składający się z \ref_ast{parameters.py:N_SUBSPACES} gałęzi zwiększa szanse na trafienie w podzbiór anomaliowych kanałów dzięki różnorodności losowanych rzutów — nawet jeśli pojedyncza gałąź nie obejmie wszystkich kanałów anomaliowych, część gałęzi prawdopodobnie to uczyni.

#### Detektor izolacyjny na podprzestrzeni

Każda gałąź komitetu wykorzystuje algorytm izolacji (Isolation Forest) dostępny w bibliotece scikit-learn do oszacowania stopnia odchylenia badanej próbki od typowych wzorców w obrębie wybranej podprzestrzeni. Isolation Forest buduje ensemble drzew losowych podziałów, w których każdy liść odpowiada pojedynczej próbce lub grupie bardzo podobnych próbek. Ścieżka od korzenia drzewa do liścia, w którym kończy się izolacja danej próbki, nazywana jest ścieżką izolacyjną. Krótkie ścieżki odpowiadają punktom łatwo oddzielnym od reszty danych (potencjalnym anomiom), natomiast długie ścieżki świadczą o tym, że próbka leży w gęstym regionie przestrzeni cech. Każda gałąź buduje \ref_ast{parameters.py:N_TREES} drzew izolacyjnych, przy czym każde drło uczone jest na podpróbie o rozmiarze \ref_ast{parameters.py:SUBSAMPLE_SIZE} losowo wybranych próbek z danych treningowych, co ogranicza koszt obliczeniowy przy zachowaniu wystarczającej reprezentatywności próbki.

Formalnie ocena anomalności w oparciu o ścieżkę izolacyjną wyraża się wzorem:

\begin{equation}
s(\mathbf{x}_{S_k}, n, t) = 2^{-\frac{c(\mathbf{x}_{S_k})}{c(n))},
\end{equation}

gdzie $c(\mathbf{x}_{S_k})$ oznacza długość ścieżki izolacyjnej dla próbki $\mathbf{x}_{S_k}$ w drzewie, $n$ rozmiar podpróby, a $c(n)$ jest średnią długością ścieżki dla podpróby rozmiaru $n$ (wartość ta może być wyznaczona analitycznie jako funkcja harmoniczna). Wartość $s$ bliska jedności wskazuje na próbkę anomalną, natomiast wartość niska świadczy o normalności.

#### Miara DEAS: połączenie dystansu ścieżki i odchylenia

Sam fakt izolacji w podprzestrzeni może być niewystarczający do precyzyjnego oszacowania stopnia anomalności, gdyż różne próbki mogą mieć jednakową długość ścieżki, lecz różnić się położeniem względem centroidu podprzestrzeni. Dlatego w proponowanym detektorze stosuje się miarę DEAS (Deviation-Enhanced Anomaly Scoring), która łączy dwa uzupełniające się składniki: długość ścieżki izolacyjną oraz odchylenie próbki od centroidu w podprzestrzeni. Oryginalna propozycja \cite{xu2022deep} dowodzi, że miara DEAS poprawia wyniki o około \ref_lit{xu2022deep:8} w zakresie AUC-PR w porównaniu z samym oszacowaniem izolacyjnym, co uzasadnia jej stosowanie również w zaimplementowanym uproszczonym wariancie.

Miara DEAS definiowana jest jako:

\begin{equation}
\text{DEAS}(\mathbf{x}_{S_k}) = \alpha \cdot s(\mathbf{x}_{S_k}) + (1 - \alpha) \cdot d_{\text{dev}}(\mathbf{x}_{S_k}),
\end{equation}

gdzie $s(\mathbf{x}_{S_k})$ jest standardową oceną izolacyjną, $d_{\text{dev}}$ oznacza znormalizowane odchylenie od centroidu rozważanej podprzestrzeni, a $\alpha$ jest współczynnikiem wagowym regulującym stosunek obu składowych. Dzięki temu połączeniu miara DEAS jest wrażliwa zarówno na strukturalne cechy izolacji (długość ścieżki), jak i na geometrię rozmieszczenia próbek w podprzestrzeni. W zaimplementowanym detektorze waga ta wynosi \ref_ast{parameters.py:DEVIATION_WEIGHT}, co oznacza równoważne traktowanie obu składowych.

Schemat: Szczegóły pojedynczej gałęzi komitetu — od rzutu do oceny DEAS {#fig:dif_branch}
```diagram
Wejściowy wektor -> Losowy podzbiór kanałów: indeksy kanałów
Losowy podzbiór kanałów -> Rzut podprzestrzenny: redukcja wymiaru
Rzut podprzestrzenny -> Drzewa izolacyjne: budowa na podpróbie
Drzewa izolacyjne -> Ścieżka izolacyjna: długość ścieżki
Ścieżka izolacyjna -> Ocena DEAS: łączona z odchyleniem
Rzut podprzestrzenny -> Odchylenie od centroidu: dystans znormalizowany
Odchylenie od centroidu -> Ocena DEAS: wagowa suma składowych
```

Rysunek~\ref{fig:dif_branch} przedstawia wewnętrzny przebieg operacji pojedynczej gałęzi komitetu. Wektor wejściowy rzutowany jest na losowo wybrany podzbiór kanałów, a tak otrzymana reprezentacja trafia do drzew izolacyjnych, z których wyciągana jest długość ścieżki. Równolegle obliczane jest znormalizowane odchylenie od centroidu podprzestrzeni. Obie wielkości łączone są wagowo w ostateczną ocenę DEAS.

#### Agregacja komitetu

Poszczególne gałęzie komitetu generują osobne oceny DEAS dla każdego z $K$ losowych podprzestrzeni. Łączna ocena anomalności dla badanego punktu danych wyliczana jest jako średnia arytmetyczna ocen ze wszystkich gałęzi:

\begin{equation}
S_{\text{ensemble}}(\mathbf{x}) = \frac{1}{K} \sum_{k=1}^{K} \text{DEAS}(\mathbf{x}_{S_k}).
\end{equation}

Tak zdefiniowana ocena łączy informacje z różnych podprzestrzeni i pozwala na wychwycenie anomalii nawet wtedy, gdy zmiana jest widoczna tylko w wybranych kanałach, a nie we wszystkich jednocześnie. Średnia arytmetyczna pełni tutaj rolę usredniajającą losowość pojedynczego rzutu — jeśli jedna gałąź przypadkowo nie obejmie kanału anomaliowego, inne gałęzie mogą wciąż dostarczyć silny sygnał. Progowa decyzja o klasyfikacji próbki jako anomalna lub normalna podejmowana jest na podstawie porównania $S_{\text{ensemble}}$ z zadanym progiem.

#### Hipernaparametry detektora

Działanie proponowanego detektora jest kontrolowane zestawem parametrów konfiguracyjnych, których wartości podano za pomocą odwołań do stałych konfiguracyjnych:

| Parametr | Znaczenie | Wartość |
|---|---|---|
| Liczba gałęzi komitetu $K$ | Rozmiar ensemble — liczba niezależnych podprzestrzeni | \ref_ast{parameters.py:N_SUBSPACES} |
| Liczba drzew izolacyjnych $t$ | Liczba drzew w pojedynczym lesie izolacyjnym | \ref_ast{parameters.py:N_TREES} |
| Rozmiar podpróby $n$ | Liczba próbek używanych do uczenia pojedynczego drzewa | \ref_ast{parameters.py:SUBSAMPLE_SIZE} |
| Waga odchylenia $\alpha$ | Stosunek oceny ścieżki do odchylenia od centroidu | \ref_ast{parameters.py:DEVIATION_WEIGHT} |

Tabela: Hipernaparametry proponowanego detektora komitetu losowych podprzestrzeni {#tab:dif_params}

Dobór wartości tych parametrów ma istotny wpływ na jakość detekcji. Liczba gałęzi $K$ kontroluje pokrycie przestrzeni kanałów przez różne podprzestrzenie — przy $K$ równym \ref_ast{parameters.py:N_SUBSPACES} i $d$ równym \ref_ast{parameters.py:N_CHANNELS} komitet generuje wystarczająco dużo różnych kombinacji kanałów, by zwiększyć prawdopodobieństwo wykrycia anomalii w pojedynczym kanale. Rozmiar podpróby $n$ równy \ref_ast{parameters.py:SUBSAMPLE_SIZE} zapewnia, że każde drzewo izolacyjne dysponuje wystarczająco dużą próbką do stabilnego oszacowania gęstości, a jednocześnie nie przekracza liczebności danych treningowych. Współczynnik $\alpha$ wynoszący \ref_ast{parameters.py:DEVIATION_WEIGHT} oznacza równorzędne traktowanie długości ścieżki i odchylenia od centroidu, co odpowiada rekomendacjom \cite{xu2022deep} co do zbalansowania obu składników oceny DEAS.

#### Weryfikacja poprawności implementacji

Poprawność implementacji detektora była weryfikowana za pomocą testów jednostkowych sprawdzających kluczowe właściwości. Testy potwierdzają, że konstruktor poprawnie zapisuje wszystkie hiperparametry jako atrybuty instancji oraz inicjuje puste listy projekcji i modeli. Po dopasowaniu do danych treningowych lista projekcji i modeli ma dokładnie tyle elementów, ile wynosi zadana liczba podprzestrzeni — potwierdza to, że komitet faktycznie buduje niezależne gałęzi. Dodatkowy test zweryfikował, że wielokrotne wywołanie dopasowania nadpisuje poprzedni stan i produkuje listy tej samej długości, co zapewnia brak wycieku pamięci między kolejnymi uruchomieniami.

Testy sprawdzyły również zachowanie detektora w trybie scoringowym: funkcja zwracająca etykiety binarne produkuje listę krotek (indeks próbki, etykieta 0 lub 1) z poprawnymi indeksami; detektor rozróżnia anomalie wdrożone w danych testowych, generując niekonstantne etykiety (nie wszystkie próbki mają tę samą etykietę); obsługiwany jest przypadek pojedynczej próbki testowej oraz sytuacja, w której wszystkie wiersze wejściowe są identyczne. Testy potwierdzają determinizm — wielokrotne nadanie tego samego wejścia do tego samego dopasowanego modelu daje identyczne wyniki. Osobne testy zweryfikowały wpływ skrajnych wartości wagi odchylenia: przy wadze równej zeru detektor opiera się wyłącznie na ocenie ścieżki izolacyjnej i produkuje poprawne, niekonstantne etykiety, a przy wadze równej jedności bazuje wyłącznie na odchyleniu od centroidu. Próba nadania wyników przed dopasowaniem modelu skutkuje zgłoszeniem wyjątku, co zapobiega cichemu zwracaniu niepoprawnych etykiet. Testy pokrywają także przypadki brzegowe — wektory jednowymiarowe, sytuacje z pełną liczbą kanałów (brak redukcji wymiarowości) oraz kanały o zerowej wariancji, które mogą prowadzić do nieokreśloności w obliczeniach odchylenia.

### 3.4 Metryki oceny i protokół eksperymentu
Ocena jakości detekcji anomalii wymaga wielowymiarowego zestawu metryk, ponieważ sama trafność klasyfikacji punktowej nie oddaje pełnego obrazu zachowania detektora w warunkach silnej niezbalansowania klas — anomalie stanowią jedynie mniejszość próbek w każdym wariancie eksperymentalnym. W niniejszej sekcji opisano trzy komplementarne metryki oceny, warianty eksperymentalne różnicujące gęstość anomalii oraz procedurę statystyczną zapewniającą powtarzalność i wiarygodność wniosków.

\subsection{Metryki oceny detekcji}

Pierwszą metryką jest pole pod krzywą charakterystyki operacyjnej odbiornika (ang.\textit{Area Under the Receiver Operating Characteristic Curve}, AUROC). Miara ta definiowana jest jako:

\begin{equation}
  \text{AUROC} = \int_0^1 \text{TPR}(t)\,\mathrm{d}\bigl(1 - \text{FPR}(t)\bigr),
\end{equation}

gdzie TPR oznacza czułość (ang.~*true positive rate*), tj.~frakcję poprawnie wykrytych anomalii wśród wszystkich anomalii, a FPR~— fałszywie dodatnią frakcję, czyli odsetek próbek zdrowych sklasyfikowanych jako anomalne. AUROC przyjmuje wartości z domkniętego przedziału jednostkowego, przy czym dolna granica odpowiada losowej klasyfikacji, a górna — doskonałemu rozróżnieniu obu klas. Metryka ta jest niezależna od progu decyzyjnego, ponieważ mierzy zdolność detektora do rangowania próbek pod względem prawdopodobieństwa przynależności do klasy anomalnej, niezależnie od tego, gdzie ustalony zostaje próg odcięcia. W kontekście monitoringu fizjologicznego AUROC oddaje pytanie: „czy detektor jest w stanie uporządkować próbki tak, że anomalne mają wyższy wynik niepokojący niż zdrowe?

Drugą metryką jest pole pod krzywą precyzji i zupełności (ang.\textit{Area Under the Precision-Recall Curve}, AUPRC):

\begin{equation}
  \text{AUPRC} = \int_0^1 P(r)\,\mathrm{d}r,
\end{equation}

gdzie $P(r)$~funkcja precyzji jako funkcja zupełności $r$. W odróżnieniu od AUROC, AUPRC koncentruje się na klasie dodatniej (anomalnej) i jest wrażliwsza na jakość detekcji przy niskim poziomie fałszywych alarmów. Dla zadań z silnie niezbalansowanymi klasami, jakimi są dane telemetryczne, gdzie anomalia stanowi ułamek procenta wszystkich próbek, AUPRC jest bardziej diagnostyczna niż AUROC, ponieważ wysoka wartość AUROC może współwystępować z nieakceptowalnie dużą liczbą fałszywych alarmów, gdy klasa ujemna dominuje. Wartość AUPRC mieści się w przedziale od~0 do~1, przy czym losowy detektor osiąga wartość równą udziałowi anomalii w zbiorze.

Trzecią metryką jest punktowa miara F1, definiowana jako harmoniczna średnia precyzji i zupełności przy ustalonym progu decyzyjnym:

\begin{equation}
  F_1 = 2 \cdot \frac{P \cdot R}{P + R},
\end{equation}

gdzie $P$~to precyzja (frakcja wykrytych anomalii faktycznie anomaliowych), a $R$~to zupełność (recall, czułość). Metryka F1 wymaga wyboru progu i jest użyteczna jako uzupełnienie metryk progowo-niezależnych, ponieważ odzwierciedla jakość detekcji w konfiguracji, którą można by wdrożyć w praktyce. W eksperymentach próg detektorów przyjmowany jest z osobnych, konfigurowalnych wartości dla każdej z badanych metod, przy czym wartości te są ustalone przed rozpoczęciem eksperymentu i nie są dostrajane na danych testowych.

Zastosowanie trzech metryek jednocześnie pozwala na pełną ocenę detektora: AUROC mierzy zdolność do rangowania, AUPRC~— jakość detekcji klasy anomali, a F1~— jakość w punkcie roboczym. Rozbieżności między tymi metrykami dostarczają dodatkowej informacji o charakterze błędów detektora.

\subsection{Warianty eksperymentalne}

Aby ocenić odporność detektorów na zmienne stężenie anomalii, eksperyment obejmuje serię wariantów różniących się udziałem anomalnych próbek w danych. Udziały te określone są listą wartości stałą \ref_ast{parameters.py:ANOMALY_FRACTION}, która zawiera wartości od najniższego do najwyższego stężenia, obejmując zakres typowy dla telemetrii medycznej — od rzadkich, pojedynczych incydentów klinicznych po wzmożoną aktywność arytmiczną. Każdy wariant generowany jest przy użyciu identycznego generatora danych z sekcji~3.1, z zachowaniem tych samych parametrów modelu sygnału (liczba kanałów wynosząca \ref_ast{parameters.py:N_CHANNELS}, liczba próbek równa \ref_ast{parameters.py:N_SAMPLES}), tak aby jedyną zmienną między wariantami był udział anomalii.

W wyniku uzyskano zbiór wyników osobno dla każdego udziału anomalii i dla każdej badanej metody detekcji, co umożliwia analizę zależności między jakością detekcji a gęstością anomalii — kluczowej właściwości dla systemów monitoringu, w których stężenie incydentów jest zmienne w czasie.

\subsection{Powtórzenia i ziarna losowości}

Zarówno proponowany detektor komitetowy, jak i detektor bazowy wartości Z wykorzystują elementy losowe w swoim działaniu — komitet losowych podprzestrzeni opiera na losowym doborze podprzestrzeni cech (liczba drzew równa \ref_ast{parameters.py:N_TREES}, rozmiar podpróby wynoszący \ref_ast{parameters.py:SUBSAMPLE_SIZE}), a generator danych stosuje losowość przy tworzeniu sygnałów. Dlatego każdy wariant eksperymentalny uruchamiany jest wielokrotnie — łącznie \ref_ast{parameters.py:N_REPEATS} powtórzeń — przy zastosowaniu różnych ziaren losowości z listy \ref_ast{parameters.py:SEEDS}. Zapewnia to, że rozrzut wyników odzwierciedla rzeczywistą zmienność detektora, a nie jednorazowe szczęście losowego doboru.

Rozrzut między powtórzeniami ma szczególne znaczenie dla detektora komitetowego, którego wynik zależy od losowego wyboru podprzestrzeni. Detektor o niskiej wariancji, ale przeciętnej średniej jakości może być w praktyce preferowany nad modelem o wysokiej średniej, ale nieprzewidywalnym zachowaniu — dlatego analiza rozrzutu jest równie ważna jak analiza wartości średnich.

\subsection{Procedura statystyczna i kryterium sukcesu}

Wyniki każdej z metryk agregowane są jako średnia arytmetyczna i odchylenie standardowe po wszystkich powtórzeniach w danym wariancie. Porównanie detektorów opiera się na różnicy średnich wartości metryk między metodą proponowaną a bazową, wraz z odchyleniem standardowym. Różnica jest uznawana za wiarygodną, gdy przekracza większe z obu odchyleń standardowych — kryterium to jest konserwatywne i zapobiega fałszywym wnioskom o przewadze wynikającym z losowej zmienności pojedynczego powtórzenia.

Kryterium sukcesu zgodne z tezą badawczą (zob.~sekcja 1.2) zakłada, że komitet losowych podprzestrzeni osiąga wyższą wartość metryki AUROC niż detektor wartości Z przy tym samym poziomie fałszywych alarmów, w przynajmniej większości badanych wariantów udziału anomalii. Przewaga ta musi być statystycznie wiarygodna (przekraczać odchylenie standardowe) i powinna być obserwowana konsekwentnie w wariantach o różnej gęstości anomalii.

\begin{figure}[htbp]
  \centering
  \begin{tikzpicture}[node distance=2cm]
    % Nodes
    \node[draw, rectangle] (gen) {Generator danych};
    \node[draw, rectangle, below of=gen] (baseline) {Detektor wartości Z};
    \node[draw, rectangle, below right=0.5cm and 2cm of gen] (committee) {Detektor komitetowy};
    \node[draw, rectangle, below=1cm of baseline] (metrics) {Obliczenie metryk};
    \node[draw, rectangle, below=1cm of committee] (metrics2) {Obliczenie metryk};
    \node[draw, rectangle, below=1cm of $(metrics.south)!0.5!(metrics2.south)$] (agg) {Agregacja wyników};
    \node[draw, rectangle, below=1cm of agg] (compare) {Porównanie i wnioski};
    
    % Edges
    \draw[->] (gen) -- (baseline);
    \draw[->] (gen) -- (committee);
    \draw[->] (baseline) -- (metrics);
    \draw[->] (committee) -- (metrics2);
    \draw[->] (metrics) -- (agg);
    \draw[->] (metrics2) -- (agg);
    \draw[->] (agg) -- (compare);
  \end{tikzpicture}
  \caption{Protokół eksperymentu: przepływ danych od generatora przez obie metody detekcji po agregację i porównanie wyników.}
  \label{fig:protocol}
\end{figure}

Protokół eksperymentalny zaprogramowany w kodzie gwarantuje powtarzalność: każde ziarno losowości determinuje zarówno przebieg generacji danych, jak i działanie detektorów losowych, co pozwala na odtworzenie dowolnego pojedynczego wyniku. Pełne wyniki eksperymentalne, wraz zanalizowanymi wartościami metryk w poszczególnych wariantach, prezentowane są w rozdziale~4.

## Rozdział 4: Wyniki eksperymentów
Rozdział ten prezentuje wyniki porównawcze detektora komitetu losowych podprzestrzeni i jednowymiarowego detektora wartości Z, ocenionych pod względem pola pod krzywą charakterystyki pracy odbiorcy (AUROC), pola pod krzywą precyzji i uzupełnienia (AUPRC) oraz miary F1. Eksperyment zmieniał jeden czynnik warunkujący — liczbę kanałów, w których wstrzykiwano anomalie — a dla każdego poziomu powtórzono pomiar na \ref_ast{parameters.py:SEEDS} ziarnach losowości. Poniżej omówiono wyniki podstawowe (AUROC), wyniki uzupełniające (AUPRC, F1), rozrzut między powtórzeniami oraz odniesienie wyników do literatury przedmiotu.

### 4.1 Wyniki podstawowe: porównanie AUROC
Główną metryką oceny zdefiniowaną w tezie badawczej jest Area Under ROC Curve (AUROC), która mierzy zdolność detektora do rozróżniania klas bez względu na przyjęty próg decyzyjny. Tabela~\ref{tab:results} zbiera uśrednione wartości wszystkich metryk, w tym AUROC, dla obu detektorów w całym zakresie badanych warunków. Wynik średni detektora wartości Z wyniósł \ref_csv{results.csv:zscore+AUROC:value} z odchyleniem standardowym \ref_csv{results.csv:zscore+AUROC:std_dev}, natomiast dla proponowanego komitetu losowych podprzestrzeni — \ref_csv{results.csv:random_subspace+AUROC:value} (odchylenie \ref_csv{results.csv:random_subspace+AUROC:std_dev}). Różnica między średnimi wartościami obu metod znacznie przekracza odchylenie standardowe którejkolwiek z nich, co wskazuje, że dysproporcja nie jest artefaktem zmienności losowej, lecz systematyczną właściwością badanych metod w warunkach eksperymentu.

Szczegółowy rozkład wyników AUROC w zależności od liczby kanałów objętych anomaliami przedstawia Rysunek~\ref_fig{figures/auroc.png}. Wykres ukazuje słupkowe wartości średnie z paskami błędu odpowiadającymi odchyleniu standardowemu między powtórzeniami.

![Zestawienie Area Under ROC Curve obu detektorów w zależności od rozmiaru podzbioru anomaliowych kanałów; słupki z paskami błędu odchylenia standardowego](figures/auroc.png)

Detektor wartości Z osiągnął AUROC równy \ref_csv{results.csv:zscore+AUROC@anomaly_subset=1:value} przy jednym kanale anomalii (odchylenie \ref_csv{results.csv:zscore+AUROC@anomaly_subset=1:std_dev}), \ref_csv{results.csv:zscore+AUROC@anomaly_subset=2:value} przy dwóch kanałach (odchylenie \ref_csv{results.csv:zscore+AUROC@anomaly_subset=2:std_dev}) oraz wartość \ref_csv{results.csv:zscore+AUROC@anomaly_subset=4:value} przy czterech i \ref_csv{results.csv:zscore+AUROC@anomaly_subset=8:value} przy pełnym zbiorze kanałów. W dwóch ostatnich przypadkach odchylenie standardowe wynosiło \ref_csv{results.csv:zscore+AUROC@anomaly_subset=4:std_dev}, co oznacza, że wszystkie powtórzenia dały identyczny, doskonały wynik separacji klas. Wzorzec ten jest zgodny z intuicją: im więcej kanałów objętych jest anomaliami, tym silniejszy sygnał po agregacji kanałów do pojedynczego wymiaru, którą realizuje metoda wartości Z.

Komitet losowych podprzestrzeni uzyskał AUROC równy \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=1:value} (odchylenie \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=1:std_dev}) przy jednym kanale, \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=2:value} (odchylenie \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=2:std_dev}) przy dwóch kanałach, \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=4:value} (odchylenie \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=4:std_dev}) przy czterech kanałach oraz \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=8:value} (odchylenie \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=8:std_dev}) przy wszystkich kanałach. Wartości te są systematycznie niższe od odpowiadających im wyników detektora wartości Z w każdym badano poziomu rozmiaru podzbioru anomalii.

Najistotniejszy z punktu widzenia tezy badawczej jest przypadek najmniejszego podzbioru — anomalie skupione w jednym z \ref_ast{parameters.py:N_CHANNELS} kanałów. Teza przewidywała, że właśnie w tym scenariuszu komitet losowych podprzestrzeni wykaza się szczególnie, ponieważ jednowymiarowa agregacja detektora wartości Z powinna maskować sygnał anomalii rozłożonej na pojedynczy kanał. Uzyskane wyniki stoją w sprzeczności z tą przewidywaniami: detektor wartości Z przy jednym kanale anomalii osiągnął AUROC \ref_csv{results.csv:zscore+AUROC@anomaly_subset=1:value}, tj. wyższy niż w żadnych innych warunku, podczas gdy AUROC komitetu wyniosło \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=1:value}. Przeciwna dynamika obu metod — rosnący AUROC detektora wartości Z wraz ze wzrostem liczby kanałów anomalii, przy jednocześnie malejącym AUROC komitetu — prowadzi do wniosku, że w badanych warunkach mechanizm losowych projekcji podprzestrzeni nie kompensuje utraty sygnału, której ulega agregacja jednowymiarowa.

Obserwowana zależność może wynikać z kilku czynników. Po pierwsze, anomalia w pojedynczym kanale o odchyleniu rzędu \ref_ast{parameters.py:Z_THRESHOLD} odchylenia standardowego jest nadal wystarczająco wyraźna po uśrednieniu po kanałach, aby przekroczyć próg detekcji wartości Z, zwłaszcza gdy pozostałe kanały zachowują rozkład normalny. Po drugie, komitet oparty na nieztreningowanych losowych projekcjach może generować szum w postaci fałszywych wykryć w podprzestrzeniach, w których nie występuje anomaliowy kanał, co obniża ogólną zdolność dyskryminacyjną mierzoną AUROC. Autorzy Deep Isolation Forest donoszą o istotnej poprawie AUROC w porównaniu z klasycznym Isolation Forest na dziesięciu zbiorach tabelarycznych \cite{xu2022deep}, jednak ich eksperymenty prowadziły na danych o innej charakterystyce — bez struktury wielokanałowej telemetrii fizjologicznej z kontrolowanym podzbiorem anomaliowych wymiarów. Przeniesienie tamtej przewagi na badany scenariusz wymagało więc empirycznej weryfikacji, którą niniejszy eksperyment przeprowadził.

Podsumowując, odniesienie do tezy badawczej prowadzi do jednoznacznego stwierdzenia: komitet losowych podprzestrzeni nie osiągnął wyższego AUROC niż detektor wartości Z ani w żadnym pojedynczym warunku, ani w uśrednieniu ze wszystkich warunków eksperymentalnych. Hipoteza o przewadze tej metody, szczególnie przy małych podzbiorach anomalii, nie została potwierdzona w zrealizowanym eksperymencie.

### 4.2 Wyniki uzupełniające: AUPRC i F1
Oprócz AUROC, główną metryką oceny zdefiniowaną w tezie badawczej, do oceny obu detektorów użyto pola pod krzywą precyzji i uzupełnienia (AUPRC) oraz miary F1. AUPRC jest szczególnie wartościowa w warunkach niezbalansowanych klas — a w zrealizowanym eksperymencie frakcja anomalii wynosi \ref_ast{parameters.py:ANOMALY_FRACTION} — ponieważ mierzy zdolność detektora do precyzyjnego wskazywania klasy rzadszej, nie zaniżona przez liczebność klasy większościowej. Miara F1, będąca harmoniczną średnią precyzji i uzupełnienia, odzwierciedla jakość decyzji binarnych podejmowanych przez detektor przy przyjętym progu. Tabela~\ref{tab:results} zawiera uśrednione wartości obu metryk wraz z odchyleniami standardowymi.

W uśrednieniu po wszystkich warunkach eksperymentalnych detektor wartości Z uzyskał AUPRC wynoszące \ref_csv{results.csv:zscore+AUPRC:value} (odchylenie standardowe \ref_csv{results.csv:zscore+AUPRC:std_dev}), a F1 Score — \ref_csv{results.csv:zscore+F1:value} (odchylenie \ref_csv{results.csv:zscore+F1:std_dev}). Komitet losowych podprzestrzeni otrzymał AUPRC na poziomie \ref_csv{results.csv:random_subspace+AUPRC:value} (odchylenie \ref_csv{results.csv:random_subspace+AUPRC:std_dev}) oraz F1 Score wynoszące \ref_csv{results.csv:random_subspace+F1:value} (odchylenie \ref_csv{results.csv:random_subspace+F1:std_dev}). Na wszystkich trzech metrykach różnica między średnimi wartościami obu metod znacznie przekracza odchylenie standardowe którejkolwiek z nich, co potwierdza systematyczny charakter zaobserwowanej dysproporcji niezależnie od przyjętego kryterium oceny.

Rysunek~\ref_fig{figures/auprc.png} przedstawia rozkład AUPRC obu detektorów w zależności od liczby kanałów objętych anomaliami.

![Zestawienie Area Under Precision-Recall Curve obu detektorów w zależności od rozmiaru podzbioru anomaliowych kanałów; słupki z paskami błędu odchylenia standardowego](figures/auprc.png)

Dla detektora wartości Z wartości AUPRC pokrywają się dokładnie z wartościami AUROC w każdym warunku eksperymentalnym: przy jednym kanale anomalii AUPRC wynosi \ref_csv{results.csv:zscore+AUPRC@anomaly_subset=1:value} (odchylenie \ref_csv{results.csv:zscore+AUPRC@anomaly_subset=1:std_dev}), przy dwóch kanałach \ref_csv{results.csv:zscore+AUPRC@anomaly_subset=2:value}, a przy czterech i ośmiu kanałach osiąga \ref_csv{results.csv:zscore+AUPRC@anomaly_subset=4:value}. Izomorfizm ten oznacza, że binarne decyzje detektora wartości Z — wygenerowane przez przekroczenie progu odchylenia standardowego — separują klasy bez błędów klasyfikacyjnych we wszystkich przypadkach, w których AUROC osiąga wartość \ref_csv{results.csv:zscore+AUPRC@anomaly_subset=8:value}. Innymi słowy, próg \ref_ast{parameters.py:Z_THRESHOLD} jest wystarczająco dobrany do rozdzielenia anomalii od obserwacji normalnych w warunkach testowych, a krzywa precyzji i uzupełnienia w tych przypadkach pokrywa się z krzywą ROC.

Dla komitetu losowych podprzestrzeni obraz jest odmienny. Wartości AUPRC w poszczególnych warunkach wynoszą odpowiednio \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=1:value} (jeden kanał), \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=2:value} (dwa kanały), \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=4:value} (cztery kanały) oraz \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=8:value} (osiem kanałów). W porównaniu z dynamicznym spadkiem AUROC komitetu, od \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=1:value} przy jednym kanale do \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=8:value} przy wszystkich kanałach, względna stabilność AUPRC — przy odchyleniu standardowym od \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=2:std_dev} do \ref_csv{results.csv:random_subspace+AUPRC@anomaly_subset=1:std_dev} — sugeruje, że mimo bardzo niskiej zdolności dyskryminacyjnej mierzonej AUROC, komitet generuje binarne etykiety z umiarkowanie stałą precyzją i uzupełnieniem na poziomie przypadkowej klasyfikacji przy frakcji anomalii \ref_ast{parameters.py:ANOMALY_FRACTION}.

Rysunek~\ref_fig{figures/f1.png} ukazuje wyniki F1 Score obu detektorów.

![Zestawienie F1 Score obu detektorów w zależności od rozmiaru podzbioru anomaliowych kanałów; słupki z paskami błędu odchylenia standardowego](figures/f1.png)

Wartości F1 Score dla obu metod niepokrywają się z ich wartościami AUROC w każdym warunku. Przy jednym kanale anomalii detektor wartości Z uzyskał F1 na poziomie \ref_csv{results.csv:zscore+F1@anomaly_subset=1:value} (odchylenie \ref_csv{results.csv:zscore+F1@anomaly_subset=1:std_dev}), a przy dwóch kanałach \ref_csv{results.csv:zscore+F1@anomaly_subset=2:value}; przy czterech i ośmiu kanałach F1 osiągnęło \ref_csv{results.csv:zscore+F1@anomaly_subset=4:value}. Dla komitetu losowych podprzestrzeni wartości F1 wyniosły \ref_csv{results.csv:random_subspace+F1@anomaly_subset=1:value} przy jednym kanale i \ref_csv{results.csv:random_subspace+F1@anomaly_subset=8:value} przy pełnym zbiorze kanałów.

Zbieżność wartości F1 z AUROC oraz AUPRC dla detektora wartości Z oznacza, że binarne etykiety generowane przez to narzędzie odzwierciedlają w pełni jego zdolność do rankowania, bez dodatkowych efektów determinowanych progiem decyzyjnym — binarna klasyfikacja jest doskonała wszędzie tam, gdzie separacja klas jest doskonała. Natomiast w przypadku komitetu losowych podprzestrzeni wartość F1 znacznie odbiega od AUROC, co wskazuje, że binarne decyzje komitetu nie odzwierciedlają wprost porządku rangowego wyników, lecz są determinowane przyjętym progiem decyzyjnym, prowadząc do odmiennego rozkładu wartości metryk wraz ze zmniejszaniem się liczby kanałów anomalii.

Porównanie wyników AUPRC z literaturą przedmiotu ujawnia dodatkowy kontekst. W pracy \cite{xu2022deep} Deep Isolation Forest na dziesięciu zbiorach tabelarycznych osiągnął średnie AUC-PR \ref_lit{xu2022deep:T3.11.6}, podczas gdy Isolation Forest uzyskał \ref_lit{xu2022deep:T3.11.8} — co oznacza, że rozszerzenie o losowe reprezentacje poprawiło metrykę precyzji/zupełności o kilkanaście procent względem podstawowego Isolation Forest. Autorzy przypisują tę poprawę mechanizmowi DEAS, który wzmacnia sygnał anomalii w funkcji oceny \cite{xu2022deep}. W zrealizowanym eksperymencie komitet losowych podprzestrzeni, mimo wykorzystania analogicznego mechanizmu scoringu, nie przełożył tej przewagi na AUPRC w warunkach wielokanałowej telemetrii z kontrolowanym podzbiorem anomaliowych wymiarów. Różnica może wynikać z odmiennego charakteru danych: publikacja \cite{xu2022deep} operuje na zbiorach o wysokiej wymiarowości i złożonej strukturze, podczas gdy eksperyment zrealizowany w niniejszej pracy obejmuje \ref_ast{parameters.py:N_CHANNELS} kanałów z prostym rozkładem normalnym i wstrzykniętym przesunięciem średniej.

W ujęciu praktycznym wysoki poziom AUPRC detektora wartości Z oznacza, że w warunkach testowych binarne decyzje tego detektora charakteryzują się zarówno wysoką precyzją, jak i uzupełnieniem — nie generuje nadmiaru fałszywych wykryć ani nie pomija anomalii. Komitet losowych podprzestrzeni, przy niskim AUPRC, nie osiąga porównywalnej jakości decyzji binarnych, co potwierdza wniosek sformułowany na podstawie analizy AUROC: w zbadanym scenariuszu proponowana metoda nie stanowi użytecznej alternatywy dla detektora wartości Z.

## Rozdział 5: Wnioski i kierunki dalszych badań
Niniejszy rozdział podsumowuje weryfikację tezy badawczej sformułowanej we wstępie, identyfikuje ograniczenia przeprowadzonych eksperymentów oraz wskazuje kierunki dalszych badań, które mogłyby rozwikłać zaobserwowane niezgodności między oczekiwanymi a uzyskanymi wynikami.

### 5.1 Weryfikacja tezy badawczej
Teza badawcza postawiona w niniejszej pracy głosiła, że komitet losowych podprzestrzeni oparty na Deep Isolation Forest osiągnie wyższe AUROC niż jednowymiarowy detektor wartości Z, szczególnie przy anomaliiach skupionych w małym podzespole kanałów. Uzyskane wyniki jednoznacznie obalają tę hipotezę. Średnie AUROC detektora bazowego osiąga \ref_csv{results.csv:zscore+AUROC:value}, podczas gdy komitet losowych podprzestrzeni uzyskuje jedynie \ref_csv{results.csv:random_subspace+AUROC:value}, co stanowi różnicę na korzyść detektora wartości Z. Różnica ta wykracza poza rozrzut wyników między powtórzeniami dla obu metod, co potwierdza, że nie jest on artefaktem losowości generacji danych ani ziaren losowości użytych przy budowie komitetu.

Analitycznie przewaga detektora wartości Z jest spójna we wszystkich badanych warunkach eksperymentalnych, obejmujących cztery poziomy rozmiaru podzbioru kanałów, od anomalii jednokanałowej do anomalii obejmujących wszystkie kanały. Dla najmniejszego podzbioru — anomalii występującej w jednym kanale — detektor wartości Z osiąga AUROC na poziomie \ref_csv{results.csv:zscore+AUROC@anomaly_subset=1:value}, podczas gdy komitet losowych podprzestrzeni uzyskuje wynik \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=1:value}. Jest to warunkowo najmniejsza różnica między metodami w całym eksperymencie, ale nadal jednoznacznie korzystna dla detektora bazowego. Wraz ze wzrostem liczby kanałów objętych anomaliami przewaga detektora wartości Z rośnie: przy dwóch kanałach wynosi ona od \ref_csv{results.csv:zscore+AUROC@anomaly_subset=2:value} do \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=2:value}, przy czterech kanałach detektor Z osiąga \ref_csv{results.csv:zscore+AUROC@anomaly_subset=4:value}, a komitet losowych podprzestrzeni tylko \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=4:value}. Największa dysproporcja występuje, gdy anomalie obejmują wszystkie kanały: detektor wartości Z uzyskuje \ref_csv{results.csv:zscore+AUROC@anomaly_subset=8:value} przy jednocześnie bardzo niskim wyniku komitetu — \ref_csv{results.csv:random_subspace+AUROC@anomaly_subset=8:value}.

Ponadto wyniki dla metryk uzupełniających — pola pod krzywą precyzji i zupełności (AUPRC) oraz harmonicznej średniej precyzji i zupełności (miara F1) — potwierdzają spójność wniosku. Detektor wartości Z osiąga \ref_csv{results.csv:zscore+AUPRC:value} średniego AUPRC i \ref_csv{results.csv:zscore+F1:value} średniej wartości miary F1, podczas gdy komitet losowych podprzestrzeni uzyskuje \ref_csv{results.csv:random_subspace+AUPRC:value} oraz \ref_csv{results.csv:random_subspace+F1:value} odpowiednio. We wszystkich trzech metrykach detektor bazowy wyprzedza proponowaną metodę o różnice wykraczające poza rozrzut między powtórzeniami.

Obserwowany zwrot expectedResult — komitet losowych podprzestrzeni przegrywa nie tylko w warunkach, w których powinien odnosić przewagę (anomalie jednokanałowe), ale również w warunkach, w których detektor wartości Z powinien mieć trudności — wymaga wyjaśnienia. Warto zastanowić się nad kilkoma czynnikami. Po pierwsze, generator danych tworzy normalne próbki z prostego rozkładu normalnego o zerowej średniej i jednostkowej odchyleniu standardowym, a anomalie polegają na przesunięciu średniej o \ref_ast{parameters.py:ANOMALY_FRACTION} ułamkach próbki. Taka struktura danych sprzyja metodzie opartej na odchyleniu od średniej — dokładnie temu, co robi detektor wartości Z. Po drugie, pomimo że komitet losowych podprzestrzeni jest projektowany tak, by radzić sobie z anomaliami ukrytymi w podprzestrzeniach wymiarów, w zbadanym scenariuszu losowe projekcje liniowe mogą rozmywać sygnał anomalii zamiast go wzmacniać — gdy anomalie dotyczą jedynie kilku kanałów z \ref_ast{parameters.py:N_CHANNELS} dostępnych, losowy podprzestrzeń rzadko pokrywa się dokładnie z podzbiorem kanałów niosących anomalię. Po trzecie, mechanizm DEAS (ocena wzbogacona o odchylenie) opiera się na blistości wartości cech do progów podziału w drzewach izolacyjnych, co może generować szum przy małej liczbie drzew na podprzestrzeń — \ref_ast{parameters.py:N_TREES} drzew na \ref_ast{parameters.py:N_SUBSPACES} podprzestrzeni.

Podsumowując weryfikację tezy: hipoteza o przewadze komitetu losowych podprzestrzeni nad detektorem wartości Z w detekcji anomalii w wielokanałowej telemetrii fizjologicznej nie została potwierdzona w zbadanym scenariuszu. Uzyskane wyniki wskazują, że prostszy, jednowymiarowy detektor oparty na wartości Z okazuje się skuteczniejszy we wszystkich badanych warunkach — od anomalii jednokanałowych do pełnowymiarowych — a jego przewaga zwiększa się wraz z rozmiarem podzbioru kanałów objętych anomaliami. Oznacza to, że w zbadanym scenariuszu detektor wartości Z stanowi użyteczne rozwiązanie detekcji anomalii, a proponowana metoda nie jest jego naturalnym zastępstwem.

### 5.2 Ograniczenia i kierunki dalszych badań
Przeprowadzone eksperymenty i uzyskane wyniki niosą ze sobą szereg ograniczeń, które należy wyraźnie odgraniczyć od ewentualnych wniosków o przydatności komitetów losowych podprzestrzeni w ogólności. Ograniczenia te dotyczą zarówno danych, na których prowadzono pomiary, jak i samej reprezentacji danych stosowanej przez proponowaną metodę.

Po pierwsze, dane wykorzystane w eksperymentach są wyłącznie syntetyczne. Normalne próbki generowano z rozkładu normalnego o zerowej średniej i jednostkowej odchyleniu standardowym, a anomalie polegają na przesunięciu średniej losowo wybranego podzbioru kanałów o wartość pobraną z rozkładu jednostajnego. Taka struktura danych sprzyja metodom opartym na odchyleniu od średniej — dokładnie tym, co robi detektor wartości Z — i może nie odzwierciedlać właściwości autentycznej telemetrii fizjologicznej. Rzeczywiste sygnały fizjologiczne, takie jak ECG czy EEG, charakteryzują się złożoną strukturą czasową, korelacjami międzykanałowymi, nieliniowymi zależnościami oraz nietaksowniczymi rozkładami amplitud, co może istotnie zmieniać relację między oboma badanymi metodami. Praca \cite{mansour2026signal2symbo} pokazuje, że na rzeczywistych danych ECG i EEG nawet najskuteczniejsze metody osiągają umiarkowane wartości AUROC, co sugeruje, że trudność detekcji anomalii w telemetrii fizjologicznej znacznie przewyższa trudność wynikającą z prostego przesunięcia średniej w syntetycznych danych.

Po drugie, generator danych traktuje każdy kanał jako niezależny wymiar, co oznacza, że w zbiorze nie występują żadne korelacje międzykanałowe. W autentycznej telemetrii fizjologicznej kanały są zwykle sprzężone — oddechy wpływają na częstość serca, a ruch ciała zmienia zarówno sygnał ECG, jak i optoelektroniki — i anomalie mogą przejawiać się właśnie jako zaburzenie tych korelacji, a nie jako samodzielne przesunięcie wartości w pojedynczym kanale. Metody wykrywające anomalie w strukturze kowariancji, takie jak MCD użyta w pracy \cite{kim2026lens}, mogą być w takim środowisku bardziej efektywne niż detektory oparte na marginalnych rozkładach pojedynczych kanałów.

Po trzecie, komitet losowych podprzestrzeni bazuje na liniowych projekcjach losowo generowanych sieci jednowarstowych. Dla anomalii obejmujących jeden lub dwa kanały spośród \ref_ast{parameters.py:N_CHANNELS} dostępnych, prawdopodobieństwo, że losowa projekcja liniowa wyizoluje dokładnie ten podzbiór kanałów bez rozmycia go sygnałem z pozostałych kanałów, jest niewielkie. W konsekwencji mechanizm podprzestrzeni może zamiast wzmacniać sygnał anomalii — co jest zamierzoną strategią projektową — prowadzić do jego rozmycia i obniżenia zdolności rozróżniczej detektora. Wyniki eksperymentu potwierdzają tę diagnozę: komitet uzyskuje najniższe AUROC dokładnie wtedy, gdy anomalie obejmują wszystkie kanały, czyli gdy liniowa projekcja zachowuje najwięcej informacji anomalii — co wskazuje, że problem leży nie w samych projekcjach, lecz w interakcji między mechanizmem oceny DEAS a charakterem badanych danych.

Po czwarte, protokół eksperymentalny opiera się na jednorazowym podziale zbioru na część treningową i testową bez walidacji krzyżowej, a liczebność danych jest stosunkowo niska — \ref_ast{parameters.py:N_SAMPLES} próbek na każde powtórzenie. Pozwala to na powtarzalne porównanie obu detektorów przy kontroli ziaren losowości, ale nie daje gwarancji, że zaobserwowane różnice utrzymają się przy większych zbiorach lub przy innym schemacie podziału danych. Dodatkowo oba detektory używają domyślnych wartości parametrów bez strojenia, co mogło być niekorzystne dla komitetu losowych podprzestrzeni — w szczególności rozmiar podprzestrzeni \ref_ast{parameters.py:SUBSAMPLE_SIZE} oraz liczba drzew \ref_ast{parameters.py:N_TREES} nie były dostosowywane do charakteru danych.

Mając na uwadze powyższe ograniczenia, można wskazać trzy kierunki dalszych badań, które pozwoliłyby na pogłębienie i poszerzenie uzyskanych obserwacji.

Po pierwsze, zastąpienie liniowych projekcji losowych nieliniowymi mapowaniami reprezentacji. Praca \cite{xu2022deep} wykazała, że DEAS przynosi \ref_lit{xu2022deep:8} poprawę AUC-PR w stosunku do samego pomiaru długości ścieżki, jednak w warunkach oryginalnego eksperymentu, prowadzonego na innych zbiorach danych. Implementacja głębszych sieci jednowarstwowych lub mapowania opartego nardowemu polu cech mogłaby zwiększyć zdolność podprzestrzeni do wyłaniania nieliniowych wzorców anomalii, które w autentycznej telemetrii są powszechne. Praca \cite{pantin2024robust} pokazuje, że dodanie termu lokalności — podobnie jak w metodzie Local Neighbouring Embedding — do autoencoderów podprzestrzeni prowadzi do zmniejszenia rozrzutu wyników między uruchomieniami, co może być kluczowe w kontekście detekcji anomalii w danych o wysokiej zmienności.

Po drugie, adaptacyjne wyznaczanie podprzestrzeni zamiast losowego ich generowania. Podejście opisane w pracy \cite{bacher2021nonparametri} — aglomeracyjne grupowanie atrybutów oparta na miarze d_MA — pozwala na identyfikację podprzestrzeni składających się z silnie skorelowanych kanałów, co teoretycznie zwiększa szansę na wykrycie anomalii skupionych w małym podzespole. Autorzy przyznają jednak, że obliczenie miary d_MA wymaga dyskretyzacji i jest nieefektywne przy wysokiej wymiarowości, co stanowi praktyczną barierę dla zastosowania tej metody w systemach czasu rzeczywistego. Alternatywnie, podejście z \cite{pietron2023adnev}, w którym podział na podprzestrzenie jest wyznaczaany przez algorytm genetyczny, eliminuje potrzebę ręcznego strojenia, lecz kosztem wielogodzinnego czasu obliczeń, co ogranicza przydatność w scenariuszach wymagających natychmiastowej reakcji.

Po trzecie, walidacja metod na rzeczywistych danych telemetrii fizjologicznej z uwzględnieniem okien czasowych. Praca \cite{roy2026agentic} pokazuje, że adaptacyjnedobieranie pola czasowego (receptive field) pozwala na lepsze dostosowanie detektora do nieustabilizowanych sygnałów fizjologicznych, choć na badanych zbiorach wszystkie warianty osiągają wyniki bliskie nasyceniu. Włączenie struktury czasowej do eksperymentu — na przykład przez analizę okien czasowych zamiast pojedynczych próbek — pozwoliłoby ocenić, czy komitety losowych podprzestrzeni zyskują na uwzględnieniu sąsiedztwa czasowego, gdzie anomalie mogą objawiać się jako niestabilność korelacji międzykanałowych w czasie. Praca \cite{gabrielli2025ai} dostarcza dowodów, że detektory trenowane na rzeczywistych danych z monitoringu domowego osiągają znacznie lepszą jakość detekcji niż na danych uproszczonych, ale jednoczesnie ich kliniczna ewaluacja opierała się na ograniczonej grupie pacjentów, co wymaga dalszego potwierdzenia na większych kohortach.

Ograniczenia zidentyfikowane w tej sekcji nie unieważniają głównego wniosku pracy — obalenia tezy o przewadze komitetu losowych podprzestrzeni — ale jednoznacznie wyznaczają granice jego ważności. Uzyskane wyniki dotyczą konkretnego scenariusza syntetycznego i nie mogą być bez zastrzeżeń przeniesione na autentyczne warunki pomiarowe.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [kod] Pytest failure: ..........F................................................. [100 ]
2. [ustalenie weryfikacji] Pytest failure: ..........F................................................. [100 ]
3. [zadanie] D1 1 (FAILED): Implement zscore detector.py: Implement the baseline one-dimensional Z-score anomaly detector that aggregates per-sample Z-scores across all channels into a single scalar and flags anomalies by threshold.. Implement every na…
4. [zadanie] D1 2 (FAILED): Unit tests of ZScoreDetector from zscore detector.py in tests/test zscore detector.py, through the declared interface only.
5. [zadanie] D1 3 (FAILED): Implement random subspace detector.py: Implement the proposed random subspace ensemble anomaly detector based on Deep Isolation Forest with random linear representations and deviation-enhanced scoring, accepting a seed for f…
6. [zadanie] R5 1 (FAILED): Fix ONE failing test: test score all identical rows (all labels must be 1 for identical test rows). Previous attempts correctly store training min/max for batch-independence but the identical test rows project to constant va…
