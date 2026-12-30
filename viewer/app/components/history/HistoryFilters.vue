<script setup lang="ts">
import { mdiCalendarRange, mdiFilterVariant } from '@mdi/js'
import type { RunVariant } from '#shared/utils/taskGroups'
import type { RangePreset } from '~/composables/useHistoryDashboard'
import { groupLabel, variantLabel } from '~/utils/groupLabel'
import { labels } from '~/utils/labels'

const props = defineProps<{ allTasks: string[], allVariants: RunVariant[], allStatuses: string[] }>()
const preset = defineModel<RangePreset>('preset', { required: true })
const custom = defineModel<Date[]>('custom', { required: true })
const tasks = defineModel<string[]>('tasks', { required: true })
const variants = defineModel<RunVariant[]>('variants', { required: true })
const statuses = defineModel<string[]>('statuses', { required: true })
const presets = Object.entries(labels.history.ranges) as [RangePreset, string][]
const rows = computed(() => [
  { label: labels.history.tasksFilter, model: tasks, items: props.allTasks.map(value => ({ value, title: groupLabel(value) })) },
  { label: labels.history.variantsFilter, model: variants, items: props.allVariants.map(value => ({ value, title: variantLabel(value) })) },
  { label: labels.history.statusFilter, model: statuses, items: props.allStatuses.map(value => ({ value, title: value })) },
])
</script>

<template>
  <v-card class="pa-4">
    <div class="d-flex flex-wrap align-center ga-4">
      <v-icon :icon="mdiFilterVariant" color="primary" />
      <v-chip-group v-model="preset" mandatory selected-class="bg-primary">
        <v-chip v-for="[value, title] in presets" :key="value" :value="value" variant="outlined">{{ title }}</v-chip>
      </v-chip-group>
      <v-expand-x-transition>
        <v-date-input
          v-if="preset === 'custom'"
          v-model="custom"
          multiple="range"
          :label="labels.history.dates"
          :prepend-icon="''"
          :prepend-inner-icon="mdiCalendarRange"
          hide-details
          max-width="320"
        />
      </v-expand-x-transition>
    </div>
    <v-divider class="my-3" />
    <div class="d-flex flex-column ga-1">
      <div v-for="row in rows" :key="row.label" class="d-flex align-center ga-3">
        <span class="text-caption text-medium-emphasis">{{ row.label }}</span>
        <v-chip-group v-model="row.model.value" multiple column selected-class="text-primary">
          <v-chip v-for="item in row.items" :key="item.value" :value="item.value" filter>{{ item.title }}</v-chip>
        </v-chip-group>
      </div>
    </div>
  </v-card>
</template>
