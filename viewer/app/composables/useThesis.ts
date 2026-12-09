import type { RunFiles, RunRef } from '#shared/types/run'
import { parseCsv } from '#shared/utils/csv'
import { renderThesis } from '#shared/utils/markdown'
import { fileApi } from '~/utils/runUrls'

async function text(at: RunRef, path: string | null): Promise<string> {
  return path ? await $fetch<string>(fileApi(at, path), { responseType: 'text' }) : ''
}

/**
 * The thesis of a run (with its pointers, or with the values they resolve to), its results table and figures.
 * `stamp` changes when the run moves on (live): the texts are read again and the figures reloaded, while the last
 * contents stay on screen.
 */
export function useThesis(at: MaybeRefOrGetter<RunRef>, files: MaybeRefOrGetter<RunFiles>, stamp?: MaybeRefOrGetter<unknown>) {
  const compiled = ref(false)
  const { data, pending, error, refresh } = useAsyncData(
    () => `thesis-${JSON.stringify(toValue(at))}`,
    async () => {
      const f = toValue(files)
      const ref = toValue(at)
      const [source, resolved, csv] = await Promise.all([text(ref, f.thesis), text(ref, f.thesisCompiled), text(ref, f.results)])
      return { source, resolved, csv }
    },
    { lazy: true, watch: [() => JSON.stringify(toValue(files)), () => toValue(stamp)] },
  )
  const html = computed(() => renderThesis((compiled.value ? data.value?.resolved : data.value?.source) ?? ''))
  const results = computed(() => parseCsv(data.value?.csv ?? ''))
  const urls = useFileUrls(at, () => [...toValue(files).figures, toValue(files).pdf].filter((p): p is string => !!p))
  // A figure redrawn under the same name keeps its address; the stamp makes the browser fetch it again.
  const fresh = (url: string) => {
    const v = toValue(stamp)
    return v === undefined || !url ? url : `${url}&v=${encodeURIComponent(String(v))}`
  }
  const figures = computed(() => toValue(files).figures.map(path => ({ path, url: fresh(urls.value[path] ?? '') })))
  const pdf = computed(() => (toValue(files).pdf ? fresh(urls.value[toValue(files).pdf!] ?? '') || null : null))
  return { compiled, html, results, figures, pdf, pending: computed(() => pending.value && !data.value), error, refresh, hasCompiled: computed(() => !!toValue(files).thesisCompiled) }
}
