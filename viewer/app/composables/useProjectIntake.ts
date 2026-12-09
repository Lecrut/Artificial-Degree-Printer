import type { Intake } from '#shared/types/experiment'
import { githubRepo, MAX_INTAKE_BYTES } from '#shared/utils/intake'
import { labels } from '~/utils/labels'

/** The author's own project for an own thesis: dropped (a zip or files) or a public GitHub repository, audited at once. */
export function useProjectIntake() {
  const intake = ref<Intake | null>(null)
  const busy = ref(false)
  const error = ref<string | null>(null)

  async function take(call: () => Promise<Intake>) {
    error.value = null
    busy.value = true
    try {
      intake.value = await call()
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
    finally {
      busy.value = false
    }
  }

  function upload(files: File[]) {
    if (files.reduce((sum, file) => sum + file.size, 0) > MAX_INTAKE_BYTES) {
      error.value = labels.experiment.intake.tooLarge
      return
    }
    const form = new FormData()
    // A file picked from a folder keeps its path (`src/model.py`); the server refuses one out of the project.
    for (const file of files) form.append('file', file, file.webkitRelativePath || file.name)
    return take(() => $fetch<Intake>('/api/intake/upload', { method: 'POST', body: form }))
  }

  function clone(url: string) {
    const repo = githubRepo(url)
    if (!repo) {
      error.value = labels.experiment.intake.badUrl
      return
    }
    return take(() => $fetch<Intake>('/api/intake/github', { method: 'POST', body: { url: repo } }))
  }

  const remove = () => {
    intake.value = null
  }

  return { intake, busy, error, upload, clone, remove }
}
