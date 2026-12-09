<script setup lang="ts">
import { mdiClose, mdiFileUploadOutline } from '@mdi/js'
import { formatBytes } from '#shared/utils/format'
import { labels } from '~/utils/labels'

// A file dropped or picked (the author's edited LaTeX, a project): the parent uploads it and says which one is taken.
// `multiple`: many files at once (`picks`), e.g. the files of a project instead of its zip.
const props = defineProps<{
  accept: readonly string[]
  title: string
  hint: string
  file: { name: string, size: number } | null
  busy?: boolean
  error?: string | null
  multiple?: boolean
}>()
const emit = defineEmits<{ pick: [file: File], picks: [files: File[]], remove: [] }>()
const dragging = ref(false)
const picker = ref<HTMLInputElement | null>(null)

function take(files: FileList | null | undefined) {
  const picked = files?.[0]
  if (picked && !props.busy) {
    if (props.multiple) emit('picks', [...files!])
    else emit('pick', picked)
  }
  if (picker.value) picker.value.value = ''
}

function drop(event: DragEvent) {
  dragging.value = false
  take(event.dataTransfer?.files)
}
</script>

<template>
  <div class="d-flex flex-column ga-2">
    <v-sheet
      class="pa-6 d-flex flex-column align-center ga-2 text-center cursor-pointer"
      :class="dragging ? '' : 'border-dashed'"
      :color="dragging ? 'primary' : undefined"
      :variant="dragging ? 'tonal' : undefined"
      border="md"
      rounded="lg"
      role="button"
      tabindex="0"
      @click="picker?.click()"
      @keydown.enter.space.prevent="picker?.click()"
      @dragenter.prevent="dragging = true"
      @dragover.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop.prevent="drop"
    >
      <v-icon :icon="mdiFileUploadOutline" size="40" />
      <div class="text-body-1">{{ title }}</div>
      <div class="text-caption text-medium-emphasis">{{ hint }}</div>
      <input ref="picker" type="file" :accept="accept.join(',')" :multiple="multiple" hidden @change="take(($event.target as HTMLInputElement).files)">
    </v-sheet>
    <v-progress-linear v-if="busy" indeterminate color="primary" />
    <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
    <div v-if="file" class="d-flex align-center ga-2">
      <v-chip color="primary" variant="flat" :text="`${file.name} · ${formatBytes(file.size)}`" />
      <v-btn :icon="mdiClose" size="small" variant="text" :aria-label="labels.common.removeFile" @click="emit('remove')" />
    </div>
  </div>
</template>
