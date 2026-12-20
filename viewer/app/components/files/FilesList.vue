<script setup lang="ts">
import { mdiFileAlertOutline, mdiFileCodeOutline, mdiFileDocumentOutline, mdiFlask, mdiFolderMultipleOutline, mdiTestTube } from '@mdi/js'
import { FOLDER_PREFIX, fileTree } from '#shared/utils/fileTree'
import { vertexStateColor } from '#shared/utils/states'
import { isFolderItem, type ProjectFileGroup } from '#shared/utils/projectFiles'
import type { ProjectFileView } from '~/composables/useProjectFiles'
import { labels } from '~/utils/labels'

const props = defineProps<{ files: ProjectFileView[], current: string | null, tree?: boolean }>()
const emit = defineEmits<{ select: [path: string] }>()
const groups = computed(() => (['modules', 'tests', 'own'] as ProjectFileGroup[])
  .map(group => ({ group, files: props.files.filter(f => f.group === group) }))
  .filter(g => g.files.length))
const nodes = computed(() => fileTree(props.files.map(f => f.path)))
const byPath = computed(() => new Map(props.files.map(f => [f.path, f])))

function icon(file: ProjectFileView): string {
  if (isFolderItem(file.path)) return mdiFolderMultipleOutline
  if (file.text === null && !file.unread) return mdiFileAlertOutline
  if (file.entry) return mdiFlask
  if (file.role && !file.path.endsWith('.py')) return mdiFileDocumentOutline
  return file.group === 'tests' ? mdiTestTube : mdiFileCodeOutline
}

function subtitle(file: ProjectFileView): string {
  if (file.role) return [labels.files.roles[file.role] ?? file.role, isFolderItem(file.path) ? labels.files.folderItem(file.count) : '', file.summary].filter(Boolean).join(' · ')
  if (file.unread) return labels.files.ownFile
  return file.text === null ? labels.files.missing : file.skeleton ? labels.files.skeleton : labels.files.lines(file.lines)
}

function activate(ids: unknown[]): void {
  const id = String(ids[0] ?? '')
  if (id && !id.startsWith(FOLDER_PREFIX)) emit('select', id)
}
</script>

<template>
  <v-treeview
    v-if="tree"
    :items="nodes"
    item-value="id"
    item-title="title"
    density="compact"
    activatable
    open-on-click
    :activated="current ? [current] : []"
    class="bg-transparent"
    @update:activated="activate"
  >
    <template #prepend="{ item }">
      <v-icon v-if="byPath.get(item.id)" :icon="icon(byPath.get(item.id)!)" size="small" />
    </template>
    <template #append="{ item }">
      <v-chip
        v-if="byPath.get(item.id)"
        size="x-small"
        variant="tonal"
        :color="vertexStateColor(byPath.get(item.id)!.state)"
        :text="labels.files.states[byPath.get(item.id)!.state] ?? byPath.get(item.id)!.state"
      />
    </template>
  </v-treeview>
  <v-list v-else density="compact" nav class="bg-transparent">
    <template v-for="g in groups" :key="g.group">
      <v-list-subheader>{{ labels.files.groups[g.group] }} · {{ g.files.length }}</v-list-subheader>
      <v-list-item
        v-for="file in g.files"
        :key="file.path"
        :active="file.path === current"
        color="primary"
        :prepend-icon="icon(file)"
        :title="file.path"
        :subtitle="subtitle(file)"
        @click="$emit('select', file.path)"
      >
        <template #append>
          <v-chip size="x-small" variant="tonal" :color="vertexStateColor(file.state)" :text="labels.files.states[file.state] ?? file.state" />
        </template>
      </v-list-item>
    </template>
  </v-list>
</template>
