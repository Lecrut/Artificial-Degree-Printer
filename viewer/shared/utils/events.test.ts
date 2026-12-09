import { describe, expect, test } from 'bun:test'
import { logChunk } from './events'

const encode = (...events: [string, string][]) => new TextEncoder().encode(events.map(([event, ts]) => `${JSON.stringify({ ts, event })}\n`).join(''))
const names = (chunk: ReturnType<typeof logChunk>) => chunk.events.map(e => e.event)

describe('logChunk', () => {
  test('reads only complete lines appended since the last read', () => {
    const first = logChunk(encode(['RUN_START', '1'], ['RUN_END', '2']), 0)
    expect(names(first)).toEqual(['RUN_START', 'RUN_END'])
    const grown = new Uint8Array([...encode(['RUN_START', '1'], ['RUN_END', '2'], ['X', '3']), ...new TextEncoder().encode('{"half')])
    const more = logChunk(grown, first.offset, first.head)
    expect([more.rewritten, names(more)]).toEqual([false, ['X']])
  })

  test('starts over when the same task writes its log anew: started again (longer) or resumed from a snapshot (shorter)', () => {
    const old = logChunk(encode(['RUN_START', '1'], ['RUN_END', '2']), 0)
    const again = logChunk(encode(['RUN_START', '9'], ['A', '10'], ['B', '11'], ['C', '12']), old.offset, old.head)
    expect([again.rewritten, names(again)]).toEqual([true, ['RUN_START', 'A', 'B', 'C']])
    const cut = logChunk(encode(['RUN_START', '9']), again.offset, again.head)
    expect([cut.rewritten, names(cut)]).toEqual([true, ['RUN_START']])
    const gone = logChunk(null, cut.offset, cut.head)
    expect([gone.rewritten, gone.offset]).toEqual([true, 0])
  })
})
