import type { HumanExchange, HumanQuestion } from '../types/experiment'
import type { RunEvent } from '../types/run'
import { list, str } from './events'

/** Every question the run asked the author (`HUMAN_ASKED`) with the answer, if one came (`HUMAN_ANSWERED`); newest first. */
export function humanExchanges(events: RunEvent[]): HumanExchange[] {
  const byId = new Map<string, HumanExchange>()
  for (const e of events) {
    const id = str(e, 'id')
    if (e.event === 'HUMAN_ASKED') {
      byId.set(id, { id, askedBy: str(e, 'asked_by'), question: str(e, 'question'), options: list(e, 'options'), askedAt: e.ts, choice: null, answeredAt: null })
    }
    const asked = byId.get(id)
    if (e.event === 'HUMAN_ANSWERED' && asked) Object.assign(asked, { choice: str(e, 'choice'), answeredAt: e.ts })
  }
  return [...byId.values()].reverse()
}

// Several options ticked come joined by it, in the order of the options (`adk/core/human.py::MULTI_SEPARATOR`).
export const MULTI_SEPARATOR = '; '

/** The answer as the harness takes it (`adk/core/human.py::accepted_answer`): an option (with `multiple`: several,
 *  joined), or own words where allowed. */
export function acceptedAnswer(question: Pick<HumanQuestion, 'options' | 'free_text' | 'multiple'>, choice: string): string | null {
  if (question.options.includes(choice)) return choice
  if (question.multiple && choice && choice.split(MULTI_SEPARATOR).every(part => question.options.includes(part))) return choice
  return question.free_text ? choice.trim() || null : null
}

/** The answer the author sends: the chosen options in their order, then their own words (when any). */
export function composeAnswer(options: readonly string[], chosen: readonly string[], own: string): string {
  return [...options.filter(option => chosen.includes(option)), own.trim()].filter(Boolean).join(MULTI_SEPARATOR)
}
