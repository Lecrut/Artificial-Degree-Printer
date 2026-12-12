import type { ThesisComment } from '../types/live'

// The corrected LaTeX read back into changes of the text (12.12): the parts marked `%% adk:N` / `%% adk:N.k` in the
// export, compared with the author's word by word, the way the thesis tab shows them — the passage struck through,
// the author's words after it. What changed in the markup alone (a `\textbf`, a figure) has no text to show: it is one
// change of the part's LaTeX (`markup`). The preamble, the bibliography and the marks themselves are the harness's to
// read from the file (`adk/orchestration/run/author_import.py`).
export type TextChange = Omit<ThesisComment, 'id'>

const MARK = /^%% adk:(\d+(?:\.\d+)?)\s*$/
const BACK = /^\\(?:bibliography\b|begin\{thebibliography\}|appendix\b|end\{document\})/
// Formatting around text, and a heading: the text stays.
const AROUND = /\\(?:textbf|textit|emph|underline|texttt|textsc|textrm|textsf|mbox|text|chapter|section|subsection|subsubsection|paragraph)\*?\{([^{}]*)\}/g
// References, labels, figures: nothing of them is in the rendered text.
const DROPPED = /\\(?:cite[tp]?|ref|eqref|autoref|cref|label|includegraphics|url|href)\*?(?:\[[^\]]*\])*\{[^{}]*\}/g
const MAX_CELLS = 4_000_000 // of the word table of one part (~2000 × 2000 words); a larger change is one change
const MIN_WORDS = 4 // of a passage: a shorter one is found in the wrong place of the text, so it takes words around it
const JOIN_GAP = 3 // changes fewer same words apart are one

/** The text of each marked part of a LaTeX (`3`: a chapter's heading and opening, `3.2`: a section). */
export function markedParts(tex: string): Map<string, string> {
  const parts = new Map<string, string[]>()
  let key: string | null = null
  for (const line of tex.split(/\r?\n/)) {
    const mark = MARK.exec(line.trim())
    if (mark) {
      key = mark[1]!
      if (!parts.has(key)) parts.set(key, [])
      continue
    }
    if (BACK.test(line.trim())) key = null
    if (key) parts.get(key)!.push(line)
  }
  return new Map([...parts].map(([k, lines]) => [k, lines.join('\n')]))
}

/** The words of a LaTeX as the rendered thesis shows them: no comments, commands, references or braces. */
export function plainWords(tex: string): string[] {
  let text = tex.replace(/(?<!\\)%.*$/gm, '').replace(/\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?/g, ' ').replace(DROPPED, ' ')
  for (let before = ''; before !== text;) {
    before = text
    text = text.replace(AROUND, '$1')
  }
  text = text.replace(/\\\\/g, ' ').replace(/~/g, ' ').replace(/\\([%&_#$])/g, '$1').replace(/\\[a-zA-Z]+\*?/g, ' ').replace(/[{}$]/g, '')
  return text.split(/\s+/).filter(Boolean)
}

type Hunk = [aStart: number, aEnd: number, bStart: number, bEnd: number]

/** Where `b` differs from `a`, word by word (the longest common subsequence of what lies between the same start and end). */
function hunks(a: readonly string[], b: readonly string[]): Hunk[] {
  let p = 0
  while (p < a.length && p < b.length && a[p] === b[p]) p++
  let s = 0
  while (s < a.length - p && s < b.length - p && a[a.length - 1 - s] === b[b.length - 1 - s]) s++
  const n = a.length - p - s
  const m = b.length - p - s
  if (!n && !m) return []
  if (n * m > MAX_CELLS) return [[p, p + n, p, p + m]]
  const w = m + 1
  const lcs = new Uint32Array((n + 1) * w)
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      lcs[i * w + j] = a[p + i] === b[p + j] ? lcs[(i + 1) * w + j + 1]! + 1 : Math.max(lcs[(i + 1) * w + j]!, lcs[i * w + j + 1]!)
    }
  }
  const out: Hunk[] = []
  let open: Hunk | null = null
  for (let i = 0, j = 0; i < n || j < m;) {
    if (i < n && j < m && a[p + i] === b[p + j]) {
      if (open) out.push(open)
      open = null
      i++
      j++
      continue
    }
    open ??= [p + i, p + i, p + j, p + j]
    if (j < m && (i === n || lcs[i * w + j + 1]! >= lcs[(i + 1) * w + j]!)) open[3] = p + ++j
    else open[1] = p + ++i
  }
  if (open) out.push(open)
  return out
}

/** Changes close together joined, and each passage given words around it up to `MIN_WORDS` (an insertion has none). */
function placed(found: Hunk[], aLength: number): Hunk[] {
  const joined: Hunk[] = []
  for (const h of found) {
    const last = joined.at(-1)
    if (last && h[0] - last[1] < JOIN_GAP) joined[joined.length - 1] = [last[0], h[1], last[2], h[3]]
    else joined.push([...h])
  }
  return joined.map((h, k) => {
    const floor = k ? joined[k - 1]![1] : 0
    const ceiling = k < joined.length - 1 ? joined[k + 1]![0] : aLength
    const out: Hunk = [...h]
    for (let left = true; out[1] - out[0] < MIN_WORDS && (out[0] > floor || out[1] < ceiling); left = !left) {
      if (left && out[0] > floor) {
        out[0]--
        out[2]--
      }
      else if (out[1] < ceiling) {
        out[1]++
        out[3]++
      }
    }
    return out
  })
}

/** The lines of a part that changed, for a change in its markup only. */
function changedLines(before: string, after: string): [string, string] {
  const a = before.split('\n')
  const b = after.split('\n')
  let p = 0
  while (p < a.length && p < b.length && a[p] === b[p]) p++
  let s = 0
  while (s < a.length - p && s < b.length - p && a[a.length - 1 - s] === b[b.length - 1 - s]) s++
  // Lines only added (a figure): the line before them is the passage they follow.
  if (p + s === a.length) {
    if (p > 0) p--
    else s--
  }
  return [a.slice(p, a.length - s).join('\n'), b.slice(p, b.length - s).join('\n')]
}

/** The author's changes of the text: the exported LaTeX against the corrected one, part by part. */
export function latexChanges(exported: string, edited: string): TextChange[] {
  const after = markedParts(edited)
  const found: TextChange[] = []
  for (const [section, before] of markedParts(exported)) {
    const now = after.get(section)
    if (now === undefined || before.split(/\s+/).join(' ').trim() === now.split(/\s+/).join(' ').trim()) continue
    const a = plainWords(before)
    const b = plainWords(now)
    const words = hunks(a, b)
    if (!words.length) {
      const [passage, replacement] = changedLines(before, now)
      found.push({ section, passage, replacement, comment: '', source: 'markup' })
      continue
    }
    for (const [a0, a1, b0, b1] of placed(words, a.length)) {
      found.push({ section, passage: a.slice(a0, a1).join(' '), replacement: b.slice(b0, b1).join(' '), comment: '', source: 'latex' })
    }
  }
  return found
}
