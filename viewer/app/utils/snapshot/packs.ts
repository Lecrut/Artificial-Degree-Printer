import type { IndexPack, RunPack } from '#shared/types/snapshot'
import { INDEX_PACK, packUrl, runPackKey } from '#shared/utils/snapshot'

/** Reads the snapshot's packs, static files next to the page; each pack once per page load. */
export function packReader() {
  const cache = new Map<string, Promise<unknown>>()

  function pack<T>(key: string): Promise<T | null> {
    if (!cache.has(key)) cache.set(key, fetch(packUrl(key)).then(res => (res.ok ? res.json() : null)))
    return cache.get(key) as Promise<T | null>
  }

  const index = () => pack<IndexPack>(INDEX_PACK)

  /** The index read again (a deploy after the page opened, e.g. results pushed from the cloud VM); true when its
   *  commits changed, and then the pages read the new one. `no-cache` asks the server, which answers 304 unchanged. */
  async function refreshIndex(): Promise<boolean> {
    const res = await fetch(packUrl(INDEX_PACK), { cache: 'no-cache' }).catch(() => null)
    const next = res?.ok ? await res.json().catch(() => null) as IndexPack | null : null
    const shas = (i: IndexPack | null) => i?.history.map(c => c.sha).join() ?? ''
    if (!next || shas(next) === shas(await index())) return false
    cache.set(INDEX_PACK, Promise.resolve(next))
    return true
  }

  /** The full sha of a commit named by any prefix of it (the addresses carry what the history gave). */
  async function commit(ref: string) {
    return (await index())?.history.find(c => c.sha.startsWith(ref)) ?? null
  }

  async function run(ref: string, task: string) {
    const found = await commit(ref)
    const summary = found?.tasks.find(t => t.task === task)
    const packed = summary?.tree && await pack<RunPack>(runPackKey(task, summary.tree))
    if (!found || !packed) return null
    // Commits share the pack of an unchanged run: the commit asked for and its summary come from the index.
    return { ...packed, bundle: { ...packed.bundle, ref: { ...packed.bundle.ref, ref: found.sha }, summary } }
  }

  return { index, refreshIndex, commit, run }
}

export type PackReader = ReturnType<typeof packReader>
