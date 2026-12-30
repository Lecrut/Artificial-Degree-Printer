/** Loads by key and keeps the last `max` results: what a run read from git weighs up to tens of MB, and a snapshot
 *  goes through hundreds of runs. A failed load is not kept. */
export function lruCache<T>(max: number) {
  const kept = new Map<string, Promise<T>>()
  return (key: string, load: () => Promise<T>): Promise<T> => {
    const found = kept.get(key) ?? load()
    kept.delete(key)
    kept.set(key, found)
    if (kept.size > max) kept.delete(kept.keys().next().value!)
    found.catch(() => kept.delete(key))
    return found
  }
}
