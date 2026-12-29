<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'
import { groupRuns } from '#shared/utils/taskGroups'
import { groupLabel } from '~/utils/groupLabel'

// The runs of a history dialog, each whole: one task at a time, chosen above them.
const props = defineProps<{ tasks: TaskSummary[], source: SourceKind, at: string }>()
const groups = computed(() => groupRuns(props.tasks))
const chosen = ref<string>()
const shown = computed(() => groups.value.find(g => g.key === chosen.value) ?? groups.value[0])
</script>

<template>
  <div class="d-flex flex-column ga-4">
    <v-chip-group v-if="groups.length > 1" :model-value="shown?.key" mandatory column selected-class="bg-primary" @update:model-value="chosen = $event">
      <v-chip v-for="group in groups" :key="group.key" :value="group.key" variant="outlined">{{ groupLabel(group.key) }} ({{ group.runs.length }})</v-chip>
    </v-chip-group>
    <v-row v-if="shown">
      <v-col v-for="summary in shown.runs" :key="summary.task" cols="12" md="6">
        <HistoryCommitTask :summary="summary" :at="{ source, ref: at, task: summary.task }" />
      </v-col>
    </v-row>
  </div>
</template>
