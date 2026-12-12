import { describe, expect, it } from 'bun:test'
import { latexChanges, markedParts, plainWords } from './latexChanges'

const TEX = [
  '\\documentclass{report}',
  '\\begin{document}',
  '%% adk:3',
  '\\chapter{Metoda}',
  'Wstęp rozdziału o metodzie badawczej.',
  '%% adk:3.1',
  '\\section{Cel}',
  'Celem jest 50\\% więcej przypadków \\cite{a2024} niż w \\textbf{pracy bazowej} z roku 2024.',
  '',
  'Drugi akapit zostaje taki sam jak był.',
  '%% adk:3.2',
  '\\section{Algorytm}',
  'Algorytm działa w czasie 0.91 s na zbiorze testowym.',
  '\\bibliography{references}',
  '\\end{document}',
].join('\n')

describe('the corrected LaTeX as changes of the text', () => {
  it('splits the parts by their marks, without the preamble and the bibliography', () => {
    const parts = markedParts(TEX)
    expect([...parts.keys()]).toEqual(['3', '3.1', '3.2'])
    expect(parts.get('3.2')).not.toContain('bibliography')
  })

  it('reads the words as the thesis shows them', () => {
    expect(plainWords('Celem jest 50\\% \\cite{a} w \\textbf{pracy \\emph{bazowej}}~z roku. % uwaga')).toEqual(['Celem', 'jest', '50%', 'w', 'pracy', 'bazowej', 'z', 'roku.'])
  })

  it('gives each change of words with words around it, in its section', () => {
    const edited = TEX.replace('więcej przypadków', 'więcej poprawnie rozwiązanych przypadków').replace('0.91 s', '0.91 s (liniowo)')
    expect(latexChanges(TEX, edited)).toEqual([
      { section: '3.1', passage: '50% więcej przypadków niż', replacement: '50% więcej poprawnie rozwiązanych przypadków niż', comment: '', source: 'latex' },
      { section: '3.2', passage: '0.91 s na zbiorze', replacement: '0.91 s (liniowo) na zbiorze', comment: '', source: 'latex' },
    ])
  })

  it('joins changes a word or two apart, and keeps a deletion', () => {
    const edited = TEX.replace('Celem jest 50\\% więcej', 'Celem było 50\\% mniej').replace('Drugi akapit zostaje taki sam jak był.', '')
    const found = latexChanges(TEX, edited)
    expect(found.map(c => [c.passage, c.replacement])).toEqual([
      ['Celem jest 50% więcej', 'Celem było 50% mniej'],
      ['Drugi akapit zostaje taki sam jak był.', ''],
    ])
  })

  it('a change of the markup alone is one change of its LaTeX lines; nothing changed is no change', () => {
    const edited = TEX.replace('\\textbf{pracy bazowej}', '\\emph{pracy bazowej}')
    expect(latexChanges(TEX, edited)).toEqual([{
      section: '3.1',
      passage: 'Celem jest 50\\% więcej przypadków \\cite{a2024} niż w \\textbf{pracy bazowej} z roku 2024.',
      replacement: 'Celem jest 50\\% więcej przypadków \\cite{a2024} niż w \\emph{pracy bazowej} z roku 2024.',
      comment: '',
      source: 'markup',
    }])
    expect(latexChanges(TEX, TEX.replace('Wstęp rozdziału', 'Wstęp   rozdziału'))).toEqual([])
    const figure = TEX.replace('Drugi akapit zostaje taki sam jak był.', 'Drugi akapit zostaje taki sam jak był.\n\\begin{figure}\\end{figure}')
    expect(latexChanges(TEX, figure)[0]?.passage).toBe('Drugi akapit zostaje taki sam jak był.')
  })
})
