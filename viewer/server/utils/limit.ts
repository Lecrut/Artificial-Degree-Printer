/** Runs at most `max` of the tasks given to it at once; the rest wait in order. */
export function limiter(max: number) {
  let running = 0
  const waiting: (() => void)[] = []
  return async <T>(task: () => Promise<T>): Promise<T> => {
    if (running >= max) await new Promise<void>(resolve => waiting.push(resolve))
    else running++
    try {
      return await task()
    }
    finally {
      const next = waiting.shift()
      if (next) next() // takes over this place
      else running--
    }
  }
}
