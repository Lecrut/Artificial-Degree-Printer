<script setup lang="ts">
import { mdiFlaskOutline } from '@mdi/js'
import { ablationOf } from '#shared/utils/ablation'
import { labels } from '~/utils/labels'

// Which variant of the ablation study a run is; nothing for an ordinary run.
const props = defineProps<{ task: string }>()
const run = computed(() => ablationOf(props.task))
</script>

<template>
  <v-chip v-if="run" :prepend-icon="mdiFlaskOutline" color="secondary" variant="tonal" :text="labels.launch.ablation.chip(labels.launch.ablation.variants[run.variant] ?? run.variant, run.repeat)" />
</template>
