<script setup lang="ts">
import { mdiArrowUp } from '@mdi/js'
import { labels } from '~/utils/labels'

// In reviewer mode: the box for a general comment at the bottom of the window, like a chat's input — an app footer,
// so the layout keeps the thesis above it and the rail or phone bar beside it. Enter adds, Shift+Enter breaks the
// line. Listed in the card beside the thesis.
const emit = defineEmits<{ add: [text: string] }>()
const text = ref('')

function add() {
  if (!text.value.trim()) return
  emit('add', text.value.trim())
  text.value = ''
}
</script>

<template>
  <v-footer app color="transparent" class="pt-0 pb-4 px-4">
    <v-sheet max-width="880" width="100%" class="mx-auto py-2 ps-5 pe-2" border="md primary opacity-75" rounded="xl" elevation="8">
      <v-textarea
        v-model="text"
        :placeholder="labels.thesis.review.generalPlaceholder"
        auto-grow
        rows="1"
        max-rows="6"
        variant="plain"
        density="compact"
        hide-details
        @keydown.enter.exact.prevent="add"
      >
        <template #append-inner>
          <v-btn :icon="mdiArrowUp" size="small" color="primary" variant="flat" :disabled="!text.trim()" :title="labels.thesis.review.addGeneral" class="align-self-end" @click="add" />
        </template>
      </v-textarea>
    </v-sheet>
  </v-footer>
</template>
