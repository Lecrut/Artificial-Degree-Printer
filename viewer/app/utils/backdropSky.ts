// The cyberpunk sky behind the login page (§13a): neon palette on a hard beat, a synthwave floor, scanlines, glitches.
// Flashes stay under 3 per second (BEAT 0.6 s), the photosensitivity limit; with reduced motion nothing of this moves.

const NEON = [300, 185, 55, 330, 265] // magenta, cyan, acid yellow, hot pink, violet
const BEAT = 0.6

export const hsl = (h: number, s: number, l: number, a = 1) => `hsla(${h % 360} ${s}% ${l}% / ${a})`

/** The palette hue of slot i on the current beat: colours jump, they do not slide. */
export const neon = (t: number, i = 0) => NEON[(((Math.floor(t / BEAT) + i) % NEON.length) + NEON.length) % NEON.length]!

/** 1 right on the beat, falling sharply to 0: how bright the flash is now. */
export const flash = (t: number) => Math.exp(-((t % BEAT) / BEAT) * 6)

function floor(ctx: CanvasRenderingContext2D, w: number, h: number, t: number, scale: number) {
  const horizon = h * 0.55
  ctx.strokeStyle = hsl(neon(t, 1), 100, 60, 0.35 + 0.45 * flash(t))
  ctx.lineWidth = scale
  const rows = 14
  const scroll = (t * 0.8) % 1
  for (let i = 0; i < rows; i++) {
    const y = horizon + (h - horizon) * ((i + scroll) / rows) ** 2
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(w, y)
    ctx.stroke()
  }
  for (let i = -12; i <= 12; i++) {
    ctx.beginPath()
    ctx.moveTo(w / 2 + i * w * 0.02, horizon)
    ctx.lineTo(w / 2 + i * w * 0.18, h)
    ctx.stroke()
  }
}

export function sky(ctx: CanvasRenderingContext2D, w: number, h: number, t: number, scale: number) {
  const f = flash(t)
  const g = ctx.createLinearGradient(0, 0, 0, h)
  g.addColorStop(0, hsl(neon(t, 4), 80, 4 + 6 * f))
  g.addColorStop(0.55, hsl(neon(t), 100, 14 + 14 * f))
  g.addColorStop(1, hsl(neon(t, 2), 80, 3 + 4 * f))
  ctx.fillStyle = g
  ctx.fillRect(0, 0, w, h)
  floor(ctx, w, h, t, scale)
}

const noise = (n: number) => {
  const x = Math.sin(n * 12.9898) * 43758.5453
  return x - Math.floor(x)
}

/** Scanlines always; now and then a few strips torn sideways, like a broken signal. */
export function signal(ctx: CanvasRenderingContext2D, t: number, scale: number) {
  const { width: w, height: h } = ctx.canvas
  const tick = Math.floor(t * 8)
  if (noise(tick) > 0.82) {
    for (let k = 0; k < 3; k++) {
      const y = noise(tick + k * 7.1) * h
      const band = h * (0.01 + 0.03 * noise(tick + k * 3.3))
      const dx = (noise(tick + k * 5.7) - 0.5) * 60 * scale
      ctx.drawImage(ctx.canvas, 0, y, w, band, dx, y, w, band)
      ctx.fillStyle = hsl(neon(t, k), 100, 60, 0.15)
      ctx.fillRect(0, y, w, band)
    }
  }
  ctx.fillStyle = 'hsla(0 0% 0% / 0.22)'
  for (let y = 0; y < h; y += 4 * scale) ctx.fillRect(0, y, w, scale)
}
