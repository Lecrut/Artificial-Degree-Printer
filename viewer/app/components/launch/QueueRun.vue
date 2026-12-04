<script setup lang="ts">
import { mdiArrowDown, mdiArrowUp, mdiDeleteOutline, mdiRestart } from '@mdi/js'
import type { FinishedRun, QueuedRun } from '#shared/types/live'
import { formatDate } from '#shared/utils/format'
import { labels } from '~/utils/labels'
import { runChips, runTitle } from '~/utils/runLabel'

// One run of the queue: waiting (with up, down, remove), going on now, or finished (with how it ended).
const props = defineProps<{ run: QueuedRun | FinishedRun, first?: boolean, last?: boolean, editable?: boolean, color?: string }>()
const emit = defineEmits<{ move: [delta: -1 | 1], remove: [], finish: [] }>()
const q = labels.launch.queue
const end = computed(() => {
  const run = props.run as Partial<FinishedRun>
  if (!run.endedAt) return null
  if (run.error) return { text: `${q.failedStart}: ${run.error}`, color: 'error' }
  if (run.stopped) return { text: q.stopped, color: 'warning' }
  return { text: q.exit(run.exitCode ?? null), color: run.exitCode === 0 ? 'success' : 'error' }
})
// A benchmark task that did not end on its own can go on from its saved state (an own thesis cannot be resumed yet).
const finishable = computed(() => {
  const run = props.run as Partial<FinishedRun>
  return Boolean(run.endedAt && !run.error && run.exitCode !== 0 && !props.run.request.thesis && props.run.request.tasks.length === 1)
})
</script>

<template>
  <v-sheet :color="color ?? 'surface-bright'" class="pa-3">
    <div class="d-flex align-center ga-2">
      <span class="text-subtitle-2 font-weight-bold text-truncate flex-grow-1" :title="runTitle(run.request)">{{ runTitle(run.request) }}</span>
      <v-btn v-if="finishable" :prepend-icon="mdiRestart" size="small" color="primary" variant="tonal" :title="q.finishHint" :text="q.finish" @click="emit('finish')" />
      <template v-if="editable">
        <v-btn :icon="mdiArrowUp" size="small" variant="text" :title="q.up" :disabled="first" @click="emit('move', -1)" />
        <v-btn :icon="mdiArrowDown" size="small" variant="text" :title="q.down" :disabled="last" @click="emit('move', 1)" />
        <v-btn :icon="mdiDeleteOutline" size="small" variant="text" color="error" :title="q.remove" @click="emit('remove')" />
      </template>
    </div>
    <div class="d-flex flex-wrap align-center ga-1 mt-2">
      <v-chip v-for="chip in runChips(run.request)" :key="chip" size="x-small">{{ chip }}</v-chip>
      <v-chip v-if="end" size="x-small" :color="end.color" variant="flat" :title="end.text"><span class="text-truncate">{{ end.text }}</span></v-chip>
      <span v-if="'endedAt' in run" class="text-caption text-medium-emphasis ms-1">{{ formatDate(run.endedAt) }}</span>
    </div>
    <pre v-if="'tail' in run && run.tail?.length && !run.stopped" class="text-caption text-medium-emphasis text-wrap mt-2">{{ run.tail.join('\n') }}</pre>
  </v-sheet>
</template>
