<script setup lang="ts">
import type { ComponentPublicInstance } from 'vue'
import { AUTH_FRAME } from '~/composables/useBackdrop'

// One frame for the login pages (§13a): a narrow card in the middle, the form or the message in it.
// The card tells the backdrop (pages/auth.vue) where it is, for the rainbow ring round it.
defineProps<{ title: string, subtitle?: string, icon: string }>()
const card = ref<ComponentPublicInstance | null>(null)
const frame = inject(AUTH_FRAME, null)
watchEffect(() => {
  if (frame && card.value) frame.value = card.value.$el
})
onBeforeUnmount(() => {
  if (frame?.value === card.value?.$el) frame!.value = undefined
})
</script>

<template>
  <!-- the visible page height: screen minus the app bar (64) and the container's padding (2 × 32) -->
  <v-sheet color="transparent" min-height="calc(100dvh - 128px)" class="d-flex align-center justify-center">
    <v-card ref="card" width="440" :title="title" :subtitle="subtitle" :prepend-icon="icon">
      <v-card-text class="d-flex flex-column ga-3">
        <slot />
      </v-card-text>
    </v-card>
  </v-sheet>
</template>
