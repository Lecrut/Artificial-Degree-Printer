import type { ProjectFileGroup } from '#shared/utils/projectFiles'

export const filesLabels = {
  groups: { modules: 'Moduły', tests: 'Testy' } satisfies Record<ProjectFileGroup, string>,
  states: {
    spec: 'w planie',
    stub: 'szkielet',
    impl: 'napisany',
    written: 'napisany',
    drafted: 'szkic',
    verified: 'zweryfikowany',
    stale: 'nieaktualny',
    failed: 'padł',
  } as Record<string, string>,
  entry: 'eksperyment',
  skeleton: 'tylko szkielet',
  missing: 'brak pliku',
  lines: (n: number) => `${n} linii`,
  summary: (written: number, all: number) => `${written} z ${all} plików napisanych (poza szkieletem)`,
  empty: 'Plan tego przebiegu nie ma jeszcze plików kodu.',
  noFile: 'Tego pliku jeszcze nie ma w przebiegu (albo ten commit nie zachował kodu).',
  live: 'odświeża się na żywo',
}
