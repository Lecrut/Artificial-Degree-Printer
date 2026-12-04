<script setup lang="ts">
import { mdiRestart } from '@mdi/js'
import type { LaunchProvider } from '#shared/types/live'
import type { RunEvent } from '#shared/types/run'
import { taskKey } from '#shared/utils/launch'
import { runProvider } from '#shared/utils/live'
import { labels } from '~/utils/labels'

// A run stopped before its end (the author left, the process died): finish it from where it stopped, through the queue.
const props = defineProps<{ task: string, status: string, events: RunEvent[] }>()
const { error, finish } = useRunQueue()
const key = computed(() => taskKey(props.task))
const busy = ref(false)
const sent = ref(false)

async function finishRun() {
  if (!key.value) return
  busy.value = true
  const provider = (runProvider(props.events) ?? 'ollama') as LaunchProvider
  sent.value = await finish({ tasks: [key.value], provider, template: null, askHuman: false })
  busy.value = false
}
</script>

<template>
  <v-alert type="warning" variant="tonal" :text="key ? labels.live.stopped(status) : labels.live.stoppedOwn(status)">
    <template v-if="key" #append>
      <v-btn color="primary" variant="flat" :prepend-icon="mdiRestart" :loading="busy" :disabled="sent" :text="labels.live.finish" @click="finishRun" />
    </template>
    <div v-if="error" class="text-error mt-2">{{ error }}</div>
  </v-alert>
</template>
