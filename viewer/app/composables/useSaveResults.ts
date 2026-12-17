import type { SaveResult } from '#shared/types/machine'
import { defaultSaveMessage } from '#shared/utils/machine'

/** „Zapisz wyniki” (ARCHITECTURE.md §13a): commit + push of the VM's results now under the name the author gives
 *  (`benchmarks <dzień.miesiąc>` suggested), and what git said. */
export function useSaveResults() {
  const message = ref(defaultSaveMessage())
  const busy = ref(false)
  const result = ref<SaveResult | null>(null)

  async function save() {
    busy.value = true
    result.value = null
    try {
      result.value = await $fetch<SaveResult>('/api/save', { method: 'POST', body: { message: message.value } })
    }
    catch (e) {
      const failed = e as { data?: { statusMessage?: string }, message?: string }
      result.value = { ok: false, output: failed.data?.statusMessage ?? failed.message ?? String(e) }
    }
    busy.value = false
  }

  return { message, busy, result, save }
}
