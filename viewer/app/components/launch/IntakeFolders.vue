<script setup lang="ts">
import { mdiAlertOutline, mdiFolderOutline } from '@mdi/js'
import type { IntakeFolder } from '#shared/types/experiment'
import { folderRows, leftOut, neededBy } from '#shared/utils/intakeFolders'
import { labels } from '~/utils/labels'

// What goes into the thesis: the folders of the author's project, the suspicious ones left out to begin with (they can be
// taken back). `excluded` is the author's choice, saved with the thesis.
const props = defineProps<{ folders: IntakeFolder[] }>()
const excluded = defineModel<string[]>({ required: true })
const open = defineModel<boolean>('open', { required: true })
const text = labels.experiment.intake.folders
const mb = (bytes: number) => (bytes / 1e6).toFixed(bytes < 1e5 ? 2 : 1)
const taken = computed(() => leftOut(props.folders, excluded.value))
const summary = computed(() => (taken.value.files ? text.summary(taken.value.files, mb(taken.value.bytes)) : text.nothing))

function include(folder: IntakeFolder, on: boolean | null): void {
  excluded.value = on ? excluded.value.filter(e => e !== folder.path) : [...new Set([...excluded.value, folder.path])]
}
const isIncluded = (folder: IntakeFolder) => !excluded.value.includes(folder.path)
const rows = computed(() => folderRows(props.folders, excluded.value))
</script>

<template>
  <div class="d-flex align-center ga-3 flex-wrap">
    <v-btn :prepend-icon="mdiFolderOutline" variant="tonal" color="primary" :text="text.button(taken.folders)" @click="open = true" />
    <span class="text-caption text-medium-emphasis">{{ summary }}</span>
  </div>
  <v-dialog v-model="open" max-width="820" scrollable>
    <v-card :title="text.title">
      <div class="px-6 pb-2 text-body-2 text-medium-emphasis">{{ text.hint }}</div>
      <v-card-text class="px-2">
        <v-list lines="three" density="compact">
          <v-list-item
            v-for="row in rows"
            :key="row.folder.path"
            :class="`ms-${Math.min(row.depth, 4) * 4}`"
            :title="row.name"
            :disabled="row.locked"
            @click="include(row.folder, !isIncluded(row.folder))"
          >
            <template #prepend>
              <v-checkbox-btn :model-value="isIncluded(row.folder) && !row.locked" :disabled="row.locked" color="primary" @click.stop @update:model-value="include(row.folder, $event)" />
            </template>
            <template #subtitle>
              <span v-if="row.locked">{{ text.lockedBy }}</span>
              <template v-else>
                <span>{{ text.size(row.folder.files, mb(row.folder.bytes)) }}</span>
                <v-chip v-for="reason in row.folder.reasons" :key="reason" size="x-small" variant="tonal" color="warning" class="ml-1" :text="text.reasons[reason] ?? reason" />
                <div v-if="neededBy(row.folder, excluded).length" class="text-warning d-flex align-center ga-1">
                  <v-icon :icon="mdiAlertOutline" size="small" />{{ text.needed(neededBy(row.folder, excluded)) }}
                </div>
              </template>
            </template>
          </v-list-item>
        </v-list>
      </v-card-text>
      <v-card-actions>
        <span class="text-caption text-medium-emphasis px-3">{{ summary }}</span>
        <v-spacer />
        <v-btn color="primary" variant="flat" :text="text.confirm" @click="open = false" />
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
