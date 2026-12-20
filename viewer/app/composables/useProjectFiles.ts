import type { Hypergraph } from '#shared/types/hypergraph'
import type { RunRef } from '#shared/types/run'
import { codeDir, isFolderItem, isSkeleton, projectFiles, type ProjectFile } from '#shared/utils/projectFiles'
import { fileApi } from '~/utils/runUrls'

export interface ProjectFileView extends ProjectFile {
  text: string | null // null: the file does not exist (yet), or is the author's and not opened
  skeleton: boolean
  lines: number
  unread: boolean // the author's file nobody opened: read on selection, not with the list (a repository has hundreds)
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
  const selected = ref<string | null>(null)
  const isOwn = (path: string | null) => planned.value.some(f => f.path === path && f.group === 'own')
  const ownPath = computed(() => (isOwn(selected.value) && !isFolderItem(selected.value!) ? selected.value : null))
  const planPaths = () => planned.value.filter(f => f.group !== 'own').map(f => f.path)
  const { data, error, refresh } = useAsyncData(
    () => `project-files-${JSON.stringify(toValue(at))}`,
    () => readAll(toValue(at), planPaths()),
    { lazy: true, watch: [() => planPaths().join('|'), () => toValue(stamp)] },
  )
  // The author's own code does not change in the run: the one file in view is read once.
  const { data: opened } = useAsyncData(
    () => `project-own-file-${JSON.stringify(toValue(at))}-${ownPath.value}`,
    () => (ownPath.value ? readAll(toValue(at), [ownPath.value]) : Promise.resolve<Record<string, string | null>>({})),
    { lazy: true, watch: [ownPath] },
  )
  const files = computed<ProjectFileView[]>(() => planned.value.map((file) => {
    const text = (file.group === 'own' ? opened.value?.[file.path] : data.value?.[file.path]) ?? null
    return { ...file, text, skeleton: text !== null && isSkeleton(text), lines: text ? text.split('\n').length : 0, unread: file.group === 'own' && text === null }
  }))
  const current = computed(() => files.value.find(f => f.path === selected.value) ?? files.value[0] ?? null)
  return { files, current, selected, loading: computed(() => !data.value && !error.value), error, refresh }
}
