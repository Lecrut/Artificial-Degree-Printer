import type { MachinePhase } from '#shared/types/machine'
import { authLabels } from './auth'

// The login and the cloud VM of the deployed viewer (ARCHITECTURE.md §13a).
export const cloudLabels = {
  auth: authLabels,
  machine: {
    title: 'Maszyna w chmurze',
    phases: {
      unknown: 'sprawdzam stan maszyny…',
      off: 'wyłączona — włącz ją, żeby zobaczyć przebieg na żywo albo coś uruchomić',
      starting: 'uruchamia się — serwer viewera wstaje (zwykle 1–2 min)',
      ready: 'działa — po 30 min bez przebiegu i bez otwartego podglądu wyłączy się sama',
      stopping: 'wyłącza się — wyniki idą na gałąź cloud-runs',
    } satisfies Record<MachinePhase, string>,
    start: 'Włącz',
    stop: 'Wyłącz',
    stopConfirm: 'Wyłączyć maszynę? Trwający przebieg zostanie przerwany; to, co zrobił, trafi na gałąź cloud-runs.',
  },
}
