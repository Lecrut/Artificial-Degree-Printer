// The deployed viewer's check for a newer snapshot (plugins/deployed.client.ts sets it); locally there is none.
let refresh: (() => Promise<boolean>) | null = null

export function setIndexRefresh(next: () => Promise<boolean>) {
  refresh = next
}

/** True when a deploy brought new commits since the page read the snapshot; false locally or unchanged. */
export function refreshIndex(): Promise<boolean> {
  return refresh ? refresh() : Promise.resolve(false)
}
