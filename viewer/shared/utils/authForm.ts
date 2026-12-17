// The login pages of the deployed viewer (ARCHITECTURE.md §13a): what is checked before Firebase is asked.

/** Pages open without a login: logging in, asking for a reset link, setting the new password from that link. */
export const PUBLIC_PATHS = ['/auth/login', '/auth/reset', '/auth/action']

/** A login page, with or without the trailing slash Firebase Hosting serves (`/auth/login/` was taken for a closed
 * page: the login went back to itself and needed a second click). */
export function isPublicPath(path: string): boolean {
  return PUBLIC_PATHS.includes(path.length > 1 ? path.replace(/\/+$/, '') : path)
}

/** The project's password policy (Firebase console): at least this many characters. */
export const MIN_PASSWORD = 12

export function longEnough(password: string): boolean {
  return password.length >= MIN_PASSWORD
}

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function isEmail(value: string): boolean {
  return EMAIL.test(value.trim())
}

/** The one-time code of a password reset link (Firebase sends `?mode=resetPassword&oobCode=…`), or null. */
export function resetCode(query: Record<string, unknown>): string | null {
  const code = query.oobCode
  return query.mode === 'resetPassword' && typeof code === 'string' && code ? code : null
}

/** Where to go after logging in: an address inside this site only, never a login page again. */
export function returnPath(to: unknown): string {
  const path = typeof to === 'string' ? to : '/'
  const inside = path.startsWith('/') && !path.startsWith('//')
  return inside && !isPublicPath(path.split(/[?#]/)[0] ?? path) ? path : '/'
}
