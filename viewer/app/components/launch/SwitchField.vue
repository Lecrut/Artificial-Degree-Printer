<script setup lang="ts">
// A setting that is on or off: its name and what it does at the left, the switch at the right.
defineProps<{ title: string, hint: string }>()
const model = defineModel<boolean>({ required: true })
</script>

<template>
  <div class="d-flex align-center ga-4">
    <div class="flex-grow-1 cursor-pointer" @click="model = !model">
      <div class="text-body-1">{{ title }}</div>
      <div class="text-body-2 text-medium-emphasis">{{ hint }}</div>
    </div>
    <v-switch v-model="model" color="primary" base-color="grey" inset density="compact" class="flex-grow-0 flex-shrink-0" :aria-label="title" hide-details />
  </div>
</template>
