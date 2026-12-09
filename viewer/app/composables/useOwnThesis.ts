import type { ExperimentExample, OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_NAME, experimentName } from '#shared/utils/experiment'

/** The own thesis of the launch panel: its fields, a folder name that follows the title until edited, and the examples. */
export function useOwnThesis() {
  const thesis = reactive<OwnThesis>({ name: '', title: '', topic: '', document: 'inzynierska', intake: null })
  const named = ref(false)
  watch(() => thesis.title, (title) => {
    if (!named.value) thesis.name = experimentName(title, new Date())
  })
  const ready = computed(() => Boolean(thesis.title.trim()) && EXPERIMENT_NAME.test(thesis.name))

  function rename(name: string) {
    named.value = true
    thesis.name = name
  }

  function applyExample(example: ExperimentExample) {
    Object.assign(thesis, { title: example.title, topic: example.topic, document: example.document })
  }

  return { thesis, ready, rename, applyExample }
}
