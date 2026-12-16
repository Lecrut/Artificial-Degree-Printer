import { describe, expect, test } from 'bun:test'
import { blockedCells, CARD_UNIT, createScene, moveCards, nextStep, stepSnake, type Scene } from './backdrop'

const empty = (): Scene => ({ cols: 20, rows: 10, cards: [], snake: [{ x: 2, y: 5 }], food: { x: 8, y: 5 } })

describe('login backdrop', () => {
  test('the snake heads for the food', () => {
    expect(nextStep(empty(), new Set())).toEqual({ x: 3, y: 5 })
  })

  test('it goes around a card instead of through it', () => {
    const scene = { ...empty(), cards: [{ x: 4, y: 3, w: 2, h: 3, vx: 0, vy: 0, fans: 1 }] }
    const blocked = blockedCells(scene)
    for (let i = 0; i < 30 && !(scene.snake[0]!.x === 8 && scene.snake[0]!.y === 5); i++) {
      stepSnake(scene, () => 0.5)
      expect(blocked.has(scene.snake[0]!.y * scene.cols + scene.snake[0]!.x)).toBe(false)
    }
    expect(scene.snake.length).toBeGreaterThan(1)
  })

  test('boxed in by cards, it is reborn instead of freezing', () => {
    const scene = { ...empty(), cols: 3, rows: 3, snake: [{ x: 1, y: 1 }], food: { x: 0, y: 0 }, cards: [{ x: 0, y: 0, w: 3, h: 3, vx: 0, vy: 0, fans: 1 }] }
    expect(nextStep(scene, blockedCells(scene))).toBeNull()
    expect(() => stepSnake(scene, () => 0.1)).not.toThrow()
  })

  test('every card has one to three fans and room for them', () => {
    for (const card of createScene(80, 40).cards) {
      expect(card.fans).toBeGreaterThanOrEqual(1)
      expect(card.fans).toBeLessThanOrEqual(3)
      expect(card.w).toBe((card.fans * 2 + 1) * CARD_UNIT)
    }
  })

  test('cards stay on the screen', () => {
    const scene = createScene(40, 20, () => 0.9)
    for (let i = 0; i < 500; i++) moveCards(scene, 0.1)
    for (const card of scene.cards) {
      expect(card.x).toBeGreaterThanOrEqual(0)
      expect(card.x + card.w).toBeLessThanOrEqual(40)
      expect(card.y + card.h).toBeLessThanOrEqual(20)
    }
  })
})
