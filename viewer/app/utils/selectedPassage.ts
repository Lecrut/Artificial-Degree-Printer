import { headingSection } from '#shared/utils/thesisComments'

export interface SelectedPassage {
  section: string
  passage: string
  /** Where to open the comment box: the middle of the selection's bottom edge (viewport coordinates). */
  at: [x: number, y: number]
}

/** The passage selected inside `root` (the rendered thesis) and the section of the nearest numbered heading above it;
 *  null for no selection, one outside the thesis, or one above the first numbered heading. */
export function selectedPassage(root: HTMLElement): SelectedPassage | null {
  const selection = window.getSelection()
  const passage = selection?.toString().replace(/\s+/g, ' ').trim() ?? ''
  const range = selection && selection.rangeCount ? selection.getRangeAt(0) : null
  if (!passage || !range || !root.contains(range.startContainer)) return null
  // The block of the thesis the selection starts in (a direct child of the rendered document), then back up to a heading.
  let block: Element | null = range.startContainer instanceof Element ? range.startContainer : range.startContainer.parentElement
  while (block && block.parentElement !== root) block = block.parentElement
  for (let el = block; el; el = el.previousElementSibling) {
    const heading = /^H([1-6])$/.exec(el.tagName)
    const section = heading ? headingSection(Number(heading[1]), el.textContent ?? '') : null
    if (section) {
      const box = range.getBoundingClientRect()
      return { section, passage, at: [box.left + box.width / 2, box.bottom] }
    }
  }
  return null
}
