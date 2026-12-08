<script setup lang="ts">
import { mdiFileAlertOutline, mdiFileCodeOutline, mdiFlask, mdiTestTube } from '@mdi/js'
import { vertexStateColor } from '#shared/utils/states'
import type { ProjectFileGroup } from '#shared/utils/projectFiles'
import type { ProjectFileView } from '~/composables/useProjectFiles'
import { labels } from '~/utils/labels'

const props = defineProps<{ files: ProjectFileView[], current: string | null }>()
defineEmits<{ select: [path: string] }>()
const groups = computed(() => (['modules', 'tests'] as ProjectFileGroup[])
  .map(group => ({ group, files: props.files.filter(f => f.group === group) }))
  .filter(g => g.files.length))

function icon(file: ProjectFileView): string {
  if (file.text === null) return mdiFileAlertOutline
  if (file.entry) return mdiFlask
  return file.group === 'tests' ? mdiTestTube : mdiFileCodeOutline
}
</script>

<template>
  <v-list density="compact" nav class="bg-transparent">
    <template v-for="g in groups" :key="g.group">
      <v-list-subheader>{{ labels.files.groups[g.group] }} · {{ g.files.length }}</v-list-subheader>
      <v-list-item
        v-for="file in g.files"
        :key="file.path"
        :active="file.path === current"
        color="primary"
        :prepend-icon="icon(file)"
        :title="file.path"
        :subtitle="file.text === null ? labels.files.missing : file.skeleton ? labels.files.skeleton : labels.files.lines(file.lines)"
        @click="$emit('select', file.path)"
      >
        <template #append>
          <v-chip size="x-small" variant="tonal" :color="vertexStateColor(file.state)" :text="labels.files.states[file.state] ?? file.state" />
        </template>
      </v-list-item>
    </template>
  </v-list>
</template>
