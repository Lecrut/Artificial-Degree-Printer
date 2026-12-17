<script setup lang="ts">
import { mdiPower, mdiServerNetwork } from '@mdi/js'
import { machineColor } from '#shared/utils/colors'
import { labels } from '~/utils/labels'

// The cloud VM of the deployed viewer (ARCHITECTURE.md §13a): its phase, and start / stop.
const { phase, busy, error, start, stop } = useMachine()

function confirmStop() {
  if (window.confirm(labels.cloud.machine.stopConfirm)) void stop()
}
</script>

<template>
  <v-alert :color="machineColor(phase)" variant="tonal" :icon="mdiServerNetwork" :title="labels.cloud.machine.title" :text="labels.cloud.machine.phases[phase]">
    <template #append>
      <v-btn v-if="phase === 'off'" color="primary" variant="flat" :loading="busy" :prepend-icon="mdiPower" :text="labels.cloud.machine.start" @click="start" />
      <v-btn v-else-if="phase === 'ready'" variant="tonal" :loading="busy" :prepend-icon="mdiPower" :text="labels.cloud.machine.stop" @click="confirmStop" />
      <v-progress-circular v-else indeterminate size="20" width="2" />
    </template>
    <div v-if="error" class="text-error text-body-2 mt-2">{{ error }}</div>
    <CloudSaveResults v-if="phase === 'ready'" class="mt-3" />
  </v-alert>
</template>
