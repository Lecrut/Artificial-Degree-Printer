<script setup lang="ts">
import { labels } from '~/utils/labels'

// The box a comment is written in: on a selected passage, on a mark being corrected, or a general comment; and the
// new text of a passage (`allowEmpty`: an empty one deletes the passage).
const props = defineProps<{ text?: string, label?: string, saveText?: string, cancellable?: boolean, allowEmpty?: boolean }>()
const emit = defineEmits<{ save: [comment: string], cancel: [] }>()
const comment = ref(props.text ?? '')
const ready = computed(() => props.allowEmpty || !!comment.value.trim())

function save() {
  if (!ready.value) return
  emit('save', comment.value.trim())
  comment.value = ''
}
</script>

<template>
  <div class="d-flex flex-column ga-2">
    <v-textarea
      v-model="comment"
      :label="label ?? labels.thesis.comment.field"
      auto-grow
      rows="4"
      variant="outlined"
      density="compact"
      hide-details
      autofocus
      @keydown.ctrl.enter="save"
      @keydown.esc="emit('cancel')"
    />
    <div class="d-flex justify-end ga-2">
      <v-btn v-if="cancellable" size="small" variant="text" :text="labels.thesis.comment.cancel" @click="emit('cancel')" />
      <v-btn size="small" color="primary" variant="flat" :disabled="!ready" :text="saveText ?? labels.thesis.comment.save" @click="save" />
    </div>
  </div>
</template>
