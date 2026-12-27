<script setup lang="ts">
import { mdiFlaskOutline } from '@mdi/js'
import type { Ablation, LaunchRequest } from '#shared/types/live'
import { ABLATIONS, MAX_REPEATS } from '#shared/utils/ablation'
import { labels } from '~/utils/labels'

// The ablation study: every chosen task runs in every chosen variant, as many times as set, each run kept under its own name.
const request = defineModel<LaunchRequest>({ required: true })
const l = labels.launch.ablation
const on = computed({
  get: () => Boolean(request.value.ablations?.length),
  set: (value: boolean) => {
    request.value.ablations = value ? [...ABLATIONS] : []
    if (value) request.value.askHuman = false
  },
})
const repeats = computed({ get: () => request.value.repeats ?? 1, set: (n: number) => (request.value.repeats = n) })
const chosen = computed({ get: () => request.value.ablations ?? [], set: (variants: Ablation[]) => (request.value.ablations = variants) })
const variants = ABLATIONS.map(value => ({ value, title: l.variants[value] ?? value }))
</script>

<template>
  <div>
    <LaunchSwitchField v-model="on" :title="l.title" :hint="l.hint" />
    <v-expand-transition>
      <div v-if="on" class="mt-3">
        <LaunchChoiceList v-model="chosen" :title="l.title" :items="variants" />
        <div class="d-flex text-body-2 mt-4">
          <span class="text-medium-emphasis">{{ l.repeats }}</span>
          <span class="font-weight-bold ms-auto text-primary">{{ repeats }}</span>
        </div>
        <v-slider v-model="repeats" :min="1" :max="MAX_REPEATS" :step="1" show-ticks="always" color="primary" :aria-label="l.repeats" hide-details />
        <v-alert type="info" variant="tonal" density="compact" :icon="mdiFlaskOutline" :text="l.frozen" />
      </div>
    </v-expand-transition>
  </div>
</template>
