// The login page's backdrop (ARCHITECTURE.md §13a): graphics cards drift across a grid, a snake weaves between them to the food.
// Everything here is in grid cells; drawing and timing live in app/utils/backdrop.ts and useBackdrop.

export interface Cell { x: number, y: number }
export interface Card { x: number, y: number, w: number, h: number, vx: number, vy: number, fans: number }
export interface Scene { cols: number, rows: number, cards: Card[], snake: Cell[], food: Cell }

// A grid cell is one snake segment; a card is drawn in half-cells (CARD_UNIT), so the snake is twice its fan's scale.
export const CARD_UNIT = 0.5
export const CARD_H = 3 * CARD_UNIT
const MAX_SNAKE = 24
const DIRS: Cell[] = [{ x: 1, y: 0 }, { x: -1, y: 0 }, { x: 0, y: 1 }, { x: 0, y: -1 }]

type Rand = () => number

const key = (scene: Scene, c: Cell) => c.y * scene.cols + c.x
const inside = (scene: Scene, c: Cell) => c.x >= 0 && c.y >= 0 && c.x < scene.cols && c.y < scene.rows

export function createScene(cols: number, rows: number, rand: Rand = Math.random): Scene {
  const count = Math.max(4, Math.min(16, Math.round((cols * rows) / 28)))
  const cards = Array.from({ length: count }, () => {
    const fans = 1 + Math.floor(rand() * 3) // one to three fans, the card as wide as they need
    const w = (fans * 2 + 1) * CARD_UNIT
    return { x: rand() * Math.max(1, cols - w), y: rand() * Math.max(1, rows - CARD_H), w, h: CARD_H, vx: (rand() - 0.5) * 1.5, vy: (rand() - 0.5) * 1.5, fans }
  })
  const scene: Scene = { cols, rows, cards, snake: [], food: { x: 0, y: 0 } }
  respawn(scene, rand)
  return scene
}

/** Cards float at a few cells per second and bounce off the edges. */
export function moveCards(scene: Scene, seconds: number) {
  for (const card of scene.cards) {
    card.x += card.vx * seconds
    card.y += card.vy * seconds
    if (card.x < 0 || card.x + card.w > scene.cols) card.vx = -card.vx
    if (card.y < 0 || card.y + card.h > scene.rows) card.vy = -card.vy
    card.x = Math.min(Math.max(card.x, 0), Math.max(0, scene.cols - card.w))
    card.y = Math.min(Math.max(card.y, 0), Math.max(0, scene.rows - card.h))
  }
}

/** Cells a card covers, with one cell of air around it so the snake goes between them, not through. */
export function blockedCells(scene: Scene): Set<number> {
  const blocked = new Set<number>()
  for (const card of scene.cards) {
    for (let y = Math.floor(card.y) - 1; y <= Math.ceil(card.y + card.h); y++) {
      for (let x = Math.floor(card.x) - 1; x <= Math.ceil(card.x + card.w); x++) {
        if (inside(scene, { x, y })) blocked.add(key(scene, { x, y }))
      }
    }
  }
  return blocked
}

function freeCell(scene: Scene, blocked: Set<number>, rand: Rand): Cell {
  const body = new Set(scene.snake.map(c => key(scene, c)))
  for (let i = 0; i < 200; i++) {
    const c = { x: Math.floor(rand() * scene.cols), y: Math.floor(rand() * scene.rows) }
    if (!blocked.has(key(scene, c)) && !body.has(key(scene, c))) return c
  }
  return { x: Math.floor(rand() * scene.cols), y: Math.floor(rand() * scene.rows) }
}

function respawn(scene: Scene, rand: Rand) {
  const blocked = blockedCells(scene)
  scene.snake = [freeCell(scene, blocked, rand)]
  scene.food = freeCell(scene, blocked, rand)
}

/** First step of the shortest path to the food that avoids the cards and the snake's own body; null when walled in. */
export function nextStep(scene: Scene, blocked: Set<number>): Cell | null {
  const head = scene.snake[0]!
  const body = new Set(scene.snake.slice(0, -1).map(c => key(scene, c)))
  const first = new Map<number, Cell>()
  const queue: Cell[] = []
  for (const d of DIRS) {
    const c = { x: head.x + d.x, y: head.y + d.y }
    if (!inside(scene, c) || body.has(key(scene, c)) || blocked.has(key(scene, c))) continue
    first.set(key(scene, c), c)
    queue.push(c)
  }
  const reached = new Map<number, Cell>(queue.map(c => [key(scene, c), c]))
  for (let i = 0; i < queue.length; i++) {
    const c = queue[i]!
    if (c.x === scene.food.x && c.y === scene.food.y) return reached.get(key(scene, c))!
    for (const d of DIRS) {
      const n = { x: c.x + d.x, y: c.y + d.y }
      const k = key(scene, n)
      if (!inside(scene, n) || body.has(k) || blocked.has(k) || reached.has(k)) continue
      reached.set(k, reached.get(key(scene, c))!)
      queue.push(n)
    }
  }
  // No way to the food yet (a card sits in front of it): wander to any open neighbour and wait for the cards to move.
  return first.values().next().value ?? null
}

/** One move of the snake: towards the food, growing when it eats; reborn elsewhere when a card boxes it in. */
export function stepSnake(scene: Scene, rand: Rand = Math.random) {
  const blocked = blockedCells(scene)
  if (blocked.has(key(scene, scene.food))) scene.food = freeCell(scene, blocked, rand)
  const step = nextStep(scene, blocked)
  if (!step) return respawn(scene, rand)
  scene.snake.unshift(step)
  if (step.x === scene.food.x && step.y === scene.food.y) {
    scene.food = freeCell(scene, blocked, rand)
    if (scene.snake.length > MAX_SNAKE) scene.snake.pop()
  }
  else if (scene.snake.length > 3) scene.snake.pop()
}
