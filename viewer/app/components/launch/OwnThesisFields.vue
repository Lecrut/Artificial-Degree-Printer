<script setup lang="ts">
import { mdiFileHidden, mdiFolderZipOutline, mdiGithub, mdiLightbulbOnOutline, mdiPackageVariantClosed } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { labels } from '~/utils/labels'

const thesis = defineModel<OwnThesis>({ required: true })
const emit = defineEmits<{ rename: [name: string], examples: [] }>()
const s = labels.launch.sections
const documents = Object.entries(labels.experiment.documents).map(([value, title]) => ({ value, title }))
const { intake, busy, error, upload, clone, remove } = useProjectIntake()
const repository = ref('')
// Whether the thesis builds on the author's project, and where it comes from: dropped files (a zip) or a GitHub repository.
const withProject = ref(false)
const from = ref<'files' | 'github'>('files')
watch(intake, (taken) => {
  thesis.value.intake = taken?.id ?? null
})
watch(withProject, (on) => {
  if (!on) remove()
})
</script>

<template>
  <CommonFormSection :title="s.topic">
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
  </CommonFormSection>
  <CommonFormSection :title="labels.experiment.intake.title" :hint="labels.experiment.intake.hint">
    <v-btn-toggle v-model="withProject" mandatory color="primary" variant="tonal" divided class="w-100">
      <v-btn :value="false" class="flex-grow-1" :prepend-icon="mdiFileHidden" :text="labels.experiment.intake.none" />
      <v-btn :value="true" class="flex-grow-1" :prepend-icon="mdiPackageVariantClosed" :text="labels.experiment.intake.some" />
    </v-btn-toggle>
    <LaunchIntakeReport v-if="withProject && intake" :intake="intake" @remove="remove" />
    <template v-else-if="withProject">
      <v-btn-toggle v-model="from" mandatory color="secondary" variant="outlined" divided density="comfortable" class="w-100">
        <v-btn value="files" class="flex-grow-1" :prepend-icon="mdiFolderZipOutline" :text="labels.experiment.intake.fromFiles" />
        <v-btn value="github" class="flex-grow-1" :prepend-icon="mdiGithub" :text="labels.experiment.intake.fromGithub" />
      </v-btn-toggle>
      <CommonFileDrop
        v-if="from === 'files'"
        :accept="[]"
        :title="labels.experiment.intake.dropHere"
        :hint="labels.experiment.intake.dropHint"
        :file="null"
        :busy="busy"
        :error="error"
        multiple
        @picks="upload"
      />
      <div v-else class="d-flex align-center ga-2">
        <v-text-field
          v-model="repository"
          :label="labels.experiment.intake.github"
          :placeholder="labels.experiment.intake.githubHint"
          :prepend-inner-icon="mdiGithub"
          :disabled="busy"
          hide-details
          @keydown.enter.prevent="clone(repository)"
        />
        <v-btn variant="tonal" color="primary" size="large" :text="labels.experiment.intake.clone" :loading="busy" :disabled="!repository.trim()" @click="clone(repository)" />
      </div>
      <v-alert v-if="from === 'github' && error" type="error" variant="tonal" density="compact" :text="error" />
    </template>
  </CommonFormSection>
</template>
