import type { HumanExchange } from '../types/experiment'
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
