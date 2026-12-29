export function formatDuration(seconds: number | null): string {
  if (seconds === null) return '—'
  if (seconds < 60) return `${seconds.toFixed(0)} s`
  if (seconds < 3600) return `${(seconds / 60).toFixed(0)} min`
  return `${(seconds / 3600).toFixed(1)} h`
}

/** `1,7 mln`, `545 tys.`; „≈” before a number estimated from the length of the prompts. */
export function formatTokens(tokens: number | null, estimated = false): string {
  if (tokens === null) return '—'
  const text = tokens >= 999_500
    ? `${(tokens / 1e6).toFixed(1).replace('.', ',')} mln`
    : tokens >= 1000 ? `${Math.round(tokens / 1000)} tys.` : `${Math.round(tokens)}`
  return estimated ? `≈ ${text}` : text
}

const ZONE = /T.*(?:Z|[+-]\d{2}:?\d{2})$/

/** `2026-12-29 22:40:12` in the reader's time zone: the logs are written in UTC. A time without a zone stays as it is. */
export function localTime(ts: string): string {
  return ZONE.test(ts) ? new Date(ts).toLocaleString('sv-SE') : ts.replace('T', ' ')
}

export function formatClock(ts: string | null | undefined): string {
  return ts ? localTime(ts).slice(11, 19) : ''
}

export function formatDate(ts: string | null | undefined): string {
  return ts ? localTime(ts).slice(0, 16) : ''
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} kB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}
