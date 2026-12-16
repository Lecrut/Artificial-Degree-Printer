// The deployed viewer (ARCHITECTURE.md §13) has no server of its own: `/api/*` is answered from the snapshot's static
// packs, and what they lack goes to the cloud gateway when there is one (§13a). Locally this does nothing.
import { gatewayFetch } from '~/utils/cloud/session'

export default defineNuxtPlugin(async () => {
  if (!useDeployed()) return
  const gateway = useRuntimeConfig().public.gateway
  const [{ packReader }, { installFetchShim }] = await Promise.all([
    import('~/utils/snapshot/packs'),
    import('~/utils/snapshot/fetchShim'),
  ])
  installFetchShim(packReader(), gateway ? (path, init) => gatewayFetch(gateway, path, init) : null)
})
