import { describe, expect, it } from 'bun:test'
import { checkComments, checkReview, commentsKey, headingSection, onText, pinned, reviewNotes } from './thesisComments'

describe('thesis review', () => {
  it('reads the section from the heading above the passage', () => {
    expect(headingSection(3, '3.2 Algorytm')).toBe('3.2')
    expect(headingSection(3, '4.2.1 Istota współczynnika ε')).toBe('4.2')
    expect(headingSection(2, 'Rozdział 3: Metoda badawcza')).toBe('3')
    expect(headingSection(2, 'Chapter 1: Introduction')).toBe('1')
    expect(headingSection(2, 'Braki i ograniczenia realizacji')).toBeNull()
    expect(headingSection(4, 'Uwagi')).toBeNull()
  })

  it('keeps one draft per run, safe as a file name', () => {
    expect(commentsKey('04_federated_learning', '2026-12-11T16:18:28+00:00')).toBe('04_federated_learning__2026-12-11T16_18_28_00_00')
  })

  it('keeps comments with words: on a passage with its section, general without one', () => {
    const kept = checkComments([
      { id: 'a', section: '3.2', passage: 'Algorytm\n  daje F1', comment: ' Z czym porównujesz? ' },
      { id: 'b', section: 'x', comment: 'bez miejsca' },
      { id: 'c', section: '3', comment: '' },
      { id: 'd', section: '', passage: 'zgubione', comment: 'Za krótka praca.' },
    ])
    expect(kept).toEqual([
      { id: 'a', section: '3.2', passage: 'Algorytm daje F1', comment: 'Z czym porównujesz?' },
      { id: 'd', section: '', passage: '', comment: 'Za krótka praca.' },
    ])
    expect(checkComments('nope')).toBeNull()
  })

  it('keeps a change of the text with its section, passage and replacement; an empty replacement deletes', () => {
    const kept = checkComments([
      { id: 'a', section: '3.2', passage: 'stary  tekst', replacement: ' nowy\ntekst ', comment: 'x', source: 'latex' },
      { id: 'b', section: '3.2', passage: 'do usunięcia', replacement: '', source: 'other' as never },
      { id: 'c', section: '', passage: 'bez miejsca', replacement: 'x' },
      { id: 'd', section: '3.2', passage: '', replacement: 'bez fragmentu' },
    ])
    expect(kept).toEqual([
      { id: 'a', section: '3.2', passage: 'stary tekst', comment: '', replacement: 'nowy tekst', source: 'latex' },
      { id: 'b', section: '3.2', passage: 'do usunięcia', comment: '', replacement: '' },
    ])
    expect(onText(kept!)).toEqual([])
    expect(pinned(kept!)).toHaveLength(2)
  })

  it('reads a review with its file, and an old draft of bare comments', () => {
    expect(checkReview({ comments: [], file: { id: '0123456789ab', name: 'praca.zip', size: 10 } })?.file?.name).toBe('praca.zip')
    expect(checkReview({ comments: [], file: { id: '../x', name: 'x' } })?.file).toBeNull()
    expect(checkReview([{ section: '1', comment: 'ok' }])?.comments).toHaveLength(1)
    expect(checkReview('nope')).toBeNull()
  })

  it('sends the general comments as notes, before what was typed', () => {
    const comments = [{ id: 'a', section: '', passage: '', comment: 'Ogólnie za krótko.' }, { id: 'b', section: '1.1', passage: 'x', comment: 'tu' }]
    expect(reviewNotes(comments, ' A wnioski? ')).toBe('Ogólnie za krótko.\n\nA wnioski?')
  })
})
