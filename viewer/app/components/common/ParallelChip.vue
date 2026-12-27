<script setup lang="ts">
import { mdiAccountGroupOutline } from '@mdi/js'
import { labels } from '~/utils/labels'

// How many agents of a run worked at once; nothing for one after another.
defineProps<{ parallel?: number }>()
</script>

<template>
  <v-chip v-if="parallel && parallel > 1" :prepend-icon="mdiAccountGroupOutline" color="primary" variant="tonal" :title="labels.launch.parallel.title" :text="labels.launch.parallel.chip(parallel)" />
</template>
