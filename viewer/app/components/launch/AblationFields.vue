<script setup lang="ts">
import { mdiFlaskOutline } from '@mdi/js'
import type { LaunchRequest } from '#shared/types/live'
import { ABLATIONS, MAX_REPEATS } from '#shared/utils/ablation'
import { splitRuns } from '#shared/utils/launch'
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
const runs = computed(() => splitRuns(request.value).length)
</script>

<template>
  <div>
    <v-switch v-model="on" color="primary" :label="l.title" :hint="l.hint" persistent-hint />
    <v-expand-transition>
      <div v-if="on" class="mt-3">
        <v-chip-group v-model="request.ablations" multiple filter column color="primary">
          <v-chip v-for="variant in ABLATIONS" :key="variant" :value="variant" :text="l.variants[variant]" />
        </v-chip-group>
        <div class="d-flex text-body-2 mt-2">
          <span class="text-medium-emphasis">{{ l.repeats }}</span>
          <span class="font-weight-bold ms-auto text-primary">{{ repeats }}</span>
        </div>
        <v-slider v-model="repeats" :min="1" :max="MAX_REPEATS" :step="1" show-ticks="always" color="primary" :aria-label="l.repeats" hide-details />
        <v-alert type="info" variant="tonal" density="compact" :icon="mdiFlaskOutline" :text="l.runs(runs)" />
      </div>
    </v-expand-transition>
  </div>
</template>
