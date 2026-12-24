<script setup lang="ts">
import { mdiFileHidden, mdiFolderZipOutline, mdiGithub, mdiLightbulbOnOutline, mdiPackageVariantClosed, mdiTranslate } from '@mdi/js'
import type { OwnThesis } from '#shared/types/experiment'
import { suggestedChoice } from '#shared/utils/intakeFolders'
import { labels } from '~/utils/labels'

const thesis = defineModel<OwnThesis>({ required: true })
const emit = defineEmits<{ examples: [] }>()
const s = labels.launch.sections
const languages = [
  { value: 'pl', label: labels.experiment.languages.pl, icon: mdiTranslate, color: 'primary' },
  { value: 'en', label: labels.experiment.languages.en, icon: mdiTranslate, color: 'secondary' },
] as const
const projects = [
  { value: false, label: labels.experiment.intake.none, icon: mdiFileHidden, color: 'primary' },
  { value: true, label: labels.experiment.intake.some, icon: mdiPackageVariantClosed, color: 'secondary' },
] as const
const sources = [
  { value: 'files', label: labels.experiment.intake.fromFiles, icon: mdiFolderZipOutline, color: 'primary' },
  { value: 'github', label: labels.experiment.intake.fromGithub, icon: mdiGithub, color: 'secondary' },
] as const
const documents = Object.entries(labels.experiment.documents).map(([value, title]) => ({ value, title }))
const { intake, busy, error, upload, clone, remove } = useProjectIntake()
const repository = ref('')
// Whether the thesis builds on the author's project, and where it comes from: dropped files (a zip) or a GitHub repository.
const withProject = ref(false)
const from = ref<'files' | 'github'>('files')
// The folders start as what they look like; the dialog opens when any is not plain code of the project, so the author corrects it.
const choosing = ref(false)
const folders = computed(() => intake.value?.report.folders ?? [])
watch(intake, (taken) => {
  thesis.value.intake = taken?.id ?? null
  Object.assign(thesis.value, suggestedChoice(taken?.report))
  thesis.value.authorThesis = null // a thesis found is continued only when the author says it is theirs
  choosing.value = thesis.value.exclude.length + Object.keys(thesis.value.marks).length > 0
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
    <div class="d-flex flex-column ga-1">
      <span class="text-caption text-medium-emphasis">{{ labels.experiment.language }}</span>
      <CommonSideSwitch v-model="thesis.language" :sides="languages" />
    </div>
  </CommonFormSection>
  <CommonFormSection :title="labels.experiment.intake.title" :hint="labels.experiment.intake.hint">
    <CommonSideSwitch v-model="withProject" :sides="projects" />
    <LaunchIntakeReport v-if="withProject && intake" v-model:thesis="thesis.authorThesis" :intake="intake" @remove="remove" />
    <LaunchIntakeFolders v-if="withProject && intake && folders.length" v-model:exclude="thesis.exclude" v-model:marks="thesis.marks" v-model:open="choosing" :folders="folders" />
    <template v-else-if="withProject">
      <CommonSideSwitch v-model="from" :sides="sources" />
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
