<script setup lang="ts">
import { mdiFileDocumentEditOutline, mdiFlask } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import type { LaunchRequest, LaunchTask } from '#shared/types/live'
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
const tasks = Object.entries(labels.launch.tasks).map(([value, label]) => {
  const [note, title = ''] = label.split(' · ')
  return { value: value as LaunchTask, title, note }
})
const { items: providers } = useProviders()
const templates = [{ value: null, title: labels.launch.autoTemplate }, { value: 'thesis_plodz', title: 'thesis_plodz' }, { value: 'paper_ieee', title: 'paper_ieee' }]
const askHuman = computed({ get: () => request.value.askHuman ?? false, set: (on: boolean) => (request.value.askHuman = on) })
const allSelected = computed(() => request.value.tasks.length === LAUNCH_TASKS.length)
</script>

<template>
  <CommonFormSection :title="s.what">
    <CommonSideSwitch v-model="own" :sides="modes" />
    <template v-if="!own">
      <div class="d-flex align-center ga-2">
        <span class="text-body-2 text-medium-emphasis me-auto">{{ labels.launch.task }}</span>
        <v-btn
          variant="text" color="primary" size="small" :text="allSelected ? labels.launch.noTasks : labels.launch.allTasks"
          @click="request.tasks = allSelected ? [] : [...LAUNCH_TASKS]"
        />
      </div>
      <LaunchChoiceList v-model="request.tasks" :title="labels.launch.task" :items="tasks" />
    </template>
  </CommonFormSection>
  <LaunchOwnThesisFields v-if="own" v-model="thesis" @examples="emit('examples')" />
  <CommonFormSection v-if="!own" :title="s.study">
    <LaunchAblationFields v-model="request" />
  </CommonFormSection>
  <CommonFormSection :title="s.settings">
    <v-select v-model="request.provider" :items="providers" :label="labels.launch.provider" hide-details />
    <v-select v-if="!own" v-model="request.template" :items="templates" :label="labels.launch.template" hide-details />
    <LaunchParallelSlider v-model="request.parallel" />
    <LaunchSwitchField v-if="own || !request.ablations?.length" v-model="askHuman" :title="labels.experiment.askHuman" :hint="labels.experiment.askHumanHint" />
  </CommonFormSection>
</template>
