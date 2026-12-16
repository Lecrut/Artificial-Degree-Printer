import type { PasswordValidationStatus } from 'firebase/auth'
import { authInstance } from '~/utils/cloud/session'
import { labels } from '~/utils/labels'

/** A Firebase error as the author reads it. */
export function authError(e: unknown): string {
  const code = (e as { code?: string }).code ?? ''
  return labels.cloud.auth.errors[code] ?? labels.cloud.auth.errors.other ?? ''
}

/** What a password still misses under the project's password policy, as one sentence (null = nothing). */
function policyGaps(status: PasswordValidationStatus): string | null {
  const text = labels.cloud.auth.policy
  const options = status.passwordPolicy.customStrengthOptions
  const gaps = [
    status.meetsMinPasswordLength === false && text.minLength(options.minPasswordLength ?? 6),
    status.meetsMaxPasswordLength === false && text.maxLength(options.maxPasswordLength ?? 4096),
    status.containsLowercaseLetter === false && text.lower,
    status.containsUppercaseLetter === false && text.upper,
    status.containsNumericCharacter === false && text.digit,
    status.containsNonAlphanumericCharacter === false && text.special,
  ].filter((gap): gap is string => !!gap)
  return gaps.length ? text.missing(gaps.join(', ')) : null
}

/** The reset link (§13a): who it is for, what the new password lacks, and setting it. */
function resetLink() {
  async function emailOf(code: string): Promise<string> {
    const { verifyPasswordResetCode } = await import('firebase/auth')
    return verifyPasswordResetCode(authInstance(), code)
  }

  async function passwordGaps(password: string): Promise<string | null> {
    const { validatePassword } = await import('firebase/auth')
    const status = await validatePassword(authInstance(), password).catch(() => null)
    return status ? policyGaps(status) : null // no policy to read: Firebase still refuses a weak one on save
  }

  async function setPassword(code: string, password: string) {
    const { confirmPasswordReset } = await import('firebase/auth')
    await confirmPasswordReset(authInstance(), code, password)
  }

  return { emailOf, passwordGaps, setPassword }
}

/**
 * The login of the deployed viewer (ARCHITECTURE.md §13a): e-mail and password, a reset link by e-mail; no sign-up
 * (the owner adds accounts in the Firebase console). Firebase keeps the login in the browser (IndexedDB), so it
 * survives a reload until „Wyloguj”. `required` is false locally: there is no login there.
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

  async function sendReset(email: string) {
    const { sendPasswordResetEmail } = await import('firebase/auth')
    await sendPasswordResetEmail(authInstance(), email.trim())
  }

  async function logout() {
    const { signOut } = await import('firebase/auth')
    await signOut(authInstance())
    user.value = null
    await navigateTo('/auth/login')
  }

  return { required, user, login, sendReset, logout, ...resetLink() }
}
