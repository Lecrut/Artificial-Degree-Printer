import type { SnapshotRoute } from '#shared/types/snapshot'
import { snapshotRoute } from '#shared/utils/snapshot'
import type { PackReader } from './packs'

const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json' } })
const notFound = () => new Response('Not in the snapshot', { status: 404 })

function decode(base64: string): Uint8Array<ArrayBuffer> {
  return Uint8Array.from(atob(base64), c => c.charCodeAt(0))
}

async function answer(route: SnapshotRoute, packs: PackReader): Promise<Response> {
  if (route.kind === 'empty') return json([])
  if (route.kind === 'history' || route.kind === 'changelog') {
    const index = await packs.index()
    return index ? json(index[route.kind]) : notFound()
  }
  if (route.kind === 'commit') {
    const commit = await packs.commit(route.ref)
    return commit ? json(commit.tasks) : notFound()
  }
  const run = await packs.run(route.ref, route.task)
  if (!run) return notFound()
  switch (route.kind) {
    case 'bundle': return json(run.bundle)
    case 'calls': return json(run.calls)
    case 'detail': return route.step in run.details ? json(run.details[route.step]) : notFound()
    case 'file': {
      const file = run.files[route.path]
      return file ? new Response(decode(file.data), { headers: { 'content-type': file.type } }) : notFound()
    }
  }
}

/** Sends an API request the snapshot cannot answer to the cloud gateway (§13a). */
export type Forward = (path: string, init?: RequestInit) => Promise<Response>

/**
 * The deployed viewer: every `/api/*` request (useFetch, $fetch) the snapshot has is answered from it; the rest goes
 * to the cloud gateway when there is one (`forward`), else 404. ofetch calls `globalThis.fetch` on each request,
 * so replacing it here reaches every composable unchanged.
 */
export function installFetchShim(packs: PackReader, forward: Forward | null) {
  const original = globalThis.fetch.bind(globalThis)
  globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = new URL(input instanceof Request ? input.url : String(input), location.origin)
    if (url.origin !== location.origin || !url.pathname.startsWith('/api/')) return original(input, init)
    const route = snapshotRoute(url.pathname, url.searchParams)
    const path = url.pathname + url.search
    // The results on disk live on the cloud VM: asked there while it runs, else none (the history must not fail).
    if (route?.kind === 'empty' && forward) return forward(path, init).then(res => (res.ok ? res : json([])), () => json([]))
    if (route) return answer(route, packs)
    return forward ? forward(path, init) : notFound()
  }) as typeof fetch
}
