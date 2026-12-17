<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'
import { runPage } from '~/utils/runUrls'

// A click on the card opens it larger (`open`); a task row still goes straight to its run.
const props = defineProps<{ title: string, subtitle: string, source: SourceKind, at: string, tasks: TaskSummary[] }>()
const emit = defineEmits<{ open: [] }>()

const link = (task: string) => runPage({ source: props.source, ref: props.at, task })
</script>

<template>
  <CommonHoverCard class="cursor-pointer" @click="emit('open')">
    <v-card-item :title="title" :subtitle="subtitle" />
    <v-list density="compact" class="py-0" @click.stop>
      <HistoryTaskStatusRow v-for="summary in tasks" :key="summary.task" :summary="summary" :to="link(summary.task)" />
    </v-list>
  </CommonHoverCard>
</template>
