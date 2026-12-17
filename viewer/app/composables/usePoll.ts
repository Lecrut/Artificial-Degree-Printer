import { visibleInterval } from '~/utils/visibleInterval'

interface Poll {
  data: Ref<unknown>
  users: number
  busy: boolean
  stop?: () => void
  refresh: () => Promise<void>
}

const polls = new Map<string, Poll>()

/**
 * `url` read every `ms` while any component uses it: one poll however many panels read it (the launch, console and
 * queue panels all read `/api/launch`), and no request while the last one is still out. Every panel polling on its
 * own, request after request whatever the answer took, piled up on a slow dev server until the page stood still and
 * only a reload helped. A failed read keeps the last data. A tab in the background does not poll.
 */
export function usePoll<T>(url: string, ms: number) {
  let poll = polls.get(url)
  if (!poll) {
    const created: Poll = {
      data: ref<unknown>(null),
      users: 0,
      busy: false,
      async refresh() {
        if (created.busy) return
        created.busy = true
        try {
          created.data.value = (await $fetch<T>(url)) ?? null
        }
        catch {
          // the last data stays
        }
        finally {
          created.busy = false
        }
      },
    }
    polls.set(url, created)
    poll = created
  }
  const shared = poll
  onMounted(() => {
    if (shared.users++ === 0) {
      void shared.refresh()
      shared.stop = visibleInterval(() => void shared.refresh(), ms)
    }
  })
  onBeforeUnmount(() => {
    if (--shared.users === 0) shared.stop?.()
  })
  return { data: shared.data as Ref<T | null>, refresh: shared.refresh }
}
