[DOCUMENT FORMAT: Artykuł Naukowy IEEE Conference Paper | thesis_type=paper | template_name=paper_ieee (IEEEtran.cls)]
Temat pracy w języku polskim
Optymalizacja uczenia sfederowanego w warunkach niejednorodności danych: adaptacyjny FedProx
Temat pracy w języku angielskim
Federated Learning Optimization under Statistical Heterogeneity: Adaptive FedProx vs. FedAvg
Zakres pracy

Celem artykułu jest sprawdzenie, czy proksymalny optymalizator sfederowany (w stylu FedProx) zbiega stabilniej niż FedAvg, gdy dane są podzielone między klientów niejednorodnie (non-IID, według rozkładu Dirichleta), a część klientów w kolejnych rundach odpada (stragglers).

Federację należy zasymulować w jednym procesie, bez frameworków uczenia głębokiego: klienci uczą prosty model (np. wieloklasową regresję logistyczną) na danych syntetycznych, a serwer, agregacja i odpadanie klientów są zwykłymi funkcjami projektu. Parametry, liczbę rund, powtórzeń i ziaren losowości, metryki oraz kryterium sukcesu należy dobrać i uzasadnić samodzielnie. Kod powinien składać się z małych modułów o jednym zadaniu, pokrytych testami jednostkowymi, a wszystkie wyniki powinny pochodzić z jednego, powtarzalnego eksperymentu.

Artykuł powinien osadzić problem we współczesnej literaturze dotyczącej optymalizacji sfederowanej (2023–2026), opisać obie metody i przebieg eksperymentu oraz przedstawić wyniki na wykresach wraz z wnioskami. Każda liczba podana w tekście musi wynikać z kodu albo z wyników eksperymentu.