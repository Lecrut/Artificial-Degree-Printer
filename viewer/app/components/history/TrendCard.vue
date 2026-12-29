<script setup lang="ts">
import { mdiChartLine } from '@mdi/js'
import { formatTokens } from '#shared/utils/format'
import type { TrendMetric, TrendPoint } from '#shared/utils/historyStats'
import { groupLabel } from '~/utils/groupLabel'
import { labels } from '~/utils/labels'
import { runPage } from '~/utils/runUrls'
import { runBars, trendLine } from '~/utils/trendChart'

const props = defineProps<{ points: TrendPoint[], tasks: string[] }>()
const task = defineModel<string | null>('task', { required: true })
const metric = defineModel<TrendMetric>('metric', { required: true })

const ink = useChartInk()
// A run whose log does not hold the metric is left out (and counted in the subtitle), never drawn as a zero.
const known = computed(() => props.points.filter(p => p.value !== null))
const groups = computed(() => props.tasks.map(value => ({ value, title: groupLabel(value) })))
const metrics = Object.entries(labels.history.metrics).map(([value, title]) => ({ value, title }))
const last = computed(() => known.value.at(-1)?.value ?? null)
const plain = (v: number) => (Number.isInteger(v) ? v.toLocaleString('pl-PL') : v.toFixed(1))
const format = computed(() => (metric.value === 'tokens' ? (v: number) => formatTokens(v) : plain))
const lastFormat = computed(() => (known.value.at(-1)?.estimated ? (v: number) => formatTokens(v, true) : format.value))
// One task is a line of its progress; runs of different tasks are bars side by side.
const option = computed(() => (task.value ? trendLine : runBars)(ink.value, known.value, labels.history.metrics[metric.value], format.value))

// A click on a point opens that run.
function open(index: number) {
  const point = known.value[index]
  if (point) void navigateTo(runPage({ source: 'git', ref: point.short, task: point.task }))
}
</script>

<template>
  <v-card>
    <v-card-item :title="labels.history.trend" :subtitle="labels.history.shown(known.length, points.length)" :prepend-icon="mdiChartLine">
      <template #append>
        <div class="d-flex flex-wrap ga-3">
          <v-select v-model="task" :items="groups" :placeholder="labels.history.allRuns" persistent-placeholder clearable hide-details min-width="260" />
          <v-select v-model="metric" :items="metrics" hide-details min-width="220" />
        </div>
      </template>
    </v-card-item>
    <v-card-text>
      <div v-if="known.length > 1" class="d-flex align-end ga-6">
        <LazyCommonChart :option="option" :height="220" class="flex-grow-1" @pick="open" />
        <div class="text-end">
          <CommonCountUp :value="last" :format="lastFormat" class="text-h3 font-weight-bold text-primary d-block" />
          <div class="text-caption text-medium-emphasis">{{ labels.history.latest }}</div>
        </div>
      </div>
      <div v-else class="text-medium-emphasis py-6">{{ labels.history.trendEmpty }}</div>
    </v-card-text>
  </v-card>
</template>
