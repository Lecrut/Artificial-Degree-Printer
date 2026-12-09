import { describe, expect, test } from 'bun:test'
import { crc32, zipStore } from './zip'

const text = (s: string) => new TextEncoder().encode(s)

describe('zipStore', () => {
  test('the CRC of the zip format', () => {
    expect(crc32(text('123456789'))).toBe(0xCBF43926)
  })

  test('local headers, the files as they are, a central directory naming them all', () => {
    const zip = zipStore([{ name: 'thesis.tex', data: text('\\chapter{Wstęp}') }, { name: 'figures/a.png', data: new Uint8Array([1, 2, 3]) }])
    const view = new DataView(zip.buffer)
    expect(view.getUint32(0, true)).toBe(0x04034B50)
    const end = zip.length - 22
    expect(view.getUint32(end, true)).toBe(0x06054B50)
    expect(view.getUint16(end + 10, true)).toBe(2)
    const body = new TextDecoder().decode(zip)
    expect(body).toContain('thesis.tex')
    expect(body).toContain('\\chapter{Wstęp}')
    expect(body).toContain('figures/a.png')
  })
})
