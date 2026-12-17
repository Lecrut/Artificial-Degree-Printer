import { CARD_UNIT, type Card, type Scene } from '#shared/utils/backdrop'
import { flash, hsl, neon, signal, sky } from '~/utils/backdropSky'

// Paints the login backdrop (§13a): sky, snake, graphics cards, the rainbow ring around the login card, then the signal noise.
// t is seconds since start; scale = device pixels per CSS pixel.

function fan(ctx: CanvasRenderingContext2D, x: number, y: number, r: number, spin: number) {
  ctx.beginPath()
  ctx.arc(x, y, r, 0, Math.PI * 2)
  ctx.stroke()
  for (let b = 0; b < 5; b++) {
    const a = spin + (b * Math.PI * 2) / 5
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.quadraticCurveTo(x + Math.cos(a + 0.6) * r * 0.7, y + Math.sin(a + 0.6) * r * 0.7, x + Math.cos(a) * r * 0.9, y + Math.sin(a) * r * 0.9)
    ctx.stroke()
  }
}

function card(ctx: CanvasRenderingContext2D, c: Card, i: number, cell: number, t: number) {
  const w = c.w * cell
  const h = c.h * cell
  const u = cell * CARD_UNIT // the card's own drawing unit
  const color = hsl(neon(t, i), 100, 55 + 20 * flash(t))
  ctx.save()
  ctx.translate(c.x * cell + w / 2, c.y * cell + h / 2)
  ctx.rotate(Math.sin(t * 0.8 + i) * 0.08)
  ctx.shadowColor = color
  ctx.shadowBlur = 14 + 20 * flash(t)
  ctx.lineWidth = 2
  ctx.fillStyle = 'hsla(250 40% 6% / 0.9)'
  ctx.beginPath()
  ctx.roundRect(-w / 2, -h / 2, w, h, u * 0.3)
  ctx.fill()
  ctx.strokeStyle = color
  ctx.stroke()
  ctx.fillStyle = hsl(neon(t, i + 2), 100, 55)
  for (let f = 0; f < (w / u) * 2 - 2; f++) ctx.fillRect(-w / 2 + u * 0.6 + f * u * 0.5, h / 2, u * 0.3, u * 0.35)
  for (let f = 0; f < c.fans; f++) fan(ctx, -w / 2 + u * (1.5 + f * 2), 0, u * 0.85, (f % 2 ? -1 : 1) * t * (6 + i % 5))
  ctx.restore()
}

/** One thick neon body through the cell centres, a hot core along it, the food pulsing. */
function snake(ctx: CanvasRenderingContext2D, scene: Scene, cell: number, t: number) {
  const at = (n: number) => n * cell + cell / 2
  ctx.lineCap = ctx.lineJoin = 'round'
  scene.snake.forEach((s, i) => {
    const prev = scene.snake[i - 1] ?? s
    const color = hsl(t * 240 - i * 18, 100, 60) // rainbow flowing from head to tail
    ctx.shadowColor = ctx.strokeStyle = color
    ctx.shadowBlur = 20
    ctx.lineWidth = cell * 0.9
    ctx.beginPath()
    ctx.moveTo(at(prev.x), at(prev.y))
    ctx.lineTo(at(s.x), at(s.y))
    ctx.stroke()
  })
  ctx.shadowBlur = 0
  ctx.strokeStyle = 'hsla(0 0% 100% / 0.6)'
  ctx.lineWidth = cell * 0.2
  ctx.beginPath()
  scene.snake.forEach(s => ctx.lineTo(at(s.x), at(s.y)))
  ctx.stroke()
  ctx.shadowColor = ctx.fillStyle = hsl(neon(t, 3), 100, 65)
  ctx.shadowBlur = 30
  ctx.beginPath()
  ctx.arc(at(scene.food.x), at(scene.food.y), cell * (0.35 + 0.15 * flash(t)), 0, Math.PI * 2)
  ctx.fill()
  ctx.shadowBlur = 0
}

/** The head: wider than the body, two eyes looking ahead, a forked tongue flicking out now and then. */
function snakeHead(ctx: CanvasRenderingContext2D, scene: Scene, cell: number, t: number) {
  const [h, neck] = scene.snake
  if (!h) return
  const dx = neck ? h.x - neck.x : 1
  const dy = neck ? h.y - neck.y : 0
  ctx.save()
  ctx.translate(h.x * cell + cell / 2, h.y * cell + cell / 2)
  ctx.rotate(Math.atan2(dy, dx))
  if (Math.sin(t * 7) > 0.2) {
    const tip = cell * (0.85 + 0.1 * Math.sin(t * 30))
    ctx.strokeStyle = 'hsla(350 100% 55% / 1)'
    ctx.lineWidth = cell * 0.07
    ctx.beginPath()
    ctx.moveTo(cell * 0.4, 0)
    ctx.lineTo(tip, 0)
    ctx.lineTo(tip + cell * 0.15, -cell * 0.1)
    ctx.moveTo(tip, 0)
    ctx.lineTo(tip + cell * 0.15, cell * 0.1)
    ctx.stroke()
  }
  ctx.shadowColor = ctx.fillStyle = hsl(t * 240, 100, 60)
  ctx.shadowBlur = 25
  ctx.beginPath()
  ctx.ellipse(cell * 0.05, 0, cell * 0.58, cell * 0.5, 0, 0, Math.PI * 2)
  ctx.fill()
  ctx.shadowBlur = 0
  for (const side of [-1, 1]) {
    ctx.fillStyle = 'hsla(0 0% 100% / 1)'
    ctx.beginPath()
    ctx.arc(cell * 0.18, side * cell * 0.22, cell * 0.14, 0, Math.PI * 2)
    ctx.fill()
    ctx.fillStyle = 'hsla(0 0% 0% / 1)'
    ctx.beginPath()
    ctx.ellipse(cell * 0.23, side * cell * 0.22, cell * 0.04, cell * 0.09, 0, 0, Math.PI * 2)
    ctx.fill()
  }
  ctx.restore()
}

/** A rainbow ring around the login card, its colours flowing round; the card itself covers the middle. */
function ring(ctx: CanvasRenderingContext2D, el: HTMLElement, t: number) {
  const box = el.getBoundingClientRect()
  const radius = Number.parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0
  const g = ctx.createConicGradient(t * 1.5, box.x + box.width / 2, box.y + box.height / 2)
  for (let k = 0; k <= 6; k++) g.addColorStop(k / 6, hsl(k * 60, 100, 60))
  ctx.fillStyle = g
  ctx.shadowColor = hsl(t * 120, 100, 60)
  ctx.shadowBlur = 30
  ctx.beginPath()
  ctx.roundRect(box.x - 3, box.y - 3, box.width + 6, box.height + 6, radius + 3)
  ctx.fill()
  ctx.shadowBlur = 0
}

export function drawBackdrop(ctx: CanvasRenderingContext2D, scene: Scene, cell: number, t: number, scale: number, frame?: HTMLElement) {
  const { width, height } = ctx.canvas
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  sky(ctx, width, height, t, scale)
  ctx.setTransform(scale, 0, 0, scale, 0, 0)
  snake(ctx, scene, cell, t)
  snakeHead(ctx, scene, cell, t)
  scene.cards.forEach((c, i) => card(ctx, c, i, cell, t))
  if (frame) ring(ctx, frame, t)
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  signal(ctx, t, scale)
}
