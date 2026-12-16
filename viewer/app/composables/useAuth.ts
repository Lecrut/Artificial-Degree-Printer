import { authInstance } from '~/utils/cloud/session'
import { labels } from '~/utils/labels'

/** A Firebase error as the author reads it. */
export function authError(e: unknown): string {
  const code = (e as { code?: string }).code ?? ''
  return labels.cloud.auth.errors[code] ?? labels.cloud.auth.errors.other ?? ''
}

/**
 * The login of the deployed viewer (ARCHITECTURE.md §13a): e-mail and password, a reset link by e-mail; no sign-up
 * (the owner adds accounts in the Firebase console). `required` is false locally: there is no login there.
 */
export function useAuth() {
  const config = useRuntimeConfig().public
  const required = !!config.deployed && !!config.firebase.apiKey
  const user = useState<string | null>('auth-user', () => null)

  async function login(email: string, password: string) {
    const { signInWithEmailAndPassword } = await import('firebase/auth')
    const signed = await signInWithEmailAndPassword(authInstance(), email.trim(), password)
    user.value = signed.user.email
  }

  async function reset(email: string) {
    const { sendPasswordResetEmail } = await import('firebase/auth')
    await sendPasswordResetEmail(authInstance(), email.trim())
  }

  async function logout() {
    const { signOut } = await import('firebase/auth')
    await signOut(authInstance())
    user.value = null
    await navigateTo('/login')
  }

  return { required, user, login, reset, logout }
}
