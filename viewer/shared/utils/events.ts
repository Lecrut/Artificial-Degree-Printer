import type { RunEvent } from '../types/run'
import { parseJsonLines } from './json'

/** Typed reads of the loosely typed fields of a run event. */
export function str(event: RunEvent, field: string): string {
  const value = event[field]
  return typeof value === 'string' ? value : value == null ? '' : String(value)
}

export function num(event: RunEvent, field: string): number {
  const value = Number(event[field])
  return Number.isFinite(value) ? value : 0
}

export function list(event: RunEvent, field: string): string[] {
  const value = event[field]
  return Array.isArray(value) ? value.map(item => (typeof item === 'string' ? item : JSON.stringify(item))) : []
}

export function count(events: RunEvent[], name: string): number {
  return events.filter(e => e.event === name).length
}

/** The events of an events.jsonl; a line cut off by a crash mid-write is skipped. */
export function parseJsonl(text: string): RunEvent[] {
  return parseJsonLines<RunEvent>(text)
}

/** What a reader of a growing `events.jsonl` reads next: the complete lines after `offset` (bytes) and the offset
 *  after them. `head` is the log's first line: when it is not the one read before (`since`), or the log is shorter
 *  than `offset`, the log was written anew — the same task started again or resumed (`resume.py` writes the history
 *  afresh) — and `rewritten` tells the reader to start over; the events are then the whole log. */
export function logChunk(bytes: Uint8Array | null, offset: number, since = '') {
  const decoder = new TextDecoder()
  const firstLine = bytes ? bytes.indexOf(0x0a) : -1
  const head = bytes && firstLine >= 0 ? decoder.decode(bytes.subarray(0, firstLine)) : ''
  const rewritten = offset > 0 && (!bytes || bytes.length < offset || (since !== '' && head !== since))
  const from = rewritten ? 0 : offset
  if (!bytes || bytes.length <= from) return { events: [] as RunEvent[], offset: from, head, rewritten }
  const fresh = bytes.subarray(from)
  const end = fresh.lastIndexOf(0x0a) + 1
  return { events: parseJsonl(decoder.decode(fresh.subarray(0, end))), offset: from + end, head, rewritten }
}
