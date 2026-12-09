import type { RunFiles, RunRef } from '#shared/types/run'
import { filesApi } from '~/utils/runUrls'

/** Which thesis files a run has so far; read again whenever `stamp` changes (live). */
export function useRunFiles(at: MaybeRefOrGetter<RunRef>, stamp: MaybeRefOrGetter<unknown>) {
  return useFetch<RunFiles>(() => filesApi(toValue(at)), { watch: [() => toValue(stamp)] })
}
