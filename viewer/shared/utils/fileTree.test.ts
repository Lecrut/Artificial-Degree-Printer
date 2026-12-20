import { describe, expect, test } from 'bun:test'
import { fileTree } from './fileTree'

describe('fileTree', () => {
  test('nests files under their folders, folders before files', () => {
    const tree = fileTree(['config.py', 'adk/agents/seed_coder.md', 'adk/core.py', 'adk/cache/*.json'])
    expect(tree.map(n => n.title)).toEqual(['adk', 'config.py'])
    const adk = tree[0]!.children!
    expect(adk.map(n => n.title)).toEqual(['agents', 'cache', 'core.py'])
    expect(adk[1]!.children![0]).toEqual({ id: 'adk/cache/*.json', title: '*.json' })
  })
})
