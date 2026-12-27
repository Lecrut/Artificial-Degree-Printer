<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiFileDocumentEditOutline, mdiFlask, mdiSelectAll } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import type { LaunchRequest } from '#shared/types/live'
import { LAUNCH_TASKS } from '#shared/utils/launch'
import { labels } from '~/utils/labels'

const request = defineModel<LaunchRequest>({ required: true })
const thesis = defineModel<OwnThesis>('thesis', { required: true })
// Either suite tasks or an own thesis (saved as an experiment).
const own = defineModel<boolean>('own', { required: true })
const emit = defineEmits<{ examples: [] }>()

const s = labels.launch.sections
const modes = [
  { value: false, label: labels.experiment.modeBenchmark, icon: mdiFlask, color: 'primary' },
  { value: true, label: labels.experiment.modeOwn, icon: mdiFileDocumentEditOutline, color: 'secondary' },
] as const
const tasks = Object.entries(labels.launch.tasks).map(([value, title]) => ({ value, title }))
const { items: providers } = useProviders()
const templates = [{ value: null, title: labels.launch.autoTemplate }, { value: 'thesis_plodz', title: 'thesis_plodz' }, { value: 'paper_ieee', title: 'paper_ieee' }]
const allSelected = computed(() => request.value.tasks.length === LAUNCH_TASKS.length)
</script>

<template>
  <CommonFormSection :title="s.what">
    <CommonSideSwitch v-model="own" :sides="modes" />
    <template v-if="!own">
      <div class="d-flex align-center ga-2">
        <span class="text-body-2 text-medium-emphasis me-auto">{{ labels.launch.task }}</span>
        <v-btn :prepend-icon="mdiSelectAll" :variant="allSelected ? 'flat' : 'tonal'" color="primary" size="small" @click="request.tasks = [...LAUNCH_TASKS]">
          {{ labels.launch.allTasks }}
        </v-btn>
      </div>
      <v-chip-group v-model="request.tasks" multiple filter column color="primary">
        <v-chip v-for="task in tasks" :key="task.value" :value="task.value" :text="task.title" />
      </v-chip-group>
    </template>
  </CommonFormSection>
  <LaunchOwnThesisFields v-if="own" v-model="thesis" @examples="emit('examples')" />
  <CommonFormSection :title="s.settings">
    <v-select v-model="request.provider" :items="providers" :label="labels.launch.provider" hide-details />
    <v-select v-if="!own" v-model="request.template" :items="templates" :label="labels.launch.template" hide-details />
    <LaunchParallelSlider v-model="request.parallel" />
    <LaunchAblationFields v-if="!own" v-model="request" />
    <v-checkbox
      v-if="own || !request.ablations?.length" v-model="request.askHuman" color="primary" :true-icon="mdiAccountQuestionOutline" :label="labels.experiment.askHuman"
      :hint="labels.experiment.askHumanHint" persistent-hint
    />
  </CommonFormSection>
</template>
