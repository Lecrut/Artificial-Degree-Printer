<script setup lang="ts">
import { mdiCommentEditOutline, mdiFindReplace } from '@mdi/js'
import type { ReviewMode } from '#shared/types/live'
import { labels } from '~/utils/labels'

// The reviewer's two-sided switch: a comment on the left in orange, a change on the right in red; either word switches too.
// A tinted pill with a square knob carrying the mode's icon. In the review bar above the thesis and in the box at a selected passage, both on the same mode.
const mode = defineModel<ReviewMode>({ required: true })
const replacing = computed(() => mode.value === 'replace')
const color = computed(() => (replacing.value ? 'error' : 'warning'))
function toggle() {
  mode.value = replacing.value ? 'comment' : 'replace'
}
</script>

<template>
  <div class="d-flex align-center ga-2">
    <span
      class="text-body-2 font-weight-bold cursor-pointer"
      :class="replacing ? 'text-disabled' : 'text-warning'"
      @click="mode = 'comment'"
    >{{ labels.thesis.review.modes.comment }}</span>
    <v-card
      :color="color"
      variant="tonal"
      rounded="pill"
      :border="false"
      width="52"
      height="28"
      class="d-flex align-center pa-1"
      :class="replacing ? 'justify-end' : 'justify-start'"
      role="switch"
      :aria-checked="replacing"
      :aria-label="labels.thesis.review.modes.replace"
      @click="toggle"
    >
      <v-sheet color="surface-bright" rounded="lg" width="20" height="20" elevation="2" class="d-flex align-center justify-center">
        <v-fade-transition mode="out-in">
          <v-icon :key="mode" :icon="replacing ? mdiFindReplace : mdiCommentEditOutline" :color="color" size="14" />
        </v-fade-transition>
      </v-sheet>
    </v-card>
    <span
      class="text-body-2 font-weight-bold cursor-pointer"
      :class="replacing ? 'text-error' : 'text-disabled'"
      @click="mode = 'replace'"
    >{{ labels.thesis.review.modes.replace }}</span>
  </div>
</template>
