import { describe, expect, test } from 'bun:test'
import { importExtension, importProblem, MAX_IMPORT_BYTES, thesisWritten } from './authorImport'

describe('importProblem', () => {
  test('takes the LaTeX or the zip of the export, whatever the case of the name', () => {
    expect(importProblem('thesis.tex', 10)).toBeNull()
    expect(importProblem('Praca.ZIP', 10)).toBeNull()
  })
  test('refuses another file, an empty one and a huge one', () => {
    expect(importProblem('thesis.pdf', 10)).toBe('extension')
    expect(importProblem('thesis.tex', 0)).toBe('empty')
    expect(importProblem('praca.zip', MAX_IMPORT_BYTES + 1)).toBe('size')
  })
  test('names the file by what the harness reads', () => {
    expect(importExtension('a.ZIP')).toBe('.zip')
    expect(importExtension('a.tex')).toBe('.tex')
  })
})

describe('formatBytes', () => {
  test('a file size the author reads at a glance', async () => {
    const { formatBytes } = await import('./format')
    expect([formatBytes(512), formatBytes(20_480), formatBytes(3 * 1024 * 1024)]).toEqual(['512 B', '20 kB', '3.0 MB'])
  })
})

describe('thesisWritten', () => {
  test('is false until a writer drafts some part of the thesis', () => {
    const code = { ts: '1', event: 'VERTEX_STATE', vertex: 'src/agent.py', state: 'verified' }
    expect(thesisWritten([code])).toBe(false)
    expect(thesisWritten([code, { ts: '2', event: 'VERTEX_STATE', vertex: 'thesis.md#ch1', state: 'failed' }])).toBe(false)
    expect(thesisWritten([code, { ts: '3', event: 'VERTEX_STATE', vertex: 'thesis.md#ch1.2', state: 'drafted' }])).toBe(true)
  })
})
