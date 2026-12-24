"""The author's review of 02 as the viewer gave it when the run was resumed on 13.12 (`AUTHOR_FEEDBACK_TAKEN` of
`02_ml_anomaly_detection`), and the thesis it was made on, cut to the passages it names. Every comment, change and
note is the author's own, word for word; the text around them is the run's.

What went wrong with it then: the three requests on chapter 1, its change and the note were one task (`P1_1`), cut off
at the answer limit and lost; Z2 was given as rendered, `(Random Subspace Ensemble)`, while thesis.md has
`(*Random Subspace Ensemble*)`, twice; C2 asked for a new title, which no writer may write."""

from __future__ import annotations

CHAPTERS = [
    {"index": 1, "title": "Wprowadzenie", "focus": "problem, teza, cele, układ", "role": "introduction", "sections": [
        {"title": "Kontekst i motywacja", "focus": "telemetria"}, {"title": "Problem badawczy i teza", "focus": "teza"},
        {"title": "Cele i zakres pracy", "focus": "cele"}, {"title": "Układ pracy", "focus": "rozdziały"},
    ]},
    {"index": 2, "title": "Przegląd metod detekcji anomalii", "focus": "literatura", "role": "literature", "sections": [
        {"title": "Metody statystyczne detekcji anomalii", "focus": "statystyka"},
    ]},
    {"index": 3, "title": "Metodyka badawcza", "focus": "metoda", "role": "method", "sections": [
        {"title": "Proponowany detektor: komitet losowych podprzestrzeni", "focus": "komitet"},
    ]},
    {"index": 4, "title": "Wyniki eksperymentów", "focus": "wyniki", "role": "results", "sections": [
        {"title": "Skuteczność detekcji", "focus": "F1"}, {"title": "Rozrzut", "focus": "std"},
        {"title": "Kontaminacja", "focus": "kontaminacja"}, {"title": "Dyskusja wyników", "focus": "teza"},
    ]},
]

THESIS = (
    "## Rozdział 1: Wprowadzenie\n\n"
    "### 1.1 Kontekst i motywacja\n"
    "Detekcja anomalii w tak zróżnicowanych strumieniach danych wymaga metod odpornych na zakłócenia. "
    "Yuan i Wu \\cite{yuan2022trustworthy} wskazują, że klasyczne podejścia statystyczne charakteryzują się "
    "ograniczoną skutecznością w warunkach wysokiego zanieczyszczenia danych.\n\n"
    "### 1.2 Problem badawczy i teza\n"
    "Centralna teza niniejszej pracy brzmi: komitet detektorów anomalii oparty na losowych podprzestrzeniach kanałów "
    "(*Random Subspace Ensemble*) wykrywa anomalie w syntetycznej telemetrii fizjologicznej skuteczniej niż "
    "jednowymiarowy detektor bazowy.\n\n"
    "### 1.3 Cele i zakres pracy\n"
    "Praca ma trzy cele.\n\n"
    "### 1.4 Układ pracy\n"
    "**Rozdział 4 — Wyniki eksperymentów** prezentuje wyniki numeryczne uzyskane w eksperymencie zdefiniowanym w "
    "rozdziale trzecim.\n\n"
    "## Rozdział 2: Przegląd metod detekcji anomalii\n"
    "Rozdział omawia detektory pojedyncze i ich zespoły (*ensembles*).\n\n"
    "### 2.1 Metody statystyczne detekcji anomalii\n"
    "Wartość Z mierzy odchylenie od średniej.\n\n"
    "## Rozdział 3: Metodyka badawcza\n\n"
    "### 3.1 Proponowany detektor: komitet losowych podprzestrzeni\n"
    "Proponowane podejście opiera się na architekturze komitetu losowych podprzestrzeni (*Random Subspace Ensemble*).\n\n"
    "## Rozdział 4: Wyniki eksperymentów\n\n"
    "### 4.1 Skuteczność detekcji\n"
    "Rysunek wizualizuje wartości F1 obu detektorów.\n\n"
    "### 4.2 Rozrzut\nOdchylenie standardowe.\n\n"
    "### 4.3 Kontaminacja\nWpływ kontaminacji.\n\n"
    "### 4.4 Dyskusja wyników\n"
    "Przeprowadzone eksperymenty porównawcze dostarczają podstawy do oceny, czy teza badawcza sformułowana w "
    "rozdziale 1 znajduje potwierdzenie.\n"
)

NOTES = ["nie ma dokończonych rzeczy z uwag, warto to zrobić całościowo"]

# As the viewer sends them (`comments.json`): comments, then changes of the text (an item with a `replacement`).
REVIEW = [
    {"section": "1.1", "passage": "Yuan i Wu \\cite{yuan2022trustworthy} wskazują",
     "comment": "w pracy (tu cytat) jest wskazywane albo wskazane, tak ma być wszędzie wpisane"},
    {"section": "1.4", "passage": "1.4 Układ pracy",
     "comment": "to powinno się nazywać metodologia i też nie powinno być pisane że w rozdziale trzecim - jakiś dziwny "
                "cały ten rozdział, takie lanie wodu"},
    {"section": "4.4", "passage": "Przeprowadzone eksperymenty porównawcze dostarczają podstawy do oceny, czy teza "
                                  "badawcza sformułowana w rozdziale 1",
     "comment": "nie w rozdziale pierwszym, po co taki odnośnik? po prostu w pracy"},
    {"section": "4.1", "passage": "wizualizuje", "replacement": "przedstawia", "source": "text"},
    {"section": "1.2", "passage": "(Random Subspace Ensemble)", "replacement": "(eng. Random Subspace Ensemble)", "source": "text"},
    {"section": "2", "passage": "(ensembles)", "replacement": "(eng. ensembles)", "source": "text"},
]
