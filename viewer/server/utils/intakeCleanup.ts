import { readdir, rm, stat } from 'node:fs/promises'
import { join } from 'node:path'

const INTAKE_KEPT_MS = 24 * 60 * 60 * 1000

/** Drops the intakes in `root` older than a day: a launch copies the project to the experiment, and the first copy
 * stayed on the disk for good (30.12). A day, not at launch: the same form may start a second thesis from it. */
export async function dropOldIntakes(root: string): Promise<void> {
  for (const id of await readdir(root).catch(() => [] as string[])) {
    const info = await stat(join(root, id)).catch(() => null)
    if (info && Date.now() - info.mtimeMs > INTAKE_KEPT_MS) await rm(join(root, id), { recursive: true, force: true })
  }
}
