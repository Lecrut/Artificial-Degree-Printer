<script setup lang="ts">
import type { ThesisComment } from '#shared/types/live'
import { labels } from '~/utils/labels'

// A change of the text as the author made it: the passage struck through, their words after it; a change of the
// LaTeX markup alone in its LaTeX.
defineProps<{ change: ThesisComment }>()
</script>

<template>
  <div class="text-body-2" :class="{ 'font-monospace text-caption': change.source === 'markup' }">
    <del class="text-error">{{ change.passage }}</del>
    <ins v-if="change.replacement" class="text-success ms-1">{{ change.replacement }}</ins>
    <span v-else class="text-medium-emphasis ms-1">{{ labels.thesis.change.deleted }}</span>
  </div>
</template>
