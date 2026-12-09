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
const emit = defineEmits<{ rename: [name: string], examples: [] }>()

const s = labels.launch.sections
const tasks = Object.entries(labels.launch.tasks).map(([value, title]) => ({ value, title }))
const providers = Object.entries(labels.launch.providers).map(([value, title]) => ({ value, title }))
const templates = [{ value: null, title: labels.launch.autoTemplate }, { value: 'thesis_plodz', title: 'thesis_plodz' }, { value: 'paper_ieee', title: 'paper_ieee' }]
const allSelected = computed(() => request.value.tasks.length === LAUNCH_TASKS.length)
</script>

<template>
  <CommonFormSection :title="s.what">
    <v-btn-toggle v-model="own" mandatory color="primary" variant="tonal" divided class="w-100">
      <v-btn :value="false" class="flex-grow-1" :prepend-icon="mdiFlask" :text="labels.experiment.modeBenchmark" />
      <v-btn :value="true" class="flex-grow-1" :prepend-icon="mdiFileDocumentEditOutline" :text="labels.experiment.modeOwn" />
    </v-btn-toggle>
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
  <LaunchOwnThesisFields v-if="own" v-model="thesis" @rename="emit('rename', $event)" @examples="emit('examples')" />
  <CommonFormSection :title="s.settings">
    <v-select v-model="request.provider" :items="providers" :label="labels.launch.provider" hide-details />
    <v-select v-if="!own" v-model="request.template" :items="templates" :label="labels.launch.template" hide-details />
    <v-checkbox
      v-model="request.askHuman" color="primary" :true-icon="mdiAccountQuestionOutline" :label="labels.experiment.askHuman"
      :hint="labels.experiment.askHumanHint" persistent-hint
    />
  </CommonFormSection>
</template>
