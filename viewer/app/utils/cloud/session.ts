import type { Auth } from 'firebase/auth'
import { gatewayUrl } from '#shared/utils/machine'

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

/** A request to the gateway with the author's token. */
export async function gatewayFetch(base: string, path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  const token = await idToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  return fetch(gatewayUrl(base, path), { ...init, headers })
}
