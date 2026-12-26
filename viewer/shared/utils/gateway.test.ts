import { describe, expect, test } from 'bun:test'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'

const VIEWER = join(import.meta.dir, '..', '..')

describe('the gateway of the deployed viewer', () => {
  // The queue's PATCH was not on the list: on web.app the browser refused it ("Failed to fetch"), locally it worked.
  test('lets the browser send every method the server answers', () => {
    const files = [...new Bun.Glob('**/*.ts').scanSync(join(VIEWER, 'server', 'api'))]
    const used = new Set(files.map(f => /\.(get|post|put|patch|delete)\.ts$/.exec(f)?.[1]?.toUpperCase()).filter(m => m !== undefined))
    const gateway = readFileSync(join(VIEWER, '..', 'scripts', 'cloud', 'gateway', 'index.mjs'), 'utf-8')
    const allowed = /Allow-Methods', '([^']+)'/.exec(gateway)![1]!.split(', ')
    expect(used.has('PATCH')).toBe(true)
    expect([...used].filter(m => !allowed.includes(m))).toEqual([])
  })
})
