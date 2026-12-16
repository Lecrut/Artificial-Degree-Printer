/** Whether a viewer server answers `/api/*` beyond the snapshot: always locally; deployed, only through the cloud
 *  gateway (ARCHITECTURE.md §13a). Without one there is no live view, no launching, no resume and no review. */
export function useHasServer(): boolean {
  const config = useRuntimeConfig().public
  return !config.deployed || !!config.gateway
}
