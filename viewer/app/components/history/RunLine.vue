<script setup lang="ts">
import type { TaskSummary } from '#shared/types/run'
import { formatDuration, formatTokens } from '#shared/utils/format'
import { runStatusColor } from '#shared/utils/states'
import { runLabelInGroup } from '~/utils/groupLabel'
import { runStatusIcon } from '~/utils/icons'
import { labels } from '~/utils/labels'

// A run in one line under its task: how it ended, which one it is, its tokens and time (on a phone below the name).
// The rest is on its page.
defineProps<{ summary: TaskSummary, to: string }>()
</script>

<template>
  <v-list-item :to="to" class="ps-6">
    <div class="d-flex flex-wrap align-center ga-2">
      <v-icon :icon="runStatusIcon(summary.status)" :color="runStatusColor(summary.status)" :title="summary.status" size="20" />
      <span class="text-body-2 me-auto">{{ runLabelInGroup(summary.task) }}</span>
      <span class="d-flex ga-3 ms-auto text-caption text-medium-emphasis text-no-wrap">
        <span v-if="summary.parallel && summary.parallel > 1" :title="labels.launch.parallel.title">{{ labels.launch.parallel.chip(summary.parallel) }}</span>
        <span :title="labels.stats.tokens">{{ formatTokens(summary.tokens, summary.tokensEstimated) }}</span>
        <span :title="labels.stats.duration">{{ formatDuration(summary.durationSeconds) }}</span>
      </span>
    </div>
  </v-list-item>
</template>
