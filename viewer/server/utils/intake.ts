import { execFile } from 'node:child_process'
import { randomUUID } from 'node:crypto'
import { cp, mkdir, rm, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { promisify } from 'node:util'
import type { Intake, IntakeReport } from '#shared/types/experiment'
import { intakePath, MAX_INTAKE_BYTES } from '#shared/utils/intake'
import { parseJson } from '#shared/utils/json'
import { dropOldIntakes } from './intakeCleanup'
import { PYTHON } from './launcher'
import { REPO_ROOT } from './repo'

const run = promisify(execFile)
// The author's project before the start (§LXIV): `<id>/project` + `<id>/report.json`, copied to the experiment on launch.
const INTAKE_DIR = 'adk/workspace/intake'
const CLONE_TIMEOUT_MS = 120_000
const folderOf = (id: string) => join(REPO_ROOT, INTAKE_DIR, id)

async function newIntake(): Promise<{ id: string, folder: string }> {
  await dropOldIntakes(join(REPO_ROOT, INTAKE_DIR))
  const id = randomUUID().replace(/-/g, '').slice(0, 12)
  await mkdir(join(folderOf(id), 'project'), { recursive: true })
  return { id, folder: folderOf(id) }
}

/** The audit (`python -m adk.benchmarks.intake`; it also unpacks `upload.zip`). A failed audit drops the intake. */
async function audited(id: string, folder: string, source: string): Promise<Intake> {
  try {
    const { stdout } = await run(PYTHON, ['-m', 'adk.benchmarks.intake', folder], { cwd: REPO_ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, maxBuffer: 16 * 1024 * 1024 })
    const report = parseJson<IntakeReport>(stdout)
    if (!report) throw new Error('no report')
    return { id, source, report }
  }
  catch (e) {
    await rm(folder, { recursive: true, force: true })
    throw createError({ statusCode: 422, statusMessage: `The project could not be audited (${(e as Error).message.split('\n')[0]})` })
  }
}

/** Dropped files: one zip is unpacked by the audit, other files keep their folders (`src/model.py`). */
export async function intakeUpload(parts: { filename?: string, data: Buffer }[]): Promise<Intake> {
  const files = parts.filter(part => part.filename)
  const total = files.reduce((sum, part) => sum + part.data.length, 0)
  if (!files.length || total > MAX_INTAKE_BYTES) throw createError({ statusCode: 400, statusMessage: 'No files, or the project is too large' })
  const { id, folder } = await newIntake()
  const zip = files.length === 1 && files[0]!.filename!.toLowerCase().endsWith('.zip')
  for (const part of files) {
    const rel = zip ? null : intakePath(part.filename!)
    if (!zip && !rel) continue
    const path = zip ? join(folder, 'upload.zip') : join(folder, 'project', rel!)
    await mkdir(dirname(path), { recursive: true })
    await writeFile(path, part.data)
  }
  return audited(id, folder, zip ? files[0]!.filename! : `${files.length} plików`)
}

/** A public GitHub repository: a shallow clone without its history (`.git` is left out). */
export async function intakeGithub(url: string): Promise<Intake> {
  const { id, folder } = await newIntake()
  const project = join(folder, 'project')
  try {
    await run('git', ['clone', '--depth', '1', '--', url, project], { env: { ...process.env, GIT_TERMINAL_PROMPT: '0' }, timeout: CLONE_TIMEOUT_MS })
  }
  catch {
    await rm(folder, { recursive: true, force: true })
    throw createError({ statusCode: 422, statusMessage: 'The repository could not be cloned (is it public?)' })
  }
  await rm(join(project, '.git'), { recursive: true, force: true })
  return audited(id, folder, url)
}

/** The experiment's `input/` and `report.json` from an intake (on launch). */
export async function copyIntake(id: string, experimentFolder: string): Promise<void> {
  try {
    await cp(join(folderOf(id), 'project'), join(experimentFolder, 'input'), { recursive: true })
    await cp(join(folderOf(id), 'report.json'), join(experimentFolder, 'report.json'))
  }
  catch {
    throw createError({ statusCode: 400, statusMessage: 'The project taken in is gone; drop it again' })
  }
}
