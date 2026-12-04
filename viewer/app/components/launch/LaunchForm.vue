<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiFileDocumentEditOutline, mdiFlask, mdiPlay, mdiPlaylistPlus, mdiSelectAll, mdiStop } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import type { LaunchRequest } from '#shared/types/live'
import { LAUNCH_TASKS } from '#shared/utils/launch'
import { labels } from '~/utils/labels'

const props = defineProps<{ running: boolean, thesisReady: boolean }>()
const request = defineModel<LaunchRequest>({ required: true })
const thesis = defineModel<OwnThesis>('thesis', { required: true })
// Either suite tasks or an own thesis (saved as an experiment).
const own = defineModel<boolean>('own', { required: true })
const emit = defineEmits<{ start: [], stop: [], enqueue: [], rename: [name: string], examples: [] }>()

const tasks = Object.entries(labels.launch.tasks).map(([value, title]) => ({ value, title }))
const providers = Object.entries(labels.launch.providers).map(([value, title]) => ({ value, title }))
const templates = [{ value: null, title: labels.launch.autoTemplate }, { value: 'thesis_plodz', title: 'thesis_plodz' }, { value: 'paper_ieee', title: 'paper_ieee' }]
const allSelected = computed(() => request.value.tasks.length === LAUNCH_TASKS.length)
const canStart = computed(() => own.value ? props.thesisReady : request.value.tasks.length > 0)
</script>

<template>
  <div class="d-flex flex-column ga-3">
    <v-btn-toggle v-model="own" mandatory color="primary" variant="tonal" divided>
      <v-btn :value="false" :prepend-icon="mdiFlask" :text="labels.experiment.modeBenchmark" />
      <v-btn :value="true" :prepend-icon="mdiFileDocumentEditOutline" :text="labels.experiment.modeOwn" />
    </v-btn-toggle>
    <LaunchOwnThesisFields v-if="own" v-model="thesis" @rename="emit('rename', $event)" @examples="emit('examples')" />
    <template v-else>
      <div class="d-flex align-center ga-2">
        <span class="text-overline text-primary me-auto">{{ labels.launch.task }}</span>
        <v-btn :prepend-icon="mdiSelectAll" :variant="allSelected ? 'flat' : 'tonal'" color="primary" size="small" @click="request.tasks = [...LAUNCH_TASKS]">
          {{ labels.launch.allTasks }}
        </v-btn>
      </div>
      <v-chip-group v-model="request.tasks" multiple filter column color="primary">
        <v-chip v-for="task in tasks" :key="task.value" :value="task.value" :text="task.title" />
      </v-chip-group>
    </template>
    <div class="d-flex ga-3">
      <v-select v-model="request.provider" :items="providers" :label="labels.launch.provider" hide-details />
      <v-select v-if="!own" v-model="request.template" :items="templates" :label="labels.launch.template" hide-details />
    </div>
    <v-checkbox v-model="request.askHuman" color="primary" :true-icon="mdiAccountQuestionOutline" :label="labels.experiment.askHuman" :hint="labels.experiment.askHumanHint" persistent-hint />
    <!-- The fields stay editable while a run goes on: the next one is put together for the queue meanwhile. -->
    <div class="d-flex ga-2">
      <v-btn v-if="!running" :prepend-icon="mdiPlay" color="primary" variant="flat" size="large" class="flex-grow-1" :disabled="!canStart" @click="emit('start')">{{ labels.launch.start }}</v-btn>
      <v-btn v-else :prepend-icon="mdiStop" color="error" variant="flat" size="large" class="flex-grow-1" @click="emit('stop')">{{ labels.launch.stop }}</v-btn>
      <v-btn :prepend-icon="mdiPlaylistPlus" color="primary" variant="tonal" size="large" class="flex-grow-1" :disabled="!canStart" @click="emit('enqueue')">{{ labels.launch.enqueue }}</v-btn>
    </div>
  </div>
</template>
