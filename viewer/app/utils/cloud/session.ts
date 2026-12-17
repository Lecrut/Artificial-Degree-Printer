import type { Auth } from 'firebase/auth'
import { ref } from 'vue'
import { gatewayFailing, gatewayUrl } from '#shared/utils/machine'

// The Firebase login of the deployed viewer (ARCHITECTURE.md §13a), set once by plugins/auth.client.ts.
let auth: Auth | null = null

export function setAuth(next: Auth) {
  auth = next
}

export function authInstance(): Auth {
  if (!auth) throw new Error('Firebase Auth is not configured')
  return auth
}

/** A fresh ID token of the signed-in author (Firebase renews it near its hour's end), or null. */
export async function idToken(): Promise<string | null> {
  return (await auth?.currentUser?.getIdToken()) ?? null
}

/** Whether the gateway's last answer said it is in trouble (overloaded, failing, not reached): the page shows a bar. */
export const gatewayDown = ref(false)

/** A request to the gateway with the author's token; its answer updates `gatewayDown`. */
export async function gatewayFetch(base: string, path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  const token = await idToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  try {
    const res = await fetch(gatewayUrl(base, path), { ...init, headers })
    gatewayDown.value = gatewayFailing(res.status)
    return res
  }
  catch (e) {
    // an overloaded gateway answers without CORS headers, so the browser reports only a failed fetch
    if ((e as Error).name !== 'AbortError') gatewayDown.value = true
    throw e
  }
}
