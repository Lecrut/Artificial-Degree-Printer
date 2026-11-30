<script setup lang="ts">
import { mdiChartTimelineVariant, mdiMagnify } from '@mdi/js'
import type { CallsFocus } from '#shared/types/calls'
import type { RunRef } from '#shared/types/run'
import { labels } from '~/utils/labels'

const props = defineProps<{ at: RunRef, focus?: CallsFocus | null, liveStamp?: string }>()
const { calls, agents, agent, search, focus, pending, error, refresh, openStep, detail, loading, detailFailed, position, move } = useAgentCalls(() => props.at, () => props.liveStamp)
watch(() => props.focus, (next) => {
  if (!next) return
  focus.value = next.steps.length ? next : null
  search.value = next.steps.length ? '' : next.label
}, { immediate: true })

const dialog = computed({
  get: () => openStep.value !== null,
  set: (open: boolean) => { if (!open) openStep.value = null },
})
</script>

<template>
  <v-card>
    <v-card-item :title="labels.agents.title" :subtitle="labels.agents.count(calls.length)">
      <template #append>
        <div class="d-flex flex-wrap align-center ga-3">
          <v-chip
            v-if="focus"
            color="primary"
            variant="tonal"
            closable
            :prepend-icon="mdiChartTimelineVariant"
            @click:close="focus = null"
          >
            {{ labels.agents.entryFilter(focus.label) }}
          </v-chip>
          <v-select v-model="agent" :items="agents" :placeholder="labels.agents.allAgents" clearable hide-details min-width="220" />
          <v-text-field v-model="search" :placeholder="labels.agents.search" :prepend-inner-icon="mdiMagnify" clearable hide-details min-width="260" />
        </div>
      </template>
    </v-card-item>
    <CommonLoadError v-if="error" class="ma-4" @retry="refresh()" />
    <AgentsCallsTable v-else :calls="calls" :loading="pending" :at="at" @open="step => (openStep = step)" />
    <AgentsCallDialog v-model="dialog" :detail="detail" :loading="loading" :failed="detailFailed" :position="position" :total="calls.length" @move="move" />
  </v-card>
</template>
