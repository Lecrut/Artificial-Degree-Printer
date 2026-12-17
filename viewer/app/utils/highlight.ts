// The review shown in the rendered thesis like in a shared document (Vuetify colour classes, no own CSS): a commented
// passage in `<mark>`, a changed one struck through in `<del>` with the author's words after it in `<ins>`, even where
// it crosses paragraphs, links or pointers. One pass over the text places them all: the thesis is long, and one walk of
// every character per comment made reviewer mode lag.
export const COMMENT_ATTR = 'data-comment'
const ADDED_ATTR = 'data-added' // the author's words, not the thesis's: taken out again before the next placing

export interface Pinned {
  id: string
  passage: string
  /** Which occurrence of the passage in the thesis was selected (0 = the first; none in older drafts). */
  occurrence?: number
  /** A change of the text: what follows the struck passage ('' only strikes it). */
  replacement?: string
}

/** Takes every mark out again, leaving the text as rendered. */
export function clearMarks(root: HTMLElement): void {
  root.querySelectorAll(`[${ADDED_ATTR}]`).forEach(el => el.remove())
  root.querySelectorAll(`[${COMMENT_ATTR}]`).forEach(mark => mark.replaceWith(...mark.childNodes))
  root.normalize()
}

const isSpace = (code: number) => code === 32 || (code >= 9 && code <= 13) || code === 160 || code === 0x202F || code === 0x2009

/** The thesis text the way passages are looked up: each run of white space one space, none at the start. */
export const flatText = (text: string) => text.replace(/\s+/g, ' ').replace(/^ /, '')

/** Where `passage` stands the `n`-th time in `text` (0 = the first), or -1. */
export function nthIndex(text: string, passage: string, n: number): number {
  let at = -1
  for (let k = 0; k <= n; k++) {
    at = text.indexOf(passage, at + 1)
    if (at < 0) return -1
  }
  return at
}

/** Which occurrence of `passage` a selection starting `before` characters into the (flat) text is: the one at or
 *  after that point. A passage repeated in the thesis was marked at its first occurrence, wherever it was selected. */
export function occurrenceAt(text: string, passage: string, before: number): number {
  let n = 0
  for (let at = text.indexOf(passage); at >= 0 && at < before; at = text.indexOf(passage, at + 1)) n++
  return n
}

/** The rendered thesis as text, without the author's added words (`<ins>`): what `markPassages` searches. */
export function cleanText(root: Node): string {
  const copy = root.cloneNode(true) as Element | DocumentFragment
  copy.querySelectorAll(`[${ADDED_ATTR}]`).forEach(el => el.remove())
  return copy.textContent ?? ''
}

/** Places each passage at the occurrence that was selected (white space as one space); the ids placed. Not placed: the
 *  other view of pointers/values, a thesis rewritten since, or a passage overlapping one placed before it. */
export function markPassages(root: HTMLElement, pinned: readonly Pinned[]): string[] {
  // The text of the thesis with each run of white space as one space, and where each of its characters came from.
  const nodes: Text[] = []
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
  while (walker.nextNode()) nodes.push(walker.currentNode as Text)
  const chars: string[] = []
  const fromNode: number[] = []
  const fromOffset: number[] = []
  let space = true
  nodes.forEach((node, n) => {
    const data = node.data
    for (let i = 0; i < data.length; i++) {
      const blank = isSpace(data.charCodeAt(i))
      if (blank && space) continue
      space = blank
      chars.push(blank ? ' ' : data[i]!)
      fromNode.push(n)
      fromOffset.push(i)
    }
  })
  const text = chars.join('')

  const found: { start: number, end: number, p: Pinned }[] = []
  for (const p of pinned) {
    const wanted = p.passage.replace(/\s+/g, ' ').trim()
    const at = wanted ? nthIndex(text, wanted, p.occurrence ?? 0) : -1
    if (at >= 0) found.push({ start: at, end: at + wanted.length - 1, p })
  }
  found.sort((a, b) => a.start - b.start)
  const kept = found.filter((f, k) => !found.slice(0, k).some(e => e.end >= f.start))
  // From the last to the first: splitting a text node leaves everything before the split where it was.
  for (const { start, end, p } of [...kept].reverse()) wrap(nodes, fromNode[start]!, fromOffset[start]!, fromNode[end]!, fromOffset[end]!, p)
  return kept.map(f => f.p.id)
}

function wrap(nodes: Text[], first: number, start: number, last: number, end: number, p: Pinned): void {
  const change = p.replacement !== undefined
  let after: Element | null = null
  for (let n = last; n >= first; n--) {
    const node = nodes[n]!
    const a = n === first ? start : 0
    const b = n === last ? end + 1 : node.data.length
    if (b <= a || !node.data.slice(a, b).trim()) continue
    const piece = a > 0 ? node.splitText(a) : node
    if (b - a < piece.data.length) piece.splitText(b - a)
    const mark = document.createElement(change ? 'del' : 'mark')
    mark.setAttribute(COMMENT_ATTR, p.id)
    mark.className = change ? 'text-error cursor-pointer' : 'bg-warning cursor-pointer'
    piece.replaceWith(mark)
    mark.appendChild(piece)
    after ??= mark
  }
  if (change && p.replacement && after) {
    const added = document.createElement('ins')
    added.setAttribute(COMMENT_ATTR, p.id)
    added.setAttribute(ADDED_ATTR, '')
    added.className = 'text-success cursor-pointer ms-1'
    added.textContent = p.replacement
    after.after(added)
  }
}
