## Rozdział 1: Wstęp i problem badawczy
Detekcja anomalii w wielokanałowej telemetrii fizjologicznej stanowi jedno z kluczowych zadań współczesnych systemów monitoringu stanu zdrowia, łączące problemy z zakresu przetwarzania sygnałów, statystyki odpornościowej i uczenia maszynowego. Niniejszy rozdział formułuje kontekst i motywację podjętych badań (sekcja \ref{sec:kontekst}), precyzuje cel pracy oraz sformułowaną tezę badawczą (sekcja \ref{sec:cel}), charakteryzuje zakres eksperymentów i metodologia badań wraz z kryterium weryfikacji tezy (sekcja \ref{sec:zakres}), a na koniec przedstawia strukturę pracy i logikę wykładu kolejnych rozdziałów (sekcja \ref{sec:struktura}).

### 1.1 Kontekst i motywacja
Nowoczesne systemy monitoringu fizjologicznego generują ogromne ilości danych rejestrowanych w sposób ciągły przez wiele jednoczesnych kanałów pomiarowych. Szpitalne zespoły intensywnego nadzoru obejmują typowo rejestrator elektrokar-diograficzny (EKG), pulsoksymetr mierzący saturację tlenu we krwi ($\mathrm{SpO_2}$), czujniki ciśnienia tętniczego inwazyjnego i nieinwazyjnego oraz optoelektroniczny pulsometr rejestrujący częstotliwość oddechową. Każdy z tych kanałów dostarcza niezależnej, acz uzupełniającej się informacji o stanie pacjenta, a jednoczesna analiza wszystkich strumieni telemetrycznych stwarza możliwość wczesnego wykrywania niepożądanych zmian stanu zdrowia — anomalii — zanim staną się one klinicznie widoczne. Nieprawidłowości te mogą przybierać postać nagłych, jednokanałowych odchyleń (np. tachykardii widocznej wyłącznie na kanale EKG) lub współwystępowania spójnych zmian w kilku kanałach jednocześnie (np. desaturacji towarzyszącej anomaliom rytmu serca), co czyni detekcję anomalii w tym środowisku zadaniem zasadniczo wielowymiarowym \cite{zhou2026compact}.

Istota problemu detekcji anomalii w wielokanałowej telemetrii fizjologicznej polega na konieczności rozróżnienia nieprawidłowych wzorców od naturalnej zmienności sygnałów biomedycznych, przy jednoczesnym zachowaniu odporności na artefakty pomiarowe i braki danych. Sygnały fizjologiczne charakteryzują się istotnym szumem, nietypowymi rozkładami oraz istnieniem wielu wzorców prawidłowych — od stanów spoczynkowych po wysiłek fizyczny. Podejścia nadzorowane wymagają etykietowanych przykładów anomalii, których pozyskanie w domenie medycznej jest kosztowne i trudne \cite{yuan2022trustworthy}. Z tego względu szczególne znaczenie nabierają metody nienadzorowane, uczące się wyłącznie na danych prawidłowych i traktujące odchylenia od nauczonym modelu prawidłowości jako potencjalne anomalie. Architektury oparte na rekonstrukcji, takie jak enkoder-dekoder z sieciami LSTM \cite{malhotra2016lstmbased}, osiągają obiecujące wyniki na danych wielosensorowych, jednak ich skuteczność spada, gdy dane treningowe zawierają ukryte anomalie lub gdy czynniki zewnętrzne wprowadzają nieprzewidywalne składowe sygnału.

Krytycznym wyzwaniem jest zjawisko skażenia danych treningowych (ang.\ _data contamination_) — obecności nieodnotowanych anomalii w zbiorze danych służącym wyznaczeniu modelu prawidłowości. Badania Ozbek i\omsp.\ wykazały, że budżety skażenia od \ref_lit{ozbek2026robustness:2} do \ref_lit{ozbek2026robustness:3} istotnie wpływają na skuteczność modelów detekcji anomalii stosowanych w systemach kontroli przemysłowej \cite{ozbek2026robustness}. Analogiczny problem zidentyfikowano Masakunę i\omsp., którzy na sześciu zbiorach referencyjnych wykazali, że modele nienadzorowane nie są w pełni odporne na błędną informację o poziomie skażenia \cite{masakuna2024impact}. Zhang i\omsp.\ zaproponowali podejście encode-then-decompose łagodzące wrażliwość autoenkoderów na anomalie w danych treningowych \cite{zhang2025encodethende}, jednak rozwiązania te nie zostały zaprojektowane z myślą o specyfice wielokanałowej telemetrii fizjologicznej, gdzie zależność między kanałami niesie dodatkową informację diagnostyczną. Hu i\omsp.\ zwrócili uwagę, że dokładność istniejących metod detekcji anomalii w szeregach czasowych jest w istotnym stopniu uzależniona od rozkładu wzorców, istnienia wielu prawidłowych trybów oraz ustawień parametrów \cite{hu2022robust}, co dodatkowo utrudnia budowę uniwersalnie odpornych detektorów.

Wdrażanie detektorów anomalii w środowisku klinicznym stawia również wymagania dotyczące przejrzystości i interpretowalności decyzji modelowych. Systemy wspierające diagnostykę muszą dostarczać uzasadnień dla generowanych alarmów, a nadmierne fałszywe alarmy prowadzą do zjawiska _alarm fatigue_, co w długim okresie obniża czujność personelu medycznego. Podejście komitetowe, w którym każdy podwykładnik operuje na losowym podzbiorze kanałów, naturalnie zwiększa stopień interpretowalności — pozwala zidentyfikować, które podprzestrzenie kanałów są najbardziej wrażliwe na wykrytą anomalię. Dodatkowo różnorodność podprzestrzeni może zwiększać odporność komitetu na skażenie danych, ponieważ anomalie ograniczone do niewielu kanałów nie będą dominować w każdej podprzestrzeni jednocześnie. Podejście to wpisuje się w szerszy trend poszukiwania metod łączących różnorodność reprezentacji z odpornością zespołową, potwierdzanym m.in.\ badaniami Brand i\omsp., którzy wykazali, że modele zachowujące różnorodność architektoniczną zachowują \ref_lit{brand2026quantuminspi:1} dokładności przy perturbacjach szumem, podczas gdy klasyczne modele spadają do \ref_lit{brand2026quantuminspi:2}–\ref_lit{brand2026quantuminspi:3} \cite{brand2026quantuminspi}.

Z perspektywy istniejących metod detekcji anomalii w szeregach czasowych można wyróżnić kilka głównych grup: podejścia oparte na rekonstrukcji (autoenkodery, enkodery-dekodery \cite{malhotra2016lstmbased}), metody statystyczne (wartość Z, mediana krocząca, medianowe odchylenie absolutne \cite{seint2026twostage}), podejścia oparte na podobieństwie i sąsiedztwie \cite{naser2024spinex} oraz metody uczenia głębokiego uwzględniające przyczynowość i odporność skalową \cite{shreekumar2026picvae,lee2026scalerobust}. Każda z tych grup ma ograniczenia: metody rekonstrukcyjne są wrażliwe na skażenie danych treningowych, podejścia statystyczne ignorują zależności międzykanałowe, a metody oparte na uczeniu głębokim wymagają znacznej ilości danych oraz zasobów obliczeniowych. Lee i\omsp.\ wskazali, że jednoczesne modelowanie odporności skalowej i globalnych zależności międzykanałowych pozostaje otwartym problemem \cite{lee2026scalerobust}.

Szczególne znaczenie dla niniejszej pracy ma podejście TRACE-C zaproponowane przez Fauchera \cite{faucher2026tracec}, w którym detektor kalibrowany rangowo łączy residua mediany kroczącej i medianowego odchylenia absolutnego z wieloma kanałami okiennymi — w tym znormalizowanymi residuum robust-z, kontrastem zależności kopulowej oraz najgorszym znormalizowanym współczynnikiem AR(1) — tworząc złączony wynik dla wielu strumieni telemetrii operacyjnej. Podejście to celuje jednak w telemetrię sieci energetycznej i nie wykorzystuje mechanizmu komitetu podprzestrzennego, co ogranicza jego odporność na anomalie ograniczone do podzbioru kanałów. Metody komitetowe i podprzestrzenne (random subspace) stanowią stosunkowo mało eksplorowaną ścieżkę w kontekście detekcji anomalii w telemetrii fizjologicznej, mimo że sukcesy podejść ensemble w uczeniu nadzorczym sugerują, że losowa projekcja podprzestrzenna może efektywnie zwiększać odporność klasyfikatorów i detektorów.

Luka w stanie wiedzy, którą adresuje niniejsza praca, dotyczy braku metody detekcji anomalii dla wielokanałowej telemetrii, która jednocześnie: (i) wykorzystywałaby zależność międzykanałową jako mechanizm adaptacyjnego ważenia podwykładników komitetu; (ii) działałaby na losowych podprzestrzeniach kanałów w celu zwiększenia różnorodności i odporności; oraz (iii) zachowywałaby wysoką skuteczność przy zróżnicowanych typach anomalii i skażeniu danych treningowych. Odpowiedź na powyższe wyzwanie wymaga jednoczesnego połączenia metodologii komitetowej, kalibracji statystycznej oraz mechanizmu wag opartego na zgodności międzykanałowej — integracji, która według wiedzy autorów nie była dotąd systematycznie badana w domenie fizjologicznej telemetrii.

### 1.2 Cel pracy i teza badawcza
Niniejsza praca formułuje cel badawczy na trzech wzajemnie powiązanych poziomach. Na poziomie pierwszym cel jest metodologiczny: zaprojektowanie, zaimplementowanie i weryfikacja detektora anomalii przeznaczonego do wielokanałowej telemetrii fizjologicznej, opartego na komitecie detektorów działających na losowych podprzestrzeniach kanałów pomiarowych. Proponowane rozwiązanie łączy trzy kluczowe mechanizmy. Po pierwsze, każdy podwykładnik komitetu operuje na losowo wybranym podzbiorze kanałów (podprzestrzeni cech), co zwiększa różnorodność zespołu i ogranicza korelację błędów między poszczególnymi detektorami. Po drugie, detekcja wewnątrz każdej podprzestrzeni opiera się na statystyce odpornościowej wyrażającej się stoskiem residuów mediany kroczącej i medianowego odchylenia absolutnego (MAD), stanowiącej fundament statystyczny podejścia TRACE-C \cite{faucher2026tracec}. Po trzecie, waga każdego podwykładnika w złączonym wyniku komitetu jest wyznaczana adaptacyjnie, na podstawie zgodności wzorca odchylenia w danej podprzestrzeni z odchyleniami obserwowanymi w pozostałych kanałach — mechanizm ten pozwala faworyzować te podprzestrzenie, których wykryta nieprawidłowość jest skorelowana międzykanałowo, a jednocześnie tłumić wpływ tych, których sygnał odchylenia jest izolowany i może stanowić artefakt pomiarowy.

Na poziomie drugim cel ma charakter porównawczy: przeprowadzenie rygorystycznego porównania zaproponowanego detektora komitetowego z rozwiązaniem bazowym, którym jest statyczny, jednowymiarowy detektor oparty na wartości Z (z-score). Rozwiązanie bazowe traktuje każdy kanał niezależnie, wyznaczając próg alarmowy na podstawie rozkładu statystyk opisowych danego sygnału, i nie wykorzystuje zależności międzykanałowych. Stanowi ono minimalny zestaw wymagań, który proponowany detektor musi przekroczyć, aby uzasadnić zastosowanie dodatkowej złożoności wynikającej z budowy komitetu podprzestrzennego. Warto podkreślić, że element statystyczny rozwiązania bazowego — robust-z z medianą kroczącą i MAD — zostaładoptowany z podejścia TRACE-C \cite{faucher2026tracec}, zaadaptowany do wariancji jednowymiarowej, co zapewnia, że porównanie dotyczy wyłącznie wartości dodanej przez mechanizm komitetowy i adaptacyjne ważenie, a nie różnic w samych statystykach bazowych.

Na poziomie trzecim cel ma charakter badawczo-ewaluracyjny: empiryczne oszacowanie, czy przewaga detektora komitetowego jest statystycznie istotna w warunkach zróżnicowanych typów anomalii oraz skażenia danych treningowych, przy zachowaniu pełnej powtarzalności eksperymentu dzięki kontroli nad ziarnami losowości. Porównanie prowadzone jest na syntetycznych danych telemetrii wielokanałowej z wstrzykniętymi anomaliami o znanym położeniu, co pozwala na precyzyjne wyznaczenie metryk skuteczności w warunkach kontrolowanych. Eksperyment obejmuje zróżnicowane typy nieprawidłowości — od jednokanałowych skoków wartości pojedynczego parametru fizjologicznego po wielokanałowe współwystępowania nieprawidłowości — a także skażenie danych treningowych anomaliami o kontrolowanym poziomie, co odzwierciedla realistyczny scenariusz, w którym zbiór danych służących nauce modelu prawidłowości nie jest wolny od nieprawidłowości \cite{ozbek2026robustness,masakuna2024impact}.

Ocena skuteczności obu detektorów opiera się na czterech komplementarnych metrykach: precision, recall, F1-score oraz AUC-ROC. Metryką pierwszoplanową jest F1-score będący harmoniczną średnią precision i recall, ponieważ łączy informacje o dokładności (odsetek poprawnych detekcji wśród wszystkich alarmów) i kompletności (odsetek wykrytych anomalii wśród wszystkich rzeczywistych nieprawidłowości) w jednej mierze syntetycznej. Wybór F1-score jako metryki decydującej o weryfikacji tezy podyktowany jest koniecznością jednoczesnej kontroli nad dwoma typami błędów detekcji: fałszywie pozytywnymi (nadmierne alarmy prowadzące do _alarm fatigue_) i fałszywie ujemnymi (przegapione anomalie, szczególnie niebezpieczne w kontekście klinicznym).

W kontekście wyboru rozwiązania bazowego należy podkreślić, że detektor TRACE-C \cite{faucher2026tracec} stanowi zaawansowane podejście do detekcji anomalii w wielostrumieniowej telemetrii operacyjnej. Podejście to łączy residua mediany kroczącej i MAD z wieloma kanałami okiennymi, w tym znormalizowanymi residuum robust-z, kontrastem zależności kopulowej oraz najgorszym znormalizowanym współczynnikiem AR(1), tworząc złączony wynik dla wielu strumieni. TRACE-C zostało zaprojektowane z myślą o telemetrii sieci energetycznej i nie wykorzystuje mechanizmu komitetu podprzestrzennego, co ogranicza jego odporność na anomalie ograniczone do podzbioru kanałów. Niniejsza praca adaptuje element statystyczny podejścia TRACE-C jako rozwiązanie bazowe, traktując je jako reprezentatywny przykład statystycznego detektora bez mechanizmu komitetowego.

Na podstawie powyższej formulacji celu sformułowano tezę badawczą niniejszej pracy:

\begin{quote}\textit{Komitet losowych podprzestrzeni z adaptacyjnym ważeniem na podstawie zgodności międzykanałowej osiąga wyższy F1-score (punktowy, okno oceny o szerokości \ref_ast{academic_blueprint/parameters.py:WINDOW_SIZE} próbek) niż detektor rank-calibrated relational (TRACE-C), przy zróżnicowanych typach anomalii i skażeniu danych treningowych.}\end{quote}

Kryterium weryfikacji tezy zakłada, że przewaga F1-score detektora komitetowego nad rozwiązaniem bazowym jest istotna — czyli: średnia wartość F1-score detektora komitetowego, obliczona po serii powtórzeń eksperymentu z różnymi ziarnami losowości, przewyższa średnią wartość F1-score rozwiązania bazowego o wielkość przekraczającą rozrzut wyników między powtórzeniami. Rozrzut ten mierzony jest odchyleniem standardowym, co stanowi praktyczną miarę zmienności zależnej od ziarna losowości i losowego podziału danych. Takie sformułowanie kryterium jest celowo ostrożne — nie wymaga ono zaawansowanych testów statystycznych z kontrolą stopni swobody, lecz zapewnia, że obserwowana różnica nie jest artefaktem pojedynczego, szczęśliwego podziału danych ani losowego wyboru podprzestrzeni.

Teza badawcza odnosi się do dwóch wymiarów odporności detektora komitetowego. Pierwszy wymiar dotyczy odporności na skażenie danych treningowych. Anomalie obecne w zbiorze treningowym mogą istotnie degradować skuteczność modeli nienadzorowanych \cite{masakuna2024impact}, jednak różnorodność podprzestrzeni w komitecie może stanowić mechanizm mitigujący to zjawisko: anomalie ograniczone do kilku kanałów nie będą obecne we wszystkich losowo wybranych podprzestrzeniach jednocześnie, co ogranicza ich wpływ na złączony wynik komitetu. Drugi wymiar obejmuje odporność na zróżnicowane typy anomalii — od gwałtownych skoków pojedynczego kanału po stopniowe dryfy dotyczące wielu kanałów — i sprawdzenie, czy komitet podprzestrzenny zachowuje stabilność skuteczności niezależnie od charakteru nieprawidłowości. Szczególne znaczenie przypisuje się scenariuszom, w których anomalie dotyczą ograniczonej liczby kanałów, sytuacjom, w których podejście podprzestrzenne powinno wykazywać największą przewagę dzięki zróżnicowaniu perspektyw detekcji i adaptacyjnemu ważeniu podwykładników.

Hipoteza o przewadze komitetu opiera się na założeniu, że różnorodność podprzestrzeni połączona z adaptacyjnym ważeniem na podstawie zgodności międzykanałowej pozwala na lepsze dopasowanie detekcji do specyfiki każdego typu anomalii niż w przypadku jednowymiarowego detektora statystycznego bez mechanizmu komitetowego. Przewaga ta ma być mierzona jako różnica średnich wartości F1-score, przy czym każda ze średnich wyliczana jest z serii powtórzeń eksperymentu, w których zmieniane są ziarna losowości decydujące o losowym wyborze podprzestrzeni oraz o szumie w generowanych sygnałach. Uzyskane wyniki, wraz z oceną rozrzutu między powtórzeniami, stanowią podstawę do weryfikacji postawionej tezy, co zostanie omówione w rozdziale piątym niniejszej pracy.

### 1.3 Zakres i metodologia badań
Eksperymenty opisane w niniejszej pracy prowadzone są wyłącznie na syntetycznych danych telemetrii wielokanałowej, generowanych w ramach projektu i nie korzystających z żadnych zewnętrznych zbiorów danych. Podejście to pozwala na ścisłą kontrolę nad wszystkimi parametrami generowanego sygnału — w szczególności nad liczbą kanałów pomiarowych \ref_ast{academic_blueprint/parameters.py:N_CHANNELS}, długością każdego strumienia czasowego \ref_ast{academic_blueprint/parameters.py:SIGNAL_LENGTH} oraz charakterystyką szumu wkomponowanego w sygnał prawidłowy \ref_ast{academic_blueprint/parameters.py:NOISE_STD}. Syntetyczny charakter danych jest uzasadniony koniecznością zapewnienia pełnej reprodukowalności badań: każdy eksperyment może zostać odtworzony przy tych samych ziarnach losowości, co eliminuje zmienność wynikającą z niedostępności lub niejednakowego dostępu do rzeczywistych danych klinicznych. Dodatkowo, w kontekście wielokanałowej telemetrii fizjologicznej, gdzie zależność między kanałami niesie kluczową informację diagnostyczną, generator syntetyczny został zaprojektowany tak, aby odzwierciedlać struktury korelacyjne występujące w rzeczywistych sygnałach biomedycznych.

Istotną cechą zaprojektowanego zbioru danych jest wstrzykiwanie anomalii o znanym położeniu, co stanowi punkt odniesienia przy ocenie skuteczności detekcji. Anomalie wstrzykiwane są do wybranych fragmentów sygnału w sposób kontrolowany, z zachowaniem dwóch niezależnych wymiarów zróżnicowania. Po pierwsze, uwzględnia się różne typy nieprawidłowości zdefiniowane w zbiorze \ref_ast{academic_blueprint/parameters.py:ANOMALY_TYPES} — od gwałtownych, jednokanałowych skoków wartości (o amplitudzie z zakresu \ref_ast{academic_blueprint/parameters.py:SPIKE_MIN_MAG}–\ref_ast{academic_blueprint/parameters.py:SPIKE_MAX_MAG}) po stopniowe dryfy dotyczące wielu kanałów jednocześnie (o nachyleniu z zakresu \ref_ast{academic_blueprint/parameters.py:DRIFT_MIN_SLOPE}–\ref_ast{academic_blueprint/parameters.py:DRIFT_MAX_SLOPE}), przy kontrolowanym czasie trwania każdej anomalii (od \ref_ast{academic_blueprint/parameters.py:MIN_ANOMALY_DURATION} do \ref_ast{academic_blueprint/parameters.py:MAX_ANOMALY_DURATION} próbek). Po drugie, każdy typ anomalii występuje z kontrolowaną częstością wyrażoną przez zbiór \ref_ast{academic_blueprint/parameters.py:ANOMALY_RATES}, co pozwala na badanie skuteczności detekcji w warunkach zarówno rzadkich, jak i częstych nieprawidłowości. Dodatkowo, w celu symulacji realistycznego scenariusza zanieczyszczenia zbioru treningowego, do danych przeznaczonych do wyznaczenia modelu prawidłowości wprowadzane są anomalie o znanym poziomie skażenia \ref_ast{academic_blueprint/parameters.py:CONTAMINATION_RATE}. Podejście to nawiązuje do problemu zidentyfikowanego w pracach dotyczących odporności detektorów na skażenie danych treningowych \cite{ozbek2026robustness,masakuna2024impact}, jednak w kontekście wielokanałowej telemetrii fizjologicznej nie badanego dotąd systematycznie.

Generowanie danych realizowane jest w dwóch fazach. W fazie pierwszej tworzony jest wielokanałowy sygnał prawidłowy, uwzględniający korelacje międzykanałowe charakterystyczne dla rzeczywistej telemetrii pacjenta. W fazie drugiej do tak wygenerowanego sygnału wstrzykiwane są anomalie, które modyfikują wybrane próbki w wybranych kanałach zgodnie z parametrami typu anomalii i jej położenia. Proporcja próbek sygnału zakwalifikowanych jako artefakty pomiarowe (np. zakłócenia ruchu pacjenta) jest kontrolowana współczynnikiem \ref_ast{academic_blueprint/parameters.py:ARTIFACT_PROPORTION}, co pozwala na badanie odporności detektorów na czynniki zakłócające niebędące anomaliami patologicznymi. Dzięki temu każdy przykład testowy zawiera pełną informację o rzeczywistym położeniu i charakterze każdej anomalii, co umożliwia precyzyjne obliczenie metryk oceny.

Porównanie proponowanego detektora komitetowego z rozwiązaniem bazowym prowadzone jest w ramach powtarzalnego eksperymentu, powtarzanego niezależnie z różnymi ziarnami losowości zdefiniowanymi w zbiorze \ref_ast{academic_blueprint/parameters.py:SEEDS}. Każde powtórzenie różni się losowym podziałem danych na część treningową i testową, losowym wyborem podprzestrzeni kanałów dla poszczególnych podwykładników komitetu oraz losową generacją szumu w sygnałach. Ziarna losowości gwarantują, że wszystkie powtórzenia są w pełni deterministyczne i podlegają dokładnej replikacji. Rozrzut wyników między powtórzeniami pozwala ocenić stabilność każdej z metod oraz zweryfikować, czy obserwowana różnica w skuteczności przekracza naturalną zmienność wynikającą z losowości algorytmu.

Skuteczność obu detektorów — komitetowego i bazowego — mierzona jest za pomocą czterech komplementarnych metryk: F1-score, precision, recall oraz AUC-ROC. Metryką pierwszoplanową jest F1-score, będąca harmoniczną średnią precision i recall, co czyni ją odpowiednią miarą syntetyczną uwzględniającą zarówno dokładność, jak i kompletność detekcji. Metryka precision określa odsetek poprawnie wykrytych anomalii wśród wszystkich zgłoszonych alarmów, natomiast recall mierzy odsetek anomalii prawidłowo wykrytych wśród wszystkich rzeczywistych nieprawidłowości. Czwartą metryką jest AUC-ROC, która opisuje zdolność detektora do rozróżniania anomalii od wzorców prawidłowych na wszystkich możliwych progach decyzyjnych, niezależnie od wybranego progu. Ocena prowadzona jest w trybie punktowym z oknem oceny o szerokości \ref_ast{academic_blueprint/parameters.py:WINDOW_SIZE} próbek, co oznacza, że każda próbka sygnału klasyfikowana jest jako anomalna lub prawidłowa na podstawie wyniku detektora w tym konkretnym punkcie czasowym, przy czym mapowanie wyników ciągłych na etykiety binarne odbywa się zgodnie z procedurą opisaną w \ref_ast{evaluation/metrics.py:labels_to_binary}.

Kryterium sukcesu zaprezentowanej tezy badawczej opiera się na porównaniu średnich wartości F1-score obu detektorów, obliczonych jako średnia po wszystkich powtórzeniach eksperymentu. Przewaga detektora komitetowego nad rozwiązaniem bazowym jest uznawana za istotną, jeśli średnia wartość F1-score detektora komitetowego przewyższa wartość rozwiązania bazowego o wielkość przekraczającą rozrzut wyników między powtórzeniami. Rozrzut ten mierzony jest odchyleniem standardowym wyników F1-score w serii powtórzeń eksperymentu, co stanowi praktyczną miarę zmienności zależnej od ziarna losowości. Takie sformułowanie kryterium jest celowo ostrożne — nie wymaga ono zaawansowanych testów statystycznych, lecz zapewnia, że obserwowana różnica nie jest artefaktem pojedynczego, szczęśliwego podziału danych ani losowego wyboru podprzestrzeni.

Warto nadmienić, że propozycja komitetu losowych podprzestrzeni zakłada budowę zespołu liczącego \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} podwykładników, z których każdy operuje na losowo wybranym podzbiorze kanałów stanowiącym frakcję \ref_ast{academic_blueprint/parameters.py:SUBSPACE_FRACTION} wszystkich kanałów. Rozwiązanie bazowe natomiast opiera się na detektorze statystycznym z progowaniem na podstawie wartości Z, przy czym próg alarmowy wyznaczany jest wartością \ref_ast{academic_blueprint/parameters.py:ZSCORE_THRESHOLD}, a obliczenia statystyk opisowych prowadzone w oknie kroczącym o szerokości \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW} z wykorzystaniem medianowego odchylenia absolutnego skalowanego współczynnikiem \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}. Oba detektory kalibrowane są rangowo przy podziale na \ref_ast{academic_blueprint/parameters.py:RANK_CALIBRATION_BINS} przedziałów rangi, co zapewnia porównywalność wyników przy różnych rozkładach wyników surowych. Dodatkowym parametrem kontrolującym zachowanie mechanizmu ważenia jest dolna granica wagi relacyjnej \ref_ast{academic_blueprint/parameters.py:RELATIONAL_WEIGHT_FLOOR}, która zapobiega całkowitemu wygaszeniu wpływu jakiegokolwiek podwykładnika w przypadku skrajnie niskiej zgodności międzykanałowej. Parametr \ref_ast{academic_blueprint/parameters.py:COHERENCE_POWER} kontroluje z kolei stopień wykładniczego wzmocnienia wag podwykładników w zależności od ich koherencji, a \ref_ast{academic_blueprint/parameters.py:COHERENCE_WEIGHT_FLOOR} stanowi dolną granicę wagi koherencyjnej. Próg decyzyjny dla złączonych wyników komitetu wyznaczany jest wartością \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}.

Przeprowadzenie eksperymentu w sposób powtarzalny i kontrolowany wymaga również zapewnienia spójności implementacyjnej. Cały kod projektowy składa się z małych modułów o jednym zadaniu — od generowania danych syntetycznych, przez implementacje detektorów, po moduły ewaluacyjne — każdy z nich pokryty testami jednostkowymi weryfikującymi poprawność działania na typowych przypadkach brzegowych. Testy te obejmują m.in. situacje graniczne: sygnały stałe (gdzie odchylenie standardowe wynosi zero, co grozi dzieleniem przez zero w obliczeniach robust-z), okna kroczne dłuższe niż dostępna liczba próbek, sekwencje o zerowej wartości MAD oraz puste zbiory anomalii. Takie podejście minimalizuje ryzyko błędów implementacyjnych, które mogłyby wpłynąć na wiarygodność porównania i sfalszować wnioski niniejszej pracy.

### 1.4 Struktura pracy
Niniejsza praca jest zróżnicowana na pięć rozdziałów merytorycznych, rozmieszczonych w sposób odzwierciedlający logiczny tok rozumowania od sformułowania problemu badawczego, przez przegląd stanu wiedzy, po propozycję metody, prezentację wyników eksperymentalnych i wyciągnięcie wniosków. Poniżej charakteryzowana jest zawartość każdego z rozdziałów oraz zależności między nimi.

Rozdział drugi —— *Przegląd metod detekcji anomalii* —— systematyzuje istniejącą wiedzę na temat podejść do detekcji anomalii w szeregach czasowych i w wielokanałowej telemetrii. Przegląd obejmuje cztery główne grupy metod: podejścia oparte na rekonstrukcji (autoenkodery i architektury enkodera-dekodera \cite{malhotra2016lstmbased}), metody statystyczne wykorzystujące statystyki odpornościowe (wartość Z, mediana krocząca, medianowe odchylenie absolutne \cite{seint2026twostage}), podejścia oparte na odległości i sąsiedztwie \cite{naser2024spinex} oraz metody uczenia głębokiego, w tym architektury z elementem przyczynowości \cite{shreekumar2026picvae,lee2026scalerobust}. Każda z tych grup charakteryzowana jest pod względem założeń, wymagań danych oraz znanych ograniczeń — w szczególności wrażliwości na skażenie danych treningowych \cite{ozbek2026robustness,masakuna2024impact,zhang2025encodethende}. Rozdział kończy się identyfikacją luki badawczej dotyczącej braku metody detekcji anomalii dla wielokanałowej telemetrii fizjologicznej, która łączyłaby mechanizm komitetu podprzestrzennego z adaptacyjnym ważeniem opartym na zgodności międzykanałowej, a także prezentacją systemu odniesienia TRACE-C \cite{faucher2026tracec}, którego element statystyczny stanowi punkt wyjścia dla rozwiązania bazowego stosowanego w niniejszej pracy.

Rozdział trzeci —— *Propozycja metody: komitet losowych podprzestrzeni* —— zawiera szczegółowy opis zaproponowanego detektora oraz rozwiązania bazowego, z którym jest porównywany. Opis obejmuje formalną definicję problemu detekcji anomalii w wielokanałowym szeregu czasowym, a następnie przedstawia architekturę komitetu losowych podprzestrzeni w trzech warstwach: (i) generowaniu losowych podprzestrzeni kanałów dla poszczególnych podwykładników, (ii) detekcji wewnątrzpodprzestrzennej opartej na statystyce mediany kroczącej i medianowym odchyleniu absolutnym oraz (iii) adaptacyjnym ważeniu podwykładników na podstawie zgodności wzorca odchylenia międzykanałowego. Kluczowe formuły matematyczne towarzyszące każdemu komponentowi — od definicji statystyki robust-z, przez mechanizm kalibracji rangowej, po wzór na złączony wynik komitetu — zostały wyprowadzone w sposób pozwalający na pełną odtwarzalność implementacji. Rozdział zawiera również diagram architektoniczny ilustrujący przepływ danych między komponentami, a także opis weryfikacji poprawności implementacji za pomocą testów jednostkowych obejmujących przypadki brzegowe.

Rozdział czwarty —— *Eksperymenty i analiza wyników* —— opisuje protokół eksperymentalny oraz prezentuje i analizuje uzyskane wyniki. Protokół obejmuje generowanie syntetycznych danych telemetrii wielokanałowej z wstrzykniętymi anomaliami o znanym położeniu, procedurę podziału danych na zbiór treningowy i testowy, sposób konfigurowania obu detektorów oraz procedurę obliczania metryk oceny (F1-score, precision, recall, AUC-ROC). Wyniki porównawcze zaprezentowane są w postaci tabeli zbiorczej zawierającej średnie wartości metryk wraz z odchyleniami standardowymi liczonymi po wszystkich powtórzeniach eksperymentu, a także w postaci wykresów ilustrujących rozkład wyników i zależności od parametrów. Analiza wyników odnosi się zarówno do ogólnej skuteczności obu detektorów, jak i do zróżnicowania wyników w zależności od typu anomalii oraz poziomu skażenia danych treningowych, z uwzględnieniem rozrzutu wyników między powtórzeniami.

Rozdział piąty —— *Wnioski i kierunki dalszych badań* —— konfrontuje uzyskane wyniki z tezą badawczą sformułowaną w rozdziale pierwszym i odnosi się do zdefiniowanego wcześniej kryterium sukcesu. Rozdział omawia implikacje praktyczne i naukowe wyników, identyfikuje ograniczenia zaproponowanego podejścia — w tym ograniczenia wynikające z syntetycznego charakteru danych, zakresu badanych typów anomalii oraz przyjętych założeń co do rozkładu szumu — oraz formułuje kierunki dalszych badań. Propozycje te obejmują rozszerzenie metody o adaptacyjne dobieranie rozmiaru podprzestrzeni, walidację na rzeczywistych danych klinicznych oraz integrację z systemami wczesnego ostrzegania w środowisku szpitalnym.

Logika wykładu przyjęta w niniejszej pracy jest liniowa i kumulatywna: każdy rozdział buduje na wynikach rozdziału poprzedniego. Rozdział pierwszy dostarcza formulacji problemu i kryterium weryfikacji; rozdział drugi uzasadnia wybór rozwiązania bazowego i identyfikuje lukę, którą wypełnia proponowane rozwiązanie; rozdział trzeci prezentuje metodę odpowiadającą na tę lukę; rozdział czwarty dostarcza dowodów empirycznych; a rozdział piąty ewaluuje te dowody w odniesieniu do postawionej tezy. Dzięki tej strukturze czytelnik może śledzić spójność rozumowania od początkowego założenia do końcowych wniosków, a każda liczba przytoczona w tekście wynika albo z wyników eksperymentu, albo z implementacji opisanej w rozdziale trzecim.

## Rozdział 2: Przegląd metod detekcji anomalii
Detekcja anomalii w szeregach czasowych stanowi jedną z najintensywniej badanych dziedzin analityki danych, ze względu na szeroką skalę zastosowań — od monitorowania systemów przemysłowych, przez wykrywanie nieprawidłowości w telemetrii infrastruktury krytycznej, po supportowanie diagnostyki klinicznej \cite{yuan2022trustworthy}. Wraz z rozwojem technik pozyskiwania danych wzrastało również zainteresowanie metodami zdolnymi do radzenia sobie z charakterystycznymi właściwościami danych operacyjnych: wielokanałowością, zanieczyszczeniem danych treningowych oraz zmiennością rozkładów obserwacji. Niniejszy rozdział systematyzuje istniejące podejścia do detekcji anomalii w szeregach czasowych i telemetrii wielokanałowej, identyfikując mocne strony, ograniczenia oraz luki badawcze, które uzasadniają propozycję metody opisanej w rozdziale trzecim. Rozważania rozpoczyna się od metod statystycznych, stanowiących historycznie pierwsze i wciąż wykorzystywane rozwiązanie bazowe, po czym kolejno omawia techniki uczenia maszynowego, strategie dla danych wielokanałowych, podejścia komitetowe oraz problemy odporności na zanieczyszczenie danych treningowych.

### 2.1 Metody statystyczne detekcji anomalii
Metody statystyczne stanowią najbardziej bezpośredni i interpretowalny zestaw narzędzi do detekcji anomalii. Opierają się na założeniu, że obserwacje nieprawidłowe odchylają się od rozkładu charakteryzującego obserwacje normalne, co pozwala formułować reguły decyzyjne w terminach odległości od centroidu rozkładu lub jego parametrów opisowych. W tej sekcji omawia się trzy główne rodziny podejść statystycznych — detektory oparte na standaryzowanej wartości Z, detektory wykorzystujące medianę bezwzględnego odchylenia (MAD) oraz modele rozkładów normalnych i eliptycznych — a następnie analizuje się ich ograniczenia w kontekście wielokanałowej telemetrii fizjologicznej oraz zanieczyszczonych danych treningowych.

**Detektory oparte na standaryzowanej wartości Z.** Klasyczny detektor oparty na wartości Z (z-score) przypisuje każdej obserwacji $x_i$ w szeregu czasowym score nieprawidłowości równy

\begin{equation}
  Z_i = \frac{x_i - \mu}{\sigma},
\end{equation}

gdzie $\mu$ oznacza średnią arytmetyczną, a $\sigma$ — odchylenie standardowe z tego samego szeregu. Observacja zostaje sklasyfikowana jako nieprawidłowa, jeśli $|Z_i|$ przekracza zadany próg $t$. Metoda ta jest wysoce interpretowalna i obliczeniowo tania, jednak jej skuteczność zależy od założeń co do rozkładu danych. Przede wszystkim zarówno $\mu$, jak i $\sigma$ są wrażliwe na obserwacje odstające: jedna silna nieprawidłowość w próbce potrafi istotnie przesunąć średnią i zawyżyć odchylenie standardowe, co prowadzi do zjawiska maskowania — nieprawidłowości stają się mniej wykrywalne po zakłóceniu estymatorów \cite{yuan2022trustworthy}. Po drugie, w praktyce parametry $\mu$ i $\sigma$ szacuje się z okna kroczącego lub z całej dostępnej próby, co wymaga założenia stacjonarności rozkładu; w telemetrii fizjologicznej, gdzie wartości takie jak tętno czy saturacja tlenu podlegają naturalnym wahaniom rytmicznym i tendencjom długoosiowym, założenie to bywa naruszane. W pracy \cite{seint2026twostage} detektor wartości Z wykorzystano jako jeden z komponentów dwuetapowej kaskady do detekcji anomalii w szeregach czasowych SAR, łącząc test statystyczny z uczeniem maszynowym w celu zrekompensowania wrażliwości pojedynczego score'a statystycznego na zmienność kontekstu. Podejście to pokazuje, że sama wartość Z — mimo prostoty — może stanowić użyteczny komponent złożonego systemu detekcyjnego, lecz nie wystarcza jako samodzielny detektor w środowiskach o niestacjonarnym rozkładzie.

Istotnym ograniczeniem detektora wartości Z w kontekście szeregu czasowych jest konieczność wyboru odpowiedniego okna estymacyjnego. Zbyt wąskie okno prowadzi do niestabilnych estymatorów $\mu$ i $\sigma$, zaś zbyt szerokie — do niezdolności detektora do adaptacji do zmieniających się warunków. W telemetrii fizjologicznej, gdzie stany prawidłowe mogą przechodzić w stany graniczne (np. łagodna tachykardia przechodząca w normalne tętno spoczynkowe), wybór tego parametru ma bezpośredni wpływ na czułość i swoistość detekcji. Dodatkowo, w przypadkowym szeregu czasowym o nieznanej długości korelacji, żadna stała wartość okna nie jest optymalna dla wszystkich fragmentów sygnału.

**Detektory oparte na medianie bezwzględnym odchyleniu (MAD).** Aby ograniczyć wrażliwość estymatorów na obserwacje odstające, zamiast średniej i odchylenia standardowego stosuje się medianę oraz medianę bezwzględnego odchylenia (Median Absolute Deviation), zdefiniowane jako

\begin{equation}
  \text{MAD} = \text{median}_i \left| x_i - \text{median}(x) \right|.
\end{equation}

Estymator odporności MAD ma punkt załamania równy $0{,}5$, co oznacza, że pozostaje stabilny nawet przy zanieczyszczeniu próby w nawet połowę obserwacji nieprawidłowymi. Standaryzowany score nieprawidłowości przyjmuje postać

\begin{equation}
  R_i = \frac{x_i - \text{median}(x)}{1{,}4826 \cdot \text{MAD}},
\end{equation}

w której stała $1{,}4826$ zapewnia spójność estymatora z odchyleniem standardowym rozkładu normalnego. Podejście to stanowi fundament detektora TRACE-C \cite{faucher2026tracec}, w którym residua obliczane jako odchylenie od rolling mediany, skalowane przez MAD, zasilają wiele kanałów analizy okienkowej. Pomimo większej odporności na obserwacje odstające, detektory MAD pozostają jednowymiarowe — analizują każdy kanał osobno — co ogranicza ich zdolność do wykrywania anomalii wielokanałowych, w których pojedyncze kanały mieszczą się w normie, ale współwystępowanie ich odchyleń wskazuje na nieprawidłowość systemową.

Warto nadmienić, że estymator MAD nie jest uniwersalnie spójny dla wszystkich rozkładów. W rozkładach o ciężkich ogonach (np. rozkład Cauchy'ego) stała skalująca $1{,}4826$ nie gwarantuje żądanej odporności score'a. W telemetrii fizjologicznej rozkłady wartości pomiarów bywają asymetryczne i wielomodalne — na przykład częstość oddechowa u pacjentów w stanie podwyższonego stresu może przyjmować rozkład zbliżony do mieszaniny dwóch komponentów — co stanowi dodatkowe utrudnienie przy ustawianiu progu detekcji opartego na rozkładzie odniesienia.

**Modele oparte na rozkładach normalnych i eliptycznych.** W przypadku danych wielowymiarowych rozszerzeniem podejścia statystycznego jest modelowanie rozkładu jako rozkładu normalnego wielowymiarowego $\mathcal{N}(\boldsymbol{\mu}, \boldsymbol{\Sigma})$ lub szerzej — rozkładu eliptycznego. Score nieprawidłowości definiowany jest jako odległość Mahalanobisa:

\begin{equation}
  D_M(\mathbf{x}) = \sqrt{(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1} (\mathbf{x} - \boldsymbol{\mu})}.
\end{equation}

Metoda ta uwzględnia korelacje między kanałami, lecz jej skuteczność zależy od poprawności szacowania macierzy kowariancji $\boldsymbol{\Sigma}$, która jest wysoce wrażliwa na obserwacje odstające i na rozmiar próby w relacji do wymiarowości. W telemetrii o wysokiej wymiarowości (wielu kanałach) szacowanie macierzy kowariancji staje się niestabilne — gdy liczba obserwacji w oknie jest porównywalna z liczbą kanałów — a jej odwrócenie wymaga założeń regularyzacyjnych (np. regularyzacji Shrinkage lub regularyzacji L2), co osłabia interpretowalność podejścia i wprowadza dodatkowe parametry podlegające doborowi. Modele eliptyczne zakładają ponadto symetrię rozkładu wokół centroidu, co w telemetrii fizjologicznej niekoniecznie jest spełnione: rozkład wartości saturacji tlenu u zdrowych osób jest z prawej strony asymetryczny ze względu na fizjologiczną górną granicę nasycenia hemoglobiny.

**Ograniczenia w kontekście wielokanałowym i zanieczyszczonych danych.** Porównanie rozważanych podejść statystycznych przedstawia Tabela~\ref{tab:statistical_methods}.

Tabela: Porównanie metod statystycznych detekcji anomalii {#tab:statistical_methods}
| Metoda | Odporność na obserwacje odstające | Uwzględnienie korelacji | Wymagany rozkład | Ograniczenia wielokanałowe |
|---|---|---|---|---|
| Wartość Z | Niska | Nie | Przybliżony normalny | Brak modelowania współzależności; wrażliwość na outlier-y w oknie |
| MAD / robust-z | Wysoka | Nie | Przybliżony normalny | Jednowymiarowość; brak wykrywania anomalii łącznych |
| Odległość Mahalanobisa | Niska | Tak | Normalny / eliptyczny | Niestabilność $\boldsymbol{\Sigma}$ przy wysokiej wymiarowości |

Wszystkie trzy rodziny metod dzielą wspólną słabość: traktują każdy wektor obserwacji jako pojedynczy punkt w przestrzeni cech lub każdy kanał jako niezależny szereg czasowy, bez mechanizmu adaptacyjnego reagującego na strukturę współzależności między kanałami. W telemetrii fizjologicznej anomalie często manifestują się jako spójne, lecz subtelne przesunięcia w kilku kanałach jednocześnie — scenariusz, w którym jednowymiarowe detektory MAD mogą generować score'y poniżej progu, podczas gdy rozłączne, ale skoordynowane odchylenia są klinicznie istotne. Detektor TRACE-C \cite{faucher2026tracec} adresuje ten problem, włączając kanał kontrastu zależności opartego na kopuli gaussowskiej, jednak w jego architekturze integracja wielu kanałów odbywa się w ramach pojedynczego detektora, bez mechanizmu komitetowego pozwalającego na dynamiczne ważenie podwykładników w zależności od kontekstu.

Kolejnym aspektem jest odporność na zanieczyszczenie danych treningowych. Choć estymatory MAD są teoretycznie odporne na obserwacje odstające w próbce, w praktyce zanieczyszczenie o charakterze systematycznym — serie anomalii o podobnym profilu, grupujące się w czasie lub w konkretnych kanałach — może wyprowadzić estymatory z równowagi. Badania \cite{ozbek2026robustness} nad odpornością detektorów w systemach przemysłowych wykazały, że już przy zanieczyszczeniu danych treningowych w zakresie od \ref_lit{ozbek2026robustness:2} do \ref_lit{ozbek2026robustness:3} obserwacji skuteczność detektorów ulega istotnej degradacji, a zastosowanie \ref_lit{ozbek2026robustness:1} różnorodnych detektorów pozwoliło wykazać, że żadna pojedyncza metoda statystyczna nie gwarantuje odporności we wszystkich strategiach zanieczyszczenia. Wynika z tego, że same metody statystyczne — nawet te oparte na estymatorach odpornych — nie stanowią wystarczającego rozwiązania w scenariuszach, w których dane treningowe mogą zawierać nieoznaczone anomalie, a proporcja skażenia jest nieznana lub zmienna.

Podsumowując rozważania nad metodami statystycznymi, można stwierdzić, że choć stanowią one naturalny punkt odniesienia i komponent wielu złożonych systemów detekcyjnych, ich przydatność w wielokanałowej telemetrii fizjologicznej jest ograniczona z trzech niezależnych powodów: po pierwsze, jednowymiarowy charakter detektorów MAD i wartości Z uniemożliwia wykrywanie anomalii objawiających się wyłącznie jako współwystępowanie subtelnych odchyleń w wielu kanałach; po drugie, modele wielowymiarowe oparte na macierzy kowariancji stają się niestabilne przy rzeczywistej wymiarowości danych; po trzecie, żadna ze statystycznych metod nie gwarantuje odporności na systematyczne zanieczyszczenie danych treningowych. Ograniczenia te motywają przejście do bardziej wyrafinowanych podejść, które zostaną omówione w kolejnych podrozdziałach.

### 2.2 Metody oparte na uczeniu maszynowym
Rozwój technik uczenia maszynowego otworzył drogę do zastosowania modeli zdolnych do automatycznego wyuczania się wzorców prawidłowości z danych bez jawnej specyfikacji reguł decyzyjnych. W kontekście detekcji anomalii w szeregach czasowych metody te dzielą się na dwie główne kategorie: podejścia generatywne, które uczą się rekonstrukcji prawidłowych obserwacji i wykrywają anomalie na podstawie błędu rekonstrukcji, oraz podejścia dyskryminacyjne, które modelują granicę między obserwacjami normalnymi a odstającymi lub wykorzystują strukturę sąsiedztwa do identyfikacji nieprawidłowości. W niniejszej sekcji omawia się autoenkodery i ich wariacje oparte na sieciach rekurencyjnych, metodę Isolation Forest oraz algorytm SPINEX, analizując mocne strony i ograniczenia każdego z podejść w odniesieniu do detekcji anomalii czasowych i wielokanałowej telemetrii.

**Autoenkodery i sieci enkoder–dekoder.** Autoenkodery (*autoencoders*) są sieciami neuronowymi uczącymi się skompresowanej reprezentacji danych wejściowych w postaci ukrytej warstwy latencji, z której dekoder odtwarza oryginalny sygnał. W zadaniu detekcji anomalii model trenowany jest wyłącznie na danych prawidłowych, dzięki czemu uczy reprezentacji wystarczającej do rekonstrukcji typowych wzorców, lecz niezdolnej do odtworzenia nieprawidłowości. Score nieprawidłowości dla obserwacji $\mathbf{x}$ definiowany jest jako błąd rekonstrukcji

\begin{equation}
  s(\mathbf{x}) = \| \mathbf{x} - g(f(\mathbf{x})) \|^2,
\end{equation}

gdzie $f$ oznacza funkcję enkodera mapującą przestrzeń wejściową na przestrzeń latencji, a $g$ — funkcję dekodera odwrotnie mapującą. Observacja zostaje uznana za nieprawidłową, jeśli $s(\mathbf{x})$ przekracza zdefiniowany próg.

Wersja wariacyjna autoenkodera (VAE) uczy się dodatkowo rozkładu prawdopodobieństwa w przestrzeni latencji, co pozwala na bardziej zniuansowaną ocenę nieprawidłowości. Podejście PIC-VAE \cite{shreekumar2026picvae} łączy VAE z modelem przyczynowo–strukturalnym w przestrzeni stanu, umożliwiając fizycznie uzasadnioną detekcję anomalii w telemetrii dronów i siłownikach przemysłowych. Podejście to jednak wymaga znajomości fizyki generującej dane — założenie to nie jest spełnione w przypadku sygnałów fizjologicznych, których generowanie podlega złożonym, nie w pełni znanym mechanizmom biologicznym.

Istotnym ograniczeniem autoencoderów jest wrażliwość na zanieczyszczenie danych treningowych. Reprezentacje wyuczone przez autoenkodery są czułe na obecność anomalii w serii treningowych, co prowadzi do zmniejszonej dokładności detekcji \cite{zhang2025encodethende}. Problem ten jest szczególnie dotkliwy w scenariuszach, w których proporcja anomalii w danych treningowych jest nieznana lub szacowana z błędem. Badania \cite{masakuna2024impact} nad wpływem niedokładnego oszacowania wskaźnika skażenia na niesupervisedową detekcję anomalii wykazały, że modele nie zawsze są negatywnie dotknięte błędnymi informacjami o poziomie kontaminacji na \ref_lit{masakuna2024impact:1} zbiorach referencyjnych, jednak pytanie o odporność pozostaje otwarte w kontekście systematycznego zanieczyszczenia. Zhang i in. \cite{zhang2025encodethende} zaproponowali podejście *encode-then-decompose*, w którym reprezentacja wyuczona na zanieczyszczonych danych jest następnie dekomponowana na komponenty prawidłowe i nieprawidłowe, co pozwala na częściową redukcję wpływu anomalii treningowych — jednak skuteczność tej dekompozycji zależy od założenia o liniowej oddziialności komponentów, co niekoniecznie ma miejsce w telemetrii fizjologicznej.

**EncDec-AD: rekonstrukcja sekwencyjna z LSTM.** Rozszerzeniem koncepcji autoenkodera na szeregi czasowych jest architektura EncDec-AD zaproponowana przez Malhotrę i in. \cite{malhotra2016lstmbased}, wykorzystująca sieci LSTM (*Long Short-Term Memory*) w roli enkodera i dekodera. Model uczy się rekonstrukcji prawidłowego zachowania czasowego, a błąd rekonstrukcji w każdym kroku czasowym stanowi score nieprawidłowości. Kluczową zaletą podejścia jest zdolność do modelowania zależności czasowych o zmiennej długości. Jak wykazano w pracy \cite{malhotra2016lstmbased}, EncDec-AD jest w stanie wykrywać anomalie zarówno w krótkich szeregach czasowych o długości \ref_lit{malhotra2016lstmbased:1}, jak i w długich seriach o długości \ref_lit{malhotra2016lstmbased:2}. Architektura została zwalidowana na trzech publicznie dostępnych seriach czasowych (zapotrzebowanie na energię, statecznik kosmiczny, EKG) oraz dwóch zbiorach danych z rzeczywistych systemów.

Mimo sukcesów EncDec-AD napotyka istotne ograniczenia. Po pierwsze, model zakłada, że szeregi czasowe są w wystarczającym stopniu przewidywalne — w przypadku czynników zewnętrznych lub zmiennych nieuchwyconych przez sensory, szeregi te stają się z istoty nieprzewidywalne, co prowadzi do fałszywie wysokich błędów rekonstrukcji \cite{malhotra2016lstmbased}. Po drugie, architektura enkoder–dekoder traktuje wszystkie kanały jako sklejony wektor wejściowy, bez jawnego mechanizmu modelowania współzależności między kanałami czy rozdzielenia ich na podprzestrzenie. Po trzecie, jak w przypadku wszystkich autoencoderów, reprezentacje wyuczone są wrażliwe na anomalie w danych treningowych \cite{zhang2025encodethende}, co w praktyce telemetrycznej — gdzie pełna pewność co do braku anomalii w danych kalibracyjnych jest nierealistyczna — stanowi poważną wadę.

**Isolation Forest.** Metoda Isolation Forest stanowi representacyjne podejście dyskryminacyjne, które odnosi się do mutacji algorytmu lasów losowych (*Random Forest*) w celu detekcji outlierów. Algorytm buduje komitet drzew losowych, w których każdy punkt danych jest izolowany sekwencją losowych podziałów w przestrzeni cech. Idea ta opiera się na obserwacji, że obserwacje nieprawidłowe — będące rzadkie i odległe od gęstych skupisk — ulegają izolacji przy mniejszej liczbie podziałów niż obserwacje prawidłowe. Score nieprawidłowości dla punktu $\mathbf{x}$ wyraża się średnią ścieżki $c(\mathbf{x})$ w komitecie drzew, znormalizowaną przez średnią ścieżkę w drzewie binarnym wyszukiwania.

Isolation Forest charakteryzuje się niską złożonością obliczeniową — zarówno fazę trenowania, jak i predykcji można zrealizować w czasie liniowym względem liczby obserwacji — co czyni go atrakcyjnym w aplikacjach czasu rzeczywistego. W pracy \cite{harar2019robust} Isolation Forest wykorzystano jako jeden z \ref_lit{harar2019robust:1} klasyfikatorów w zadaniu wykrywania patologii głosu, osiągając F1-score równy \ref_lit{harar2019robust:5} na wyspecjalizowanym zbiorze testowym — wynik ten ustępuje metodom gradient boostingu (\ref_lit{harar2019robust:3}) i głębokiego uczenia (\ref_lit{harar2019robust:4}), lecz plasuje się w konkurencyjnym zakresie. Ograniczeniem Isolation Forest w kontekście szeregów czasowych jest jednak brak mechanizmu modelowania zależności czasowych: algorytm traktuje każdy punkt jako niezależny wektor cech, co wymaga ręcznej inżynierii cech opartej na oknach kroczących lub transformacjach częstotliwościowych. W telemetrii wielokanałowej brak jest ponadto mechanizmu uwzględniającego strukturę współzależności między kanałami — wszystkie wymiary traktowane są jednolicie w procesie podziałów. Choć wewnętrzny mechanizm losowych podziałów w przestrzeni cech można interpretować jako ukrytą formę podprzestrzeni, brak w Isolation Forest jawnego mechanizmu kontrolowania frakcji wymiarów oraz adaptacyjnego przypisywania wag poszczególnym drzewom ogranicza jego stosowalność w scenariuszach wymagających dywersyfikacji podprzestrzennej.

**SPINEX — detekcja oparta na sąsiedztwie.** Algorytm SPINEX (*Similarity-based Predictions with Explainable Neighbors Exploration*) \cite{naser2024spinex} należy do rodziny metod opartych na odległości lub podobieństwie między obserwacjami. Podejście to wykorzystuje eksplorację sąsiedztwa każdego punktu danych w celu oszacowania jego lokalnej gęstości lub odległości od sąsiadów, a następnie przypisania score nieprawidłowości w oparciu o analizę relatywnej pozycji w sąsiedztwie. SPINEX zwalidowano w porównaniu z \ref_lit{naser2024spinex:1} powszechnie stosowanymi algorytmami detekcji anomalii, w tym Isolation Forest, COPOD, Gaussian Mixture Models i wieloma innymi, badając łączną liczbę \ref_lit{naser2024spinex:2} metod referencyjnych. Wyniki wykazały, że SPINEX osiąga przewagę nad wieloma standardowymi algorytmami przy umiarkowanej złożoności obliczeniowej.

Mimo pozytywnych wyników na danych tabelarycznych, podejścia oparte na sąsiedztwie napotykają trudności w zastosowaniu do szeregów czasowych o wysokiej wymiarowości. Po pierwsze, w przestrzeniach o wielu kanałach odległości euklidesowe tracą zdolność do oddawania struktury współzależności, co prowadzi do zjawiska przekleństwa wymiarowości. Po drugie, szereg czasowy wymaga uwzględnienia kolejności obserwacji — standardowe algorytmy sąsiedztwa nie modelują zależności temporalnych między obserwacjami, co wymaga dodatkowego kroku inżynierii cech. SPINEX nie adresuje ponadto problemu odporności na zanieczyszczenie danych treningowych ani nie wykorzystuje strategii podprzestrzennych lub komitetowych.

**Porównanie metod uczenia maszynowego.** Zestawienie omówionych podejść przedstawia Tabela~\ref{tab:ml_methods}.

Tabela: Porównanie metod uczenia maszynowych w detekcji anomalii {#tab:ml_methods}
| Metoda | Typ | Modelowanie zależności czasowych | Obsługa wielu kanałów | Odporność na skażenie | Złożoność |
|---|---|---|---|---|---|
| Autoenkoder / VAE | Generatywna | Ograniczona (zależy od architektury) | Wejście sklejone | Niska | Wysoka |
| EncDec-AD (LSTM) | Generatywna | Tak (rekurencyjna) | Brak jawnego modelu współzależności | Niska | Wysoka |
| Isolation Forest | Dyskryminacyjna | Nie (wymaga inżynierii cech) | Traktowanie jednolite | Średnia | Niska |
| SPINEX | Dyskryminacyjna | Nie (wymaga inżynierii cech) | Traktowanie jednolite | Niska | Umiarkowana |

Analiza porównawcza wskazuje, że żadna z omówionych metod nie łączy jednocześnie zdolności do modelowania zależności temporalnych, jawnego uwzględniania struktury wielokanałowej oraz odporności na zanieczyszczenie danych treningowych. Autoenkodery i EncDec-AD modelują zależności czasowe, lecz ich reprezentacje są wrażliwe na anomalie w danych treningowych i nie rozdzielają jawnie podprzestrzeni kanałowych. Isolation Forest i SPINEX charakteryzują się niską lub umiarkowaną złożonością, ale wymagają zewnętrznej inżynierii cech czasowych i nie adaptują się do zmian w strukturze współzależności między kanałami. Luka ta uzasadnia poszukiwanie podejść komitetowych, które łączą siły wielu prostych detektorów działających na losowych podprzestrzeniach kanałowych, co zostanie omówione w podrozdziale 2.4.

### 2.3 Detekcja anomalii w telemetrii wielokanałowej
Wielokanałowa telemetria — czy to fizjologiczna, przemysłowa, czy infrastrukturalno-sieciowa — różni się zasadniczo od danych jednowymiarowych tym, że każdy kanał niesie odrębną informację o stanie monitorowanego układu, lecz kanały te pozostają skoordynowane funkcjonalnie. Anomalie w takich danych mogą przybierać postać jednokanałową (pojedynczy kanał odchyla się od normy), współwystępującej wielokanałowej (wiele kanałów jednocześnie wykazuje subtelne, ale spójne odchylenia, choć żaden nie przekracza pojedynczego progu), albo zmiany w strukturze zależności między kanałami przy jednoczesnej prawidłowości wartości absolutnych. Wszystkie trzy scenariusze wymagają od detektora zdolności do modelowania współzależności, skalowania odmiennych jednostek pomiarowych oraz odporności na zanieczyszczenie danych treningowych. W niniejszej sekcji omawia się trzy główne podejścia adresujące te wyzwania: detektor TRACE-C \cite{faucher2026tracec}, architekturę STAGER \cite{lee2026scalerobust} oraz metodę RADTD \cite{hu2022robust}, a następnie analizuje się wspólne problemy skalowania i odporności.

**Detektor TRACE-C — kalibracja rangowa i fuzja wielokanałowa.** Metodą, która najmocniej inspiruje niniejszą pracę, jest TRACE-C zaproponowany przez Fauchera \cite{faucher2026tracec}. Architektura tego detektora odpowiada na wyzwanie detekcji anomalii łącznych w telemetrii wielu strumieni, w których pojedyncze kanały mogą mieścić się w znanym zakresie, lecz ich współwystępowanie wskazuje na nieprawidłowość systemową. Pierwszym etapem jest obliczenie residuów: dla każdego kanału wyznaczana się przesuwna mediana i mediana bezwzględnego odchylenia, a residuum stanowi znormalizowane odchylenie obserwacji od mediany okna, skalowane przez stałą robustness. Te residua zasilają następnie trzy kanały analityczne działające w oknach czasowych:

1. **Kanał lokalnej sumy** — znormalizowana suma maksymalna, agregująca odchylenia sąsiednich próbek w czasie, co zwiększa czułość na krótkotrwałe, lecz skoordynowane zdarzenia;
2. **Kanał kontrastu zależności** — oparty na kopuli gaussowskiej, mierzy różnicę w strukturze zależności między parami kanałów pomiędzy oknem analizowanym a oknem referencyjnym;
3. **Kanał temporalny AR(1)** — ocenia odległość standaryzowanego parametru autoregresyjnego rzędu pierwszego od wartości referencyjnych.

Wyniki z trzech kanałów są łączone w złączony score za pomocą mechanizmu ważenia relacyjnego. Kluczową innowacją TRACE-C jest **kalibracja rangowa**: score nieprawidłowości każdego zdarzenia zamieniany jest na rangę względem rozkładu empirycznego z danego reżimu operacyjnego, co pozwala na porównywanie zdarzeń z różnych okien czasowych i różnych kanałów w sposób skalowo-odporny. Detektor jest ściśle priorowy — wszystkie parametry kalibracyjne wyznacza się wyłącznie z danych kalibracyjnych, bez dostępu do danych testowych, co zapewnia audytowalność proceduralną.

TRACE-C zwalidowano na sześciu strumieniach telemetrii sieci elektroenergetycznej Wielkiej Brytanii, z protokołem wielookresowym. Zdarzenie częstotliwościowe z sierpnia zostało sklasyfikowane przez złączony detektor na pozycji \ref_lit{faucher2026tracec:3}, podczas gdy sam kanał temporalny nadał mu pozycję \ref_lit{faucher2026tracec:4}, a metody rekonstrukcyjne — pozycję pierwszą \cite{faucher2026tracec}. Architektura ta ukazuje jednak istotne ograniczenie: mimo wielu kanałów analitycznych, całość stanowi pojedynczy, zintegrowany detektor bez mechanizmu komitetowego — nie ma podwykładników działających na niezależnych podzbiorach kanałów, których wyniki byłyby adaptacyjnie ważone.

**STAGER — uczenie reprezentacji skalowo-odpornych z zależności globalnymi.** Podejście STAGER \cite{lee2026scalerobust} adresuje dwa problemy uczenia reprezentacji w wielowymiarowych szeregach czasowych: konieczność uczenia reprezentacji odpornych na skalę, zdolwych do przechwytywania anomalii na różnych skalach czasowych, oraz konieczność modelowania globalnych zależności międzyseriowych. Architektura STAGER składa się z dwóch modułów:

1. **Skalowo-odporny enkoder czasowy** — buduje \ref_lit{lee2026scalerobust:1} wieloskalowy skierowany acykliczny graf (DAG) czasowy, który uczy się reprezentacji niezależnych od skali sygnału;
2. **Globalnie świadomy enkoder relacyjny** — wprowadza \ref_lit{lee2026scalerobust:2} uczone globalne embeddingi na poziomie serii, co pozwala modelowi na przechwycenie zależności między kanałami o charakterze globalnym.

STAGER przetestowano na trzech rzeczywistych zbiorach danych referencyjnych, osiągając najlepszą średnią rangę wśród dziesięciu ocenianych podejść do detekcji anomalii w wielowymiarowych szeregach czasowych. Podejście to nie wykorzystuje jednak strategii komitetowych ani losowych podprzestrzeni — uczy pojedynczego, globalnego modelu reprezentacji, w którym wszystkie kanały przetwarzane są jednolicie, i nie adresuje problemu odporności na zanieczyszczenie danych treningowych.

**RADTD — odporność na wielość wzorców prawidłowych.** Metoda RADTD \cite{hu2022robust} koncentruje się na problemie, w którym dokładność detekcji jest silnie uzależniona od rozkładu wzorców, istnienia wielu wzorców prawidłowych oraz ustawień parametrów. RADTD została zwalidowana na zbiorach referencyjnych Yahoo oraz w trzech symulacjach inżynierskich typu tunnelling. Mimo terminu „robust" w nazwie, metoda nie wykorzystuje strategii podprzestrzennych ani komitetowych — jej odporność opiera się na modelowaniu wielomodalnego rozkładu wzorców prawidłowych, a nie na dywersyfikacji podwykładników.

**Problemy skalowania i odporności w telemetrii wielokanałowej.** Analiza omówionych metod ujawnia trzy systemowe wyzwania. Po pierwsze, **skalowanie odmiennych kanałów**. Kanały telemetrii fizjologicznej mierzone są w niekompatybilnych jednostkach i charakteryzują się odmiennymi zakresami zmienności. TRACE-C adresuje ten problem pośrednio, poprzez kalibrację rangową, jednak odbywa się ona wewnątrz pojedynczego detektora. STAGER rozwiązuje skalowanie za pomocą wieloskalowych reprezentacji DAG, lecz wymaga trenowania złożonego modelu uczenia głębinowego, co zwiększa wrażliwość na zanieczyszczenie danych treningowych.

Po drugie, **modelowanie współzależności versus dywersyfikacja**. TRACE-C jawnie modeluje zależności między kanałami (kopula gaussowska, złączony score), STAGER uczy globalnych zależności reprezentacyjnych, lecz żadna z tych metod nie rozdziela problemu na niezależne podproblemy detekcji na podzbiorach kanałów. Podejście komitetowe — w którym każdy podwykładnik działa na losowym podzbiorze wymiarów, a ostateczna decyzja zapada na podstawie adaptacyjnego ważenia wyników — pozwala na jednoczesne zachowanie dywersyfikacji i uwzględnienia współzależności. Brak takiego mechanizmu wśród przeanalizowanych metod stanowi lukę badawczą.

Po trzecie, **odporność na zanieczyszczenie danych treningowych**. Jak wykazano w podrozdziale 2.2, modele uczone na danych zawierających anomalie charakteryzują się obniżoną dokładnością detekcji \cite{zhang2025encodethende}. Badania \cite{ozbek2026robustness} potwierdzają degradację tę w systemach przemysłowych. TRACE-C, choć korzysta z odpornych estymatorów do obliczania residuów, łączy wyniki w pojedynczy złączony score, w którym zanieczyszczenie jednego kanału może propagować się na wynik globalny. STAGER i RADTD nie przewidują mechanizmów ograniczających ten efekt.

Zestawienie omówionych podejść przedstawia Tabela~\ref{tab:multi_channel}.

Tabela: Porównanie metod detekcji anomalii w telemetrii wielokanałowej {#tab:multi_channel}
| Metoda | Modelowanie współzależności | Skalowanie kanałów | Komitet / podprzestrzenie | Odporność na skażenie | Dziedzina docelowa |
|---|---|---|---|---|---|
| TRACE-C | Tak (kopula, złączony score) | Kalibracja rangowa | Nie (pojedynczy detektor) | Częściowa (odporne estymatory) | Telemetria sieci energetycznej |
| STAGER | Tak (globalne embeddingi) | DAG wieloskalowy | Nie (model pojedynczy) | Nie | Szeregi czasu wielowymiarowe |
| RADTD | Nie (modelowanie wzorców) | Nie jawne | Nie (pojedynczy detektor) | Częściowa (wielomodalność) | Szeregi czasu ogólnie |

Podsumowując, żadna z przeanalizowanych metod nie łączy jednocześnie: jawnego modelowania współzależności między kanałami, architektury komitetowej z losowymi podprzestrzeniami umożliwiającymi dywersyfikację i adaptacyjne ważenie oraz odporności na zanieczyszczenie danych treningowych. Detektor TRACE-C \cite{faucher2026tracec} stanowi najbliższy punkt odniesienia — łączy odporne estymatory z modelowaniem zależności międzykanałowych i kalibracją rangową — lecz jego pojedyncza, zintegrowana architektura nie pozwala na mechanizm komitetowy, który adaptacyjnie przywiązywałby wagę do różnych podprzestrzeni kanałowych w zależności od kontekstu. Luka ta motywuje propozycję rozszerzenia podejścia TRACE-C o warstwę komitetu losowych podprzestrzeni, opisana w rozdziale trzecim niniejszej pracy.

### 2.4 Komitety i metody podprzestrzenne
Komitety detektorów anomalii — zespoły wielu podstawowych algorytmów detekcyjnych, których wyniki łączone są w jedno orzeczenie decyzyjne — stanowią jedną z najskuteczniejszych strategii radzenia sobie z niejednorodnością danych i niepewnością pojedynczego modelu \cite{yuan2022trustworthy}. Podejścia te wywodzą się z szerszej dziedziny uczenia zespołowego (ensemble learning), w której łączenie wielu klasyfikatorów o różnej bazie decyzyjnej prowadzi do poprawy trafności w stosunku do pojedynczego modelu. W kontekście detekcji anomalii komitety zyskują na znaczeniu zwłaszcza wtedy, gdy żadna pojedyncza metoda nie jest w stanie skutecznie wykrywać wszystkich typów odchyleń, a struktura współzależności między wymiarami danych jest złożona i niestacjonarna. W niniejszym podrozdziale omawia się metody komitetowe i podprzestrzenne — ze szczególnym uwzględnieniem techniki Random Subspace — analizuje się potencjał adaptacyjnego ważenia podwykładników oraz identyfikuje się lukę badawczą w kontekście wielokanałowej telemetrii fizjologicznej.

**Komitety detektorów anomalii.** Podstawowa idea komitetowa polega na zbudowaniu zespołu $M$ detektorów $\{h_1, h_2, \ldots, h_M\}$, z których każdy niezależnie przypisuje obserwacji $\mathbf{x}$ score nieprawidłowości $s_m(\mathbf{x})$. Score łączny $S(\mathbf{x})$ wyznaczany jest następnie funkcją agregacji:

\begin{equation}
  S(\mathbf{x}) = \sum_{m=1}^{M} w_m \, s_m(\mathbf{x}), \quad \sum_{m=1}^{M} w_m = 1,
\end{equation}

gdzie $w_m$ oznacza wagę $m$-tego podwykładnika. Wybór funkcji agregacji oraz sposobu wyznaczenia wag wpływa bezpośrednio na właściwości komitetu — w szczególności na jego odporność na pojedyncze nietrafione detekcje oraz zdolność do wykrywania anomalii słabych sygnałów.

W literaturze detekcji anomalii rozróżnia się dwa główne źródła różnorodności w zespole: (1) różnorodność algorytmiczna, w której każdy podwykładnik wykorzystuje inną rodzinę metod (np. Isolation Forest, autoenkoder, detektor statystyczny), oraz (2) różnorodność representacyjna, w której wszystkie podwykładniki korzystają z tego samego algorytmu, lecz działają na odmiennych podzbiorach cech lub transformacjach danych. Podejście oparte na różnorodności representacyjnej — w którym ten sam detektor jest aplikowany wielokrotnie na losowo wybrane podprzestrzenie wymiarów — stanowi przedmiot dalszych rozważań, ponieważ pozwala na systematyczną eksplorację struktury współzależności między kanałami bez konieczności jawnego modelowania pełnej macierzy kowariancji.

**Technika Random Subspace.** Metoda Random Subspace (losowych podprzestrzeni) została wprowadzona jako strategia budowania zespołów klasyfikatorów opartych na drzewach decyzyjnych, jednak jej zasady znalazły szerokie zastosowanie również w detekcji anomalii. Idea polega na tym, że dla każdego z $M$ podwykładników losowo wybierany jest podzbiór $k$ wymiarów (kanałów) z pełnego zbioru $N$ wymiarów, przy czym $k < N$. Losowanie to jest wykonywane niezależnie dla każdego podwykładnika, co oznacza, że różne podprzestrzenie mogą zawierać część wspólną wymiarów, ale każdy podwykładnik operuje wyłącznie na zredukowanej wymiarowości.

Formalnie, niech $\mathcal{S}_m \subset \{1, 2, \ldots, N\}$, $|\mathcal{S}_m| = k$ oznacza zbiór indeksów kanałów wybranych przez $m$-ty podwykładnik. Wtedy wektor obserwacji ograniczony do podprzestrzeni $m$-tej ma postać $\mathbf{x}_{\mathcal{S}_m} = (x_{j_1}, x_{j_2}, \ldots, x_{j_k})$, gdzie $j_i \in \mathcal{S}_m$. Każdy podwykładnik $h_m$ działa wyłącznie na $\mathbf{x}_{\mathcal{S}_m}$, generując score $s_m(\mathbf{x}_{\mathcal{S}_m})$. Główna zaleta tego podejścia polega na tym, że po pierwsze, różne podprzestrzenie eksponują różne aspekty struktury danych — anomalie widoczne w jednym podzbiorze kanałów mogą być niewidoczne w innym, lecz komitet agregujący wyniki z wielu podprzestrzeni zwiększa prawdopodobieństwo ich wykrycia. Po drugie, operacja na podzbiorze wymiarów redukuje problem przekleństwa wymiarowości, co jest kluczowe wtedy, gdy estymacja parametrów staje się niestabilna przy pełnej wymiarowości. Po trzecie, anomalie obecne w danych treningowych jednego kanału wpływają wyłącznie na podwykładniki, których podprzestrzeń zawiera ten kanał; pozostałe podwykładniki pozostają niezakłócone, co ogranicza propagację skażenia na wynik łączny.

Stosunek $k/N$ — frakcja wymiarów używana przez pojedynczy podwykładnik — stanowi kluczowy parametr techniki. Zbyt duża wartość prowadzi do małej różnorodności między podwykładnikami, zbliżając komitet do pojedynczego detektora; zbyt mała uniemożliwia wykrycie anomalii wielokanałowych, które wymagają jednoczesnej obserwacji kilku kanałów. Optymalny dobór tego parametru zależy od charakteru danych i rozkładu typów anomalii.

**Ensemble Feature Bagging i pokrewne techniki.** Technika Random Subspace jest ściśle spokrewnowana z metodą Feature Bagging, w której każdy podwykładnik trenowany jest na losowo wybranym podzbiorze obserwacji (a nie wymiarów), co pozwala na dodatkowe źródło różnorodności. W praktyce obie techniki mogą być łączone — komitet, w którym zarówno obserwacje, jak i wymiary są losowo podprzestrzeniane, zwiększa dywersyfikację kosztem złożoności obliczeniowej. Podejście Feature Bagging z algorytmem KNN figuruje wśród \ref_lit{naser2024spinex:1} powszechnie stosowanych algorytmów detekcji anomalii porównywanych w pracy \cite{naser2024spinex}, co wskazuje na uznanie techniki baggingu wymiarowego jako standardowego punktu odniesienia w detekcji outlierów. Niemniej podejścia te skoncentrowane są na danych tabelarycznych i nie adresują specyfiki szeregów czasowych ani współzależności temporalnych między kanałami.

W dziedzinie detekcji anomalii w szeregach czasowych techniki podprzestrzenne pozostają stosunkowo słabo zbadane. Większość istniejących rozwiązań — od autoencoderów \cite{zhang2025encodethende} po pojedyncze detektory statystyczne \cite{faucher2026tracec} — traktuje wszystkie kanały jednolicie, bez mechanizmu losowej podprzestrzeni ani adaptacyjnego ważenia podwykładników. Podejścia wykorzystujące Isolation Forest zawierają ukrytą formę podprzestrzeni w postaci losowych podziałów w przestrzeni cech, lecz brak tam jawnego mechanizmu kontrolowania frakcji wymiarów oraz adaptacyjnego przypisywania wag poszczególnym podwykładnikom.

**Adaptacyjne ważenie podwykładników.** Kluczowym ograniczeniem wielu komitetów detektorów jest stosowanie statycznych wag — najczęściej równych — niezależnie od charakteru analizowanych danych. Podejście z adaptacyjnym ważeniem pozwala na dynamiczne przypisanie większej wagi tym podwykładnikom, których podprzestrzenie wykazują wyższą trafność detekcji w danym kontekście. W literaturze rozróżnia się kilka strategii adaptacyjnego ważenia.

W strategii opartej na wydajności walidacyjnej wagi $w_m$ wyznacza się na podstawie wyników każdego podwykładnika na zestawie walidacyjnym; strategia ta wymaga jednak etykietowanych danych, co w zadaniu detekcji anomalii (zwykle bez nadzoru) jest nierealistyczne. W strategii opartej na zgodności (agreement-based weighting) podwykładnikom przyznaje się większą wagę, jeśli ich wyniki zgadzają się z wynikami większości pozostałych podwykładników; technika ta nie wymaga etykiet, lecz może faworyzować konsensus kosztem wykrycia rzadkich anomalii. Trzecia strategia — ważenie na podstawie zgodności międzykanałowej — przyznaje wagę każdego podwykładnika w zależności od stopnia, w którym odchylenia wykryte w jego podprzestrzeni korelują z odchyleniami w pozostałych podprzestrzeniach. Strategia ta wykorzystuje specyfikę danych wielokanałowych, w których prawdziwe anomalie manifestują się jako spójne, ale współwystępujące odchylenia w wielu kanałach jednocześnie.

Trzecia strategia łączy ideę dywersyfikacji podprzestrzennej z mechanizmem wykrywania współzależności między kanałami. W przeciwieństwie do statycznego fused score stosowanego w TRACE-C \cite{faucher2026tracec}, w którym wagi poszczególnych kanałów analitycznych są wyznaczone raz i pozostały stałe, komitet z adaptacyjnym ważeniem międzykanałowym pozwala na kontekstowe przypisanie większej wagi tym podwykładnikom, których podprzestrzenie obsahują kanały aktywnie odchylające się od normy. Istotnym aspektem implementacji komitetu podprzestrzennego jest wybór detektora bazowego stosowanego przez każdy podwykładnik. Detektor ten powinien charakteryzować się odpornością na outlier-y w danych treningowych, niską złożonością obliczeniową umożliwiającą wielokrotne uruchamianie na różnych podprzestrzeniach oraz interpretowalnością wyników w skali pojedynczego kanału. Detektory oparte na medianie bezwzględnym odchyleniu (MAD) spełniają wymóg odporności, lecz ich jednowymiarowość wymaga rozszerzenia o mechanizm agregacji wyników wewnątrz podprzestrzeni. Podejście TRACE-C \cite{faucher2026tracec} łączy residua rolling median/MAD z kalibracją rangową i ważeniem relacyjnym, co czyni je atrakcyjnym punktem wyjścia dla komitetu podprzestrzennego — lecz jego pojedyncza, zintegrowana architektura nie przewiduje podziału na niezależne podprzestrzenie ani mechanizmu adaptacyjnego ważenia.

**Luka badawcza w kontekście telemetrii fizjologicznej.** Analiza istniejących podejść komitetowych i podprzestrzennych ujawnia istotną lukę badawczą w odniesieniu do wielokanałowej telemetrii fizjologicznej. Po pierwsze, żaden z przeanalizowanych w niniejszym rozdziale detektorów — ani TRACE-C \cite{faucher2026tracec}, ani STAGER \cite{lee2026scalerobust}, ani RADTD \cite{hu2022robust} — nie wykorzystuje losowych podprzestrzeni kanałowych jako mechanizmu dywersyfikacji. Po drugie, brak jest rozwiązań, które wykorzystywałyby zgodność międzykanałową jako sygnał do adaptacyjnego ważenia podwykładników — strategia ta pozwalałaby na dynamiczne reagowanie na zmiany w strukturze współzależności między kanałami, co jest szczególnie istotne w telemetrii fizjologicznej, gdzie anomalie mogą obejmować zmienne podzbiory kanałów (tętno, saturacja tlenu, częstotliwość oddechowa) w zależności od ich etiologii. Po trzecie, jak wykazano w podrozdziale 2.3, żadna z istniejących metod nie łączy odporności na zanieczyszczenie danych treningowych z architekturą komitetową umożliwiającą izolację wpływu skażonych kanałów na wynik łączny. Badania \cite{ozbek2026robustness} potwierdzają, że zanieczyszczenie danych treningowych degraduje skuteczność pojedynczych detektorów, co dodatkowo uzasadnia poszukiwanie architektur komitetowych zdolnych do ograniczenia propagacji skażenia.

Zestawienie omówionych podejść komitetowych i podprzestrzennych przedstawia Tabela~\ref{tab:ensemble_methods}.

Tabela: Porównanie podejść komitetowych i podprzestrzennych w detekcji anomalii {#tab:ensemble_methods}
| Podejście | Źródło różnorodności | Sposób ważenia | Odporność na skażenie | Zastosowanie do telemetrii wielokanałowej |
|---|---|---|---|---|
| Feature Bagging | Losowe podzbiory obserwacji | Statyczne (średnia lub mediana) | Niska | Nie (dane tabelaryczne) |
| Random Subspace | Losowe podprzestrzenie wymiarów | Statyczne (średnia lub mediana) | Częściowa | Ograniczone |
| Komitet algorytmiczny | Różne algorytmy detekcji | Statyczne lub walidacyjne | Zależna od składu | Nie badane systematycznie |
| Adaptacyjne ważenie międzykanałowe | Losowe podprzestrzenie i zgodność | Dynamiczne (zgodność międzykanałowa) | Wysoka (izolacja skażenia) | Luka badawcza |

Podsumowując, techniki komitetowe i podprzestrzenne oferują atrakcyjne mechanizmy dywersyfikacji i odporności, jednak żadne z istniejących rozwiązań nie wykorzystuje w pełni potencjału losowych podprzestrzeni kanałowych połączonych z adaptacyjnym ważeniem opartym na zgodności międzykanałowej. Luka ta — obejmująca jednocześnie brak dywersyfikacji podprzestrzennej, brak adaptacyjnego ważenia i brak odporności na skażenie danych treningowych — stanowi punkt wyjścia dla propozycji metody opisanej w rozdziale trzecim niniejszej pracy, w której komitet losowych podprzestrzeni z adaptacyjnym ważeniem zostanie zestawiony z detektorem opartym na wartości Z jako rozwiązaniem bazowym.

### 2.5 Odporność na zanieczyszczenie danych treningowych
Wszystkie dotąd omówione metody detekcji anomalii — statystyczne, oparte na uczeniu maszynowym, wielokanałowe i komitetowe — opierają się na założeniu, że dane treningowe (kalibracyjne, referencyjne) są pozbawione nieprawidłowości lub przynajmniej w stopniu wystarczająco niskim, aby nie zaburzyć wyuczonej reprezentacji prawidłowości. W praktyce telemetrycznej — czy to w systemach przemysłowych \cite{ozbek2026robustness}, w monitorowaniu infrastruktury krytycznej \cite{faucher2026tracec} czy w diagnostyce klinicznej opartej na telemetrii fizjologicznej \cite{zhou2026compact} — założenie to bywa nierealistyczne. Dane kalibracyjne mogą zawierać nieoznaczone anomalie, których obecność jest trudna do wykrycia bez wcześniejszego modelu, a proporcja skażenia rzadko jest znana z dokładnością. W niniejszym podrozdziale analizuje się wpływ zanieczyszczenia danych treningowych na skuteczność detektorów, charakteryzuje strategie zanieczyszczenia oraz przegląda się podejścia mające na celu ograniczenie tego wpływu, identyfikując luki badawcze, które motywują propozycję metody komitetowej w rozdziale trzecim.

**Mechanizmy degradacji skuteczności.** Zanieczyszczenie danych treningowych wpływa na detektory anomalii na kilku wzajemnie powiązanych poziomach, a mechanizm tej degradacji zależy od rodziny metody detekcyjnej. W podejściach statystycznych — wartości Z, MAD, odległości Mahalanobisa — anomalie obecne w próbie kalibracyjnej wypaczają estymatory parametrów rozkładu opisującego obserwacje prawidłowe. Średnia arytmetyczna $\mu$ i odchylenie standardowe $\sigma$ są wrażliwe na nawet pojedyncze obserwacje odstające, co prowadzi do zjawiska maskowania (ang. *masking*): przesunięcie $\mu$ w kierunku anomalii zmniejsza score nieprawidłowości tej anomalii, a zawyżenie $\sigma$ obniża score wszystkich obserwacji, w tym tych, które faktycznie odchylają się od normy. Choć estymatory odpornościowe — mediana i MAD — charakteryzują się punktem załamania równym $0{,}5$, co teoretycznie pozwala im pozostać stabilne przy skażeniu do \ref_lit{ozbek2026robustness:3} obserwacji nieprawidłowych, w praktyce zanieczyszczenie systematyczne — serie anomalii o podobnym profilu, np. powtarzające się epizody arytmii w telemetrii EKG — może wyprowadzić nawet odporny estymator z równowagi, jeśli anomalie nie są rozproszone losowo, lecz grupują się w czasie lub w konkretnych kanałach. W takim scenariuszu lokalna mediana okna kroczącego może zostać przesunięta przez skupisko anomalii, a MAD — zawyżone, co razem prowadzi do systematicznej utraty czułości detektora.

W metodach uczenia maszynowego — autoencoderach, EncDec-AD — degradacja wynika z odmiennego mechanizmu. Model uczy się rekonstrukcji obserwacji z danych treningowych; jeśli dane te zawierają anomalie, reprezentacja ukryta uczy się również wzorców nieprawidłowych, a błąd rekonstrukcji dla prawdziwych anomalii w danych testowych maleje, ponieważ model potrafi je odtworzyć. Zhang i in. \cite{zhang2025encodethende} wykazali, że reprezentacje uczone przez autoenkodery są wrażliwe na obecność anomalii w szeregach treningowych, co prowadzi do systematycznego zmniejszenia dokładności detekcji. Problem ten jest w szczególności dotkliwy w podejściach generatywnych, gdzie model uczy się rozkładu danych treningowego jako modelu prawidłowości — każda nieprawidłowość w danych treningowych poszerza ten rozkład i osłabia granicę decyzyjną między obserwacjami normalnymi a nieprawidłowymi. W konsekwencji detektory generatywne trenowane na zanieczyszczonych danych charakteryzują się podwyższoną liczbą fałszywie negatywnych klasyfikacji, ponieważ anomalie stają się łatwiejsze do zreinterpretowania jako część nauczanego rozkładu.

W podejściach dyskryminacyjnych — Isolation Forest, SPINEX — wpływ zanieczyszczenia jest mniej jednoznaczny. Algorytmy izolacyjne mogą traktować anomalie w danych treningowych jako punkty łatwe do izolacji i budować model, w którym granica między obserwacjami normalnymi a odstającymi zostaje przesunięta, lecz mechanizm losowych podziałów w przestrzeni cech częściowo amortyzuje ten efekt, ponieważ każda ścieżka izolacji zależy od losowego doboru podziałów. Niemniej brak jest systematycznych badań kwantyfikujących skalę tego efektu w kontekście szeregów czasowych o wysokiej wymiarowości kanałowej.

**Charakterystyka strategii zanieczyszczenia.** Skala degradacji skuteczności detektora zależy nie tylko od poziomu skażenia, lecz także od jego charakteru. Ozbek i in. \cite{ozbek2026robustness} zidentyfikowali trzy główne strategie zanieczyszczenia danych treningowych w systemach przemysłowych, badając \ref_lit{ozbek2026robustness:1} niejednorodnych detektorów anomalii na zbiorze referencyjnym SWaT (*Secure Water Treatment*). Po pierwsze, **zanieczyszczenie losowe** (*random injection*) polega na zastąpieniu lub dodaniu losowo wybranych obserwacji obserwacjami o charakterze anomalnym; strategia ta jest najprostsza do zrealizowania i służy jako punkt odniesienia. Po drugie, **zanieczyszczenie skierowane podobieństwem** (*similarity-targeted injection*) wybiera obserwacje, których charakterystyka jest zbliżona do naturalnych odchyleń w danych, co sprawia, że anomalie stają się trudniejsze do odróżnienia od prawidłowych odchyleń i skuteczniej maskują prawdziwe nieprawidłowości. Po trzecie, **zanieczyszczenie szumem cech** (*feature-noise injection*) polega na dodaniu zakłóceń do wybranych wymiarów (kanałów), co symuluje degradację jakości czujników lub zakłócenia electromechaniczne.

Badania \cite{ozbek2026robustness} wykazały, że już przy skażeniu w zakresie od \ref_lit{ozbek2026robustness:2} do \ref_lit{ozbek2026robustness:3} obserwacji skuteczność detektorów ulega istotnej degradacji, a zastosowanie różnorodnych detektorów pozwoliło wykazać, że żadna pojedyncza metoda statystyczna ani uczenia maszynowego nie gwarantuje odporności we wszystkich strategiach zanieczyszczenia. Co istotne, degradacja nie ma charakteru liniowego — niektóre detektory wykazują gwałtowną utratę skuteczności przy pewnych progach skażenia, podczas gdy inne utrzymują stosunkowo stabilne zachowanie, lecz za cenę obniżonej czułości na prawdziwe anomalie w danych czystych. Strategia zanieczyszczenia skierowanego podobieństwem okazała się najbardziej dokuczliwa, ponieważ anomalie wprowadzone do danych treningowych stają się trudne do odróżnienia od naturalnej zmienności sygnału, co skutecznie podważa zdolność detektora do wyznaczenia granicy decyzyjnej.

**Wpływ niedokładnego szacowania wskaźnika skażenia.** Dodatkowym wymiarem problemu jest sytuacja, w której detektor wymaga jawnego parametru opisującego proporcję anomalii w danych — np. w algorytmach półnadzorowanych lub w metodach modelujących rozkład skażenia. Masakuna i in. \cite{masakuna2024impact} zbadali, czy modele uczone w sposób niesupervised są dotknięte niedokładnym oszacowaniem wskaźnika kontaminacji. Badanie na \ref_lit{masakuna2024impact:1} zbiorach referencyjnych wykazało, że modele te nie zawsze są negatywnie dotknięte błędnymi informacjami o poziomie kontaminacji — co oznacza, że pewne strategie estymacji parametru skażenia mogą być odporniejsze, niż sugerowała teoria. Niemniej autorzy nie rozpatrzyli systematycznie wpływu niedokładnego szacowania w kontekście wielokanałowym ani w architekturach komitetowych, gdzie błąd w jednym podwykładniku może propagować się na wynik łączny i skutkować degradacją całej zespołowej decyzji detekcyjnej.

**Podejścia do radzenia sobie z kontaminacją.** W literaturze przedmiotu wykrystalizowały się cztery główne strategie ograniczania wpływu zanieczyszczonych danych treningowych, różniące się zakresem zastosowania i mechanizmem odporności.

Po pierwsze, **odporne estymatory statystyczne**. Zastosowanie mediany zamiast średniej oraz MAD zamiast odchylenia standardowego zwiększa punkt załamania estymatora do $0{,}5$, co teoretycznie pozwala na skuteczne filtrowanie anomalii w próbie. Podejście to zostało zrealizowane w detektorze TRACE-C \cite{faucher2026tracec}, w którym residua obliczane są jako odchylenie od rolling mediany, skalowane przez MAD, a następnie kalibrowane rangowo. Choć estymatory te są teoretycznie odporne, jak wykazano w \cite{ozbek2026robustness}, zanieczyszczenie systematyczne może wyprowadzić je z równowagi, a ponadto jednowymiarowy charakter residuów MAD nie uwzględnia współzależności między kanałami — anomalie wielokanałowe mogą pozostawać niewykrywalne na poziomie pojedynczego kanału, niezależnie od odporności estymatora.

Po drugie, **arytmetyczna lub medialna agregacja wielu detektorów**. Komitet, w którym wyniki wielu detektorów są łączone przez średnią lub medianę, ogranicza wpływ pojedynczego nietrafionego detektora na wynik łączny. Jeśli jeden podwykładnik działa na podprzestrzeni zawierającej skażony kanał, jego score może być zniekształcony, lecz pozostałe podwykładniki — działające na podprzestrzeniach pozbawionych skażenia — dostarczają niewzruszonych ocen. Agregacja medialna jest w szczególności odporna, jeśli ponad połowa podwykładników jest niezaszkodzona. Podejście to łączy się bezpośrednio z techniką Random Subspace omówioną w podrozdziale 2.4, w której losowy podział wymiarów sprawia, że skażenie jednego kanału wpływa wyłącznie na podwykładniki, których podprzestrzeń zawiera ten kanał, podczas gdy pozostałe pozostają niezmienione. Implikacja tego mechanizmu jest istotna: przy dostatecznie dużej liczbie podwykładników i umiarkowanym stężeniu anomalii na kanał, frakcja podwykładników dotkniętych skażeniem pozostaje ograniczona proporcjonalnie do nakładania się losowo wybranych podzbiorów kanałów, co stanowi wbudowaną formę odporności komitetowej.

Po trzecie, **dekompozycja reprezentacji w podejściach autoencoderowych**. Zhang i in. \cite{zhang2025encodethende} zaproponowali podejście *encode-then-decompose*, w którym reprezentacja uczena na zanieczyszczonych danych jest następnie dekomponowana na komponenty prawidłowe i nieprawidłowe, co pozwala na redukcję wpływu anomalii treningowych. Podejście to wymaga jednak dodatkowego kroku dekompozycji, którego skuteczność zależy od założenia, że komponenty prawidłowe i nieprawidłowe są liniowo oddziialne w przestrzeni reprezentacji — założenie to niekoniecznie jest spełnione w telemetrii fizjologicznej, gdzie anomalie mogą mieć charakter nieliniowy i nakładać się na naturalne wzorce prawidłowości, utrudniając ich separację w ukrytej przestrzeni latencji.

Po czwarte, **modelowanie odporności na szum w architekturze modelu**. Lee i in. \cite{lee2022robust} zaproponowali model wielowymiarowych szeregów czasowych odporny na obserwacje odstające, trenowany na zaszumionych danych bez wymagania etykietowanych anomalii. Podejście Brand i in. \cite{brand2026quantuminspi} wykazało z kolei, że sieci QLIF inspirowane kwantowo zachowują \ref_lit{brand2026quantuminspi:1} czystej dokładności pod wpływem perturbacji szumowych, podczas gdy dokładność \ref_lit{brand2026quantuminspi:2}–\ref_lit{brand2026quantuminspi:3} dwunastu klasycznych modeli spada, a score'y QLIF reagują \ref_lit{brand2026quantuminspi:4} słabiej na perturbację niż score'y któregokolwiek modelu kontrolnego. Choć dziedzina aplikacji (fizyka cząstek elementarnych) odbiega od telemetrii fizjologicznej, zasada — że architektura modelu może mieć fundamentalny wpływ na odporność na zanieczyszczenie — ma charakter uniwersalny i przenosi się na inne domeny, w tym na detekcję anomalii w sygnałach medycznych.

Tabela~\ref{tab:contamination_strategies} zestawia omówione strategie pod kątem mechanizmu odporności, zakresu zastosowania i ograniczeń w kontekście wielokanałowej telemetrii fizjologicznej.

Tabela: Porównanie strategii radzenia sobie z zanieczyszczeniem danych treningowych {#tab:contamination_strategies}
| Strategia | Mechanizm odporności | Zakres zastosowania | Ograniczenia |
|---|---|---|---|
| Odporne estymatory (MAD, mediana) | Wysoki punkt załamania estymatora | Dane jednowymiarowe, pojedyncze kanały | Brak modelowania współzależności; wrażliwość na skażenie systematyczne |
| Agregacja komitetowa (mediana, średnia) | Izolacja wpływu poszczególnych podwykładników | Wiele kanałów, dowolna architektura bazowa | Wymaga wystarczająco wielu podwykładników; statyczne wagi nie adaptują się do kontekstu |
| Dekompozycja reprezentacji | Rozdzielenie komponentów prawidłowych i anomalnych w przestrzeni ukrytej | Autoenkodery, dane wielowymiarowe | Założenie liniowej oddziialności; brak gwarancji w kontekście nieliniowym |
| Odporna architektura modelu | Konstrukcja modelu z wbudowaną odpornością | Szereg czasowych, audio, fizyka | Wymaga znajomości dziedziny; ograniczona przenoszalność między domenami |

**Synteza i luki badawcze.** Analiza stanu wiedzy w zakresie odporności na zanieczyszczenie danych treningowych ujawnia trzy luki badawcze istotne dla wielokanałowej telemetrii fizjologicznej. Po pierwsze, żadne z istniejących podejść nie łączy odporności estymatorów statystycznych z architekturą komitetową losowych podprzestrzeni w sposób, który jednocześnie izolowałby wpływ skażonych kanałów na wynik łączny i adaptacyjnie przypisywał wagi podwykładnikom w zależności od kontekstu międzykanałowego. Po drugie, brak jest systematycznych badań nad odpornością komitetów podprzestrzennych na zróżnicowane strategie zanieczyszczenia — losową, skierowaną podobieństwem i szumem cech — w kontekście szeregów czasowych wielokanałowych. Po trzecie, jak wykazano w podrozdziale 2.3, istniejące metody wielokanałowe — TRACE-C \cite{faucher2026tracec}, STAGER \cite{lee2026scalerobust}, RADTD \cite{hu2022robust} — nie przewidują mechanizmów ograniczających propagację skażenia z pojedynczego kanału na wynik globalny, lecz nie adaptują jednocześnie wag podwykładników do lokalnego kontekstu odchylenia.

Podsumowując cały rozdział, przeprowadzony przegląd metod detekcji anomalii dostarcza ram analitycznych dla formułowania.propozycji metody. Metody statystyczne — choć interpretowalne i obliczeniowo oszczędne — są ograniczone przez jednowymiarowość i wrażliwość na zanieczyszczenie systematyczne. Metody uczenia maszynowego modelują złożone zależności, lecz ich reprezentacje są wrażliwe na anomalie treningowe i nie rozdzielicają jawnie podprzestrzeni kanałowych. Podejścia wielokanałowe adresują współzależności, ale nie oferują mechanizmu dywersyfikacji ani adaptacyjnego ważenia. Komitety i techniki podprzestrzenne stanowią atrakcyjną strategię odporności, lecz istniejące realizacje nie łączą losowych podprzestrzeni z ważeniem opartym na zgodności międzykanałowej. Te zidentyfikowane luki — obejmujące jednocześnie brak dywersyfikacji podprzestrzennej, brak adaptacyjnego ważenia i brak pełnej odporności na skażenie danych treningowych — wyznaczają kierunek badań przedstawionych w rozdziale trzecim, w którym komitet losowych podprzestrzeni z adaptacyjnym ważeniem zostanie zestawiony z detektorem opartym na wartości Z jako rozwiązaniem bazowym.

## Rozdział 3: Propozycja metody: komitet losowych podprzestrzeni
Rozdział niniejszy przedstawia proponowane rozwiązanie w zakresie detekcji anomalii w wielokanałowej telemetrii fizjologicznej. Szczegółowo opisano architekturę komitetu losowych podprzestrzeni (sekcja~\ref{sec:architektura}), stanowiącą główną propozycję metody, wraz z podstawowym detektorem podprzestrzennym operującym wewnątrz każdej losowo wybranej podprzestrzeni kanałów (sekcja~\ref{sec:subspace}), mechanizmem adaptacyjnego ważenia podwykładników opartym na zgodności międzykanałowej (sekcja~\ref{sec:wazenie}), rozwiązaniem bazowym — detektorem rank-calibrated relational (sekcja~\ref{sec:baseline}) — oraz procedurą generowania syntetycznych danych egzaminacyjnych z wstrzykniętymi anomaliami o znanym położeniu (sekcja~\ref{sec:dane}). Opis każdego komponentu metody prowadzi od jego konceptii i uzasadnienia, po formalną specyfikację działania, a na końcu omawia aspect implementacyjny w odniesieniu do wykorzystanych narzędzi bibliotecznych.

### 3.1 Architektura komitetu losowych podprzestrzeni
Proponowane podejście do detekcji anomalii w wielokanałowej telemetrii fizjologicznej opiera się na architekturze komitetu (ang.~\textit{ensemble}) złożonego z wielu detektorów podstawowych, z których każdy operuje na losowo wybranym podzbiorze kanałów pomiarowych. Idea ta wywodzi się z metody losowych podprzestrzeni (ang.~\textit{random subspace method}), pierwotnie rozwijanej w kontekście klasyfikacji, a adaptowanej tutaj do problemu detekcji anomalii w sygnałach czasowych o wielu kanałach. Kluczową innowacją w stosunku do klasycznych podejść komitetowych jest wprowadzenie adaptacyjnego mechanizmu ważenia podwykładników, który uwzględnia spójność wyników detekcji między kanałami w ramach każdej podprzestrzeni.\label{sec:architektura}

\subsubsection{Motywacja i konceptia losowego podprzestrzeni}

W typowych systemach monitoringu fizjologicznego dane pochodzą z kilkunastu lub kilkadziesięciu kanałów pomiarowych — od pomiaru elektrokardiografii (EKG), przez tętno, saturację tlenu we krwi, po ciśnienie arterialne. Każdy kanał charakteryzuje się odmiennym wzorcem fizjologicznym, odmiennym szumem pomiarowym i potencjalnie odmiennymi mechanizmami generującymi anomalie. Traktowanie wszystkich kanałów jednolicie — bądź to przez połączenie ich w jeden wektor cech, bądź przez stosowanie niezależnych, niekoordynowanych detektorów — prowadzi do dwóch zasadniczych problemów. Po pierwsze, anomalie o charakterze lokalnym (np.~pojedynczy skok amplitudy na jednym kanale) mogą zostać osłabione przez agregację z kanałami w pełni normalnymi. Po drugie, skażenie danych treningowych (obecność anomalii w zbiorze uczącym) wpływa na jakość dopasowania modelu w sposób niekontrolowany i trudny do zdiagnozowania \cite{ozbek2026robustness}.

Komitet losowych podprzestrzeni rozwiązuje oba problemy poprzez zasadę, w której każdy z podwykładników (ang.~\textit{base estimator}) jest szkolony wyłącznie na losowo wybranym podzbiorze kanałów. Dzięki temu anomalia występująca na pojedynczym kanale może być wykryta przez te podwykładniki, których podprzestrzeń obejmuje właśnie ten kanał, niezależnie od tego, co dzieje się na pozostałych kanałach. Jednocześnie losowy charakter doboru podzbiorów sprawia, że żadna pojedyncza anomalna sekwencja ucząca nie dominuje wszystkich podwykładników — co stanowi wrodzoną ochronę przed propagacją skażenia.

\subsubsection{Budowa komitetu}

Formalnie, niech $\mathbf{X} = (x_1, x_2, \ldots, x_{D})$ oznacza wielokanałowy sygnał telemetryczny, gdzie $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS} jest liczbą kanałów pomiarowych, a każdy kanał $x_d$ jest szeregiem czasowym o długości $T = $ \ref_ast{academic_blueprint/parameters.py:SIGNAL_LENGTH} próbek. Komitet losowych podprzestrzeni składa się z $M = $ \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} podwykładników, przy czym każdy podwykładnik $j \in \{1, \ldots, M\}$ operuje na podzbiorze kanałów $\mathcal{S}_j \subset \{1, \ldots, D\}$ o liczebności
\begin{equation}
|\mathcal{S}_j| = \lfloor D \cdot f \rfloor,
\end{equation}
gdzie $f = $ \ref_ast{academic_blueprint/parameters.py:SUBSPACE_FRACTION} jest frakcją kanałów stanowiącą rozmiar podprzestrzeni. Podzbiory $\mathcal{S}_j$ są wybierane losowo, bez powtórzeń, z rozkładu jednostajnego, przy wykorzystaniu powtarzalnego generatora liczb losowych z jawnie zadanym ziarnem, co zapewnia deterministyczność wyników przy tym samym parametrze losowości.

Każdy podwykładnik jest instancją podstawowego detektora podprzestrzennego (opisanego szczegółowo w sekcji~\ref{sec:subspace}), dopasowanego niezależnie na fragmencie danych treningowych ograniczonym do kanałów z $\mathcal{S}_j$. Niezależność dopasowania jest kluczowa: estymacja parametrów statystycznych (mediana krocząca, odchylenie medianowe) każdego detektora wykorzystuje wyłącznie dane z jego podprzestrzeni, co zapobiega przenikaniu skażenia z kanałów nienależących do $\mathcal{S}_j$. Operacje na macierzach sygnału oraz obliczenia statystyczne (mediana, MAD) realizowane są z wykorzystaniem biblioteki NumPy, która udostępnia wydajne routine do operacji wektorowych i agregacji danych wzdłuż osi czasowej.

\subsubsection{Rola różnorodności podprzestrzeni}

Sprawność komitetu losowych podprzestrzeni zależy od różnorodności (ang.~\textit{diversity}) poszczególnych podwykładników. Różnorodność ta ma dwa wymiary. Po pierwsze, jest to różnorodność podprzestrzeni: dwa podwykładniki szkolone na rozłącznych podzbiorach kanałów obserwują odmienne aspekty sygnału i wykrywają anomalia w odmienny sposób. Po drugie, jest to różnorodność wyników: nawet jeśli dwa podwykładniki dzielą część kanałów, ich statystyczne estymatory (wyznaczone na odrębnych fragmentach danych) generują odmienne rozkłady scored anomii.

Przy wartościach $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS} i $f = $ \ref_ast{academic_blueprint/parameters.py:SUBSPACE_FRACTION}, każdy podwykładnik dysponuje podprzestrzenią obejmującą połowę dostępnych kanałów. Liczba możliwych kombinacji podzbiorów kanałów wynosi $\binom{D}{|\mathcal{S}_j|}$, co zapewnia, że przy $M = $ \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} podwykładnikach pokrycie przestrzeni kanałów jest zaledwie częściowe — jednak losowy charakter doboru sprawia, że każdy kanał jest objęty przez oczekiwane $f \cdot M$ podwykładników. Ta niepełna, lecz statystycznie regularna ochrona stanowi mechanizm odporności: anomalia na pojedynczym kanale jest wykrywana przez część komitetu, ale nie przez wszystkich, co pozwala na selektywne ważenie.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.4cm]
\node[rectangle, draw, minimum width=5.5cm, minimum height=0.7cm] (input) {Wielokanałowy sygnał wejściowy $\mathbf{X}$};
\node[rectangle, draw, below of=input, minimum width=5.5cm, minimum height=0.7cm] (sampling) {Losowy dobór podprzestrzeni $\mathcal{S}_j$};
\node[rectangle, draw, below of=sampling, minimum width=5.5cm, minimum height=0.7cm] (fit) {Niezależne dopasowanie $M$ detektorów};
\node[rectangle, draw, below of=fit, minimum width=5.5cm, minimum height=0.7cm] (predict) {Predykcja scored per podwykładnik};
\node[rectangle, draw, below of=predict, minimum width=5.5cm, minimum height=0.7cm] (weight) {Adaptacyjne ważenie koherencyjne};
\node[rectangle, draw, below of=weight, minimum width=5.5cm, minimum height=0.7cm] (output) {Złączony scored / etykieta binarna};
\draw[-Stealth] (input) -- (sampling);
\draw[-Stealth] (sampling) -- (fit);
\draw[-Stealth] (fit) -- (predict);
\draw[-Stealth] (predict) -- (weight);
\draw[-Stealth] (weight) -- (output);
\end{tikzpicture}
\caption{Przepływ danych przez architekturę komitetu losowych podprzestrzeni: od wejściowego wielokanałowego sygnału telemetrycznego, przez losowy dobór podprzestrzeni i niezależne dopasowanie detektorów podstawowych, po adaptacyjne ważenie koherencyjne i złączony scored.}
\label{fig:pipeline}
\end{figure}

Na Rysunku~\ref{fig:pipeline} zaprezentowano przepływ danych przez architekturę komitetu. Wejściowy wielokanałowy sygnał telemetryczny jest przetwarzany sekwencyjnie przez pięć etapów: losowy dobór podprzestrzeni dla każdego z \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} podwykładników, niezależne dopasowanie detektorów podstawowych na odpowiadających im podzbiorach kanałów, generowanie scored predykcji przez każdy podwykładnik, adaptacyjne ważenie koherencyjne oraz wyznaczenie złączonego scored lub ostatecznej etykiety binarnej. Ten potok zapewnia, że każdy etap jest modularny i podlega odrębnym testom jednostkowym.

\subsubsection{Mechanizm ważenia koherencyjnego}

Kluczowym elementem odróżniającym proponowaną architekturę od klasycznego komitetu jest adaptacyjny mechanizm ważenia podwykładników, szczegółowo opisany w sekcji~\ref{sec:wazenie}. Warto jednak zarysować jego ideę na poziomie architektonicznym. W każdym punkcie czasowym $t$ każdy podwykładnik $j$ generuje scored $s_j(t)$. Zamiast traktować wszystkie podwykładniki równoważnie (jak w zwykłym głosowaniu większościowym), komitet oblicza wagę $w_j(t)$ każdego podwykładnika jako miarę jego zgodności z resztą komitetu w danym punkcie czasowym. Intuicyjnie: jeśli scored danego podwykładnika w punkcie $t$ jest wysoki i większość innych podwykładników również generuje wysokie scored w tym samym punkcie, to waga tego podwykładnika zostaje zwiększona. Odwrotnie — jeśli dany podwykładnik sygnalizuje anomalię w izolacji, jego wkład zostaje stłumiony.

Formalnie, waga podwykładnika $j$ w punkcie czasowym $t$ jest proporcjonalna do potęgi $\gamma$ ułamka podwykładników, których scored w punkcie $t$ jest nie mniejszy od scored podwykładnika $j$:
\begin{equation}
\alpha_j(t) = \frac{1}{M - 1} \left| \left\{ k \neq j : s_k(t) \geq s_j(t) \right\} \right|,
\end{equation}
z wagą ostateczną $w_j(t) = \alpha_j(t)^{\gamma}$, gdzie wykładnik $\gamma$ kontroluje ostrość rozróżnienia między podwykładnikami o wysokiej i niskiej koherencji. Waga jest dodatkowo ograniczona od dołu wartością $\epsilon > 0$, zapobiegając całkowitemu wyeliminowaniu jakiegokolwiek podwykładnika z głosowania. Złączony scored w punkcie $t$ jest ważoną średnią arytmetyczną scored wszystkich podwykładników:
\begin{equation}
S(t) = \sum_{j=1}^{M} w_j(t) \cdot s_j(t), \quad \text{gdzie } w_j(t) = \frac{\tilde{w}_j(t)}{\sum_{k=1}^{M} \tilde{w}_k(t)}.
\end{equation}
Dla predykcji binarnej złączony scored porównywany jest z progiem $\tau = 0{,}5$: etykieta wynosi $1$ (anomaly), gdy $S(t) > \tau$, i $0$ w przeciwnym przypadku.

\subsubsection{Deterministyczność i powtarzalność}

Cały komitet — począwszy od losowego doboru podprzestrzeni, po obliczanie scored i wag — jest w pełni deterministyczny przy danym ziarnie losowości. Poprawność tego rozwiązania została zweryfikowana w ramach testów jednostkowych, które sprawdzają, czy dwa niezależne uruchomienia komitetu z tym samym ziarnem generują identyczne predykcje i identyczne scored. Testy sprawdzają również, że ponowne dopasowanie komitetu (wywołanie procedury dopasowania drugi raz) zastępuje poprzedni stan, co zapewnia brak stanów pośrednich między uruchomieniami. Poprawność predykcji binarnej (wartości należą do zbioru $\{0, 1\}$) oraz scored (wartości nieujemne, typ zmiennoprzecinkowy) jest weryfikowana odrębnie dla każdego komponentu.

Architektura modularna — oddzielenie logiki doboru podprzestrzeni, detekcji podstawowej i ważenia koherencyjnego — wynika z założenia projektowego, zgodnie z którym każdy moduł powinien realizować jedno zadanie i być pokryty samodzielnymi testami jednostkowymi. Testy obejmują m.in.~weryfikację długości zwracanych sekwencji (predykcji i scored), binarności etykiet, nieujemności scored, identyczności wyników przy tym samym ziarnie losowości oraz zachowania przy pustym sygnale wejściowym (zwrócenie pustej listy). Poprawność działania komitetu potwierdzają także testy behawioralne: przy syntetycznym sygnale z wstrzykniętą anomalią średni scored w regionie anomalii przekracza średni scored w regionie normalnym, co stanowi warunek konieczny poprawnej detekcji.

### 3.2 Podstawowy detektor podprzestrzenny (rolling median/MAD)
Niniejsza sekcja przedstawia fundamentalny komponent architektoniczny proponowanej metody — podstawowy detektor podprzestrzenny (ang. \textit{subspace base detector}), będący podstawowym wykładnikiem komitetu losowych podprzestrzeni. Detektor ten operuje na wybranej podprzestrzeni kanałów i realizuje zadanie wyznaczenia scored anomii dla każdego punktu czasowego w oparciu o statystyki odporne na wartości odstające. Jest to kluczowe w kontekście detekcji anomalii w telemetrii fizjologicznej, gdzie obecność szumu pomiarowego oraz samych anomalii w oknie analizy może znacznie zaburzać nieodporne estymatory, takie jak średnia arytmetyczna czy odchylenie standardowe.\label{sec:subspace}

Detektor podstawowy wykorzystuje technikę kroczącej mediana (ang. \textit{rolling median}) w połączeniu z medianowym odchyleniem bezwzględnym (ang. \textit{Median Absolute Deviation, MAD}) do wyznaczenia odpornego scored anomii (ang. \textit{robust z-score}). Podejście to pozwala na adaptacyjne śledzenie zmieniającego się tła sygnału (trendu bazowego) oraz dynamiczne skalowanie residuów, co jest niezbędne w długoterminowych rejestracjach telemetrii, gdzie parametry fizjologiczne ulegają powolnym dryfom.

### Estymacja trendu bazowego w oknie kroczącym

Pierwszym etapem przetwarzania w detektorze podstawowym jest oszacowanie lokalnego poziomu bazowego sygnału. Niech $x_d(t)$ oznacza wartość kanalu $d$ w punkcie czasowym $t$. Dla każdego $t$ definiowane jest okno kroczne $W_t$ obejmujące $L =$ \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW} najbliższych sąsiednich próbek. Trend bazowy $\hat{\mu}_d(t)$ estymowany jest jako mediana wartości w tym oknie:

\begin{equation}
\hat{\mu}_d(t) = \text{median}\left( \{ x_d(k) : k \in W_t \} \right).
\end{equation}

Mediana jest statystyką odporną (ang. \textit{robust statistic}), co oznacza, że jej wartość nie ulega drastycznemu przesunięciu pod wpływem pojedynczych, ekstremalnych wartości odstających (anomalii typu \textit{spike}), które mogą występować w oknie analizy. W przeciwieństwie do średniej, która jest liniowa i silnie wrażliwa na wartości odstające, mediana pozostaje stabilna, o ile więcej niż połowa danych w oknie reprezentuje stan normalny. Pozwala to na skuteczne wyznaczenie „zdrowego" poziomu odniesienia nawet przy umiarkowanym zanieczyszczeniu danych lub silnych zakłóceniach.

W implementacji detektora okno kroczne jest realizowane przy użyciu wydajnych operacji na strukturach danych pozwalających na szybkie wyznaczenie mediany w toku przesyłu danych (streaming). Rozmiar okna $L$ stanowi kluczowy parametr regulujący czułość detektora: zbyt małe okno może prowadzić do nadmiernej wrażliwości na szum, natomiast zbyt duże okno może spowolnić adaptację do rzeczywistych zmian trendu, traktując je jako anomalię.

### Obliczanie residuów i skalowanie MAD

Kolejnym krokiem jest wyznaczenie residuów (ang. \textit{residuals}), czyli odchylenia rzeczywistej wartości sygnału od oszacowanego trendu bazowego. Residuum $r_d(t)$ dla kanalu $d$ w punkcie $t$ definiuje się jako:

\begin{equation}
 r_d(t) = x_d(t) - \hat{\mu}_d(t).
\end{equation}

Residua te informują nas o tym, jak bardzo bieżąca próbka odbiega od lokalnej mediany. Wartość bezwzględna residuum $|r_d(t)|$ jest miarą lokalnej odchyki. Aby znormalizować tę odchykę i pozwolić na porównywanie wyników między różnymi kanałami oraz w czasie, konieczne jest przeskalowanie residuów przez miarę rozrzutu danych.

W klasyce stosuje się odchylenie standardowe, jednak jest ono niewiarygodne w przypadku występowania anomalii w oknie analizy. Dlatego w proponowanym detektorze wykorzystuje się Mediana Odchylenie Bezwzględne (MAD), zdefiniowane dla zbioru residuów w oknie kroczym jako:

\begin{equation}
\text{MAD}_d(t) = \text{median}\left( \{ |r_d(k) - \text{median}(\{r_d(j) : j \in W_t\})| : k \in W_t \} \right).
\end{equation}

W praktyce implementacyjnej, aby uniknąć podwójnego obliczania median (dla trendu i dla rozrzutu residuów względem mediany residuów), często stosuje się uproszczenie, w którym MAD liczone jest bezpośrednio na residuach względem mediany okna. Współczynnik skalujący MAD, zwany stałą konsystencji (ang. \textit{consistency constant}), oznacza się $c_{MAD}$. Stała ta jest dobrana tak, aby estymator MAD był spójnym estymatorem odchylenia standardowego dla rozkładu normalnego i wynosi $c_{MAD} =$ \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}. Stała ta jest odwrotnością kwantyla rzędu 0,75 rozkładu normalnego standardowego i jest stosowana do uzyskania odpornej estymacji odchylenia standardowego $\hat{\sigma}_d(t)$:

\begin{equation}
\hat{\sigma}_d(t) = c_{MAD} \cdot \text{MAD}_d(t).
\end{equation}

Dzięki zastosowaniu czynnika $c_{MAD}$, wielkość $\hat{\sigma}_d(t)$ można interpretować bezpośrednio w jednostkach odchylenia standardowego, co ułatwia kolejne progowanie.

### Wyznaczanie scored robust-z

Ostatecznym etapem przetwarzania wewnątrz pojedynczego kanału jest wyznaczenie scored anomii w postaci odpornego z-score (robust z-score), określonego wzorem:

\begin{equation}
 z_d(t) = \frac{|r_d(t)|}{\hat{\sigma}_d(t) + \epsilon},
\end{equation}

gdzie $\epsilon$ to mała stała dodawana do mianownika w celu zapobieżenia dzieleniu przez zero w przypadkach, gdy rozrzut danych w oknie jest zerowy (np. przy sygnałach stałych lub skwantyzowanych). Scored $z_d(t)$ informuje, o ile odchyleń standardowych bieżąca próbka odbiega od mediany.

Scored $z_d(t)$ jest porównywany z progiem krytycznym $Z_{thr} =$ \ref_ast{academic_blueprint/parameters.py:ZSCORE_THRESHOLD}. Jeśli $z_d(t) > Z_{thr}$, próbka jest uznawana za potencjalną anomalię. Próg ten jest parametrem globalnym, który kontroluje kompromis między czułością (wykrywaniem rzeczywistych anomalii) a precyzją (ograniczeniem liczby fałszywych alarmów wynikających z szumu).

### Agregacja w podprzestrzeni

Ponieważ podstawowy detektor operuje na podprzestrzeni kanałów $\mathcal{S}_j$, generuje on wektor scored $\{z_d(t)\}_{d \in \mathcal{S}_j}$. W celu reprezentacji wyniku jednego podwykładnika (estymatora) dla danego punktu czasowego $t$, stosuje się operację agregacji maksymalnej. Scored podwykładnika $s_j(t)$ jest równy maksymalnemu scored pośród wszystkich kanałów w jego podprzestrzeni:

\begin{equation}
s_j(t) = \max_{d \in \mathcal{S}_j} z_d(t).
\end{equation}

Zastosowanie operatora maksimum wynika z założenia, że anomalia może występować na dowolnym z kanałów w podprzestrzeni, a system monitoringu powinien reagować na najgroźniejszy sygnał. Pozwala to na wykrycie anomalii jednokanałowych, nawet jeśli pozostałe kanały w podprzestrzeni są w pełni normalne.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.2cm, auto]
\node[rectangle, draw, minimum width=5.5cm, minimum height=0.6cm] (signal) {Sygnał kanalu $x_d(t)$ w oknie kroczym $W_t$};
\node[rectangle, draw, below of=signal, minimum width=5.5cm, minimum height=0.6cm] (median) {Mediana krocząca $\hat{\mu}_d(t)$};
\node[rectangle, draw, below of=median, minimum width=5.5cm, minimum height=0.6cm] (residual) {Residuum $r_d(t) = x_d(t) - \hat{\mu}_d(t)$};
\node[rectangle, draw, below of=residual, minimum width=5.5cm, minimum height=0.6cm] (mad) {Skalowane MAD: $\hat{\sigma}_d(t) = c_{MAD} \cdot \text{MAD}_d(t)$};
\node[rectangle, draw, below of=mad, minimum width=5.5cm, minimum height=0.6cm] (score) {Scored robust-z: $z_d(t) = |r_d(t)|\,/\,(\hat{\sigma}_d(t)+\epsilon)$};
\node[rectangle, draw, below of=score, minimum width=5.5cm, minimum height=0.6cm] (aggregate) {Agregacja: $s_j(t) = \max_{d \in \mathcal{S}_j} z_d(t)$};
\draw[-Stealth] (signal) -- (median);
\draw[-Stealth] (median) -- (residual);
\draw[-Stealth] (residual) -- (mad);
\draw[-Stealth] (mad) -- (score);
\draw[-Stealth] (score) -- (aggregate);
\end{tikzpicture}
\caption{Przepływ danych przez pojedynczy kanał w podstawowym detektorze podprzestrzennym: od sygnału wejściowego, przez estymację mediany kroczącej i obliczenie residuów, po skalowanie MAD i finalny scored robust-z oraz agregację w podprzestrzeni.}
\label{fig:base_detector_flow}
\end{figure}

Na Rysunku~\ref{fig:base_detector_flow} zaprezentowano schemat blokowy operacji wykonywanych na pojedynczym kanale w ramach podstawowego detektora. Proces jest sekwencyjny i zależy od historii sygnału w oknie kroczym. Kluczowym elementem jest wyznaczanie mediany (dla poziomu bazowego) oraz skalowanego MAD (dla rozrzutu residuów), co zapewnia odporność całego łańcucha przetwarzania. Ostatni krok — agregacja maksymalna — redukuje wektor scored poszczególnych kanałów podprzestrzeni do pojedynczej wartości scored podwykładnika, wykorzystywanej następnie przez mechanizm ważenia koherencyjnego (sekcja~\ref{sec:wazenie}).

### Weryfikacja poprawności implementacji

Poprawność działania podstawowego detektora podprzestrzennego została zweryfikowana za pomocą zestawu testów jednostkowych, które sprawdzają kluczowe właściwości matematyczne i implementacyjne algorytmu. Testy te obejmują:

1.  **Weryfikacja estymacji mediany**: Sprawdzano, czy dla symetrycznych rozkładów danych mediana krocząca pokrywa się z teoretyczną wartością oczekiwaną oraz czy estymator ten jest odporny na pojedyncze ekstremalne wartości odstające (outliery) w oknie.
2.  **Właściwości statystyczne MAD**: Zweryfikowano, czy skalowany MAD poprawnie estymuje odchylenie standardowe dla danych z rozkładu normalnego oraz czy wartość scaled MAD jest nieujemna.
3.  **Detekcja syntetycznych anomalii**: Uruchamiano detektor na sygnałach z wstrzykniętymi sztucznymi anomaliami (skoki, dryfy) i sprawdzano, czy scored $z_d(t)$ przekracza próg $Z_{thr}$ dokładnie w miejscach wstrzyknięcia anomalii, z tolerancją wynikającą z rozmycia okna kroczego.
4.  **Obsługa przypadków brzegowych**: Testowano zachowanie detektora dla sygnałów stałych (gdzie $\text{MAD} = 0$), sygnałów o długości mniejszej niż okno kroczne oraz dla sygnałów zawierających wyłącznie wartości ujemne lub zerowe.
5.  **Deterministyczność**: Potwierdzono, że przy tych samych danych wejściowych i parametrach detektor zwraca identyczne wyniki, co jest krytyczne dla powtarzalności eksperymentów.

Zastosowane podejście do testowania zapewnia, że implementacja detektora jest wierna założeniom teoretycznym i odporna na numeryczne niuansy wynikające z ograniczonej precyzji obliczeń zmiennoprzecinkowych.

### Estymacja trendu bazowego w oknie kroczącym

Pierwszym etapem przetwarzania w detektorze podstawowym jest oszacowanie lokalnego poziomu bazowego sygnału. Niech $x_d(t)$ oznacza wartość kanalu $d$ w punkcie czasowym $t$. Dla każdego $t$ definiowane jest okno kroczne $W_t$ obejmujące $L$ = \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW} najbliższych sąsiednich próbek (włącznie z bieżącą lub w oparciu o historię, w zależności od implementacji). Trend bazowy $\hat{\mu}_d(t)$ estymowany jest jako mediana wartości w tym oknie:

\begin{equation}
\hat{\mu}_d(t) = \text{median}\left( \{ x_d(k) : k \in W_t \} \right).
\end{equation}

Mediana jest statystyką odporną (ang. \textit{robust statistic}), co oznacza, że jej wartość nie ulega drastycznemu przesunięciu pod wpływem pojedynczych, ekstremalnych wartości odstających (anomalii typu \textit{spike}), które mogą występować w oknie analizy. W przeciwieństwie do średniej, która jest liniowa i silnie wrażliwa na wartości odstające, mediana pozostaje stabilna, o ile więcej niż połowa danych w oknie reprezentuje stan normalny. Pozwala to na skuteczne wyznaczenie „zdrowego” poziomu odniesienia nawet przy umiarkowanym zanieczyszczeniu danych lub silnych zakłóceniach.

W implementacji detektora okno kroczne jest realizowane przy użyciu wydajnych operacji na strukturach danych pozwalających na szybkie wyznaczenie mediany w toku przesyłu danych (streaming). Rozmiar okna $L$ stanowi kluczowy parametr regulujący czułość detektora: zbyt małe okno może prowadzić do nadmiernej wrażliwości na szum, natomiast zbyt duże okno może spowolnić adaptację do rzeczywistych zmian trendu, traktując je jako anomalię.

### Obliczanie residuów i skalowanie MAD

Kolejnym krokiem jest wyznaczenie residuów (ang. \textit{residuals}), czyli odchylenia rzeczywistej wartości sygnału od oszacowanego trendu bazowego. Residuum $r_d(t)$ dla kanalu $d$ w punkcie $t$ definiuje się jako:

\begin{equation}
 r_d(t) = x_d(t) - \hat{\mu}_d(t).
\end{equation}

Residua te informują nas o tym, jak bardzo bieżąca próbka odbiega od lokalnej mediany. Wartość bezwzględna residuum $|r_d(t)|$ jest miarą lokalnej odchyki. Aby znormalizować tę odchykę i pozwolić na porównywanie wyników między różnymi kanałami oraz w czasie, konieczne jest przeskalowanie residuów przez miarę rozrzutu danych.

W klasyce stosuje się odchylenie standardowe, jednak jest ono niewiarygodne w przypadku występowania anomalii w oknie analizy. Dlatego w proponowanym detektorze wykorzystuje się Mediana Odchylenie Bezwzględne (MAD), zdefiniowane dla zbioru residuów w oknie kroczym jako:

\begin{equation}
\text{MAD}_d(t) = \text{median}\left( \{ |r_d(k) - \text{median}(\{r_d(j) : j \in W_t\})| : k \in W_t \} \right).
\end{equation}

W praktyce implementacyjnej, aby uniknąć podwójnego obliczania median (dla trendu i dla rozrzutu residuów względem mediany residuów), często stosuje się uproszczenie, w którym MAD liczone jest bezpośrednio na residuach względem mediany okna. Współczynnik skalujący MAD, zwany stałą konsystencji (ang. \textit{consistency constant}), oznacza się $c_{MAD}$. Stała ta jest dobrana tak, aby estymator MAD był spójnym estymatorem odchylenia standardowego dla rozkładu normalnego i wynosi $c_{MAD} = $ \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}. Stała ta jest odwrotnością kwantyla rzędu 0,75 rozkładu normalnego standardowego i jest stosowana do uzyskania odpornej estymacji odchylenia standardowego $\hat{\sigma}_d(t)$:

\begin{equation}
\hat{\sigma}_d(t) = c_{MAD} \cdot \text{MAD}_d(t).
\end{equation}

Dzięki zastosowaniu czynnika $c_{MAD}$, wielkość $\hat{\sigma}_d(t)$ można interpretować bezpośrednio w jednostkach odchylenia standardowego, co ułatwia kolejne progowanie.

### Wyznaczanie scored robust-z

Ostatecznym etapem przetwarzania wewnątrz pojedynczego kanału jest wyznaczenie scored anomii w postaci odpornego z-score (robust z-score), określonego wzorem:

\begin{equation}
 z_d(t) = \frac{|r_d(t)|}{\hat{\sigma}_d(t) + \epsilon},
\end{equation}

gdzie $\epsilon$ to mała stała dodawana do mianownika w celu zapobieżenia dzieleniu przez zero w przypadkach, gdy rozrzut danych w oknie jest zerowy (np. przy sygnałach stałych lub skwantyzowanych). Scored $z_d(t)$ informuje, o ile odchyleń standardowych bieżąca próbka odbiega od mediany.

Scored $z_d(t)$ jest porównywany z progiem krytycznym $Z_{thr} = $ \ref_ast{academic_blueprint/parameters.py:ZSCORE_THRESHOLD}. Jeśli $z_d(t) > Z_{thr}$, próbka jest uznawana za potencjalną anomalię. Próg ten jest parametrem globalnym, który kontroluje kompromis między czułością (wykrywaniem rzeczywistych anomalii) a precyzją (ograniczeniem liczby fałszywych alarmów wynikających z szumu).

### Agregacja w podprzestrzeni

Ponieważ podstawowy detektor operuje na podprzestrzeni kanałów $\mathcal{S}_j$, generuje on wektor scored $\{z_d(t)\}_{d \in \mathcal{S}_j}$. W celu reprezentacji wyniku jednego podwykładnika (estymatora) dla danego punktu czasowego $t$, stosuje się operację agregacji maksymalnej. Scored podwykładnika $s_j(t)$ jest równy maksymalnemu scored pośród wszystkich kanałów w jego podprzestrzeni:

\begin{equation}
s_j(t) = \max_{d \in \mathcal{S}_j} z_d(t).
\end{equation}

Zastosowanie operatora maksimum wynika z założenia, że anomalia może występować na dowolnym z kanałów w podprzestrzeni, a system monitoringu powinien reagować na najgroźniejszy sygnał. Pozwala to na wykrycie anomalii jednokanałowych, nawet jeśli pozostałe kanały w podprzestrzeni są w pełni normalne.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.2cm, auto]
\node[rectangle, draw, minimum width=5.5cm, minimum height=0.6cm] (signal) {Sygnał kanalu $x_d(t)$ w oknie kroczym $W_t$};
\node[rectangle, draw, below of=signal, minimum width=5.5cm, minimum height=0.6cm] (median) {Mediana krocząca $\hat{\mu}_d(t)$};
\node[rectangle, draw, below of=median, minimum width=5.5cm, minimum height=0.6cm] (residual) {Residuum $r_d(t) = x_d(t) - \hat{\mu}_d(t)$};
\node[rectangle, draw, below of=residual, minimum width=5.5cm, minimum height=0.6cm] (mad) {Skalowane MAD: $\hat{\sigma}_d(t) = c_{MAD} \cdot \text{MAD}_d(t)$};
\node[rectangle, draw, below of=mad, minimum width=5.5cm, minimum height=0.6cm] (score) {Scored robust-z: $z_d(t) = |r_d(t)|\,/\,(\hat{\sigma}_d(t)+\epsilon)$};
\node[rectangle, draw, below of=score, minimum width=5.5cm, minimum height=0.6cm] (aggregate) {Agregacja: $s_j(t) = \max_{d \in \mathcal{S}_j} z_d(t)$};
\draw[-Stealth] (signal) -- (median);
\draw[-Stealth] (median) -- (residual);
\draw[-Stealth] (residual) -- (mad);
\draw[-Stealth] (mad) -- (score);
\draw[-Stealth] (score) -- (aggregate);
\end{tikzpicture}
\caption{Przepływ danych przez pojedynczy kanał w podstawowym detektorze podprzestrzennym: od sygnału wejściowego, przez estymację mediany kroczącej i obliczenie residuów, po skalowanie MAD i finalny scored robust-z oraz agregację w podprzestrzeni.}
\label{fig:base_detector_flow}
\end{figure}

Na Rysunku~\ref{fig:base_detector_flow} zaprezentowano schemat blokowy operacji wykonywanych na pojedynczym kanale w ramach podstawowego detektora. Proces jest sekwencyjny i zależy od historii sygnału w oknie kroczym. Kluczowym elementem jest wyznaczanie mediany (dla poziomu bazowego) oraz skalowanego MAD (dla rozrzutu residuów), co zapewnia odporność całego łańcucha przetwarzania. Ostatni krok — agregacja maksymalna — redukuje wektor scored poszczególnych kanałów podprzestrzeni do pojedynczej wartości scored podwykładnika, wykorzystywanej następnie przez mechanizm ważenia koherencyjnego (sekcja~\ref{sec:wazenie}).

### Weryfikacja poprawności implementacji

Poprawność działania podstawowego detektora podprzestrzennego została zweryfikowana za pomocą zestawu testów jednostkowych, które sprawdzają kluczowe właściwości matematyczne i implementacyjne algorytmu. Testy te obejmują:

1.  **Weryfikacja estymacji mediany**: Sprawdzano, czy dla symetrycznych rozkładów danych mediana krocząca pokrywa się z teoretyczną wartością oczekiwaną oraz czy estymator ten jest odporny na pojedyncze ekstremalne wartości odstające (outliery) w oknie.
2.  **Właściwości statystyczne MAD**: Zweryfikowano, czy skalowany MAD poprawnie estymuje odchylenie standardowe dla danych z rozkładu normalnego oraz czy wartość scaled MAD jest nieujemna.
3.  **Detekcja syntetycznych anomalii**: Uruchamiano detektor na sygnałach z wstrzykniętymi sztucznymi anomaliami (skoki, dryfy) i sprawdzano, czy scored $z_d(t)$ przekracza próg $Z_{thr}$ dokładnie w miejscach wstrzyknięcia anomalii, z tolerancją wynikającą z rozmycia okna kroczego.
4.  **Obsługa przypadków brzegowych**: Testowano zachowanie detektora dla sygnałów stałych (gdzie $\text{MAD} = 0$), sygnałów o długości mniejszej niż okno kroczne oraz dla sygnałów zawierających wyłącznie wartości ujemne lub zerowe.
5.  **Deterministyczność**: Potwierdzono, że przy tych samych danych wejściowych i parametrach detektor zwraca identyczne wyniki, co jest krytyczne dla powtarzalności eksperymentów.

Zastosowane podejście do testowania zapewnia, że implementacja detektora jest wierna założeniom teoretycznym i odporna na numeryczne niuansy wynikające z ograniczonej precyzji obliczeń zmiennoprzecinkowych.

### 3.3 Adaptacyjne ważenie na podstawie zgodności międzykanałowej
Niniejsza sekcja przedstawia mechanizm adaptacyjnego ważenia podwykładników komitetu losowych podprzestrzeni — kluczowy element odróżniający proponowaną architekturę od klasycznych metod głosowania większościowego. Jak zarysowano w sekcji~\ref{sec:architektura}, zamiast traktować wszystkie podwykładniki równoważnie, komitet oblicza dla każdego podwykładnika wagę odzwierciedlającą jego zgodność z konsensusem pozostałych podwykładników w danym punkcie czasowym. Mechanizm ten nazwany został ważeniem koherencyjnym (ang.~\textit{coherence weighting}), ponieważ jego idea wywodzi się z pojęcia koherencji sygnałów — miary stopnia spójności między przebiegami obserwującymi te same zjawiska.\label{sec:wazenie}

### Motywacja ważenia koherencyjnego

Podstawowe uzasadnienie wprowadzenia adaptacyjnego ważenia wynika z obserwacji, że nie wszystkie podwykładniki komitetu są równie wiarygodne w każdym punkcie czasowym. Rozważmy dwa skrajne przypadki. Po pierwsze, gdy anomalia dotyczy kanałów wspólnych dla wielu podprzestrzeni, większość podwykładników generuje podwyższone scoredy w tym samym oknie czasowym — ich scoredy są ze sobą skorelowane, a koherencja między nimi jest wysoka. W takiej sytuacji złączony scored powinien odzwierciedlać uzgodniony konsensus wielu niezależnych obserwatorów. Po drugie, gdy anomalia dotyczy pojedynczego kanału obejmowanego przez stosunkowo niewielki odsetek podprzestrzeni, tylko część podwykładników sygnalizuje nieprawidłowość, podczas gdy pozostałe — widząc wyłącznie kanały normalne — generują niskie scoredy. Złączony scored powinien wtedy odzwierciedlać zdanie mniejszości, lecz nie może ono zostać w pełni stłumione przez głos większości.

Mechanizm ważenia koherencyjnego realizuje kompromis między powyższymi skrajnościami. Podwyższa on wagę podwykładników, których scored zgadza się z rozkładem scoredów pozostałych podwykładników w danym punkcie czasowym, a jednocześnie zmniejsza wagę podwykładników odosobnionych. Dzięki zastosowaniu niezerowego dolnego ograniczenia wag każdy podwykładnik zachowuje minimalny wpływ na wynik złączony, co zapewnia odporność na całkowite zignorowanie anomalii singletonowej.

### Miara koherencji: frakcja dominacji

Formalną miarę koherencji podwykładnika $j$ w punkcie czasowym $t$ definiuje się za pomocą pojęcia frakcji dominacji (ang.~\textit{dominance fraction}). Niech $s_j(t)$ oznacza scored podwykładnika $j$ wygenerowany operatorem agregacji maksymalnej po kanałach z $\mathcal{S}_j$ (zgodnie z sekcją~\ref{sec:subspace}). Frakcja dominacji $\alpha_j(t)$ jest zdefiniowana jako:

\begin{equation}
\alpha_j(t) = \frac{1}{M - 1} \left| \left\{ k \in \{1, \ldots, M\} \setminus \{j\} : s_k(t) \geq s_j(t) \right\} \right|,
\end{equation}

gdzie $M = $ \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} jest liczbą podwykładników w komitecie. Wartość $\alpha_j(t)$ przyjmuje zakres od $0$ do $1$: wartość bliska $1$ oznacza, że niemal wszystkie inne podwykładniki generują scored co najmniej tak wysoki jak podwykładnik $j$, co świadczy o wysokiej koherencji (konsensus); wartość bliska $0$ oznacza, że podwykładnik $j$ generuje scored przewyższający większość pozostałych podwykładników, co może wskazywać na jego odosobnioną czujność.

Zwraca się uwagę, że frakcja dominacji jest miarą porządkową (opartą na rankingu scoredów), a nie na wartościach bezwzględnych. Sprawia to, że mechanizm ważenia jest odporny na przeskalowanie scoredów przez poszczególne detektory — co jest istotne, ponieważ każdy detektor operuje na innej podprzestrzeni kanałów i jego scoredy mogą mieć odmienny rozkład. Pomiar oparty na porządku eliminuje potrzebę dodatkowej normalizacji scoredów przed porównaniem między podwykładnikami.

### Wykładnicze przekształcenie wagi

Aby przekształcić frakcję dominacji w wagę ostateczną, stosuje się potęgowe przekształcenie z wykładnikiem kontrolującym ostrość rozróżnienia:

\begin{equation}
\tilde{w}_j(t) = \alpha_j(t)^{\gamma},
\end{equation}

gdzie wykładnik $\gamma = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_POWER}.
Dla $\gamma > 1$ przekształcenie to nieliniowo wzmacnia różnice między podwykładnikami o wysokiej i niskiej frakcji dominacji: podwykładnik z $\alpha_j(t)$ bliskim $1$ (wysoka koherencja) zachowuje wagę bliską $1$, natomiast podwykładnik z $\alpha_j(t)$ bliskim $0$ otrzymuje wagę znacznie poniżej $1$. Wykładnik $\gamma = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_POWER} assures, że przekształcenie nie jest liniowe, lecz wprowadza wyraźną hierarchię zaufania do bardziej skonsensusowanych podwykładników.

Aby zapobiec całkowitemu wyeliminowaniu jakiegokolwiek podwykładnika z głosu, każda waga jest ograniczona od dołu wartością $\epsilon_w = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_WEIGHT_FLOOR}:

\begin{equation}
\hat{w}_j(t) = \max\!\left( \alpha_j(t)^{\gamma},\; \epsilon_w \right).
\end{equation}

Dolne ograniczenie $\epsilon_w$ pełni podwójną rolę. Po pierwsze, zapobiega sytuacji, w której podwykładnik odosobniony (np.\ jedyny wykrywający anomalię na swoim kanale) zostaje całkowicie wyeliminowany z głosu — co prowadziłoby do fałszywie negatywnej predykcji. Po drugie, gwarantuje, że złączony scored jest zawsze dodatnią kombinacją wypukłą scoredów wszystkich podwykładników, co upraszcza analizę matematyczną zbieżności.

Ostateczne, znormalizowane wagi oblicza się jako:

\begin{equation}
\label{eq:weights}
w_j(t) = \frac{\hat{w}_j(t)}{\displaystyle\sum_{k=1}^{M} \hat{w}_k(t)},
\end{equation}

gdzie mianownik zapewnia, że $\sum_{j=1}^{M} w_j(t) = 1$ dla każdego $t$. Znormalizowane wagi spełniają zatem warunek wypukłej kombinacji, co implikuje, że złączony scored jest ograniczony wartościami minimalnej i maksymalnej scoredów poszczególnych podwykładników:

\begin{equation}
\min_{j} s_j(t) \;\leq\; S(t) = \sum_{j=1}^{M} w_j(t) \cdot s_j(t) \;\leq\; \max_{j} s_j(t).
\end{equation}

Właściwość ta jest istotna z punktu widzenia interpretacji: złączony scored nie przekracza zakresu wartości generowanych przez poszczególne detektory, dzięki czemu zachowuje skalowalność i porównywalność z progiem decyzyjnym zdefiniowanym w sekcji~\ref{sec:subspace}.

### Kompletny potok ważenia koherencyjnego

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.1cm, auto]
\node[rectangle, draw, minimum width=6.0cm, minimum height=0.55cm] (scores) {Scored\,''y podwykładników $s_1(t), \ldots, s_M(t)$};
\node[rectangle, draw, below of=scores, minimum width=6.0cm, minimum height=0.55cm] (frac) {Frakcja dominacji $\alpha_j(t)$};
\node[rectangle, draw, below of=frac, minimum width=6.0cm, minimum height=0.55cm] (power) {Potęgowanie $\tilde{w}_j(t) = \alpha_j(t)^{\gamma}$};
\node[rectangle, draw, below of=power, minimum width=6.0cm, minimum height=0.55cm] (floor) {Dolne ograniczenie $\hat{w}_j(t) = \max(\tilde{w}_j,\;\epsilon_w)$};
\node[rectangle, draw, below of=floor, minimum width=6.0cm, minimum height=0.55cm] (norm) {Normalizacja $w_j(t) = \hat{w}_j(t)\,/\!\sum_k \hat{w}_k(t)$};
\node[rectangle, draw, below of=norm, minimum width=6.0cm, minimum height=0.55cm] (fuse) {Złączony scored $S(t) = \sum_j w_j(t)\,s_j(t)$};
\draw[-Stealth] (scores) -- (frac);
\draw[-Stealth] (frac) -- (power);
\draw[-Stealth] (power) -- (floor);
\draw[-Stealth] (floor) -- (norm);
\draw[-Stealth] (norm) -- (fuse);
\end{tikzpicture}
\caption{Potok obliczania wag koherencyjnych: od scoredów poszczególnych podwykładników, przez wyznaczenie frakcji dominacji, potęgowe przekształcenie, dolne ograniczenie i normalizację, po złączony scored w punkcie czasowym $t$.}
\label{fig:coherence_weighting}
\end{figure}

Na Rysunku~\ref{fig:coherence_weighting} zaprezentowano pełny potok obliczania wag koherencyjnych dla pojedynczego punktu czasowego $t$. Proces rozpoczyna się od pozyskania scoredów wszystkich $M$ podwykładników (krok 1), po którym wyznaczana jest frakcja dominacji każdego z nich względem pozostałych (krok 2). Następnie frakcje poddawane są potęgowemu przekształceniu (krok 3), ograniczeniu od dołu (krok 4) i normalizacji do sumy jedności (krok 5). Ostatnim krokiem jest obliczenie złączonego scored jako ważonej średniej arytmetycznej (krok 6). Każdy z etapów jest modularny i podlega odrębnym testom jednostkowym.

### Weryfikacja poprawności implementacji

Poprawność mechanizmu ważenia koherencyjnego została zweryfikowana zestawem testów jednostkowych, obejmujących następujące właściwości:

\begin{enumerate}
  \item \textbf{Normalizacja wag}: Suma wag wszystkich podwykładników w każdym punkcie czasowym wynosi dokładnie $1$, co jest weryfikowane z tolerancją numeryczną odpowiednią dla reprezentacji zmiennoprzecinkowej.
  \item \textbf{Dolne ograniczenie}: Żadna waga nie spada poniżej wartości $\epsilon_w$, nawet w scenariuszu skrajnym, w którym jeden podwykładnik generuje scored drastycznie przewyższający pozostałe — sytuacja ta jest symulowana na syntetycznych danych wejściowych z celowo odosobnionym scored.
  \item \textbf{Monotoniczność względem koherencji}: Dla dwóch podwykładników o scoredach $s_a(t) > s_b(t)$, frakcja dominacji podwykładnika o niższym scoredzie jest nie mniejsza od frakcji dominacji podwykładnika o wyższym scoredzie, co zapewnia, że mechanizm preferuje podwykładniki skonsensusowane.
  \item \textbf{Degeneracja do głosowania równoważnego}: Przy identycznych scoredach wszystkich podwykładników ($s_j(t) = s$ dla każdego $j$) wagi stają się równe $1/M$, co sprowadza komitet do klasycznego głosowania większościowego — co potwierdza, że mechanizm ważenia stanowi rozszerzenie, a nie zastępstwo podstawowej agregacji.
  \item \textbf{Obsługa przypadku $M = 1$}: Dla komitetu jednoprokładnikowego frakcja dominacji jest zdefiniowana jako $1$ (brak podwykładników do porównania), a złączony scored pokrywa się z scored pojedynczego podwykładnika.
\end{enumerate}

Weryfikacja ta zapewnia, że mechanizm ważenia koherencyjnego zachowuje wszystkie pożądane właściwości matematyczne — w szczególności wypukłość, nieujemność i normalizację — przy jednoczesnym zachowaniu zdolności do adaptacyjnego rozróżniania podwykładników o różnym stopniu zgodności z resztą komitetu.

### Motywacja ważenia koherencyjnego

Podstawowe uzasadnienie wprowadzenia adaptacyjnego ważenia wynika z obserwacji, że w typowym scenariuszu detekcji anomalii nie wszystkie podwykładniki komitetu są równie wiarygodne w każdym punkcie czasowym. Rozważmy dwa skrajne przypadki. Po pierwsze, gdy anomalia dotyczy kanałów wspólnych dla wielu podprzestrzeni, większość podwykładników generuje podwyższone scored w tym samym oknie czasowym — ich scoredy są ze sobą skorelowane, a zgoda (koherencja) między nimi jest wysoka. W takim przypadku wynikiem detekcji należy sterować wiarą w konsensus, a nie pojedynczym głosom. Po drugie, gdy anomalia dotyczy pojedynczego kanału obejmowanego przez niewielki odsetek podprzestrzeni, tylko część podwykładników sygnalizuje nieprawidłowość, podczas gdy pozostałe — widząc wyłącznie normalne kanały — generują niskie scoredy. W tej sytuacji złączony scored powinien odzwierciedlać zdanie mniejszości, lecz nie może ono zostać w pełni stłumione przez głos większości.

Mechanizm ważenia koherencyjnego realizuje kompromis między powyższymi skrajnościami. Podwyższa on wagę podwykładników, których scored zgadza się z ogólnym rozkładem scoredów pozostałych (tj. jest wysoki i większość innych podwykładników również generuje wysokie scoredy), a jednocześnie zmniejsza wagę podwykładników odosobnionych. Dzięki zastosowaniu niezerowego dolnego ograniczenia wag każdy podwykładnik zachowuje minimalny wpływ na wynik złączony, co zapewnia odporność na całkowite zignorowanie anomalii kanalu pojedynczego.

### Miara koherencji: frakcja dominacji

Formalną miarę koherencji podwykładnika $j$ w punkcie czasowym $t$ definiuje się za pomocą pojęcia frakcji dominacji (ang. \textit{dominance fraction}). Niech $s_j(t)$ oznacza scored podwykładnika $j$ wygenerowany operatorem agregacji maksymalnej po kanałach z $\mathcal{S}_j$ (zgodnie z sekcją \ref{sec:subspace}). Frakcja dominacji $\alpha_j(t)$ jest zdefiniowana jako:

\begin{equation}
\alpha_j(t) = \frac{1}{M - 1} \left| \left\{ k \in \{1, \ldots, M\} \setminus \{j\} : s_k(t) \geq s_j(t) \right\} \right|,
\end{equation}


gdzie $M = $ \ref_ast{academic_blueprint/parameters.py:N_ESTIMATORS} jest liczbą podwykładników w komitecie. Wartość $\alpha_j(t)$ przyjmuje zakres od $0$ do $1$: wartość bliska $1$ oznacza, że niemal wszystkie inne podwykładniki generują scored co najmniej tak wysoki jak podwykładnik $j$, co świadczy o wysokiej koherencji (konsensus); wartość bliska $0$ oznacza, że podwykładnik $j$ generuje scored przewyższający większość pozostałych, co może wskazywać na jego odosobnioną czujność.

Zwraca się uwagę, że frakcja dominacji jest miarą porządkową (opartą na rankingu scoredów), a nie na wartościach bezwzględnych. Sprawia to, że mechanizm ważenia jest odporny na przeskalowanie scoredów przez poszczególne detektory — co jest istotne, ponieważ każdy detektor operuje na innej podprzestrzeni kanałów i jego scoredy mogą mieć odmienny rozkład. Pomiar oparty na porządku eliminuje potrzebę dodatkowej normalizacji scoredów przed porównaniem między podwykładnikami.

### Wykładnicze przekształcenie wagi

Aby przekształcić frakcję dominacji w wagę ostateczną, stosuje się potęgowe przekształcenie z parametrem sterującym ostrością rozróżnienia:

\begin{equation}
\tilde{w}_j(t) = \alpha_j(t)^{\gamma},
\end{equation}


gdzie wykładnik $\gamma = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_POWER} kontroluje ostrość rozróżnienia między podwykładnikami o wysokiej i niskiej frakcji dominacji.

### 3.5 Generowanie danych syntetycznych
Ocena proponowanego detektora anomalii oraz rozwiązania bazowego wymaga danych referencyjnych z dokładnie znanym położeniem anomali — etykietami referencyjnego stanu faktycznego (ang.~\textit{ground truth}), pozwalającymi na wiarygodne wyznaczenie miar detekcji. W ramach niniejszej pracy zastosowano podejście oparte na syntetycznych sygnałach telemetrii fizjologicznej, generowanych wewnętrznie i w pełni kontrolowanych pod względem parametrów. Podejście to pozwala na precyzyjne zbadanie wpływu typu anomalii, ich częstotliwości oraz zanieczyszczenia danych treningowych na skuteczność obu metod, czego nie zapewniłyby dane pochodzące z jednego zewnętrznego zbioru pomiarowego. Niniejsza sekcja opisuje model sygnału fizjologicznego, typy i parametry wstrzykiwanych anomalii, procedurę generowania etykiet referencyjnych oraz kontrolę parametrów zapewniającą powtarzalność eksperymentów.\label{sec:dane}

### Model sygnału fizjologicznego

Generowanie wielokanałowego sygnału telemetrii fizjologicznej realizowane jest w sposób dwuetapowy: najpierw tworzony jest czysty (bezanomaliowy) sygnał bazowy, a następnie do tego sygnału wstrzykiwane są anomalie o znanym położeniu i charakterze. Procedura generowania przyjmuje liczbę kanałów $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS}, długość każdego kanału $T = $ \ref_ast{academic_blueprint/parameters.py:SIGNAL_LENGTH} oraz ziarno generatora liczb losowych. Zwracany jest trójka: macierz sygnału o wymiarze $D \times T$, macierz etykiet binarnych true ground truth o identycznym wymiarze oraz rejestr wstrzykniętych anomalii (injection log).

Każdy z $D$ kanałów modeluje osobny wzorzec fizjologiczny, różniący się od pozostałych pod względem parametrów oscylacji. Podstawowym składnikiem jest oscylacja sinusoidalna o indywidualnej częstotliwości, amplitudzie i przesunięciu fazowym dobranym per kanał:
\begin{equation}
x_d^{\text{osc}}(t) = A_d \sin(2\pi f_d t + \phi_d),
\end{equation}
gdzie $A_d$, $f_d$ i $\phi_d$ odpowiadają amplitudzie, częstotliwości i fazie kanału $d$. Parametry te są dobrane tak, aby symulować typowe sygnały rejestrowane w systemach monitoringu parametrów życiowych (ang.~\textit{vital signs}) — od elektrokardiografii (EKG), przez fotografię plerytogramatograficzną (PPG), po oddech. Do oscylacji dodawana jest amplitudowa modulacja (ang.~\textit{amplitude modulation, AM}), modelująca naturalne wahania intensywności sygnału fizjologicznego w czasie — w realnych rejestracjach amplituda EKG czy PPG nie jest stała, lecz podlega powolnym zmianom zależnym od oddechu, pozycji ciała czy stanu hemodynamicznego pacjenta.

Do tak zmodyfikowanego sygnału dodawany jest addytywny szum pomiarowy o rozkładzie normalnym (Gaussa), o odchyleniu standardowym $\sigma_n = $ \ref_ast{academic_blueprint/parameters.py:NOISE_STD}, modelujący niezbywalny charakter szumu akwizycyjnego typowego dla urządzeń medycznych. Wartość $\sigma_n$ dobrana została tak, aby stosunek sygnału do szumu (ang.~\textit{SNR}) odzwierciedlał realistyczne warunki pomiarowe — zbyt wysoki poziom szumu uniemożliwiłby detekcję nawet silnych anomalii, natomiast zbyt niski sztucznie upraszczałby zadanie detekcyjne. Dodatkowo do sygnału weryfikowane są krótkie, nieanomalne artefakty (ang.~\textit{artifacts}), które występują z częstotliwością określoną stałą \ref_ast{academic_blueprint/parameters.py:ARTIFACT_PROPORTION} i nie są oznaczane w etykiecie true ground truth — symulują one sytuację spotykaną w praktyce klinicznej, gdzie krótkotrwałe zakłócenia pomiarowe (np.~poruszenie kabelka elektrody) nie mają charakteru anomalii fizjologicznej pacjenta.

Całkowita postać sygnału na kanale $d$ w punkcie $t$ przed wstrzyknięciem anomalii ma zatem format:
\begin{equation}
x_d^{\text{base}}(t) = A_d(t) \cdot \sin(2\pi f_d t + \phi_d) + n_d(t) + a_d(t),
\end{equation}
gdzie $A_d(t)$ oznacza amplitudę poddaną modulacji, $n_d(t) \sim \mathcal{N}(0, \sigma_n^2)$ — szum gaussowski, a $a_d(t)$ — rzadkie, nieanomalne artefakty. Etykieta true ground truth przyjmuje wartość $0$ dla wszystkich próbek bazowych, które zawierają wyłącznie komponenty normalne (oscylacja, szum, artefakty), tak więc model ten odzwierciedla sytuację, w której sygnał referencyjny jest w pełni „zdrowy" z punktu widzenia detekcji.

### Typy anomalii i ich parametry

W generowanym sygnale rozróżniane są trzy typy anomalii, zdefiniowane zbiorem \ref_ast{academic_blueprint/parameters.py:ANOMALY_TYPES}: \textit{spike} (skok), \textit{drift} (dryf) oraz \textit{dropout} (zanik). Każdy z typów odzwierciedla odmienny mechanizm fizjologicznej nieprawidłowości oraz odmienną trudność detekcyjną dla algorytmu opartego na residuach kroczących. Częstotliwości występowania poszczególnych typów kontrolowane są przez słownik \ref_ast{academic_blueprint/parameters.py:ANOMALY_RATES}, przypisujący każdemu typowi wagę relatywną: typ \textit{spike} ma najwyższą wagę, \textit{drift} — średnią, a \textit{dropout} — najniższą, co odzwierciedla typowy rozkład występowania anomalii w telemetrii Intensywnej Opieki Medycznej (IOM), gdzie skoki są najczęstsze, a pełne zaniki sygnału najrzadsze.

#### Skoki (spike)

Skok polega na nagłym, wysokojamplowym odchyleniu wartości sygnału na wskazanym kanale w obrębie przedziału czasowym $[s, s+\ell)$, gdzie $s$ jest indeksem początku, a $\ell$ długością trwania anomalii. Amplituda skoku jest losowana z przedziału od $A_{\min} = $ \ref_ast{academic_blueprint/parameters.py:SPIKE_MIN_MAG} do $A_{\max} = $ \ref_ast{academic_blueprint/parameters.py:SPIKE_MAX_MAG}, przy czym znak amplitudy (dodatni lub ujemny) ustalany jest losowo. W kontekście fizjologicznym odpowiadają to zjawiskom typu arytmia komorowa (ekstrasystole), nagłemu skurczowi mięśniowemu lub artefaktowi elektrostatycznemu o dużej amplitudzie. Charakteryzują się one bardzo wysokim residuum w punkcie wstrzyknięcia, co czyni je łatwymi do detekcji przez operatory odporne (mediana, MAD), pod warunkiem że okno kroczne jest dostatecznie krótkie, by nie rozmyć jednopunktowego szczytu.

Istotnym elementem modelowania skoku jest jego wpływ na kanały sąsiednie. Analogicznie do zjawisk fizycznych, w których silny impuls elektryczny może indukować zakłócenia w pobliżu rozmieszczonych elektrodach, do kanałów sąsiednich dodawana jest amplituda o wartości mniejszej niż amplituda głównego skoku, skalowana współczynnikiem \ref_ast{academic_blueprint/parameters.py:SPIKE_ADJ_AMPLITUDE}. Etykieta true ground truth obejmuje zatem nie tylko kanał docelowy, ale również kanały sąsiednie, na których amplituda odchylenia jest proporcjonalnie niższa.

#### Dryf (drift)

Dryf to powoli narastające przesunięcie wartości sygnału, modelowane jako rampa liniowa rosnąca w ciągu przedziału $[s, s+\ell)$. Nachylenie rampy jest losowane z przedziału od $\alpha_{\min} = $ \ref_ast{academic_blueprint/parameters.py:DRIFT_MIN_SLOPE} do $\alpha_{\max} = $ \ref_ast{academic_blueprint/parameters.py:DRIFT_MAX_SLOPE}, co oznacza, że w końcowym punkcie anomalii przesunięcie wynosi $\alpha \cdot \ell$ — wartość znacząco przekraczająca poziom szumu $\sigma_n$. Odpowiada on zjawiskom takim jak stopniowa desaturacja tlenu, narastający obrzęk tkanek wpływający na przewodność elektryczną czy powolne odejście od punktu zerowego czujnika. Dryf jest trudniejszy w detekcji niż skok, ponieważ jego amplituda w początkowej fazie jest niska i stopniowo przekracza próg detekcji. Operatory kroczące mogą adaptować się do dryfu, traktując go jako nowy poziom bazowy, jeżeli długość okna jest niewspółmiernie duża do czasu trwania dryfu.

Podobnie jak w przypadku skoku, kanały sąsiednie są objęte efektem dryfu z mniejszą intensywnością — nachylenie rampy na kanałach sąsiednich jest skalowane współczynnikiem \ref_ast{academic_blueprint/parameters.py:DRIFT_ADJ_AMPLITUDE}, co symuluje przeciekanie się efektu pomiarowego między sąsiadującymi elektrodami lub czujnikami.

#### Zanik (dropout)

Zanik oznacza wyzerowanie wartości sygnału na wskazanym kanale przez cały przedział $[s, s+\ell)$. W praktyce odpowiada to oderwaniu elektrody EKG, utracie kontaktu czujnika pulsoksymetrycznego z palcem lub przerwie w przesyłaniu danych telemetrycznych. W odróżnieniu od skoku i dryfu, zanik może dotyczyć wielu kanałów jednocześnie (ang.~\textit{multi-channel dropout}), symulując awarię centralnego urządzenia akwizycyjnego. Sygnał o wartości zerowej generuje ujemne residuum (poniżej mediany), co jest detektowalne przez moduł bezwzględnej wartości residuum, lecz trudniejsze do zdiagnozowania, gdy kanał jest w pełni wyciszony — stała wartość zerowa może być mylona z sygnałem nieaktywnym.

Tabela~\ref{tab:anomaly_params} zbiera kluczowe parametry trzech typów anomalii w syntetycznym modelu.

Tabela: Porównanie parametrów typów anomalii wstrzykiwanych do sygnału syntetycznego {#tab:anomaly_params}

| Parametr | Skok (spike) | Dryf (drift) | Zanik (dropout) |
|---|---|---|---|
| Mechanizm | Impuls o losowanym znaku | Rampa liniowa | Wyzerowanie sygnału |
| Amplituda / nachylenie | $[A_{\min},\; A_{\max}]$ | $[\alpha_{\min},\; \alpha_{\max}]$ | stała wartość $0$ |
| Waga relatywna | najwyższa | średnia | najniższa |
| Wpływ na kanały sąsiednie | tak (skal.~\ref_ast{academic_blueprint/parameters.py:SPIKE_ADJ_AMPLITUDE}) | tak (skal.~\ref_ast{academic_blueprint/parameters.py:DRIFT_ADJ_AMPLITUDE}) | nie |
| Trudność detekcyjna | niska | średnia | wysoka |

### Procedura wstrzykiwania anomalii

Długość każdej anomalii $\ell$ jest losowana z rozkładu jednostajnego z zakresu od $\ell_{\min} = $ \ref_ast{academic_blueprint/parameters.py:MIN_ANOMALY_DURATION} do $\ell_{\max} = $ \ref_ast{academic_blueprint/parameters.py:MAX_ANOMALY_DURATION} próbek. Dolne ograniczenie długości jest uzasadnione wymaganiem, aby przedział anomalii był co najmniej porównywalny z rozmiarem okna kroczącego detektora — w przeciwnym razie anomalia mogłaby zostać w całości pominięta przez okno analizy, co nie odzwierciedlałoby realistycznego scenariusza, w którym anomalie trwają wystarczająco długo, by być zauważalnymi w monitoringu klinicznym. Górne ograniczenie zapobiega natomiast sytuacjom, w których anomalia obejmowałaby nieproporcjonalnie duży fragment sygnału, uniemożliwiając wyznaczenie stabilnych statystyk bazowych.

Proces wstrzykiwania jest realizowany przez dedykowaną procedurę, która przyjmuje macierz sygnału, typ anomalii, indeks początku $s$, długość $\ell$, numer kanału docelowego oraz ziarno losowe. Procedura operuje na głębokiej kopii sygnału, nie mutując oryginału — co gwarantuje możliwość wielokrotnego wstrzykiwania kolejnych anomalii na tej samej bazie. Wstrzyknięte anomalie nie nakładają się na siebie, ponieważ indeksy początku są losowane z zakresu pozwalającego na umieszczenie kolejnych przedziałów bez kolizji. Jeżeli indeks początku razem z długością przekracza długość kanału, anomalia jest przycinana do granicy kanału.

Liczba wstrzykniętych anomalii jest liczona oddzielnie dla każdego typu, proporcjonalnie do wagi relatywnej danego typu ze słownika \ref_ast{academic_blueprint/parameters.py:ANOMALY_RATES} oraz łącznej objętości danych ($D \cdot T$). Oznacza to, że przy tej samej długości sygnału i tej samej liczbie kanałów liczba skoków przewyższa liczbę dryfów, a te z kolei przewyższają liczbę zaników.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.2cm, auto]
\node[rectangle, draw, minimum width=6cm, minimum height=0.55cm] (gen) {Generowanie bazowego sygnału wielokanałowego (oscylacja $+$ AM $+$ szum $+$ artefakty)};
\node[rectangle, draw, below of=gen, minimum width=6cm, minimum height=0.55cm] (params) {Losowanie typu anomalii (wg wag z \ref_ast{academic_blueprint/parameters.py:ANOMALY_RATES}) i długości $\ell \in [\ell_{\min},\; \ell_{\max}]$};
\node[rectangle, draw, below of=params, minimum width=6cm, minimum height=0.55cm] (inject) {Wstrzyknięcie anomalii w losowej pozycji na losowym kanale};
\node[rectangle, draw, below of=inject, minimum width=6cm, minimum height=0.55cm] (labels) {Utworzenie etykiet true ground truth (kanały primary $+$ sąsiednie)};
\node[rectangle, draw, below of=labels, minimum width=6cm, minimum height=0.55cm] (log) {Zapis do rejestru wstrzykniętych anomalii (injection log)};
\draw[-Stealth] (gen) -- (params);
\draw[-Stealth] (params) -- (inject);
\draw[-Stealth] (inject) -- (labels);
\draw[-Stealth] (labels) -- (log);
\end{tikzpicture}
\caption{Potok generowania syntetycznych danych egzaminacyjnych: od wygenerowania bazowego wielokanałowego sygnału fizjologicznego, przez losowy wybór typu i długości anomalii, po wstrzyknięcie, utworzenie etykiet referencyjnych i zapis do rejestru anomalii.}
\label{fig:anomaly_generation}
\end{figure}

Na Rysunku~\ref{fig:anomaly_generation} zaprezentowano potok generowania danych. Proces rozpoczyna się od wygenerowania bazowego, czystego sygnału wielokanałowego (etap 1), po którym następuje iteracyjne losowanie typu anomalii proporcjonalnie do zadanych wag relatywnych (etap 2) i umieszczanie jej w losowej pozycji na losowym kanale (etap 3). Dla każdego wstrzyknięcia tworzone są etykiety binarne true ground truth (etap 4) oraz zapisywany jest wpis w rejestrze anomalii (etap 5), zawierający typ, indeks początku, długość, kanał docelowy oraz pełną listę kanałów objętych daną anomalią.

### Etykiety referencyjne i rejestr anomalii

Macierz etykiet true ground truth $\mathbf{Y} \in \{0, 1\}^{D \times T}$ jest wypełniana wartością $1$ we wszystkich komórkach $(d, t)$, gdzie $d$ należy do listy kanałów objętych daną anomalią, a $t$ mieści się w przedziale $[s, s+\ell)$. Etykieta obejmuje zatem kanał docelowy anomalii oraz — w przypadku skoku i dryfu — kanały sąsiednie, na których amplituda odchylenia jest skalowana współczynnikami \ref_ast{academic_blueprint/parameters.py:SPIKE_ADJ_AMPLITUDE} lub \ref_ast{academic_blueprint/parameters.py:DRIFT_ADJ_AMPLITUDE}. Etykiety te stanowią punkt odniesienia przy obliczaniu metryk detekcji (precyzja, czułość, F1-score, AUC-ROC) opisanych w rozdziale~\ref{ch:experiments}.

Rejestr wstrzykniętych anomalii (injection log) zawiera sekwencję wpisów, z których każdy opisuje jedną anomalię z pełnym kontekstem: typ, indeks początku, długość, główny kanał docelowy oraz pełną listę kanałów objętych anomalią. Rejestr ten umożliwia evaluasi szczegółową per typ anomalii — co jest niezbędne do sprawdzenia, czy proponowany komitet losowych podprzestrzeni wykrywa odmiennie anomalie lokalne (skoki, charakteryzujące się wysokim residuum w jednym punkcie) niż rozległe (zaniki sygnału na wielu kanałach).

### Zanieczyszczenie danych treningowych

Dla symulacji realistycznego scenariusza, w którym fragment danych treningowych zawiera anomalie (skażenie, ang.~\textit{contamination}), stosuje się poziom zanieczyszczenia kontrolowany stałą \ref_ast{academic_blueprint/parameters.py:CONTAMINATION_RATE}. Oznacza to, że ułamek próbek treningowych, na których wyuczane są oba porównywane detektory, zawiera anomalie o znanym położeniu. Pozwala to zbadać kluczowy wymiar odporności obu metod — czy komitet losowych podprzestrzeni, dzięki losowemu doborowi podprzestrzeni kanałów i mechanizmowi ważenia koherencyjnego, jest w stanie zachować wysoką skuteczność detekcji pomimo obecności anomalii w danych uczących.

Procedura podziału danych na zbiór treningowy i testowy jest deterministyczna: przy tym samym ziarnie losowości zawsze ten sam fragment sygnału jest przydzielany do danych treningowych, a pozostały stanowi dane testowe. Ziarno to jest jednocześnie używane do losowego doboru podprzestrzeni w komitecie, co pozwala na kontrolowanie wpływu pojedynczych komponentów losowych na ostateczny wynik. Testy jednostkowe weryfikują poprawność tej procedury — sprawdzają m.in.~czy zbiory treningowy i testowy są rozłączne, czy suma ich liczebności odpowiada całkowitej długości sygnału oraz czy przy różnych ziarnach podział ulega zmianie.

### Kontrola parametrów i powtarzalność eksperymentów

Wszystkie parametry generowania danych — od liczby kanałów i długości sygnału, po zakresy amplitud anomalii, poziomy zanieczyszczenia i proporcje artefaktów — zdefiniowane są w jednym centralnym module parametrów, co zapewnia spójność między generowaniem danych a konfiguracją detektorów. Eksperymenty powtarzane są \ref_ast{academic_blueprint/parameters.py:N_REPETITIONS} razy, przy czym każde powtórzenie używa innego ziarna losowego z listy \ref_ast{academic_blueprint/parameters.py:SEEDS}. Dzięki temu możliwe jest oszacowanie rozrzutu (ang.~\textit{variance}) wyników między powtórzeniami, co jest kluczowe dla weryfikacji tezy badawczej — istotność przewagi proponowanej metody nad rozwiązaniem bazowym jest oceniana na podstawie rozkładu wyników w kolejnych powtórzeniach, a nie pojedynczego pomiaru.

Poprawność generowania danych weryfikowana jest zestawem testów jednostkowych, które sprawdzają następujące właściwości: (1) zwracana macierz sygnału ma dokładnie wymiar $D \times T$ oraz zawiera wyłącznie wartości liczb zmiennoprzecinkowych; (2) macierz etykiet true ground truth jest binarna i zawiera co najmniej jedną anomalię (przy domyślnych parametrach); (3) rejestr wstrzykniętych anomalii zawiera poprawne wpisy z nieujemnymi indeksami początku i długościami mieszczącymi się w granicach sygnału; (4) przy tym samym ziarnie losowym generowany jest identyczny sygnał i identyczne etykiety; (5) dla nieprawidłowych parametrów (ujemna liczba kanałów, zerowa długość) podnoszony jest wyjątek \textit{ValueError}, co zapobiega cichemu generowaniu niepoprawnych danych.

### Model sygnału fizjologicznego

Generowanie sygnału realizowane jest przez funkcję \ref_ast{data/synthetic_telemetry.py:generate_signal}, która przyjmuje liczbę kanałów $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS}, długość każdego kanału $T = $ \ref_ast{academic_blueprint/parameters.py:SIGNAL_LENGTH} oraz ziarno generatora liczb losowych. Zwracana jest trójka: (1) macierz sygnału o wymiarze $D \times T$, (2) macierz etykiet binarnych true ground truth o identycznym wymiarze oraz (3) rejestr wstrzykniętych anomalii (injection log).

Każdy z $D$ kanałów modeluje osobny wzorzec fizjologiczny, różniący się od pozostałych pod względem parametrów oscylacji. Podstawowym składnikiem jest oscylacja sinusoidalna o indywidualnej częstotliwości, amplitudzie i przesunięciu fazowym dobranym per kanał: $x_d^{\text{osc}}(t) = A_d \sin(2\pi f_d t + \phi_d)$. Parametry te są dobrane tak, aby symulować typowe sygnały rejestrowane w systemach monitoringu vital signs — od Elektrokardiografii (EKG), przez fotografię plerytogramatograficzną (PPG), po tętno oddechowe. Do oscylacji dodawana jest amplitudowa modulacja (ang. \textit{amplitude modulation, AM}), modelująca naturalne wahania intensywności sygnału fizjologicznego w czasie — w realnych rejestracjach amplituda EKG czy PPG nie jest stała, lecz podlega powolnym zmianom zależnym od oddechu, pozycji ciała czy stanu hemodynamicznego pacjenta.

Do tak zmodyfikowanego sygnału dodawany jest szum pomiarowy o rozkładzie normalnym (Gaussa), modelujący niezbytonalny charakter szumu akwizycyjnego typowego dla urządzeń medycznych. Pozion szumu jest dobrany per kanał, tak aby odzwierciedlić zróżnicowany stosunek sygnału do szumu (ang. \textit{signal-to-noise ratio, SNR}) poszczególnych kanałów pomiarowych. Dodatkowo do sygnau weryfikowane są krótkie, nieanomalne artefakty (ang. \textit{artifacts}), które nie są oznaczane w etykiecie true ground truth, symulując sytuację spotykaną w praktyce klinicznej, gdzie krotkotrwałe zakłócenia pomiarowe nie mają charakteru anomalii fizjologicznej. Całkowita postać sygnału na kanale $d$ w punkcie $t$ ma zatem format:

\begin{equation}
x_d(t) = A_d(t) \cdot \sin(2\pi f_d t + \phi_d) + n_d(t) + a_d(t),
\end{equation}

gdzie $A_d(t)$ oznacza amplitudę poddaną modulacji, $n_d(t)$ — szum gaussowski, a $a_d(t)$ — rzadkie artefakty nieanomalne.

### Typy anomalii i ich częstotliwości

W generowanym sygnale rozróżniane są trzy typy anomalii, zdefiniowane jako konstanta \ref_ast{academic_blueprint/parameters.py:ANOMALY_TYPES}: \textit{spike} (skok), \textit{drift} (dryf) oraz \textit{dropout} (zanik). Każdy z typów odzwierciedla odmienny mechanizm fizjologicznej nieprawidłowości oraz odmienną trudność detekcyjną dla algorytmu opartego na residuach kroczących.

**Skoki (spike).** Skok polega na nagłym, wysokojamplowym odchyleniu wartości sygnału na wskazanym kanale w obrębie przedziału czasowego $[s, s+\ell)$, gdzie $s$ jest indeksem początku, a $\ell$ długością trwania anomalii. W kontekście fizjologicznym odpowiadają to zjawiskom typu arytmia komorowa (ekstrasystole), nagłe skurcze mięśni lub artefakty elektrostatyczne o dużj amplitudzie. Charakteryzują się one bardzo wysokim residuum w punkcie wstrzyknięcia, co czyni je łatwymi do detekcji przez operatory odporne (mediana, MAD), pod warunkiem że okno kroczne jest dostatecznie krótkie, by nie rozmyć jednopunktowego szczytu.

**Dryf (drift).** Dryf to powoli narastające przesunięcie (offset) wartości sygnału, rosnące liniowo lub subliniowo w ciągu przedziału $[s, s+\ell)$. Odpowiada on zjawiskom takim jak stopniowa desaturacja tlenu, narastający obrzęk tkanek wpływający na przewodność elektryczną czy powolne odejście od punktu zerowego czujnika. Suchy sygnał jest trudniejszy w detekcji niż skok, ponieważ jego amplitude w początkowej fazie jest niska i stopniowo przekracza próg detekcji. Operatory kroczące mogą adaptować się do dryfu, traktując go jako nowy poziom bazowy, jeżeli długość okna jest niewspółmierna do czasu trwania dryfu.

**Zanik (dropout).** Zanik oznacza wyzerowanie wartości sygnału na wskazanym kanale przez cały przedział $[s, s+\ell)$. W praktyce odpowiada to oderwaniu elektrody EKG, utracie kontaktu czujnika pulsoksymetrycznego z palcem lub przerwie w przesyłania danych telemetrycznych. W odróżnieniu od skoku i dryfu, zanik może dotyczyć wielu kanałów jednocześnie (ang. \textit{multi-channel dropout}), symulując awarię centralnego urządzenia akwizycyjnego. Sygnał o wartości zerowej generuje ujemne residuum (poniżej mediany), co jest detektowalne przez moduł bezwzględnej wartości residuum, lecz trudniejsze do zdiagnozowania, gdy kanał jest w pełni wyciszony (stała wartość zerowa może być mylona z sygnałem nieaktywnym).

Częstotliwości występowania poszczególnych typów kontrolowane są przez słownik \ref_ast{academic_blueprint/parameters.py:ANOMALY_RATES}, przypisujący każdemu typowi wagęrelatywną. Typ \textit{spike} ma najwyższą wagę relatywną, \textit{drift} — średnią, a \textit{dropout} — najniższą, co odzwierciedla typowy rozkład występowania anomalii w telemetrii Intensywnej Opieki Medycznej (IOM), gdzie skoki są najczęstsze, a pełne zaniki sygnału najrzadsze. Proporcje te są respektowane przy losowaniu typu każdej kolejnej anomalii w procesie generowania.

### Procedura wstrzykiwania anomalii

Proces wstrzykiwania jest realizowany przez funkcję \ref_ast{data/synthetic_telemetry.py:inject_anomaly}, która przyjmuje macierz sygnału, typ anomalii, indeks początku $s$, długość $\ell$, numer kanału docelowego oraz ziarno losowe. Funkcja zwraca nową, zmodyfikowaną kopię sygnału, nie mutując oryginału — co gwarantuje możliwość wielokrotnego wstrzykiwania kolejnych anomalii na tej samej bazie. Wstrzyknięte anomalie nie nakładają się na siebie, ponieważ indeksy początku są losowane z zakresu pozwalającego na umieszczenie kolejnych przedziałów bez kolizji.

Długość każdej anomalii $\ell$ jest losowana z rozkładu jednostajnego z zakresu od \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW} do $50$ próbek. Dolne ograniczenie długości jest uzasadnione wymaganiem, aby przedział anomalii był co najmniejPorównywalny z rozmiarem okna kroczącego detektora — w przeciwnym razie anomalia mogłaby zostać w całości pominięta przez okno analizy, co nie odzwierciedciłoby realistycznego scenariusza, w którym anomalie trwają wystarczająco długo, by być zauważalnymi. Liczba wstrzykniętych przedziałów anomalii jest proporcjonalna do łącznej objętości danych ($D \cdot T$) i zależy od parametrów konfiguracyjnych generowania.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.3cm, auto]
\node[rectangle, draw, minimum width=6cm, minimum height=0.6cm] (gen) {Generowanie bazowego sygnału wielokanałowego};
\node[rectangle, draw, below of=gen, minimum width=6cm, minimum height=0.6cm] (type) {Losowanie typu anomalii (wg rozkładu };
\node[rectangle, draw, below of=type, minimum width=6cm, minimum height=0.6cm] (inject) {Wstrzyknięcie anomalii w losowej pozycji};
\node[rectangle, draw, below of=inject, minimum width=6cm, minimum height=0.6cm] (labels) {Utworzenie etykiet true ground truth};
\node[rectangle, draw, below of=labels, minimum width=6cm, minimum height=0.6cm] (log) {Rejestr wstrzykniętych anomalii (injection log)};
\draw[-Stealth] (gen) -- (type);
\draw[-Stealth] (type) -- (inject);
\draw[-Stealth] (inject) -- (labels);
\draw[-Stealth] (labels) -- (log);
\end{tikzpicture}
\caption{Potok generowania syntetycznych danych egzaminacyjnych: od wygenerowania bazowego sygnału wielokanałowego, przez losowy wybór typu i pozycji anomalii, po wstrzyknięcie, utworzenie etykiet referencyjnych i rejestr anomalii.}
\label{fig:anomaly_generation}
\end{figure}

Na Rysunku~\ref{fig:anomaly_generation} zaprezentowano potok generowania danych. Proces rozpoczyna się od wygenerowania bazowego, czystego sygnału wielokanałowego (etap 1), po którym następuje iteracyjne losowanie typu anomalii proporcjonalnie do zadanych wag relatywnych (etap 2) i umieszczanie jej w losowej pozycji na losowym kanale (etap 3). Dla każdego wstrzyknięcia tworzone są etykiety binarne true ground truth (etap 4) oraz zapisywany jest rejestr anomalii (etap 5), zawierający typ, indeks początku, długość, kanał docelowy oraz listę wszystkich kanałów objętych daną anomalią.

### Etykiety referencyjne i rejestr anomalii

Macierz etykiet true ground truth $\mathbf{Y} \in \{0, 1\}^{D \times T}$ jest wypełniana wartości $1$ we wszystkich komórkach $(d, t)$, gdzie $d$ należy do listy kanałów objętych daną anomalią, a $t$ mieści się w przedziale $[s, s+\ell)$. Dla anomalii typu \textit{spike} i \textit{drift} lista ta zawiera jeden kanał (kanał docelowy), natomiast dla \textit{dropout} może obejmować wiele kanałów — co odzwierciedla scenario awarii wielokanałowej. Etykiety te stanowią punkt odniesienia przy obliczaniu metryk detekcji (precyzja, czułość, F1-score) opisanych w rozdziale 4.

Rejestr wstrzykniętych anomalii (injection log) zawiera uporządkowany setkę słowników, z których każdy opisuje jedną anomalię z pełnym kontekstem: typ ($\textit{type}$), indeks początku ($\textit{start}$), długość ($\textit{length}$), główny kanał docelowy ($\textit{channel}$) oraz pełną listę kanałów objętych anomalii ($\textit{affected\_channels}$). Rejestr ten umożliwia evaluasi szczegółową, per typ anomalii — co jest niezbędne do sprawdzenia, czy proponowany komitet losowych podprzestrzeni wykrywa odmiennie anomalie lokalne (spike) niż rozległe (dropout).

### Zanieczyszczenie danych treningowych

Dla symulacji realistycznego scenariusza, w którym fragment danych treningowych zawiera anomalie (skażenie, ang. \textit{contamination}), stosuje się poziom zanieczyszczenia kontrolowany stałą \ref_ast{academic_blueprint/parameters.py:CONTAMINATION_RATE}. Oznacza to, że ułamek przedziałów czasowych w danych przeznaczonych na dopasowanie detektorów (ang. \textit{training set}) zawiera wstrzyknięte anomalie. Zanieczyszczenie ma na celu weryfikację odporności obu metod — komitetu losowych podprzestrzeni (którego mechanizm losowego doboru podprzestrzeni teoretycznie ogranicza wpływ skażonych kanałów na poszczególne podwykładniki) oraz detektora TRACE-C (który opiera się na kalibracji rangowej i może być wrażliwszy na przesunięcie rozkładu residuów w danych treningowych).

Podział danych na zbiór treningowy i testowy jest realizowany przez stałą \ref_ast{evaluation/experiment_runner.py:TRAIN_FRACTION}, która określa ułamek sygnału przeznaczony na dopasowanie detektorów. Pozostała część stanowi zbiór testowy, na którym wyznaczane są predykcje i obliczane metryki. Anomalie w zbiorze treningowym nie są eliminowane — stanowią celowy element eksperymentu, zmierzający do zbadania odporności metod na zanieczyszczenie.

### Kontrola parametrów i powtarzalność

Cały proces generowania danych jest w pełni deterministyczny przy danym ziarnie losowym: dwa wywołania funkcji \ref_ast{data/synthetic_telemetry.py:generate_signal} z tymi samymi argumentami (w tym ziarnem) zwracają identyczną macierz sygnału, identyczne etykiety i identyczny rejestr anomalii. Warunek ten jest weryfikowany w testach jednostkowych i stanowi fundament powtarzalności eksperymentów. Eksperymenty porównawcze przeprowadzane są w \ref_ast{academic_blueprint/parameters.py:N_REPETITIONS} powtórzeniach, przy każdym z \ref_ast{academic_blueprint/parameters.py:SEEDS} ziaren losowych, co pozwala na ocenę rozrzutu wyników między uruchomieniami (omówienie wyników w rozdziale 4).

Poprawność generowania danych została potwierdzona zestawem testów jednostkowych, obejmujących: (1) weryfikację poprawności wymiarów zwracanych macierzy (sygnał i etykiety muszą mieć identyczny kształt $D \times T$), (2) sprawdzenie, że etykiety binarne przyjmują wyłącznie wartości z zakresu $\{0, 1\}$, (3) potwierdzenie, że etykiety $1$ występują dokładnie w przedziałach czasowych odpowiadających wstrzykniętym anomaliom, (4) weryfikację deterministyczności — dwa uruchomienia z tym samym ziarnem dają identyczne wyniki, (5) test obsługi przypadków brzegowych, w tym sygnau o długości uniemożliwiającej umieszczenie jakiejkolwiek anomalii (wtedy rejestr jest pusty, a wszystkie etykiety wynoszą $0$) oraz walidację poprawności zakresów indeksów i identyfikatorów typów anomalii. Testy te asigurują, że dane egzaminacyjne są wiarygodnym punktem odniesienia dla oceny obu porównywanych metod detekcji.

### 3.4 Rozwiązanie bazowe: detektor rank-calibrated relational (TRACE-C)
Niniejsza sekcja przedstawia rozwiązanie bazowe wykorzystywane w porównaniu z proponowanym komitetem losowych podprzestrzeni — detektor rank-calibrated relational (TRACE-C), opisany w pracy \cite{faucher2026tracec}. Metoda ta stanowi punkt odniesienia dla oceny skuteczności proponowanego podejścia i została zaimplementowana zgodnie z ideą opisaną w źródłowej publikacji, z adaptacją do wielokanałowej telemetrii fizjologicznej. Detektor TRACE-C łączy techniki odpornego wyznaczenia residuów z kalibracją rangową oraz relacyjnym ważeniem międzykanałowym, co odróżnia go od prostego detektora opartego na wartości Z.\label{sec:baseline}

### Obliczanie residuów robust-z per kanał

Pierwszym etapem przetwarzania w detektorze TRACE-C jest wyznaczenie residuów dla każdego kanału z osobna, z wykorzystaniem identycznej techniki kroczącej mediana i skalowanego MAD, jak w podstawowym detektorze podprzestrzennym (sekcja~\ref{sec:subspace}). Dla każdego kanalu $d$ w punkcie czasowym $t$ obliczana jest mediana krocząca $\hat{\mu}_d(t)$ w oknie $L = $ \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW}, a następnie residuum:

\begin{equation}
r_d(t) = x_d(t) - \hat{\mu}_d(t).
\end{equation}

Residua skalowane są przez odporną estymację odchylenia standardowego opartą na MAD ze współczynnikiem konsystencji $c_{MAD} = $ \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}, dając scored robust-z:

\begin{equation}
z_d(t) = \frac{|r_d(t)|}{c_{MAD} \cdot \text{MAD}_d(t) + \epsilon},
\end{equation}

analogicznie do definicji zastosowanej w detektorze podprzestrzennym. W odróżnieniu od komitetu losowych podprzestrzeni, gdzie scored podwykładnika jest agregacją maksymalną po kanałach podprzestrzeni, detektor TRACE-C operuje na pełnym zbiorze kanałów i przechodzi do kolejnego etapu — kalibracji rangowej — bez wcześniejszej agregacji.

### Kalibracja rangowa na podstawie empirycznych dystrybuant

Kluczową innowacją detektora TRACE-C jest kalibracja rangowa scored robust-z, która zamienia surowe wartości $z_d(t)$ na znormalizowane scored w przedziale $[0, 1]$, porównywalne między kanałami. Proces ten składa się z trzech kroków.

Po pierwsze, na podstawie danych treningowych wyznaczana jest empiryczna dystrybuanta (CDF) rozkładu bezwzględnych residuów dla każdego kanału z osobna. Dystrybuanta ta jest dyskretyzowana do $K = $ \ref_ast{academic_blueprint/parameters.py:RANK_CALIBRATION_BINS} równoodstępnych przedziałów kwantylowych (binów rangowych). Dla każdego kanału $d$ niech $F_d$ oznacza empiryczną dystrybuantę rozkładu $|r_d|$ na danych treningowych; to właśnie $F_d$ definiuje mapowanie z wartości bezwzględnych residuów na rangę w przedziale $[0, 1]$.

Po drugie, w trakcie fazy testowej wartość bezwzględna residuum $|r_d(t)|$ każdego kanału mapowana jest przez dystrybuantę $F_d$ na scored rangowy $c_d(t) = F_d(|r_d(t)|)$. Scored rangowy przyjmuje wartości w przedziale $[0, 1]$, gdzie wartość bliska $0$ oznacza, że residuum mieści się w najniższym kwantylu rozkładu treningowego (brak nieprawidłowości), a wartość bliska $1$ oznacza, że residuum przekracza几乎所有 observej wartości treningowych (skrajna nieprawidłowość).

Po trzecie, aby odzwierciedlić skalę progowądetekcyjną, scored rangowy przekształcany jest przez przeskalowanie do przestrzeni wartości zbliżonej do scored robust-z: im wyższa ranga, tym wyżej powyżej progu \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}. Dzięki temu scored rangowy zachowuje interpretację w jednostkach porównywalnych z klasycznym robust-z, co ułatwa dalsze progowanie.

Kalibracja rangowa jest szczególnie istotna w kontekście detekcji anomalii w telemetrii wielokanałowej, ponieważ różne kanały mogą mieć odmienny rozkład szumu i odmienną skalę zmienności. Standaryzacja rangowa eliminuje te różnice, pozwalając na sprawiedliwe porównanie scoredów między kanałami — co jest niezbędne przy złączonym ważeniu międzykanałowym.

### Wyznaczanie wagi relacyjnej

Kolejnym krokiem jest obliczenie wagi relacyjnej (ang.~\textit{relational weight}) każdego kanału, która odzwierciedla stopień zgodności scored danego kanału z scoredami pozostałych kanałów w tym samym punkcie czasowym — analogicznie do mechanizmu frakcji dominacji opisanego w sekcji~\ref{sec:wazenie}. Waga relacyjna kanału $d$ w punkcie $t$ definiowana jest jako frakcja kanałów innych niż $d$, których kalibrowany scored jest nie mniejszy od scored kanału $d$:

\begin{equation}
\rho_d(t) = \frac{1}{D - 1} \left| \left\{ k \in \{1, \ldots, D\} \setminus \{d\} : c_k(t) \geq c_d(t) \right\} \right|,
\end{equation}

gdzie $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS} jest liczbą kanałów, a $c_k(t)$ — kalibrowanym scoredem rangowym kanału $k$. Waga relacyjna jest ograniczana od dołu wartością $\epsilon_r = $ \ref_ast{academic_blueprint/parameters.py:RELATIONAL_WEIGHT_FLOOR}, co zapobiega całkowitemu wyeliminowaniu jakiegokolwiek kanału z złączonej decyzji:

\begin{equation}
\hat{\rho}_d(t) = \max(\rho_d(t),\; \epsilon_r).
\end{equation}

Ostateczne, znormalizowane wagi relacyjne oblicza się jako:

\begin{equation}
w_d(t) = \frac{\hat{\rho}_d(t)}{\displaystyle\sum_{k=1}^{D} \hat{\rho}_k(t)},
\end{equation}

gwarantując, że $\sum_{d=1}^{D} w_d(t) = 1$ dla każdego $t$.

Waga relacyjna w detektorze TRACE-C pełni funkcję analogiczną do wagi koherencyjnej w proponowanym komitecie, różni się jednak kluczowo: dotyczy ona kanałów (a nie podwykładników) i jest wyliczana bezpośrednio z kalibrowanych scoredów wszystkich kanałów, bez pośrednictwa podprzestrzeni. Intuicyjnie: kanał, którego scored jest wyższy niż większość innych kanałów, otrzymuje niską wagę relacyjną (jest odosobniony), natomiast kanał, którego scored jest typowy i zgodny z innymi, otrzymuje wagę wysoką. Dolne ograniczenie $\epsilon_r$ zapewnia, że nawet skrajnie odosobniony kanał zachowuje minimalny wkład do złączonej predykcji.

### Obliczanie złączonego scored i decyzja binarna

Złączony scored w punkcie czasowym $t$ obliczany jest jako ważona suma kalibrowanych scoredów wszystkich kanałów:

\begin{equation}
C(t) = \sum_{d=1}^{D} w_d(t) \cdot c_d(t),
\end{equation}

a decyzja binarna podejmowana przez porównanie złączonego scored z progiem $\tau_C = $ \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}: etykieta wynosi $1$ (anomaly), gdy $C(t) > \tau_C$, i $0$ w przeciwnym przypadku.

Istotną cechą detektora TRACE-C jest to, że ważenie relacyjne jest wyliczane per punkt czasowy i per kanał, co pozwala na adaptacyjne reagowanie na sytuacje, w których anomalia dotyczy pojedynczego kanału lub grupy kanałów. W porównaniu z komitetem losowych podprzestrzeni, gdzie ważenie odnosi się do podwykładników operujących na podzbiorach kanałów, TRACE-C operuje na pełnym zbiorze kanałów bez podziału na podprzestrzeni — co czyni go prostszym, lecz pozbawionym mechanizmu losowej różnorodności, który stanowi ochronę przed skażeniem danych treningowych.

### Weryfikacja poprawności implementacji

Weryfikacja poprawności implementacji TRACE-C obejmuje następujące testy jednostkowe:

\begin{enumerate}
  \item \textbf{Zgodność progu z parametrem konfiguracyjnym}: Atrybut progowy klasy detektora jest zgodny z parametrem \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}, co gwarantuje, że decyzja binarna podejmowana jest przy właściwym poziomie ufności.
  \item \textbf{Poprawność wymiarów zwracanych scoredów}: Metoda scored zwraca listę o długości równej długości sygnału testowego (liczbie próbek czasowych), a każdy element scoredu mieści się w przedziale $[0, 1]$.
  \item \textbf{Typ zwracanych wartości}: Każdy element zwracanej listy scoredów jest wartością zmiennoprzecinkową, co zapewnia zgodność z interfejsem przewidywania binarnego.
  \item \textbf{Obsługa skażonych danych treningowych}: Procedura dopasowania (fit) kończy się poprawnie również wtedy, gdy dane treningowe zawierają anomalie — odporność ta wynika z zastosowania statystyk odpornych (mediana, MAD) do wyznaczenia residuów oraz z dyskretyzacji rangowej, która nie wymaga zakładania czystości danych treningowych.
  \item \textbf{Poprawność sygnaturowa}: Metoda fit nie zwraca wartości (zgodnie z konwencją API), a metoda predict zwraca listę etykiet binarnych o wartościach należących do zbioru $\{0, 1\}$.
\end{enumerate}

Testy te potwierdzają, że implementacja TRACE-C jest wierna konceptii opisanej w źródłowej publikacji \cite{faucher2026tracec} i że wszystkie komponenty — od residuów, przez kalibrację rangową, po złączone ważenie relacyjne — działają zgodnie z oczekiwaniami w przypadkach standardowych oraz brzegowych.

### Residua rolling median/MAD

Pierwszym etapem przetwarzania w detektorze TRACE-C jest wyznaczenie residuów dla każdego z $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS} kanałów przy użyciu identycznej techniki kroczącej mediany i skalowanego MAD, którą zastosowano również w podstawowym detektorze podprzestrzennym (sekcja~\ref{sec:subspace}). Trend bazowy $\hat{\mu}_d(t)$ estymowany jest jako mediana wartości w oknie kroczym o rozmiarze $L = $ \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW}, a residuum definiowane jest jako:

\begin{equation}
r_d(t) = x_d(t) - \hat{\mu}_d(t).
\end{equation}

Rozrzut residuów skalowany jest przez stałą konsystencji $c_{MAD} = $ \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}, co daje odporną estymację odchylenia standardowego $\hat{\sigma}_d(t) = c_{MAD} \cdot \text{MAD}_d(t)$. Wartość bezwzględna znormalizowanego residuów — robust z-score — wyraża się wzorem:

\begin{equation}
z_d(t) = \frac{|r_d(t)|}{\hat{\sigma}_d(t) + \epsilon},
\end{equation}

który jest porównywany z progiem $Z_{thr} = $ \ref_ast{academic_blueprint/parameters.py:ZSCORE_THRESHOLD} w celu wstępnej identyfikacji potencjalnych odchylek. Kluczowa różnica względem proponowanego detektora polega na tym, że w podejściu TRACE-C scored robust-z nie jest bezpośrednio agregowany (np.~poprzez maksimum), lecz poddawany dodatkowej operacji kalibracji rangowej, której celem jest normalizacja rozkładów residuów między kanałami.

W procesie dopasowania (etap \textit{fit}) detektor oblicza residua na danych treningowych — które mogą zawierać anomalie (zanieczyszczenie) — i buduje empiryczną dystrybuantę (CDF) rozkładu bezwzględnych residuów dla każdego kanału. Odporność tego etapu na zanieczyszczenie wynika bezpośrednio z zastosowania mediany i MAD: pojedyncze anomalie w danych treningowych nie wpływają istotnie na estymatory centralne i rozrzutu, w odróżnieniu od metod opartych na średniej i odchyleniu standardowe \cite{ozbek2026robustness}.

### Kalibracja rangowa rozkładów residuów

Kluczowym mechanizmem odróżniającym detektor TRACE-C od bezpośredniego stosowania robust z-score jest kalibracja rangowa (ang.~\textit{rank calibration}), która przekształca surowe wartości $z_d(t)$ w znormalizowane scoredy porównywalne między kanałami i w czasie. Motywacja tego kroku wynika z obserwacji, że rozkłady residuów poszczególnych kanałów telemetrii fizjologicznej mogą być istotnie odmienne — np.~kanał EKG charakteryzuje się wyższą wariancją niż kanał tętna — i bezpośrednie porównanie robust z-score z jednego progu prowadziłoby do nierównomiernego traktowania kanałów.

Kalibracja rangowa realizowana jest poprzez dyskretyzację empirycznej dystrybuanty na $K = $ \ref_ast{academic_blueprint/parameters.py:RANK_CALIBRATION_BINS} równych przedziałach (ang.~\textit{bins}), wyznaczonych na podstawie kwantylów rozkładu residuów z danych treningowych. Niech $F_d$ oznacza empiryczną dystrybuantę bezwzględnych residuów kanału $d$, wyznaczoną w etapie dopasowania. Kalibrowany scored kanału $d$ w punkcie $t$ definiowany jest jako:

\begin{equation}
c_d(t) = F_d\!\left(|r_d(t)|\right) \cdot K,
\end{equation}

co efektywnie przypisuje każdej obserwacji jej pozycję rangową (od $0$ do $K$) w empirycznym rozkładzie odchyłek danego kanału. Dzięki temu scored $c_d(t)$ jest niezalezny od skali rozkładu residuów kanału i przyjmuje wartości porównywalne niezależnie od kanału źródłowego. Kwantylowe przedziały kalibracyjne wyznaczone w etapie \textit{fit} pełnią rolę mapowania od wartości bezwzględnych residuów do ich rangi w przedziale $[0, K]$, co jest realizowane przy użyciu operacji wyszukiwania w posortowanych granicach kwantylowych z biblioteki NumPy.

Etap ten jest szczególnie istotny w kontekście zanieczyszczenia danych treningowych: jeśli rozkład residuów w danych treningowych zawiera anomalie, to estymacja kwantyli (a więc i granic przedziałów kalibracyjnych) zostanie nieco zaburazona. Jednakże zastosowanie mediana/MAD w poprzednim kroku znacząco ogranicza ten efekt, ponieważ mediana jest statystyką odporną na aż do $50\%$ zanieczyszczenia rozkładu.

### Złączony wynik międzykanałowy z ważeniem relacyjnym

Ostatnim etapem przetwarzania jest fuzja scoredów wszystkich kanałów w jednym złączonym scored anomii dla każdego punktu czasowego $t$. Detektor TRACE-C stosuje do tego celuu ważenie relacyjne (ang.~\textit{relational consistency weighting}), które odmiennie niż ważenie koherencyjne opisane w sekcji~\ref{sec:wazenie} bazuje na stopniu zgodności scoredów poszczególnych kanałów w danym punkcie czasowym.

Idea ważenia relacyjnego polega na tym, że waga każdego kanału $d$ w punkcie $t$ jest proporcjonalna do frakcji innych kanałów, których kalibrowany scored $c_k(t)$ jest nie mniejszy od scored bieżącego kanału. Niech $\mathcal{D} = \{1, \ldots, D\}$ oznacza zbiór wszystkich kanałów. Waga relacyjna kanału $d$ definiowana jest jako:

\begin{equation}
\rho_d(t) = \frac{1}{D - 1} \left| \left\{ k \in \mathcal{D} \setminus \{d\} : c_k(t) \geq c_d(t) \right\} \right|,
\end{equation}

gdzie mianownik $D - 1$ zapewnia normalizację do przedziału $[0, 1]$. Wartość $\rho_d(t)$ bliska $1$ oznacza, że niemal wszystkie inne kanały generują scored co najmniej tak wysoki jak kanał $d$ — co świadczy o wysokiej zgodności (koherencji). Wartość bliska $0$ oznacza, że kanał $d$ jest odosobniony w swoich odchyłkach względem pozostałych kanałów.

Aby zapobiec całkowitemu wyeliminowaniu odosobnionego kanału z fuzji, waga relacyjna jest ograniczana od dołu wartością $\rho_{\min} = $ \ref_ast{academic_blueprint/parameters.py:RELATIONAL_WEIGHT_FLOOR}:

\begin{equation}
\hat{\rho}_d(t) = \max\!\left( \rho_d(t),\; \rho_{\min} \right).
\end{equation}

Znormalizowane wagi relacyjne obliczane są jako:

\begin{equation}
w_d(t) = \frac{\hat{\rho}_d(t)}{\displaystyle\sum_{k \in \mathcal{D}} \hat{\rho}_k(t)},
\end{equation}

tak że $\sum_{d} w_d(t) = 1$ dla każdego $t$. Dolne ograniczenie $\rho_{\min}$ jest celowo znacznie niższe niż analogiczne ograniczenie w mechanizmie ważenia koherencyjnego komitetu (porównaj $\epsilon_w = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_WEIGHT_FLOOR} z sekcją~\ref{sec:wazenie}), co odzwierciedla odmienne założenie: TRACE-C traktuje odosobnione odchyłki jako potencjalnie informacyjne, podczas gdy komitet losowych podprzestrzeni preferuje konsensus wielu podwykładników.

Ostateczny złączony scored w punkcie $t$ jest ważoną średnią kalibrowanych scoredów:

\begin{equation}
S_{\text{TRACE-C}}(t) = \sum_{d \in \mathcal{D}} w_d(t) \cdot c_d(t).
\end{equation}

Predykcja binarna wyznaczana jest przez porównanie złączonego scored z progiem decyzyjnym $\tau_c = $ \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}: etykieta wynosi $1$ (anomaly), gdy $S_{\text{TRACE-C}}(t) > \tau_c$, i $0$ w przeciwnym przypadku. Wartość złączonego scored mieści się w przedziale $[0, 1]$ dzięki kalibracji rangowej, co upraszcza interpretację progową.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.1cm, auto]
\node[rectangle, draw, minimum width=5.8cm, minimum height=0.55cm] (resid) {Residua rolling median/MAD: $z_d(t)$ per kanał};
\node[rectangle, draw, below of=resid, minimum width=5.8cm, minimum height=0.55cm] (calib) {Kalibracja rangowa: $c_d(t) = F_d(|r_d(t)|) \cdot K$};
\node[rectangle, draw, below of=calib, minimum width=5.8cm, minimum height=0.55cm] (relw) {Waga relacyjna $\rho_d(t)$: frakcja kanałów $c_k \geq c_d$};
\node[rectangle, draw, below of=relw, minimum width=5.8cm, minimum height=0.55cm] (floor) {Ograniczenie od dołu i normalizacja: $w_d(t)$};
\node[rectangle, draw, below of=floor, minimum width=5.8cm, minimum height=0.55cm] (fuse) {Złączony scored $S_{\text{TRACE-C}}(t) = \sum_d w_d(t)\,c_d(t)$};
\node[rectangle, draw, below of=fuse, minimum width=5.8cm, minimum height=0.55cm] (decide) {Decyzja binarna: $S_{\text{TRACE-C}}(t) > \tau_c$};
\draw[-Stealth] (resid) -- (calib);
\draw[-Stealth] (calib) -- (relw);
\draw[-Stealth] (relw) -- (floor);
\draw[-Stealth] (floor) -- (fuse);
\draw[-Stealth] (fuse) -- (decide);
\end{tikzpicture}
\caption{Potok przetwarzania detektora TRACE-C: od residuów rolling median/MAD, przez kalibrację rangową scoredów per kanał, po ważenie relacyjne, normalizację wag, fuzję złączonego scored i progowanie binarne.}
\label{fig:tracec_pipeline}
\end{figure}

Na Rysunku~\ref{fig:tracec_pipeline} zaprezentowano pełny potok przetwarzania detektora TRACE-C. Proces rozpoczyna się od wyznaczenia residuów robust-z per kanał (etap 1), które następnie kalibrowane są rangowo na podstawie empirycznych dystrybuant z danych treningowych (etap 2). Następnie wyznaczana jest waga relacyjna każdego kanału (etap 3), ograniczana od dołu i normalizowana (etap 4). Złączony scored obliczany jest jako ważona suma kalibrowanych scoredów (etap 5), a decyzja binarna podejmowana przez porównanie z progiem $\tau_c$ (etap 6).

### Porównanie z proponowanym komitetem

Istotne różnice między detektorem TRACE-C a proponowanym komitetem losowych podprzestrzeni można zasygnalizować na poziomie architektonicznym, przygotowując grunt pod analizę eksperymentalną w rozdziale~4. Po pierwsze, TRACE-C operuje na pełnym zbiorze $D$ kanałów, podczas gdy komitet losowych podprzestrzeni każdy podwykładnik szkolony jest na losowym podzbiorze kanałów — co zapewnia różnorodność i odporność na zanieczyszczenie. Po drugie, mechanizm ważenia jest odmienny: TRACE-C stosuje ważenie relacyjne z wykładniczym przekształceniem nie用的 (waga jest liniową funkcją frakcji dominacji z ograniczeniem od dołu), natomiast komitet stosuje potęgowe przekształcenie $\alpha_j^{\gamma}$ z wykładnikiem $\gamma = $ \ref_ast{academic_blueprint/parameters.py:COHERENCE_POWER}, co wyostrza różnice między podwykładnikami skonsensusowanymi a odosobnionymi. Po trzecie, TRACE-C wykorzystuje kalibrację rangową opartą na empirycznej dystrybuancie, podczas gdy komitet stosuje agregację maksymalną robust z-score wewnątrz każdej podprzestrzeni, co eliminuje potrzebę globalnej kalibracji.

Oba podejścia dzielą wspólne fundamenty statystyczne — okno kroczne, medianę, skalowane MAD — co zapewnia odporność na wartości odstające w obu metodach i pozwala na rzetelne porównanie na common ground.

### Weryfikacja poprawności implementacji

Poprawność implementacji detektora TRACE-C została zweryfikowana zestawem testów jednostkowych, obejmujących następujące właściwości:

\begin{enumerate}
  \item \textbf{Zgodność progu z parametrem konfiguracyjnym}: Próg decyzyjny detektora jest identyczny z wartością $\tau_c$ zdefiniowaną w module parametrów, co jest weryfikowane przez bezpośrednie porównanie atrybutu klasy z wartością stałej.
  \item \textbf{Poprawność dopasowania}: Wywołanie procedury dopasowania na danych treningowych — w tym na danych zanieczyszczonych anomaliami — kończy się bez wyjątku i zwraca kontrolkę zgodną z kontraktem interfejsu.
  \item \textbf{Poprawność długości scoredów}: Zwracany ciąg scoredów ma długość równą liczbie próbek czasowych $T = $ \ref_ast{academic_blueprint/parameters.py:SIGNAL_LENGTH}.
  \item \textbf{Ograniczenie wartości scored}: Każdy scored złączony mieści się w przedziale $[0, 1]$, co wynika z kalibracji rangowej i normalizacji wag relacyjnych. Właściwość ta jest weryfikowana na wszystkich próbkach zwracanego ciągu.
  \item \textbf{Typ wartości}: Każdy element ciągu scoredów jest wartością zmiennoprzecinkową (nie-boolean, nie-integer), co potwierdza, że kalibracja rangowa i ważenie relacyjne produkują ciągłe, a nie dyskretne wyniki.
\end{enumerate}

Testy te zapewniają, że implementacja TRACE-C jest zgodna ze specyfikacją opisaną w pracy \cite{faucher2026tracec} i może stanowić wiarygodne rozwiązanie bazowe przy porównywaniu z proponowanym komitetem losowych podprzestrzeni.

### Residua rolling median/MAD jako punkt wyjścia

Podobnie jak podstawowy detektor podprzestrzenny opisany w sekcji~\ref{sec:subspace}, detektor TRACE-C rozpoczyna przetwarzanie od wyznaczenia residuów w oknie kroczącym. Dla każdego kanału $d \in \{1, \ldots, D\}$, gdzie $D = $ \ref_ast{academic_blueprint/parameters.py:N_CHANNELS}, obliczana jest mediana krocząca $\hat{\mu}_d(t)$ w oknie o rozmiarze $L = $ \ref_ast{academic_blueprint/parameters.py:ROLLING_WINDOW}, a następnie residuum $r_d(t) = x_d(t) - \hat{\mu}_d(t)$. Rozrzut residuów jest skalowany za pomocą odpornego estymatora MAD z czynnikiem konsystencji $c_{MAD} = $ \ref_ast{academic_blueprint/parameters.py:MAD_SCALE_FACTOR}, co daje odporne scored per kanał:
\begin{equation}
z_d(t) = \frac{|r_d(t)|}{c_{MAD} \cdot \text{MAD}_d(t) + \epsilon}.
\end{equation}

W odróżnieniu od komitetu losowych podprzestrzeni, gdzie detektory operują na losowo wybranych podzbiorach kanałów, TRACE-C przetwarza wszystkie kanały jednolicie i łączy wyniki w jednym etapie fuzji międzykanałowej. Pendenty scored $z_d(t)$ są porównywane z progiem $Z_{thr} = $ \ref_ast{academic_blueprint/parameters.py:ZSCORE_THRESHOLD} w celu wyznaczenia wstępnych flag binarnych dla każdego kanału.

### Kalibracja rangowa rozkładów residuów

Kluczowym elementem odróżniającym TRACE-C od podstawowego detektora podprzestrzennego jest kalibracja rangowa (ang. \textit{rank calibration}). W fazie dopasowania (metoda \textit{fit}) detektor buduje empiryczną funkcję dystrybuantę (CDF) rozkładu bezwzględnych residuów dla każdego kanału na danych treningowych. Rozkład ten poddawany jest dyskretyzacji na $K = $ \ref_ast{academic_blueprint/parameters.py:RANK_CALIBRATION_BINS} równolicznych przedziałach kwantylowych (ang. \textit{quantile bins}), co efektywnie zamienia rozkład residuów na rozkład jednostajny w przestrzeni rang.

W fazie predykcji wartość bezwzględna residuów $|r_d(t)|$ w punkcie czasowym $t$ jest mapowana na rangę wewnątrz odpowiadającego jej przedziału kwantylowego. Ranga ta jest następnie normalizowana do przedziału $[0, 1]$, co daje zkalizowany scored kanałowy $c_d(t)$. Kalibracja rangowa zapewnia, że scored jest niezalezny od konkretnego rozkładu residuów na danym kanale — co jest istotne, ponieważ różne kanały telemetrii fizjologicznej mogą charakteryzować się odmiennymi rozkładami wariancji i kształtu residuów. Dzięki temu scored można bezpośrednio porównywać między kanałami bez dodatkowej normalizacji.

Próg decyzyjny dla predykcji binarnej jest zdefiniowany stałą $\tau_c = $ \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}. Znaczna część anomalii może pozostać niezarejestrowana, jeśli zanieczyszczenie danych treningowych (ang. \textit{contamination}) na poziomie \ref_ast{academic_blueprint/parameters.py:CONTAMINATION_RATE} zaburzy empiryczny rozkład residuów — jednak odporny charakter estymacji MAD łagodzi ten efekt w porównaniu z nieodpornymi estymatorami momentowymi.

### Złączony wynik międzykanałowy z ważeniem relacyjnym

Ostatnim etapem przetwarzania w TRACE-C jest fuzja zkalizowanych scoredów wszystkich kanałów w złączony scored międzykanałowy $S_{\text{TRACE}}(t)$. Fuzja ta wykorzystuje mechanizm ważenia relacyjnego (ang. \textit{relational consistency weighting}), w którym waga każdego kanału odzwierciedla stopień jego zgodności z pozostałymi kanałami w danym punkcie czasowym.

Dla każdego kanału $d$ w punkcie $t$ wyrażana jest relacyjna miara zgodności jako frakcja kanałów, których zkalizowany scored jest nie mniejszy od scored kanału $d$:
\begin{equation}
\rho_d(t) = \frac{1}{D} \left| \left\{ k \in \{1, \ldots, D\} : c_k(t) \geq c_d(t) \right\} \right|.
\end{equation}

Waga relacyjna kanału $d$ jest ograniczona od dołu wartością $\epsilon_r = $ \ref_ast{academic_blueprint/parameters.py:RELATIONAL_WEIGHT_FLOOR}, co zapobiega całkowitemu wyeliminowaniu kanału z fuzji:
\begin{equation}
\hat{\rho}_d(t) = \max\!\left( \rho_d(t),\; \epsilon_r \right).
\end{equation}

Złączony scored jest ważoną średnią zkalizowanych scoredów, gdzie wagi są znormalizowane:
\begin{equation}
S_{\text{TRACE}}(t) = \sum_{d=1}^{D} \frac{\hat{\rho}_d(t)}{\sum_{k=1}^{D} \hat{\rho}_k(t)} \cdot c_d(t).
\end{equation}

Wartości złączonego scored zawierają się w przedziale $[0, 1]$, a predykcja binarna wynosi $1$ (anomia), gdy $S_{\text{TRACE}}(t) > \tau_c$, gdzie $\tau_c = $ \ref_ast{academic_blueprint/parameters.py:CALIBRATED_THRESHOLD}.

Należy zwrócić uwagę na zasadniczą różnicę między ważeniem relacyjnym TRACE-C a mechanizmem ważenia koherencyjnego proponowanego komitetu (sekcja~\ref{sec:wazenie}). W TRACE-C wagi odzwierciedlają pozycję rangową scored danego kanału względem innych kanałów w tej samej warstwie — kanał o najwyższym scored ma najniższą wagę relacyjną (jest odosobniony), natomiast kanały o niskich scoredach mają wagi bliskie jedności. W komitecie losowych podprzestrzeni mechanizm koherencyjny działa na poziomie podwykładników, nie kanałów, a frakcja dominacji jest obliczana parmiędzy podwykładnikami. Co więcej, TRACE-C nie stosuje potęgowego przekształcenia wag — wagi relacyjne są/usebinek proporcjonalne do frakcji, bez wykładnika $\gamma$ kontrolującego ostrość rozróżnienia.

### Implementacja i narzędzia

Detektor TRACE-C jest zaimplementowany z wykorzystaniem biblioteki NumPy do operacji na macierzach i statystykach opisowych. Implementacja składa się z dwóch głównych operacji: dopasowania (\textit{fit}), w której budowane są progi kalibracji rangowej z danych treningowych, oraz predykcji (\textit{predict}) i oceniania (\textit{score}), w których wyznaczane są etykiety binarne lub ciągłe scoredy dla danych testowych. Metoda \textit{score} zwraca wartości zmiennoprzecinkowe z przedziału $[0, 1]$, podczas gdy metoda \textit{predict} zwraca etykiety binarne z $\{0, 1\}$.

Weryfikacja poprawności implementacji TRACE-C obejmuje następujące testy jednostkowe: (1) sprawdzenie, atrybut progowy klasy jest zgodny z parametrem konfiguracyjnym, (2) weryfikacja, że fitted na skażonych danych treningowych detektor zwraca poprawne wyniki (test odporności na zanieczyszczenie), (3) potwierdzenie, że długość zwracanego scoredu odpowiada długości sygnału testowego, (4) weryfikacja, że wszystkie wartości scored zawierają się w przedziale $[0, 1]$, oraz (5) potwierdzenie, że typ zwracanych wartości jest zmiennoprzecinkowy.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.1cm, auto]
\node[rectangle, draw, minimum width=6.0cm, minimum height=0.55cm] (resid) {Residua rolling median/MAD per kanał};
\node[rectangle, draw, below of=resid, minimum width=6.0cm, minimum height=0.55cm] (calib) {Kalibracja rangowa: $K$ przedziałów kwantylowych};
\node[rectangle, draw, below of=calib, minimum width=6.0cm, minimum height=0.55cm] (cscore) {Zkalizowane scoredy $c_d(t) \in [0,1]$};
\node[rectangle, draw, below of=cscore, minimum width=6.0cm, minimum height=0.55cm] (relw) {Wagi relacyjne $\rho_d(t)$ z ograniczeniem $\epsilon_r$};
\node[rectangle, draw, below of=relw, minimum width=6.0cm, minimum height=0.55cm] (fuse) {Złączony scored $S_{\text{TRACE}}(t)$};
\node[rectangle, draw, below of=fuse, minimum width=6.0cm, minimum height=0.55cm] (dec) {Decyzja: $S_{\text{TRACE}}(t) > \tau_c \Rightarrow$ anomalia};
\draw[-Stealth] (resid) -- (calib);
\draw[-Stealth] (calib) -- (cscore);
\draw[-Stealth] (cscore) -- (relw);
\draw[-Stealth] (relw) -- (fuse);
\draw[-Stealth] (fuse) -- (dec);
\end{tikzpicture}
\caption{Potok przetwarzania w detektorze TRACE-C: od residuów rolling median/MAD przez kalibrację rangową, wagi relacyjne i złączony scored, po decyzję binarną.}
\label{fig:tracec_pipeline}
\end{figure}

Na Rysunku~\ref{fig:tracec_pipeline} zaprezentowano pełny potok przetwarzania w detektorze TRACE-C. Sygnał wielokanałowy przechodzi przez sześć sekwencyjnych etapów: obliczenie residuów w oknie kroczym dla każdego kanału (etap 1), kalibracja rangowa z dyskretyzacją na przedziały kwantylowe (etap 2), wyznaczenie znormalizowanych scoredów (etap 3), obliczenie wag relacyjnych z dolnym ograniczeniem (etap 4), fuzja scoredów do złączonego wyniku (etap 5) oraz decyzja binarna na podstawie progu (etap 6). Architektura ta jest jednopoziomowa — w odróżnieniu od komitetu losowych podprzestrzeni, gdzie wielopoziomowa struktura (podwykładniki $\to$ ważenie koherencyjne $\to$ fuzja) pozwala na różnorodność perspektyw dzięki losowemu doborowi podprzestrzeni kanałów.

### Porównanie z komitetem losowych podprzestrzeni

Zasadnicze różnice między rozwiązywaniem bazowym TRACE-C a proponowanym komitetem losowych podprzestrzeni można zsyntetyzować w następujący sposób. Po pierwsze, TRACE-C przetwarza wszystkie kanały jednolicie, bez mechanizmu losowego doboru podprzestrzeni — co oznacza, że skażenie danych treningowych wpływa na kalibrację rangową wszystkich kanałów jednocześnie. Po drugie, TRACE-C nie wykorzystuje potęgowego przekształcenia wag koherencyjnych — wagi relacyjne są liniowo proporcjonalne do frakcji dominacji, co daje łagodniejsze przekształcenie. Po trzecie, detektor TRACE-C jest jednoetapowy (brak wielu niezależnych podwykładników), co eliminuje benefit różnorodności i redundancji, ale jednocześnie zmniejsza złożoność obliczeniową. Te różnice stanowią podstawę hipotezy badawczej, że komitet losowych podprzestrzeni z adaptacyjnym ważeniem koherencyjnym osiągnie lepsze wyniki detekcji, szczególnie w warunkach zanieczyszczenia danych treningowych.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [kod] Pytest failure: ..............................................F...F..F............................................................ [100 ]
2. [rozdział] Brak rozdziału 4.
3. [rozdział] Brak rozdziału 5.
4. [wskaźnik] ref ast academic blueprint/parameters.py:SEEDS : no code of the experiment reads SEEDS, so it is not a setting the results depend on. Cite only the settings the experiment uses; a planned setting the code ignores is a finding for the code,…
5. [wskaźnik] ref ast academic blueprint/parameters.py:N REPETITIONS : no code of the experiment reads N REPETITIONS, so it is not a setting the results depend on. Cite only the settings the experiment uses; a planned setting the code ignores is a findi…
6. [wskaźnik] ref ast evaluation/experiment runner.py:TRAIN FRACTION : no code of the experiment reads TRAIN FRACTION, so it is not a setting the results depend on. Cite only the settings the experiment uses; a planned setting the code ignores is a find…
7. [wskaźnik] Letters of another script (Cyrillic, Chinese, ...) in the text (przekracza几乎所有, nie用的): a model slipped into another language mid-word; write the word in the language of the thesis (pdflatex fails on these letters, and a reader of the thes…
8. [ustalenie weryfikacji] thesis.md, Chapter 3, section 3.4 -- Letters of another script (Cyrillic, Chinese, ...) in the text (nie用的, przekracza几乎所有) in «treningowego (brak nieprawidłowości), a wartość bliska 1 oznacza, że residuum przekracza几乎所有 observej wartości…
9. [ustalenie weryfikacji] TYPED PROJECT NUMBER [thesis.md, Chapter 3]: these numbers are values of the project typed into the text: 2 (= ref ast academic blueprint/parameters.py:COHERENCE POWER ) in “Proces rozpoczyna się od pozyskania scoredów wszystkich podwykład…
10. [zadanie] T9 (FAILED): Unit tests of RandomSubspaceEnsemble from detectors/random subspace ensemble.py in tests/test random subspace ensemble.py, through the declared interface only.
11. [zadanie] T16 (FAILED): Chapter 3 (Propozycja metody: komitet losowych podprzestrzeni) in thesis.md: Szczegółowy opis proponowanego detektora, algorytmu ważenia i rozwiązania bazowego.
12. [zadanie] D1 5 (FAILED): Implement detectors/random subspace ensemble.py: Implements the proposed random subspace ensemble with adaptive inter-channel coherence weighting: builds an ensemble of subspace detectors and dynamically weights them by cros…
13. [błąd harnessu] D1 5: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['random subspace ensemble.py']
14. [błąd harnessu] D1 7: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['metrics.py']
15. [zadanie] D2 7 (FAILED): Implement detectors/random subspace ensemble.py: Implements the proposed random subspace ensemble with adaptive inter-channel coherence weighting: builds an ensemble of subspace detectors and dynamically weights them by cros…
16. [błąd harnessu] D2 7: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['random subspace ensemble.py']
17. [zadanie] D2 8 (FAILED): Unit tests of RandomSubspaceEnsemble from detectors/random subspace ensemble.py in tests/test random subspace ensemble.py, through the declared interface only.
18. [zadanie] D2 13 (FAILED): Chapter 3 Section 3.5 (Generowanie danych syntetycznych). Write in Polish. Describe the synthetic signal model: sinusoidal components with amplitude modulation, additive Gaussian noise NOISE STD=0.05, minor artifacts ARTIFA…
19. [naprawa bez postępu] R4 2: Ten sam zły wynik testu przetrwał zmianę promptu agenta: agent nie znajduje przyczyny (algorytm albo oczekiwanie testu); to nie błąd harnessu. Pliki: ['test random subspace ensemble.py']
20. [zadanie] R5 2 (FAILED): Two critical bugs cause test failures. (1) ORIENTATION BUG: SubspaceBaseDetector treats input as (n samples, n channels) — it indexes columns via signal array[:, idx] — but RandomSubspaceEnsemble passes train signal/test sig…
21. [zadanie] R6 1 (FAILED): The ensemble fails because fit stores per-position rolling statistics at training positions (0..train len-1) and predict/score apply them at the same test positions, so an anomaly at position 300+ is compared against trainin…
22. [naprawa bez postępu] R6 1: Ten sam zły wynik testu przetrwał zmianę promptu agenta: agent nie znajduje przyczyny (algorytm albo oczekiwanie testu); to nie błąd harnessu. Pliki: ['test random subspace ensemble.py']
23. [zadanie] R6 3 (FAILED): Chapter 3 (Propozycja metody: komitet losowych podprzestrzeni): Write all five sections of Chapter 3 in Polish. Section 3.1 (Architektura komitetu losowych podprzestrzeni): describe the random-subspace ensemble concept, chan…
24. [błąd harnessu] R6 3: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['academic blueprint/parameters.py', 'evaluation/experiment runner.py']
