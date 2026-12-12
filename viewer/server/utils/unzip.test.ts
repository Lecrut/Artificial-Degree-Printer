import { describe, expect, it } from 'bun:test'
import { zipStore } from '../../shared/utils/zip'
import { texOfZip } from './unzip'

describe('the TeX of an uploaded zip', () => {
  it('is its thesis.tex, or its only .tex', () => {
    const tex = 'Zażółć \\section{A}\n'.repeat(50)
    expect(texOfZip(Buffer.from(zipStore([{ name: 'praca/README.txt', data: Buffer.from('x') }, { name: 'praca/thesis.tex', data: Buffer.from(tex) }])))).toBe(tex)
    expect(texOfZip(Buffer.from(zipStore([{ name: 'moja.tex', data: Buffer.from(tex) }])))).toBe(tex)
    expect(texOfZip(Buffer.from(zipStore([{ name: 'a.tex', data: Buffer.from('a') }, { name: 'b.tex', data: Buffer.from('b') }])))).toBeNull()
    expect(texOfZip(Buffer.from('not a zip'))).toBeNull()
  })
})
