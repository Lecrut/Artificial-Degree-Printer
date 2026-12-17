<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'
import { splitTasks } from '#shared/utils/experiment'
import { labels } from '~/utils/labels'

// The tasks of a history dialog, each whole: the benchmarks, then the own theses under their own heading.
const props = defineProps<{ tasks: TaskSummary[], source: SourceKind, at: string }>()
const groups = computed(() => splitTasks(props.tasks))
</script>

<template>
  <div class="d-flex flex-column ga-4">
    <v-row v-if="groups.benchmarks.length">
      <v-col v-for="summary in groups.benchmarks" :key="summary.task" cols="12" md="6">
        <HistoryCommitTask :summary="summary" :at="{ source, ref: at, task: summary.task }" />
      </v-col>
    </v-row>
    <template v-if="groups.own.length">
      <div class="text-subtitle-1 font-weight-bold">{{ labels.history.own }}</div>
      <v-row>
        <v-col v-for="summary in groups.own" :key="summary.task" cols="12" md="6">
          <HistoryCommitTask :summary="summary" :at="{ source, ref: at, task: summary.task }" />
        </v-col>
      </v-row>
    </template>
  </div>
</template>
