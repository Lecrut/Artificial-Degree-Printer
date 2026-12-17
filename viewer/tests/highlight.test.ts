import { describe, expect, it } from 'bun:test'
import { flatText, nthIndex, occurrenceAt } from '../app/utils/highlight'

// A passage repeated in the thesis was marked at its first occurrence, wherever the author selected it (17.12).
describe('the selected occurrence of a passage', () => {
  const text = flatText('  Wyniki są dobre.\n\nPotem:   Wyniki są dobre. I znowu Wyniki są dobre.')

  it('is the one at the selection', () => {
    const second = text.indexOf('Wyniki', 1)
    expect(occurrenceAt(text, 'Wyniki są dobre', 0)).toBe(0)
    expect(occurrenceAt(text, 'Wyniki są dobre', second)).toBe(1)
    expect(occurrenceAt(text, 'Wyniki są dobre', text.lastIndexOf('Wyniki'))).toBe(2)
  })

  it('is found again where it was selected, not at the first', () => {
    expect(nthIndex(text, 'Wyniki są dobre', 0)).toBe(0)
    expect(nthIndex(text, 'Wyniki są dobre', 2)).toBe(text.lastIndexOf('Wyniki'))
    expect(nthIndex(text, 'Wyniki są dobre', 3)).toBe(-1)
  })

  it('collapses white space the way the marks are placed', () => {
    expect(text.startsWith('Wyniki są dobre. Potem: Wyniki')).toBe(true)
  })
})
