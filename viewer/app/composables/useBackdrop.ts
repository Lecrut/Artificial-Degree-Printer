import type { InjectionKey, Ref } from 'vue'
import { createScene, moveCards, stepSnake, type Scene } from '#shared/utils/backdrop'
import { drawBackdrop } from '~/utils/backdrop'

/** The login card now on screen, which the backdrop draws its rainbow ring round (set by AuthCard, read by pages/auth.vue). */
export const AUTH_FRAME: InjectionKey<Ref<HTMLElement | undefined>> = Symbol('auth-frame')

const CELL = 52 // one snake segment; cards are drawn at half of it
const SNAKE_STEP_MS = 140

// Runs the login backdrop on a canvas (§13a): cards drift every frame, the snake moves on a fixed beat.
// With reduced motion asked for, one still frame is drawn and nothing moves. around: the element the rainbow ring goes round.
export function useBackdrop(canvas: Ref<HTMLCanvasElement | null>, around: () => HTMLElement | undefined) {
  let scene: Scene | null = null
  let [frame, start, last, beat] = [0, 0, 0, 0]
  const still = import.meta.client && window.matchMedia('(prefers-reduced-motion: reduce)').matches

  function fit() {
    const el = canvas.value
    if (!el) return
    const dpr = window.devicePixelRatio || 1
    el.width = Math.round(window.innerWidth * dpr)
    el.height = Math.round(window.innerHeight * dpr)
    scene = createScene(Math.ceil(window.innerWidth / CELL), Math.ceil(window.innerHeight / CELL))
    if (still) paint(0)
  }

  function paint(now: number) {
    const ctx = canvas.value?.getContext('2d')
    if (ctx && scene) drawBackdrop(ctx, scene, CELL, Math.max(0, now - start) / 1000, window.devicePixelRatio || 1, around())
  }

  function tick(now: number) {
    if (!scene) return
    moveCards(scene, Math.min(now - last, 100) / 1000)
    last = now
    beat = Math.max(beat, now - 5 * SNAKE_STEP_MS) // after a hidden tab: catch up a little, not for minutes
    for (; now - beat >= SNAKE_STEP_MS; beat += SNAKE_STEP_MS) stepSnake(scene)
    paint(now)
    frame = requestAnimationFrame(tick)
  }

  onMounted(() => {
    fit()
    window.addEventListener('resize', fit)
    if (still) return
    start = last = beat = performance.now()
    frame = requestAnimationFrame(tick)
  })
  onBeforeUnmount(() => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', fit)
  })
}
