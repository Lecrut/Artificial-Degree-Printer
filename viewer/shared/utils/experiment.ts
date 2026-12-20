import type { ExperimentDocument, ExperimentLanguage } from '../types/experiment'

/** The folder name of an experiment: a date, then words of the title (`2026-12-02_q-learning-kolko-krzyzyk`). */
export const EXPERIMENT_NAME = /^\d{4}-\d{2}-\d{2}_[a-z0-9]+(-[a-z0-9]+)*$/
export const EXPERIMENT_DOCUMENTS: readonly ExperimentDocument[] = ['inzynierska', 'magisterska', 'paper']
export const EXPERIMENT_LANGUAGES: readonly ExperimentLanguage[] = ['pl', 'en']

const MAX_WORDS = 4
const MIN_WORD = 3
const POLISH: Record<string, string> = { ą: 'a', ć: 'c', ę: 'e', ł: 'l', ń: 'n', ó: 'o', ś: 's', ź: 'z', ż: 'z' }

/** A name for a new experiment from its title: the date of `now` and up to four words of three letters or more. */
export function experimentName(title: string, now: Date): string {
  const plain = title.toLowerCase().replace(/[ąćęłńóśźż]/g, ch => POLISH[ch] ?? ch).normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  const words = plain.split(/[^a-z0-9]+/).filter(word => word.length >= MIN_WORD).slice(0, MAX_WORDS)
  return `${now.toISOString().slice(0, 10)}_${words.join('-') || 'eksperyment'}`
}


/** The tasks of a commit or of the results on disk: the benchmarks first, then the theses pasted in the viewer — a
 *  subsection of each history card (a day's commit holds both). */
export function splitTasks<T extends { task: string }>(tasks: readonly T[]): { benchmarks: T[], own: T[] } {
  return { benchmarks: tasks.filter(t => !EXPERIMENT_NAME.test(t.task)), own: tasks.filter(t => EXPERIMENT_NAME.test(t.task)) }
}
