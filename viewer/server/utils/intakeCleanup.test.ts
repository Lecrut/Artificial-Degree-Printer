import { expect, test } from 'bun:test'
import { mkdir, mkdtemp, readdir, rm, utimes, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { dropOldIntakes } from './intakeCleanup'

test('an intake older than a day is dropped, a fresh one stays', async () => {
  const root = await mkdtemp(join(tmpdir(), 'adk-intake-'))
  try {
    for (const id of ['old', 'fresh']) {
      await mkdir(join(root, id, 'project'), { recursive: true })
      await writeFile(join(root, id, 'project', 'main.py'), 'x = 1\n')
    }
    const twoDaysAgo = new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
    await utimes(join(root, 'old'), twoDaysAgo, twoDaysAgo)
    await dropOldIntakes(root)
    expect(await readdir(root)).toEqual(['fresh'])
  }
  finally {
    await rm(root, { recursive: true, force: true })
  }
})

test('no intake folder yet is fine', async () => {
  await dropOldIntakes(join(tmpdir(), 'adk-intake-missing'))
})
