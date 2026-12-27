<script setup lang="ts">
import { mdiCompareHorizontal, mdiOpenInNew } from '@mdi/js'
import type { RunRef, TaskSummary } from '#shared/types/run'
import { runKey } from '#shared/utils/compare'
import { formatDate, formatDuration, formatTokens } from '#shared/utils/format'
import { labels } from '~/utils/labels'
import { runPage } from '~/utils/runUrls'

// One task of a commit in the commit dialog: its whole description and every number of its summary.
const props = defineProps<{ summary: TaskSummary, at: RunRef }>()
const stats = computed(() => {
  const s = props.summary
  return [
    [labels.stats.tasks, `${s.tasksDone}/${s.tasksTotal}`],
    [labels.stats.llmCalls, s.llmCalls],
    [labels.stats.tokens, formatTokens(s.tokens, s.tokensEstimated)],
    [labels.stats.duration, formatDuration(s.durationSeconds)],
    [labels.stats.failedVerdicts, s.failedVerdicts],
    [labels.stats.rejectedWrites, s.rejectedWrites],
    [labels.stats.planVersions, s.planVersions],
    [labels.stats.replans, s.replans],
  ] as const
})
</script>

<template>
  <v-card variant="tonal" height="100%">
    <v-card-item :title="summary.task">
      <template #append>
        <CommonAblationChip :task="summary.task" class="me-1" />
        <CommonParallelChip :parallel="summary.parallel" class="me-1" />
        <CommonStatusChip :status="summary.status" />
      </template>
      <v-card-subtitle v-if="summary.started" class="px-0">
        {{ formatDate(summary.started) }}<template v-if="summary.ended"> – {{ formatDate(summary.ended) }}</template>
      </v-card-subtitle>
    </v-card-item>
    <v-card-text>
      <p v-if="summary.title" class="text-body-2 mb-4">{{ summary.title }}</p>
      <v-row dense>
        <v-col v-for="[label, value] in stats" :key="label" cols="6" sm="4">
          <div class="text-h6">{{ value }}</div>
          <div class="text-caption text-medium-emphasis">{{ label }}</div>
        </v-col>
      </v-row>
    </v-card-text>
    <v-card-actions class="px-4 pb-4">
      <v-btn :to="runPage(at)" color="primary" variant="flat" :prepend-icon="mdiOpenInNew" :text="labels.history.dialog.open" />
      <v-btn :to="{ path: '/compare', query: { runs: runKey(at) } }" variant="tonal" :prepend-icon="mdiCompareHorizontal" :text="labels.nav.compareThis" />
    </v-card-actions>
  </v-card>
</template>
