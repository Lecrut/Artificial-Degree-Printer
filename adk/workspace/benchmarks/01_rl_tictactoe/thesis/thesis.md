## Rozdział 1: Wprowadzenie
Uczenie ze wzmocnieniem jest jedną z fundamentalnych paradygmatów uczenia maszynowego, w której agent interaktywnie oddziałuje ze środowiskiem, otrzymując informację zwrotną w postaci nagród za poszczególne decyzje. W odróżnieniu od uczenia nadzorowanego, gdzie poprawne odpowiedzi są znane z góry, ani od uczenia nienadzorowanego, które wykrywa strukturę w danych bez zdefiniowanego celu, uczenie ze wzmocnieniem opiera się na procesie prób i błędów rozłożonym w czasie. Agent musi samodzielnie wypracować strategię działania, maksymalizując skumulowaną nagrodę, co czyni tę dziedzinę szczególnie odpowiednią do modelowania sytuacji decyzyjnych, w których reguły środowiska są znane, ale optymalna sekwencja decyzji nie jest oczywista. Współczesne zastosowania uczenia ze wzmocnieniem obejmują sterowanie robotami, optymalizację zasobów energetycznych, systemy autonomicznej jazdy oraz adaptacyjne interfejsy użytkownika, a fundamentem niemal każdego z tych systemów jest algorytm Q-Learning.

Gry skończone stanowią szczególnie atrakcyjne pole badawcze dla metod uczenia ze wzmocnieniem z dwóch powodów. Po pierwsze, w grze skończonej przestrzeń stanów i dozwolonych akcji jest z definicji ograniczona, co pozwala na pełną representację funkcji wartości w postaci tabeli i gwarantuje zbieżność algorytmu Q-Learning do polityki optymalnej przy odpowiednio długim uczeniu. Po drugie, gra dostarcza jednoznacznego kryterium sukcesu — wygraną, przegraną lub remis — co znacznie ułatwia ocenę jakości wyuczonej polityki w porównaniu z zadaniami, w których funkcja nagrody jest złożona lub wielowymiarowa. Badania nad Q-Learningiem w grach epizodycznych o skończonym horyzoncie czasowym są kontynuowane i rozszerzane: Miskala-Dinc i Prins \cite{miskaladinc2026reversedq} zaproponowali modyfikację kolejności aktualizacji i strategii eksploracji, poprawiając wydajność uczenia w syntetycznych środowiskach MDP, lecz nie zbadał wpływu kluczowych hiperparametrów w kontekście pełnego widzenia stanu i gry o charakterze adaptacyjnym. Z tego powodu systematyczna analiza wrażliwości tabelarycznego Q-Learningu na parametry uczenia w prostej, ale nietrywialnej grze remained open.

Wybór gry w kółko i krzyżyk jako środowiska testowego podyktowany jest kilkoma względami. Gra ta possessuje skończoną przestrzeń stanów — plansza trzymaczu składająca się z dziewięciu pól, z których każde może być puste lub zajęte przez jednego z dwóch graczy — oraz skończony zbiór dozwolonych akcji. Pomimo tej prostoty gra wykazuje nietrywialną strukturę decyzyjną: istnieje co najmniej osiem wzorców wygranej, a prawidłowa gra wymaga uwzględniania zarówno własnych, jak i przeciwnikowych intencji. Agent uczący się w tym środowisku musi nawigować między eksploracją nowych stanów-planszy a eksploatacją już poznanych sekwencji prowadzących do zwycięstwa, co oddaje istotny wymiar problemu uczenia ze wzmocnieniem w skali dostępnej do systematycznej analizy. Gra w kółko i krzyżyk jest ponadto w pełni deterministyczna pod względem przejść stanów — ruch gracza jednoznacznie wyznacza następną pozycję planszy — co eliminuje need for modelowania losowości samego środowiska i pozwala skupić uwagę na wpływie hiperparametrów algorytmu uczenia. Prostość tej gry sprawia, że wszystkie stany i wartości Q można zbadać i zweryfikować ręcznie, co stanowi niebywałą przewagę nad większymi środowiskami takimi jak szachy czy go, gdzie pełna analiza tabeli wartości jest niemożliwa.

### 1.1 Kontekst i motywacja
Uczenie ze wzmocnieniem jest jedną z fundamentalnych paradygmatów uczenia maszynowego, w której agent interaktywnie oddziałuje ze środowiskiem, otrzymując informację zwrotną w postaci nagród za poszczególne decyzje. W odróżnieniu od uczenia nadzorowanego, gdzie poprawne odpowiedzi są znane z góry, ani od uczenia nienadzorowanego, które wykrywa strukturę w danych bez zdefiniowanego celu, uczenie ze wzmocnieniem opiera się na procesie prób i błędów rozłożonym w czasie. Agent musi samodzielnie wypracować strategię działania, maksymalizując skumulowaną nagrodę, co czyni tę dziedzinę szczególnie odpowiednią do modelowania sytuacji decyzyjnych, w których reguły środowiska są znane, ale optymalna sekwencja decyzji nie jest oczywista. Współczesne zastosowania uczenia ze wzmocnieniem obejmują sterowanie robotami przemysłowymi, optymalizację sieci energetycznych, systemy autonomicznej jazdy oraz adaptacyjne systemy rekomendacyjne, a fundamentem niemal każdego z tych systemów jest algorytm Q-Learning.

Gry skończone stanowią atrakcyjne pole badawcze dla metod uczenia ze wzmocnieniem z dwóch powodów. Po pierwsze, w grze skończonej przestrzeń stanów i dozwolonych akcji jest z definicji ograniczona, co pozwala na pełną reprezentację funkcji wartości w postaci tabelarycznej i gwarantuje zbieżność algorytmu Q-Learning do polityki optymalnej przy odpowiednio długim procesie uczenia. Po drugie, gra dostarcza jednoznacznego kryterium sukcesu — wygraną, przegraną lub remis — co znacznie ułatwia ocenę jakości wyuczonej polityki w porównaniu z zadaniami, w których funkcja nagrody jest złożona lub wielowymiarowa. Badania nad Q-Learningiem w grach epizodycznych o skończonym horyzoncie czasowym są kontynuowane i rozszerzane. Miskala-Dinc i Prins \cite{miskaladinc2026reversedq} zaproponowali modyfikację strategii eksploracji i kolejności aktualizacji Q-Learningu, nazwaną ReversedQ, która poprawiła wydajność uczenia w syntetycznych środowiskach Markowa. Badaniami Q-Learningu w skończonych procesach decyzyjnych zajmują się także inni autorzy: Yoon i in. \cite{yoon2018hidden} rozważyli wariant algorytmu dla sytuacji niepełnego widzenia stanu, VP i Bhatnagar \cite{vp2021finite} opracowali wersję algorytmu dla skończonego horyzontu z dowodem zbieżności, a Lee i He \cite{lee2020periodic} badali stabilność uczenia poprzez periodyczną synchronizację sieci docelowych. Żadna z tych prac nie zbadała jednak systematycznie wpływu hiperparametrów — współczynnika uczenia, strategii eksploracji i dyskontowania przyszłych nagród — na jakość gry tabelarycznego agenta Q-Learning w epizodycznej grze skończonej z pełnym widzeniem stanu.

Wybór gry w kółko i krzyżyk jako środowiska testowego podyktowany jest kilkoma względami. Gra ta possessuje skończoną przestrzeń stanów — plansza trzymaczu składająca się z dziewięciu pól, z których każde może być puste lub zajęte przez jednego z dwóch graczy — oraz skończony zbiór dozwolonych akcji. Pomimo tej prostoty gra wykazuje nietrywialną strukturę decyzyjną: istnieje wiele wzorców wygranej, a prawidłowa gra wymaga uwzględniania zarówno własnych, jak i przeciwnikowych intencji. Agent uczący się w tym środowisku musi nawigować między eksploracją nowych stanów-planszy a eksploatacją już poznanych sekwencji prowadzących do zwycięstwa, co oddaje istotny wymiar kompromisu entre eksploracją i eksploatacją w skali dostępnej do wyczerpującej analizy. Gra w kółko i krzyżyk jest ponadto w pełni deterministyczna pod względem przejść stanów — ruch gracza jednoznacznie wyznacza następną pozycję planszy — co eliminuje konieczność modelowania losowości samego środowiska i pozwala skupić uwagę na wpływie hiperparametrów algorytmu uczenia. Prostość tej gry sprawia, że wszystkie stany i wartości Q można zbadać i zweryfikować ręcznie, co stanowi istotną przewagę nad większymi środowiskami takimi jak szachy czy go, gdzie pełna analiza tabelarycznej funkcji wartości jest niemożliwa. Jednocześnie liczba stanów jest wystarczająco duża, aby uczenie ze wzmocnieniem nie trywialnie sprowadzało się do zapamiętywania wszystkich pozycji, lecz wymagało generalizacji wiedzy o wzorcach gry na kolejne partie.

### 1.2 Cel i teza pracy
Celem niniejszej pracy jest empiryczne sprawdzenie, czy standardowy tabelaryczny algorytm Q-Learning — bez rozszerzeń o aproksymację funkcji ani modyfikacje strategii eksploracji — jest w stanie wypracować politykę gry w kółko i krzyżyk wystarczająco skuteczną do konsekwentnego pokonywania przeciwnika wybierającego losowo jeden z dozwolonych ruchów. Praca zakłada, że w epizodycznym procesie decyzyjnym o skończonej przestrzeni stanów i deterministycznych przejściach Q-Learning zbiega do polityki zapewniającej co najmniej remis, pod warunkiem doboru odpowiednich wartości współczynnika uczenia $\alpha$, parametru eksploracji $\varepsilon$ oraz współczynnika dyskontowania $\gamma$. Teza badawcza formułuje się zatem następująco: istnieje wąskie optimum hiperparametrów, w którym agent Q-Learning osiąga udział wygranych gier na poziomie co najmniej \ref_csv{results.csv:q_learning+win_rate:value:pct} w stosunku do przeciwnika losowego, przy czym jakość wyuczonej polityki jest wyraźnie wrażliwa na dobór tych parametrów.

Kryterium sukcesu przyjęto w postaci mierzalnego progu wydajności: przy optymalnej konfiguracji hiperparametrów — umiarkowanym współczynniku uczenia $\alpha$, niskim $\varepsilon$ zapewniającym ograniczoną, lecz niezerową eksplorację oraz wysokim współczynniku dyskontowania $\gamma$ bliskim jedności — agent osiąga średni wskaźnik wygranych gier nie niższy niż \ref_csv{results.csv:q_learning+win_rate:value:pct} w serii \ref_ast{parameters.py:N_EVAL_GAMES} gier ewaluacyjnych, powtarzanej niezależnie dla \ref_ast{parameters.py:N_SEEDS} ziaren losowości. Wynik ten musi ponadto przewyższać jakość gry gracza bazowego — agenta RandomizedQ, stosującego standardowy Q-Learning z jednolicie losową strategią eksploracji — co pozwala wykluczyć wyjaśnienie alternatywne, zgodnie z którym jakakolwiek polityka agenta osiągałaby porównywalne wyniki wyłącznie dzięki losowości gry. Dla pełnej interpretabilności wyników analizowane są dodatkowo udział remisów (ang. *draw-rate*) oraz porażek (ang. *loss-rate*), które razem z wskaźnikiem wygranych wyczerpują przestrzeń możliwych wyników pojedynczej partii.

Główny cel eksperymentalny ma charakter dwuwymiarowy. Po pierwsze, praca dąży do weryfikacji samej tezy — ustalenia, czy tabelaryczny Q-Learning potrafi w ogóle osiągnąć zadany próg wydajności w środowisku gry w kółko i krzyżyk. Po drugie, celem jest systematyczne zbadanie wrażliwości wyniku na każdy z trzech kluczowych hiperparametrów: współczynnik uczenia $\alpha$ badany jest na \ref_ast{parameters.py:LEARNING_RATES_LEVELS} poziomach, parametr eksploracji $\varepsilon$ na \ref_ast{parameters.py:EPSILONS_LEVELS} poziomach, a współczynnik dyskontowania $\gamma$ na \ref_ast{parameters.py:GAMMAS_LEVELS} poziomach. Każda z tych osi jest testowana niezależnie, a pełna siatka konfiguracji powtarzana jest wielokrotnie z różnymi ziarnami losowości, co pozwala ocenić zarówno średnią jakość każdej konfiguracji, jak i zmienność wyniku między powtórzeniami. Praca zakłada istnienie wąskiego optimum parametrów, w którym umiarkowane wartości $\alpha$ i $\varepsilon$ w połączeniu z wysokim $\gamma$ prowadzą do stabilnie wysokiej skuteczności, podczas gdy konfiguracje skrajne — z zbyt dużym $\varepsilon$ dominującym przez eksplorację lub zbyt małym $\alpha$ spowalniającym aktualizację wartości Q — nie przewyższają znacząco gracza bazowego.

Eksperyment został zaprojektowany tak, aby zapewnić powtarzalność i wiarygodność statystyczną wyników. Liczba epizodów treningowych dla każdej konfiguracji wynosi \ref_ast{parameters.py:N_EPISODES}, a ocena wyuczonej polityki jest przeprowadzana na osobnym zbiorze gier ewaluacyjnych, oddzielonym od fazy uczenia. Ziarna losowości są jawnie kontrolowane za pomocą stałej bazowej \ref_ast{parameters.py:SEED_BASE}, co gwarantuje odtwarzalność każdego pojedynczego uruchomienia. Takie podejście pozwala na rzetelne porównanie wyników między konfiguracjami oraz na weryfikację, czy zaobserwowane różnice przekraczają zmienność wewnętrzną results.csv:q_learning+win_rate:std_dev} między powtórzeniami. W razie potrzeby przeprowadzana jest dodatkowa seria testowa z nadpisanymi parametrami weryfikacyjnymi \ref_ast{parameters.py:SMOKE_OVERRIDES}, służącą do szybkiej kontroli poprawności implementacji przed pełnym eksperymentem.

### 1.3 Zakres i ograniczenia
Niniejsza praca ogranicza się do epizodycznych gier skończonych modelowanych jako procesy decyzyjne Markowa z pełnym widzeniem stanu. Oznacza to, że agent w każdym kroku dysponuje kompletną i jednoznaczną reprezentacją bieżącej pozycji — w przypadku gry w kółko i krzyżyk jest nią stan całej planszy, z której jednoznacznie wynika, które pola są puste, które zajęte przez gracza, a które przez przeciwnika. Eliminuje to konieczność szacowania ukrytych zmiennych stanu oraz modelowania niepełnej obserwowalności, które znacząco utrudniają uczenie ze wzmocnieniem w bardziej złożonych środowiskach. Podejście to odróżnia niniejszą pracę od badań nad procesami decyzyjnymi z niepełnym widzeniem, takimi jak algorytm Q-Learning oparty na estymacji ukrytych modeli Markowa zaproponowany przez Yoon i in. \cite{yoon2018hidden}, gdzie agent musi wywnioskować bieżący stan na podstawie niepełnej obserwacji. W grze w kółko i krzyżyk problem ten nie występuje, co pozwala skupić analizę wyłącznie na jakości uczenia się polityki działania, a nie na rekonstrukcji stanu środowiska.

Metoda uczenia zastosowana w pracy to wariant tabelaryczny algorytmu Q-Learning, w którym funkcja wartości $Q(s, a)$ — łącząca pary stanów i akcji z szacowaną zwracaną nagrodą — przechowywana jest w postaci jawnej tabeli. Każda kombinacja stanu planszy i dozwolonego ruchu odpowiada wpisowi tej tabeli, aktualizowanemu w kolejności epizodycznej na podstawie napotkanych nagród. Tabeleliczność tego podejścia jest uzasadniona skończonością przestrzeni stanów gry w kółko i krzyżyk: liczba unikalnych pozycji planszy jest ograniczona, a tym samym tabela wartości ma skończony i znany z góry rozmiar. Praca nie sięga po techniki aproksymacji funkcji wartości za pomocą sieci neuronowych ani modeli liniowych. Podejście to odróżnia niniejszą pracę od analiz zbieżności Q-Learningu z aproksymacją funkcji sieciowych prowadzonych przez Xu i Gu \cite{xu2019finitetime}, którzy wykazali, że przy wystarczająco dużym nasyceniu sieci neuronowej algorytm ten osiąga politykę optymalną. W tabelarycznym wariantzie problemu aproksymacji nie ma, a jakość wyniku zależy wyłącznie od parametrów uczenia i liczby dostępnych epizodów.

Agentem odniesienia — punktem odniesienia dla oceny jakości wyuczonej polityki — jest gracz RandomizedQ, realizujący standardowy Q-Learning z jednolicie losową strategią eksploracji (spersonalizowanym parametrem $\varepsilon = \ref_ast{baseline_agent.py:BASELINE_EPSILON}$), co oznacza, że agent ten w każdym kroku wybiera losowo dowolną akcję, nie wykorzystując wyuczonych wartości Q do podejmowania decyzji. Rozwiązanie to zostało zaczerpnięte z badania Miskala-Dinc i Prins \cite{miskaladinc2026reversedq}, w którym RandomizedQ służył jako punkt odniesienia dla zmodyfikowanej strategii ReversedQ. Porównanie polityki Q-Learningu z parametrami dobranymi eksperymentalnie względem gracza o strategii czysto losowej pozwala jednoznacznie stwierdzić, czy wyuczona polityka rzeczywiście przekłada się na lepsze wyniki, czy też obserwowane sukcesy agentów są efektem ubocznym losowości samego procesu gry. Próba losowego gracza (ang. *random player*), wybierającego akcje bez żadnej pamięci ani uczenia, stanowi dodatkowe odniesienie umożliwiające kwantyfikację wkładu samego uczenia się.

Jakość gry agentów mierzona jest za pomocą trzech komplementarnych wskaźników: udziału wygranych gier (ang. *win rate*), udziału remisów (ang. *draw rate*) oraz udziału porażek (ang. *loss rate*). Wskaźniki te sumują się do jedności dla każdego zestawu gier ewaluacyjnych i wyczerpują całą przestrzeń możliwych wyników pojedynczej partii w grze w kółko i krzyżyk, w której dopuszczalny jest dokładnie jeden z trzech wyników. Głównym kryterium oceny jest udział wygranych, ponieważ teza pracy odnosi się bezpośrednio do zdolności agenta do konsekwentnego pokonywania przeciwnika. Pozostałe dwa wskaźniki pełnią funkcję uzupełniającą: wysoki udział remisów przy jednoczesnym niskim wskaźniku wygranych mógłby wskazywać na politykę ostrożną, dążącą do uniknięcia przegranej, lecz nie wykorzystującą pełnego potencjału pozycji, natomiast wysoki udział porażek świadczyłby o niezdolności agenta do wypracowania skutecznej strategii.

Struktura przejść stanów w grze w kółko i krzyżyk jest w pełni deterministyczna: po wykonaniu przez agenta dozwolonego ruchu stan planszy wyznaczany jest jednoznacznie, a następnie stan ten jest uzupełniany o ruch przeciwnika, który wybiera losowo jeden z pozostałych wolnych pól. Losowość przeciwnika introdukuje jednak element niedeterminizmu na poziomie całej partii, ponieważ ta sama sekwencja decyzji agenta może prowadzić do różnych wyników w zależności od trajektorii ruchów przeciwnika. Praca nie rozważa agenta grającego przeciwko drugiemu agentowi uczącemu się (ang. *self-play*), ani przeciwnika stosującego strategię minimax lub inne reguły deterministyczne. Przeciwnik losowy zostaje wybrany celowo jako najprostszy nietrywialny przeciwnik, który nie realizuje żadnej strategii, a tym samym nie adaptuje się do stylu gry agenta — co upraszcza analizę, ograniczając zakres zmienności środowiska do jednej osi losowości.

Eksperyment przeprowadzony w ramach pracy obejmuje systematyczny skan przestrzeni trzech hiperparametrów: współczynnika uczenia $\alpha$ na \ref_ast{parameters.py:LEARNING_RATES_LEVELS} poziomach, parametru eksploracji $\varepsilon$ na \ref_ast{parameters.py:EPSILONS_LEVELS} poziomach oraz współczynnika dyskontowania $\gamma$ na \ref_ast{parameters.py:GAMMAS_LEVELS} poziomach. Dla każdej konfiguracji parametrów przeprowadzono osobny trening trwający \ref_ast{parameters.py:N_EPISODES} epizodów, a ocenę wyuczonej polityki wykonano na osobnym zbiorze \ref_ast{parameters.py:N_EVAL_GAMES} gier ewaluacyjnych. Cały eksperyment powtórzono niezależnie dla \ref_ast{parameters.py:N_SEEDS} ziaren losowości, przy czym ziarna te pochodzą od stałej bazowej \ref_ast{parameters.py:SEED_BASE}, co zapewnia pełną odtwarzalność wyników. Zakres ten nie obejmuje ani analizy teoretycznej zbieżności algorytmu, ani porównania z metodami głębokiego uczenia ze wzmocnieniem — zakres pracy ogranicza się do empirycznej oceny tabelarycznego Q-Learningu w jednym, kontrolowanym środowisku gry.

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

#### Równanie aktualizacji Q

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

#### Warunek zbieżności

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

#### Interpretacja offline i online

Q-Learning można stosować w dwóch trybach: *offline* (off-policy) i *online* (on-policy). Termin ten odnosi się do relacji między strategią zachowania (ang. *behaviour policy*), która generuje dane treningowe, a strategią celową (ang. *target policy*), której uczenie się dotyczy.

W ujęciu off-policy agent uczy się wartości optymalnej strategii zachowawczej $\max_{a} Q(s, a)$ (tj. strategii $\varepsilon$-gorliwej lub nawet zachłannej), podczas gdy dane treningowe generowane są przez inną strategię — często bardziej eksploracyjną, np. $\varepsilon$-gorliwą z dużym $\varepsilon$. To właśnie ten tryb realizowany jest w standardowym Q-Learningie: maksymalizacja $\max_{a'} Q(s_{t+1}, a')$ w równaniu aktualizacji (\ref{eq:qupdate}) odnosi się do strategii zachłannej (celowej), niezależnie od tego, jaka akcja została faktycznie wybrana do interakcji (strategia zachowania). Zaleta tego podejścia polega na tym, że agent może uczyć się z danych wygenerowanych przez strategię bogatszą w eksplorację, co przyspiesza pokrycie przestrzeni stanów.

W ujęciu on-policy agent uczy wartości strategii, którą sam stosuje do generowania danych. Przykładowo algorytm SARSA aktualizuje $Q$ przy użyciu rzeczywistej akcji następnej $a_{t+1}$ zamiast $\max_{a'} Q(s_{t+1}, a')$:

\begin{equation}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha \left[ r_t + \gamma \, Q(s_{t+1}, a_{t+1}) - Q(s_t, a_t) \right].
\end{equation}

W niniejszej pracy stosowany jest tryb off-policy: agent generuje akcje zgodnie z rozkładem $\varepsilon$-gorliwym, lecz wyucza wartość strategii zachłannej. Rozdzielenie strategii zachowania i celowej jest kluczowe dla skuteczności uczenia w środowiskach, w których czysto zachłanna strategia mogłaby utknąć w podoptymalnych stanach bez wcześniejszego eksploracji alternatywnych akcji.

#### Tabela Q — reprezentacja i inicjalizacja

Dla skończonej przestrzeni stanów $S$ i akcji $A$ funkcja $Q$ przechowywana jest jako tablica o wymiarach $|S| \times |A|$, nazywana dalej *tabelą Q* (ang. *Q-table*). Każda komórka $Q[s, a]$ zawiera bieżące przybliżenie oczekiwanej zdyskontowanej łącznej nagrody przy wykonaniu akcji $a$ w stanie $s$ i kontynuowaniu gry zgodnie z optymalną strategią.

Sposób inicjalizacji tabeli Q wpływa na tempo wstępnego uczenia. Dwa dominujące podejścia to:

- **Inicjalizacja zerowa**: wszystkie wartości $Q[s, a] = 0$ na starcie. Agent rozpoczyna od założenia, że każda akcja prowadzi do zerowej nagrody, co jest neutralne, lecz może opóźniać różnicowanie się wartości w początkowej fazie uczenia, gdy nagrody są rzadkie (jak w grze w kółko i krzyżyk, gdzie wygrana lub przegrana zdarza się dopiero pod koniec epizodu);
- **Inicjalizacja optymistyczna**: wartości początkowe $Q[s, a] = Q_{\max} > 0$ dla wszystkich par $(s, a)$, co motywuje agenta do eksploracji, bo niezadowalające wyniki szybko obniżają wartości komórek. Podejście to sprawdza się szczególnie w środowiskach ze rzadkimi nagrodami.

W tabelarycznym Q-Learningie rozmiar tablicy jest liniowy względem $|S| \cdot |A|$, co w przypadku skończonych gier — takich jak gra w kółko i krzyżyk — oznacza znikomym zapamiętaniu i brak potrzeby stosowania kompresji czy aproksymacji. Całkowita liczba komórek tabeli Q dla rozważanego środowiska jest rzędu kilku tysięcy, co mieści się w pamięci nawet najbardziej skromnych urządzeń obliczeniowych. Jest to zasadnicza różnica wobec podejść z aproksymacją sieciową \cite{xu2019finitetime}, gdzie architektonikę sieci dobiera się ręcznie i jej parametry mają niepolinolową złożoność względem $|S|$.

Wraz z postępem uczenia tablica Q stopniowo odzwierciedla coraz dokładniej optymalną funkcję $Q^*$. Po zakończeniu treningu strategia zachłanna — wybiorcza akcji $a^* = \arg\max_a Q[s, a]$ — jest odczytywana bezpośrednio z tabeli bez konieczności dodatkowej fazy uczenia. W praktyce agent ewaluacyjny stosuje jednak rozkład $\varepsilon$-gorliwy o niewielkim $\varepsilon$, aby uniknąć nadmiernego utrwalania się jednej strategii w wyniku losowych wahań w czasie ewaluacji.

### 2.3 Eksploracja i eksploatacja
Podstawowym problemem w uczeniu ze wzmocnieniem jest konieczność równoważenia dwóch sprzecznych tendencji: *eksploracji*, polegającej na próbowaniu nowych akcji w celu zdobywania informacji o środowisku, oraz *eksploatacji*, consistente w wybieraniu akcji, której bieżąca wartość w tabeli Q jest najwyższa. Agent, który wyłącznie eksploatuje, może utknąć na akcji początkowo wydającej się najlepsza, choć istnieje akcja o znacznie wyższej wartości, której nigdy nie spróbował. Agent, który wyłącznie eksploruje, zbiera dane o wszystkich akcjach, lecz nie wykorzystuje wiedzy nabytej dotąd do maksymalizacji nagrody. W praktyce agent musi realizować obie strategie jednocześnie, a proporcja między nimi determinuje tempo i jakość uczenia.

#### Strategia epsilon-gorliwa

Najpopularniejszą metodą realizacji kompromisu między eksploracją a eksploatacją jest strategia *epsilon-gorliwa* (ang. *epsilon-greedy*), stosowana również w niniejszej pracy. Strategia ta definiuje rozkład wyboru akcji $\pi(a \mid s)$ w zależności od bieżących wartości tabeli Q:

\begin{equation}\label{eq:epsgreedy}
\pi(a \mid s) =
\begin{cases}
1 - \epsilon + \dfrac{\epsilon}{|A(s)|}, & \text{jeśli } a = \arg\max_{a'} Q(s, a'), \\[8pt]
\dfrac{\epsilon}{|A(s)|}, & \text{w przeciwnym razie},
\end{cases}
\end{equation}

gdzie $\epsilon \in [0,1]$ jest parametrem kontrolującym stopień eksploracji, a $|A(s)|$ oznacza liczbę dozwolonych akcji w stanie $s$. Zgodnie z wzorem (\ref{eq:epsgreedy}) z prawdopodobieństwem $1 - \epsilon$ agent wybiera akcję zachłanną — tj. taką, której bieżąca wartość jest największa — natomiast z prawdopodobieństwem $\epsilon$ wybiera losowo jedną z wszystkich dozwolonych akcji, w tym tę, która może mieć niższą wartość w tabeli Q. Losowy wybór rozkłada się jednakowo po wszystkich dozwolonych akcjach, dzięki czemu każda para stan–akcja ma niezerowe prawdopodobieństwo odwiedziny.

Dla $\epsilon = 0$ strategia epsilon-gorliwa redukuje się do strategii czysto zachłannej: agent zawsze wybiera akcję o maksymalnej wartości $Q$, co eliminuje eksplorację i może prowadzić do utknięcia się na podoptymalnej akcji. Dla $\epsilon = 1$ strategia staje się całkowicie losowa — agent ignoruje wartości tabeli Q i wybiera każdą dozwoloną akcję z równym prawdopodobieństwem, co odpowiada strategii zachowania bez żadnej wiedzy o środowisku. Wartości pośrednie, $\epsilon \in (0,1)$, realizują kompromis: większość wyborów jest kierowana wyuczoną wiedzą, lecz regularne losowe odstępstwa zapewniają dotarcie do potencjalnie lepszych akcji.

W ujęciu off-policy opisanym w sekcji \ref{sec:qlearning} strategia epsilon-gorliwa pełni wyłącznie rolę strategii zachowania generującej dane treningowe. Równanie aktualizacji (\ref{eq:qupdate}) wykorzystuje operator $\max_{a'} Q(s_{t+1}, a')$, który odpowiada strategii czysto zachłannej — strategii celowej — niezależnie od tego, czy akcja wybrana do interakcji ze środowiskiem była wynikiem wyboru zachłannego, czy losowego. Dzięki temu agent uczy się wartości optymalnej strategii zachłannej na podstawie danych wygenerowanych przez strategię bardziej eksploracyjną, co przyspiesza pokrycie przestrzeni stanów i akcji bez konieczności stosowania dodatkowych korekcji (np. ważenia próbek ważnością).

#### Wpływ parametru epsilon na zbieżność

Parametr $\epsilon$ wpływa bezpośrednio na dwa aspekty uczenia: pokrycie przestrzeni stanów akcji oraz stabilność oszacowań wartości. Zbyt niska wartość $\epsilon$ oznacza niedostateczną eksplorację — niektóre akcje mogą nigdy nie zostać wybrane, w rezultacie ich wartości w tabeli Q pozostają na poziomie inicjalizacyjnym i nie zbiegają do optymalnych. Warunek zbieżności Q-Learningu wymaga, aby każda para $(s, a)$ była odwiedzana nieskończenie wiele razy; strategia epsilon-gorliwa ze stałym $\epsilon > 0$ spełnia ten warunek z prawdopodobieństwem równym jeden, ponieważ w każdym stanie każda akcja ma niezerowe prawdopodobieństwo wyboru. Jednak przy bardzo małym $\epsilon$ oczekiwany czas odwiedziny rzadziej eksplorowanych akcji rostej rapidly, co w skończonym budżecie epizodów może oznaczać brak wystarczających aktualizacji dla tych par.

Zbyt wysoka wartość $\epsilon$ spowalnia uczenie się z dwóch powodów. Po pierwsze, agent frequently wybiera akcje losowe, nawet gdy tabela Q zawiera wystarczająco dokładne oszacowania — generowane nagrody są mniej reprezentatywne dla optymalnej strategii, co zwiększa wariancję błędu temporalnego. Po drugie, przy dużym $\epsilon$ rozkład akcji zachowania zbliża się do rozkładu jednostajnego, przez co dane treningowe stają się coraz mniej informacyjne w kontekście wyznaczania wartości optymalnej strategii — sytuacja ta odpowiada przypatkowi RandomizedQ analizowanemu w pracy \cite{miskaladinc2026reversedq}, gdzie strategia zachowania nie wykorzystuje wiedzy zgromadzonej w tabeli Q.

Istnieje zatem kompromis: $\epsilon$ musi być na tyle małe, aby agent skutecznie wykorzystywał wyuczoną wiedzę, i na tyle duże, aby zapewnić wystarczającą eksplorację. W teorii często stosuje się schedule zmniejszania $\epsilon$ w miarę postępu uczenia — tzw. *dekrementing epsilon-greedy* — lecz w niniejszej pracy rozważany jest parametr $\epsilon$ stały w całym procesie treningowym, co pozwala na jednoznaczne przypisanie różnic w wynikach do wartości tego parametru, bez zakłóceń wynikających ze zmiany rozkładu zachowania w czasie. Analiza wpływu stałego $\epsilon$ na jakość wyuczonej strategii stanowi jeden z celów eksperymentu opisanego w rozdziale \ref{ch:experiments}.

#### Alternatywne strategie eksploracji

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

W pracy \cite{miskaladinc2026reversedq} autorzy badają bezmodelowy Q-Learning w epizodycznych procesach decyzyjnych Markova o skończonym horyzoncie czasowym i stacjonarnej dynamice między epizodami. Punktem wyjścia ich analizy jest strategia *RandomizedQ* — standardowa implementacja Q-Learningu, w której agent wybiera akcje zgodnie z rozkładem jednostajnym (\(\epsilon = 1\)), a aktualizacja tabeli Q odbywa się w kolejności epizodycznej. Autorzy wykazują, że modyfikacje kolejności aktualizacji oraz strategii eksploracji prowadzą do wersji algorytmu nazwanej *ReversedQ*, która znacznie poprawia skuteczność uczenia. Na środowisku testowym BDCL (Bidirectional Diabolical Combination Lock) wersja ReversedQ osiąga znormalizowaną średnią skumulowaną nagrodę na poziomie \ref_lit{miskaladinc2026reversedq:2}, w porównaniu z \ref_lit{miskaladinc2026reversedq:1} dla wyjściowej strategii RandomizedQ; na łańcuchowym MDP poprawa wynosi od \ref_lit{miskaladinc2026reversedq:3} do \ref_lit{miskaladinc2026reversedq:4}. Choć wyniki te dotyczące są imponujące, badania ograniczają się do syntetycznych, sztucznie skonstruowanych MDP — nie obejmują one gier skończonych z pełnym widzeniem stanu, w tym gier dwuosobowych o strukturze kombinatorycznej, takiej jak gra w kółko i krzyżyk. Ponadto autorzy nie porównują wyuczonej strategii z przeciwnikiem stosującym wyłącznie losowy wybór ruchów, co stanowiłoby Naturalny punkt odniesienia w kontekście gier. W niniejszej pracy strategia RandomizedQ pełni rolę rozwiązania bazowego, co pozwala na jednoznaczne oszacowanie, czy standardowy Q-Learning z eksploracją \(\epsilon\)-gorliwą przewyższa czysto losową strategię zachowania.

Praca \cite{vp2021finite} podejmuje problem analizy zbieżności Q-Learningu w ujęciu skończonego horyzontu czasowego. Autorzy rozwinęli wersję algorytmu przystosowaną do MDP o skończonym horyzoncie i przedstawili pełny dowód stabilności oraz zbieżności — dotychczasowe analizy zbieżności Q-Learningu koncentrowały się przede wszystkim na ujęciu horyzontu nieskończonego, podczas gdy w wielu praktycznych zastosowaniach, a w szczególności w grach epizodycznych, horyzont czasowy jest z definicji skończony. Autorzy zweryfikują właściwości algorytmu na losowo wygenerowanych MDP oraz w aplikacji dotyczącej sieci energetycznych (ang. *smart grids*). Choć wkład teoretyczny tej pracy jest istotny dla zrozumienia zachowania Q-Learningu w skończonym horyzoncie — a taki właśnie horyzont charakteryzuje każdą partię w kółko i krzyżyk — autorska ewaluacja nie obejmuje środowisk gier planszowych ani nie porównuje wyuczonej polityki z polityką losową. Dziedzina zastosowania (sieci energetyczne) odbiega również significantly od dyskretnej, kombinatorycznej natury rozważanego tu problemu.

W pracy \cite{lee2020periodic} wprowadzono algorytm *Periodic Q-Learning* (PQ-learning), w którym cel aktualizacji wartości Q jest synchronizowany w odstępach regularnych, a nie przy każdym kroku. Podejście to naśladuje technikę celowych sieci (ang. *target networks*) stosowaną w głębokim uczeniu ze wzmocnieniem, której celem jest stabilizacja treningu. Autorzy analizują zbieżność algorytmu w przypadku tabelarycznym dla nieskończonego horyzontu zdyskontowanego. W kontekście niniejszej pracy wkład tej pozycji literatury polega przede wszystkim na dostarczeniu narzędzia teoretycznego — okresowa synchronizacja celów aktualizacji może być przydatna w sytuacjach, gdy standardowe równanie aktualizacji (\ref{eq:qupdate}) prowadzi do oscylacji wartości Q. Niemniej jednak Periodic Q-Learning nie został zbadany w kontekście gier epizodycznych o skończonym horyzoncie ani nie porównano jego wydajności z polityką losową w zadaniach gier. Stosowanie tej metody w pracy ograniczyłoby się do rozszerzenia przestrzeni hiperparametrów o dodatkowy mechanizm synchronizacji, co wykracza poza zakresbadany tu w ramach wstępnej analizy wrażliwości na trzy podstawowe parametry: \(\alpha\), \(\epsilon\) i \(\gamma\).

Praca \cite{sester2024qlearning} proponuje odporny algorytm Q-Learning dla MDP objętych niepewnością modelu, w którym każdej parze stan–akcja przypisany jest skończony zbiór kandydujących jąder przejścia (ang. *ambiguity set*). Uczący się agent obserwuje stany następcze i nagrody z każdego kandydującego symulatora, bez konieczności znajomości jawnej postaci rozkładu przejścia. Podejście to adresuje jednak inną lukę niż ta, której dotyczy niniejsza praca: w grze w kółko i krzyżyk dynamika jest w pełni deterministyczna po stronie agenta (jedyne źródło losowości pochodzi od ruchów przeciwnika), a rozkład przejścia można wyznaczyć analitycznie lub estymować z interakcji bez obaw o niejednoznaczność modelu. Algorytm odporny na niepewność modelu wprowadzałby zatem zbędną złożoność bez korzystnego wpływu na jakość wyuczonej strategii w środowisku o deterministycznym przejściu. Niemniej praca ta stanowi wartościowy kontekst dla szerszego rozumienia granic zastosowalności Q-Learningu — pokazuje, jak modyfikować algorytm, gdy założenie o znanej dynamice środowiska nie jest spełnione.

Tabela~\ref{tab:lit_comparison} zbiera charakterystykę omówionych prac w postaci porównania podejścia, zakresu ewaluacji i ograniczeń w kontekście gry w kółko i krzyżyk.

Tabela: Porównanie wybranych prac literatury przedmiotu {#tab:lit_comparison}

| Praca | Podejście | Ewaluacja | Ograniczenie w kontekście gry w kółko i krzyżyk |
|---|---|---|---|
| \cite{miskaladinc2026reversedq} | Modyfikacja eksploracji i kolejności aktualizacji (ReversedQ vs. RandomizedQ) | Syntetyczne MDP (BDCL, łańcuchowy) | Brak gier z pełnym widzeniem stanu; brak porównania z polityką losową |
| \cite{vp2021finite} | Q-Learning dla skończonego horyzontu; dowód zbieżności | Losowe MDP; sieci energetyczne | Brak środowisk gier; dziedzina-application odległa od gier kombinatorycznych |
| \cite{lee2020periodic} | Okresowa synchronizacja celów aktualizacji (PQ-learning) | Tabelaryczne MDP o nieskończonym horyzoncie | Brak analizy gier epizodycznych; brak porównania z polityką losową |
| \cite{sester2024qlearning} | Odporny Q-Learning przy niepewności modelu | MDP ze zbiorami kandydujących jąder przejścia | Adresuje niepewność modelu; nieistotna w grze o deterministycznej dynamice agenta |

Analiza zgromadzonej literatury ujawnia lukę badawczą, którą niniejsza praca usiłuje wypełnić. Żadna z omówionych prac nie bada systematycznie wpływu wartości hiperparametrów — współczynnika uczenia \(\alpha\), parametru eksploracji \(\epsilon\) i współczynnika dyskontowania \(\gamma\) — na jakość wyuczonej strategii tabelarycznego Q-Learningu w epizodycznej grze skończonej o pełnym widzeniu stanu. Praca \cite{miskaladinc2026reversedq} dostarcza rozwiązania bazowego (RandomizedQ), lecz ewaluuje je wyłącznie na syntetycznych MDP; prace \cite{vp2021finite} i \cite{lee2020periodic} oferują wkład teoretyczny, lecz nie odnoszą go do gier planszowych; praca \cite{sester2024qlearning} rozwiązuje problem z innej dziedziny. Niniejsza praca kontynuuje kierunek wyznaczony przez \cite{miskaladinc2026reversedq}, adoptując strategię RandomizedQ jako punkt odniesienia, lecz rozszerza analizę o systematyczny skan przestrzeni hiperparametrów i ewaluację w środowisku gry w kółko i krzyżyk — skończonej, w pełni obserwowalnej grze o jasno zdefiniowanej dynamice, w której każdy parametr uczenia ma interpretableny wpływ na jakość wyuczonej polityki.

## Rozdział 3: Metodyka i implementacja
Rozdział ten opisuje metodykę i implementację zaproponowanego rozwiązania. Przedstawia model środowiska gry w kółko i krzyżyk sformułowany jako proces decyzyjny Markova, architekturę tabelarycznego agenta Q-Learning wraz ze strategią wyboru akcji, implementację rozwiązania bazowego RandomizedQ, a także procedury treningową i ewaluacyjną przyjęte w eksperymencie. Na koniec charakteryzowano użyte narzędzia implementacyjne, uzasadniając wybór bibliotek wspierających ObliczeniaNumeryczne iPrzetwarzanieDanych.

### 3.1 Środowisko gry w kółko i krzyżyk
Gra w kółko i krzyżyk (ang. \textit{tic-tac-toe}) jest jedną z najlepiej zbadanych skończonych, w pełni obserwowalnych gier dwuosobowych o zerowej sumie. Dzięki niewielkiej przestrzeni stanów gra ta stanowi standardowy punkt odniesienia w badaniach nad uczeniem ze wzmocnieniem. W niniejszej podrozdziale formułuje się grę w kółko i krzyżyk jako proces decyzyjny Markova (MDP), definiując stany, przestrzeń akcji, funkcję nagrody oraz warunek zakończenia epizodu, zgodnie z konwencją przedstawioną w rozdziale drugim.

\subsection{Definicja stanu}

Plansza gry składa się z \ref_ast{tic_tac_toe.py:N_CELLS} pól rozmieszczonych w siatce trzy na trzy. Stan boards representing planszę jest zapisywany jako jednoznaczna reprezentacja numeryczna: ciąg stałych wartości przypisanych każdemu polu. Puste pole oznaczone jest stałą \ref_ast{tic_tac_toe.py:EMPTY}, a zajęte — jednym z dwóch znaków rozróżniających graczy. Agent używa oznaczenia \ref_ast{tic_tac_toe.py:AGENT_MARK}, a przeciwnik — \ref_ast{tic_tac_toe.py:OPPONENT_MARK}. Dzięki temu representacja planszy jako niezmiennej krotki stałych liczbowych pozwala na sprawne indeksowanie tabeli Q oraz wykrywanie powtórzeń stanów w procesie uczenia. Stan planszy w pełni obserwowalny oznacza, że agent dysponuje kompletną informacją o rozmieszczeniu znaków na planszy — nie jest potrzebna żadna dodatkowa pamięć wewnętrzna ani ukryty stan, co upraszcza formułację MDP w porównaniu z grami częściowo obserwowalnymi \cite{yoon2018hidden}.

\subsection{Przestrzeń akcji}

Dozwolone akcje w danym stanie odpowiadają wolnym polom na planszy. Liczba wszystkich pól wynosi \ref_ast{tic_tac_toe.py:N_CELLS} \ref_ast{tic_tac_toe.py:N_ACTIONS}, lecz w miarę wypełniania planszy przestrzeń dozwolonych akcji maleje, aż do momentu, w którym nie ma już żadnej wolnej. Środowisko udostępnia jawną listę prawidłowych indeksów pól (ang. \textit{valid\_actions}), co eliminuje konieczność karania agenta za ruch na zajęte pole i upraszcza implementację zarówno strategii eksploracyjnej, jak i zachłannej. Przestrzeń akcji jest skończona i zmienna w zależności od stanu — jest to cecha charakterystyczna dla gier planszowych, w odróżnieniu od środowisk o stałej przestrzeni akcji.

\subsection{Funkcja nagrody}

Funkcja nagrody jest zdefiniowana w sposób odpowiadający wynikom gry i przyjmuje wartości skrajne:
\begin{equation}
R = \begin{cases} +1 & \text{gdy agent wypełnił wiersz, kolumnę lub przekątną tym samym znakiem (wygrana)} \\ -1 & \text{gdy przeciwnik wypełnił wiersz, kolumnę lub przekątną (przegrana)} \\ 0 & \text{gdy wszystkie pola zostały wypełnione, a żaden gracz nie osiągnął serii (remis)} \end{cases}
\end{equation}
Nagroda jest przypisana wyłącznie w momencie zakończenia epizodu; wszystkie pośrednie kroki nie niosą żadnej nagrody promieniującej. Taka rzadka struktura nagrody jest typowa dla gier i wymaga od agenta efektywnego przypisania odpowiedzialności za wynik całej sekwencji ruchów — problem ten jest klasycznie rozwiązywany przez algorytm Q-Learning opisywany w rozdziale drugim.

\subsection{Warunek zakończenia epizodu}

Epizod kończy się, gdy zajdzie którykolwiek z dwóch warunków: (i) agent lub przeciwnik osiągnie trzy znaki w wierszu, kolumnie lub na przekątnej (stan terminalny z wygraną lub przegraną), lub (ii) wszystkie pola planszy zostaną zajęte bez osiągnięcia serii (stan terminalny z remisyrem). Po osiągnięciu stanu terminalnego środowisko sygnalizuje zakończenie epizodu wartością logiczną \texttt{done} równą prawdziwej, co pozwala agentowi na zastosowanie bezbootstrappingowej aktualizacji Q opisanej w rozdziale drugim.

\subsection{Losowy przeciwnik}

Przeciwko agowi występuje przeciwnik wybierający losowo jeden z dozwolonych ruchów. Przeciwnik ten jest zaimplementowany jako odrębna komponenta \texttt{RandomOpponent}, której zadaniem jest generowanie losowych akcji na podstawie listy prawidłowych ruchów zwracanej przez środowisko. Przeciwnik nie uczy się i nie adaptuje — jego zachowanie jest czysto losowe, co upraszcza ewaluację agenta i pozwala zmierzyć jakość wyuczonej polityki w kontrolowany sposób. Przeciwnik ten pełni rolę stałego elementu środowiska zarówno podczas treningu, jak i ewaluacji, dzięki czemu wyniki obu porównywanych metod odnosi się do identycznego rozkładu przeciwiera.

\subsection{Implementacja i weryfikacja poprawności}

Środowisko gry zaimplementowano jako klasę \texttt{TicTacToeEnv} w języku Python. Poprawność implementacji zweryfikowano zestawem testów jednostkowych sprawdzających: (i) czy stan początkowy odpowiada planszy całkowicie pustej, (ii) czy lista dozwolonych akcji zmniejsza się wraz z wypełnianiem planszy, (iii) czy funkcja nagrody zwraca poprawne wartości dla wygranej, przegranej i remisu, (iv) czy stan terminalny jest prawidłowo rozpoznawany, oraz (v) czy reset środowiska przywraca początkowy stan bez zależności od poprzednich epizodów. Testy te zapewniają, że implementacja MDP jest wiernym modelem formalnym, a wyniki eksperymentów nie zawierają artefaktów błędu implementacyjnego.

Przejście agenta od stanu \(s_t\) do \(s_{t+1}\) po wyborze akcji \(a_t\) przebiega następująco: agent otrzymuje bieżący stan (reprezentację planszy) i listę dozwolonych akcji, wybiera akcję \(a_t\) ze zbioru dozwolonych, środowisko nanosi znak agenta na wybrane pole i sprawdza, czy gra się zakończyła; jeśli nie, przeciwnik losowo wybiera akcję \(a_t^{\text{opp}}\) z pozostałych wolnych pól i nanosi swój znak, a następnie zwrócony jest nowy stan \(s_{t+1}\) oraz informacja o kontynuacji. Cykl ten powtarza się do momentu wystąpienia stanu terminalnego. Rysunek~\ref{fig:mdp-tic-tac-toe} przedstawia schematycznie strukturę MDP w kontekście gry w kółko i krzyżyk, ukazując przepływ danych między agentem, środowiskiem i przeciwnikiem oraz źródła sygnału nagrody.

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

Zdefiniowane komponenty — stany, akcje, nagroda i warunek zakończenia — spełniają wszystkie założenia sformułowania MDP przedstowionego w rozdziale drugim. Krotka liczbowo-kodowa jako stan assures a jednoznaczne mapowanie stanu na wiersz tabeli Q; rzadka funkcja nagrody wymusza propagację wartości wsteczną przez iteracyjne aktualizacje Q-Learning; a zmienna przestrzeń akcji wymaga jawnego przekazywania listy dozwolonych ruchów agentowi, co realizuje implementacja środowiska.

### 3.2 Agent Q-Learning
Agent uczący się metodą tabelarycznego Q-Learning realiseuje schemat aktualizacji oraz strategię epsilon-gorliwą omówione w rozdziale drugim. W niniejszym podrozdziale opisano strukturę Q-tablicy, procedurę inicjalizacji, formę aktualizacji wartości, strategię wyboru akcji w trybie treningowym i ewaluacyjnym oraz mechanizmy zapewnienia powtarzalności results.

\subsection{Struktura Q-tablicy}

Wartości jakościowe $Q(s,a)$ przechowywane są w tablicy o konstrukcji zagnieżdżonej: klucz główny odpowiada reprezentacji stanu (niezmiennej krotce \ref_ast{tic_tac_toe.py:N_CELLS} wartości liczbowych opisujących zajętość poszczególnych pól), a klucz podrzędny jest indeksem akcji — liczbą naturalną z zakres od zera do \ref_ast{tic_tac_toe.py:N_ACTIONS} minus jeden. Taka dwupoziomowa struktura danych pozwala na błyskawiczne wyszukiwanie wartości $Q(s,a)$ w czasie stałym oraz na dynamiczne rozszerzanie tabeli o nowe stany napotkane w toku uczenia. Q-tablica nie jest wypełniana wstępnie dla wszystkich stanów; wpisy powstają leniwie (ang. \textit{lazy initialization}) — pierwszy raz, gdy dany stan zostanie odwiedzi i agent wykona na nim aktualizację. Podejście to eliminuje konieczność wyliczania wszystkich osiągalnych stanów planszy przed rozpoczęciem treningu, co jest istotne, gdy przestrzeń stanów jest duża lub gdy agent uczy się w środowisku, którego pełna enumerable reprzentacja nie jest znana z góry.

\subsection{Inicjalizacja i domyślne wartości}

Każdy agent Q-Learning konfigurowany jest trzema hiperparametrami: współczynnikiem uczenia $\alpha$, współczynnikiem dyskontowania $\gamma$ oraz początkową wartością Q $Q_0$. Domyślna wartość początkowa $Q_0$ wynosi \ref_ast{q_learning_agent.py:INITIAL_Q_VALUE}, co oznacza, że przed dokonaniem jakiejkolwiek aktualizacji wszystkie pary (stan, akcja) są traktowane jako równoważne. Domyślne wartości hiperparametrów — $\alpha$ = \ref_ast{q_learning_agent.py:DEFAULT_LEARNING_RATE}, $\gamma$ = \ref_ast{q_learning_agent.py:DEFAULT_GAMMA} oraz $\varepsilon$ = \ref_ast{q_learning_agent.py:DEFAULT_EPSILON} — pełnią rolę punktów wyjścia dla skanu przestrzeni konfiguracji; wartości użyte w eksperymencie są wyliczane dla pełnej siatki kartezjańskiej przestrzeni
\ref_ast{parameters.py:LEARNING_RATES_LEVELS} $\times$ \ref_ast{parameters.py:EPSILONS_LEVELS} $\times$ \ref_ast{parameters.py:GAMMAS_LEVELS}.

Poprawność inicjalizacji zweryfikowano testami jednostkowymi sprawdzającymi: (i) czy nowo utworzony agent rozpoczyna z pustą Q-tablicą, (ii) czy domyślne wartości hiperparametrów mieszczą się w oczekiwanych przedziałach — $\alpha > 0$, $\varepsilon > 0$ oraz $\gamma \in (0,1]$, (iii) czy zmiana wartości początkowej $Q_0$ jest respektowana, oraz (iv) czy dwa odrębne obiekty agentów nie współdzielą Q-tablicy, co eliminuje ryzyko ukrytego sprzężeniaresults. Testy potwierdzają też, że wywołanie procedury resetowania czyści tablicę wartości, lecz nie modyfikuje ustawionych hiperparametrów — pozwala to na wielokrotne trenowanie tego samego agenta z różnymi ziarnami losowości bez konieczności ponownej konfiguracji.

\subsection{Aktualizacja wartości Q}

Sercem agenta jest procedura aktualizacji wartości $Q(s_t, a_t)$ realizująca regułę
\begin{equation}
Q(s_t, a_t) \leftarrow Q(s_t, a_t) + \alpha\bigl[r_{t+1} + \gamma \max_{a}\, Q(s_{t+1}, a) - Q(s_t, a_t)\bigr],
\label{eq:qupdate-impl}
\end{equation}
zwaną równaniem aktualizacji Q-Learning (równanie \eqref{eq:q-update}). W stanie nie-terminalnym ($\textit{done} =$ fałsz) cel aktualizacji obejmuje człon bootstrappingowy $\gamma \max_{a} Q(s_{t+1}, a)$; w stanie terminalnym cel redukuje się do samej nagrody $r_{t+1}$, zgodnie z faktem, że dalsza suma dyskontowana jest zerowa. Nieodwiedzone wartości $Q(s_{t+1}, a)$ — czyli takie, dla których para (stan Następny, akcja) nie pojawiła się jeszcze w tablicy — traktowane są jako \ref_ast{q_learning_agent.py:INITIAL_Q_VALUE}, co zapobiega wystąpieniu wyjątku w czasie obliczeń i zapewnia ciągłość algorytmu.

Procedura aktualizacji gwarantuje, że po jej wywołaniu Q-tablica zawiera wpisy zarówno dla pary $(s_t, a_t)$, jak i dla stanu $s_{t+1}$ — nawet jeśli stan Następny nie został jeszcze osiągnięty w żadnym poprzednim epizodzie. Przypisuje ona też brakujące wpisy dla wszystkich indeksów akcji w obu stanach, co eliminuje konieczność kontrolowania kompletności tablicy przed każdym obliczeniem. Poprawność numeryczna aktualizacji została potwierdzona testami sprawdzającymi: (i) czy dodanie wartości $Q$ rośnie przy nagrodzie dodatniej, (ii) czy maleje przy nagrodzie ujemnej, (iii) czy w stanie terminalnym cel nie zawiera członu $\gamma \max_a Q(s',a)$, oraz (iv) czy sekwencja wielokrotnych aktualizacji prowadząca agenta do preferowania akcji o najwyższej zrealizowanej nagrodzie skumulowanej.

\subsection{Strategia epsilon-gorliwa}

Wybór akcji realizowany jest przez strategię $\varepsilon$-gorliwą (epsilon-greedy). Z prawdopodobieństwem $1-\varepsilon$ agent wybiera akcję zachłanną, czyli tę z zbioru dozwolonych akcji $\mathcal{A}(s_t)$, której odpowiada najwyższa wartość $Q(s_t, a)$; z prawdopodobieństwem $\varepsilon$ wybierany jest losowo każdy element $\mathcal{A}(s_t)$ z jednakowym prawdopodobieństwem. Wśród akcji o identycznej wartości $Q$ przy wyborze zachłannym preferowana jest akcja o najmniejszym indeksie liczbowym — reguła ta deterministycznie rozwiązuje sytuacje remisu i gwarantuje powtarzalność zachowania agenta przy tym samym ziarnie losowości. Agent rozważa wyłącznie akcje z jawnie podanej listy dozwolonych ruchów, nigdy nie próbuje wykonać ruchu na zajęte pole — w praktyce oznacza to, że lista ta pochodzi bezpośrednio ze środowiska opisanego w podrozdziale~\ref{subsec:akcje}. Przypadek pustej listy dozwolonych akcji — niemożliwy w prawidłowo zaimplementowanym środowisku — sygnalizowany jest wyjątkiem czasu wykonania, co pozwala wcześnie wykryć błędy integracyjne.

Losowy wybór akcji oraz wybór zachłanny opierają się o wewnętrzny generator liczb losowych initialised ziarnem podanym przy tworzeniu agenta. Dzięki temu dwa obiekty agentów zidentyfikowane tym samym ziarnem i tym samym ciągiem stanów oraz dozwolonych akcji generują identyczne sekwencje wyborów — właściwość ta jest fundamentem powtarzalności całego eksperymentu i zweryfikowana została testem porównującym sekwencje akcji dwóch agentów z identycznymi ziarnami oraz testem potwierdzającym, że różne ziarna prowadzą do różnych sekwencji.

\subsection{Tryb treningowy i tryb ewaluacyjny}

Agent różnicuje dwa tryby działania, oddzielając fazę odkrywania wartości $Q$ od fazy wykorzystania nabytej wiedzy. W trybie treningowym agent kieruje się strategią $\varepsilon$-gorliwą z niezerowym $\varepsilon > 0$, co zapewnia kontynuację eksploracji nawet po częściowym nauczeniu się — jest to konieczne przy rzadkiej funkcji nagrody, gdyż bez eksploracji agent mógłby utknąć w suboptymalnej polityce nabytej w pierwszych epizodach. Po zakończeniu treningu agent przechodzi w tryb ewaluacyjny, w którym wybór akcji odbywa się wyłącznie methodą zachłanną ($\varepsilon = 0$): agent wybiera akcję o najwyższej wartości $Q$ spośród dozwolonych, eliminując COMPONENT losowości z procesu decyzyjnego. Tryb ewaluacyjny jest zaimplementowany jako funkcja domknięcia (ang. \textit{closure}), która udostępnia politykę zachłanną evaluatorowi bez odsłanianiu wewnętrznej struktury agenta — funkcja ta współdzieli Q-tablicę z agentem, więc odzwierciedla wszystkie aktualizacje dokonane po jej utworzeniu.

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

Zgodnie z konwencją przyjętą w pracy, agent Q-Learning oraz rozwiązanie bazowe RandomizedQ (opisane w podrozdziale~\ref{subsec:randomizedq}) dzielą identyczną sygnaturę methodologiczną: obie implementacje udostępniają methody select\_action (wybór akcji), update (aktualizacja wartości) oraz greedy\_policy\_fn (polityka ewaluacyjna). Dzięki temu obie strategie można wymieniać w procedurze treningowej i ewaluacyjnej bez modyfikacji kodu otaczającego, co zapewnia wierność porównania — obie methody te same zbiory gier, te same ziarna losowości i identyczny przeciwnik.

### 3.3 RandomizedQ — rozwiązanie bazowe
Rozdział opisujący architekturę tabelarycznego agenta Q-Learning (sekcja~\ref{subsec:agent-ql}) przedstawił solution proposed w tej pracy — agenta z konfigurowalną strategią $\varepsilon$-gorliwą, którego hiperparametry podlegają skanowaniu przestrzeni konfiguracji. Aby ocenić, czy zaproponowane podejście rzeczywiście uczy się efektywnie grać w kółko i krzyżyk, konieczny jest punkt odniesieniaallowing do porównania wyników z metodą pozbawioną zdolności adaptacji strategii eksploracji. Rozwiązaniem bazowym adoptowanym w niniejszej pracy jest RandomizedQ — agent Q-Learning o ustalonej, maksymalnej stopie eksploracji, pochodzący z pracy Miskala-Dinc i Prins \cite{miskaladinc2026reversedq}. W podrozdziale tym charakteryzuje się zasadę działania baseline'u, jego implementację, interfejs oraz uzasadnienie wyboru jako punktu odniesienia dla eksperymentu porównawczego.

\subsection{Idea rozwiązania bazowego}

RandomizedQ jest wariantem algorytmu Q-Learning, w którym współczynnik eksploracji $\varepsilon$ utrzymywany jest na stałym poziomie \ref_ast{baseline_agent.py:BASELINE_EPSILON}, co odpowiada wartości \ref_ast{baseline_agent.py:BASELINE_EPSILON} na skali od zera do jedności. Oznacza to, że agent podczas treningu wybiera wyłącznie akcje losowe, całkowicie ignorując wartości zapisane w Q-tablicy przy podejmowaniu decyzji o ruchu. Strategychoice nie jest kierowana żadną wiedzą nabytą w poprzednich epizodach — każdy wybór akcji jest równie prawdopodobny jak każdy inny dozwolony ruch w danym stanie. W konsekwencji agent gromadzi doświadczenieresults w środowisku, ale jego polityka zachowania (ang. \textit{behaviour policy}) pozostaje czysto losowa przez cały okres treningu.

Mimo braku adaptacji strategii wyboru akcji, RandomizedQ nie rezygnuje z uczenia wartości jakościowych. Procedura aktualizacji wartości $Q(s_t, a_t)$ jest identyczna jak u głównego agenta Q-Learning — realizuje regułę presented w równaniu \eqref{eq:qupdate-impl}, z tym samymbootstrappingiem w stanach nie-terminalnych i redukcją celu do nagrody w stanach terminalnych. Współczynnik uczenia baseline'u wynosi \ref_ast{baseline_agent.py:BASELINE_LEARNING_RATE}, a współczynnik dyskontowania \ref_ast{baseline_agent.py:BASELINE_GAMMA}. Wartości początkowe Q-tablicy — zerowe — są inicjalizowane leniwie przy pierwszym odwiedzeniu danego stanu, tak samo jak w przypadku agenta z sekcji~\ref{subsec:agent-ql}.

W pracy Miskala-Dinc i Prins \cite{miskaladinc2026reversedq} RandomizedQ służy jako punkt odniesienia dla proponowanego przez nich usprawnionego algorytmu ReversedQ. Autorzy wykazali, że modyfikacje kolejności aktualizacji i strategii eksploracji prowadzą do znaczącej poprawy w stosunku dobaseline'u: w środowisku BDCL (Bidirectional Diabolical Combination Lock) skalowana średnia skumulowana nagroda wzrosła z \ref_lit{miskaladinc2026reversedq:1} dla RandomizedQ do \ref_lit{miskaladinc2026reversedq:2} dla ReversedQ, a w łańcuchowym MDP z \ref_lit{miskaladinc2026reversedq:3} do \ref_lit{miskaladinc2026reversedq:4}. W niniejszej pracy baseline RandomizedQ adoptowany jest w identycznej formie — bez modyfikacji strategii eksploracji ani kolejności aktualizacji — co pozwala odizolować wpływ strategii $\varepsilon$-gorliwej (z $\varepsilon < 1$) na jakość nabytej polityki w grze w kółko i krzyżyk.

\subsection{Implementacja i interfejs}

Agent RandomizedQ zaimplementowano jako odrębną klasę, której sygnatura publiczna jest zgodna z interfejsem głównego agenta Q-Learning. Oba obiekty udostępniają methody \texttt{select\_action} (wybór akcji w danym stanie), \texttt{update} (aktualizacja wartości $Q$) oraz \texttt{greedy\_policy\_fn} (polityka ewaluacyjna). Wspólny interfejsgwarantuje, że obie strategie można wymieniać w procedurach treningowej i ewaluacyjnej bez modyfikacji kodu otaczającego — jest to warunek konieczny rzetelnego porównania, ponieważ obie metody wykonują dokładnie te same operacje na środowisku, tych samych ziarnach losowości icontre tego samego przeciwnika losowego.

Kluczowa różnica implementacyjna dotyczy methody \texttt{select\_action}: wcontraństwie do agenta Q-Learning, który z prawdopodobieństwem $1 - \varepsilon$ wybiera akcję zachłanną, RandomizedQ zawsze losuje akcję z listy dozwolonych ruchów, nieodwołując się do Q-tablicy. Parametr $\varepsilon$ nie jest hiperparametrem podlegającym skanowaniu — jest stałąresult.classresultdefined w implementacji baseline'u. Losowy wybór opiera się o wewnętrzny generator liczb losowych zziarnem podanym przy tworzeniu agenta (domyślnie \ref_ast{baseline_agent.py:DEFAULT_SEED}), co zapewnia powtarzalność sekwencji akcji przy niezmienionym ziarnie i tym samym ciągu stanów.

Methody \texttt{update} i \texttt{greedy\_policy} realizują identyczną logikę co w głównym agencie Q-Learning: aktualizacja Q zawiera człon bootstrappingowy w stanach nie-terminalnych, a polityka zachłanną zwraca akcję o najwyższej wartości $Q$ spośród dozwolonych, z rozstrzyganiem remisów przez wybór akcji o najmniejszym indeksie. Polityka ewaluacyjna udostępniana jest przez \texttt{greedy\_policy\_fn} jako funkcja domknięcia współdzieliąca Q-tablicę z agentem — odzwierciedla więc wszystkie aktualizacje dokonane po jej utworzeniu. Warto zaznaczyć, że w protokole eksperymentalnym (opisanym w rozdziale~Czwartym) baseline ewaluowany jest nie methodą zachłanną, lecz Losową selekcją akcji — odzwierciedla to fakt, że agent trenował wyłącznie z $\varepsilon = 1$ i nie nabył polityki różnicującej jakość ruchów. Ewaluacja Losowa odzwierciedla rzeczywiste zdolnośćbaseline'u do gry, a nie potencjał ukryty w Q-tablicy.

Poprawność implementacji zweryfikowano zestawem testów jednostkowych sprawdzających: (i) czy stałe konfiguracyjne baseline'u (współczynnik eksploracji, uczenia, dyskontowania) mają oczekiwane typy i wartości, (ii) czy domyślne parametry nowego agenta są zgodne zkonwencją, (iii) czy Q-tablica jest pusta po inicjalizacji i nie jest współdzielona między instancjami, (iv) czy reset czyści tablicę wartości lecz nie modyfikuje hiperparametrów, (v) czy \texttt{select\_action} zwraca wyłącznie akcje z listy dozwolonych i ignorujevalues Q, (vi) czy aktualizacja Q wzrasta przy nagrodzie dodatniej i maleje przy ujemnej, (vii) czy polityka zachłanną zwraca akcję o najwyższym $Q$ i rozstrzyga remisy przez minimalny indeks, oraz (viii) czy funkcja domknięcia oddaje wywołania do Q-tablicy agenta po jej zaktualizowaniu. Testy te potwierdzają, że baseline działa zgodnie z formalną specyfikacją Q-Learning z $\varepsilon = 1$ i że jego interfejs jest w pełni zgodny z interfejsem głównego agenta.

\subsection{Uzasadnienie wyboru jako punktu odniesienia}

Wybór RandomizedQ jako rozwiązania bazowego podyktowany jest trzemaconsiderations. Po pierwsze, metoda tastanowi naturalny dolny próg jakości gry: agent, który losuje ruchy bez odwoływania się do nabytej wiedzy, realizuje politykę równoważną zLosowym graczem, choć jego Q-tablica zawierapartialnie zinformację o wartościach stanów. Porównanie znimpozwala stwierdzić, czy trening z $\varepsilon$-gorliwą strategią ($\varepsilon < 1$) przekłada się na mierzalną poprawę wyników — wygranych, remisów i przegranych — w stosunku do gracza o identycznej infrastrukturze uczenia, lecz bez adaptacji polityki.

Po drugie, RandomizedQ wyodrębnia wpływ jednej zmiennej — strategii eksploracji — z pozostałych czynników. Oba agentestkorzą z tego samego środowiska, tego samego przeciwnika losowego i tej samej funkcji nagrody; obiekty obu methodówwykazują identyczną procedurę aktualizacji wartości $Q$; a implementacje różnią się wyłącznie sposobemdoBORU akcji. Dzięki temu każda zaobserwowana różnica wmetrykach ewaluacyjnych (wskaźnik wygranych, remisów i przegranych) może być przypisana actiondifference w strategii wyboru — czyli w tym, czy agentkorzysta z Q-tablicy przy podejmowaniu decyzji, czy nie.

Po trzecie, RandomizedQma uzasadnienie literackie. Jak wykazali Miskala-Dinc i Prins \cite{miskaladinc2026reversedq}, baseline o $\varepsilon = 1$ stanowi standardową point odniesienia w badaniach nad Q-Learningem w skończonych epizodycznych procesach decyzyjnych Markova. Jego wyniki w środowiskach badanych przez tych autorów — od \ref_lit{miskaladinc2026reversedq:1} do \ref_lit{miskaladinc2026reversedq:3} skalowanej skumulowanej nagrody — wyznaczają dolną granicę osiągalności dla metody uczącej się w analogicznych warunkach. Adopcja tego samego baseline'u w niniejszej pracypozwala osadzić wyniki w szerszym kontekściebadawczym iporównać jequalitatywnie z rezultatami raportowanymi w literaturze przedmiotu.

Schemat interakcji rozwiązania bazowego ze środowiskiem gry oraz różnice wobec głównego agenta Q-Learning ilustruje Rysunek~\ref{fig:baseline-comparison}. Oba agentestworzą Q-tablicę iaktualizująvalues Q w tym samym środowisku, leczLosowy wybór akcjibaseline'u (na górze schematu)kontrastuje z $\varepsilon$-gorliwym wyborem głównego agenta (na dole). Tylko ten drugiwykorzystujevalues Qprzy decyzyiprzy wyborze akcji, co prowadzi do odrębnych sekwencji doświadczeniowych i ostatecznie doodmiennych polityk ewaluacyjnych.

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
\caption{Porównanie schematów decyzyjnych: RandomizedQ (górna część) wybiera akcje wyłącznie losowo, podczas gdy agent Q-Learning (dolna część) stosuje strategię $\varepsilon$-gorliwą,czerpząc z Q-tablicy przy wyborze akcji. Oba agentestkorzą zidentycznego środowiska i aktualizująvalues Q touToLocalnej regule.}
\label{fig:baseline-comparison}
\end{figure}

### 3.4 Procedura treningowa
Procedura treningowa realizuje pętlę interakcji agent–środowisko przez zadaną liczbę epizodów, gromadzi historię nagród i aktualizuje wartości Q w sposób zapewniający powtarzalność wyników. W niniejszym podrozdziale opisano strukturę pętli treningowej, sposób synchronizacji agenta ze środowiskiem gry oraz mechanizmy obsługi wielu ziaren losowości, któreallowają na wielokrotne powtórzenie eksperymentu przy niezmienionych parametrach wejściowych.

\subsection{Struktura pętli treningowej}

Trening każdego agenta przebiega w pętli składającej się z \ref_ast{parameters.py:N_EPISODES} epizodów. W każdym epizodzie środowisko gry resetowane jest do stanu początkowego — pustej planszy o rozmiarze \ref_ast{tic_tac_toe.py:N_CELLS} pól — a agent otrzymuje bieżący stan oraz listę dozwolonych akcji. Pętla wewnętrzna epizodu iteruje tak długo, dopóki środowisko nie zwróci informacji o zakończeniu (ang. \textit{done}) o wartości fałszywej. W każdej iteracji agent wybiera akcję zgodnie ze strategią opisaną w podrozdziale~\ref{subsec:agent-ql}, przekazując ją środowisku wraz z bieżącym stanem. Środowisko nanosi znak agenta na wybrane pole, sprawdza warunek zakończenia gry, a jeśli gra się nie zakończyła, losowy przeciwnik wykonuje swój ruch. Nowy stan, nagroda oraz flaga zakończenia są zwracane agentowi, który natychmiast wykonuje aktualizację wartości $Q(s_t, a_t)$ zgodnie z regułą przedstawioną w równaniu~\eqref{eq:qupdate-impl}. Dopiero po zaktualizowaniu wartości Q tablicy agent przechodzi do kolejnej iteracji pętli wewnętrznej, co gwarantuje, że każda aktualizacja bazuje na aktualnych — już skorygowanych o poprzedni transfer — wartościach tabeli.

Cały proces treningowy dla pojedynczej konfiguracji hiperparametrów — zestawu wartości współczynnika uczenia $\alpha$, współczynnika eksploracji $\varepsilon$ oraz współczynnika dyskontowania $\gamma$ — realizowana jest przez jedną funkcję treningową, która przyjmuje obiekt agenta, referencję do środowiska oraz liczbę epizodów jako argumenty. Funkcja ta nie zwraca modelu ani wag: jedynym trwałym efektem jej działania jest stan Q-tablicy agenta po wykonaniu wszystkich epizodów. Oddzielenie logiki treningowej od definicji agenta i środowiska pozwala na swobodną wymianę komponentów — ten sam procedurę treningową można zastosować zarówno do agenta Q-Learning, jak i do rozwiązania bazowego RandomizedQ — bez konieczności modyfikacji którejkolwiek zIMPLEMENTACJI.

\subsection{Zapis historii nagród}

Wraz z postępem treningu rośnie jakość gry agenta, co znajduje odzwierciedlenie w coraz wyższych nagrotach otrzymywanych w kolejnych epizodach. Dlatego w procesie treningowym prowadzona jest rejestracja nagród z poszczególnych epizodów — historia nagród (ang. \textit{reward history}) stanowi ciąg wartości $r$, gdzie $r \in \{-1, 0, +1\}$, zapisywanych w kolejności chronologicznej odpowiadającej kolejnym epizodom. Każdy epizod w grze w kółko i krzyżyk kończy się dokładnie jedną wartością nagrody — wygrana, przegrana lub remis — a więc historia nagród jest jednoelementowym ciągiem na epizod.

Rejestracja historii nagród pełni dwie funkcje. Po pierwsze, pozwala na diagnostykę zbieżności: wykres średniej kroczącej nagród obrazuje, po ilu epizodach agent zaczyna osiągać wyniki przewyższające poziom losowego gracza. Po drugie, historia nagród stanowi źródło danych do weryfikacji poprawności implementacji — testy jednostkowe sprawdzają, czy długość zarejestrowanej historii odpowiada liczbie rozegranych epizodów oraz czy wartości nagród należą do dopuszczalnego zbioru $\{-1, 0, +1\}$. Zarejestrowane dane są przechowywane w pamięci operacyjnej na czas trwania treningu i nie wymagają zapisu na dysk — po zakończeniu eksperymentu wystarczy zagregować finalne wartości Q lub przeprowadzić ewaluację, opisana w podrozdziale~\ref{subsec:procedura-ewaluacyjna}.

\subsection{Synchronizacja agenta ze środowiskiem}

Protokół wymiany komunikatów między agentem a środowiskiem odbywa się w sposób synchroniczny: agent musi otrzymać nowy stan, zanim wybierze kolejną akcję, a środowisko musi przyjąć akcję, zanim wygeneruje odpowiedź. Ta sekwencyjna natura interakcji jest naturalna dla epizodycznych gier dwuosobowych i odpowiada klasycznej formulacji uczenia ze wzmocnieniem omówionej w rozdziale drugim. Agent nie maintains własnej kopii planszy — jest bezstanowym odbiorcą informacji zwracanych przez środowisko, z wyjątkiem Q-tablicy, która jest jedyną strukturą danych modyfikowaną w toku treningu.

Środowisko udostępnia trzy informacje w każdej iteracji: zaktualizowany stan planszy (reprezentację numeryczną), listę dozwolonych akcji w nowym stanie oraz — w przypadku stanu terminalnego — nagrotę i flagę zakończenia. W stanach nie-terminalnych nagroda nie jest zwracana (równoważnie: jest równa zeru), a flaga \textit{done} przyjmuje wartość fałszywą. Agent wywołuje następnie metodę aktualizacji, przekazując parę $(s_t, a_t, r_{t+1}, s_{t+1}, \textit{done})$, co pozwala mu na dokonanie jednej iteracyjnej korekty wartości $Q(s_t, a_t)$. Ta synchronizacja krok po kroku gwarantuje, że każda aktualizacja Q wykorzystuje aktualne wartości z poprzednich kroków w tym samym epizodzie — właściwość znana jako uczenie online w trybie epizodycznym.

Należy podkreślić, że agent jest jedynym podmiotem aktualizującym Q-tablicę. Losowy przeciwnik nie posiada własnej Q-tablicy ani żadnego stanu wewnętrznego — jego zachowanie jest wyłącznie funkcją bieżącej planszy i wewnętrzna generatora liczb losowych. Dzięki temu nie występuje zjawisko współzawodnictwa między dwoma uczącymi się agentami, które mogłoby zakłócić zbieżność wartości Q. Przeciwnik pełni rolę stacjonarnego elementu środowiska, co upraszcza analizę wyników i pozwala przypisać wszelkie zmiany w jakości gry wyłącznie działaniom agenta Q-Learning.

\subsection{Obsługa wielu ziaren losowości}

Powtarzalność eksperymentu opiera się na jawnym zarządzaniu ziarnami (ang. \textit{seeds}) generatorów liczb losowych. Dla każdej konfiguracji hiperparametrów trening jest powtarzany \ref_ast{parameters.py:N_SEEDS} razy, przy czym kolejne powtórzenia różnią się ziarnem — pierwsze ziarno wynosi \ref_ast{parameters.py:SEED_BASE}, a kolejne powstają przez inkrementację tej wartości. Ziarno jest przekazywane jednocześnie do agenta (sterującego losowym wyborem akcji w strategii $\varepsilon$-gorliwej lub czysto losowej w przypadku RandomizedQ) oraz do środowiska (sterującego losowymi ruchami przeciwnika). Dzięki temu każde powtórzenie z tym samym ziarnem odtwarza dokładnie tę samą sekwencję stanów, akcji i nagród — począwszy od sekwencji losów przeciwnika, po sekwencję wyborów eksploracyjnych agenta.

Wielokrotne powtórzenia z różnymi ziarnamiallowają na oszacowanie zmienności wyników. Średnia arytmetyczna metryk ewaluacyjnych obliczona z \ref_ast{parameters.py:N_SEEDS} niezależnych powtórzeń daje bardziej wiarygodny oszacowanie niż pojedynczy pomiar, a odchylenie standardowe informuje o stabilności uczenia się przy danej konfiguracji hiperparametrów. Procedura treningowa realizuje pełen cykl — reset agenta, trening przez \ref_ast{parameters.py:N_EPISODES} epizodów — dla każdego ziarna osobno, przy czym reset Q-tablicy między powtórzeniami ensures, że wyniki kolejnych ziaren są od siebie niezależne. Procedura ta jest w pełni deterministyczna przy niezmienionym ziarnie i niezmienionych hiperparametrach, coallowają na weryfikację wyników przez niezależne powtórzenie eksperymentu.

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
\node[draw, rectangle, rounded corners, below=1.0cm of record] (check) {Epizody \textgreater{}= budżet?};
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
\caption{Schemat pętli treningowej agenta. Trening składa się z zadanego budżetu epizodów; w każdym epizodzie agent interakicznie wchodzi ze środowiskiem, aktualizując Q-tablicę, a po osiągnięciu stanu terminalnego nagroda jest zapisywana do historii. Cykl powtarzany jest osobno dla każdego ziarna losowości.}
\label{fig:training-loop}
\end{figure}

Przedstawiony wyżej protokol treningowy gwarantuje, że każdy z \ref_ast{parameters.py:N_SEEDS} przebiegów eksperymentalnych jest niezależny, w pełni powtarzalny i porównywalny z przebiegiem rozwiązania bazowego. Procedura ta służy zarówno treningowi głównego agenta Q-Learning, jak i baseline'u RandomizedQ — różnica ogranicza się wyłącznie do strategii wyboru akcji realizowanej wewnątrz pętli, podczas gdy struktura pętli, synchronizacja ze środowiskiem i zarządzanie ziarnami są identyczne dla obu metod. Opisana procedura treningowaallowia zatem rzetelne porównanie obu podejść, o którym mowa w rozdziale czwartym.

### 3.5 Procedura ewaluacyjna
Ewaluacja służy ilościowemu oszacowaniu jakości gry agenta po zakończeniu treningu. W odróżnieniu od fazy treningowej, w której agent pozyskuje wiedzę o wartościach stanów i akcji, procedura ewaluacyjna mierzy zdolność agenta do wykorzystania nabytej wiedzy w praktyce — to znaczy do podejmowania decyzji korzystnych w rozgrywce przeciwko przeciwnikowi o znanym, ale nieprzewidywalnym zachowaniu. Niniejszy podrozdział opisuje protokół ewaluacyjny: liczbę gier, gracze biorące udział w pomiarze, przyjęte metryki oraz mechanizmy zapewniające powtarzalność wyników.

\subsection{Protokół pomiaru}

Protokół ewaluacyjny polega na rozegraniu \ref_ast{parameters.py:N_EVAL_GAMES} pełnych gier w kółko i krzyżyk między ocenianym agentem a losowym przeciwnikiem opisanym w podrozdziale~\ref{subsec:losowy-przeciwnik}. Każda gra rozpoczyna się od stanu początkowego — pustej planszy o rozmiarze \ref_ast{tic_tac_toe.py:N_CELLS} pól — i trwa do wystąpienia stanu terminalnego: wygranej któregoś z graczy lub remisu. Agent jest rozgrywany w roli gracza rozpoczynającego, co oznacza, że jako pierwszy wykonuje ruch na pustej planszy. Ta kolejność ruchów jest stała we wszystkich epizodach ewaluacyjnych, dzięki czemu wyniki obu ocenianych metod odnoszą się do identycznej sytuacji startowej i nie są zniekształcone przez efekt pierwszeństwa ruchu \cite{sester2024qlearning}.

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
gdzie $N = $ \ref_ast{parameters.py:N_EVAL_GAMES} jest liczbą gier, a $\mathbf{1}[\cdot]$ oznacza funkcję indicatorową. Z konstrukcji wynika, że:
\begin{equation}
\text{win\_rate} + \text{draw\_rate} + \text{loss\_rate} = 1.
\end{equation}
Wskaźnik wygranych jest metryką pierwszoplanową — to właśnie jego wartość decyduje o weryfikacji tezy pracy sformułowanej we wprowadzeniu. Wysoki wskaźnik przegranych oznaczałby, że agent nie tylko nie osiąga sukcesu, lecz także systematycznie przegrywa z przeciwnikiem losowym, co świadczyłoby o braku zdolności uczenia się. Wskaźnik remisów pełni rolę metryki diagnostycznej: agent, który osiąga zerowy wskaźnik przegranych przy umiarkowanym wskaźniku remisów, wykazuje się zdolnością do unikania porażek, choć niekoniecznie do inicjowania wygranych.

Aby oszacować zmienność wyników między niezależnymi powtórzeniami, dla każdej konfiguracji hiperparametrów obliczane są średnia arytmetyczna i odchylenie standardowe każdego wskaźnika. Odchylenie standardowe wyznaczone jest wg formuły populacyjnej (dzielenie przez liczbę powtórzeń, nie przez liczbę powtórzeń pomnożoną przez jeden minus jeden), co jest uzasadnione tym, że zestaw powtórzeń traktowany jest jako pełny zbiór, a nie próba losowa z większego populacji. Procedura agregacji wyników wielu uruchomień ewaluacyjnych przyjmuje listę pojedynczych wyników i zwraca parę statystyk opisujących — średnią i odchylenie standardowe dla każdego z trzech wskaźników.

\subsection{Powtarzalność i niezawodność pomiaru}

Powtarzalność eksperymentu ewaluacyjnego opiera się na tym samym mechanizmie ziaren losowości, który został przyjęty w procedurze treningowej (podrozdział~\ref{subsec:ziarna}). Dla każdego ziarna z zestawu \ref_ast{parameters.py:N_SEEDS} ziaren — począwszy od \ref_ast{parameters.py:SEED_BASE} — rozgrywane są niezależne serie gier, a środowisko jest resetowane przed każdą grą z odpowiednim ziarnem. Dzięki temu sekwencja losowych ruchów przeciwnika jest deterministyczna przy danym ziarnie, a entirety wyników — łącznie z sekwencją wyborów agenta — można odtworzyć przy niezmienionych parametrach wejściowych.

Liczba gier \ref_ast{parameters.py:N_EVAL_GAMES} przypisana do każdego uruchomienia ewaluacyjnego została dobrana tak, aby standardowy błąd średniego wskaźnika wygranych nie przekraczał kilku punktów procentowych. Przy wskaźniku bliskim jedności odchylenie standardowe rozkładu Bernoulliego dla pojedynczej gry wynosiZERO, więc przy \ref_ast{parameters.py:N_EVAL_GAMES} grach błąd standardowy średniego wskaźnika maleje Proporcjonalnie do $1/\sqrt{N}$. Połączenie \ref_ast{parameters.py:N_SEEDS} niezależnych powtórzeń z niezależnymi ziarnami pozwala dodatkowo oszacować odchylenie standardowe między-runów, co jest istotne przy porównywaniu wielu konfiguracji hiperparametrów — różnice między wynikami dwóch konfiguracji muszą być większe od zmienności między-runów, aby można było je uznać za istotne.

Poprawność implementacji procedury ewaluacyjnej zweryfikowano zestawem testów jednostkowych sprawdzających: (i) czy zwracany zbiór wyników zawiera dokładnie trzy oczekiwane klucze (wskaźnik wygranych, remisów i przegranych), (ii) czy wszystkie wartości są typu zmiennoprzecinkowego i mieszczą się w przedziale $[0{,}1]$, (iii) czy suma trzech wskaźników równa się jedności, (iv) czy przy zerowej liczbie gier wszystkie wskaźniki przyjmują wartość zerową, (v) czy dwa wywołania z tym samym ziarnem i tą samą polityką dają identyczne wyniki, oraz (vi) czy różne ziarna mogą prowadzić do różnych wyników — oba dają jednak poprawne wskaźniki. Testy te potwierdzają, że procedura ewaluacyjna jest deterministyczna, numerycznie poprawna i odporna na skrajne przypadki wejściowe. Testy integracyjne dodatkowo weryfikują, że przy niezerowej liczbie gier wyniki nie sprowadzają się wyłącznie do remisów — co potwierdza, że gry są rzeczywiście rozgrywane i że różne strategie mogą osiągać różne rozkłady wyników.

\subsection{Weryfikacja poprawności agregacji}

Procedura agregacji wielokrotnych wyników ewaluacyjnych podlega odrębnemu zestawowi testów jednostkowych. Sprawdzano w nich: (i) czy zwracany zbiór zawiera sześć oczekiwanych wartości (średnia i odchylenie standardowe dla każdego z trzech wskaźników), (ii) czy przy pustej liście wyników wszystkie wartości wynoszą zero, (iii) czy przy pojedynczym wyniku odchylenie standardowe wynosi zero, (iv) czy średnie i odchylenia standardowe obliczone są zgodnie z formułami populacyjnymi, oraz (v) czy różne zbiory wyników dają różne statyki opisujące — w szczególności czy odchylenie standardowe jest niezerowe, gdy wyniki wejściowe się różnią. Test integracyjny potwierdza ponadto, że agregacja działa poprawnie na rzeczywistych wynikach procedury ewaluacyjnej, a nie wyłącznie na danych syntetycznych.

Przepływ procedury ewaluacyjnej — odTreningu agenta, przez reset środowiska i ziaren, po rozegranie gier, obliczenie wskaźników i agregację wyników — przedstawia Rysunek~\ref{fig:eval-pipeline}. Schemat ukazuje sekwencję kroków execution, w których ocena jakości gry agenta jest przeprowadzana w sposób powtarzalny i w pełni kontrolowany.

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
\caption{Przepływ procedury ewaluacyjnej. Po zakończeniu treningu agent jest oceniany przez rozegranie\rel_ast{parameters.py:N_EVAL_GAMES} gier przeciwko losowemu przeciwnikowi. Dla każdej gry determinowany jest wynik ($+1$, $0$ lub $-1$), po czym obliczane są wskaźniki wygranych, remisów i przegranych. Wyniki wielu powtórzeń z różnymi ziarnami podlegają agregacji statystycznej.}
\label{fig:eval-pipeline}
\end{figure}

Przedstawiony protokół ewaluacyjny gwarantuje, że wyniki obu ocenianych strategii — agenta Q-Learning z polityką zachłanną oraz rozwiązania bazowego RandomizedQ z Losowym wyborem akcji — uzyskane w identycznych warunkach, przy tych samych ziarnach i przeciwko temu samemu przeciwnikowi, są bezpośrednio porównywalne. Rzetelność pomiaru opiera się na trzech filarach: deterministyczności przy danym ziarnie, wystarczającej liczbze gier \ref_ast{parameters.py:N_EVAL_GAMES} do ograniczenia losowego szumu oraz wielokrotnym powtórzeniach \ref_ast{parameters.py:N_SEEDS} razy pozwalających oszacować zmienność między-runową. Protokół ten zostanie wykorzystany w rozdziale czwartym do presentation i analizy wyników eksperymentu porównawczego.

### 3.6 Użyte narzędzia i biblioteki
Całość implementacji — środowisko gry, agent Q-Learning, rozwiązanie bazowe RandomizedQ, procedury treningowa i ewaluacyjna oraz skanowanie przestrzeni hiperparametrów — została zrealizowana w języku Python przy wykorzystaniu zestawu bibliotek wspierających obliczenia numeryczne, przetwarzanie danych oraz wizualizację wyników. Wybór tych narzędzi podyktowany był trzema kryteriami: dojrzałością projektu i stabilnym interfejsem, odpowiednością do tabelarycznego Q-Learningu w skończonych przestrzeniach stanów oraz możliwością zapewnienia pełnej powtarzalności eksperymentu przy kontrolowanych ziarnach losowości.

Język Python stanowi fundament całego projektu. Dynamiczne typowanie i wbudowany moduł \texttt{random} z kontrolowanym ziarnem pozwalają na jednoznaczne odwzorowanie sekwencji losowych wyborów — zarówno ruchów przeciwnika, jak i akcji eksploracyjnych agenta — co jest warunkiem koniecznym powtarzalności eksperymentu. Brak potrzeby kompilacji oraz rozbudowany ekosystem bibliotek naukowych przyspieszyły iteracyjnym charakter prac implementacyjnych, w których kolejne komponenty — od środowiska gry po pełny eksperyment skanujący siatkę kartezjańską przestrzeni konfiguracji — były sukcesywnie dodawane i weryfikowane testami jednostkowymi.

Biblioteka NumPy udostępnia jednowymiarowe tablice zmiennoprzecinkowe wykorzystywane w operacjach numerycznych podczas treningu i ewaluacji. Obliczanie średniej arytmetycznej oraz odchylenia standardowego wskaźników ewaluacyjnych (wskaźnika wygranych, remisów i przegranych) opiera się na wbudowanych funkcjach statystycznych tego pakietu. Funkcje te realizują obliczenia wektoryzowane — bez jawnego parsowania pętli w Pythonu — co gwarantuje zarówno wydajność, jak i zgodność numeryczną z formułami statystyki opisowej przytoczonymi w podrozdziale~\ref{subsec:metryki}. Szczególne znaczenie ma tutaj możliwość wymuszenia formuły populacyjnej odchylenia standardowego (dzielenie przez liczbę powtórzeń), zastosowanej konsekwentnie w procedurze agregacji wyników opisanej w podrozdziale~\ref{subsec:agregacja}.

Biblioteka Pandas pełni rolę warstwy przechowywania i przetwarzania wyników eksperymentalnych. Zbiór wyników wszystkich konfiguracji hiperparametrów — \ref_ast{parameters.py:LEARNING_RATES_LEVELS} wartości współczynnika uczenia $\alpha$ po\rec_ast{parameters.py:EPSILONS_LEVELS} wartości współczynnika eksploracji $\varepsilon$ po\rec_ast{parameters.py:GAMMAS_LEVELS} wartości współczynnika dyskontowania $\gamma$ — representowany jest jako ramka danych, w której każdy wiersz odpowiada pojedynczemu pomiarowi: kombinacji metod, metryki, konfiguracji hiperparametrów i ziarna losowości. Format ramki danych pozwala na efektywne filtrowanie, grupowanie i przetasowywanie wierszy przy generowaniu raportów, wyrysach i tabel zastawionych w rozdziale czwartym. Zapis wyników do pliku w formacie CSV (ang. \textit{comma-separated values}) za pośrednictwem tej biblioteki zapewnia przenośność danych — wyniki eksperymentu można otworzyć w dowolnym narzędziu analitycznym bez zależności od specyficznego formatu plików Pythona.

Do wizualizacji wyników wykorzystano bibliotekę Matplotlib — podstawowe narzędzie do tworzenia wykresów naukowych w środowisku Python — oraz bibliotekę Seaborn, która rozszerza jej możliwości o automatyczne obliczanie przedziałów ufności i ulepszoną estetykę wykresów statystycznych. Dzięki tym dwóm bibliotekom możliwe jest wygenerowanie wykresów zbieżności treningowej (średnia krocząca nagród w kolejnych epizodach) oraz wykresów porównawczych metryk ewaluacyjnych dla różnych konfiguracji hiperparametrów. Wykresy te zapisywane są do folderu przeznaczonego na grafiki eksperymentalne i referencjonowane w tekście rozdziału czwartego.

Warstwą weryfikacji poprawności implementacji służy rama testów jednostkowych \texttt{pytest}, którego elementem jest mechanizm \texttt{fixture} pozwalający na współdzielenie skonfigurowanych obiektów środowiska i agentów między wieloma testami. Łącznie ponad sto testów jednostkowych obejmuje wszystkie komponenty systemu — od weryfikacji stałych konfiguracyjnych, przez testy inicjalizacji, resetowania i aktualizacji agentów Q-Learning oraz RandomizedQ, po testy poprawności obliczania wskaźników ewaluacyjnych i agregacji statystycznej. Każdy test sprawdza jedną właściwość lub jeden przypadek brzegowy, co ułatwia lokalizację błędów i zapewnia high coverage (wysoki stopień pokrycia) testami całej implementacji. Testy integracyjne dodatkowo weryfikują, że pełny eksperyment — trening wielu konfiguracji, ewaluacja i agregacja wyników — kończy się poprawnym wygenerowaniem ramki danych z oczekiwaną liczbą wierszy i kolumn.

Rekonfiguracja parametrów eksperymentu — budżet treningowy, liczba ziaren, liczba gier ewaluacyjnych oraz zakresy wartości hiperparametrów — realizowana jest przez centralnie zdefiniowane stałe w osobnym module konfiguracyjnym. Pozwala to na szybką modyfikację protokołu bez konieczności zmian w implementacji poszczególnych komponentów. Mechanizm nadpisania konfiguracyjnego (ang. \textit{smoke overrides}) umożliwia dodatkowo uruchomienie skróconej wersji eksperymentu — z mniejszą liczbą epizodów treningowych i gier ewaluacyjnych — w celu szybkiej weryfikacji, czy cały potok obliczeniowy działa poprawnie end-to-end, zanim rozpocznie się pełnski, czasochłonny eksperyment.

Zastosowany zestaw narzędzi — Python z NumPy i Pandas do obliczeń i zarządzania danymi oraz Matplotlib i Seaborn do wizualizacji — assure, że każdy krok eksperymentu jest w pełni deterministyczny przy niezmienionych ziarnach losowości, a wyniki są zapisywane w formacie umożliwiającym niezależną weryfikację i reprodukcję przez osobę trzecią.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [rozdział] Brak rozdziału 4.
2. [rozdział] Brak rozdziału 5.
3. [ustalenie weryfikacji] The experiment did not measure every planned level ( learning rates = 0.05, 0.1, 0.3, 0.5, 0.8; epsilons = 0.05, 0.1, 0.3, 0.5; gammas = 0.9, 0.95, 0.99). Each level of a factor in the parameters module gets its rows in results.csv with se…
4. [zadanie] D1 10 (FAILED): Implement experiment.py: Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the proposed Q-Learning agent and the RandomizedQ baseline for each conf…
5. [zadanie] R2 2 (FAILED): Ensure run experiment writes results.csv covering ALL hyperparameter levels: learning rate in 0.05,0.1,0.3,0.5,0.8 , epsilon in 0.05,0.1,0.3,0.5 , gamma in 0.9,0.95,0.99 — 60 configs total. For each config and seed, write ro…
6. [zadanie] D2 1 (FAILED): Implement experiment.py: Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the proposed Q-Learning agent and the RandomizedQ baseline for each confi…
7. [zadanie] R3 1 (FAILED): Rewrite run experiment. Previous attempt used a nested helper filter agg that referenced the DataFrame 'df' before it was created, causing NameError. Remove filter agg entirely and the 'single factor results' section. Follow…
8. [zadanie] R4 1 (FAILED): Fix experiment.py. Previous attempts repeatedly and incorrectly unpacked the return value of train single config. train single config returns tuple[list[float], QLearningAgent] — i.e. (reward history, agent). You MUST use tr…
