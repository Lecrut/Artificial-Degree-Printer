<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'
import { splitTasks } from '#shared/utils/experiment'
import { labels } from '~/utils/labels'
import { runPage } from '~/utils/runUrls'

// The tasks of a history card: the benchmarks, then the own theses as a subsection; a row goes to its run.
const props = defineProps<{ tasks: TaskSummary[], source: SourceKind, at: string }>()
const groups = computed(() => splitTasks(props.tasks))
const link = (task: string) => runPage({ source: props.source, ref: props.at, task })
</script>

<template>
  <v-list density="compact" class="py-0 bg-transparent">
    <HistoryTaskStatusRow v-for="summary in groups.benchmarks" :key="summary.task" :summary="summary" :to="link(summary.task)" />
    <template v-if="groups.own.length">
      <v-list-subheader>{{ labels.history.own }}</v-list-subheader>
      <HistoryTaskStatusRow v-for="summary in groups.own" :key="summary.task" :summary="summary" :to="link(summary.task)" />
    </template>
  </v-list>
</template>
