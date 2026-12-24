<script setup lang="ts">
import { mdiAlertOutline, mdiFolderOutline } from '@mdi/js'
import type { IntakeFolder, IntakeMark, IntakeRole } from '#shared/types/experiment'
import { INTAKE_ROLES, folderRows, leftOut, neededBy, roleOf, withRole } from '#shared/utils/intakeFolders'
import { labels } from '~/utils/labels'

// What the folders of the author's project are: its code, results, earlier runs, or nothing for the thesis. The audit's
// suggestion comes first; `excluded` and `marks` are the author's choice, saved with the thesis.
const props = defineProps<{ folders: IntakeFolder[] }>()
const excluded = defineModel<string[]>('exclude', { required: true })
const marks = defineModel<Record<string, IntakeMark>>('marks', { required: true })
const open = defineModel<boolean>('open', { required: true })
const text = labels.experiment.intake.folders
const mb = (bytes: number) => (bytes / 1e6).toFixed(bytes < 1e5 ? 2 : 1)
const taken = computed(() => leftOut(props.folders, excluded.value))
const summary = computed(() => (taken.value.files ? text.summary(taken.value.files, mb(taken.value.bytes)) : text.nothing))

const roles = INTAKE_ROLES.map(value => ({ value, title: text.roles[value], props: { subtitle: text.roleHints[value] } }))
const role = (folder: IntakeFolder) => roleOf(folder.path, { exclude: excluded.value, marks: marks.value })
function choose(folder: IntakeFolder, chosen: IntakeRole): void {
  const next = withRole({ exclude: excluded.value, marks: marks.value }, folder.path, chosen)
  excluded.value = next.exclude
  marks.value = next.marks
}
const analysis = computed(() => props.folders.some(f => role(f) === 'results'))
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
      <v-alert v-if="analysis" type="info" variant="tonal" density="compact" class="mx-6 mb-2 flex-grow-0" :text="text.analysis" />
      <v-card-text class="px-2">
        <v-list lines="three" density="compact">
          <v-list-item
            v-for="row in rows"
            :key="row.folder.path"
            :class="`ms-${Math.min(row.depth, 4) * 4}`"
            :title="row.name"
            :disabled="row.locked"
          >
            <template #append>
              <v-select
                :model-value="role(row.folder)"
                :items="roles"
                :aria-label="text.roleOf(row.folder.path)"
                :disabled="row.locked"
                density="compact"
                variant="outlined"
                width="180"
                hide-details
                @update:model-value="choose(row.folder, $event)"
              />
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
