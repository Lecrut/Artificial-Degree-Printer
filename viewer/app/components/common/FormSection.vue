<script setup lang="ts">
// One part of a form (what to run, the topic, the project, the settings): a heading, an optional hint, the fields.
defineProps<{ title: string, hint?: string }>()
</script>

<template>
  <section class="d-flex flex-column ga-3">
    <div>
      <div class="text-overline text-primary">{{ title }}</div>
      <div v-if="hint" class="text-caption text-medium-emphasis">{{ hint }}</div>
    </div>
    <slot />
  </section>
</template>
