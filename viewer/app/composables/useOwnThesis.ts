import type { ExperimentExample, OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_NAME, experimentName } from '#shared/utils/experiment'

/** The own thesis of the launch panel: its fields, a folder name that follows the title (the author does not type it), and the examples. */
export function useOwnThesis() {
  const thesis = reactive<OwnThesis>({ name: '', title: '', topic: '', document: 'inzynierska', language: 'pl', intake: null, exclude: [], marks: {} })
  watch(() => thesis.title, (title) => {
    thesis.name = experimentName(title, new Date())
  })
  const ready = computed(() => Boolean(thesis.title.trim()) && EXPERIMENT_NAME.test(thesis.name))

  function applyExample(example: ExperimentExample) {
    Object.assign(thesis, { title: example.title, topic: example.topic, document: example.document })
  }

  return { thesis, ready, applyExample }
}
