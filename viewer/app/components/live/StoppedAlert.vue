<script setup lang="ts">
import { mdiRestart } from '@mdi/js'
import type { LaunchProvider } from '#shared/types/live'
import type { RunEvent } from '#shared/types/run'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { taskKey } from '#shared/utils/launch'
import { runParallel, runProvider } from '#shared/utils/live'
import { labels } from '~/utils/labels'

// A run stopped before its end (the author left, the process died): finish it from where it stopped, through the queue.
const props = defineProps<{ task: string, status: string, events: RunEvent[] }>()
const { error, finish } = useRunQueue()
const key = computed(() => taskKey(props.task))
// An own thesis goes on too (9.12): it is resumed as the experiment it is.
const experiment = computed(() => (EXPERIMENT_NAME.test(props.task) ? props.task : null))
const resumable = computed(() => Boolean(key.value || experiment.value))
const busy = ref(false)
const sent = ref(false)

const { allowed, fallback } = useProviders()

async function finishRun() {
  if (!resumable.value) return
  busy.value = true
  const used = runProvider(props.events) as LaunchProvider | null
  const provider = used && allowed.includes(used) ? used : fallback
  const target = key.value ? { tasks: [key.value] } : { tasks: [], experiment: experiment.value }
  sent.value = await finish({ ...target, provider, template: null, askHuman: false, parallel: runParallel(props.events) })
  busy.value = false
}
</script>

<template>
  <v-alert type="warning" variant="tonal" :text="labels.live.stopped(status)">
    <template v-if="resumable" #append>
      <v-btn color="primary" variant="flat" :prepend-icon="mdiRestart" :loading="busy" :disabled="sent" :text="labels.live.finish" @click="finishRun" />
    </template>
    <div v-if="error" class="text-error mt-2">{{ error }}</div>
  </v-alert>
</template>
