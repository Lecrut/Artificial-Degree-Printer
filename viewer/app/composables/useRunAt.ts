import type { InjectionKey } from 'vue'
import type { RunRef } from '#shared/types/run'

const RUN_AT: InjectionKey<Ref<RunRef | null>> = Symbol('run-at')

/** The run a view shows, handed down to everything inside it that fetches more of that run (a plan, a call). */
export function provideRunAt(at: MaybeRefOrGetter<RunRef | null>): void {
  provide(RUN_AT, computed(() => toValue(at)))
}

export function useRunAt(): Ref<RunRef | null> {
  return inject(RUN_AT, ref(null))
}

const RUN_GOING: InjectionKey<Ref<boolean>> = Symbol('run-going')

/** Whether the run a view shows is still going: nothing in it offers to resume it (9.12, "why resume what runs?"). */
export function provideRunGoing(going: MaybeRefOrGetter<boolean>): void {
  provide(RUN_GOING, computed(() => toValue(going)))
}

export function useRunGoing(): Ref<boolean> {
  return inject(RUN_GOING, ref(false))
}
