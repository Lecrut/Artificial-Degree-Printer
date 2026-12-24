import { execFile } from 'node:child_process'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { promisify } from 'node:util'
import type { ExperimentExample, IntakeMark, OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_DOCUMENTS, EXPERIMENT_LANGUAGES, EXPERIMENT_NAME } from '#shared/utils/experiment'
import { INTAKE_ID } from '#shared/utils/intake'
import { INTAKE_ROLES } from '#shared/utils/intakeFolders'
import { parseJson } from '#shared/utils/json'
import { copyIntake } from './intake'
import { PYTHON } from './launcher'
import { EXPERIMENTS_DIR, REPO_ROOT } from './repo'

const run = promisify(execFile)
const DEFINITION = 'experiment.json'
const MAX_TOPIC = 20000
const MAX_EXCLUDED = 500

/** A folder of the project as the audit names it: relative, inside the project, no `..`. */
export const isFolderPath = (path: unknown): path is string =>
  typeof path === 'string' && path.length > 0 && path.length < 300 && !path.startsWith('/') && !/\\|:/.test(path) && !path.split('/').includes('..')

/** The own thesis of a launch request, checked and trimmed; null when it is not one `main.py` can run. */
export function ownThesis(body: Partial<OwnThesis> | null | undefined): OwnThesis | null {
  const title = String(body?.title ?? '').trim()
  const topic = String(body?.topic ?? '').trim()
  const document = body?.document as OwnThesis['document']
  const language = EXPERIMENT_LANGUAGES.includes(body?.language as OwnThesis['language']) ? body!.language! : 'pl'
  const intake = body?.intake ? String(body.intake) : null
  const exclude = Array.isArray(body?.exclude) ? body.exclude.filter(isFolderPath).slice(0, MAX_EXCLUDED) : []
  const isMark = (entry: [string, unknown]): entry is [string, IntakeMark] => isFolderPath(entry[0]) && entry[1] !== 'skip' && (INTAKE_ROLES as unknown[]).includes(entry[1])
  const marks = Object.fromEntries(Object.entries(body?.marks ?? {}).filter(isMark).slice(0, MAX_EXCLUDED))
  const authorThesis = intake && isFolderPath(body?.authorThesis) ? body.authorThesis : null
  const valid = EXPERIMENT_NAME.test(String(body?.name)) && title && topic.length <= MAX_TOPIC && EXPERIMENT_DOCUMENTS.includes(document)
    && (!intake || INTAKE_ID.test(intake))
  return valid ? { name: String(body!.name), title, topic, document, language, intake, exclude, marks, authorThesis } : null
}

export const experimentExists = (name: string) => readFile(join(REPO_ROOT, EXPERIMENTS_DIR, name, DEFINITION)).then(() => true, () => false)

/** The name asked for, or with `-2`, `-3`… when an experiment or a queued run (`taken`) has it: the author no longer types the
 * name (it follows the title), so a second thesis of the same title on the same day gets its own folder. */
export async function freeName(name: string, taken: (candidate: string) => boolean): Promise<string> {
  for (let n = 1; ; n++) {
    const candidate = n === 1 ? name : `${name}-${n}`
    if (!taken(candidate) && !await experimentExists(candidate)) return candidate
  }
}

/** Saves `experiment.json` in a new folder of `adk/workspace/experiments` (with the author's project as `input/`, when
 * taken in); a folder that exists is never overwritten: the thesis takes a free name. */
export async function saveThesis(thesis: OwnThesis): Promise<void> {
  thesis.name = await freeName(thesis.name, () => false)
  const folder = join(REPO_ROOT, EXPERIMENTS_DIR, thesis.name)
  await mkdir(folder, { recursive: true })
  if (thesis.intake) await copyIntake(thesis.intake, folder)
  const definition = {
    title: thesis.title, topic: thesis.topic, document: thesis.document, language: thesis.language, ...(thesis.intake ? { input: 'input' } : {}), ...(thesis.exclude?.length ? { exclude: thesis.exclude } : {}), ...(Object.keys(thesis.marks).length ? { marks: thesis.marks } : {}), ...(thesis.authorThesis ? { author_thesis: thesis.authorThesis } : {}), created_at: new Date().toISOString(),
  }
  await writeFile(join(folder, DEFINITION), JSON.stringify(definition, null, 2), 'utf-8')
}

let examples: Promise<ExperimentExample[]> | null = null

/** The benchmark topics, from `main.py --list-examples` (read once; they change with the code). */
export function benchmarkExamples(): Promise<ExperimentExample[]> {
  examples ??= run(PYTHON, ['main.py', '--list-examples'], { cwd: REPO_ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8' } })
    .then(({ stdout }) => parseJson<ExperimentExample[]>(stdout) ?? [])
    .catch(() => {
      examples = null
      return []
    })
  return examples
}
