import { expect, test } from 'bun:test'
import { limiter } from './limit'
import { lruCache } from './lru'

test('no more than the limit runs at once, everything runs, a failure frees its place', async () => {
  const limit = limiter(2)
  let now = 0
  let most = 0
  const job = (n: number) => limit(async () => {
    most = Math.max(most, ++now)
    await Bun.sleep(1)
    now--
    if (n === 1) throw new Error('one fails')
    return n
  }).catch(() => -1)
  expect(await Promise.all([0, 1, 2, 3, 4, 5].map(job))).toEqual([0, -1, 2, 3, 4, 5])
  expect(most).toBe(2)
})

test('keeps the last used results and forgets a failed load', async () => {
  const cache = lruCache<string>(2)
  const loads: string[] = []
  const get = (key: string) => cache(key, async () => {
    loads.push(key)
    if (key === 'bad') throw new Error('bad')
    return key
  })
  for (const key of ['a', 'b', 'a', 'c', 'a', 'b']) await get(key)
  expect(loads).toEqual(['a', 'b', 'c', 'b'])
  for (let i = 0; i < 2; i++) await get('bad').catch(() => null)
  expect(loads.filter(k => k === 'bad')).toHaveLength(2)
})
