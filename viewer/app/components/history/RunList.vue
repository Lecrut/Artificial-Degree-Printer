<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'

// A click on the card opens it larger (`open`); a run's line still goes straight to its run.
defineProps<{ title: string, subtitle: string, source: SourceKind, at: string, tasks: TaskSummary[] }>()
const emit = defineEmits<{ open: [] }>()
</script>

<template>
  <CommonHoverCard class="cursor-pointer" @click="emit('open')">
    <v-card-item :title="title" :subtitle="subtitle" />
    <HistoryRunGroups :tasks="tasks" :source="source" :at="at" @click.stop />
  </CommonHoverCard>
</template>
