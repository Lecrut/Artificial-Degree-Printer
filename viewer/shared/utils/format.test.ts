import { afterAll, beforeAll, expect, test } from 'bun:test'
import { dayOf } from './audit'
import { formatClock, formatDate } from './format'

const zone = process.env.TZ
beforeAll(() => { process.env.TZ = 'Europe/Warsaw' })
afterAll(() => {
  if (zone === undefined) delete process.env.TZ
  else process.env.TZ = zone
})

test('a time of the logs (UTC) is shown in the local zone, in winter and in summer, with its day', () => {
  expect(formatClock('2026-12-29T21:40:12+00:00')).toBe('22:40:12')
  expect(formatDate('2026-12-29T23:30:00.123Z')).toBe('2026-12-30 00:30')
  expect(formatDate('2026-07-01T10:00:00Z')).toBe('2026-07-01 12:00')
  expect(dayOf('2026-12-29T23:30:00Z')).toBe('2026-12-30')
})

test('a time already in Polish time or without a zone stays', () => {
  expect(formatDate('2026-11-18T22:10:00+01:00')).toBe('2026-11-18 22:10')
  expect(formatClock('2026-11-14T09:05:01')).toBe('09:05:01')
  expect(dayOf('2026-11-14')).toBe('2026-11-14')
  expect(formatDate(null)).toBe('')
})
