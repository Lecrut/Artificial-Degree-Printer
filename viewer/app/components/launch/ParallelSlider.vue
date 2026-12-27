<script setup lang="ts">
import { mdiAccountGroupOutline, mdiAccountOutline } from '@mdi/js'
import { MAX_PARALLEL } from '#shared/utils/launch'
import { labels } from '~/utils/labels'

// How many agents work at once (`main.py --parallel`): a stepped slider, the chosen number in words above it.
const model = defineModel<number | undefined>({ required: true })
const l = labels.launch.parallel
const value = computed({ get: () => model.value ?? 1, set: (n: number) => (model.value = n) })
// The more agents at once, the warmer the colour.
const COLORS = ['secondary', 'primary', 'lime', 'warning', 'deep-orange'] as const
const color = computed(() => COLORS[value.value - 1] ?? 'secondary')
</script>

<template>
  <div>
    <div class="d-flex align-center ga-2">
      <v-icon :icon="value > 1 ? mdiAccountGroupOutline : mdiAccountOutline" :color="color" size="20" />
      <span class="text-body-1">{{ l.title }}</span>
      <span class="text-body-2 font-weight-bold ms-auto" :class="`text-${color}`">{{ l.value[value] }}</span>
    </div>
    <v-slider
      v-model="value" :min="1" :max="MAX_PARALLEL" :step="1" show-ticks="always" tick-size="6" track-size="8" thumb-size="22"
      :color="color" :aria-label="l.title" hide-details
    />
    <div class="text-body-2 text-medium-emphasis">{{ l.hint }}</div>
  </div>
</template>
