<script setup lang="ts">
import type { SourceKind, TaskSummary } from '#shared/types/run'
import { runStatusColor } from '#shared/utils/states'
import { groupRuns } from '#shared/utils/taskGroups'
import { groupLabel } from '~/utils/groupLabel'
import { runStatusIcon } from '~/utils/icons'
import { labels } from '~/utils/labels'
import { runPage } from '~/utils/runUrls'

// Many runs in little room: a folded group per task with how its runs ended; unfolded, a line per run. One is open at a time.
const props = defineProps<{ tasks: TaskSummary[], source: SourceKind, at: string }>()
const groups = computed(() => groupRuns(props.tasks).map(g => ({
  ...g,
  statuses: [...new Set(g.runs.map(r => r.status))].sort().map(status => ({ status, count: g.runs.filter(r => r.status === status).length })),
})))
</script>

<template>
  <v-list density="compact" open-strategy="single" class="py-0 pb-2 bg-transparent">
    <v-list-group v-for="group in groups" :key="group.key" :value="group.key">
      <template #activator="{ props: activator, isOpen }">
        <v-list-item v-bind="activator" :title="groupLabel(group.key)" :subtitle="labels.history.runs(group.runs.length)">
          <template #append="{ isActive }">
            <div class="d-flex align-center ga-1">
              <v-chip v-for="s in group.statuses" :key="s.status" :color="runStatusColor(s.status)" :prepend-icon="runStatusIcon(s.status)" :title="s.status">{{ s.count }}</v-chip>
              <v-icon :icon="isOpen || isActive ? '$collapse' : '$expand'" class="ms-1" />
            </div>
          </template>
        </v-list-item>
      </template>
      <HistoryRunLine v-for="run in group.runs" :key="run.task" :summary="run" :to="runPage({ source, ref: at, task: run.task })" />
    </v-list-group>
  </v-list>
</template>
