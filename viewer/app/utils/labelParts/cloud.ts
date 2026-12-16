import type { MachinePhase } from '#shared/types/machine'

// The login and the cloud VM of the deployed viewer (ARCHITECTURE.md §13a).
export const cloudLabels = {
  auth: {
    title: 'Zaloguj się',
    subtitle: 'Konto zakłada właściciel viewera.',
    email: 'E-mail',
    password: 'Hasło',
    login: 'Zaloguj',
    forgot: 'Nie pamiętam hasła',
    emailFirst: 'Wpisz najpierw swój e-mail — wyślemy na niego link do zmiany hasła.',
    resetSent: 'Jeśli to konto istnieje, link do zmiany hasła jest już w skrzynce.',
    logout: 'Wyloguj',
    errors: {
      'auth/invalid-credential': 'Zły e-mail albo hasło.',
      'auth/invalid-email': 'To nie wygląda na adres e-mail.',
      'auth/user-disabled': 'To konto jest wyłączone.',
      'auth/too-many-requests': 'Za dużo prób. Spróbuj za kilka minut albo zmień hasło.',
      'auth/network-request-failed': 'Brak połączenia z Firebase.',
      'other': 'Nie udało się. Spróbuj ponownie.',
    } as Record<string, string>,
  },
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
