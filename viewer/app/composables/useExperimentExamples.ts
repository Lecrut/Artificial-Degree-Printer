import type { ExperimentExample } from '#shared/types/experiment'

/** The benchmark topics offered as examples; read the first time the dialog opens. */
export function useExperimentExamples() {
  const { data, status, execute } = useFetch<ExperimentExample[]>('/api/experiments/examples', { default: () => [], immediate: false, server: false })
  const pending = computed(() => status.value === 'pending' || status.value === 'idle')
  return { examples: data, pending, load: () => status.value === 'success' ? undefined : execute() }
}
