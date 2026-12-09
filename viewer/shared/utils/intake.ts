// The author's own project for an own thesis (`adk/benchmarks/intake.py` audits it): a zip, files, or a public GitHub repository.
export const INTAKE_ID = /^[0-9a-f]{12}$/
export const MAX_INTAKE_BYTES = 100 * 1024 * 1024

const GITHUB = /^https:\/\/github\.com\/([\w.-]+)\/([\w.-]+?)(?:\.git)?\/?$/

/** The clone URL of a public GitHub repository (`https://github.com/owner/repo`), or null for anything else. */
export function githubRepo(url: string): string | null {
  const match = GITHUB.exec(url.trim())
  if (!match || [match[1], match[2]].some(part => /^\.+$/.test(part!))) return null
  return `https://github.com/${match[1]}/${match[2]}.git`
}

/** The safe relative path of a dropped file (`src/model.py`), or null: no `..`, no absolute path, no drive. */
export function intakePath(name: string): string | null {
  const parts = name.replace(/\\/g, '/').split('/').filter(part => part && part !== '.')
  const unsafe = !parts.length || name.startsWith('/') || parts.some(part => part === '..' || part.includes(':'))
  return unsafe ? null : parts.join('/')
}
