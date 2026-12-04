<script setup lang="ts">
import { mdiLightbulbOnOutline } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { labels } from '~/utils/labels'

const thesis = defineModel<OwnThesis>({ required: true })
const emit = defineEmits<{ rename: [name: string], examples: [] }>()
const documents = Object.entries(labels.experiment.documents).map(([value, title]) => ({ value, title }))
</script>

<template>
  <div class="d-flex flex-column ga-3">
    <v-btn :prepend-icon="mdiLightbulbOnOutline" variant="tonal" color="primary" :text="labels.experiment.examples" @click="emit('examples')" />
    <v-text-field v-model="thesis.title" :label="labels.experiment.titleField" hide-details />
    <v-textarea v-model="thesis.topic" :label="labels.experiment.topicField" rows="5" max-rows="12" auto-grow hide-details />
    <v-select v-model="thesis.document" :items="documents" :label="labels.experiment.document" hide-details />
    <v-text-field
      :model-value="thesis.name"
      :label="labels.experiment.name"
      :hint="labels.experiment.nameHint"
      :error="Boolean(thesis.name) && !EXPERIMENT_NAME.test(thesis.name)"
     
      persistent-hint
      @update:model-value="emit('rename', $event)"
    />
  </div>
</template>
