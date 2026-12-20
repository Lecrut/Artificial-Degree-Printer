import type { RunRef } from '#shared/types/run'
import { fileApi } from '~/utils/runUrls'

const BATCH = 4

/**
 * Addresses for `<img>` and links to a run's files. Locally the API serves them; the deployed viewer has no server,
 * so each file is fetched from the snapshot (through the fetch shim) and shown from a blob URL.
 */
export function useFileUrls(at: MaybeRefOrGetter<RunRef>, paths: MaybeRefOrGetter<string[]>) {
  const deployed = useDeployed()
  if (!deployed) return computed(() => Object.fromEntries(toValue(paths).map(p => [p, fileApi(toValue(at), p)])))
  const { data } = useAsyncData(
    () => `file-urls-${JSON.stringify([toValue(at), toValue(paths)])}`,
    async () => {
      // A few at a time, each on its own: one file that does not come (a busy gateway answers without CORS headers) is
      // missing, the others show. With one `Promise.all` it emptied every figure of the gallery (19.12).
      const found: Record<string, string> = {}
      const wanted = toValue(paths)
      for (let i = 0; i < wanted.length; i += BATCH) {
        await Promise.all(wanted.slice(i, i + BATCH).map(async (p) => {
          const blob = await $fetch<Blob>(fileApi(toValue(at), p), { responseType: 'blob' }).catch(() => null)
          if (blob) found[p] = URL.createObjectURL(blob)
        }))
      }
      return found
    },
    { lazy: true },
  )
  return computed<Record<string, string>>(() => data.value ?? {})
}
