/**
 * Runs `fn` every `ms` while the tab is visible, and at once when the tab comes back. A tab in the background asks
 * nothing: on the deployed viewer every read goes through the cloud gateway, and forgotten tabs polling it filled it.
 * Returns the stop.
 */
export function visibleInterval(fn: () => void, ms: number): () => void {
  const tick = () => {
    if (document.visibilityState === 'visible') fn()
  }
  const timer = setInterval(tick, ms)
  document.addEventListener('visibilitychange', tick)
  return () => {
    clearInterval(timer)
    document.removeEventListener('visibilitychange', tick)
  }
}
