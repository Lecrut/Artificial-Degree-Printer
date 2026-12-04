import { execFile } from 'node:child_process'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { promisify } from 'node:util'
import type { ExperimentExample, OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_DOCUMENTS, EXPERIMENT_NAME } from '#shared/utils/experiment'
import { parseJson } from '#shared/utils/json'
import { PYTHON } from './launcher'
import { EXPERIMENTS_DIR, REPO_ROOT } from './repo'

const run = promisify(execFile)
const DEFINITION = 'experiment.json'
const MAX_TOPIC = 20000

/** The own thesis of a launch request, checked and trimmed; null when it is not one `main.py` can run. */
export function ownThesis(body: Partial<OwnThesis> | null | undefined): OwnThesis | null {
  const title = String(body?.title ?? '').trim()
  const topic = String(body?.topic ?? '').trim()
  const document = body?.document as OwnThesis['document']
  const valid = EXPERIMENT_NAME.test(String(body?.name)) && title && topic.length <= MAX_TOPIC && EXPERIMENT_DOCUMENTS.includes(document)
  return valid ? { name: String(body!.name), title, topic, document } : null
}

export const experimentExists = (name: string) => readFile(join(REPO_ROOT, EXPERIMENTS_DIR, name, DEFINITION)).then(() => true, () => false)

/** Saves `experiment.json` in a new folder of `adk/workspace/experiments`; an existing name is refused, nothing is overwritten. */
export async function saveThesis(thesis: OwnThesis): Promise<void> {
  const folder = join(REPO_ROOT, EXPERIMENTS_DIR, thesis.name)
  if (await experimentExists(thesis.name)) {
    throw createError({ statusCode: 409, statusMessage: 'An experiment with this name already exists' })
  }
  await mkdir(folder, { recursive: true })
  const definition = { title: thesis.title, topic: thesis.topic, document: thesis.document, created_at: new Date().toISOString() }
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
