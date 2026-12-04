import type { ExperimentDocument } from '#shared/types/experiment'

// The own thesis and the author in the loop: the launch panel and the question on the live page.
export const experimentLabels = {
  modeBenchmark: 'benchmark',
  modeOwn: 'własna praca',
  askHuman: 'pytaj użytkownika',
  askHumanHint: 'agent może dopytać przed planem, bramki promotora czekają na Twoją decyzję tutaj, na żywo',
  titleField: 'tytuł pracy',
  topicField: 'temat i opis (co zbadać, jakie metody, jakie dane)',
  document: 'rodzaj dokumentu',
  documents: { inzynierska: 'praca inżynierska (PŁ)', magisterska: 'praca magisterska (PŁ)', paper: 'artykuł IEEE' } satisfies Record<ExperimentDocument, string>,
  name: 'nazwa folderu',
  nameHint: 'adk/workspace/experiments/<nazwa> · data_słowa-tytułu',
  examples: 'Wstaw przykład z benchmarków',
  examplesTitle: 'Przykładowe tematy',
  examplesHint: 'Tematy zadań benchmarkowych; wybrany wypełnia formularz, który dalej możesz zmienić.',
  noExamples: 'Nie udało się odczytać tematów z main.py --list-examples.',
  question: 'Pytanie do Ciebie',
  tab: 'Pytania',
  history: 'Historia pytań i odpowiedzi',
  noHistory: 'Ten przebieg o nic nie pytał. Pytania pojawiają się, gdy przebieg ruszył z opcją „pytaj użytkownika”.',
  nothingWaiting: 'Nic nie czeka na Twoją odpowiedź.',
  unanswered: 'bez odpowiedzi',
  askedBy: (who: string) => `pyta ${who}`,
}
