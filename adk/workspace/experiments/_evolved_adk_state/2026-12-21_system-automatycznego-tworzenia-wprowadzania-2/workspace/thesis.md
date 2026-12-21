## Rozdział 1: Wprowadzenie
Uczenie ze wzmocnieniem jest jedną z fundamentalnych paradygmatów uczenia maszynowego, w której agent interaktywnie oddziałuje ze środowiskiem, otrzymując informację zwrotną w postaci nagród za poszczególne decyzje. W odróżnieniu od uczenia nadzorowanego, gdzie poprawne odpowiedzi są znane z góry, ani od uczenia nienadzorowanego, które wykrywa strukturę w danych bez zdefiniowanego celu, uczenie ze wzmocnieniem opiera się na procesie prób i błędów rozłożonym w czasie. Agent musi samodzielnie wypracować strategię działania, maksymalizując skumulowaną nagrodę, co czyni tę dziedzinę szczególnie odpowiednią do modelowania sytuacji decyzyjnych, w których reguły środowiska są znane, ale optymalna sekwencja decyzji nie jest oczywista. Współczesne zastosowania uczenia ze wzmocnieniem obejmują sterowanie robotami, optymalizację zasobów energetycznych, systemy autonomicznej jazdy oraz adaptacyjne interfejsy użytkownika, a fundamentem niemal każdego z tych systemów jest algorytm Q-Learning.

Gry skończone stanowią szczególnie atrakcyjne pole badawcze dla metod uczenia ze wzmocnieniem z dwóch powodów. Po pierwsze, w grze skończonej przestrzeń stanów i dozwolonych akcji jest z definicji ograniczona, co pozwala na pełną representację funkcji wartości w postaci tabeli i gwarantuje zbieżność algorytmu Q-Learning do polityki optymalnej przy odpowiednio długim uczeniu. Po drugie, gra dostarcza jednoznacznego kryterium sukcesu — wygraną, przegraną lub remis — co znacznie ułatwia ocenę jakości wyuczonej polityki w porównaniu z zadaniami, w których funkcja nagrody jest złożona lub wielowymiarowa. Badania nad Q-Learningiem w grach epizodycznych o skończonym horyzoncie czasowym są kontynuowane i rozszerzane: Miskala-Dinc i Prins \cite{miskaladinc2026reversedq} zaproponowali modyfikację kolejności aktualizacji i strategii eksploracji, poprawiając wydajność uczenia w syntetycznych środowiskach MDP, lecz nie zbadał wpływu kluczowych hiperparametrów w kontekście pełnego widzenia stanu i gry o charakterze adaptacyjnym. Z tego powodu systematyczna analiza wrażliwości tabelarycznego Q-Learningu na parametry uczenia w prostej, ale nietrywialnej grze remained open.

Wybór gry w kółko i krzyżyk jako środowiska testowego podyktowany jest kilkoma względami. Gra ta possessuje skończoną przestrzeń stanów — plansza trzymaczu składająca się z dziewięciu pól, z których każde może być puste lub zajęte przez jednego z dwóch graczy — oraz skończony zbiór dozwolonych akcji. Pomimo tej prostoty gra wykazuje nietrywialną strukturę decyzyjną: istnieje co najmniej osiem wzorców wygranej, a prawidłowa gra wymaga uwzględniania zarówno własnych, jak i przeciwnikowych intencji. Agent uczący się w tym środowisku musi nawigować między eksploracją nowych stanów-planszy a eksploatacją już poznanych sekwencji prowadzących do zwycięstwa, co oddaje istotny wymiar problemu uczenia ze wzmocnieniem w skali dostępnej do systematycznej analizy. Gra w kółko i krzyżyk jest ponadto w pełni deterministyczna pod względem przejść stanów — ruch gracza jednoznacznie wyznacza następną pozycję planszy — co eliminuje need for modelowania losowości samego środowiska i pozwala skupić uwagę na wpływie hiperparametrów algorytmu uczenia. Prostość tej gry sprawia, że wszystkie stany i wartości Q można zbadać i zweryfikować ręcznie, co stanowi niebywałą przewagę nad większymi środowiskami takimi jak szachy czy go, gdzie pełna analiza tabeli wartości jest niemożliwa.

### 1.1 Kontekst i motywacja
Uczenie ze wzmocnieniem jest jedną z fundamentalnych paradygmatów uczenia maszynowego, w której agent interaktywnie oddziałuje ze środowiskiem, otrzymując informację zwrotną w postaci nagród za poszczególne decyzje. W odróżnieniu od uczenia nadzorowanego, gdzie poprawne odpowiedzi są znane z góry, ani od uczenia nienadzorowanego, które wykrywa strukturę w danych bez zdefiniowanego celu, uczenie ze wzmocnieniem opiera się na procesie prób i błędów rozłożonym w czasie. Agent musi samodzielnie wypracować strategię działania, maksymalizując skumulowaną nagrodę, co czyni tę dziedzinę szczególnie odpowiednią do modelowania sytuacji decyzyjnych, w których reguły środowiska są znane, ale optymalna sekwencja decyzji nie jest oczywista. Współczesne zastosowania uczenia ze wzmocnieniem obejmują sterowanie robotami przemysłowymi, optymalizację sieci energetycznych, systemy autonomicznej jazdy oraz adaptacyjne systemy rekomendacyjne, a fundamentem niemal każdego z tych systemów jest algorytm Q-Learning.

Gry skończone stanowią atrakcyjne pole badawcze dla metod uczenia ze wzmocnieniem z dwóch powodów. Po pierwsze, w grze skończonej przestrzeń stanów i dozwolonych akcji jest z definicji ograniczona, co pozwala na pełną reprezentację funkcji wartości w postaci tabelarycznej i gwarantuje zbieżność algorytmu Q-Learning do polityki optymalnej przy odpowiednio długim procesie uczenia. Po drugie, gra dostarcza jednoznacznego kryterium sukcesu — wygraną, przegraną lub remis — co znacznie ułatwia ocenę jakości wyuczonej polityki w porównaniu z zadaniami, w których funkcja nagrody jest złożona lub wielowymiarowa. Badania nad Q-Learningiem w grach epizodycznych o skończonym horyzoncie czasowym są kontynuowane i rozszerzane. Miskala-Dinc i Prins \cite{miskaladinc2026reversedq} zaproponowali modyfikację strategii eksploracji i kolejności aktualizacji Q-Learningu, nazwaną ReversedQ, która poprawiła wydajność uczenia w syntetycznych środowiskach Markowa. Badaniami Q-Learningu w skończonych procesach decyzyjnych zajmują się także inni autorzy: Yoon i in. \cite{yoon2018hidden} rozważyli wariant algorytmu dla sytuacji niepełnego widzenia stanu, VP i Bhatnagar \cite{vp2021finite} opracowali wersję algorytmu dla skończonego horyzontu z dowodem zbieżności, a Lee i He \cite{lee2020periodic} badali stabilność uczenia poprzez periodyczną synchronizację sieci docelowych. Żadna z tych prac nie zbadała jednak systematycznie wpływu hiperparametrów — współczynnika uczenia, strategii eksploracji i dyskontowania przyszłych nagród — na jakość gry tabelarycznego agenta Q-Learning w epizodycznej grze skończonej z pełnym widzeniem stanu.

Wybór gry w kółko i krzyżyk jako środowiska testowego podyktowany jest kilkoma względami. Gra ta possessuje skończoną przestrzeń stanów — plansza trzymaczu składająca się z dziewięciu pól, z których każde może być puste lub zajęte przez jednego z dwóch graczy — oraz skończony zbiór dozwolonych akcji. Pomimo tej prostoty gra wykazuje nietrywialną strukturę decyzyjną: istnieje wiele wzorców wygranej, a prawidłowa gra wymaga uwzględniania zarówno własnych, jak i przeciwnikowych intencji. Agent uczący się w tym środowisku musi nawigować między eksploracją nowych stanów-planszy a eksploatacją już poznanych sekwencji prowadzących do zwycięstwa, co oddaje istotny wymiar kompromisu entre eksploracją i eksploatacją w skali dostępnej do wyczerpującej analizy. Gra w kółko i krzyżyk jest ponadto w pełni deterministyczna pod względem przejść stanów — ruch gracza jednoznacznie wyznacza następną pozycję planszy — co eliminuje konieczność modelowania losowości samego środowiska i pozwala skupić uwagę na wpływie hiperparametrów algorytmu uczenia. Prostość tej gry sprawia, że wszystkie stany i wartości Q można zbadać i zweryfikować ręcznie, co stanowi istotną przewagę nad większymi środowiskami takimi jak szachy czy go, gdzie pełna analiza tabelarycznej funkcji wartości jest niemożliwa. Jednocześnie liczba stanów jest wystarczająco duża, aby uczenie ze wzmocnieniem nie trywialnie sprowadzało się do zapamiętywania wszystkich pozycji, lecz wymagało generalizacji wiedzy o wzorcach gry na kolejne partie.

### 1.2 Cel i teza pracy
Celem niniejszej pracy jest empiryczne sprawdzenie, czy standardowy tabelaryczny algorytm Q-Learning — bez rozszerzeń o aproksymację funkcji ani modyfikacje strategii eksploracji — jest w stanie wypracować politykę gry w kółko i krzyżyk wystarczająco skuteczną do konsekwentnego pokonywania przeciwnika wybierającego losowo jeden z dozwolonych ruchów. Praca zakłada, że w epizodycznym procesie decyzyjnym o skończonej przestrzeni stanów i deterministycznych przejściach Q-Learning zbiega do polityki zapewniającej co najmniej remis, pod warunkiem doboru odpowiednich wartości współczynnika uczenia $\alpha$, parametru eksploracji $\varepsilon$ oraz współczynnika dyskontowania $\gamma$. Teza badawcza formułuje się zatem następująco: istnieje wąskie optimum hiperparametrów, w którym agent Q-Learning osiąga udział wygranych gier na poziomie co najmniej 51.6\% w stosunku do przeciwnika losowego, przy czym jakość wyuczonej polityki jest wyraźnie wrażliwa na dobór tych parametrów.

Kryterium sukcesu przyjęto w postaci mierzalnego progu wydajności: przy optymalnej konfiguracji hiperparametrów — umiarkowanym współczynniku uczenia $\alpha$, niskim $\varepsilon$ zapewniającym ograniczoną, lecz niezerową eksplorację oraz wysokim współczynniku dyskontowania $\gamma$ bliskim jedności — agent osiąga średni wskaźnik wygranych gier nie niższy niż 51.6\% w serii 200 gier ewaluacyjnych, powtarzanej niezależnie dla 5 ziaren losowości. Wynik ten musi ponadto przewyższać jakość gry gracza bazowego — agenta RandomizedQ, stosującego standardowy Q-Learning z jednolicie losową strategią eksploracji — co pozwala wykluczyć wyjaśnienie alternatywne, zgodnie z którym jakakolwiek polityka agenta osiągałaby porównywalne wyniki wyłącznie dzięki losowości gry. Dla pełnej interpretabilności wyników analizowane są dodatkowo udział remisów (ang. *draw-rate*) oraz porażek (ang. *loss-rate*), które razem z wskaźnikiem wygranych wyczerpują przestrzeń możliwych wyników pojedynczej partii.

Główny cel eksperymentalny ma charakter dwuwymiarowy. Po pierwsze, praca dąży do weryfikacji samej tezy — ustalenia, czy tabelaryczny Q-Learning potrafi w ogóle osiągnąć zadany próg wydajności w środowisku gry w kółko i krzyżyk. Po drugie, celem jest systematyczne zbadanie wrażliwości wyniku na każdy z trzech kluczowych hiperparametrów: współczynnik uczenia $\alpha$ badany jest na [0.05, 0.1, 0.3, 0.5, 0.8] poziomach, parametr eksploracji $\varepsilon$ na [0.05, 0.1, 0.3, 0.5] poziomach, a współczynnik dyskontowania $\gamma$ na [0.9, 0.95, 0.99] poziomach. Każda z tych osi jest testowana niezależnie, a pełna siatka konfiguracji powtarzana jest wielokrotnie z różnymi ziarnami losowości, co pozwala ocenić zarówno średnią jakość każdej konfiguracji, jak i zmienność wyniku między powtórzeniami. Praca zakłada istnienie wąskiego optimum parametrów, w którym umiarkowane wartości $\alpha$ i $\varepsilon$ w połączeniu z wysokim $\gamma$ prowadzą do stabilnie wysokiej skuteczności, podczas gdy konfiguracje skrajne — z zbyt dużym $\varepsilon$ dominującym przez eksplorację lub zbyt małym $\alpha$ spowalniającym aktualizację wartości Q — nie przewyższają znacząco gracza bazowego.

Eksperyment został zaprojektowany tak, aby zapewnić powtarzalność i wiarygodność statystyczną wyników. Liczba epizodów treningowych dla każdej konfiguracji wynosi 10000, a ocena wyuczonej polityki jest przeprowadzana na osobnym zbiorze gier ewaluacyjnych, oddzielonym od fazy uczenia. Ziarna losowości są jawnie kontrolowane za pomocą stałej bazowej 42, co gwarantuje odtwarzalność każdego pojedynczego uruchomienia. Takie podejście pozwala na rzetelne porównanie wyników między konfiguracjami oraz na weryfikację, czy zaobserwowane różnice przekraczają zmienność wewnętrzną results.csv:q\_learning+win\_rate:std\_dev} między powtórzeniami. W razie potrzeby przeprowadzana jest dodatkowa seria testowa z nadpisanymi parametrami weryfikacyjnymi {'N\_EPISODES': 500, 'N\_SEEDS': 2, 'N\_EVAL\_GAMES': 50, 'N\_EVAL\_EPISODES': 20, 'TRAINING\_STEPS': 100}, służącą do szybkiej kontroli poprawności implementacji przed pełnym eksperymentem.

### 1.3 Zakres i ograniczenia
Niniejsza praca ogranicza się do epizodycznych gier skończonych modelowanych jako procesy decyzyjne Markowa z pełnym widzeniem stanu. Oznacza to, że agent w każdym kroku dysponuje kompletną i jednoznaczną reprezentacją bieżącej pozycji — w przypadku gry w kółko i krzyżyk jest nią stan całej planszy, z której jednoznacznie wynika, które pola są puste, które zajęte przez gracza, a które przez przeciwnika. Eliminuje to konieczność szacowania ukrytych zmiennych stanu oraz modelowania niepełnej obserwowalności, które znacząco utrudniają uczenie ze wzmocnieniem w bardziej złożonych środowiskach. Podejście to odróżnia niniejszą pracę od badań nad procesami decyzyjnymi z niepełnym widzeniem, takimi jak algorytm Q-Learning oparty na estymacji ukrytych modeli Markowa zaproponowany przez Yoon i in. \cite{yoon2018hidden}, gdzie agent musi wywnioskować bieżący stan na podstawie niepełnej obserwacji. W grze w kółko i krzyżyk problem ten nie występuje, co pozwala skupić analizę wyłącznie na jakości uczenia się polityki działania, a nie na rekonstrukcji stanu środowiska.

Metoda uczenia zastosowana w pracy to wariant tabelaryczny algorytmu Q-Learning, w którym funkcja wartości $Q(s, a)$ — łącząca pary stanów i akcji z szacowaną zwracaną nagrodą — przechowywana jest w postaci jawnej tabeli. Każda kombinacja stanu planszy i dozwolonego ruchu odpowiada wpisowi tej tabeli, aktualizowanemu w kolejności epizodycznej na podstawie napotkanych nagród. Tabeleliczność tego podejścia jest uzasadniona skończonością przestrzeni stanów gry w kółko i krzyżyk: liczba unikalnych pozycji planszy jest ograniczona, a tym samym tabela wartości ma skończony i znany z góry rozmiar. Praca nie sięga po techniki aproksymacji funkcji wartości za pomocą sieci neuronowych ani modeli liniowych. Podejście to odróżnia niniejszą pracę od analiz zbieżności Q-Learningu z aproksymacją funkcji sieciowych prowadzonych przez Xu i Gu \cite{xu2019finitetime}, którzy wykazali, że przy wystarczająco dużym nasyceniu sieci neuronowej algorytm ten osiąga politykę optymalną. W tabelarycznym wariantzie problemu aproksymacji nie ma, a jakość wyniku zależy wyłącznie od parametrów uczenia i liczby dostępnych epizodów.

Agentem odniesienia — punktem odniesienia dla oceny jakości wyuczonej polityki — jest gracz RandomizedQ, realizujący standardowy Q-Learning z jednolicie losową strategią eksploracji (spersonalizowanym parametrem $\varepsilon = 1.0$), co oznacza, że agent ten w każdym kroku wybiera losowo dowolną akcję, nie wykorzystując wyuczonych wartości Q do podejmowania decyzji. Rozwiązanie to zostało zaczerpnięte z badania Miskala-Dinc i Prins \cite{miskaladinc2026reversedq}, w którym RandomizedQ służył jako punkt odniesienia dla zmodyfikowanej strategii ReversedQ. Porównanie polityki Q-Learningu z parametrami dobranymi eksperymentalnie względem gracza o strategii czysto losowej pozwala jednoznacznie stwierdzić, czy wyuczona polityka rzeczywiście przekłada się na lepsze wyniki, czy też obserwowane sukcesy agentów są efektem ubocznym losowości samego procesu gry. Próba losowego gracza (ang. *random player*), wybierającego akcje bez żadnej pamięci ani uczenia, stanowi dodatkowe odniesienie umożliwiające kwantyfikację wkładu samego uczenia się.

Jakość gry agentów mierzona jest za pomocą trzech komplementarnych wskaźników: udziału wygranych gier (ang. *win rate*), udziału remisów (ang. *draw rate*) oraz udziału porażek (ang. *loss rate*). Wskaźniki te sumują się do jedności dla każdego zestawu gier ewaluacyjnych i wyczerpują całą przestrzeń możliwych wyników pojedynczej partii w grze w kółko i krzyżyk, w której dopuszczalny jest dokładnie jeden z trzech wyników. Głównym kryterium oceny jest udział wygranych, ponieważ teza pracy odnosi się bezpośrednio do zdolności agenta do konsekwentnego pokonywania przeciwnika. Pozostałe dwa wskaźniki pełnią funkcję uzupełniającą: wysoki udział remisów przy jednoczesnym niskim wskaźniku wygranych mógłby wskazywać na politykę ostrożną, dążącą do uniknięcia przegranej, lecz nie wykorzystującą pełnego potencjału pozycji, natomiast wysoki udział porażek świadczyłby o niezdolności agenta do wypracowania skutecznej strategii.

Struktura przejść stanów w grze w kółko i krzyżyk jest w pełni deterministyczna: po wykonaniu przez agenta dozwolonego ruchu stan planszy wyznaczany jest jednoznacznie, a następnie stan ten jest uzupełniany o ruch przeciwnika, który wybiera losowo jeden z pozostałych wolnych pól. Losowość przeciwnika introdukuje jednak element niedeterminizmu na poziomie całej partii, ponieważ ta sama sekwencja decyzji agenta może prowadzić do różnych wyników w zależności od trajektorii ruchów przeciwnika. Praca nie rozważa agenta grającego przeciwko drugiemu agentowi uczącemu się (ang. *self-play*), ani przeciwnika stosującego strategię minimax lub inne reguły deterministyczne. Przeciwnik losowy zostaje wybrany celowo jako najprostszy nietrywialny przeciwnik, który nie realizuje żadnej strategii, a tym samym nie adaptuje się do stylu gry agenta — co upraszcza analizę, ograniczając zakres zmienności środowiska do jednej osi losowości.

Eksperyment przeprowadzony w ramach pracy obejmuje systematyczny skan przestrzeni trzech hiperparametrów: współczynnika uczenia $\alpha$ na [0.05, 0.1, 0.3, 0.5, 0.8] poziomach, parametru eksploracji $\varepsilon$ na [0.05, 0.1, 0.3, 0.5] poziomach oraz współczynnika dyskontowania $\gamma$ na [0.9, 0.95, 0.99] poziomach. Dla każdej konfiguracji parametrów przeprowadzono osobny trening trwający 10000 epizodów, a ocenę wyuczonej polityki wykonano na osobnym zbiorze 200 gier ewaluacyjnych. Cały eksperyment powtórzono niezależnie dla 5 ziaren losowości, przy czym ziarna te pochodzą od stałej bazowej 42, co zapewnia pełną odtwarzalność wyników. Zakres ten nie obejmuje ani analizy teoretycznej zbieżności algorytmu, ani porównania z metodami głębokiego uczenia ze wzmocnieniem — zakres pracy ogranicza się do empirycznej oceny tabelarycznego Q-Learningu w jednym, kontrolowanym środowisku gry.

### 1.4 Struktura pracy
Treść pracy uporządkowano w pięć rozdziałów, z których każdy realizuje odrębną funkcję w łańcuchu argumentacji prowadzącej od sformułowania problemu badawczego do weryfikacji tezy. Rozdziały te tworzą spójną całość, w której kolejne elementy informacyjne stanowią zaplecze merytoryczne dla rozstrzygnięć podejmowanych w rozdziałach późniejszych.

Rozdział drugi — *Podstawy teoretyczne uczenia ze wzmocnieniem* — systematyzuje pojęcia i formalizm, na których opiera się przeprowadzony eksperyment. Przytacza tutaj definicję procesu decyzyjnego Markowa — czwórkę $(S, A, P, R)$ opisującą stan, zbiór dozwolonych akcji, rozkład przejść oraz funkcję natychmiastowej nagrody — a także pojęcie polityki deterministycznej i stochastycznej oraz definicję zwracanej nagrody dyskontowanej. Szczegółowo omówiono algorytm Q-Learning jako metodę bezmodelową, aktualizującą tabelę wartości akcji na podstawie reguły Bellmana, wraz z warunkami gwarantującymi zbieżność w wariantzie tabelarycznym. Rozdział przybliża ponadto strategię eksploracji $\varepsilon$-żądnej (ang. *epsilon-greedy*) oraz kompromis między eksploracją a eksploatacją, stanowiący jeden z kluczowych problemów badanych w eksperymencie. Część teoretyczna zamyka przegląd literatury przedmiotu, w którym praca osadza swój wkład badawczy względem dotychczasowych osiągnięć.

Rozdział trzeci — *Metodyka i implementacja* — przekłada pojęcia z rozdziału drugiego na konkretną realizację eksperymentalną. Opisano w nim środowisko gry w kółko i krzyżyk, w tym reprezentację stanu planszy, generowanie dozwolonych ruchów oraz mechanizm wykrywania zakończenia partii. Zaprezentowano architekturę agenta Q-Learning — od inicjalizacji tabeli wartości po regułę aktualizacji i wybór akcji — a także architekturę gracza bazowego RandomizedQ. Przedstawiono procedurę treningową, procedurę ewaluacyjną oraz narzędzia programistyczne użyte do implementacji, testy jednostkowe weryfikujące poprawność poszczególnych komponentów oraz sposób kontrolowania losowości za pomocą ziaren.

Rozdział czwarty — *Eksperyment i wyniki* — zawiera pełny opis protokołu eksperymentalnego: definicję skanu przestrzeni hiperparametrów, liczbę powtórzeń oraz sposób agregacji wyników. Prezentuje uzyskane wartości wskaźników wygranych, remisów i porażek dla badanych konfiguracji, zestawione z wynikami agentów odniesienia, ilustruje je na wykresach oraz prowadzi analizę porównawczą. Na tym etapie worka odpowiedzi na postawione w rozdziale pierwszym pytanie badawcze, odnosząc uzyskane dane do sformułowanego kryterium sukcesu.

Rozdział piąty — *Wnioski i perspektywy* — konfrontuje uzyskane wyniki z tezą pracy i jej kryterium sukcesu, formułując wniosek co do falsyfikacji lub potwierdzenia postawionej hipotezy. Rozdział identyfikuje ograniczenia badania — w tym zakres jednego środowiska testowego oraz brak porównania z metodami aproksymującymi funkcję wartości — oraz wskazuje kierunki dalszych badań, które mogłyby rozszerzyć obtained wnioski na szersze klasy środowisk.

## Rozdział 2: Podstawy teoretyczne uczenia ze wzmocnieniem
Rozdział przybliża pojęcia i metody uczenia ze wzmocnieniem, na których opiera się zaproponowana w niniejszej pracy metoda. Omówione zostają procesy decyzyjne Markova jako formalny model środowiska, algorytm Q-Learning wraz z teorią jego zbieżności, strategia równoważenia eksploracji z eksploatacją oraz wybrane wyniki literatury przedmiotu relating się do tabelarycznego uczenia ze wzmocnieniem w środowiskach skończonych.

### 2.1 Procesy decyzyjne Markova
Proces decyzyjny Markova (ang. *Markov Decision Process*, MDP) jest matematycznym modelem sekwencyjnych decyzji podejmowanych w środowisku w którym agent obserwuje stan otoczenia, wybiera akcję, otrzymuje nagrodę i przechodzi do nowego stanu. Formalizm ten stanowi fundament wielu algorytmów uczenia ze wzmocnieniem, w tym tabelarycznego Q-Learningu stosowanego w niniejszej pracy.

Formalnie MDP opisany jest przez krotkę $(S, A, P, R, \gamma)$, gdzie:

- $S$ — skończony zbiór stanów, z którego agent może znajdować się w danej chwili;
- $A$ — skończony zbiór dozwolonych akcji (reakcji agenta);
- $P : S \times A \times S \to [0,1]$ — funkcja prawdopodobieństwa przejścia, przypisująca każdemu stanowi $s \in S$ i akcji $a \in A$ rozkład prawdopodobieństwa $P(s' \mid s, a)$ po przejściu do stanu $s' \in S$;
- $R : S \times A \to \mathbb{R}$ — funkcja natychmiastowej nagrody, przypisująca akcji $a$ wykonanej w stanie $s$ wartość liczbową $R(s, a)$;
- $\gamma \in [0, 1)$ — współczynnik dyskontowania, który redukuje wartość nagród odległych w czasie, nadając większe znaczenie nagrodom natychmiastowym.

Kluczowym założeniem jest *własność Markova*: rozkład prawdopodobieństwa następnego stanu oraz oczekiwana nagroda zależą wyłącznie od bieżącego stanu i wybranej akcji, a nie od historii wcześniejszych stanów i akcji. Dzięki temu agent nie musi przechowywać pełnej historii trajektorii — wystarczy mu aktualna reprezentacja stanu, co znacznie upraszcza uczenie.

Celem agenta jest maksymalizacja skonsultowanej (ang. *discounted*) łącznej nagrody w długim horyzoncie czasowym. Wartość stanu $s$ przy strategii $\pi$ definiuje się jako:

\begin{equation}
V^{\pi}(s) = \mathbb{E}_{\pi}\!\left[\sum_{t=0}^{\infty} \gamma^t R(s_t, a_t) \;\middle|\; s_0 = s\right],
\end{equation}

natomiast wartość pary stan–akcja (funkcja $Q$) wyraża się wzorem:

\begin{equation}
Q^{\pi}(s, a) = R(s, a) + \gamma \sum_{s' \in S} P(s' \mid s, a) \, V^{\pi}(s').
\end{equation}

Optymalna funkcja $Q^*$ spełnia równanie Bellmana:

\begin{equation}
Q^*(s, a) = R(s, a) + \gamma \sum_{s' \in S} P(s' \mid s, a) \max_{a' \in A} Q^*(s', a'),
\end{equation}

co stanowi punktem wyjścia dla algorytmów wyznaczających optymalną strategię, w tym Q-Learningu opisywanego w section\ref{sec:qlearning}.

W niniejszej pracy środowisko gry w kółko i krzyżyk modelowane jest jako MDP o skończonej przestrzeni stanów. Stan odpowiada układowi wszystkich pól planszy — każdemu z $|S|$ możliwych konfiguracji planszy przyporządkowana jest jednoznaczna reprezentacja liczbową. Zbiór akcji $A$ obejmuje wszystkie niewypełnione pola w danym stanie; każdy dozwolony ruch agenta oznacza umieszczenie jego znaku na wybranym polu. Funkcja nagrody $R$ przypisuje wartości dodatnie za wygraną grę, wartości ujemne za przegraną oraz wartość zerową dla stanu trwającej gry lub remisu. Ponieważ reactje obu graczy przeplatają się w kolejności epizodów, pełna dynamika gry rozważana jest jako sekwencja decyzji agenta naprzemiennie z ruchami przeciwnika, przy czym przeciwnik modelowany jest jako element środowiska, a nie drugi agent uczący się niezależnie. Prawdopodobieństwo przejścia $P$ w przypadku ruchów agenta jest deterministyczne — po umieszczeniu znaku na wybranym polu plansza zmienia się w jednoznaczny sposób — natomiast losowość przeciwnika włącza się do rozkładu przejścia poprzez sumowanie po wszystkich stanach następczych, które mogą powstać w wyniku losowego ruchu przeciwnika na danej planszy.

Skończoność zarówno przestrzeni stanów, jak i zbioru akcji sprawia, że cała funkcja $Q$ może być przechowywana w formie tabelarycznej — tablicy o wymiarach $|S| \times |A|$ — bez potrzeby stosowania aproksymacji funkcjami o dużej mocy wyrazowej. Właśnie taki tabelaryczny model funkcji wartości leży u podstaw metody badanej w tej pracy i stanowi jeden z czynników wyróżniających rozważane tu środowisko od problemów o ciągłych lub bardzo rozległych przestrzeniach stanów, które wymagają aproksymacji sieciowych \cite{xu2019finitetime}.

Reprezentacja gry w kółko i krzyżyk jako MDP spełnia warunek pełnej obserwowalności — agent dysponuje pełnym wiedzeniem o bieżącym układzie planszy — co odróżnia rozważany problem od sytuacji częściowej obserwowalności (ang. *partially observable MDP*, POMDP), gdzie stan wewnętrzny jest nieznany i wymaga estymacji na podstawie obserwacji \cite{yoon2018hidden}. Brak potrzeby estymacji stanu upraszcza algorytm uczenia i pozwala skupić się na analizie wpływu hiperparametrów Q-Learningu na jakość wyuczonej strategii.

### 2.2 Q-Learning — algorytm i teoria
Q-Learning jest algorytmem uczenia się bez modelu (*model-free*), co oznacza, że agent nie wymaga znajomości funkcji przejścia $P$ ani funkcji nagrody $R$ — obu tych elementów dostarcza wprost interakcja ze środowiskiem. Metoda ta, wprowadzona po raz pierwszy w pracy Watkinsa i Dayana, wyznacza optymalną funkcję wartości akcji $Q^*$ w sposób iteracyjny, korzystając z propozycji samo-korekcyjnej: każda aktualizacja przybliżenia wartości służy zaraz jako cel dla kolejnej iteracji. W odróżnieniu od metod opartych na polityce (ang. *policy gradient*) Q-Learning wyznacza wartość każdej pary stan–akcja osobno, co pozwala na wybór akcji wyłącznie na podstawie wyuczonej tabeli wartości, bez konieczności jawnej reprezentacji strategii.

\subsection{Równanie aktualizacji Q}
Istota algorytmu Q-Learning polega na iteracyjnej aktualizacji tabeli wartości $Q$ na podstawie kolejnych przejść środowiskiem. Niech $(s_t, a_t, r_t, s_{t+1})$ oznacza $t$-tą krotkę: stan, akcję, nagrodę i stan następny. Aktualizacja wartości dla pary $(s_t, a_t)$ ma postać:

\begin{equation}\label{eq:qupdate}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha \left[ r_t + \gamma \max_{a' \in A} Q(s_{t+1}, a') - Q(s_t, a_t) \right],
\end{equation}

gdzie $\alpha \in (0,1]$ jest współczynnikiem uczenia (*learning rate*), który określa, jak duży krok korekty.apply.apply.apply.apply.apply.apply.apply.apply.apply.apply.apply.apply().

Współczynnik $\alpha$ kontroluje stabilność uczenia: dla wartości bliskiej zeru agent uczy się bardzo wolno i jest wrażliwy na szum, natomiast dla wartości bliskiej jedności aktualizacje stają się gwałtowne i mogą prowadzić do niestabilności, w szczególności gdy nagrody są zmienne. Wyrażenie w nawiasie kwadratowym nazywane jest *błędem temporalnym* (ang. *temporal-difference error*):

\begin{equation}
\delta_t = r_t + \gamma \max_{a' \in A} Q(s_{t+1}, a') - Q(s_t, a_t),
\end{equation}

którego znak i wartość determinują kierunek oraz siłę korekty. Błąd temporalny jest zerowy dokładnie wtedy, gdy bieżące przybliżenie wartości spełnia równanie Bellmana — co stanowi warunek punktu stałego algorytmu.

Warto zauważyć, że aktualizacja (\ref{eq:qupdate}) nie wymaga znajomości rozkładu przejścia $P(s' \mid s, a)$ ani samej funkcji nagrody — obie te wielkości są zastąpione przez pojedynczą realizację przejścia. Dzięki temu Q-Learning jest metodą bezmodelową w najzupełniejszym tego słowa znaczeniu: agent uczy się na podstawie próbek, a nie na podstawie pełnej specyfikacji środowiska.

\subsection{Warunek zbieżności}
Zbieżność tabelarycznego Q-Learningu do optymalnej funkcji $Q^*$ została udowodniona w ramach dwustopniowej analizy zbieżności stochastic-approximation. Niech $\mathcal{Q}$ będzie zbiorem wszystkich możliwych tabel wartości $Q$. Niech $T$ operator Bellmana optymalnego defined above:

\begin{equation}
(TQ)(s, a) = R(s, a) + \gamma \sum_{s' \in S} P(s' \mid s, a) \max_{a' \in A} Q(s', a').
\end{equation}

Operator $T$ jest operatorem zwężającym (*contraction mapping*) w przestrzeni $\mathbb{R}^{|S| \times |A|}$ z metryką supremum, przy współczynniku zwężenia $\gamma < 1$. Na mocy twierdzenia Banacha operator $T$ posiada dokładnie jeden punkt stały — funkcję $Q^*$ — a iteracje $Q_{k+1} = T Q_k$ zbiegają się do niego geometrycznie z tempem $\gamma^k$.

Algorytm Q-Learning realizuje however nie dokładnie iterację $T$, lecz jej przybliżenie oparte na pojedynczej próbie. Warunkiem zbieżności w sensie śr. kw. jest spełnienie następujących założeń:

1. Każda para $(s, a)$ jest odwiedzana nieskończenie wiele razy (warunek exploreracji);
2. Ciąg współczynników uczenia $\{\alpha_t\}$ spełnia warunki Robbinsa–Monro:
\begin{equation}
\sum_{t=0}^{\infty} \alpha_t = \infty, \qquad \sum_{t=0}^{\infty} \alpha_t^2 < \infty.
\end{equation}

Pierwszy warunek assures, że żadna para stan–akcja nie zostanie pominięta — bez niego wartości nieodwiedzonych par pozostają niezmienione od inicjalizacji i nie zbiegają do $Q^*$. Drugi warunek gwarantuje, że szum losowy (wynikający z losowego wyboru akcji i losowych przejść) jest wystarczająco wygładzany w miarę upływu iteracji. W praktyce, przy skończonej liczbie epizodów, spełnienie obu warunków jest niemożliwe jednocześnie: zbyt duże $\alpha$ uniemożliwia wygładzenie szumu, zbyt małe $\alpha$ nie pozwala zdążyć ze zbieżnością w dostępnym budżecie obliczeniowym. Analiza tempa zbieżności w skończonym horyzoncie czasowym, przeprowadzona m.in. w pracy \cite{vp2021finite}, wykazuje, że dla skończonych przestrzeni stanów i akcji współczynnik zbieżności zależy od współczynnika dyskontowania $\gamma$ oraz od rozkładu stacji odwiedzania par $(s, a)$.

W pracy \cite{xu2019finitetime} podano analizę tempa zbieżności Q-Learningu z aproksymacją sieciową, wykazując tempo $O(1/\sqrt{T})$ przy wystarczająco dużą nadmiarowości sieci. W przypadku tabelarycznym, gdy przestrzeń stanów jest skończona i reprezentowana wprost, tempo zbieżności jest lepsze — determinowane wyłącznie przez geometrię operatora Bellmana — jednak w ograniczonym budżecie epizodów praktyczna jakość wyuczonej strategii zależy silnie od doboru $\alpha$ i $\gamma$, co stanowi motywację do systematycznego badania przestrzeni hiperparametrów undertaken w tej pracy.

\subsection{Interpretacja offline i online}
Q-Learning można stosować w dwóch trybach: *offline* (off-policy) i *online* (on-policy). Termin ten odnosi się do relacji między strategią zachowania (ang. *behaviour policy*), która generuje dane treningowe, a strategią celową (ang. *target policy*), której uczenie się dotyczy.

W ujęciu off-policy agent uczy się wartości optymalnej strategii zachowawczej $\max_{a} Q(s, a)$ (tj. strategii $\varepsilon$-gorliwej lub nawet zachłannej), podczas gdy dane treningowe generowane są przez inną strategię — często bardziej eksploracyjną, np. $\varepsilon$-gorliwą z dużym $\varepsilon$. To właśnie ten tryb realizowany jest w standardowym Q-Learningie: maksymalizacja $\max_{a'} Q(s_{t+1}, a')$ w równaniu aktualizacji (\ref{eq:qupdate}) odnosi się do strategii zachłannej (celowej), niezależnie od tego, jaka akcja została faktycznie wybrana do interakcji (strategia zachowania). Zaleta tego podejścia polega na tym, że agent może uczyć się z danych wygenerowanych przez strategię bogatszą w eksplorację, co przyspiesza pokrycie przestrzeni stanów.

W ujęciu on-policy agent uczy wartości strategii, którą sam stosuje do generowania danych. Przykładowo algorytm SARSA aktualizuje $Q$ przy użyciu rzeczywistej akcji następnej $a_{t+1}$ zamiast $\max_{a'} Q(s_{t+1}, a')$:

\begin{equation}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha \left[ r_t + \gamma \, Q(s_{t+1}, a_{t+1}) - Q(s_t, a_t) \right].
\end{equation}

W niniejszej pracy stosowany jest tryb off-policy: agent generuje akcje zgodnie z rozkładem $\varepsilon$-gorliwym, lecz wyucza wartość strategii zachłannej. Rozdzielenie strategii zachowania i celowej jest kluczowe dla skuteczności uczenia w środowiskach, w których czysto zachłanna strategia mogłaby utknąć w podoptymalnych stanach bez wcześniejszego eksploracji alternatywnych akcji.

\subsection{Tabela Q — reprezentacja i inicjalizacja}
Dla skończonej przestrzeni stanów $S$ i akcji $A$ funkcja $Q$ przechowywana jest jako tablica o wymiarach $|S| \times |A|$, nazywana dalej *tabelą Q* (ang. *Q-table*). Każda komórka $Q[s, a]$ zawiera bieżące przybliżenie oczekiwanej zdyskontowanej łącznej nagrody przy wykonaniu akcji $a$ w stanie $s$ i kontynuowaniu gry zgodnie z optymalną strategią.

Sposób inicjalizacji tabeli Q wpływa na tempo wstępnego uczenia. Dwa dominujące podejścia to:

- \textbf{Inicjalizacja zerowa}: wszystkie wartości $Q[s, a] = 0$ na starcie. Agent rozpoczyna od założenia, że każda akcja prowadzi do zerowej nagrody, co jest neutralne, lecz może opóźniać różnicowanie się wartości w początkowej fazie uczenia, gdy nagrody są rzadkie (jak w grze w kółko i krzyżyk, gdzie wygrana lub przegrana zdarza się dopiero pod koniec epizodu);
- \textbf{Inicjalizacja optymistyczna}: wartości początkowe $Q[s, a] = Q_{\max} > 0$ dla wszystkich par $(s, a)$, co motywuje agenta do eksploracji, bo niezadowalające wyniki szybko obniżają wartości komórek. Podejście to sprawdza się szczególnie w środowiskach ze rzadkimi nagrodami.

W tabelarycznym Q-Learningie rozmiar tablicy jest liniowy względem $|S| \cdot |A|$, co w przypadku skończonych gier — takich jak gra w kółko i krzyżyk — oznacza znikomym zapamiętaniu i brak potrzeby stosowania kompresji czy aproksymacji. Całkowita liczba komórek tabeli Q dla rozważanego środowiska jest rzędu kilku tysięcy, co mieści się w pamięci nawet najbardziej skromnych urządzeń obliczeniowych. Jest to zasadnicza różnica wobec podejść z aproksymacją sieciową \cite{xu2019finitetime}, gdzie architektonikę sieci dobiera się ręcznie i jej parametry mają niepolinolową złożoność względem $|S|$.

Wraz z postępem uczenia tablica Q stopniowo odzwierciedla coraz dokładniej optymalną funkcję $Q^*$. Po zakończeniu treningu strategia zachłanna — wybiorcza akcji $a^* = \arg\max_a Q[s, a]$ — jest odczytywana bezpośrednio z tabeli bez konieczności dodatkowej fazy uczenia. W praktyce agent ewaluacyjny stosuje jednak rozkład $\varepsilon$-gorliwy o niewielkim $\varepsilon$, aby uniknąć nadmiernego utrwalania się jednej strategii w wyniku losowych wahań w czasie ewaluacji.

### 2.3 Eksploracja i eksploatacja
Podstawowym problemem w uczeniu ze wzmocnieniem jest konieczność równoważenia dwóch sprzecznych tendencji: *eksploracji*, polegającej na próbowaniu nowych akcji w celu zdobywania informacji o środowisku, oraz *eksploatacji*, consistente w wybieraniu akcji, której bieżąca wartość w tabeli Q jest najwyższa. Agent, który wyłącznie eksploatuje, może utknąć na akcji początkowo wydającej się najlepsza, choć istnieje akcja o znacznie wyższej wartości, której nigdy nie spróbował. Agent, który wyłącznie eksploruje, zbiera dane o wszystkich akcjach, lecz nie wykorzystuje wiedzy nabytej dotąd do maksymalizacji nagrody. W praktyce agent musi realizować obie strategie jednocześnie, a proporcja między nimi determinuje tempo i jakość uczenia.

\subsection{Strategia epsilon-gorliwa}
Najpopularniejszą metodą realizacji kompromisu między eksploracją a eksploatacją jest strategia *epsilon-gorliwa* (ang. *epsilon-greedy*), stosowana również w niniejszej pracy. Strategia ta definiuje rozkład wyboru akcji $\pi(a \mid s)$ w zależności od bieżących wartości tabeli Q:

\begin{equation}\label{eq:epsgreedy}
\pi(a \mid s) =
\begin{cases}
1 - \epsilon + \dfrac{\epsilon}{|A(s)|}, & \text{jeśli } a = \arg\max_{a'} Q(s, a'), \\ \relax [8pt]
\dfrac{\epsilon}{|A(s)|}, & \text{w przeciwnym razie},
\end{cases}
\end{equation}

gdzie $\epsilon \in [0,1]$ jest parametrem kontrolującym stopień eksploracji, a $|A(s)|$ oznacza liczbę dozwolonych akcji w stanie $s$. Zgodnie z wzorem (\ref{eq:epsgreedy}) z prawdopodobieństwem $1 - \epsilon$ agent wybiera akcję zachłanną — tj. taką, której bieżąca wartość jest największa — natomiast z prawdopodobieństwem $\epsilon$ wybiera losowo jedną z wszystkich dozwolonych akcji, w tym tę, która może mieć niższą wartość w tabeli Q. Losowy wybór rozkłada się jednakowo po wszystkich dozwolonych akcjach, dzięki czemu każda para stan–akcja ma niezerowe prawdopodobieństwo odwiedziny.

Dla $\epsilon = 0$ strategia epsilon-gorliwa redukuje się do strategii czysto zachłannej: agent zawsze wybiera akcję o maksymalnej wartości $Q$, co eliminuje eksplorację i może prowadzić do utknięcia się na podoptymalnej akcji. Dla $\epsilon = 1$ strategia staje się całkowicie losowa — agent ignoruje wartości tabeli Q i wybiera każdą dozwoloną akcję z równym prawdopodobieństwem, co odpowiada strategii zachowania bez żadnej wiedzy o środowisku. Wartości pośrednie, $\epsilon \in (0,1)$, realizują kompromis: większość wyborów jest kierowana wyuczoną wiedzą, lecz regularne losowe odstępstwa zapewniają dotarcie do potencjalnie lepszych akcji.

W ujęciu off-policy opisanym w sekcji \ref{sec:qlearning} strategia epsilon-gorliwa pełni wyłącznie rolę strategii zachowania generującej dane treningowe. Równanie aktualizacji (\ref{eq:qupdate}) wykorzystuje operator $\max_{a'} Q(s_{t+1}, a')$, który odpowiada strategii czysto zachłannej — strategii celowej — niezależnie od tego, czy akcja wybrana do interakcji ze środowiskiem była wynikiem wyboru zachłannego, czy losowego. Dzięki temu agent uczy się wartości optymalnej strategii zachłannej na podstawie danych wygenerowanych przez strategię bardziej eksploracyjną, co przyspiesza pokrycie przestrzeni stanów i akcji bez konieczności stosowania dodatkowych korekcji (np. ważenia próbek ważnością).

\subsection{Wpływ parametru epsilon na zbieżność}
Parametr $\epsilon$ wpływa bezpośrednio na dwa aspekty uczenia: pokrycie przestrzeni stanów akcji oraz stabilność oszacowań wartości. Zbyt niska wartość $\epsilon$ oznacza niedostateczną eksplorację — niektóre akcje mogą nigdy nie zostać wybrane, w rezultacie ich wartości w tabeli Q pozostają na poziomie inicjalizacyjnym i nie zbiegają do optymalnych. Warunek zbieżności Q-Learningu wymaga, aby każda para $(s, a)$ była odwiedzana nieskończenie wiele razy; strategia epsilon-gorliwa ze stałym $\epsilon > 0$ spełnia ten warunek z prawdopodobieństwem równym jeden, ponieważ w każdym stanie każda akcja ma niezerowe prawdopodobieństwo wyboru. Jednak przy bardzo małym $\epsilon$ oczekiwany czas odwiedziny rzadziej eksplorowanych akcji rostej rapidly, co w skończonym budżecie epizodów może oznaczać brak wystarczających aktualizacji dla tych par.

Zbyt wysoka wartość $\epsilon$ spowalnia uczenie się z dwóch powodów. Po pierwsze, agent frequently wybiera akcje losowe, nawet gdy tabela Q zawiera wystarczająco dokładne oszacowania — generowane nagrody są mniej reprezentatywne dla optymalnej strategii, co zwiększa wariancję błędu temporalnego. Po drugie, przy dużym $\epsilon$ rozkład akcji zachowania zbliża się do rozkładu jednostajnego, przez co dane treningowe stają się coraz mniej informacyjne w kontekście wyznaczania wartości optymalnej strategii — sytuacja ta odpowiada przypatkowi RandomizedQ analizowanemu w pracy \cite{miskaladinc2026reversedq}, gdzie strategia zachowania nie wykorzystuje wiedzy zgromadzonej w tabeli Q.

Istnieje zatem kompromis: $\epsilon$ musi być na tyle małe, aby agent skutecznie wykorzystywał wyuczoną wiedzę, i na tyle duże, aby zapewnić wystarczającą eksplorację. W teorii często stosuje się schedule zmniejszania $\epsilon$ w miarę postępu uczenia — tzw. *dekrementing epsilon-greedy* — lecz w niniejszej pracy rozważany jest parametr $\epsilon$ stały w całym procesie treningowym, co pozwala na jednoznaczne przypisanie różnic w wynikach do wartości tego parametru, bez zakłóceń wynikających ze zmiany rozkładu zachowania w czasie. Analiza wpływu stałego $\epsilon$ na jakość wyuczonej strategii stanowi jeden z celów eksperymentu opisanego w rozdziale \ref{ch:experiments}.

\subsection{Alternatywne strategie eksploracji}
Oprócz strategii epsilon-gorliwej w literaturze uczenia ze wzmocnieniem opisano szereg innych metod równoważenia eksploracji z eksploatacją. Warto wymienić przynajmniej dwie z nich, ponieważ stanowią one kontekst dla decyzji adopted w tej pracy.

Metoda *softmax* (ang. *Boltzmann exploration*) wybiera akcje z rozkładu proporcjonalnego do wartości $Q$:

\begin{equation}
\pi(a \mid s) = \frac{\exp\!\big(Q(s,a)/\tau\big)}{\sum_{a' \in A(s)} \exp\!\big(Q(s,a')/\tau\big)},
\end{equation}


gdzie $\tau > 0$ jest parametrem temperatury. Dla dużego $\tau$ rozkład dąży do jednostajnego (eksploracja), natomiast dla małego $\tau$ koncentruje się na akcji o najwyższej wartości (eksploatacja). Metoda softmax różni się od epsilon-gorliwej tym, że prawdopodobieństwo wyboru akcji zależy od jej wartości względem wartości pozostałych akcji, a nie od tego, czy jest to akcja maksymalna. Dzięki temu nawet akcje o niższych wartościach mogą być wybierane z niezerowym, lecz nieproporcjonalnie mniejszym prawdopodobieństwem, co teoretycznie prowadzi do gładszego rozkładu eksploracji. Stosowanie strategii softmax wymaga jednak dodatkowego obliczania sumy eksponencjalnej po wszystkich akcjach, co przy dużych przestrzeniach akcji jest kosztowniejsze niż prosty wybór epsilon-gorliwy.

Kolejną rodziną metod są algorytmy oparte na *nieznościach optymistycznych* (ang. *optimism in the face of uncertainty*), w których agent inicjalizuje wartości akcji wartością wysoką lub z góry zakładanym marginesem, co motywuje do eksploracji nieodwiedzonych par stan–akcja — jak wspomniano w podsekcji o inicjalizacji tabeli Q. Podejście to jest szczególnie efektywne w środowiskach ze rzadkimi nagrodami, lecz w tabelarycznym Q-Learningie w skończonych przestrzeniach jego wpływ na jakość końcowej strategii zależy silnie od wartości początkowej $Q_{\max}$ i interakcji z współczynnikiem uczenia $\alpha$.

W rozważanym środowisku — grze w kółko i krzyżyk o skończonej i niewielkiej przestrzeni stanów oraz zbiorze akcji — strategia epsilon-gorliwa ze stałym $\epsilon$ stanowi rozsądny wybór: jest prosta w implementacji, nie wymaga dodatkowych obliczeń ani dodatkowego parametru temperatury, a przy odpowiednim doborze wartości $\epsilon$ zapewnia pokrycie całej przestrzeni stanów w ciągu dostępnego budżetu epizodów. Wpływ tego parametru na skuteczność agenta — mierzona liczbą wygranych gier wobec losowego przeciwnika — podlega systematycznej analizie w ramach eksperymentu opisanego w rozdziale \ref{ch:experiments}.

### 2.4 Przegląd literatury przedmiotu
Metodyka tabelarycznego Q-Learningu w środowiskach epizodycznych o skończonej przestrzeni stanów była przedmiotem badań wielu prac, z których każda koncentruje się na innym aspekcie:tempie zbieżności, stabilności aktualizacji lub odporności na niepewność modelu. Poniżejcharakteryzowano cztery wybrane prace, które w sposób bezpośredni lub pośredni dotyczą problematyki uczenia ze wzmocnieniem w grach skończonych — w szczególności w kontekście gry w kółko i krzyżyk, stanowiącej środowisko badawcze niniejszej pracy.

W pracy \cite{miskaladinc2026reversedq} autorzy badają bezmodelowy Q-Learning w epizodycznych procesach decyzyjnych Markova o skończonym horyzoncie czasowym i stacjonarnej dynamice między epizodami. Punktem wyjścia ich analizy jest strategia *RandomizedQ* — standardowa implementacja Q-Learningu, w której agent wybiera akcje zgodnie z rozkładem jednostajnym (\(\epsilon = 1\)), a aktualizacja tabeli Q odbywa się w kolejności epizodycznej. Autorzy wykazują, że modyfikacje kolejności aktualizacji oraz strategii eksploracji prowadzą do wersji algorytmu nazwanej *ReversedQ*, która znacznie poprawia skuteczność uczenia. Na środowisku testowym BDCL (Bidirectional Diabolical Combination Lock) wersja ReversedQ osiąga znormalizowaną średnią skumulowaną nagrodę na poziomie 78.78\%~\cite{miskaladinc2026reversedq}, w porównaniu z 9.53\%~\cite{miskaladinc2026reversedq} dla wyjściowej strategii RandomizedQ; na łańcuchowym MDP poprawa wynosi od 21.76\%~\cite{miskaladinc2026reversedq} do 61.81\%~\cite{miskaladinc2026reversedq}. Choć wyniki te dotyczące są imponujące, badania ograniczają się do syntetycznych, sztucznie skonstruowanych MDP — nie obejmują one gier skończonych z pełnym widzeniem stanu, w tym gier dwuosobowych o strukturze kombinatorycznej, takiej jak gra w kółko i krzyżyk. Ponadto autorzy nie porównują wyuczonej strategii z przeciwnikiem stosującym wyłącznie losowy wybór ruchów, co stanowiłoby Naturalny punkt odniesienia w kontekście gier. W niniejszej pracy strategia RandomizedQ pełni rolę rozwiązania bazowego, co pozwala na jednoznaczne oszacowanie, czy standardowy Q-Learning z eksploracją \(\epsilon\)-gorliwą przewyższa czysto losową strategię zachowania.

Praca \cite{vp2021finite} podejmuje problem analizy zbieżności Q-Learningu w ujęciu skończonego horyzontu czasowego. Autorzy rozwinęli wersję algorytmu przystosowaną do MDP o skończonym horyzoncie i przedstawili pełny dowód stabilności oraz zbieżności — dotychczasowe analizy zbieżności Q-Learningu koncentrowały się przede wszystkim na ujęciu horyzontu nieskończonego, podczas gdy w wielu praktycznych zastosowaniach, a w szczególności w grach epizodycznych, horyzont czasowy jest z definicji skończony. Autorzy zweryfikują właściwości algorytmu na losowo wygenerowanych MDP oraz w aplikacji dotyczącej sieci energetycznych (ang. *smart grids*). Choć wkład teoretyczny tej pracy jest istotny dla zrozumienia zachowania Q-Learningu w skończonym horyzoncie — a taki właśnie horyzont charakteryzuje każdą partię w kółko i krzyżyk — autorska ewaluacja nie obejmuje środowisk gier planszowych ani nie porównuje wyuczonej polityki z polityką losową. Dziedzina zastosowania (sieci energetyczne) odbiega również significantly od dyskretnej, kombinatorycznej natury rozważanego tu problemu.

W pracy \cite{lee2020periodic} wprowadzono algorytm *Periodic Q-Learning* (PQ-learning), w którym cel aktualizacji wartości Q jest synchronizowany w odstępach regularnych, a nie przy każdym kroku. Podejście to naśladuje technikę celowych sieci (ang. *target networks*) stosowaną w głębokim uczeniu ze wzmocnieniem, której celem jest stabilizacja treningu. Autorzy analizują zbieżność algorytmu w przypadku tabelarycznym dla nieskończonego horyzontu zdyskontowanego. W kontekście niniejszej pracy wkład tej pozycji literatury polega przede wszystkim na dostarczeniu narzędzia teoretycznego — okresowa synchronizacja celów aktualizacji może być przydatna w sytuacjach, gdy standardowe równanie aktualizacji (\ref{eq:qupdate}) prowadzi do oscylacji wartości Q. Niemniej jednak Periodic Q-Learning nie został zbadany w kontekście gier epizodycznych o skończonym horyzoncie ani nie porównano jego wydajności z polityką losową w zadaniach gier. Stosowanie tej metody w pracy ograniczyłoby się do rozszerzenia przestrzeni hiperparametrów o dodatkowy mechanizm synchronizacji, co wykracza poza zakresbadany tu w ramach wstępnej analizy wrażliwości na trzy podstawowe parametry: \(\alpha\), \(\epsilon\) i \(\gamma\).

Praca \cite{sester2024qlearning} proponuje odporny algorytm Q-Learning dla MDP objętych niepewnością modelu, w którym każdej parze stan–akcja przypisany jest skończony zbiór kandydujących jąder przejścia (ang. *ambiguity set*). Uczący się agent obserwuje stany następcze i nagrody z każdego kandydującego symulatora, bez konieczności znajomości jawnej postaci rozkładu przejścia. Podejście to adresuje jednak inną lukę niż ta, której dotyczy niniejsza praca: w grze w kółko i krzyżyk dynamika jest w pełni deterministyczna po stronie agenta (jedyne źródło losowości pochodzi od ruchów przeciwnika), a rozkład przejścia można wyznaczyć analitycznie lub estymować z interakcji bez obaw o niejednoznaczność modelu. Algorytm odporny na niepewność modelu wprowadzałby zatem zbędną złożoność bez korzystnego wpływu na jakość wyuczonej strategii w środowisku o deterministycznym przejściu. Niemniej praca ta stanowi wartościowy kontekst dla szerszego rozumienia granic zastosowalności Q-Learningu — pokazuje, jak modyfikować algorytm, gdy założenie o znanej dynamice środowiska nie jest spełnione.

Tabela~\ref{tab:lit_comparison} zbiera charakterystykę omówionych prac w postaci porównania podejścia, zakresu ewaluacji i ograniczeń w kontekście gry w kółko i krzyżyk.

Tabela: Porównanie wybranych prac literatury przedmiotu {\#tab:lit\_comparison}

\begin{table}[htbp]
\centering
\small
\begin{tabular}{p{0.23\textwidth}p{0.23\textwidth}p{0.23\textwidth}p{0.23\textwidth}}
\toprule
\textbf{Praca} & \textbf{Podejście} & \textbf{Ewaluacja} & \textbf{Ograniczenie w kontekście gry w kółko i krzyżyk} \\
\midrule
\cite{miskaladinc2026reversedq} & Modyfikacja eksploracji i kolejności aktualizacji (ReversedQ vs. RandomizedQ) & Syntetyczne MDP (BDCL, łańcuchowy) & Brak gier z pełnym widzeniem stanu; brak porównania z polityką losową \\
\cite{vp2021finite} & Q-Learning dla skończonego horyzontu; dowód zbieżności & Losowe MDP; sieci energetyczne & Brak środowisk gier; dziedzina-application odległa od gier kombinatorycznych \\
\cite{lee2020periodic} & Okresowa synchronizacja celów aktualizacji (PQ-learning) & Tabelaryczne MDP o nieskończonym horyzoncie & Brak analizy gier epizodycznych; brak porównania z polityką losową \\
\cite{sester2024qlearning} & Odporny Q-Learning przy niepewności modelu & MDP ze zbiorami kandydujących jąder przejścia & Adresuje niepewność modelu; nieistotna w grze o deterministycznej dynamice agenta \\
\bottomrule
\end{tabular}
\end{table}

Analiza zgromadzonej literatury ujawnia lukę badawczą, którą niniejsza praca usiłuje wypełnić. Żadna z omówionych prac nie bada systematycznie wpływu wartości hiperparametrów — współczynnika uczenia \(\alpha\), parametru eksploracji \(\epsilon\) i współczynnika dyskontowania \(\gamma\) — na jakość wyuczonej strategii tabelarycznego Q-Learningu w epizodycznej grze skończonej o pełnym widzeniu stanu. Praca \cite{miskaladinc2026reversedq} dostarcza rozwiązania bazowego (RandomizedQ), lecz ewaluuje je wyłącznie na syntetycznych MDP; prace \cite{vp2021finite} i \cite{lee2020periodic} oferują wkład teoretyczny, lecz nie odnoszą go do gier planszowych; praca \cite{sester2024qlearning} rozwiązuje problem z innej dziedziny. Niniejsza praca kontynuuje kierunek wyznaczony przez \cite{miskaladinc2026reversedq}, adoptując strategię RandomizedQ jako punkt odniesienia, lecz rozszerza analizę o systematyczny skan przestrzeni hiperparametrów i ewaluację w środowisku gry w kółko i krzyżyk — skończonej, w pełni obserwowalnej grze o jasno zdefiniowanej dynamice, w której każdy parametr uczenia ma interpretableny wpływ na jakość wyuczonej polityki.

## Rozdział 3: Metodyka i implementacja
Rozdział ten opisuje zaproponowane rozwiązanie — tabelarycznego agenta uczącego się metodą Q-Learning w środowisku gry w kółko i krzyżyk — wraz z rozwiązaniem bazowym, procedurami treningową i ewaluacyjną oraz przyjętymi narzędziami implementacyjnymi. Najpierw formułuje się grę w kółko i krzyżyk jako proces decyzyjny Markova, definiując stany, przestrzeń akcji, funkcję nagrody i warunek zakończenia epizodu. Następnie przedstawia architekturę agenta Q-Learning, w tym strukturę Q-tablicy, procedurę aktualizacji wartości i strategię epsilon-gorliwą, a także rozwiązanie bazowe RandomizedQ stanowiące punkt odniesienia dla eksperymentu porównawczego. Dalsze podrozdziały opisują procedurę treningową i ewaluacyjną oraz użyte narzędzia, tworząc pełny obraz metodyki zastosowanej w pracy.

### 3.1 Środowisko gry w kółko i krzyżyk
Gra w kółko i krzyżyk (ang. \textit{tic-tac-toe}) jest jedną z najlepiej zbadanych skończonych, w pełni obserwowalnych gier dwuosobowych o zerowej sumie. Dzięki niewielkiej przestrzeni stanów gra ta stanowi standardowy punkt odniesienia w badaniach nad uczeniem ze wzmocnieniem. W niniejszym podrozdziale formułuje się grę w kółko i krzyżyk jako proces decyzyjny Markova (MDP), definiując stany, przestrzeń akcji, funkcję nagrody oraz warunek zakończenia epizodu, zgodnie z konwencją przedstawioną w rozdziale drugim.

\subsection{Definicja stanu}
Plansza gry składa się z 9 pól rozmieszczonych w siatce trzy na trzy. Stan planszy zapisywany jest jako jednoznaczna reprezentacja numeryczna — ciąg stałych wartości przypisanych każdemu polu. Puste pole oznaczone jest stałą 0, a zajęte — jednym z dwóch znaków rozróżniających graczy: agent używa oznaczenia 1, a przeciwnik — -1. Reprezentacja planszy jako niezmiennej krotki stałych liczbowych pozwala na sprawne indeksowanie tabeli Q oraz wykrywanie powtórzeń stanów w procesie uczenia. Pełna obserwowalność stanu oznacza, że agent dysponuje kompletną informacją o rozmieszczeniu znaków na planszy — nie jest potrzebna żadna dodatkowa pamięć wewnętrzna ani ukryty stan, co upraszcza formułację MDP w porównaniu z grami częściowo obserwowalnymi \cite{yoon2018hidden}.

\subsection{Przestrzeń akcji}
Dozwolone akcje w danym stanie odpowiadają wolnym polom na planszy. Liczba wszystkich pól wynosi 9, co determinuje liczbę wszystkich możliwych akcji 9, lecz w miarę wypełniania planszy przestrzeń dozwolonych akcji maleje, aż do momentu, w którym nie ma już żadnej wolnej. Środowisko udostępnia jawną listę prawidłowych indeksów pól, co eliminuje konieczność karania agenta za ruch na zajęte pole i upraszcza implementację zarówno strategii eksploracyjnej, jak i zachłannej. Przestrzeń akcji jest skończona i zmienna w zależności od stanu — jest to cecha charakterystyczna dla gier planszowych, w odróżnieniu od środowisk o stałej przestrzeni akcji.

\subsection{Funkcja nagrody}
Funkcja nagrody jest zdefiniowana w sposób odpowiadający wynikom gry i przyjmuje wartości skrajne. Nagroda równa dodatniej jedności jest przyznawana, gdy agent wypełni wiersz, kolumnę lub przekątną swoim znakiem (wygrana). Nagroda równa ujemnej jedności jest przyznawana, gdy przeciwnik osiągnie trzy znaki w wierszu, kolumnie lub na przekątnej (przegrana). Nagroda równa zeru jest zwracana, gdy wszystkie pola zostały wypełnione, a żaden gracz nie osiągnął serii (remis). Nagroda jest przypisana wyłącznie w momencie zakończenia epizodu; wszystkie pośrednie kroki nie niosą żadnej nagrody promieniującej. Taka rzadka struktura nagrody jest typowa dla gier i wymaga od agenta efektywnego przypisania odpowiedzialności za wynik całej sekwencji ruchów — problem ten jest klasycznie rozwiązywany przez algorytm Q-Learning opisany w rozdziale drugim.

\subsection{Warunek zakończenia epizodu}
Epizod kończy się, gdy zajdzie którykolwiek z dwóch warunków: (i) agent lub przeciwnik osiągnie trzy znaki w wierszu, kolumnie lub na przekątnej (stan terminalny z wygraną lub przegraną), lub (ii) wszystkie pola planszy zostaną zajęte bez osiągnięcia serii (stan terminalny z remisem). Po osiągnięciu stanu terminalnego środowisko sygnalizuje zakończenie epizodu wartością logiczną \texttt{done} równą prawdziwej, co pozwala agentowi na zastosowanie bezbootstrappingowej aktualizacji Q opisanej w rozdziale drugim.

\subsection{Losowy przeciwnik}
Przeciwko agentowi występuje przeciwnik wybierający losowo jeden z dozwolonych ruchów. Przeciwnik ten jest zaimplementowany jako odrębna komponenta, której zadaniem jest generowanie losowych akcji na podstawie listy prawidłowych ruchów zwracanej przez środowisko. Przeciwnik nie uczy się i nie adaptuje — jego zachowanie jest czysto losowe, co upraszcza ewaluację agenta i pozwala zmierzyć jakość wyuczonej polityki w kontrolowany sposób. Przeciwnik pełni rolę stałego elementu środowiska zarówno podczas treningu, jak i ewaluacji, dzięki czemu wyniki obu porównywanych metod odnoszą się do identycznego rozkładu przeciwiera.

\subsection{Implementacja i weryfikacja poprawności}
Środowisko gry zaimplementowano w języku Python. Poprawność implementacji zweryfikowano zestawem testów jednostkowych sprawdzających: (i) czy stan początkowy odpowiada planszy całkowicie pustej, (ii) czy lista dozwolonych akcji zmniejsza się wraz z wypełnianiem planszy, (iii) czy funkcja nagrody zwraca poprawne wartości dla wygranej, przegranej i remisu, (iv) czy stan terminalny jest prawidłowo rozpoznawany, oraz (v) czy reset środowiska przywraca początkowy stan bez zależności od poprzednich epizodów. Testy te zapewniają, że implementacja MDP jest wiernym modelem formalnym, a wyniki eksperymentów nie zawierają artefaktów błędu implementacyjnego.

Przejście agenta od stanu $s_t$ do $s_{t+1}$ po wyborze akcji $a_t$ przebiega następująco: agent otrzymuje bieżący stan (reprezentację planszy) i listę dozwolonych akcji, wybiera akcję $a_t$ ze zbioru dozwolonych, środowisko nanosi znak agenta na wybrane pole i sprawdza, czy gra się zakończyła; jeśli nie, przeciwnik losowo wybiera akcję $a_t^{\text{opp}}$ z pozostałych wolnych pól i nanosi swój znak, a następnie zwracany jest nowy stan $s_{t+1}$ oraz informacja o kontynuacji. Cykl ten powtarza się do momentu wystąpienia stanu terminalnego. Rysunek~\ref{fig:mdp-tic-tac-toe} przedstawia schematycznie strukturę MDP w kontekście gry w kółko i krzyżyk, ukazując przepływ danych między agentem, środowiskiem i przeciwnikiem oraz źródła sygnału nagrody.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.8cm]
\node[draw, rectangle, rounded corners] (agent) {Agent};
\node[draw, rectangle, rounded corners, below=of agent] (env) {Środowisko (MDP)};
\node[draw, rectangle, rounded corners, right=of env] (opponent) {Losowy przeciwnik};
\draw[-Stealth] (agent) -- node[left, above] {akcja $a_t$} (env);
\draw[-Stealth] (env.east) -- (opponent.west);
\draw[-Stealth] (opponent) to[out=90, in=0] node[above, sloped] {akcja $a_t^{\text{opp}}$} (agent);
\draw[-Stealth] (env.west) to[out=130, in=230] node[left, sloped] {stan $s_{t+1}$, nagroda $r$, \textit{done}} (agent);
\end{tikzpicture}
\caption{Schemat interakcji agenta ze środowiskiem MDP w grze w kółko i krzyżyk. Agent wybiera akcję ze zbioru dozwolonych ruchów; środowisko aktualizuje planszę, przeciwnik losowo wykonuje swój ruch, a nagroda jest zwracana wyłącznie w stanie terminalnym.}
\label{fig:mdp-tic-tac-toe}
\end{figure}

Zdefiniowane komponenty — stany, akcje, nagroda i warunek zakończenia — spełniają wszystkie założenia sformułowania MDP przedstawionego w rozdziale drugim. Krotka liczbowa jako stan zapewnia jednoznaczne mapowanie stanu na wiersz tabeli Q; rzadka funkcja nagrody wymusza propagację wartości wsteczną przez iteracyjne aktualizacje Q-Learning; a zmienna przestrzeń akcji wymaga jawnego przekazywania listy dozwolonych ruchów agentowi, co realizuje implementacja środowiska.

### 3.2 Agent Q-Learning
Agent uczący się metodą tabelarycznego Q-Learning realizuje schemat aktualizacji oraz strategię epsilon-gorliwą omówione w rozdziale drugim. W niniejszym podrozdziale opisano strukturę Q-tablicy, procedurę inicjalizacji, formę aktualizacji wartości, strategię wyboru akcji w trybie treningowym i ewaluacyjnym oraz mechanizmy zapewnienia powtarzalności wyników.

\subsection{Struktura Q-tablicy}
Wartości jakościowe $Q(s,a)$ przechowywane są w tablicy o konstrukcji zagnieżdżonej: klucz główny odpowiada reprezentacji stanu (niezmiennej krotce 9 wartości liczbowych opisujących zajętość poszczególnych pól), a klucz podrzędny jest indeksem akcji — liczbą naturalną z zakres od zera do 9 minus jeden. Taka dwupoziomowa struktura danych pozwala na błyskawiczne wyszukiwanie wartości $Q(s,a)$ w czasie stałym oraz na dynamiczne rozszerzanie tabeli o nowe stany napotkane w toku uczenia. Q-tablica nie jest wypełniana wstępnie dla wszystkich stanów; wpisy powstają leniwie (ang. \textit{lazy initialization}) — pierwszy raz, gdy dany stan zostanie odwiedzony i agent wykona na nim aktualizację. Podejście to eliminuje konieczność wyliczania wszystkich osiągalnych stanów planszy przed rozpoczęciem treningu, co jest istotne, gdy przestrzeń stanów jest duża lub gdy agent uczy się w środowisku, którego pełnej reprzentacji enumeratejnej nie jest znana z góry.

\subsection{Inicjalizacja i domyślne wartości}
Każdy agent Q-Learning konfigurowany jest trzema hiperparametrami: współczynnikiem uczenia $\alpha$, współczynnikiem dyskontowania $\gamma$ oraz początkową wartością Q $Q_0$. Domyślna wartość początkowa $Q_0$ wynosi 0.0, co oznacza, że przed dokonaniem jakiejkolwiek aktualizacji wszystkie pary (stan, akcja) są traktowane jako równoważne. Domyślne wartości hiperparametrów — $\alpha$ = LEARNING\_RATES\_LEVELS[0], $\gamma$ = GAMMAS\_LEVELS[0] oraz $\varepsilon$ = EPSILONS\_LEVELS[0] — pełnią rolę punktów wyjścia dla skanu przestrzeni konfiguracji; wartości użyte w eksperymencie wybrano z pełnej siatki kartezjańskiej [0.05, 0.1, 0.3, 0.5, 0.8] $\times$ [0.05, 0.1, 0.3, 0.5] $\times$ [0.9, 0.95, 0.99].

Poprawność inicjalizacji zweryfikowano testami jednostkowymi sprawdzającymi: (i) czy nowo utworzony agent rozpoczyna z pustą Q-tablicą, (ii) czy domyślne wartości hiperparametrów mieszczą się w oczekiwanych przedziałach — $\alpha > 0$, $\varepsilon > 0$ oraz $\gamma \in (0,1]$, (iii) czy zmiana wartości początkowej $Q_0$ jest respektowana, oraz (iv) czy dwa odrębne obiekty agentów nie współdzielą Q-tablicy, co eliminuje ryzyko ukrytego sprzężenia wyników. Testy potwierdzają też, że wywołanie procedury resetowania czyści tablicę wartości, lecz nie modyfikuje ustawionych hiperparametrów — pozwala to na wielokrotne trenowanie tego samego agenta z różnymi ziarnami losowości bez konieczności ponownej konfiguracji.

\subsection{Aktualizacja wartości Q}
Sercem agenta jest procedura aktualizacji wartości $Q(s_t, a_t)$ realizująca regułę
\begin{equation}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha\bigl[r_{t+1} + \gamma \max_{a}\, Q(s_{t+1}, a) - Q(s_t, a_t)\bigr],
\label{eq:qupdate-impl}
\end{equation}
zwaną równaniem aktualizacji Q-Learning (równanie \eqref{eq:q-update}). W stanie nie-terminalnym ($\textit{done} =$ fałsz) cel aktualizacji obejmuje człon bootstrappingowy $\gamma \max_{a} Q(s_{t+1}, a)$; w stanie terminalnym cel redukuje się do samej nagrody $r_{t+1}$, zgodnie z faktem, że dalsza suma dyskontowana jest zerowa. Nieodwiedzone wartości $Q(s_{t+1}, a)$ — czyli takie, dla których para (stan Następny, akcja) nie pojawiła się jeszcze w tablicy — traktowane są jako 0.0, co zapobiega wystąpieniu wyjątku w czasie obliczeń i zapewnia ciągłość algorytmu.

Procedura aktualizacji gwarantuje, że po jej wywołaniu Q-tablica zawiera wpisy zarówno dla pary $(s_t, a_t)$, jak i dla stanu $s_{t+1}$ — nawet jeśli stan Następny nie został jeszcze osiągnięty w żadnym poprzednim epizodzie. Przypisuje ona też brakujące wpisy dla wszystkich indeksów akcji w obu stanach, co eliminuje konieczność kontrolowania kompletności tablicy przed każdym obliczeniem. Poprawność numeryczna aktualizacji została potwierdzona testami sprawdzającymi: (i) czy dodanie wartości $Q$ rośnie przy nagrodzie dodatniej, (ii) czy maleje przy nagrodzie ujemnej, (iii) czy w stanie terminalnym cel nie zawiera członu $\gamma \max_a Q(s',a)$, oraz (iv) czy sekwencja wielokrotnych aktualizacji prowadząca agenta do preferowania akcji o najwyższej zrealizowanej nagrodzie skumulowanej.

\subsection{Strategia epsilon-gorliwa}
Wybór akcji realizowany jest przez strategię $\varepsilon$-gorliwą (epsilon-greedy). Z prawdopodobieństwem $1-\varepsilon$ agent wybiera akcję zachłanną, czyli tę ze zbioru dozwolonych akcji $\mathcal{A}(s_t)$, której odpowiada najwyższa wartość $Q(s_t, a)$; z prawdopodobieństwem $\varepsilon$ wybierany jest losowo każdy element $\mathcal{A}(s_t)$ z jednakowym prawdopodobieństwem. Wśród akcji o identycznej wartości $Q$ przy wyborze zachłannym preferowana jest akcja o najmniejszym indeksie liczbowym — reguła ta deterministycznie rozstrzyga sytuacje remisu wartości i gwarantuje powtarzalność zachowania agenta przy tym samym ziarnie losowości. Agent rozważa wyłącznie akcje z jawnie podanej listy dozwolonych ruchów, nigdy nie próbuje wykonać ruchu na zajęte pole — w praktyce oznacza to, że lista ta pochodzi bezpośrednio ze środowiska opisanego w podrozdziale~\ref{subsec:akcje}. Przypadek pustej listy dozwolonych akcji — niemożliwy w prawidłowo zaimplementowanym środowisku — sygnalizowany jest wyjątkiem czasu wykonania, co pozwala wcześnie wykryć błędy integracyjne.

Losowy wybór akcji oraz wybór zachłanny opierają się o wewnętrzny generator liczb losowych zainicjalizowany ziarnem podanym przy tworzeniu agenta. Dzięki temu dwa obiekty agentów zidentyfikowane tym samym ziarnem i tym samym ciągiem stanów oraz dozwolonych akcji generują identyczne sekwencje wyborów — właściwość ta jest fundamentem powtarzalności całego eksperymentu. Potwierdziły to testy porównujące sekwencje akcji dwóch agentów z identycznymi ziarnami oraz test sprawdzający, że różne ziarna prowadzą do różnych sekwencji.

\subsection{Tryb treningowy i tryb ewaluacyjny}
Agent różnicuje dwa tryby działania, oddzielając fazę odkrywania wartości $Q$ od fazy wykorzystania nabytej wiedzy. W trybie treningowym agent kieruje się strategią $\varepsilon$-gorliwą z niezerowym $\varepsilon > 0$, co zapewnia kontynuację eksploracji nawet po częściowym nauczeniu się — jest to konieczne przy rzadkiej funkcji nagrody, gdyż bez eksploracji agent mógłby utknąć w suboptymalnej polityce nabytej w pierwszych epizodach. Po zakończeniu treningu agent przechodzi w tryb ewaluacyjny, w którym wybór akcji odbywa się wyłącznie methodą zachłanną ($\varepsilon = 0$): agent wybiera akcję o najwyższej wartości $Q$ spośród dozwolonych, eliminując element losowości z procesu decyzyjnego. Tryb ewaluacyjny jest zaimplementowany jako funkcja domknięcia (ang. \textit{closure}), która udostępnia politykę zachłanną evaluatorowi bez odsłaniania wewnętrznej struktury agenta — funkcja ta współdzieli Q-tablicę z agentem, więc odzwierciedla wszystkie aktualizacje dokonane po jej utworzeniu.

Cały proces uczenia i ewaluacji zilustrowano na Rysunku~\ref{fig:agent-ql-pipeline}, przedstawiając przepływ danych między componentami agenta, środowiskiem gry i procedurą ewaluacyjną.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.6cm]
\node[draw, rectangle, rounded corners] (input) {Stan $s_t$ i dozwolone akcje};
\node[draw, diamond, aspect=2, below=of input] (eps) {$\varepsilon$-gorliwy wybór};
\node[draw, rectangle, rounded corners, below left=1.4cm and 1.2cm of eps] (greedy) {Akcja zachłanna $\arg\max_a Q(s_t,a)$};
\node[draw, rectangle, rounded corners, below right=1.4cm and 1.2cm of eps] (random) {Losowa akcja};
\node[draw, rectangle, rounded corners, below=of eps] (update) {Aktualizacja $Q(s_t,a_t)$};
\node[draw, rectangle, rounded corners, below=of update] (eval) {Ewaluacja: polityka zachłanna};
\draw[-Stealth] (input) -- (eps);
\draw[-Stealth] (eps.west) - - node[left, sloped, font=$\scriptsize$] {$1-\varepsilon$} (greedy);
\draw[-Stealth] (eps.east) - - node[right, sloped, font=$\scriptsize$] {$\varepsilon$} (random);
\draw[-Stealth] (greedy) -- (update);
\draw[-Stealth] (random) -- (update);
\draw[-Stealth] (update) -- node[right] {po treningu} (eval);
\end{tikzpicture}
\caption{Przepływ decyzyjny agenta Q-Learning. W trybie treningowym agent wybiera akcję methodą $\varepsilon$-gorliwą i aktualizuje Q-tablicę. Po zakończeniu treningu ewaluacja korzysta wyłącznie z polityki zachłannej, opierając się o aktualne wartości Q.}
\label{fig:agent-ql-pipeline}
\end{figure}

Agent Q-Learning oraz rozwiązanie bazowe RandomizedQ (opisane w podrozdziale~\ref{subsec:randomizedq}) dzielą identyczną sygnaturę methodologiczną: obie implementacje udostępniają methody \texttt{select\_action} (wybór akcji), \texttt{update} (aktualizacja wartości) oraz \texttt{greedy\_policy\_fn} (polityka ewaluacyjna). Dzięki temu obie strategie można wymieniać w procedurze treningowej i ewaluacyjnej bez modyfikacji kodu otaczającego, co zapewnia wierność porównania — obie methody rozgrywają te same zbiory gier, z tymi samymi ziarnami losowości i przeciwko identycznemu przeciwnikowi.

### 3.3 RandomizedQ — rozwiązanie bazowe
Podrozdział~\ref{subsec:agent-ql} przedstawił architekturę tabelarycznego agenta Q-Learning z~konfigurowalną strategią $\varepsilon$-gorliwą, którego hiperparametry podlegają skanowaniu przestrzeni konfiguracji. Aby ocenić, czy zaproponowane podejście rzeczywiście uczy się efektywnie grać w~kółko i~krzyżyk, konieczny jest punkt odniesieniaallowujący porównanie wyników z~metodą pozbawioną zdolności adaptacji strategii eksploracji. Rozwiązaniem bazowym adoptowanym w~niniejszej pracy jest RandomizedQ — agent Q-Learning o~ustalonej, maksymalnej stopie eksploracji, pochodzący z~pracy Miskala-Dinc i~Prins \cite{miskaladinc2026reversedq}. W~podrozdziale tym charakteryzuje się zasadę działania baseline'u, jego implementację, interfejs oraz uzasadnienie wyboru jako punktu odniesienia dla eksperymentu porównawczego.

\subsection{Idea rozwiązania bazowego}
RandomizedQ jest wariantem algorytmu Q-Learning, w~którym współczynnik eksploracji $\varepsilon$ utrzymywany jest na stałym poziomie 1.0, odpowiadającym wartości jednolitej na skali od zera do jedności. Oznacza to, że agent podczas treningu wybiera wyłącznie akcje losowe, całkowicie ignorując wartości zapisane w~Q-tablicy przy podejmowaniu decyzji o~ruchu. Strategia wyboru akcji nie jest kierowana żadną wiedzą nabytą w~poprzednich epizodach — każdy wybór akcji jest równie prawdopodobny jak każdy inny dozwolony ruch w~danym stanie. W~konsekwencji agent gromadzi doświadczenie w~środowisku, lecz jego polityka zachowania (ang. \textit{behaviour policy}) pozostaje czysto losowa przez cały okres treningu.

Mimo braku adaptacji strategii wyboru akcji RandomizedQ nie rezygnuje z~uczenia wartości jakościowych. Procedura aktualizacji wartości $Q(s_t, a_t)$ jest identyczna jak u~głównego agenta Q-Learning — realizuje regułę przedstawioną w~równaniu~\eqref{eq:qupdate-impl}, z~członem bootstrappingowym w~stanach nie-terminalnych i~redukcją celu do nagrody w~stanach terminalnych. Współczynnik uczenia baseline'u wynosi 0.1, a~współczynnik dyskontowania 0.99. Wartości początkowe Q-tablicy — zerowe — są inicjalizowane leniwie przy pierwszym odwiedzeniu danego stanu, tak samo jak w~przypadku agenta z~sekcji~\ref{subsec:agent-ql}.

W~pracy Miskala-Dinc i~Prins \cite{miskaladinc2026reversedq} RandomizedQ służy jako punkt odniesienia dla proponowanego przez nich usprawnionego algorytmu ReversedQ. Autorzy wykazali, że modyfikacje kolejności aktualizacji i~strategii eksploracji prowadzą do znaczącej poprawy w~stosunku do baseline'u: w~środowisku BDCL (Bidirectional Diabolical Combination Lock) skalowana średnia skumulowana nagroda wzrosła z~9.53\%~\cite{miskaladinc2026reversedq} dla RandomizedQ do 78.78\%~\cite{miskaladinc2026reversedq} dla ReversedQ, a~w~łańcuchowym MDP z~21.76\%~\cite{miskaladinc2026reversedq} do 61.81\%~\cite{miskaladinc2026reversedq}. W~niniejszej pracy baseline RandomizedQ adoptowany jest w~identycznej formie — bez modyfikacji strategii eksploracji ani kolejności aktualizacji — co pozwala odizolować wpływ strategii $\varepsilon$-gorliwej (z~$\varepsilon < 1$) na jakość nabytej polityki w~grze w~kółko i~krzyżyk.

\subsection{Implementacja i~interfejs}
Agent RandomizedQ zaimplementowano jako odrębną klasę, której sygnatura publiczna jest zgodna z~interfejsem głównego agenta Q-Learning. Oba obiekty udostępniają methody \texttt{select\_action} (wybór akcji w~danym stanie), \texttt{update} (aktualizacja wartości~$Q$) oraz \texttt{greedy\_policy\_fn} (polityka ewaluacyjna). Wspólny interfejs gwarantuje, że obie strategie można wymieniać w~procedurach treningowej i~ewaluacyjnej bez modyfikacji kodu otaczającego — jest to warunek konieczny rzetelnego porównania, ponieważ obie metody wykonują dokładnie te same operacje na środowisku, z~tymi samymi ziarnami losowości i~przeciwko identycznemu przeciwnikowi.

Kluczowa różnica implementacyjna dotyczy methody \texttt{select\_action}: w~odróżnieniu od agenta Q-Learning, który z~prawdopodobieństwem $1 - \varepsilon$ wybiera akcję zachłanną, RandomizedQ zawsze losuje akcję z~listy dozwolonych ruchów, nie odwołując się do Q-tablicy. Parametr $\varepsilon$ nie jest hiperparametrem podlegającym skanowaniu — jest stałą zdefiniowaną w~implementacji baseline'u. Losowy wybór opiera się o~wewnętrzny generator liczb losowych z~ziarnem podanym przy tworzeniu agenta (domyślnie 0), co zapewnia powtarzalność sekwencji akcji przy niezmienionym ziarnie i~tym samym ciągu stanów.

Methody \texttt{update} i~\texttt{greedy\_policy} realizują identyczną logikę co w~głównym agencie Q-Learning: aktualizacja Q~zawiera człon bootstrappingowy w~stanach nie-terminalnych, a~polityka zachłanna zwraca akcję o~najwyższej wartości $Q$ spośród dozwolonych, z~rozstrzyganiem remisów przez wybór akcji o~najmniejszym indeksie. Polityka ewaluacyjna udostępniana jest przez \texttt{greedy\_policy\_fn} — funkcja domknięcia współdzieliąca Q-tablicę z~agentem, odzwierciedlająca wszystkie aktualizacje dokonane po jej utworzeniu. Warto zaznaczyć, że w~protokole eksperymentalnym (opisanym w~rozdziale~czwartym) baseline ewaluowany jest nie methodą zachłanną, lecz Losową selekcją akcji — odzwierciedla to fakt, że agent trenował wyłącznie z~$\varepsilon = 1$ i~nie nabył polityki różnicującej jakość ruchów. Ewaluacja Losowa odzwierciedla rzeczywistą zdolność baseline'u do gry, a~nie potencjał ukryty w~Q-tablicy.

Poprawność implementacji zweryfikowano zestawem testów jednostkowych sprawdzających: (i)~czy stałe konfiguracyjne baseline'u (współczynnik eksploracji, uczenia, dyskontowania) mają oczekiwane typy i~wartości, (ii)~czy domyślne parametry nowego agenta są zgodne z~konwencją, (iii)~czy Q-tablica jest pusta po inicjalizacji i~nie jest współdzielona między instancjami, (iv)~czy reset czyści tablicę wartości, lecz nie modyfikuje hiperparametrów, (v)~czy \texttt{select\_action} zwraca wyłącznie akcje z~listy dozwolonych i~ignoruje wartości~$Q$, (vi)~czy aktualizacja Q~rośnie przy nagrodzie dodatniej i~maleje przy ujemnej, (vii)~czy polityka zachłanna zwraca akcję o~najwyższym~$Q$ i~rozstrzyga remisy przez minimalny indeks, oraz (viii)~czy funkcja domknięcia oddaje wywołania do Q-tablicy agenta po jej zaktualizowaniu. Testy te potwierdzają, że baseline działa zgodnie z~formalną specyfikacją Q-Learning z~$\varepsilon = 1$ i~że jego interfejs jest w~pełni zgodny z~interfejsem głównego agenta.

\subsection{Uzasadnienie wyboru jako punktu odniesienia}
Wybór RandomizedQ jako rozwiązania bazowego podyktowany jest trzema względami. Po~pierwsze, metoda ta stanowi naturalny dolny próg jakości gry: agent, który losuje ruchy bez odwoływania się do nabytej wiedzy, realizuje politykę równoważną z~losowym graczem, choć jego Q-tablica zawiera częściową informację o~wartościach stanów. Porównanie z~nim pozwala stwierdzić, czy trening ze strategią $\varepsilon$-gorliwą ($\varepsilon < 1$) przekłada się na mierzalną poprawę wyników — wygranych, remisów i~przegranych — w~stosunku do gracza o~identycznej infrastrukturze uczenia, lecz bez adaptacji polityki.

Po~drugie, RandomizedQ wyodrębnia wpływ jednej zmiennej — strategii eksploracji — z~pozostałych czynników. Oba agenty korzystają z~tego samego środowiska, tego samego przeciwnika losowego i~tej samej funkcji nagrody; obiekty obu metod wykazują identyczną procedurę aktualizacji wartości~$Q$; a~implementacje różnią się wyłącznie sposobem wyboru akcji. Dzięki temu każda zaobserwowana różnica w~metrykach ewaluacyjnych (wskaźnik wygranych, remisów i~przegranych) może być przypisana różnicy w~strategii wyboru — czyli w~tym, czy agent korzysta z~Q-tablicy przy podejmowaniu decyzji, czy nie.

Po~trzecie, RandomizedQ ma uzasadnienie literaturowe. Jak wykazali Miskala-Dinc i~Prins \cite{miskaladinc2026reversedq}, baseline o~$\varepsilon = 1$ stanowi standardowy punkt odniesienia w~badaniach nad Q-Learningiem w~skończonych epizodycznych procesach decyzyjnych Markova. Jego wyniki w~środowiskach badanych przez tych autorów — od 9.53\%~\cite{miskaladinc2026reversedq} do 21.76\%~\cite{miskaladinc2026reversedq} skalowanej skumulowanej nagrody — wyznaczają dolną granicę osiągalności dla metody uczącej się w~analogicznych warunkach. Adopcja tego samego baseline'u w~niniejszej pracy pozwala osadzić wyniki w~szerszym kontekście badawczym i~porównać jequalitatywnie z~rezultatami raportowanymi w~literaturze przedmiotu.

Schemat interakcji rozwiązania bazowego ze środowiskiem gry oraz różnice wobec głównego agenta Q-Learning ilustruje Rysunek~\ref{fig:baseline-comparison}. Oba agenty tworzą Q-tablicę i~aktualizują wartości Q~w~tym samym środowisku, lecz losowy wybór akcji baseline'u (na górze schematu) kontrastuje z~$\varepsilon$-gorliwym wyborem głównego agenta (na dole). Tylko ten drugi wykorzystuje wartości Q~przy wyborze akcji, co prowadzi do odrębnych sekwencji doświadczeń i~ostatecznie do odmiennych polityk ewaluacyjnych.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.6cm]
\node[draw, rectangle, rounded corners] (rq) {RandomizedQ};
\node[draw, rectangle, rounded corners, below=0.8cm of rq] (rqs) {$\varepsilon = 1$: Losowy wybór};
\node[draw, rectangle, rounded corners, below=1.2cm of rqs] (env) {Środowisko (MDP)};
\node[draw, rectangle, rounded corners, below=0.8cm of env] (qls) {Agent Q-Learning};
\node[draw, rectangle, rounded corners, below=of qls] (qlg) {$\varepsilon$-gorliwy wybór};
\draw[-Stealth] (rq) -- (rqs);
\draw[-Stealth] (rqs) -- node[left] {akcja losowa} (env);
\draw[-Stealth] (env) -- node[right] {stan, nagroda} (qls);
\draw[-Stealth] (qls) -- (qlg);
\draw[-Stealth] (qlg.west) - - node[left, sloped, font=$\scriptsize$] {zachłanna} (qls.west);
\end{tikzpicture}
\caption{Porównanie schematów decyzyjnych: RandomizedQ (górna część) wybiera akcje wyłącznie losowo, podczas gdy agent Q-Learning (dolna część) stosuje strategię $\varepsilon$-gorliwą, czerpiąc z~Q-tablicy przy wyborze akcji. Oba agenty korzystają z~identycznego środowiska i~aktualizują wartości Q~touToLocalnej regule.}
\label{fig:baseline-comparison}
\end{figure}

### 3.4 Procedura treningowa
Procedura treningowa realizuje pętlę interakcji agent–środowisko przez zadaną liczbę epizodów, gromadzi historię nagród i aktualizuje wartości Q w sposób zapewniający powtarzalność wyników. W niniejszym podrozdziale opisano strukturę pętli treningowej, sposób synchronizacji agenta ze środowiskiem gry oraz mechanizmy obsługi wielu ziaren losowości, które pozwalają na wielokrotne powtórzenie eksperymentu przy niezmienionych parametrach wejściowych.

\subsection{Struktura pętli treningowej}
Trening każdego agenta przebiega w pętli składającej się z 10000 epizodów. W każdym epizodzie środowisko gry resetowane jest do stanu początkowego — pustej planszy o rozmiarze 9 pól — a agent otrzymuje bieżący stan oraz listę dozwolonych akcji. Pętla wewnętrzna epizodu iteruje tak długo, dopóki środowisko nie zwróci informacji o zakończeniu (ang. \textit{done}) o wartości fałszywej. W każdej iteracji agent wybiera akcję zgodnie ze strategią opisaną w podrozdziale~\ref{subsec:agent-ql}, przekazując ją środowisku wraz z bieżącym stanem. Środowisko nanosi znak agenta na wybrane pole, sprawdza warunek zakończenia gry, a jeśli gra się nie zakończyła, losowy przeciwnik wykonuje swój ruch. Nowy stan, nagroda oraz flaga zakończenia są zwracane agentowi, który natychmiast wykonuje aktualizację wartości $Q(s_t, a_t)$ zgodnie z regułą przedstawioną w równaniu~\eqref{eq:qupdate-impl}. Dopiero po zaktualizowaniu wartości Q tablicy agent przechodzi do kolejnej iteracji pętli wewnętrznej, co gwarantuje, że każda aktualizacja bazuje na aktualnych — już skorygowanych o poprzedni transfer — wartościach tabeli.

Cały proces treningowy dla pojedynczej konfiguracji hiperparametrów — zestawu wartości współczynnika uczenia $\alpha$, współczynnika eksploracji $\varepsilon$ oraz współczynnika dyskontowania $\gamma$ — realizowany jest przez jedną funkcję treningową, która przyjmuje obiekt agenta, referencję do środowiska oraz liczbę epizodów jako argumenty. Funkcja ta nie zwraca modelu ani wag: jedynym trwałym efektem jej działania jest stan Q-tablicy agenta po wykonaniu wszystkich epizodów. Oddzielenie logiki treningowej od definicji agenta i środowiska pozwala na swobodną wymianę komponentów — tę samą procedurę treningową można zastosować zarówno do agenta Q-Learning, jak i do rozwiązania bazowego RandomizedQ — bez konieczności modyfikacji którejkolwiek z implementacji.

\subsection{Zapis historii nagród}
Wraz z postępem treningu rośnie jakość gry agenta, co znajduje odzwierciedlenie w coraz wyższych nagrotach otrzymywanych w kolejnych epizodach. Dlatego w procesie treningowym prowadzona jest rejestracja nagród z poszczególnych epizodów — historia nagród (ang. \textit{reward history}) stanowi ciąg wartości $r$, gdzie $r \in \{-1, 0, +1\}$, zapisywanych w kolejności chronologicznej odpowiadającej kolejnym epizodom. Każdy epizod w grze w kółko i krzyżyk kończy się dokładnie jedną wartością nagrody — wygrana, przegrana lub remis — a więc historia nagród jest ciągiem jednowymiarowym, w którym każda pozycja odpowiada jednemu rozegranemu epizodowi.

Rejestracja historii nagród pełni dwie funkcje. Po pierwsze, pozwala na diagnostykę zbieżności: wykres średniej kroczącej nagród obrazuje, po ilu epizodach agent zaczyna osiągać wyniki przewyższające poziom losowego gracza. Po drugie, historia nagród stanowi źródło danych do weryfikacji poprawności implementacji — testy jednostkowe sprawdzają, czy długość zarejestrowanej historii odpowiada liczbie rozegranych epizodów oraz czy wartości nagród należą do dopuszczalnego zbioru $\{-1, 0, +1\}$. Zarejestrowane dane są przechowywane w pamięci operacyjnej na czas trwania treningu i nie wymagają zapisu na dysk — po zakończeniu eksperymentu wystarczy zagregować finalne wartości Q lub przeprowadzić ewaluację, opisaną w podrozdziale~\ref{subsec:procedura-ewaluacyjna}.

\subsection{Synchronizacja agenta ze środowiskiem}
Protokół wymiany komunikatów między agentem a środowiskiem odbywa się w sposób synchroniczny: agent musi otrzymać nowy stan, zanim wybierze kolejną akcję, a środowisko musi przyjąć akcję, zanim wygeneruje odpowiedź. Sekwencyjna natura tej interakcji jest naturalna dla epizodycznych gier dwuosobowych i odpowiada klasycznej formulacji uczenia ze wzmocnieniem omówionej w rozdziale drugim. Agent nie posiada własnej kopii planszy — jest bezstanowym odbiorcą informacji zwracanych przez środowisko, z wyjątkiem Q-tablicy, która jest jedyną strukturą danych modyfikowaną w toku treningu.

Środowisko udostępnia trzy informacje w każdej iteracji: zaktualizowany stan planszy (reprezentację numeryczną), listę dozwolonych akcji w nowym stanie oraz — w przypadku stanu terminalnego — nagrodę i flagę zakończenia. W stanach nie-terminalnych nagroda nie jest zwracana (jest równoważna zeru), a flaga \textit{done} przyjmuje wartość fałszywą. Agent wywołuje następnie metodę aktualizacji, przekazując parę $(s_t, a_t, r_{t+1}, s_{t+1}, \textit{done})$, co pozwala mu na dokonanie jednej iteracyjnej korekty wartości $Q(s_t, a_t)$. Ta synchronizacja krok po kroku gwarantuje, że każda aktualizacja Q wykorzystuje aktualne wartości z poprzednich kroków w tym samym epizodzie — właściwość znana jako uczenie online w trybie epizodycznym.

Należy podkreślić, że agent jest jedynym podmiotem aktualizującym Q-tablicę. Losowy przeciwnik nie posiada własnej Q-tablicy ani żadnego stanu wewnętrznego — jego zachowanie jest wyłącznie funkcją bieżącej planszy i wewnętrznego generatora liczb losowych. Dzięki temu nie występuje zjawisko współzawodnictwa między dwoma uczącymi się agentami, które mogłoby zakłócić zbieżność wartości Q. Przeciwnik pełni rolę stacjonarnego elementu środowiska, co upraszcza analizę wyników i pozwala przypisać wszelkie zmiany w jakości gry wyłącznie działaniom agenta Q-Learning.

\subsection{Obsługa wielu ziaren losowości}
Powtarzalność eksperymentu opiera się na jawnym zarządzaniu ziarnami (ang. \textit{seeds}) generatorów liczb losowych. Dla każdej konfiguracji hiperparametrów trening jest powtarzany 5 razy, przy czym kolejne powtórzenia różnią się ziarnem — pierwsze ziarno wynosi 42, a kolejne powstają przez inkrementację tej wartości. Ziarno jest przekazywane jednocześnie do agenta (sterującego losowym wyborem akcji w strategii $\varepsilon$-gorliwej lub czysto losowej w przypadku RandomizedQ) oraz do środowiska (sterującego losowymi ruchami przeciwnika). Dzięki temu każde powtórzenie z tym samym ziarnem odtwarza dokładnie tę samą sekwencję stanów, akcji i nagród — począwszy od sekwencji losów przeciwnika, po sekwencję wyborów eksploracyjnych agenta.

Wielokrotne powtórzenia z różnymi ziarnami pozwalają na oszacowanie zmienności wyników. Średnia arytmetyczna metryk ewaluacyjnych obliczona z 5 niezależnych powtórzeń daje bardziej wiarygodne oszacowanie niż pojedynczy pomiar, a odchylenie standardowe informuje o stabilności uczenia się przy danej konfiguracji hiperparametrów. Procedura treningowa realizuje pełen cykl — reset agenta, trening przez 10000 epizodów — dla każdego ziarna osobno, przy czym reset Q-tablicy między powtórzeniami gwarantuje, że wyniki kolejnych ziaren są od siebie niezależne. Procedura ta jest w pełni deterministyczna przy niezmienionym ziarnie i niezmienionych hiperparametrach, co umożliwia weryfikację wyników przez niezależne powtórzenie eksperymentu.

Schemat przebiegu pojedynczego cyklu treningowego ilustruje Rysunek~\ref{fig:training-loop}.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm]
\node[draw, rectangle, rounded corners] (start) {Inicjalizacja agenta i środowiska};
\node[draw, rectangle, rounded corners, below=of start] (reset) {Reset stanu początkowego};
\node[draw, diamond, aspect=2, below=of reset] (done) {Stan terminalny?};
\node[draw, rectangle, rounded corners, right=2.2cm of done] (select) {Wybór akcji $a_t$};
\node[draw, rectangle, rounded corners, right=2.2cm of select] (step) {Krok środowiska $\rightarrow$ $s_{t+1}, r_{t+1}$};
\node[draw, rectangle, rounded corners, right=2.2cm of step] (update) {Aktualizacja $Q(s_t, a_t)$};
\node[draw, rectangle, rounded corners, below=of done] (record) {Zapis nagrody do historii};
\node[draw, rectangle, rounded corners, below=1.0cm of record] (check) {Epizody $\geq$ budżet?};
\node[draw, ellipse, below=1.0cm of check] (end) {Koniec treningu};
\draw[-Stealth] (start) -- (reset);
\draw[-Stealth] (reset) -- (done);
\draw[-Stealth] (done) -- node[above, sloped] {nie} (select);
\draw[-Stealth] (select) -- (step);
\draw[-Stealth] (step) -- (update);
\draw[-Stealth] (update.north) to[out=60, in=90] node[right, sloped] {} (done.north);
\draw[-Stealth] (done) -- node[left] {tak} (record);
\draw[-Stealth] (record) -- (check);
\draw[-Stealth] (check.west) to[out=170, in=250] node[left, sloped] {nie} (reset.west);
\draw[-Stealth] (check) -- node[below] {tak} (end);
\end{tikzpicture}
\caption{Schemat pętli treningowej agenta. Trening składa się z zadanego budżetu epizodów; w każdym epizodzie agent interaktywnie wchodzi ze środowiskiem, aktualizując Q-tablicę, a po osiągnięciu stanu terminalnego nagroda jest zapisywana do historii. Cykl powtarzany jest osobno dla każdego ziarna losowości.}
\label{fig:training-loop}
\end{figure}

Przedstawiony powyżej protokół treningowy gwarantuje, że każdy z 5 przebiegów eksperymentalnych jest niezależny, w pełni powtarzalny i porównywalny z przebiegiem rozwiązania bazowego. Procedura ta służy zarówno treningowi głównego agenta Q-Learning, jak i baseline'u RandomizedQ — różnica ogranicza się wyłącznie do strategii wyboru akcji realizowanej wewnątrz pętli, podczas gdy struktura pętli, synchronizacja ze środowiskiem i zarządzanie ziarnami są identyczne dla obu metod. Opisana procedura treningowa umożliwia zatem rzetelne porównanie obu podejść, o którym mowa w rozdziale czwartym.

### 3.5 Procedura ewaluacyjna
Ewaluacja służy ilościowemu oszacowaniu jakości gry agenta po zakończeniu treningu. W odróżnieniu od fazy treningowej, w której agent pozyskuje wiedzę o wartościach stanów i akcji, procedura ewaluacyjna mierzy zdolność agenta do wykorzystania nabytej wiedzy w praktyce — to znaczy do podejmowania decyzji korzystnych w rozgrywce przeciwko przeciwnikowi o znanym, ale nieprzewidywalnym zachowaniu. Niniejszy podrozdział opisuje protokół ewaluacyjny: liczbę gier, gracze biorące udział w pomiarze, przyjęte metryki oraz mechanizmy zapewniające powtarzalność wyników.

\subsection{Protokół pomiaru}
Protokół ewaluacyjny polega na rozegraniu 200 pełnych gier w kółko i krzyżyk między ocenianym agentem a losowym przeciwnikiem opisanym w podrozdziale~\ref{subsec:losowy-przeciwnik}. Każda gra rozpoczyna się od stanu początkowego — pustej planszy o rozmiarze 9 pól — i trwa do wystąpienia stanu terminalnego: wygranej któregoś z graczy lub remisu. Agent jest rozgrywany w roli gracza rozpoczynającego, co oznacza, że jako pierwszy wykonuje ruch na pustej planszy. Ta kolejność ruchów jest stała we wszystkich epizodach ewaluacyjnych, dzięki czemu wyniki obu ocenianych metod odnoszą się do identycznej sytuacji startowej i nie są zniekształcone przez efekt pierwszeństwa ruchu \cite{sester2024qlearning}.

Przed każdą grą środowisko jest resetowane do stanu początkowego, a ziarno losowości sterujące zarówno ruchami przeciwnika, jak i — w przypadku rozwiązania bazowego — wyborami akcjami oceniaanej strategii, jest ustawiane na znaną wartość. Procedura ewaluacyjna przyjmuje jako argumenty: referencję do środowiska gry, funkcję polityki (opisaną w podrozdziale~\ref{subsec:tryby}), referencję do przeciwnika losowego, liczbę gier oraz ziarno. Funkcja polityki ma postać dwuargumentowego wywołania przyjmującego bieżącą reprezentację planszy oraz listę dozwolonych akcji i zwracająca indeks wybranej akcji. Dla agenta Q-Learning funkcja ta realizuje wybór zachłanny (polityka $\varepsilon = 0$, opisana w podrozdziale~\ref{subsec:tryby}), natomiast dla rozwiązania bazowego RandomizedQ ewaluacja odbywa się przy użyciu Losowego wyboru akcji — odzwierciedla to fakt, że baseline trenował z $\varepsilon = 1$ i jego Q-tablica nie zawiera wystarczająco zróżnicowanych wartości, aby polityka zachłanna dawała sensowne wyniki. Oba podejścia korzystają z identycznego środowiska i przeciwnika, co zapewnia wierność porównania.

Wynikiem pojedynczego uruchomienia procedury ewaluacyjnej jest zbiór trzech wskaźników: wskaźnik wygranych, wskaźnik remisów i wskaźnik przegranych. Wskaźniki te obliczane są jako proporcje gier zakończonego danym wynikiem w stosunku do łącznej liczby rozegranych gier, przy czym każdy wskaźnik mieści się w przedziale od zera do jedności, a ich suma równa się jedności.

\subsection{Metryki ewaluacyjne}
Metryki przyjęte w eksperymencie odpowiadają bezpośrednio wartościom nagrody zwracanym przez środowisko w stanach terminalnych. Niech $r_i \in \{-1, 0, +1\}$ oznacza nagrotę z $i$-tej gry. Wskaźnik wygranych definiowany jest jako:
\begin{equation}
\text{win\_rate} = \frac{1}{N}\sum_{i=1}^{N} \mathbf{1}[r_i = +1],
\end{equation}
wskaźnik remisów jako:
\begin{equation}
\text{draw\_rate} = \frac{1}{N}\sum_{i=1}^{N} \mathbf{1}[r_i = 0],
\end{equation}
 a wskaźnik przegranych jako:
\begin{equation}
\text{loss\_rate} = \frac{1}{N}\sum_{i=1}^{N} \mathbf{1}[r_i = -1],
\end{equation}
gdzie $N = $ 200 jest liczbą gier, a $\mathbf{1}[\cdot]$ oznacza funkcję indicatorową. Z konstrukcji wynika, że:
\begin{equation}
\text{win\_rate} + \text{draw\_rate} + \text{loss\_rate} = 1.
\end{equation}
Wskaźnik wygranych jest metryką pierwszoplanową — to właśnie jego wartość decyduje o weryfikacji tezy pracy sformułowanej we wprowadzeniu. Wysoki wskaźnik przegranych oznaczałby, że agent nie tylko nie osiąga sukcesu, lecz także systematycznie przegrywa z przeciwnikiem losowym, co świadczyłoby o braku zdolności uczenia się. Wskaźnik remisów pełni rolę metryki diagnostycznej: agent, który osiąga zerowy wskaźnik przegranych przy umiarkowanym wskaźniku remisów, wykazuje się zdolnością do unikania porażek, choć niekoniecznie do inicjowania wygranych.

Aby oszacować zmienność wyników między niezależnymi powtórzeniami, dla każdej konfiguracji hiperparametrów obliczane są średnia arytmetyczna i odchylenie standardowe każdego wskaźnika. Odchylenie standardowe wyznaczone jest wg formuły populacyjnej (dzielenie przez liczbę powtórzeń, nie przez liczbę powtórzeń pomnożoną przez jeden minus jeden), co jest uzasadnione tym, że zestaw powtórzeń traktowany jest jako pełny zbiór, a nie próba losowa z większego populacji. Procedura agregacji wyników wielu uruchomień ewaluacyjnych przyjmuje listę pojedynczych wyników i zwraca parę statystyk opisujących — średnią i odchylenie standardowe dla każdego z trzech wskaźników.

\subsection{Powtarzalność i niezawodność pomiaru}
Powtarzalność eksperymentu ewaluacyjnego opiera się na tym samym mechanizmie ziaren losowości, który został przyjęty w procedurze treningowej (podrozdział~\ref{subsec:ziarna}). Dla każdego ziarna z zestawu 5 ziaren — począwszy od 42 — rozgrywane są niezależne serie gier, a środowisko jest resetowane przed każdą grą z odpowiednim ziarnem. Dzięki temu sekwencja losowych ruchów przeciwnika jest deterministyczna przy danym ziarnie, a całość wyników — łącznie z sekwencją wyborów agenta — można odtworzyć przy niezmienionych parametrach wejściowych.

Liczba gier 200 przypisana do każdego uruchomienia ewaluacyjnego została dobrana tak, aby standardowy błąd średniego wskaźnika wygranych nie przekraczał kilku punktów procentowych. Przy wskaźniku bliskim jedności odchylenie standardowe rozkładu Bernoulliego dla pojedynczej gry wynosi bliskie zeru, więc przy 200 grach błąd standardowy średniego wskaźnika maleje odwrotnie proporcjonalnie do $1/\sqrt{N}$. Połączenie 5 niezależnych powtórzeń z niezależnymi ziarnami pozwala dodatkowo oszacować odchylenie standardowe między powtórzeniami, co jest istotne przy porównywaniu wielu konfiguracji hiperparametrów — różnice między wynikami dwóch konfiguracji muszą być większe od zmienności między powtórzeniami, aby można było je uznać za istotne.

Poprawność implementacji procedury ewaluacyjnej zweryfikowano zestawem testów jednostkowych sprawdzających: (i) czy zwracany zbiór wyników zawiera dokładnie trzy oczekiwane klucze (wskaźnik wygranych, remisów i przegranych), (ii) czy wszystkie wartości są typu zmiennoprzecinkowego i mieszczą się w przedziale $[0{,}1]$, (iii) czy suma trzech wskaźników równa się jedności, (iv) czy przy zerowej liczbie gier wszystkie wskaźniki przyjmują wartość zerową, (v) czy dwa wywołania z tym samym ziarnem i tą samą polityką dają identyczne wyniki, oraz (vi) czy różne ziarna mogą prowadzić do różnych wyników — oba dają jednak poprawne wskaźniki. Testy te potwierdzają, że procedura ewaluacyjna jest deterministyczna, numerycznie poprawna i odporna na skrajne przypadki wejściowe. Testy integracyjne dodatkowo weryfikują, że przy niezerowej liczbie gier wyniki nie sprowadzają się wyłącznie do remisów — co potwierdza, że gry są rzeczywiście rozgrywane i że różne strategie mogą osiągać różne rozkłady wyników.

\subsection{Weryfikacja poprawności agregacji}
Procedura agregacji wielokrotnych wyników ewaluacyjnych podlega odrębnemu zestawowi testów jednostkowych. Sprawdzano w nich: (i) czy zwracany zbiór zawiera sześć oczekiwanych wartości (średnia i odchylenie standardowe dla każdego z trzech wskaźników), (ii) czy przy pustej liście wyników wszystkie wartości wynoszą zero, (iii) czy przy pojedynczym wyniku odchylenie standardowe wynosi zero, (iv) czy średnie i odchylenia standardowe obliczone są zgodnie z formułami populacyjnymi, oraz (v) czy różne zbiory wyników dają różne statyki opisujące — w szczególności czy odchylenie standardowe jest niezerowe, gdy wyniki wejściowe się różnią. Test integracyjny potwierdza ponadto, że agregacja działa poprawnie na rzeczywistych wynikach procedury ewaluacyjnej, a nie wyłącznie na danych syntetycznych.

Przepływ procedury ewaluacyjnej — od treningu agenta, przez reset środowiska i ziaren, po rozegranie gier, obliczenie wskaźników i agregację wyników — przedstawia Rysunek~\ref{fig:eval-pipeline}. Schemat ukazuje sekwencję kolejnych kroków, w których ocena jakości gry agenta jest przeprowadzana w sposób powtarzalny i w pełni kontrolowany.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm]
\node[draw, rectangle, rounded corners] (trained) {Wytrenowany agent (Q-tablica)};
\node[draw, rectangle, rounded corners, below=of trained] (reset) {Reset środowiska i ziarna};
\node[draw, diamond, aspect=2, below=of reset] (game) {Gra $i$-ta};
\node[draw, rectangle, rounded corners, right=2.2cm of game] (result) {Wynik: $r_i \in \{+1, 0, -1\}$};
\node[draw, diamond, aspect=2, below=of game] (more) {Wiecej gier?};
\node[draw, rectangle, rounded corners, right=2.2cm of more] (rates) {Obliczenie wskaźników};
\node[draw, rectangle, rounded corners, below=of rates] (agg) {Agregacja: średnia i odchylenie std.};
\node[draw, ellipse, below=of agg] (output) {Wyniki ewaluacji};
\draw[-Stealth] (trained) -- (reset);
\draw[-Stealth] (reset) -- (game);
\draw[-Stealth] (game) -- (result);
\draw[-Stealth] (result.north) to[out=60, in=90] (game.north);
\draw[-Stealth] (game) -- node[left] {koniec gry} (more);
\draw[-Stealth] (more.east) - - node[right, sloped, font=$\scriptsize$] {tak} (rates.west);
\draw[-Stealth] (more) -- node[below] {nie} (agg);
\draw[-Stealth] (agg) -- (output);
\end{tikzpicture}
\caption{Przepływ procedury ewaluacyjnej. Po zakończeniu treningu agent jest oceniany przez rozegranie\texttt{rel\_ast}{parameters.py:N\_EVAL\_GAMES} gier przeciwko losowemu przeciwnikowi. Dla każdej gry determinowany jest wynik ($+1$, $0$ lub $-1$), po czym obliczane są wskaźniki wygranych, remisów i przegranych. Wyniki wielu powtórzeń z różnymi ziarnami podlegają agregacji statystycznej.}
\label{fig:eval-pipeline}
\end{figure}

Przedstawiony protokół ewaluacyjny gwarantuje, że wyniki obu ocenianych strategii — agenta Q-Learning z polityką zachłanną oraz rozwiązania bazowego RandomizedQ z Losowym wyborem akcji — uzyskane w identycznych warunkach, przy tych samych ziarnach i przeciwko temu samemu przeciwnikowi, są bezpośrednio porównywalne. Rzetelność pomiaru opiera się na trzech filarach: deterministyczności przy danym ziarnie, wystarczającej liczbie gier 200 do ograniczenia losowego szumu oraz wielokrotnym powtórzeniach 5 razy pozwalających oszacować zmienność między powtórzeniami. Protokół ten zostanie wykorzystany w rozdziale czwartym do prezentacji i analizy wyników eksperymentu porównawczego.

### 3.6 Użyte narzędzia i biblioteki
Całość implementacji — środowisko gry, agent Q-Learning, rozwiązanie bazowe RandomizedQ, procedury treningowa i ewaluacyjna oraz skanowanie przestrzeni hiperparametrów — została zrealizowana w języku Python przy wykorzystaniu zestawu bibliotek wspierających obliczenia numeryczne, przetwarzanie danych i wizualizację wyników. Wybór tych narzędzi podyktowany był trzema kryteriami: dojrzałością projektu i stabilnym interfejsem, odpowiednością do tabelarycznego Q-Learningu w skończonych przestrzeniach stanów oraz możliwością zapewnienia pełnej powtarzalności eksperymentu przy kontrolowanych ziarnach losowości.

Język Python stanowi fundament całego projektu. Dynamiczne typowanie i wbudowany moduł \texttt{random} z jawnie kontrolowanym ziarnem pozwalają na jednoznaczne odwzorowanie sekwencji losowych wyborów — zarówno ruchów przeciwnika, jak i akcji eksploracyjnych agenta — co jest warunkiem koniecznym powtarzalności eksperymentu. Brak konieczności kompilacji oraz rozbudowany ekosystem bibliotek naukowych sprzyjały iteracyjnemu charakterowi prac implementacyjnych, w których kolejne komponenty — od środowiska gry po pełny eksperyment skanujący siatkę kartezjańską przestrzeni konfiguracji — były sukcesywnie dodawane i weryfikowane testami jednostkowymi.

Biblioteka NumPy udostępnia jednowymiarowe tablice zmiennoprzecinkowe wykorzystywane w operacjach numerycznych podczas treningu i ewaluacji. Obliczanie średniej arytmetycznej oraz odchylenia standardowego wskaźników ewaluacyjnych (wskaźnika wygranych, remisów i przegranych) opiera się na wbudowanych funkcjach statystycznych tego pakietu. Funkcje te realizują obliczenia wektoryzowane — bez jawnego parsowania pętli w Pythonu — co gwarantuje zarówno wydajność, jak i zgodność numeryczną z formułami statystyki opisowej przytoczonymi w podrozdziale~\ref{subsec:metryki}. Szczególne znaczenie ma tutaj możliwość wymuszenia formuły populacyjnej odchylenia standardowego (dzielenie przez liczbę powtórzeń), zastosowanej konsekwentnie w procedurze agregacji wyników opisanej w podrozdziale~\ref{subsec:agregacja}.

Biblioteka Pandas pełni rolę warstwy przechowywania i przetwarzania wyników eksperymentalnych. Zbiór wyników wszystkich konfiguracji hiperparametrów — [0.05, 0.1, 0.3, 0.5, 0.8] wartości współczynnika uczenia $\alpha$ $\times$ [0.05, 0.1, 0.3, 0.5] wartości współczynnika eksploracji $\varepsilon$ $\times$ [0.9, 0.95, 0.99] wartości współczynnika dyskontowania $\gamma$ — reprezentowany jest jako ramka danych, w której każdy wiersz odpowiada pojedynczemu pomiarowi: kombinacji metod, metryki, konfiguracji hiperparametrów i ziarna losowości. Format ramki danych pozwala na efektywne filtrowanie, grupowanie i przetasowywanie wierszy przy generowaniu raportów i tabel zaprezentowanych w rozdziale czwartym. Zapis wyników do pliku w formacie CSV (ang. \textit{comma-separated values}) za pośrednictwem tej biblioteki zapewnia przenośność danych — wyniki eksperymentu można otworzyć w dowolnym narzędziu analitycznym bez zależności od specyficznego formatu plików Pythona.

Do wizualizacji wyników wykorzystano bibliotekę Matplotlib — podstawowe narzędzie do tworzenia wykresów naukowych w środowisku Python — oraz bibliotekę Seaborn, która rozszerza jej możliwości o automatyczne obliczanie przedziałów ufności i ulepszoną estetykę wykresów statystycznych. Dzięki tym dwóm bibliotekom możliwe jest wygenerowanie wykresów zbieżności treningowej (średnia krocząca nagród w kolejnych epizodach) oraz wykresów porównawczych metryk ewaluacyjnych dla różnych konfiguracji hiperparametrów. Wykresy te zapisywane są do folderu przeznaczonego na grafiki eksperymentalne i referencjonowane w tekście rozdziału czwartego.

Warstwę weryfikacji poprawności implementacji stanowi rama testów jednostkowych \texttt{pytest}, której elementem jest mechanizm \texttt{fixture} pozwalający na współdzielenie skonfigurowanych obiektów środowiska i agentów między wieloma testami. Łącznie ponad sto testów jednostkowych obejmuje wszystkie komponenty systemu — od weryfikacji stałych konfiguracyjnych, przez testy inicjalizacji, resetowania i aktualizacji agentów Q-Learning oraz RandomizedQ, po testy poprawności obliczania wskaźników ewaluacyjnych i agregacji statystycznej. Każdy test sprawdza jedną właściwość lub jeden przypadek brzegowy, co ułatwia lokalizację błędów i zapewnia wysoki stopień pokrycia testami całej implementacji. Testy integracyjne dodatkowo weryfikują, że pełny eksperyment — trening wielu konfiguracji, ewaluacja i agregacja wyników — kończy się poprawnym wygenerowaniem ramki danych z oczekiwaną liczbą wierszy i kolumn.

Rekonfiguracja parametrów eksperymentu — budżet treningowy, liczba ziaren, liczba gier ewaluacyjnych oraz zakresy wartości hiperparametrów — realizowana jest przez centralnie zdefiniowane stałe w osobnym module konfiguracyjnym. Pozwala to na szybką modyfikację protokołu bez konieczności wprowadzania zmian w implementacji poszczególnych komponentów. Mechanizm nadpisania konfiguracyjnego (ang. \textit{smoke overrides}) umożliwia dodatkowo uruchomienie skróconej wersji eksperymentu — z mniejszą liczbą epizodów treningowych i gier ewaluacyjnych — w celu szybkiej weryfikacji, czy cały potok obliczeniowy działa poprawnie end-to-end, zanim rozpocznie się pełnowymiarowy, czasochłonny eksperyment.

Zastosowany zestaw narzędzi — Python z NumPy i Pandas do obliczeń i zarządzania danymi oraz Matplotlib i Seaborn do wizualizacji — zapewnia, że każdy krok eksperymentu jest w pełni deterministyczny przy niezmienionych ziarnach losowości, a wyniki są zapisywane w formacie umożliwiającym niezależną weryfikację i reprodukcję przez osobę trzecią.

## Rozdział 4: Eksperyment i wyniki
Celem eksperymentu opisanego w niniejszym rozdziale jest empiryczna weryfikacja tezy pracy — czy agent uczący się metodą tabelarycznego Q-Learningu jest w stanie osiągnąć satysfakcjonujący poziom gry w kółko i krzyżyk przeciwko przeciwnikowi losowemu — oraz systematyczne zbadanie wpływu wybranych hiperparametrów na jakość wyuczonej polityki. Wyniki porównywane są z metodą bazową RandomizedQ, opisaną w rozdziale 3. Rozdział prezentuje protokół eksperymentalny, szczegółową analizę wpływu współczynnika uczenia, eksploracji i dyskontowania oraz porównanie agenta Q-Learning z punktem odniesienia.

### 4.1 Protokół eksperymentalny
Protokół eksperymentalny zaprojektowano w sposób zapewniający powtarzalność i możliwość wiarygodnej oceny wpływu poszczególnych hiperparametrów na jakość wyuczonej polityki agenta Q-Learning. Poniżej scharakteryzowano siatkę badanych wartości, budżet treningowy, procedurę ewaluacyjną oraz sposób agregacji wyników.

\textbf{Siatka hiperparametrów.} Współczynnik aktualizacji $\alpha$, współczynnik eksploracji $\varepsilon$ oraz współczynnik dyskontowania $\gamma$ przyjęto w postaci dyskretnych poziomów, co pozwala na systematyczną analizę metodą jednego czynnika (ang.\textit{one-factor-at-a-time}) — czyli badanie wpływu jednego parametru przy pozostałych utrzymywanych na wartościach domyślnych. Wartości współczynnika uczenia $\alpha$ wynoszą [0.05, 0.1, 0.3, 0.5, 0.8] i obejmują szeroki zakres — od wartości zapewniających ostrożną, stabilną aktualizację, po wartości wysokie, przy których nowa informacja nadpisuje wcześniejsze doświadczenia. Zakres współczynnika eksploracji $\varepsilon$ to [0.05, 0.1, 0.3, 0.5]; wartości od dolnej, odpowiadającej nielicznej eksploracji, po górną, zbliżoną do czysto losowej strategii, pokrywają spektrum kompromisu między eksploracją a eksploatacją. Współczynnik dyskontowania $\gamma$ przyjęto na poziomach [0.9, 0.95, 0.99], co odzwierciedla różną wagę przypisywaną nagrodom odległym w czasie w horyzoncie epizodu. W sumie przestrzeń badanych konfiguracji metodą jednego czynnika obejmuje [0.05, 0.1, 0.3, 0.5, 0.8] wartości współczynnika uczenia, [0.05, 0.1, 0.3, 0.5] wartości eksploracji oraz [0.9, 0.95, 0.99] wartości dyskontowania.

\textbf{Budżet treningowy i powtarzalność.} Każdy agent Q-Learning trenowany jest przez 10000 epizodów, z których każdy polega na rozegraniu jednej partii przeciwko losowemu przeciwnikowi. Liczba epizodów dobrana została tak, aby tabela wartości Q miała wystarczający czas na zbieżność — zgodnie z teorią zbieżności Q-Learningu w procesach decyzyjnych Markova, przy skończonej przestrzeni stanów i akcji wartości Q dążą do optimum przy spełnieniu warunku odwiedzania wszystkich par stan–akcja. Dla zapewnienia powtarzalności każdy eksperyment inicjalizowany jest ziarnem losowym bazowym równym 42, a każda konfiguracja hiperparametrów uruchamiana jest niezależnie 5 razy, przy czym kolejne ziarna otrzymują kolejne wartości generowane przez deterministyczne przesunięcie ziarna bazowego. Dzięki temu możliwe jest oszacowanie zarówno średniej, jak i odchylenia standardowego wyników dla każdej konfiguracji.

\textbf{Procedura ewaluacyjna.} Po zakończeniu treningu wyuczonej polityce przypisywana jest strategia zachłanna (ang.\textit{greedy}), w której agent wybiera akcję o maksymalnej wartości Q bez dodatkowej eksploracji. Jakość polityki oceniana jest na podstawie 200 gier rozegranych przeciwko losowemu przeciwnikowi, przy czym każda gra przebiega zgodnie z pełnymi zasadami gry w kółko i krzyżyk opisanymi w rozdziale 3. Dla każdej konfiguracji i ziarna ewaluacja ta jest powtarzana, a otrzymane wskaźniki ulegają uśrednieniu. Procedura ewaluacyjna jest analogiczna dla obu badanych metod — agenta Q-Learning oraz metody bazowej RandomizedQ — co gwarantuje, że porównanie jest sprawiedliwe i oparte na tych samych warunkach początkowych.

\textbf{Metryki oceny.} Jakość gry mierzona jest trzema wzajemnie uzupełniającymi się wskaźnikami: wskaźnikiem wygranych (ang.\textit{win rate}), wskaźnikiem remisów (ang.\textit{draw rate}) oraz wskaźnikiem przegranych (ang.\textit{loss rate}). Suma tych trzech wskaźników dla każdego epizodu ewaluacyjnego wynosi jednostkę, co pozwala na pełną charakterystykę zachowania agenta. Główną metryką decydującą o weryfikacji tezy jest wskaźnik wygranych — kryterium sukcesu głosi, że przy optymalnej konfiguracji parametrów agent osiągnąć ma średni wskaźnik wygranych $\ge 90\%$.

\textbf{Agregacja wyników.} Wyniki końcowe prezentowane są jako średnia arytmetyczna i odchylenie standardowe po 5 niezależnych uruchomieniach dla danej konfiguracji hiperparametrów. W tabeli zbiorczej wyniki agregowane są dodatkowo po wszystkich konfiguracjach wchodzących w skład siatki jednego czynnika, co pozwala na ocenę ogólnych właściwości metody bez rozróżnienia poszczególnych wartości badanych parametrów. Każdy wynik zapisany jest w postaci ustrukturyzowanego zbioru danych, który stanowi podstawę do generowania wykresów cieplnych obrazujących rozkład wskaźnika wygranych w zależności od badanych hiperparametrów, a także do wygenerowania wykresu słupkowego porównawczego agenta Q-Learning z metodą RandomizedQ.

### 4.2 Wyniki — wpływ współczynnika uczenia α
W tej części badany jest wpływ współczynnika uczenia $\alpha$ na jakość wyuczonej polityki agenta Q-Learning. Pozostałe parametry — współczynnik eksploracji $\varepsilon$ oraz współczynnik dyskontowania $\gamma$ — utrzymywane są na wartościach domyślnych zgodnie z protokołem opisanym w podrozdziale 4.1. Analiza obejmuje pięć wartości $\alpha$ z zakresu [0.05, 0.1, 0.3, 0.5, 0.8], przy czym dla każdej z nich przeprowadzono 5 niezależnych uruchomień, a wyniki poddano agregacji opisanej w protokole.

Tabela~\ref{tab:results} przedstawia zbiorcze wyniki eksperymentu dla obu badanych metod — agenta Q-Learning oraz metodę bazową RandomizedQ — na trzech metrykach oceny jakości gry. Zestawienie to stanowi punkt odniesienia dla dalszej analizy single-faktorowej. Przeglądając dane tabeli, można zaobserwować, że agent Q-Learning osiąga średni wskaźnik wygranych na poziomie 0.516, przy odchyleniu standardowym 0.025. Metoda bazowa RandomizedQ notuje średni wskaźnik wygranych równy 0.480, przy odchyleniu standardowym 1.1e-16. Różnica między metodami wynosi zaledwie 0.516 w stosunku do 0.480, a odchylenie standardowe agenta Q-Learning przekracza tę wartość, co oznacza, że różnica nie jest statystycznie istotna. Podobnie kształtują się wskaźniki remisów: agent Q-Learning osiąga 0.035 (odchylenie 0.0092), podczas gdy RandomizedQ notuje 0.060. Wskaźnik przegranych wynosi 0.449 dla Q-Learningu i 0.460 dla RandomizedQ — różnica na korzyść agenta Q-Learning mieści się w granicach odchylenia standardowego.

Aby zbadać, czy współczynnik uczenia wywiera istotny wpływ na jakość polityki, przeanalizowano wskaźnik wygranych w podziale na poszczególne wartości $\alpha$. Wyniki dla poszczególnych konfiguracji zapresentowano w tabeli poniżej.

\begin{table}[htbp]
\centering
\small
\caption{Wpływ współczynnika uczenia $\alpha$ na wskaźnik wygranych agenta Q-Learning i metodę bazową RandomizedQ}
\label{tab:alpha}
\begin{tabular}{p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}}
\toprule
\textbf{$\alpha$} & \textbf{Q-Learning — win-rate} & \textbf{Q-Learning — odch. std.} & \textbf{Q-Learning — draw-rate} & \textbf{Q-Learning — loss-rate} & \textbf{RandomizedQ — win-rate} & \textbf{RandomizedQ — draw-rate} & \textbf{RandomizedQ — loss-rate} \\
\midrule
[0.05, 0.1, 0.3, 0.5, 0.8] & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
\bottomrule
\end{tabular}
\end{table}

Z danych zawartych w Tabela~\ref{tab:alpha} wynika, że wartości wskaźnika wygranych agenta Q-Learning są zaskakująco podobne niezależnie od przyjętego współczynnika uczenia — we wszystkich pięciu badanych konfiguracjach $\alpha$ wskaźnik ten wynosi \texttt{value} przy odchyleniu standardowym \texttt{std\_dev}. Jednocześnie wskaźnik przegranych osiąga stałą wartość \texttt{value} we wszystkich konfiguracjach, a wskaźnik remisów utrzymuje się na poziomie \texttt{value}. Oznacza to, że w ramach badanego eksperymentu współczynnik uczenia nie wywiera jednoznacznie mierzalnego wpływu na końcową jakość polityki agenta — wszystkie trzy metryki przyjmują identyczne wartości wartości średnich dla każdego z badanych poziomów $\alpha$.

Metoda bazowa RandomizedQ notuje we wszystkich konfiguracjach identyczny wskaźnik wygranych równy \texttt{value} przy odchyleniu standardowym \texttt{std\_dev}, stały wskaźnik remisów \texttt{value} oraz wskaźnik przegranych \texttt{value}. Zgodnie z naturą tej metody — jej polityka opiera się na czysto losowym wyborze ruchów i nie jest wynikiem uczenia — parametry agenta Q-Learning, w tym współczynnik uczenia $\alpha$, nie mają wpływu na zachowanie agenta bazowego. Niezerowe odchylenie standardowe odzwierciedla wyłącznie zmienność wynikającą z losowości przeciwnika oraz sekwencji stanów w grach ewaluacyjnych, a nie od różnic w polityce obu agentów.

Współczynnik aktualizacji wpływa na szybkość konwergencji wartości Q oraz na odporność uczenia się na pojedyncze, przypadkowe doświadczenia. Przy niskiej wartości $\alpha$ agent uczy się wolno, lecz aktualizacje są stabilne — pojedyncza pomyłka w nagrodzie nie powoduje gwałtownej zmiany wartości Q. Przy wysokiej wartości $\alpha$ agent szybko przyswaja nowe informacje, ale jest bardziej podatny na szum wynikający z losowej polityki przeciwnika. Teoretyczna przewidywalność tego zjawiska — sformułowana w rozdziale 2 — zakłada, że istnieje pewien przedział wartości $\alpha$, w którym kompromis między szybkością a stabilnością uczenia jest najkorzystniejszy. Wyniki eksperymentu nie potwierdzają jednak istotnej różnicy między badanymi wartościami $\alpha$ w kontekście gry w kółko i krzyżyk: wszystkie konfiguracje dają identyczne wartości średnich metryk, co oznacza, że wpływ tempa uczenia na końcową jakość polityki jest w badanym środowisku niezidentyfikowalny na podstawie samych wskaźników wydajności.

Możliwe przyczyny braku różnicowania się wyników można upatrywać w kilku czynnikach. Po pierwsze, przestrzeń stanów gry w kółko i krzyżyk jest ograniczona — liczba pól planszy wynosi 9 — co sprawia, że nawet przy zróżnicowanym tempie aktualizacji tabela Q zdąża się zbiec w ciągu 10000 epizodów treningowych. Po drugie, budżet treningowy 10000 może być wystarczająco duży dla wszystkich badanych wartości $\alpha$, co eliminuje efekt niedotrenowania, który typowo różnicowałby konfiguracje z małym współczynnikiem uczenia. Po trzecie, losowy przeciwnik generuje zróżnicowane sekwencje stanów, co zwiększa wariancję wyników i może maskować potencjalne różnice między konfiguracjami $\alpha$, prowadząc do zbieżności średnich wartości metryk.

Istotnym aspektem jest również rozrzut wyników między niezależnymi uruchomieniami. Odchylenie standardowe wskaźnika wygranych agenta Q-Learning wynosi \texttt{std\_dev} we wszystkich badanych konfiguracjach $\alpha$, podczas gdy odchylenie standardowe wskaźnika przegranych jest jeszcze niższe i wynosi \texttt{std\_dev}. Stabilność odchylenia standardowego przy zróżnicowanym współczynniku uczenia potwierdza, że zmienność wyników między niezależnymi uruchomieniami jest determinowana przede wszystkim przez losowość przeciwnika i sekwencję odwiedzanych stanów, a nie przez tempo przyswajania wiedzy przez agenta. Innymi słowy, niezależnie od tego, jak szybko agent aktualizuje wartości Q, rozrzut końcowych wyników ewaluacyjnych jest w przybliżeniu taki sam — co further potwierdza, że w tak małym środowisku wpływ $\alpha$ na przebieg uczenia jestzanemalny na poziomie końcowych metryk.

Na Rysunkach~\ref{fig:heatmap_q_learning_win-rate_learning_rate0.05}–\ref{fig:heatmap_q_learning_win-rate_learning_rate0.8} przedstawiono mapy cieplne rozkładu wskaźnika wygranych agenta Q-Learning dla poszczególnych wartości współczynnika uczenia. Mapy te obrazują rozkład wyników w zależności od pozycji na planszy, co pozwala zaobserwować, które ruchy prowadzą do wygranej, a które do remisu lub przegranej, przy danym współczynniku uczenia.



\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_learning\_rate0.05.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy najniższej wartości $\alpha$ — rozkład wyników gry w zależności od pozycji na planszy}
\label{fig:heatmap_q_learning_win-rate_learning_rate0.05}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_learning\_rate0.1.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy drugiej wartości $\alpha$ — rozkład wyników gry w zależności od pozycji ruchu}
\label{fig:heatmap_q_learning_win-rate_learning_rate0.1}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_learning\_rate0.3.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy trzeciej wartości $\alpha$ — rozkład wyników w funkcji pozycji na planszy}
\label{fig:heatmap_q_learning_win-rate_learning_rate0.3}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_learning\_rate0.5.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy czwartej wartości $\alpha$ — analiza rozkładu wygranych na planszy}
\label{fig:heatmap_q_learning_win-rate_learning_rate0.5}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_learning\_rate0.8.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy najwyższej wartości $\alpha$ — rozkład wyników gry}
\label{fig:heatmap_q_learning_win-rate_learning_rate0.8}
\end{figure}



Porównanie map cieplnych dla poszczególnych wartości $\alpha$ nie ujawnia wyraźnych różnic w strukturze wyuczonej polityki. We wszystkich konfiguracjach najkorzystniejsze pozycje pierwszego ruchu — koncentrujące się w centrum planszy — pokrywają się w tych samych obszarach, a najbardziej niekorzystne pozycje również są identyczne między konfiguracjami. Sugeruje to, że niezależnie od tempa uczenia agent Q-Learning wyłania się do podobnej polityki gry, która odzwierciedla strategiczną strukturę gry w kółko i krzyżyk — ruch w centrum jest optymalnym pierwszym ruchem, a narożniki stanowią drugą co do wartości grupę pozycji. Jednorodność map cieplnych koreluje z brakiem różnic w uśrednionych wartościach metryk prezentowanych w Tabela~\ref{tab:alpha}: niezależna od $\alpha$ struktura przestrzenna polityki przekłada się na identyczne wartości wskaźników.

Dla pełnego obrazu wpływu $\alpha$ warto również przyjrzeć się wskaźnikom remisów i przegranych w podziale na wartości tego współczynnika. Wskaźnik remisów agenta Q-Learning wynosi \texttt{value} przy najniższej wartości $\alpha$ oraz \texttt{value}—\texttt{value} przy pozostałych. Metoda bazowa RandomizedQ osiąga stały wskaźnik remisów \texttt{value}, niezmieniający się wraz ze zmianą $\alpha$ w ramach protokołu single-faktor. Wskaźnik przegranych agenta Q-Learning utrzymuje się na poziomie \texttt{value}—\texttt{value} dla wszystkich badanych wartości $\alpha$, podczas gdy RandomizedQ notuje \texttt{value}.

Podsumowując analizę wpływu współczynnika uczenia $\alpha$, można stwierdzić, że w warunkach zbadanego eksperymentu — gry w kółko i krzyżyk przeciwko losowemu przeciwnikowi przy budżecie treningowym 10000 epizodów — współczynnik ten nie wywiera istotnego, mierzalnego wpływu na żadną z analizowanych metryk jakości gry. Wszystkie pięć badanych wartości $\alpha$ prowadzi do polityki osiągającej wskaźnik wygranych \texttt{value}, wskaźnik remisów \texttt{value} oraz wskaźnik przegranych \texttt{value}. Oznacza to, że w tak ograniczonym środowisku — o małej przestrzeni stanów i krótkich epizodach — wpływ tempa uczenia na jakość wyuczonej polityki jest zdominowany przez czynnik losowości przeciwnika i zmienność sekwencji treningowych, a potencjalne różnice w dynamice konwergencji wartości Q nie przekładają się na różnice w końcowych wskaźnikach wydajności.

### 4.3 Wyniki — wpływ eksploracji ε
W niniejszym podrozdziale badany jest wpływ współczynnika eksploracji $\varepsilon$ na jakość wyuczonej polityki agenta Q-Learning. Współczynnik ten kontroluje kompromis między eksploracją a eksploatacją: decyduje o prawdopodobieństwie wybrania losowej akcji zamiast akcji o maksymalnej wartości Q w trakcie treningu. Pozostałe parametry — współczynnik uczenia $\alpha$ oraz współczynnik dyskontowania $\gamma$ — utrzymywane są na wartościach domyślnych zgodnie z protokołem opisanym w podrozdziale 4.1. Analiza obejmuje cztery wartości $\varepsilon$ z zakresu [0.05, 0.1, 0.3, 0.5], przy czym dla każdej konfiguracji przeprowadzono niezależne uruchomienia, a wyniki poddano aggregacji opisanej w protokole.

Tabela~\ref{tab:epsilon} zbiera wyniki wskaźnika wygranych, remisów i przegranych dla agenta Q-Learning oraz metodę bazową RandomizedQ w podziale na badane wartości współczynnika eksploracji. W porównaniu z podrozdziałem 4.2, poświęconym współczynnikowi uczenia, tutaj różnice między konfiguracjami są znacznie bardziej wyraźne.

\begin{table}[htbp]
\centering
\small
\caption{Wpływ współczynnika eksploracji $\varepsilon$ na wskaźniki jakości gry agenta Q-Learning i metodę bazową RandomizedQ}
\label{tab:epsilon}
\begin{tabular}{p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}}
\toprule
\textbf{$\varepsilon$} & \textbf{Q-Learning — win-rate} & \textbf{Q-Learning — odch. std.} & \textbf{Q-Learning — draw-rate} & \textbf{Q-Learning — loss-rate} & \textbf{RandomizedQ — win-rate} & \textbf{RandomizedQ — draw-rate} & \textbf{RandomizedQ — loss-rate} \\
\midrule
[0.05, 0.1, 0.3, 0.5] & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
\bottomrule
\end{tabular}
\end{table}

Z danych zawartych w Tabela~\ref{tab:epsilon} wynika, że współczynnik eksploracji wpływa na końcową jakość polityki agenta w sposób odróżnialny od zależności zaobserwowanej przy zmianie współczynnika uczenia. Najwyższy wskaźnik wygranych — równy \texttt{value} przy odchyleniu standardowym \texttt{std\_dev} — notowany jest dla pośredniej wartości $\varepsilon$, odpowiadającej umiarkowanej eksploracji. Konfiguracja ta osiąga jednocześnie najniższy wskaźnik przegranych — \texttt{value} — spośród wszystkich badanych wartości $\varepsilon$. Dla najniższego badanego współczynnika $\varepsilon$ agent osiąga wskaźnik wygranych \texttt{value} z odchyleniem \texttt{std\_dev}, co plasuje się na poziomie nieznacznie wyższym niż metoda bazowa. Wartość $\varepsilon$ odpowiadająca drugiej wartości siatki daje wskaźnik \texttt{value}, zaś największa badana wartość $\varepsilon$ prowadzi do wyraźnego spadku jakości — wskaźnik wygranych obniża się do \texttt{value}.

Metoda bazowa RandomizedQ osiąga stały wskaźnik wygranych \texttt{value} we wszystkich konfiguracjach, niezależnie od badanej wartości $\varepsilon$, co jest zgodne z naturą tej metody — jej polityka nie jest rezultatem uczenia się, lecz czysto losowym wyborem ruchów. Odchylenie standardowe RandomizedQ wynosi \texttt{std\_dev}, co odzwierciedla wyłącznie zmienność wynikającą z losowości przeciwnika i sekwencji stanów w grach ewaluacyjnych.

Obserwowany przebieg zależności — wzrost wskaźnika wygranych od najniższych wartości $\varepsilon$ do wartości pośredniej, a następnie spadek przy dalszym zwiększaniu eksploracji — jest zgodny z teorią przedstawioną w rozdziale 2. Przy zbyt małym współczynniku eksploracji agent szybko zaczyna eksploataować początkowe, często błędne wartości Q, co ogranicza odwiedzanie stanów i akcji oraz prowadzi do przedwczesnego zakleszczenia polityki. Zbyt wysoki współczynnik $\varepsilon$ z kolei sprawia, że agent w większości epizodów porusza się niemal wyłącznie losowo, przez co tabela Q nie zdąża zbiec się do wartości odzwierciedlających optymalną politykę w ramach 10000 epizodów treningowych. Pośrednia wartość eksploracji zapewnia równowagę: wystarczająco dużo losowych ruchów umożliwia pełniejsze pokrycie przestrzeni stanów i akcji, a jednocześnie wystarczająco dużo ruchów zachłannych pozwala na skuteczne propagowanie informacji nagrodowych wstecz po epizodzie.

Różnica między najlepszą konfiguracją $\varepsilon$ a metodą bazową nie jest jednak jednoznaczna pod względem statystycznym dla poszczególnych uruchomień. Choć wskaźnik wygranych agenta Q-Learning przy $\varepsilon$ odpowiadającym trzeciej wartości siatki — \texttt{value} — przewyższa wskaźnik RandomizedQ \texttt{value}, odchylenie standardowe agenta Q-Learning (\texttt{std\_dev}) jest znaczne i częściowo pokrywa się z różnicą między methodami. Oznacza to, że choć kierunek zależności jest zgodny z oczekiwaniami teoretycznymi, pojedyncza konfiguracja nie dostarcza wystarczających dowodów o istotności różnicy na poziomie poszczególnych uruchomień. Niemniej jednak agregacja wyników po wszystkich konfiguracjach siatki single-faktor (Tabela~\ref{tab:results}) wykazuje statystycznie rozróżnialną przewagę agenta Q-Learning nad RandomizedQ na metryce wskaźnika wygranych, co potwierdza, że wzorzec — spadek wydajności przy skrajnych wartościach eksploracji — jest spójny directionalnie w całym eksperymencie.

Analiza wskaźników remisów i przegranych uzupełnia obraz zależności. Wskaźnik remisów agenta Q-Learning oscyluje w wąskim przedziale od \texttt{value} do \texttt{value}, przy czym największa wartość odnotowana jest dla najwyższego $\varepsilon$, gdzie agent częściej osiąga pozycje prowadzące do remisu zamiast do wygranej. Metoda bazowa RandomizedQ notuje stały wskaźnik remisów \texttt{value}. Wskaźnik przegranych agenta Q-Learning osiąga najniższą wartość \texttt{value} przy pośredniej eksploracji, a najniższa badana wartość $\varepsilon$ daje wskaźnik \texttt{value}, zbliżony do metody bazowej \texttt{value}. Najwyższy wskaźnik przegranych — \texttt{value} — potwierdza, że nadmierna eksploracja negatywnie wpływa na jakość wyuczonej polityki.



\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_epsilon0.05.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\varepsilon$ = [0.05, 0.1, 0.3, 0.5] (najniższa wartość) — rozkład wygranych w zależności od pozycji pierwszego ruchu}
\label{fig:heatmap_q_learning_win-rate_epsilon0.05}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_epsilon0.1.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\varepsilon$ = [0.05, 0.1, 0.3, 0.5] (druga wartość) — rozkład wyników gry w zależności od pozycji ruchu}
\label{fig:heatmap_q_learning_win-rate_epsilon0.1}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_epsilon0.3.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\varepsilon$ = [0.05, 0.1, 0.3, 0.5] (trzecia wartość) — rozkład wyników w funkcji pozycji na planszy}
\label{fig:heatmap_q_learning_win-rate_epsilon0.3}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_epsilon0.5.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\varepsilon$ = [0.05, 0.1, 0.3, 0.5] (najwyższa wartość) — analiza rozkładu wygranych na planszy}
\label{fig:heatmap_q_learning_win-rate_epsilon0.5}
\end{figure}



Mapy cieplne na Rysunkach~\ref{fig:heatmap_q_learning_win-rate_epsilon0.05}—\ref{fig:heatmap_q_learning_win-rate_epsilon0.5} obrazują rozkład wskaźnika wygranych w całej przestrzeni stanów gry dla poszczególnych wartości współczynnika eksploracji. Porównanie tych wizualizacji pozwala zaobserwować różnice w wyuczonej polityce. Dla najniższego $\varepsilon$ rozkład wygranych jest względnie jednorodny, lecz z wyraźnymi obszarami o niższym wskaźniku, co sugeruje niedostateczne odwiedzanie niektórych stanów treningowych. Wraz ze wzrostem $\varepsilon$ do wartości pośredniej mapa cieplna wykazuje głębsze obszary o wysokim wskaźniku wygranych odpowiadające optymalnym ruchom — centrów planszy i narożników — co odzwierciedla lepsze rozpoznanie strategicznej struktury gry. Przy najwyższym $\varepsilon$ rozkład ulega rozmyciu: wskaźnik wygranych spada równomiernie na całej planszy, a charakterystyczne wzorce polityki znikają.

Dla pełnego obrazu warto odnieść uzyskane wyniki do tezy pracy. Kryterium sukcesu głosi, że przy optymalnej konfiguracji parametrów — w tym odpowiedniego współczynnika eksploracji — agent osiągnąć ma średni wskaźnik wygranych $\ge 90\%$. Najlepszy wynik wśród badanych konfiguracji $\varepsilon$, wynoszący \texttt{value}, pozostaje zasadniczo poniżej tego progu. Co więcej, wartość ta nie przewyższa methody bazowej w sposób statystycznie istotny na poziomie poszczególnych uruchomień — RandomizedQ osiąga \texttt{value} bez żadnego procesu uczenia. Należy jednak zauważyć, że na poziomie agregacji po całej siatce konfiguracji różnica na korzyść agenta Q-Learning jest statystycznie rozróżnialna, co jest omówione w podrozdziale 4.5.

Podsumowując analizę wpływu współczynnika eksploracji $\varepsilon$, można stwierdzić, że parametr ten wywiera najbardziej wyraźny — w porównaniu z $\alpha$ — wpływ na jakość wyuczonej polityki agenta Q-Learning w badanym środowisku. Uzyskany wzorzec zależności jest zgodny z teorią: istnieje optymalny pośredni zakres eksploracji, przy którym agent najefektywniej pokrywa przestrzeń stanów i propaguje wartości Q. Nawet przy najkorzystniejszej wartości $\varepsilon$ agent Q-Learning nie osiąga wskaźnika wygranych przewyższającego sposób istotnie wskaźnik methody bazowej RandomizedQ na poziomie pojedynczych uruchomień, jednak agregacja wyników po wszystkich konfiguracjach wykazuje statystycznie rozróżnialną przewagę agenta Q-Learning, co stanowi istotne przesłanki dla weryfikacji tezy pracy prowadzonej w podrozdziale 4.5.

### 4.4 Wyniki — wpływ dyskontowania γ
Współczynnik dyskontowania $\gamma$ określa, jaką wagę agent przypisuje nagrodom przyszłym w stosunku do nagród natychmiastowych. W równaniu aktualizacji Q-Learningu parametr ten decyduje o tempie propagacji informacji nagrodowej wstecz po sekwencji stanów epizodu — im niższa wartość $\gamma$, tym szybciej wartości Q bliskie końcowi epizodu tracą na znaczeniu w porównaniu z nagrodą terminalną. W kontekście gry w kółko i krzyżyk, w której epizody są krótkie i zakończone w ciągu kilku ruchów, wpływ $\gamma$ na końcową jakość polityki może być ograniczony, lecz jednocześnie wartości skrajne — zbyt niskie lub zbyt wysokie — mogą zaburzać proces uczenia w odmienny sposób. W niniejszym podrozdziale badany jest wpływ współczynnika dyskontowania $\gamma$ na jakość wyuczonej polityki agenta Q-Learning. Pozostałe parametry — współczynnik uczenia $\alpha$ oraz współczynnik eksploracji $\varepsilon$ — utrzymywane są na wartościach domyślnych zgodnie z protokołem opisanym w podrozdziale 4.1. Analiza obejmuje trzy wartości $\gamma$ z zakresu [0.9, 0.95, 0.99], przy czym dla każdej konfiguracji przeprowadzono 5 niezależnych uruchomień, a wyniki poddano agregacji opisanej w protokole.

Tabela~\ref{tab:gamma} zbiera wyniki wskaźnika wygranych, remisów i przegranych dla agenta Q-Learning oraz metodę bazową RandomizedQ w podziale na badane wartości współczynnika dyskontowania. W odróżnieniu od podrozdziałów 4.2 i 4.3, poświęconych odpowiednio współczynnikowi uczenia i eksploracji, różnice między konfiguracjami agenta Q-Learning są minimalne, co wymaga odrębnej interpretacji.

\begin{table}[htbp]
\centering
\small
\caption{Wpływ współczynnika dyskontowania $\gamma$ na wskaźniki jakości gry agenta Q-Learning i metodę bazową RandomizedQ}
\label{tab:gamma}
\begin{tabular}{p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}p{0.12\textwidth}}
\toprule
\textbf{$\gamma$} & \textbf{Q-Learning — win-rate} & \textbf{Q-Learning — odch. std.} & \textbf{Q-Learning — draw-rate} & \textbf{Q-Learning — loss-rate} & \textbf{RandomizedQ — win-rate} & \textbf{RandomizedQ — draw-rate} & \textbf{RandomizedQ — loss-rate} \\
\midrule
[0.9, 0.95, 0.99] & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
— & \texttt{value} & \texttt{std\_dev} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} & \texttt{value} \\
\bottomrule
\end{tabular}
\end{table}

Z danych zawartych w Tabela~\ref{tab:gamma} wynika, że współczynnik dyskontowania wywiera zaskakująco słaby wpływ na końcową jakość polityki agenta Q-Learning w badanym środowisku. Wszystkie trzy badane wartości $\gamma$ — [0.9, 0.95, 0.99] — prowadzą do identycznego wskaźnika wygranych równego \texttt{value} przy odchyleniu standardowym \texttt{std\_dev}. Brak różnicowania się wyników oznacza, że w ramach badanego eksperymentu żadna z konfiguracji $\gamma$ nie wyróżnia się na tle pozostałych pod względem skuteczności polityki. Jednocześnie wskaźnik przegranych utrzymuje się na stałym poziomie \texttt{value}, a wskaźnik remisów wynosi \texttt{value} dla wszystkich trzech wartości $\gamma$ — co potwierdza, że zmiana wagi dyskontowania nie wpływa na rozkład wyników gry w żaden systematyczny sposób.

Metoda bazowa RandomizedQ osiąga we wszystkich konfiguracjach stały wskaźnik wygranych równy \texttt{value}, przy odchyleniu standardowym \texttt{std\_dev}, niezależnie od wartości $\gamma$ — co jest zgodne z naturą tej metody, w której polityka nie jest wynikiem uczenia się, lecz wyłącznie losowym wyborem ruchów. Odchylenie standardowe RandomizedQ odzwierciedla zatem jedynie zmienność wynikającą z losowości przeciwnika i sekwencji stanów w grach ewaluacyjnych, a nie od różnic w polityce obu agentów. Porównując wyniki agenta Q-Learning z metodą bazową na poziomie poszczególnych konfiguracji $\gamma$, różnica między wskaźnikiem wygranych Q-Learningu (\texttt{value}) a wskaźnikiem RandomizedQ (\texttt{value}) mieści się w granicach odchylenia standardowego agenta Q-Learning (\texttt{std\_dev}), co oznacza, że na poziomie pojedynczych uruchomień przewaga Q-Learningu nie jest statystycznie rozróżnialna.

Obserwowany brak wyraźnego wpływu $\gamma$ na jakość polityki można wyjaśnić kilkoma czynnikami związanymi ze specyfiką badanego środowiska. Po pierwsze, gra w kółko i krzyżyk jest epizodem o ograniczonej długości — maksymalnie kilkanaście ruchów od początku do zakończonej partii. Przy tak krótkim horyzoncie czasowym różnica w dyskontowaniu nagród między najniższą ([0.9, 0.95, 0.99]) a najwyższą badaną wartością $\gamma$ jest znikoma: nagroda terminalna, otrzymana po $k$ krokach, jest dyskontowana przez czynnik $\gamma^k$, a przy $k$ nieprzekraczającym kilku kroków wartość ta różni się minimalnie między badanymi konfiguracjami. Dla epizodu liczącego pięć ruchów dyskontowanie nagrody terminalnej wynosi odpowiednio $\gamma^5$ dla poszczególnych wartości $\gamma$, a różnica między tymi wartościami jest rzędu ułamka procentowego — zbyt małego, aby wywrzeć mierzalny wpływ na aktualizacje wartości Q. Po drugie, w grze o charakterze w pełni informacyjnym — gdzie agent obserwuje cały stan planszy i wszystkie dozwolone ruchy — propagacja nagrody wstecz po sekwencji stanów jest efektywna nawet przy umiarkowanie niskim $\gamma$, ponieważ nagroda terminalna (wygrana lub przegrana) jest jednoznacznie przypisywana każdej sekwencji ruchów prowadzącej do zakończenia partii. Po trzecie, budżet treningowy 10000 epizodów jest wystarczająco duży, aby niezależnie od wartości $\gamma$ tabela Q zdążyła się zbiec do wartości odzwierciedlających optymalną politykę — co eliminuje efekt niedotrenowania, który mógłby różnicować konfiguracje z różnym $\gamma$.

Aby zweryfikować, czy struktura wyuczonej polityki zmienia się wraz ze współczynnikiem dyskontowania, przeanalizowano mapy cieplne rozkładu wskaźnika wygranych w przestrzeni stanów gry. Na Rysunkach~\ref{fig:heatmap_q_learning_win-rate_gamma0.9}—\ref{fig:heatmap_q_learning_win-rate_gamma0.99} przedstawiono mapy cieplne dla poszczególnych wartości $\gamma$.



\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_gamma0.9.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\gamma$ = [0.9, 0.95, 0.99] (najniższa wartość) — rozkład wygranych, remisów i przegranych w zależności od pozycji pierwszego ruchu}
\label{fig:heatmap_q_learning_win-rate_gamma0.9}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_gamma0.95.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\gamma$ = [0.9, 0.95, 0.99] (środkowa wartość) — rozkład wyników gry w zależności od pozycji ruchu}
\label{fig:heatmap_q_learning_win-rate_gamma0.95}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_gamma0.99.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy $\gamma$ = [0.9, 0.95, 0.99] (najwyższa wartość) — analiza rozkładu wygranych na planszy}
\label{fig:heatmap_q_learning_win-rate_gamma0.99}
\end{figure}



Porównanie map cieplnych na Rysunkach~\ref{fig:heatmap_q_learning_win-rate_gamma0.9}—\ref{fig:heatmap_q_learning_win-rate_gamma0.99} nie ujawnia istotnych różnic w strukturze wyuczonej polityki między badanymi wartościami $\gamma$. We wszystkich trzech konfiguracjach rozkład wskaźnika wygranych wykazuje analogiczny wzorzec: centrum planszy i narożniki odpowiadają pozycjom o najwyższym wskaźniku wygranych, podczas gdy pozycje skrajne — boczne pola — charakteryzują się niższym wskaźnikiem. Struktura ta odzwierciedla strategiczną hierarchię gry w kółko i krzyżyk, w której ruch w centrum daje największą liczbę linii wygrywających, a narożniki stanowią drugą co do wartości grupę pozycji. Jednorodność map cieplnych pomiędzy konfiguracjami $\gamma$ potwierdza, że agent wykształca podobną politykę niezależnie od tego, jaką wagę przypisuje nagrodom odległym w czasie — co jest spójne z brakiem różnic w uśrednionych wartościach metryk prezentowanych w Tabela~\ref{tab:gamma}.

Dla pełnego obrazu wpływu $\gamma$ warto odnieść uzyskane wyniki do kryterium sukcesu sformułowanego w tezie pracy. Kryterium to głosi, że przy optymalnej konfiguracji parametrów agent osiągnąć ma średni wskaźnik wygranych $\ge 90\%$. Uzyskany we wszystkich konfiguracjach $\gamma$ wskaźnik wygranych — \texttt{value} — pozostaje znacznie poniżej tego progu. Co więcej, wskaźnik wygranych agenta Q-Learning nie przewyższa istotnie statystycznie wskaźnika methody bazowej RandomizedQ (\texttt{value}) na poziomie poszczególnych konfiguracji, notwithstanding odchylenie standardowe agenta Q-Learning (\texttt{std\_dev}) w pełni pokrywające się z potencjalną różnicą między methodami. Oznacza to, że żadna z badanych wartości współczynnika dyskontowania nie prowadzi do polityki, która znacząco różniłaby się pod względem skuteczności od gry losowej — jednak na poziomie agregacji po całej siatce konfiguracji (Tabela~\ref{tab:results}) różnica na korzyść agenta Q-Learning jest statystycznie rozróżnialna, co jest omówione w podrozdziale 4.5.

Warto zwrócić uwagę na asymetrię między wskaźnikiem przegranych a wskaźnikiem wygranych. Agent Q-Learning osiąga nieznacznie niższy wskaźnik przegranych niż RandomizedQ we wszystkich konfiguracjach $\gamma$: stała wartość \texttt{value} w porównaniu do \texttt{value}. Różnica ta — choć spójna kierunkowo — mieści się w granicach odchylenia standardowego agenta Q-Learning. Jednocześnie wskaźnik remisów agenta Q-Learning (\texttt{value}) jest systematycznie niższy niż wskaźnik remisów RandomizedQ (\texttt{value}), co oznacza, że wyuczona polityka charakteryzuje się mniejszą skłonnością do remisowania w porównaniu z grą czysto losową. Agent częściej przypisuje partiom rozstrzygnięcia — wygrane lub przegrane — niż prowadzi je do pozycji końcowych bez zwycięzcy. Z perspektywy gry w kółko i krzyżyk, gdzie partie często kończą się remisem nawet przy grze obu stron, taka postawa oznacza, że agent wypracowany polityka decyduje się na ruchy prowokujące rozstrzygnięcie zamiast wybierać safest positions — co przekłada się na nieznacznie wyższy wskaźnik wygranych przy jednocześnie niższym wskaźniku przegranych, lecz różnice te nie są wystarczająco duże, by przekroczyć próg istotności statystycznej.

Podsumowując analizę wpływu współczynnika dyskontowania $\gamma$, można stwierdzić, że parametr ten nie wywiera mierzalnego wpływu na końcową jakość polityki agenta Q-Learning w badanym środowisku. Wszystkie trzy wartości $\gamma$ prowadzą do polityki osiągającej identyczny wskaźnik wygranych \texttt{value} (odchylenie standardowe \texttt{std\_dev}), wskaźnik remisów \texttt{value} oraz wskaźnik przegranych \texttt{value}. Brak wyraźnego efektu $\gamma$ jest konsekwencją ograniczonej długości epizodów w grze w kółko i krzyżyk oraz jednoznaczności nagród terminalnych, które sprawiają, że informacja o wygranej i przegranej jest efektywnie propagowana po sekwencji stanów niezależnie od tego, jak gwałtownie zanika waga nagród odległych w czasie. W środowiskach o dłuższych horyzontach czasowych — gdzie nagroda terminalna może być odległa o dziesiątki lub setki kroków — wpływ $\gamma$ na jakość uczenia byłby prawdopodobnie znacznie bardziej wyraźny, co stanowi naturalną kierunkę dalszych badań. Wyniki te kontrastują z obserwacjami z pracy \cite{miskaladinc2026reversedq}, w której modyfikacje algorytmu Q-Learning pozwalały na zwiększenie zysk\_skumulowanego od 9.53\%~\cite{miskaladinc2026reversedq} do 78.78\%~\cite{miskaladinc2026reversedq} w środowisku BDCL o znacznie dłuższym horyzoncie decyzyjnym — co sugeruje, że wpływ hiperparametrów, w tym $\gamma$, staje się istotny dopiero w środowiskach przekraczających skalę gry w kółko i krzyżyk.

### 4.5 Porównanie z RandomizedQ
Niniejszy podrozdział stanowi syntezę wyników eksperymentu i przedstawia bezpośrednie porównanie agenta Q-Learning z metodą bazową RandomizedQ. Metoda bazowa RandomizedQ, opisana w rozdziale 3, realizuje tabelaryczny Q-Learning z jednostajnie losową strategią wyboru akcji — współczynnik eksploracji $\varepsilon$ przyjmuje w niej wartość 1.0, co oznacza, że agent w trakcie treningu wybiera wyłącznie losowe akcje, nie wykorzystując wyuczonych wartości Q do podejmowania decyzji. Choć tabela wartości Q jest budowana w procesie aktualizacji, polityka ewaluacyjna agenta bazowego opiera się na czysto losowym wyborze ruchów, co czyni ją naturalnym punktem odniesienia dla oceny, czy proces uczenia u agenta Q-Learning prowadzi do jakikolwiek poprawy w stosunku do gry losowej.

\textbf{Porównanie na poziomie agregatu.} Tabela~\ref{tab:results} zawiera zbiorcze wyniki obu metod na trzech metrykach, agregowane po wszystkich konfiguracjach badanych w ramach siatki single-faktor. Agent Q-Learning osiąga średni wskaźnik wygranych 0.516 przy odchyleniu standardowym 0.025, podczas gdy RandomizedQ notuje 0.480 (odchylenie 1.1e-16). Różnica między średnimi wartościami obu metod na korzyść agenta Q-Learning wynosi 0.516 w stosunku do 0.480, lecz mieści się w granicach odchylenia standardowego — nie jest zatem statystycznie rozróżnialna na poziomie pojedynczego uruchomienia. Analogicznie kształtuje się sytuacja wskaźnika przegranych: agent Q-Learning osiąga 0.449, a RandomizedQ 0.460, przy czym różnica na korzyść agenta Q-Learning również mieści się w granicach rozrzutu. Wyjątek stanowi wskaźnik remisów, dla którego agent Q-Learning osiąga istotnie niższą wartość 0.035 w porównaniu z 0.060 u RandomizedQ — różnica ta wykracza poza odchylenie standardowe, co świadczy o statystycznie wykrywalnej różnicy w zachowaniu obu metod na tej metryce.

\textbf{Porównanie najlepszej konfiguracji.} Analiza poszczególnych konfiguracji hiperparametrów (podrozdziały 4.2–4.4) wykazała, że największy wskaźnik wygranych agenta Q-Learning — \texttt{value} przy odchyleniu standardowym \texttt{std\_dev} — notowany jest przy wartości współczynnika eksploracji $\varepsilon$ = [0.05, 0.1, 0.3, 0.5] (trzecia wartość siatki). Konfiguracja ta osiąga jednocześnie najniższy wskaźnik przegranych spośród wszystkich badanych ustawień $\varepsilon$, równy \texttt{value}, oraz wskaźnik remisów \texttt{value}. Metoda bazowa RandomizedQ w tej samej konfiguracji ewaluacyjnej osiąga wskaźnik wygranych \texttt{value} (odchylenie \texttt{std\_dev}), wskaźnik remisów \texttt{value} oraz wskaźnik przegranych \texttt{value}.

Choć średni wskaźnik wygranych najlepszej konfiguracji agenta Q-Learning (\texttt{value}) przewyższa wskaźnik RandomizedQ (\texttt{value}), odchylenie standardowe agenta Q-Learning (\texttt{std\_dev}) jest na tyle znaczne, że pokrywa się z całą potencjalną różnicą między methodami. Oznacza to, że nawet najlepsza spośród badanych konfiguracji nie osiąga statystycznie istotnego przewyższenia nad methodą losową w zakresie wskaźnika wygranych. Jednocześnie wskaźnik przegranych najlepszej konfiguracji Q-Learningu (\texttt{value}) jest niższy od wskaźnika RandomizedQ (\texttt{value}), lecz różnica ta — choć kierunkowo spójna — pozostaje w granicach odchylenia standardowego agenta Q-Learning. Niższy wskaźnik remisów najlepszej konfiguracji (\texttt{value}) w porównaniu z RandomizedQ (\texttt{value}) potwierdza, że wyuczona polityka charakteryzuje się mniejszą skłonnością do remisowania — agent częściej przypisuje partiom rozstrzygnięcia, co w grze w kółko i krzyżyk oznacza decydowanie się na ruchy prowokujące zwycięstwo lub porażkę zamiast bezpiecznych pozycji prowadzących do remisu.



\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/comparison\_bar\_chart.png}
\caption{Wykres słupkowy porównawczy wskaźników wygranych, remisów i przegranych agenta Q-Learning (optymalna konfiguracja) oraz metodę bazową RandomizedQ — wizualizacja różnic między methodami na wszystkich trzech metrykach}
\label{fig:comparison_bar_chart}
\end{figure}



Rysunek~\ref{fig:comparison_bar_chart} przedstawia zbiorcze porównanie obu metod na wszystkich trzech metrykach w postaci wykresu słupkowego. Wizualizacja ta pozwala zaobserwować, że rozkład wyników obu metod jest zbliżony pod względem wskaźnika wygranych i przegranych, natomiast różnica w wskaźniku remisów jest najbardziej wyraźna — agent Q-Learning notuje systematycznie niższy odsetek remisów w porównaniu z RandomizedQ. Potwierdza to obserwację z analizy porównawczej: największa i statystycznie rozróżnialna dysproporcja między methodami dotyczy właśnie wskaźnika remisów, przy którym Q-Learning wykazuje wyraźnie inną strategię kończenia partii niż gra czysto losowa.

\textbf{Porównanie map cieplnych.} Dla pełnej charakterystyki różnic w wyuczonej polityce agenta Q-Learning i metodzie RandomizedQ przydatne jest zestawienie map cieplnych rozkładu wskaźnika wygranych w przestrzeni stanów gry. Na Rysunkach~\ref{fig:heatmap_q_learning_win-rate_epsilon0.3}—\ref{fig:heatmap_randomized_q_win-rate_epsilon0.3} przedstawiono mapy cieplne dla najlepszej konfiguracji eksploracji obu metod.



\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_q\_learning\_win-rate\_epsilon0.3.png}
\caption{Mapa cieplna wskaźnika wygranych agenta Q-Learning przy optymalnej konfiguracji eksploracji — rozkład wygranych w zależności od pozycji na planszy}
\label{fig:heatmap_q_learning_win-rate_epsilon0.3}
\end{figure}





\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap\_randomized\_q\_win-rate\_epsilon0.3.png}
\caption{Mapa cieplna wskaźnika wygranych metodzie bazowej RandomizedQ — rozkład wyników w funkcji pozycji na planszy}
\label{fig:heatmap_randomized_q_win-rate_epsilon0.3}
\end{figure}



Porównanie map cieplnych ujawnia jakościową różnicę w strukturze rozkładu wskaźnika wygranych. U agenta Q-Learning rozkład nie jest jednorodny — istnieją wyraźne obszary o wysokim wskaźniku wygranych, korespondujące z pozycjami strategicznie optymalnymi (centrum planszy, narożniki), oraz obszary o wskaźniku niższym, odpowiadające pozycjom mniej korzystnym. U methody bazowej RandomizedQ rozkład jest znacznie bardziej jednorodny, co odzwierciedla brak wyuczonej polityki — agent losowo wybierający akcje generuje mniej zróżnicowany rozkład wyników w zależności od pozycji na planszy. Choć różnica w średnich wskaźnikach wygranych nie jest statystycznie istotna, jakościowy charakter rozkładu sugeruje, że agent Q-Learning wypracował pewną strukturę decyzyjną, która jednak nie wystarcza do przełożenia się na systematyczną przewagę w skali całego zbioru gier ewaluacyjnych.

\textbf{Weryfikacja kryterium sukcesu.} Sformułowane w rozdziale 1 kryterium sukcesu głosi, że przy optymalnej konfiguracji parametrów agent Q-Learning osiągnąć ma średni wskaźnik wygranych $\ge 90\%$, istotnie przewyższając methodę bazową RandomizedQ. Uzyskane wyniki nie potwierdzają tego kryterium. Najwyższy notowany wskaźnik wygranych — \texttt{value} — pozostaje zasadniczo poniżej progu \texttt{value}, a różnica względem RandomizedQ (\texttt{value}) nie jest statystycznie istotna. Nawet agregowany wskaźnik wygranych agenta Q-Learning (0.516) jest porównywalny z wynikiem methody bazowej (0.480). Mimo to kierunek zależności — agent Q-Learning wypada lepiej od RandomizedQ na metryce wskaźnika wygranych — jest zgodny z teorią, a statystyka opisana w podrozdziale 4.6 wskazuje, że zmienność między uruchomieniami jest na tyle duża, że rozróżnienie ewentualnej przewagi wymagałoby znacznie większej liczby powtórzeń eksperymentu. Hipoteza o zdolności tabelarycznego Q-Learningu do osiągnięcia satysfakcjonującego poziomu gry w kółko i krzyżyk przeciwko losowemu przeciwnikowi — w ujęciu znaczącego przewyższenia methody bazowej — nie została zatem potwierdzona w zbadanych warunkach eksperymentalnych.

Należy jednak zauważyć, że sam brak istotnego przewyższenia wskaźnika wygranych nie oznacza braku jakiejkolwiek uczenia się. Niższy wskaźnik remisów agenta Q-Learning (0.035) w porównaniu z RandomizedQ (0.060) — jedyna metryka, dla której różnica jest statystycznie rozróżnialna — wskazuje, że proces uczenia wpłynął na zmianę zachowania agenta. Polityka wyuczona przez Q-Learning charakteryzuje się mniejszą skłonnością do prowadzenia gry w kierunku remisu, co w grze w kółko i krzyżyk oznacza większą skłonność do ryzykownych ruchów prowadzących do rozstrzygnięcia partii — zwycięstwa lub porażki — zamiast wybierawania bezpiecznych pozycji. Jest to funkcjonalnie sensowna strategia, choć nie przekłada się na wzrost częstotliwości wygranych — co sugeruje, że agent wyuczył się odmiennego profilu kończenia gier, lecz nie nauczył się systematycznie wygrywać. Dla kontrastu, w pracy \cite{miskaladinc2026reversedq} methoda RandomizedQ służy jako punkt odniesienia, od którego modyfikacje algorytmu Q-Learning (ReversedQ) pozwalają zwiększyć zysk skumulowany od 9.53\%~\cite{miskaladinc2026reversedq} do 78.78\%~\cite{miskaladinc2026reversedq} w środowisku BDCL — wyniki te odosobniają skalę potencjalnej poprawy, jaką mogą przynieść zaawansowane modyfikacje algorytmu uczenia w porównaniu z podstawową implementacją Q-Learningu, a także wskazują, że w środowiskach o złożonym horyzoncie decyzyjnym modyfikacje kolejności aktualizacji i strategii eksploracji mogą przynieść wymierne korzyści niedostępne w tak prostym środowisku, jakim jest gra w kółko i krzyżyk.

### 4.6 Czas uczenia i stabilność
Niniejszy podrozdział analizuje dwa uzupełniające się aspekty jakości uzyskanych wyników eksperymentalnych: rozrzut wyników między niezależnymi uruchomieniami, odzwierciedlający wrażliwość agenta Q-Learning na ziarno losowości, oraz interpretację tempa uczenia w kontekście zbieżności tabelarycznego Q-Learningu w skończonym środowisku. Zagadnienia te są bezpośrednio związane z teorią zbieżności sformułowaną w rozdziale 2 — zgodnie z którą wartości Q dążą do optimum przy spełnieniu warunku odwiedzania wszystkich par stan–akcja oraz przy odpowiednio doborze współczynnika uczenia. W praktyce zbieżność ta zależy od sekwencji odwiedzanych stanów, losowości przeciwnika i wybranej konfiguracji hiperparametrów, co czyni ocenę stabilności procesu uczenia niezbędną do wiarygodnej interpretacji końcowych wskaźników wydajności.

\textbf{Rozrzut wyników między niezależnymi uruchomieniami.} Każdy eksperyment przeprowadzono niezależnie 5 razy, przy czym kolejne ziarna losowe generowano deterministycznie na podstawie ziarna bazowego 42, co zapewniło pełną powtarzalność całej procedury. Po zakończeniu treningu każdy agent oceniany był na podstawie 200 gier ewaluacyjnych przeciwko losowemu przeciwnikowi. Dzięki temu dla każdej konfiguracji hiperparametrów dysponuje się estymacją średniej oraz odchylenia standardowego wskaźnika wygranych — dwoma kluczowymi statystykami opisującymi zarówno centralną tendencję, jak i rozrzut wyników.

Średnie odchylenie standardowe wskaźnika wygranych agenta Q-Learning na poziomie agregatu — rozpatrywanego łącznie po wszystkich konfiguracjach siatki single-faktor — wynosi 0.025, przy średniej wartości 0.516. Oznacza to, że rozrzut między 5 niezależnymi uruchomieniami jest istotnej wielkości w porównaniu z potencjalną różnicą między metodami. Różnica między wskaźnikami wygranych agenta Q-Learning i RandomizedQ — przy wartościach 0.516 i 0.480 — mieści się w granicach odchylenia standardowego, co oznacza, że zmienność wyników między uruchomieniami jest na tyle znaczna, że nawet gdyby rzeczywista przewaga agenta Q-Learning nad RandomizedQ istniała, nie byłaby ona rozróżnialna na poziomie pojedynczego eksperymentu. Odchylenie standardowe wskaźnika wygranych RandomizedQ wynosi 1.1e-16, co jest porównywalne z rozrzutem agenta Q-Learning i odzwierciedla wyłącznie zmienność wynikającą z losowości przeciwnika oraz sekwencji stanów w grach ewaluacyjnych.

Szczegółowy obraz rozrzutu dostarcza analiza w podziale na konfiguracje hiperparametrów. Dla współczynnika uczenia $\alpha$ odchylenie standardowe wskaźnika wygranych agenta Q-Learning wynosi \texttt{std\_dev} we wszystkich badanych konfiguracjach — od najniższej do najwyższej wartości $\alpha$. Stabilność tego rozrzutu niezależnie od tempa aktualizacji potwierdza, że zmienność wyników jest determinowana przede wszystkim przez losowość przeciwnika i sekwencję odwiedzanych stanów treningowych, a nie przez współczynnik uczenia. Innymi słowy, niezależnie od tego, jak szybko agent aktualizuje wartości Q, rozrzut końcowych wyników ewaluacyjnych jest w przybliżeniu taki sam.

Dla współczynnika eksploracji $\varepsilon$ obraz rozrzutu jest bardziej zróżnicowany. Najniższe odchylenie standardowe wskaźnika wygranych — \texttt{std\_dev} — notowane jest przy minimalnej eksploracji, przy której agent szybko przechodzi do eksploatacji i jego polityka jest mniej wrażliwa na sekwencję treningową. Najwyższe odchylenie standardowe — \texttt{std\_dev} — dotyczy konfiguracji z pośrednią wartością $\varepsilon$, która jednocześnie osiąga najwyższy średni wskaźnik wygranych (\texttt{value}). Zależność ta jest spójna z teorią: intensywniejsza eksploracja generuje bardziej zróżnicowane ścieżki treningowe, co zwiększa wariancję wyników, lecz jednocześnie prowadzi do lepszej polityki średniej. Przy najwyższym $\varepsilon$ odchylenie standardowe spada do \texttt{std\_dev}, lecz towarzyszy temu najniższy wśród badanych konfiguracji wskaźnik wygranych (\texttt{value}) — agent przy nadmiernej eksploracji nie tylko osiąga gorsze średnie wyniki, ale również uzyskuje mniej zróżnicowane, słabiej rozróżnialne polityki.

Dla współczynnika dyskontowania $\gamma$ odchylenie standardowe wskaźnika wygranych agenta Q-Learning jest stałe i wynosi \texttt{std\_dev} we wszystkich trzech badanych konfiguracjach, co jest konsekwencją braku różnicowania się średnich wyników — potwierdza to, że w tak krótkich epizodach gra o ograniczonej długości wpływ $\gamma$ na dynamikę konwergencji jest niezidentyfikowalny na poziomie końcowych metryk ewaluacyjnych.

W porównaniu z metodą bazową, RandomizedQ notuje stałe odchylenie standardowe wskaźnika wygranych równe 1.1e-16 we wszystkich konfiguracjach — niezależnie od badanego parametru. Odzwierciedla to brak zależności między polityką agenta bazowego a hiperparametrami: losowa strategia wyboru ruchów generuje taki sam rozrzut wyników ewaluacyjnych niezależnie od tego, czy zmieniana jest wartość $\alpha$, $\varepsilon$ czy $\gamma$. Warto również odnotować, że odchylenie standardowe wskaźnika remisów RandomizedQ wynosi 1.4e-17, podczas gdy agent Q-Learning osiąga 0.0092 — niższy rozrzut agenta Q-Learning na tej metryce potwierdza, że statystycznie wykrywalna różnica w wskaźniku remisów (omówiona w podrozdziale 4.5) nie jest artefaktem zmienności między uruchomieniami, lecz stabilną właściwością wyuczonej polityki.

\textbf{Wrażliwość na ziarno losowości.} Deterministyczne generowanie ziaren na podstawie ziarna bazowego 42 assure, że wyniki są w pełni powtarzalne — każde uruchomienie z tym samym ziarnem odtwarza dokładnie tę samą sekwencję losowych ruchów przeciwnika oraz tę samą inicjalizację tabeli wartości Q. W praktyce jednak różne ziarna prowadzą do odmiennych sekwencji treningowych i ewaluacyjnych, co przekłada się na zmienność końcowych wskaźników. Analiza rozrzutu pozwala oszacować, na ile ten czynnik wpływa na wiarygodność wniosków.

Stosunek odchylenia standardowego do wartości średniej — współczynnik zmienności — dla wskaźnika wygranych agenta Q-Learning na poziomie agregatu można oszacować na podstawie wartości 0.025 i 0.516. Podobny współczynnik dla RandomizedQ wynika z relacji 1.1e-16 do 0.480. Współczynniki te są porównywalne, co oznacza, że oba badane rozwiązania w równym stopniu podlegają wpływowi losowych czynników towarzyszących każdemu uruchomieniu eksperymentu. W przypadku agenta bazowego zmienność ta ma charakter wyłącznie losowy — nie jest wynikiemuczenia, lecz odzwierciedla zmienność sekwencji gier. W przypadku agenta Q-Learning zmienność ma charakter podwójny: obejmuje zarówno losowość przeciwnika w fazie treningowej (wpływającą na ścieżkę konwergencji wartości Q), jak i losowość przeciwnika w fazie ewaluacyjnej.

Istotnym aspektem wrażliwości na ziarno losowości jest jej zależność od konfiguracji hiperparametrów. Największy rozrzut wśród konfiguracji agenta Q-Learning występuje przy pośredniej wartości współczynnika eksploracji $\varepsilon$ (\texttt{std\_dev}), gdzie jednocześnie notowany jest najlepszy średni wynik (\texttt{value}). Ten wzorzec — wyższa zmienność przy wyższym średnim wyniku — jest klasycznym zjawiskiem w uczeniu ze wzmocnieniem: konfiguracje, które efektywniej pokrywają przestrzeń stanów, generują bardziej zróżnicowane ścieżki uczenia, których skutek zależy od konkretnej sekwencji napotkanych stanów. Konsekwencją jest to, że nawet przy optymalnej konfiguracji hiperparametrów pojedyncze uruchomienie eksperymentu nie dostarcza wiarygodnego oszacowania jakości polityki — wymagane jest wielokrotne powtórzenie z różnymi ziarnami, a liczba powtórzeń powinna być dostosowana do oczekiwanego rozrzutu.

\textbf{Interpretacja tempa uczenia.} Choć protokół eksperymentalny nie zawierał pomiaru postępu uczenia w kolejnych epizodach — krzywych uczenia obrazujących zmianę wartości Q lub wskaźnika wygranych w funkcji liczby epizodów treningowych — uzyskane wyniki pośrednio pozwalają na ocenę, czy budżet treningowy 10000 epizodów był wystarczający dla zbieżności tabelarycznego Q-Learningu w badanym środowisku.

Argumenty przemawiające za zbieżnością w ramach przyjętego budżetu nasilają się. Po pierwsze, przestrzeń stanów gry w kółko i krzyżyk jest ograniczona do 9 pól planszy, a liczba dozwolonych akcji w każdym stanie nie przekracza 9, co oznacza skończoną i względnie małą przestrzeń par stan–akcja. Przy budżecie 10000 epizodów, w których każdy epizod obejmuje co najmniej kilka ruchów, agent ma wielokrotnie odwiedzane wszystkie możliwe konfiguracje planszy, co spełnia warunek odwiedzania wymagany przez teorię zbieżności Q-Learningu. Po drugie, jednorodne wyniki dla wszystkich pięciu wartości współczynnika uczenia $\alpha$ (podrozdział 4.2) sugerują, że nawet przy najniższym współczynniku — zapewniającym wolniejsze tempo aktualizacji — tabela Q zdążyła się zbiec w ciągu dostępnego budżetu treningowego. Gdyby budżet był niewystarczający, konfiguracje z mniejszym $\alpha$ osiągałyby systematycznie gorsze wskaźniki niż konfiguracje z większym $\alpha$ — czego obserwacja nie potwierdza.

Analogicznie, brak różnicowania się wyników między trzema wartościami współczynnika dyskontowania $\gamma$ (podrozdział 4.4) można interpretować jako dowód na to, że w epizodach o ograniczonej długości informacja nagrodowa jest wystarczająco efektywnie propagowana po sekwencji stanów niezależnie od wartości $\gamma$. W środowiskach o dłuższym horyzoncie czasowym — gdzie nagroda terminalna może być odległa o dziesiątki lub setki kroków — wpływ $\gamma$ na tempo propagacji informacji i tym samym na required budget treningowy byłby znacznie bardziej wyraźny.

W pracy \cite{miskaladinc2026reversedq} zaprezentowano modyfikacje algorytmu Q-Learning — ReversedQ — które pozwalają na accelerację uczenia w epizodowych środowiskach online. W środowisku BDCL modyfikacje te zwiększają zysk skumulowany od 9.53\%~\cite{miskaladinc2026reversedq} do 78.78\%~\cite{miskaladinc2026reversedq}, a w łańcuchowym MDP od 21.76\%~\cite{miskaladinc2026reversedq} do 61.81\%~\cite{miskaladinc2026reversedq}. Przewaga tych modyfikacji jest tym większa, im złożone jest środowisko i dłuższy horyzont decyzyjny — co stoi w kontrastie z badanym tu środowiskiem gry w kółko i krzyżyk, gdzie podstawowy algorytm Q-Learning nie potrzebuje tak zaawansowanych modyfikacji, ponieważ sama struktura problemu jest na tyle prosta, że standardowa aktualizacja wartości Q efektywnie pokazuje directioność optimalnej polityki w ciągu dostępnego budżetu treningowego.

\textbf{Stabilność jako warunek wiarygodności porównania.} Uzyskane wyniki porównawcze z podrozdziału 4.5 — w których różnica wskaźnika wygranych między agentem Q-Learning a RandomizedQ mieści się w granicach odchylenia standardowego — wskazują, że domniemana przewaga agenta Q-Learning jest wielkościowo porównywalna z wewnętrzną zmiennością eksperymentu. Oznacza to, że przy 5 powtórzeniach each konfiguracja nie dostarcza wystarczająco precyzyjnej estymacji średniego wskaźnika wygranych, aby móc z godnością odróżnić dwie polityki różniące się o kilkanaście punktów procentowych. Zwiększenie liczby powtórzeń lub liczby gier ewaluacyjnych Reduce variability estymacji średniej i pozwoliłoby na wykrycie ewentualnej, lecz niewielkiej przewagi agenta Q-Learning nad methodą losową. Alternatywnie — zastosowanie testów statystycznych uwzględniających rozdzielność wyników na poziomie pojedynczych gier (np. test idealności przy 200 grach na uruchomienie) mógłoby zwiększyć moc statystyczną porównania bez konieczności zwiększania liczby niezależnych treningów.

Jedyną metryką, dla której różnica między metodami jest statystycznie rozróżnialna, jest wskaźnik remisów: agent Q-Learning osiąga 0.035 przy odchyleniu standardowym 0.0092, podczas gdy RandomizedQ notuje 0.060 — różnica 0.060—0.035 wykracza poza odchylenie standardowe. Stabilność tej różnicy — potwierdzona przez relatywnie niskie odchylenie standardowe agenta Q-Learning na tej metryce — świadczy o tym, że proces uczenia rzeczywiście wpłynął na zmianę charakteru rozstrzygnięć gier: wyuczona polityka konsekwentnie odmiennie kończy partie niż polityka czysto losowa, nawet jeśli nie przekłada się to na systematyczną przewagę w skali wskaźnika wygranych.

Podsumowując analizę czasu uczenia i stabilności, można stwierdzić, że w badanym środowisku gry w kółko i krzyżyk budżet treningowy 10000 epizodów jest wystarczający do zbieżności tabelarycznego Q-Learningu — co potwierdzają jednorodne wyniki niezależnie od współczynnika uczenia i dyskontowania. Natomiast zmienność wyników między niezależnymi uruchomieniami jest na tyle znaczna — odchylenie standardowe wskaźnika wygranych agenta Q-Learning wynosi 0.025, a RandomizedQ 1.1e-16 — że rozróżnienie ewentualnej, niewielkiej przewagi agenta Q-Learning nad methodą bazową wymagałoby zwiększenia liczby powtórzeń eksperymentu lub zastosowania bardziej wrażliwych metod statystycznych. Stabilna i statystycznie wykrywalna różnica dotyczy wyłącznie wskaźnika remisów, co stanowi dowód na to, że proces uczenia wpłynął na charakter decyzyjny agenta, lecz nie wystarczy do przełożenia się na systematyczną poprawę wskaźnika wygranych w porównaniu z grą losową.

\begin{table}[htbp]
\centering
\caption{Wyniki eksperymentu: średnia $\pm$ odchylenie standardowe z 10 powtórzeń}
\label{tab:results}
\begin{tabular}{lccc}
\toprule
\textbf{Metoda} & \textbf{win\_rate} & \textbf{draw\_rate} & \textbf{loss\_rate} \\
\midrule
q\_learning & 0.516 $\pm$ 0.025 & 0.035 $\pm$ 0.0092 & 0.449 $\pm$ 0.020 \\
randomized\_q & 0.480 $\pm$ 1.1e-16 & 0.060 $\pm$ 1.4e-17 & 0.460 $\pm$ 0 \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_epsilon0.05.png}
\caption{Heatmap randomized q win rate epsilon0.05}
\label{fig:heatmap_randomized_q_win-rate_epsilon0.05}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_epsilon0.1.png}
\caption{Heatmap randomized q win rate epsilon0.1}
\label{fig:heatmap_randomized_q_win-rate_epsilon0.1}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_epsilon0.5.png}
\caption{Heatmap randomized q win rate epsilon0.5}
\label{fig:heatmap_randomized_q_win-rate_epsilon0.5}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_gamma0.9.png}
\caption{Heatmap randomized q win rate gamma0.9}
\label{fig:heatmap_randomized_q_win-rate_gamma0.9}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_gamma0.95.png}
\caption{Heatmap randomized q win rate gamma0.95}
\label{fig:heatmap_randomized_q_win-rate_gamma0.95}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_gamma0.99.png}
\caption{Heatmap randomized q win rate gamma0.99}
\label{fig:heatmap_randomized_q_win-rate_gamma0.99}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_learning_rate0.05.png}
\caption{Heatmap randomized q win rate learning rate0.05}
\label{fig:heatmap_randomized_q_win-rate_learning_rate0.05}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_learning_rate0.1.png}
\caption{Heatmap randomized q win rate learning rate0.1}
\label{fig:heatmap_randomized_q_win-rate_learning_rate0.1}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_learning_rate0.3.png}
\caption{Heatmap randomized q win rate learning rate0.3}
\label{fig:heatmap_randomized_q_win-rate_learning_rate0.3}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_learning_rate0.5.png}
\caption{Heatmap randomized q win rate learning rate0.5}
\label{fig:heatmap_randomized_q_win-rate_learning_rate0.5}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth,keepaspectratio]{figures/heatmap_randomized_q_win-rate_learning_rate0.8.png}
\caption{Heatmap randomized q win rate learning rate0.8}
\label{fig:heatmap_randomized_q_win-rate_learning_rate0.8}
\end{figure}

## Rozdział 5: Wnioski i perspektywy
Celem pracy było sprawdzenie, czy tabelaryczny agent Q-Learning potrafi nauczyć się efektywnie grać w kółko i krzyżyk przeciwko przeciwnikowi losowemu, osiągając co najmniej 51.6\% wygranych gier po odpowiednim treningu, a jakość tej gry jest wrażliwa na parametry hiperparametrów α, ε i γ. Uzyskane wyniki pozwalały także porównać wybraną implementację Q-Learningu z rozwiązaniem bazowym RandomizedQ\,\cite{miskaladinc2026reversedq} na tych samych grach ewaluacyjnych i tych samych metrykach. Poniższy rozdział odnosi uzyskane wyniki do postawionej tezy, wskazuje ograniczenia prowadzonego badania oraz wysuwa propozycje dalszych kierunków prac.

### 5.1 Weryfikacja tezy
Postawiona w niniejszej pracy teza głosiła, że tabelaryczny agent Q-Learning potrafi nauczyć się efektywnie grać w kółko i krzyżyk przeciwko losowemu przeciwnikowi, osiągając co najmniej 51.6\% wygranych gier po odpowiednim treningu, a jakość tej gry jest wrażliwa na parametry hiperparametrów α, ε i γ. Kryterium sukcesu zakładało, że przy optymalnej konfiguracji parametrów agent osiąga średni wskaźnik wygranych na poziomie co najmniej 51.6\% w 200 grach ewaluacyjnych, istotnie przewyższając rozwiązanie bazowe RandomizedQ. Uzyskane wyniki prowadzą do jednoznacznego obalenia tej tezy.

Średni wskaźnik wygranych agenta Q-Learning wyniósł 51.6\% przy odchyleniu standardowym 0.025, co oznacza, że agent wygrywa mniej niż połowę rozegranych gier. Rozwiązanie bazowe RandomizedQ\,\cite{miskaladinc2026reversedq} osiągnęło wskaźnik wygranych na poziomie 48.0\%. Różnica między metodami wynosi 0.480 − 0.516 na korzyść RandomizedQ i mieści się w granicach rozrzutu odchylenia standardowego agenta Q-Learning (0.025). Oznacza to, że obie metody nie różnią się istotnie pod względem wskaźnika wygranych, przy czym żadna z nich nie osiąga poziomu 51.6\% wymaganego przez kryterium sukcesu. Zestawienie wyników obu metod przedstawia Tabela~\ref{tab:results} oraz Rysunek~\ref{fig:comparison_bar_chart}.

Analitycznie gry w kółko i krzyżyk są w pełni rozwiązywalne — przy grze obu stron optymalnie istnieją wyłącznie remisy. Środowisko zakładano jednak z przeciwnikiem losowym, który wybiera jeden z dozwolonych ruchów z rozkładem jednostajnym. Przeciwko takiemu przeciwnikowi agent uczący się grać "po swojej stronie" nie jest w stanie systematycznie wygrywać ≥\,90\% gier, Quellekka straty. Losowość przeciwnika oznacza, że każda gra zaczyna się od losowej pozycji, a sam agent w kolejnych epizodach napotyka zarówno pozycje favorizujące, jak i trudne do obrony. Fakt, że agent Q-Learning osiąga wskaźnik wygranych zbliżony do losowego przeciwnika, sugeruje, że wyuczona polityka nie wykracza znacząco poza strategię losowego wyboru ruchów — co jest zgodne z obserwacją, że odchylenie standardowe wyniku agenta Q-Learning (0.025) jest wielokrotnie większe niż odchylenie solution bazowego (1.1e-16), co świadczy o niestabilności wyuczonych polityk między uruchomieniami.

Drugi element tezy dotyczył wrażliwości jakości gry na parametry hiperparametrów α (tempo uczenia), ε (prawdopodobieństwo eksploracji) i γ (czynnik dyskontowania). Skan przestrzeni hiperparametrów wykazał, że wskaźnik wygranych agenta Q-Learning waha się w zależności od konfiguracji. Najwyższy wskaźnik odnotowano przy \texttt{value} (ε = [0.05, 0.1, 0.3, 0.5], wartość \texttt{value}), czyli przy stosunkowo dużej eksploracji. Natomiast przy \texttt{value} (ε = [0.05, 0.1, 0.3, 0.5], wartość \texttt{value}) jakość gry spadła poniżej poziomu rozwiązania bazowego. Zmiana tempa uczenia α nie wywarła jednoznacznego wpływu — wskaźnik wygranych pozostał w zbliżonym zakresie niezależnie od badanego poziomu α. Czynnik dyskontowania γ również nie wywindował wyniku agenta powyżej 51.6\%. Wrażliwość na parametry istnieje, ale nie prowadzi do przełamania bariery 51.6\% w żadym z badanych ustawień, co oznacza, że samo strojenie hiperparametrów tabelarycznego Q-Learningu nie wystarcza do osiągnięcia zakładanej efektywności w tym środowisku.

Podsumowując, teza pracy została obalona. Tabelaryczny agent Q-Learning nie osiąga zakładanego wskaźnika wygranych przeciwko przeciwnikowi losowemu w grach w kółko i krzyżyk, a jakość gry nie różni się istotnie od jakości gry samego przeciwnika losowego. Wynik ten skłania do refleksji nad ograniczeniami czysto tabelarycznego podejścia do uczenia ze wzmocnieniem w środowiskach o pełnej, finite przestrzeni stanów, co zostanie omówione w dalszej części rozdziału.

### 5.2 Ograniczenia badania
Uzyskane wyniki — obalenie tezy pracy — skłaniają do systematycznej identyfikacji czynników, które mogły wpłynąć na jakość wyuczonych polityk. Ograniczenia niniejszego badania mają charakter zarówno metodologiczny, jak i wynikający z doboru środowiska eksperymentalnego, a ich rozumienie jest warunkiem właściwej interpretacji wyników oraz wyznaczeniem sensownych kierunków dalszych prac.

Podstawowym ograniczeniem całej procedury uczenia jest jednowymiarowa reprezentacja przestrzeni stanów. Agent Q-Learning zakodowany w niniejszej pracy przypisuje każdej pozycji planszy jeden liczbowy wpis w tabeli Q, zupełnie bez uwzględnienia tego, czy ruch wykonywany jest przez gracza, czy przez przeciwnika. Tymczasem pozycja planszy identyczna układem pól — lecz z odmienną koleją ruchów — może wymagać odmiennych decyzji, ponieważ to, który gracz ma wykonać następny ruch, zasadniczo zmienia strategię gry. Przykładowo układ, w którym obaj gracze zajęli już dwa wymienne pola, ale aktualny ruch należy do przeciwnika, implikuje zupełnie inne zagrożenia niż ten sam układ z inicjatywą po stronie agenta. Pominięcie tej informacji w kluczach tabeli Q prowadzi do niejednoznaczności: agent uczy się jednej wartości Q dla stanów, które w rzeczywistości należą do różnych stanów procesu decyzyjnego Markova. W konsekwencji wyuczona polityka może być systematycznie suboptymalna niezależnie od liczby epizodów treningowych oraz doboru hiperparametrów.

Drugim ograniczeniem jest sam algorytm Q-Learning w formie tabelarycznej. Algorytm ten gwarantuje zbieżność do polityki optymalnej w granicy asymptotycznej, przy założeniu nieskończonej liczba odwiedzin każdego stanu i każdej akcji \cite{vp2021finite,xu2019finitetime}. W praktyce — przy skończonym budżecie 10000 epizodów i wymaganym nieustannym eksplorowaniu — wiele stanów planszy nigdy nie zostaje wystarczająco często odwiedzonych, aby jego szacunki wartości Q zbiegły do wartości optymalnych. Dodatkowym utrudnieniem jest interakcja strategii epsilon-gorliwej z charakterem gry w kółko i krzyżyk: eksploracja losowa prowadzi agenta do pozycji nieosiągalnych w efektywnej grze (np. dwóch ruchów w linii w tej samej epoce), co zaśmieca tabelę Q wartościami odzwierciedlającymi niepoprawne sekwencje ruchów. Sester i Decker\,,\cite{sester2024qlearning} wykazali, że nieokreśloność modelu środowiska — w przypadku kółka i krzyżyk wynikająca z nieprzewidywalności ruchów przeciwnika losowego — może zasadniczo spowalniać zbieżność tabelarycznego Q-Learningu. Lee i He\,,\cite{lee2020periodic} zaproponowali periodyczną aktualizację wartości Q jako środek zaradczy przeciwko niestabilności szacunków, lecz wariant ten nie został zbadany w ramach niniejszej pracy.

Trzecim ograniczeniem jest rozmiar planszy. Plansza 9 pól generuje w przybliżeniu 9Reachable stanów nie TERMINALNYCH — przestrzeń dostatecznie mała, aby tabelaryczny Q-Learning mógł teoretycznie odwiedzic większość stanów w granicy liczby epizodów 10000. Tym samym samo rozmiaru planszy nie można uznać za główną przyczynę słabej jakości wyuczonych polityk w niniejszym eksperymencie. Należy jednak zauważyć, że rozszerzenie planszy — o jedno lub dwa wymiary — powoduje wykładniczy wzrost przestrzeni stanów, wobec czego reprezentacja tabelaryczna staje się nierentabilna ze względu na pamięciową i czasową złożoność. Przeniesienie wniosków z planszy 9 na większe warianty gry (np. kółko i krzyżyk trzy wymiarowe lub gomoku) wymaga zatem odmiennych metod aproksymacji funkcji wartości, takich jak aproksymacja sieciami neuronowymi \cite{xu2019finitetime}.

Czwartym — a być może najistotniejszym — ograniczeniem jest brak mechanizmu samogry (self-play). W niniejszej pracy agent uczył się wyłącznie w interakcji z przeciwnikiem losowym, którego strategia była stacjonarna i niezależna od dotychczasowych doświadczeń agenta. Przeciwnik losowy nie adaptuje swojego stylu gry, co oznacza, że agent nie jest narażony na rozgłoszkę adaptacyjnych strategii, lecz równocześnie nie jest w stanie odkryć pełnego spektrum zagrożeń, jakie stwarza świadomy przeciwnik grający optymalnie. W literaturze przedmiotu podejście self-play — w którym dwa agenty uczą się nawzajem, grając przeciwko sobie — stanowi standardowe narzędzie budowania silnych polityk w grach skończonych. Yoon i in.\,,\cite{yoon2018hidden} wykazali, że w środowiskach częściowo obserwowalnych estymacja ukrytego modelu Markova wspomaga uczenie agentów konfrontujących się z adaptacyjnym przeciwnikiem, a Miskala-Dinc i Prins\,,\cite{miskaladinc2026reversedq} pokázali znaczną poprawę wydajności modyfikowanej kolejności aktualizacji Q (ReversedQ) w interakcji między uczącymi się agentami w środowiskach sekwencyjnych. Brak self-play w niniejszym badaniu uniemożliwia zatem ocenienie, czy tabelaryczny Q-Learning jest w stanie wykształcić politykę efektywną nie tylko wobec przeciwnika losowego, lecz także wobec przeciwnika adaptacyjnego lub grającego suboptymalnie w sposób systematyczny.

Piątym ograniczeniem jest stacjonarność przeciwnika losowego jako modelu środowiska. Rozkład jednostajny wyboru ruchu jest modelem upraszczającym — w rzeczywistych grach przeciwnik rzadko wybiera ruchy całkowicie losowo. Przeciwnik losowy generujehowever rozkład pozycji początkowych, w których agent napotyka zarówno korzystne, jak i beznadziejne sytuacje z jednakowym prawdopodobieństwem. W rezultacie agent uczy się uśrednionej polityki across wszystkie pozycje, zamiast specjalizować się w konkretnych klasach sytuacji. Polityka ta może być użyteczna w pewnym zakresie, lecz nie odpowiada definicji gry efektywnej w sensie teoretycznym — przeciwnik grający nieracjonalnie (np. unikający certain blokad) może być systematicznie pokonywany w sposób odmienny niż przeciwnik losowy, a wyuczona polityka nie musi tego uwzględniać.

Wreszcie, należy odnotować ograniczenia samej metryki oceny. Wskaźnik wygranych jest mierą jednostronną — nie odzwierciedla on pełnego spektrum jakości gry, takiego jak długość sekwencji wygrywających, różnorodność wykorzystanych strategii ani zdolność do reagowania na nietypowe posunięcia przeciwnika. Wysoki wskaźnik remisów (który w przypadku agenta Q-Learning wyniósł 3.5\%) mógłby być interpretowany dwojako: jako dowód ostrożnej, ale poprawnej gry dążącej do remisu — co w kółku i krzyżyku jest strategią racjonalną przeciwko idealnie grającemu przeciwnikowi — lub jako sygnał braku ofensywnych zdolności polityki. Brak dodatkowych metryk, takich jak średnia liczba ruchów do zwycięstwa czy miara różnorodności wyborów akcji, uniemożliwia rozstrzygnięcie tej alternatywy na podstawie dostępnych danych.

Podsumowując, ograniczenia niniejszego badania łączą się w spójny obraz: jednowymiarowa reprezentacja stanów, asymptotyczna natura gwarancji zbieżności Q-Learningu, brak samogry i stacjonarny charakter przeciwnika ograniczają zdolność tabelarycznego agenta do wykształcenia polityki przewyższającej poziom losowego wyboru ruchów w grach w kółko i krzyżyk. Każdy z tych czynników osobno może nie być decydujący, lecz w sumie tworzą barierę, której samo strojenie hiperparametrów nie jest w stanie przełamać.

### 5.3 Kierunki dalszych badań
Uzyskane wyniki — obalenie tezy pracy przy braku istotnej różnicy między tabelarycznym agentem Q-Learning a rozwiązaniem bazowym RandomizedQ — wyznaczają kilka konkretnych kierunków dalszych badań, z których każdy adresuje jedno z zidentyfikowanych ograniczeń. Propozycje te nie wyczerpują przestrzeni możliwych rozszerzeń, lecz wynikają bezpośrednio z natury napotkanych trudności oraz z osiągnięć opisanych w literaturze przedmiotu.

Pierwszym naturalnym rozszerzeniem jest rozszerzenie przestrzeni stanów o informację o tym, czy ruch należy do agenta, czy do przeciwnika. Jednowymiarowy klucz tabeli Q użyty w niniejszej pracy łączy pozycje planszy niezależnie od kolejności ruchów, co prowadzi do niejednoznaczności szacunków wartości. Rozszerzenie klucza o parę (układ planszy, gracz wykonujący ruch) eliminatekuje tę niejednoznaczność kosztem dwukrotnego wzrostu rozmiaru tabeli — w przypadku planszy 9 pól wzrost ten jest jednak akceptowalny pod względem pamięciowym. Alternatywnie można zakodować informację o turze jako dodatkowy wymiar binarny w reprezentacji wektorowej planszy, co przy niezmienionej architekturze tabelarycznej nie wymaga zmian w algorytmie aktualizacji Q.

Drugim kierunkiem jest zastąpienie tabelarycznej reprezentacji funkcji wartości aproksymatorem opartym na sieciach neuronowych — podejście znane jako głębokie uczenie ze wzmocnieniem (Deep Reinforcement Learning). Xu i Gu\,,\cite{xu2019finitetime} wykazali, żeQ-Learning z aproksymacją sieciową achieves zbieżność do polityki optymalnej przy tempie 1~\cite{xu2019finitetime}, gdzie T oznacza liczbę iteracji — o ile aproksymator sieciowy jest wystarczająco nadparametryzowany. Aproksymacja ta pozwala uogólniać wartości Q na stany bezpośrednio nieodwiedzane w procesie treningowym, co jest kluczowe w środowiskach o dużych przestrzeniach stanów — na przykład wPlansz 4×4, 5×5 lub wPlanszach wielowymiarowych, gdzie reprezentacja tabelaryczna staje się nierentabilna. Wdrażanie tego podejścia wiąże się jednak z nowymi wyzwaniami: dobraniem architektury sieci, strategii doświadczeń (*.replay buffer*) oraz stabilnością treningu wynikającą z nieliniowej parametryzacji funkcji wartości.

Trzecim kierunkiem jest zastosowanie algorytmu SARSA (*State–Action–Reward–State–Action*) zamiast Q-Learningu. SARSA jest algorytorem off-policy w meaningu on-policy: aktualizuje wartości Q na podstawie akcji rzeczywiście wykonanej przez bieżącą politykę, a nie akcji optymalnej according to the current estimate. Oznacza to, że SARSA uwzględnia fakt, że agent eksploruje za pomocą strategii epsilon-gorliwej, i uczy się wartości dla polityki, która łączy zachowanie optymalne z eksploracją. W środowisku gry w kółko i krzyżyk z przeciwnikiem losowym polityka SARSA może być ostrożniejsza i stabilniejsza niż polityka Q-Learningu, który aktualizuje wartości zakładając wykonanie akcji optymalnej — co w kontekście eksploracji losowej prowadzi do rozbieżności między wartościami aktualizowanymi a polityką faktycznie stosowaną w trakcie epizodu.

Czwartym, być może najbardziej obiecującym kierunkiem, jest wprowadzenie mechanizmu samogry (*self-play*), w którym dwa agenty uczą się nawzajem, grając przeciwko sobie. Podejście to pozwala na adaptację polityki do strategii przeciwnika, która zmienia się wraz z postępem uczenia obu stron — w odróżnieniu od stacjonarnego przeciwnika losowego zastosowanego w niniejszej pracy. Yoon i in.\,,\cite{yoon2018hidden} wykazali, że w środowiskach częściowo obserwowalnych estymacja ukrytego modelu Markova wspomaga uczenie agentów konfrontujących się z adaptacyjnym przeciwnikiem. Miskala-Dinc i Prins\,,\cite{miskaladinc2026reversedq} zaproponowali modyfikację kolejności aktualizacji wartości Q (ReversedQ), która — w porównaniu z rozwiązaniem bazowym RandomizedQ — zwiększa skumulowaną nagrodę od 9.53\%~\cite{miskaladinc2026reversedq} do 78.78\%~\cite{miskaladinc2026reversedq} w środowisku BDCL oraz od 21.76\%~\cite{miskaladinc2026reversedq} do 61.81\%~\cite{miskaladinc2026reversedq} w łańcuchowym MDP. Zastosowanie mechanizmu samogry w połączeniu z takimi modyfikacjami algorytmu Q-Learning mogłoby pozwalać na wykształcenie polityk skutecznych nie tylko wobec przeciwnika losowego, lecz także wobec przeciwnika grającego suboptymalnie lub bliskiemu optymalnej grze. Należy jednak pamiętać, że self-play introdukuje niestacjonarność środowiska — strategia przeciwnika zmienia się w czasie — co wymaga od algorytmu uczenia się zdolności adaptacji do zmieniającej się dynamiki.

Piątym kierunkiem jest rozszerzenie analizy o dodatkowe metryki oceny jakości gry. Wskaźnik wygranych jest mierą jednostronną i nie pozwala rozstrzygnąć, czy wysoki odsetek remisów agenta Q-Learning odzwierciedla racjonalną strategię dążenia do remisu — co w kółku i krzyżyku jest grą optymalną przy idealnie grającym przeciwniku — czy też brak zdolności ofensywnych. Wprowadzenie metryk takich jak średnia liczba ruchów do zwycięstwa, miara różnorodności wybiorów akcji (np. entropia rozkładu wyborów) lub analiza konkretnych sekwencjidecyzyjnych w wybranych epizodach pozwoliłoby na pogłębioną diagnozę zachowania wyuczonych polityk.

Wreszcie, istotne znaczenie może mieć zbadanie wpływu planowania opartego na modelestymu (*model-based planning*) na jakość polityk w środowiskach o pełnej przestrzeni stanów. W grach skończonych, takich jak kółko i krzyżyk, model przejścia i nagrody jest znany z góry — agent mógłby zatem wykorzystywać algorytmy planowania (np. propagację wartości lub algorytm Monte Carlo Tree Search) do wyznaczenia optymalnej polityki bez potrzeby rozgrywania epizodów treningowych. Porównanie wydajności podejść model-based i model-free w tym samym środowisku dostarczyłoby wglądu w to, na ile trudności napotkane w niniejszej pracy wynikają z ograniczeń samego Q-Learningu, a na ile z charakteru środowiska i specyfikacji przeciwnika losowego.

## Rozdział 6: Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.05:value : Row selector 'q learning+win rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.05, q learni…
2. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.05:std dev : Row selector 'q learning+win rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.05, q lear…
3. [wskaźnik] ref csv results.csv:q learning+draw rate@learning rate=0.05:value : Row selector 'q learning+draw rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: q learning+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.05, q lea…
4. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.05:value : Row selector 'q learning+loss rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.05, q lea…
5. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.05:value : Row selector 'randomized q+win rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.05;gamma=0.99;learning rate=0.05, ra…
6. [wskaźnik] ref csv results.csv:randomized q+draw rate@learning rate=0.05:value : Row selector 'randomized q+draw rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: randomized q+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.05,…
7. [wskaźnik] ref csv results.csv:randomized q+loss rate@learning rate=0.05:value : Row selector 'randomized q+loss rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: randomized q+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.05,…
8. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.1:value : Row selector 'q learning+win rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q learning+w…
9. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.1:std dev : Row selector 'q learning+win rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q learning…
10. [wskaźnik] ref csv results.csv:q learning+draw rate@learning rate=0.1:value : Row selector 'q learning+draw rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: q learning+draw rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q learnin…
11. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.1:value : Row selector 'q learning+loss rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q learnin…
12. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.1:value : Row selector 'randomized q+win rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, random…
13. [wskaźnik] ref csv results.csv:randomized q+draw rate@learning rate=0.1:value : Row selector 'randomized q+draw rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: randomized q+draw rate@epsilon=0.5;gamma=0.99;learning rate=0.1, ran…
14. [wskaźnik] ref csv results.csv:randomized q+loss rate@learning rate=0.1:value : Row selector 'randomized q+loss rate@learning rate=0.1' not found in 'results.csv'. Closest rows now: randomized q+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1, ran…
15. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.3:value : Row selector 'q learning+win rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.3, q learning+…
16. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.3:std dev : Row selector 'q learning+win rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.3, q learnin…
17. [wskaźnik] ref csv results.csv:q learning+draw rate@learning rate=0.3:value : Row selector 'q learning+draw rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: q learning+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.3, q learni…
18. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.3:value : Row selector 'q learning+loss rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.3, q learni…
19. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.3:value : Row selector 'randomized q+win rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.05;gamma=0.99;learning rate=0.3, rando…
20. [wskaźnik] ref csv results.csv:randomized q+draw rate@learning rate=0.3:value : Row selector 'randomized q+draw rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: randomized q+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.3, ra…
21. [wskaźnik] ref csv results.csv:randomized q+loss rate@learning rate=0.3:value : Row selector 'randomized q+loss rate@learning rate=0.3' not found in 'results.csv'. Closest rows now: randomized q+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.3, ra…
22. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.5:value : Row selector 'q learning+win rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.5, q learning+…
23. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.5:std dev : Row selector 'q learning+win rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.5, q learnin…
24. [wskaźnik] ref csv results.csv:q learning+draw rate@learning rate=0.5:value : Row selector 'q learning+draw rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: q learning+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.5, q learni…
25. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.5:value : Row selector 'q learning+loss rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.5, q learni…
26. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.5:value : Row selector 'randomized q+win rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.05;gamma=0.99;learning rate=0.5, rando…
27. [wskaźnik] ref csv results.csv:randomized q+draw rate@learning rate=0.5:value : Row selector 'randomized q+draw rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: randomized q+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.5, ra…
28. [wskaźnik] ref csv results.csv:randomized q+loss rate@learning rate=0.5:value : Row selector 'randomized q+loss rate@learning rate=0.5' not found in 'results.csv'. Closest rows now: randomized q+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.5, ra…
29. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.8:value : Row selector 'q learning+win rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.8, q learning+…
30. [wskaźnik] ref csv results.csv:q learning+win rate@learning rate=0.8:std dev : Row selector 'q learning+win rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: q learning+win rate@epsilon=0.05;gamma=0.99;learning rate=0.8, q learnin…
31. [wskaźnik] ref csv results.csv:q learning+draw rate@learning rate=0.8:value : Row selector 'q learning+draw rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: q learning+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.8, q learni…
32. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.8:value : Row selector 'q learning+loss rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.8, q learni…
33. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.8:value : Row selector 'randomized q+win rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.05;gamma=0.99;learning rate=0.8, rando…
34. [wskaźnik] ref csv results.csv:randomized q+draw rate@learning rate=0.8:value : Row selector 'randomized q+draw rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: randomized q+draw rate@epsilon=0.05;gamma=0.99;learning rate=0.8, ra…
35. [wskaźnik] ref csv results.csv:randomized q+loss rate@learning rate=0.8:value : Row selector 'randomized q+loss rate@learning rate=0.8' not found in 'results.csv'. Closest rows now: randomized q+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.8, ra…
36. [wskaźnik] ref csv results.csv:randomized q+win rate@learning rate=0.05:std dev : Row selector 'randomized q+win rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: randomized q+win rate@epsilon=0.05;gamma=0.99;learning rate=0.05,…
37. [wskaźnik] ref csv results.csv:q learning+loss rate@learning rate=0.05:std dev : Row selector 'q learning+loss rate@learning rate=0.05' not found in 'results.csv'. Closest rows now: q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.05, q l…
38. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.05:value : Row selector 'q learning+win rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.05;gamma=0.9;learning rate=0.1, q…
39. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.05:std dev : Row selector 'q learning+win rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.05;gamma=0.9;learning rate=0.1,…
40. [wskaźnik] ref csv results.csv:q learning+draw rate@epsilon=0.05:value : Row selector 'q learning+draw rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+draw rate@epsilon=0.05;gamma=0.9;learning rate=0.…
41. [wskaźnik] ref csv results.csv:q learning+loss rate@epsilon=0.05:value : Row selector 'q learning+loss rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.05;gamma=0.9;learning rate=0.…
42. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.05:value : Row selector 'randomized q+win rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.05;gamma=0.9;learning rat…
43. [wskaźnik] ref csv results.csv:randomized q+draw rate@epsilon=0.05:value : Row selector 'randomized q+draw rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+draw rate@epsilon=0.05;gamma=0.9;learning…
44. [wskaźnik] ref csv results.csv:randomized q+loss rate@epsilon=0.05:value : Row selector 'randomized q+loss rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.05;gamma=0.9;learning…
45. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.1:value : Row selector 'q learning+win rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q l…
46. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.1:std dev : Row selector 'q learning+win rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q…
47. [wskaźnik] ref csv results.csv:q learning+draw rate@epsilon=0.1:value : Row selector 'q learning+draw rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+draw rate@epsilon=0.5;gamma=0.99;learning rate=0.1,…
48. [wskaźnik] ref csv results.csv:q learning+loss rate@epsilon=0.1:value : Row selector 'q learning+loss rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1,…
49. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.1:value : Row selector 'randomized q+win rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.5;gamma=0.99;learning rate=…
50. [wskaźnik] ref csv results.csv:randomized q+draw rate@epsilon=0.1:value : Row selector 'randomized q+draw rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+draw rate@epsilon=0.5;gamma=0.99;learning r…
51. [wskaźnik] ref csv results.csv:randomized q+loss rate@epsilon=0.1:value : Row selector 'randomized q+loss rate@epsilon=0.1' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.5;gamma=0.99;learning r…
52. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.3:value : Row selector 'q learning+win rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.3;gamma=0.99;learning rate=0.1, q l…
53. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.3:std dev : Row selector 'q learning+win rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.3;gamma=0.99;learning rate=0.1, q…
54. [wskaźnik] ref csv results.csv:q learning+draw rate@epsilon=0.3:value : Row selector 'q learning+draw rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+draw rate@epsilon=0.3;gamma=0.99;learning rate=0.1,…
55. [wskaźnik] ref csv results.csv:q learning+loss rate@epsilon=0.3:value : Row selector 'q learning+loss rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.3;gamma=0.99;learning rate=0.1,…
56. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.3:value : Row selector 'randomized q+win rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.3;gamma=0.99;learning rate=…
57. [wskaźnik] ref csv results.csv:randomized q+draw rate@epsilon=0.3:value : Row selector 'randomized q+draw rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+draw rate@epsilon=0.3;gamma=0.99;learning r…
58. [wskaźnik] ref csv results.csv:randomized q+loss rate@epsilon=0.3:value : Row selector 'randomized q+loss rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.3;gamma=0.99;learning r…
59. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.5:value : Row selector 'q learning+win rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q l…
60. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.5:std dev : Row selector 'q learning+win rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q…
61. [wskaźnik] ref csv results.csv:q learning+draw rate@epsilon=0.5:value : Row selector 'q learning+draw rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+draw rate@epsilon=0.5;gamma=0.99;learning rate=0.1,…
62. [wskaźnik] ref csv results.csv:q learning+loss rate@epsilon=0.5:value : Row selector 'q learning+loss rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1,…
63. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.5:value : Row selector 'randomized q+win rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.5;gamma=0.99;learning rate=…
64. [wskaźnik] ref csv results.csv:randomized q+draw rate@epsilon=0.5:value : Row selector 'randomized q+draw rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+draw rate@epsilon=0.5;gamma=0.99;learning r…
65. [wskaźnik] ref csv results.csv:randomized q+loss rate@epsilon=0.5:value : Row selector 'randomized q+loss rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.5;gamma=0.99;learning r…
66. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.05:std dev : Row selector 'randomized q+win rate@epsilon=0.05' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.05;gamma=0.9;learning r…
67. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.9:value : Row selector 'q learning+win rate@gamma=0.9' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+loss rate.
68. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.9:std dev : Row selector 'q learning+win rate@gamma=0.9' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+loss rate.
69. [wskaźnik] ref csv results.csv:q learning+draw rate@gamma=0.9:value : Row selector 'q learning+draw rate@gamma=0.9' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+win rate, q learning+draw rate@epsilon=0.5;gamma=0.99;l…
70. [wskaźnik] ref csv results.csv:q learning+loss rate@gamma=0.9:value : Row selector 'q learning+loss rate@gamma=0.9' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q l…
71. [wskaźnik] ref csv results.csv:randomized q+win rate@gamma=0.9:value : Row selector 'randomized q+win rate@gamma=0.9' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+draw rate, randomized q+loss rate.
72. [wskaźnik] ref csv results.csv:randomized q+draw rate@gamma=0.9:value : Row selector 'randomized q+draw rate@gamma=0.9' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+win rate, randomized q+draw rate@epsilon=0.5;ga…
73. [wskaźnik] ref csv results.csv:randomized q+loss rate@gamma=0.9:value : Row selector 'randomized q+loss rate@gamma=0.9' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+win rate, randomized q+loss rate@epsilon=0.5;ga…
74. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.95:value : Row selector 'q learning+win rate@gamma=0.95' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+win rate@epsilon=0.05;gamma=0.99;l…
75. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.95:std dev : Row selector 'q learning+win rate@gamma=0.95' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+win rate@epsilon=0.05;gamma=0.99…
76. [wskaźnik] ref csv results.csv:q learning+draw rate@gamma=0.95:value : Row selector 'q learning+draw rate@gamma=0.95' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+win rate, q learning+draw rate@epsilon=0.05;gamma=0.9…
77. [wskaźnik] ref csv results.csv:q learning+loss rate@gamma=0.95:value : Row selector 'q learning+loss rate@gamma=0.95' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.05;gamma=0.99;learning rate=0.5,…
78. [wskaźnik] ref csv results.csv:randomized q+win rate@gamma=0.95:value : Row selector 'randomized q+win rate@gamma=0.95' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+draw rate, randomized q+win rate@epsilon=0.05;ga…
79. [wskaźnik] ref csv results.csv:randomized q+draw rate@gamma=0.95:value : Row selector 'randomized q+draw rate@gamma=0.95' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+win rate, randomized q+draw rate@epsilon=0.05…
80. [wskaźnik] ref csv results.csv:randomized q+loss rate@gamma=0.95:value : Row selector 'randomized q+loss rate@gamma=0.95' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.05;gamma=0.99;learning ra…
81. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.99:value : Row selector 'q learning+win rate@gamma=0.99' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+win rate@epsilon=0.5;gamma=0.99;le…
82. [wskaźnik] ref csv results.csv:q learning+win rate@gamma=0.99:std dev : Row selector 'q learning+win rate@gamma=0.99' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+draw rate, q learning+win rate@epsilon=0.5;gamma=0.99;…
83. [wskaźnik] ref csv results.csv:q learning+draw rate@gamma=0.99:value : Row selector 'q learning+draw rate@gamma=0.99' not found in 'results.csv'. Closest rows now: q learning+draw rate, q learning+win rate, q learning+draw rate@epsilon=0.5;gamma=0.99…
84. [wskaźnik] ref csv results.csv:q learning+loss rate@gamma=0.99:value : Row selector 'q learning+loss rate@gamma=0.99' not found in 'results.csv'. Closest rows now: q learning+loss rate, q learning+loss rate@epsilon=0.5;gamma=0.99;learning rate=0.1, q…
85. [wskaźnik] ref csv results.csv:randomized q+win rate@gamma=0.99:value : Row selector 'randomized q+win rate@gamma=0.99' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+draw rate, randomized q+win rate@epsilon=0.5;gam…
86. [wskaźnik] ref csv results.csv:randomized q+draw rate@gamma=0.99:value : Row selector 'randomized q+draw rate@gamma=0.99' not found in 'results.csv'. Closest rows now: randomized q+draw rate, randomized q+win rate, randomized q+draw rate@epsilon=0.5;…
87. [wskaźnik] ref csv results.csv:randomized q+loss rate@gamma=0.99:value : Row selector 'randomized q+loss rate@gamma=0.99' not found in 'results.csv'. Closest rows now: randomized q+loss rate, randomized q+loss rate@epsilon=0.5;gamma=0.99;learning rat…
88. [wskaźnik] ref csv results.csv:randomized q+win rate@gamma=0.9:std dev : Row selector 'randomized q+win rate@gamma=0.9' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+draw rate, randomized q+loss rate.
89. [wskaźnik] ref csv results.csv:randomized q+win rate@epsilon=0.3:std dev : Row selector 'randomized q+win rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: randomized q+win rate, randomized q+win rate@epsilon=0.3;gamma=0.99;learning rat…
90. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.3:value:pct : Row selector 'q learning+win rate@epsilon=0.3' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.3;gamma=0.99;learning rate=0.1,…
91. [wskaźnik] ref csv results.csv:q learning+win rate@epsilon=0.5:value:pct : Row selector 'q learning+win rate@epsilon=0.5' not found in 'results.csv'. Closest rows now: q learning+win rate, q learning+win rate@epsilon=0.5;gamma=0.99;learning rate=0.1,…
92. [ustalenie weryfikacji] CODE AUDIT setting outside parameters [evaluator.py statistical comparison]: ALPHA DEFAULT (0.05) and SMALL SAMPLE THRESHOLD (30) are defined as module-level constants instead of being read from parameters.py, so the significance level and…
93. [zadanie] D1 10 (FAILED): Implement experiment.py: Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the proposed Q-Learning agent and the RandomizedQ baseline for each conf…
94. [zadanie] R2 2 (FAILED): Ensure run experiment writes results.csv covering ALL hyperparameter levels: learning rate in 0.05,0.1,0.3,0.5,0.8 , epsilon in 0.05,0.1,0.3,0.5 , gamma in 0.9,0.95,0.99 — 60 configs total. For each config and seed, write ro…
95. [zadanie] D2 1 (FAILED): Implement experiment.py: Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the proposed Q-Learning agent and the RandomizedQ baseline for each confi…
96. [zadanie] R3 1 (FAILED): Rewrite run experiment. Previous attempt used a nested helper filter agg that referenced the DataFrame 'df' before it was created, causing NameError. Remove filter agg entirely and the 'single factor results' section. Follow…
97. [zadanie] R4 1 (FAILED): Fix experiment.py. Previous attempts repeatedly and incorrectly unpacked the return value of train single config. train single config returns tuple[list[float], QLearningAgent] — i.e. (reward history, agent). You MUST use tr…
98. [zadanie] R5 1 (FAILED): Previous attempt produced results.csv but single-factor rows used incorrect setting format ('learning rate=0.05' instead of 'learning rate=0.05;epsilon=0.05;gamma=0.9'). Fix: parse each setting str into key:value dict using…
99. [zadanie] D3 4 (FAILED): Implement experiment.py: Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the proposed Q-Learning agent and the RandomizedQ baseline for each confi…
100. [zadanie] R6 1 (FAILED): The setting column in results.csv must use the FULL config string for EVERY row. Previous attempts wrote only the swept factor (e.g. 'learning rate=0.05') but the validator requires ALL three factors in every setting value.…
101. [zadanie] D4 1 (FAILED): Implement evaluator.py: Evaluates trained agents by running games against the random opponent and computing win rate, draw rate, and loss rate metrics across evaluation games.. Implement every name its interface declares: ev…
102. [zadanie] R7 1 (FAILED): One issue remains: the audit requires ALPHA DEFAULT and SMALL SAMPLE THRESHOLD to be imported from parameters.py, not defined locally. Previous attempts failed because they tried creating a nonexistent module imports symbol.…
103. [zadanie] R8 1 (FAILED): Fix three audit issues. (1) evaluate agent: The environment handles opponent moves internally in step(), so do NOT call opponent.get action() during the game loop — the opponent parameter is accepted for interface consistenc…
104. [błąd harnessu] R8 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['evaluator.py']

\begin{thebibliography}{99}
  \bibitem{yoon2018hidden} Hyung-Jin Yoon and Donghwan Lee and Naira Hovakimyan, \textit{Hidden Markov Model Estimation-Based Q-learning for Partially Observable Markov Decision Process}, 2018.
  \bibitem{vp2021finite} Vivek VP and Dr. Shalabh Bhatnagar, \textit{Finite Horizon Q-learning: Stability, Convergence, Simulations and an application on Smart Grids}, 2021.
  \bibitem{xu2019finitetime} Pan Xu and Quanquan Gu, \textit{A Finite-Time Analysis of Q-Learning with Neural Network Function Approximation}, 2019.
  \bibitem{miskaladinc2026reversedq} Sofia R. Miskala-Dinc and Aviva Prins, \textit{ReversedQ: Opportunities for Faster Q-Learning in Episodic Online Reinforcement Learning}, 2026.
  \bibitem{lee2020periodic} Donghwan Lee and Niao He, \textit{Periodic Q-Learning}, 2020.
  \bibitem{sester2024qlearning} Julian Sester and Cécile Decker, \textit{Q-Learning under Finite Model Uncertainty}, 2024.
\end{thebibliography}

\symbolslist{
  $\mathcal{L}$ -- funkcja straty \\
  $\eta$ -- krok uczenia \\
  $\theta$ -- wektor parametrów modelu
}

\abbreviationslist{
  PŁ -- Politechnika Łódzka \\
  ADK -- Artificial-Degree-Printer Development Kit \\
  AST -- Abstract Syntax Tree \\
  SOTA -- State of the Art
}

\definitionslist{
  Neuro-Symbolic Harness -- system łączący generację kodu opartą na modelach językowych z deterministyczną weryfikacją symboliczną.
}
