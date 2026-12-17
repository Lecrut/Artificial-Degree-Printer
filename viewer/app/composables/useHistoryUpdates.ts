import { refreshIndex } from '~/utils/snapshot/refresh'

const EVERY_MS = 60_000

/**
 * The history keeps itself current while it is open (ARCHITECTURE.md §13a): every minute, with the tab visible, the
 * results on disk are read again, and the commits too — on the deployed viewer only when a deploy brought new ones
 * (results pushed from the cloud VM reach the page a few minutes after the push, without a reload).
 */
export function useHistoryUpdates(refreshCommits: () => Promise<unknown>, refreshCurrent: () => Promise<unknown>) {
  const deployed = useDeployed()

  async function check() {
    if (document.visibilityState !== 'visible') return
    void refreshCurrent()
    if (!deployed || (await refreshIndex())) await refreshCommits()
  }

  let timer: ReturnType<typeof setInterval> | undefined
  onMounted(() => {
    timer = setInterval(check, EVERY_MS)
  })
  onBeforeUnmount(() => clearInterval(timer))
}
