import type { CommitSummary } from '#shared/types/run'
import { dayOf } from '#shared/utils/audit'
import { filterHistory, historyKpis, runVariantsOf, statusesOf, tasksOf, trend, type TrendMetric } from '#shared/utils/historyStats'
import type { RunVariant } from '#shared/utils/taskGroups'

export type RangePreset = 'all' | '3d' | '7d' | '14d' | 'custom'

const DAY_MS = 86_400_000
const isoDay = (date: Date) => dayOf(date.toISOString())

/** Filters of the history dashboard (date range, tasks, statuses) and what they show: tiles, trend, commits. */
export function useHistoryDashboard(commits: MaybeRefOrGetter<CommitSummary[]>) {
  const preset = ref<RangePreset>('all')
  const custom = ref<Date[]>([])
  const tasks = ref<string[]>([])
  const variants = ref<RunVariant[]>([])
  const statuses = ref<string[]>([])

  const range = computed(() => {
    if (preset.value === 'custom' && custom.value.length) {
      const days = custom.value.map(isoDay).sort()
      return { from: days[0] ?? null, to: days.at(-1) ?? null }
    }
    const days = { '3d': 3, '7d': 7, '14d': 14 }[preset.value as '3d' | '7d' | '14d']
    return { from: days ? isoDay(new Date(Date.now() - days * DAY_MS)) : null, to: null }
  })

  const filtered = computed(() => filterHistory(toValue(commits), { ...range.value, tasks: tasks.value, variants: variants.value, statuses: statuses.value }))
  const kpis = computed(() => historyKpis(filtered.value))

  const allTasks = computed(() => tasksOf(toValue(commits)))
  // No task picked: the trend shows every run.
  const trendTask = ref<string | null>(null)
  const trendMetric = ref<TrendMetric>('tokens')
  const points = computed(() => trend(filtered.value, trendTask.value, trendMetric.value))

  return {
    preset, custom, tasks, variants, statuses, filtered, kpis, trendTask, trendMetric, points,
    allTasks,
    allVariants: computed(() => runVariantsOf(toValue(commits))),
    allStatuses: computed(() => statusesOf(toValue(commits))),
  }
}
