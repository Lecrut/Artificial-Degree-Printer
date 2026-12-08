import type { Hypergraph } from '#shared/types/hypergraph'
import type { RunRef } from '#shared/types/run'
import { codeDir, isSkeleton, projectFiles, type ProjectFile } from '#shared/utils/projectFiles'
import { fileApi } from '~/utils/runUrls'

export interface ProjectFileView extends ProjectFile {
  text: string | null // null: the file does not exist (yet)
  skeleton: boolean
  lines: number
}

async function readAll(at: RunRef, paths: string[]): Promise<Record<string, string | null>> {
  const read = (path: string) => $fetch<string>(fileApi(at, `${codeDir(at.source)}/${path}`), { responseType: 'text' }).catch(() => null)
  return Object.fromEntries(await Promise.all(paths.map(async path => [path, await read(path)] as const)))
}

/**
 * The planned code files of a run with their contents. `stamp` changes when the run moves on (live: every batch of
 * events), and the contents are read again; the list keeps showing the last contents while they load.
 */
export function useProjectFiles(at: MaybeRefOrGetter<RunRef>, hypergraph: MaybeRefOrGetter<Hypergraph | null>, stamp?: MaybeRefOrGetter<unknown>) {
  const planned = computed(() => projectFiles(toValue(hypergraph)))
  const { data, error, refresh } = useAsyncData(
    () => `project-files-${JSON.stringify(toValue(at))}`,
    () => readAll(toValue(at), planned.value.map(f => f.path)),
    { lazy: true, watch: [() => planned.value.map(f => f.path).join('|'), () => toValue(stamp)] },
  )
  const files = computed<ProjectFileView[]>(() => planned.value.map((file) => {
    const text = data.value?.[file.path] ?? null
    return { ...file, text, skeleton: text !== null && isSkeleton(text), lines: text ? text.split('\n').length : 0 }
  }))
  const selected = ref<string | null>(null)
  const current = computed(() => files.value.find(f => f.path === selected.value) ?? files.value[0] ?? null)
  return { files, current, selected, loading: computed(() => !data.value && !error.value), error, refresh }
}
