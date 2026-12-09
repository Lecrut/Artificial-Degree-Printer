<script setup lang="ts">
import { mdiPauseCircleOutline } from '@mdi/js'
import { labels } from '~/utils/labels'

// „Eksportuj i wstrzymaj” beside the run: the harness finishes the task it works on, then pauses with the thesis to
// download and asks for the author's edits and notes (`LivePauseCard`). `paused`: that question is already waiting.
const props = defineProps<{ task: string, paused: boolean }>()
const { requested, error, request } = usePauseRequest()
watch(() => props.paused, (now) => { if (now) requested.value = false })
</script>

<template>
  <div class="d-flex align-center ga-2">
    <v-chip v-if="requested && !paused" color="warning" variant="tonal" :text="labels.experiment.pause.pending" />
    <v-tooltip :text="error ?? labels.experiment.pause.buttonHint" location="bottom">
      <template #activator="{ props: tip }">
        <v-btn
          v-bind="tip"
          color="warning"
          variant="tonal"
          :prepend-icon="mdiPauseCircleOutline"
          :disabled="requested || paused"
          :text="labels.experiment.pause.button"
          @click="request(task)"
        />
      </template>
    </v-tooltip>
  </div>
</template>
