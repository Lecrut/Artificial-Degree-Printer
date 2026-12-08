<script setup lang="ts">
import { mdiFileCodeOutline } from '@mdi/js'
import { vertexStateColor } from '#shared/utils/states'
import type { ProjectFileView } from '~/composables/useProjectFiles'
import { labels } from '~/utils/labels'

const props = defineProps<{ file: ProjectFileView | null, live: boolean }>()
// Numbered lines: a finding names `line 32`, and the reader looks for it here.
const numbered = computed(() => {
  const lines = (props.file?.text ?? '').split('\n')
  const width = String(lines.length).length
  return lines.map((line, i) => `${String(i + 1).padStart(width)}  ${line}`).join('\n')
})
</script>

<template>
  <v-card>
    <v-card-item :prepend-icon="mdiFileCodeOutline" :title="file?.path ?? ''" :subtitle="live ? labels.files.live : undefined">
      <template v-if="file" #append>
        <div class="d-flex align-center ga-2">
          <v-chip v-if="file.skeleton" size="small" variant="tonal" color="secondary" :text="labels.files.skeleton" />
          <v-chip size="small" variant="tonal" :color="vertexStateColor(file.state)" :text="labels.files.states[file.state] ?? file.state" />
          <CommonCopyButton v-if="file.text" :text="file.text" />
        </div>
      </template>
    </v-card-item>
    <v-divider />
    <v-card-text>
      <v-fade-transition mode="out-in">
        <pre v-if="file?.text" :key="file.path" class="text-pre-wrap text-break text-body-2 ma-0 overflow-x-auto">{{ numbered }}</pre>
        <div v-else class="text-medium-emphasis">{{ labels.files.noFile }}</div>
      </v-fade-transition>
    </v-card-text>
  </v-card>
</template>
