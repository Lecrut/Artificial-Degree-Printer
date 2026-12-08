<script setup lang="ts">
import { mdiClose, mdiConsoleLine } from '@mdi/js'
import { useDisplay } from 'vuetify'
import { formatDate } from '#shared/utils/format'
import { labels } from '~/utils/labels'

// Start, stop and the console of a benchmark or an own thesis, in a side panel beside the live view: logs and progress at once.
const open = defineModel<boolean>({ required: true })
const { status, error, request, start, stop } = useLauncher()
const { error: queueError, enqueue, setPaused } = useRunQueue()
const { thesis, ready, rename, applyExample } = useOwnThesis()
const { examples, pending, load } = useExperimentExamples()
const { smAndDown } = useDisplay()
const running = computed(() => status.value?.running ?? false)
const own = ref(false)
const examplesOpen = ref(false)

// "Start" on a suite goes through the queue; an explicit start also lifts the pause left by a stopped run.
async function startSuite() {
  if (await enqueue({ ...request, thesis: null })) await setPaused(false)
}

function openExamples() {
  examplesOpen.value = true
  void load()
}
</script>

<template>
  <v-navigation-drawer v-model="open" location="end" :width="smAndDown ? 360 : 520" :temporary="smAndDown" border="s" color="surface">
    <div class="d-flex flex-column ga-4 pa-4 fill-height">
      <div class="d-flex align-center ga-3">
        <v-avatar color="primary" variant="tonal" size="40"><v-icon :icon="mdiConsoleLine" /></v-avatar>
        <div class="flex-grow-1">
          <div class="text-subtitle-1 font-weight-bold">{{ labels.launch.panel }}</div>
          <div class="text-caption text-medium-emphasis">{{ labels.launch.hint }}</div>
        </div>
        <v-btn :icon="mdiClose" variant="text" size="small" @click="open = false" />
      </div>
      <v-alert v-if="error" type="error" variant="tonal" density="compact" closable :text="error" @click:close="error = null" />
      <v-alert v-if="queueError" type="error" variant="tonal" density="compact" closable :text="queueError" @click:close="queueError = null" />
      <LaunchForm
        v-model="request"
        v-model:thesis="thesis"
        v-model:own="own"
        :running="running"
        :thesis-ready="ready"
        @start="!own && request.tasks.length > 1 ? startSuite() : start(own ? { ...thesis } : null)"
        @stop="stop"
        @enqueue="enqueue({ ...request, thesis: own ? { ...thesis } : null })"
        @rename="rename"
        @examples="openExamples"
      />
      <div class="d-flex flex-wrap align-center ga-2">
        <span class="text-overline text-primary me-auto">{{ labels.launch.console }}</span>
        <v-chip v-if="running" color="primary" variant="flat">{{ labels.launch.running }} · PID {{ status?.pid }}</v-chip>
        <v-chip v-else-if="status?.exitCode !== null && status?.exitCode !== undefined" :color="status.exitCode === 0 ? 'success' : 'error'" variant="flat">
          {{ labels.launch.exit(status.exitCode) }}
        </v-chip>
        <v-chip v-if="status?.startedAt">{{ formatDate(status.startedAt) }}</v-chip>
      </div>
      <LaunchConsoleTail :status="status" />
    </div>
    <LaunchExamplesDialog v-model="examplesOpen" :examples="examples" :pending="pending" @pick="applyExample" />
  </v-navigation-drawer>
</template>
