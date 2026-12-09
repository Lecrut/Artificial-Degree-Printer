import { importProblem, type ImportProblem } from '#shared/utils/authorImport'

/** The author's edited thesis for the paused run: sent as soon as it is dropped, taken back on request. */
export function useAuthorImport(task: MaybeRefOrGetter<string | null>) {
  const file = ref<{ name: string, size: number } | null>(null)
  const uploading = ref(false)
  const problem = ref<ImportProblem | null>(null)
  const error = ref<string | null>(null)

  async function upload(picked: File) {
    const t = toValue(task)
    problem.value = importProblem(picked.name, picked.size)
    error.value = null
    if (problem.value || !t) return
    const form = new FormData()
    form.append('task', t)
    form.append('file', picked)
    uploading.value = true
    try {
      await $fetch('/api/live/import', { method: 'POST', body: form })
      file.value = { name: picked.name, size: picked.size }
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
    finally {
      uploading.value = false
    }
  }

  async function remove() {
    const t = toValue(task)
    if (!t) return
    await $fetch('/api/live/import', { method: 'DELETE', query: { task: t } }).catch(() => null)
    file.value = null
  }

  return { file, uploading, problem, error, upload, remove }
}

/** „Eksportuj i wstrzymaj”: asked once; the run pauses after the task it works on. */
export function usePauseRequest() {
  const requested = ref(false)
  const error = ref<string | null>(null)

  async function request(task: string) {
    error.value = null
    try {
      await $fetch('/api/live/pause', { method: 'POST', body: { task } })
      requested.value = true
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
  }

  return { requested, error, request }
}

/** The author's edited LaTeX for „Wznów z poprawkami” on a run that ended: uploaded on drop, its id goes with the launch. */
export function useFeedbackFile() {
  const file = ref<{ name: string, size: number, id: string } | null>(null)
  const uploading = ref(false)
  const problem = ref<ImportProblem | null>(null)
  const error = ref<string | null>(null)

  async function upload(picked: File) {
    problem.value = importProblem(picked.name, picked.size)
    error.value = null
    if (problem.value) return
    const form = new FormData()
    form.append('file', picked)
    uploading.value = true
    try {
      const { id } = await $fetch<{ id: string }>('/api/feedback', { method: 'POST', body: form })
      file.value = { name: picked.name, size: picked.size, id }
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
    finally {
      uploading.value = false
    }
  }

  return { file, uploading, problem, error, upload, remove: () => { file.value = null } }
}
