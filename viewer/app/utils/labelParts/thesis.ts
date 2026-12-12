const commentCount = (n: number) =>
  n === 1 ? '1 komentarz' : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? `${n} komentarze` : `${n} komentarzy`
const changeCount = (n: number) =>
  n === 1 ? '1 zmiana' : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? `${n} zmiany` : `${n} zmian`

export const thesisLabels = {
  title: 'Praca',
  pointers: 'wskaźniki',
  values: 'wartości',
  empty: 'Ten przebieg nie ma pliku thesis.md.',
  results: 'Wyniki eksperymentu',
  rows: (n: number) => `${n} wierszy · results.csv`,
  noResults: 'Brak results.csv.',
  figures: 'Rysunki',
  noFigures: 'Brak rysunków.',
  review: {
    title: 'Recenzja pracy',
    summary: (onText: number, changes: number, general: number, file: boolean) =>
      [`${commentCount(onText)} w tekście`, `${changeCount(changes)} tekstu`, `${general} ogólnych`, file ? 'poprawiony LaTeX' : ''].filter(Boolean).join(' · '),
    reviewer: 'Tryb recenzenta',
    modes: { comment: 'Komentarz', replace: 'Zmiana' },
    reviewerHint: {
      comment: 'Zaznacz fragment pracy — pojawi się pole na komentarz. Skomentowane miejsca są podświetlone; kliknij, żeby je zobaczyć.',
      replace: 'Zaznacz fragment pracy i wpisz, czym go zastąpić (puste pole go usuwa). Stary tekst jest przekreślony, Twój zielony. Agent musi przyjąć Twoje zmiany — poprawi w nich najwyżej interpunkcję, wielkość liter i literówki.',
    },
    download: 'Pobierz LaTeX',
    drop: 'Upuść poprawioną pracę',
    dropHint: (ext: string) => `${ext} — pobrany LaTeX z Twoimi zmianami; pojawią się w tekście i na liście jako zmiany tekstu`,
    general: 'Uwagi ogólne',
    addGeneral: 'Dodaj uwagę',
    generalPlaceholder: 'Uwaga ogólna do całej pracy albo metody…  (Enter dodaje, Shift+Enter — nowa linia)',
    generalCount: (n: number) => (n === 1 ? '1 uwaga' : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? `${n} uwagi` : `${n} uwag`),
    generalEmpty: 'Włącz „Tryb recenzenta” — pole na uwagę ogólną będzie na dole ekranu.',
    going: 'Przebieg trwa: wstrzymaj go („Eksportuj i wstrzymaj” na Przeglądzie), a recenzja pójdzie z kartą pauzy w zakładce Pytania.',
    apply: 'Nanieś poprawki',
    applyHint: 'Harness wznowi przebieg od jego stanu końcowego i naniesie recenzję: Twoje zmiany tekstu (ręczne i z LaTeX-a) pisarze muszą przyjąć, komentarze w tekście poprawi w ich podrozdziałach, a uwagi o metodzie lub kodzie odda do przeprojektowania. Zweryfikowane części zostają.',
  },
  change: {
    title: 'Zmiany tekstu',
    count: changeCount,
    empty: 'Przestaw przełącznik na „Zmiana” i zaznacz fragment pracy albo wgraj poprawiony LaTeX.',
    field: 'Nowy tekst (puste usuwa fragment)',
    save: 'Zastąp',
    deleted: '(usunięte)',
    sources: { latex: 'z LaTeX-a', markup: 'znaczniki LaTeX-a' },
  },
  comment: {
    title: 'Komentarze w tekście',
    count: commentCount,
    empty: 'Włącz „Tryb recenzenta” i zaznacz fragment pracy.',
    notFound: 'nie ma go w tym widoku (wskaźniki / wartości) albo tekst się zmienił',
    wholeThesis: 'cała praca',
    section: (s: string) => (s.includes('.') ? `podrozdział ${s}` : `rozdział ${s}`),
    field: 'Komentarz',
    save: 'Komentuj',
    cancel: 'Anuluj',
    edit: 'Popraw',
    remove: 'Usuń',
    noSection: 'Zaznacz fragment pod numerowanym nagłówkiem (rozdziałem albo podrozdziałem).',
    sent: (n: number) => `Razem z tym pójdzie ${commentCount(n)} z recenzji w zakładce Praca.`,
  },
}
