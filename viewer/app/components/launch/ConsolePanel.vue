<script setup lang="ts">
import { mdiConsoleLine, mdiStop } from '@mdi/js'
import { formatDate } from '#shared/utils/format'
import { labels } from '~/utils/labels'

// The process `main.py` the viewer started: its state, its output, and „Zatrzymaj”.
const open = defineModel<boolean>({ required: true })
const { status, error, stop } = useLauncher()
const running = computed(() => status.value?.running ?? false)
const exitCode = computed(() => status.value?.exitCode ?? null)
</script>

<template>
  <CommonSidePanel v-model="open" :icon="mdiConsoleLine" :title="labels.launch.console" :hint="labels.launch.consoleHint" fill>
    <v-alert v-if="error" type="error" variant="tonal" density="compact" closable :text="error" @click:close="error = null" />
    <div class="d-flex flex-wrap align-center ga-2">
      <v-chip v-if="running" color="primary" variant="flat">{{ labels.launch.running }} · PID {{ status?.pid }}</v-chip>
      <v-chip v-else-if="exitCode !== null" :color="exitCode === 0 ? 'success' : 'error'" variant="flat">{{ labels.launch.exit(exitCode) }}</v-chip>
      <v-chip v-if="status?.startedAt">{{ formatDate(status.startedAt) }}</v-chip>
    </div>
    <LaunchConsoleTail :status="status" />
    <template v-if="running" #actions>
      <v-btn :prepend-icon="mdiStop" color="error" variant="flat" size="large" block :text="labels.launch.stop" @click="stop" />
    </template>
  </CommonSidePanel>
</template>
