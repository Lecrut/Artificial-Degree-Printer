import { execFile } from 'node:child_process'
import { mkdtemp, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { zipStore, type ZipEntry } from '#shared/utils/zip'
import { PYTHON } from './launcher'
import { sandboxOf } from './live'
import { REPO_ROOT } from './repo'
import { runPath } from './runLayout'
import type { RunSource } from './sources/types'
import { texOfZip } from './unzip'

const run = promisify(execFile)

// The template's files beside the thesis (the class, its style files and logos), not the PDF built from it.
const TEMPLATE_FILE = /\.(cls|sty|bst|png|jpg|pdf)$/i

// How to compile the zip; the same text as `adk/orchestration/run/pause.py` (EXPORT_README).
const EXPORT_README = `Praca w LaTeX-u - jak ją skompilować

Overleaf: New Project -> Upload Project -> ten plik zip.
Potem Menu -> Compiler: XeLaTeX -> Recompile (pdfLaTeX też działa, XeLaTeX lepiej składa polskie znaki).

Lokalnie: xelatex thesis, bibtex thesis, xelatex thesis, xelatex thesis (albo: tectonic thesis.tex).

Komentarzy "%% adk:N.k" nie usuwaj: po nich harness rozpoznaje podrozdziały, gdy wgrasz poprawiony plik z powrotem.
`

/** The folder of a run's LaTeX: `thesis/` of a result folder, `workspace/` of a sandbox. */
export const texFolder = (source: RunSource) => (source.kind === 'live' ? 'workspace' : 'thesis')

/** The thesis of a sandbox as it stands now, as the zip a pause exports (`scripts/export_latex.py`): the harness keeps its
 *  LaTeX only from the first PDF on, after the defense. Null when it cannot be rendered. */
async function liveZip(task: string): Promise<Buffer | null> {
  const folder = await mkdtemp(join(tmpdir(), 'adk-latex-'))
  const out = join(folder, 'praca.zip')
  try {
    await run(PYTHON, ['scripts/export_latex.py', join(sandboxOf(task), task), out], { cwd: REPO_ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, timeout: 60_000 })
    return await readFile(out)
  }
  catch (e) {
    console.error(`[latex] ${task}: ${(e as Error).message}`)
    return null
  }
  finally {
    await rm(folder, { recursive: true, force: true })
  }
}

/** The LaTeX the author downloads: the compiled thesis (values in place of the pointers, the `%% adk:` marks of runs
 *  from 9.12 on), as `thesis.tex`, null when the run has none yet. Of a live run: rendered from its text now. */
export async function exportedTex(source: RunSource, task: string): Promise<Buffer | null> {
  if (source.kind === 'live') {
    const zip = await liveZip(task)
    const tex = zip && texOfZip(zip)
    if (tex) return Buffer.from(tex, 'utf-8')
  }
  const folder = texFolder(source)
  return await source.readBytes(task, `${folder}/thesis.compiled.tex`) ?? source.readBytes(task, `${folder}/thesis.tex`)
}

/** A thesis to download: written text (`thesis.md`, there only once a writer wrote) and its LaTeX. Before that the
 *  LaTeX would be the bare template, nothing to edit. The text of a live run is enough: its LaTeX is made on download. */
export async function hasThesisLatex(source: RunSource, task: string): Promise<boolean> {
  if (!await source.readText(task, runPath(source.kind, 'thesis'))) return false
  return source.kind === 'live' || Boolean(await exportedTex(source, task))
}

/** The thesis of a run as a zip that compiles on its own: LaTeX, bibliography, figures, class. */
export async function thesisZip(source: RunSource, task: string): Promise<Uint8Array | null> {
  if (!(await hasThesisLatex(source, task))) return null
  const live = source.kind === 'live' ? await liveZip(task) : null
  if (live) return live
  const tex = await exportedTex(source, task)
  if (!tex) return null
  const folder = texFolder(source)
  const entries: ZipEntry[] = [{ name: 'thesis.tex', data: tex }, { name: 'README.txt', data: Buffer.from(EXPORT_README, 'utf-8') }]
  const add = async (rel: string, name: string) => {
    const data = await source.readBytes(task, rel)
    if (data) entries.push({ name, data })
  }
  await add(`${folder}/references.bib`, 'references.bib')
  for (const name of await source.listDir(task, folder)) {
    if (TEMPLATE_FILE.test(name) && name !== 'thesis.pdf') await add(`${folder}/${name}`, name)
  }
  for (const name of await source.listDir(task, `${folder}/figures`)) await add(`${folder}/figures/${name}`, `figures/${name}`)
  return zipStore(entries)
}
