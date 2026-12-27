<script setup lang="ts">
import { mdiPlay, mdiPlaylistPlus, mdiRocketLaunchOutline } from '@mdi/js'
import { launchSummary } from '~/utils/launchSummary'
import { labels } from '~/utils/labels'

// A new run: a benchmark or an own thesis, started now or put in the queue. The console and „Zatrzymaj” are a panel of their own.
const open = defineModel<boolean>({ required: true })
const emit = defineEmits<{ started: [] }>()
const { status, error, request, start } = useLauncher()
const { error: queueError, enqueue, setPaused } = useRunQueue()
const { thesis, ready, applyExample } = useOwnThesis()
const { examples, pending, load } = useExperimentExamples()
const running = computed(() => status.value?.running ?? false)
const own = ref(false)
const examplesOpen = ref(false)
const canStart = computed(() => (own.value ? ready.value : request.tasks.length > 0))

// "Start" on a suite goes through the queue; an explicit start also lifts the pause left by a stopped run.
async function startNow() {
  if (!own.value && (request.tasks.length > 1 || request.ablations?.length)) {
    if (await enqueue({ ...request, thesis: null })) await setPaused(false)
  }
  else {
    await start(own.value ? { ...thesis } : null)
  }
  if (!error.value && !queueError.value) emit('started')
}

function openExamples() {
  examplesOpen.value = true
  void load()
}
</script>

<template>
  <CommonSidePanel v-model="open" :icon="mdiRocketLaunchOutline" :title="labels.launch.panel" :hint="labels.launch.hint">
    <v-alert v-if="error" type="error" variant="tonal" density="compact" closable :text="error" @click:close="error = null" />
    <v-alert v-if="queueError" type="error" variant="tonal" density="compact" closable :text="queueError" @click:close="queueError = null" />
    <LaunchForm v-model="request" v-model:thesis="thesis" v-model:own="own" @examples="openExamples" />
    <LaunchExamplesDialog v-model="examplesOpen" :examples="examples" :pending="pending" @pick="applyExample" />
    <template #actions>
      <!-- The fields stay editable while a run goes on: the next one is put together for the queue meanwhile. -->
      <div v-if="!own" class="text-body-2 mb-2" :class="canStart ? '' : 'text-warning'">{{ launchSummary(request) }}</div>
      <div v-if="running" class="text-body-2 text-medium-emphasis mb-2">{{ labels.launch.runningHint }}</div>
      <div class="d-flex ga-2">
        <v-btn
          v-if="!running" :prepend-icon="mdiPlay" color="primary" variant="flat" size="large" class="flex-grow-1"
          :disabled="!canStart" :text="labels.launch.start" @click="startNow"
        />
        <v-btn
          :prepend-icon="mdiPlaylistPlus" color="primary" :variant="running ? 'flat' : 'tonal'" size="large" class="flex-grow-1"
          :disabled="!canStart" :text="labels.launch.enqueue" @click="enqueue({ ...request, thesis: own ? { ...thesis } : null })"
        />
      </div>
    </template>
  </CommonSidePanel>
</template>
