<script setup lang="ts">
import { mdiDownload, mdiRestart } from '@mdi/js'
import type { LaunchProvider } from '#shared/types/live'
import type { RunRef } from '#shared/types/run'
import { IMPORT_EXTENSIONS } from '#shared/utils/authorImport'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { taskKey } from '#shared/utils/launch'
import type { Snapshot } from '#shared/utils/snapshots'
import { latexApi } from '~/utils/runUrls'
import { labels } from '~/utils/labels'

// Continue a run from a saved state: the harness skips what is verified and builds only the rest. Without a
// snapshot it is the end state of the run; with one, the moment after that task (the run's `logs/snapshots/`).
// From the end state the author may give back the thesis edited in LaTeX and notes: the run takes them in as it
// resumes (`main.py --author-feedback`) — a method to change, an experiment to add, sections to rewrite.
// `latex`: the thesis has text — only then its LaTeX to download and give back edited (notes go always).
const props = defineProps<{ at: RunRef, snapshot?: Snapshot | null, compact?: boolean, here?: boolean, latex?: boolean }>()
const deployed = useDeployed()
const going = useRunGoing()
const open = ref(false)
const provider = ref<LaunchProvider>('ollama')
const busy = ref(false)
const error = ref<string | null>(null)
const notes = ref('')
const { file, uploading, problem, error: uploadError, upload, remove } = useFeedbackFile()
// A point of the run („stąd”) needs the snapshot saved there; runs from before snapshots have none.
const unavailable = computed(() => !!props.here && !props.snapshot)
const key = computed(() => taskKey(props.at.task))
const experiment = computed(() => (EXPERIMENT_NAME.test(props.at.task) ? props.at.task : null))
const endState = computed(() => !props.snapshot && !props.here)
const providers = Object.entries(labels.launch.providers).map(([value, title]) => ({ value, title }))
const where = computed(() => (props.snapshot ? labels.launch.snapshotInfo(props.snapshot) : labels.launch.endState))
const withFeedback = computed(() => endState.value && (Boolean(file.value) || Boolean(notes.value.trim())))
const dropError = computed(() => (problem.value ? labels.experiment.pause.problems[problem.value] : uploadError.value))

async function resume() {
  busy.value = true
  error.value = null
  try {
    const from = { source: props.at.source, ref: props.at.ref, snapshot: props.snapshot?.file }
    const target = experiment.value ? { tasks: [], experiment: experiment.value } : { tasks: [key.value] }
    const feedback = withFeedback.value ? { id: file.value?.id ?? null, notes: notes.value } : null
    await $fetch('/api/launch', { method: 'POST', body: { ...target, provider: provider.value, template: null, resume: from, feedback } })
    open.value = false
    await navigateTo('/live?console=1')
  }
  catch (e) {
    error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
  }
  busy.value = false
}
</script>

<template>
  <span v-if="(key || experiment) && !deployed && !going" @click.stop>
    <v-btn
      :prepend-icon="mdiRestart"
      :color="snapshot && !snapshot.failed ? 'success' : 'secondary'"
      variant="tonal"
      :size="compact ? 'x-small' : 'small'"
      :class="compact ? '' : 'mt-1'"
      :text="here || snapshot ? labels.launch.resumeHere : labels.launch.resume"
      :disabled="unavailable"
      :title="unavailable ? labels.launch.noSnapshot : undefined"
      @click="open = true"
    />
    <v-dialog v-model="open" max-width="640">
      <v-card :title="labels.launch.resumeTitle" :subtitle="`${at.task} · ${where}`">
        <v-card-text class="d-flex flex-column ga-4">
          <span class="text-body-2">{{ labels.launch.resumeHint }}</span>
          <v-select v-model="provider" :items="providers" :label="labels.launch.provider" hide-details />
          <template v-if="endState">
            <v-divider />
            <div class="text-subtitle-2">{{ labels.launch.feedback.title }}</div>
            <span class="text-body-2 text-medium-emphasis">{{ latex ? labels.launch.feedback.hint : labels.launch.feedback.hintNoText }}</span>
            <template v-if="latex">
            <div>
              <v-btn :href="latexApi(at)" download variant="tonal" color="primary" :prepend-icon="mdiDownload" :text="labels.experiment.pause.download" />
            </div>
            <CommonFileDrop
              :accept="IMPORT_EXTENSIONS"
              :title="labels.experiment.pause.dropHere"
              :hint="labels.experiment.pause.dropHint(IMPORT_EXTENSIONS.join(', '))"
              :file="file"
              :busy="uploading"
              :error="dropError"
              @pick="upload"
              @remove="remove"
            />
            </template>
            <v-textarea v-model="notes" :label="labels.launch.feedback.notes" :hint="labels.experiment.pause.notesHint" persistent-hint auto-grow rows="3" variant="outlined" />
          </template>
          <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :text="labels.launch.cancel" @click="open = false" />
          <v-btn
            :loading="busy"
            :disabled="uploading"
            color="primary"
            variant="flat"
            :prepend-icon="mdiRestart"
            :text="withFeedback ? labels.launch.feedback.resume : labels.launch.resume"
            @click="resume"
          />
        </v-card-actions>
      </v-card>
    </v-dialog>
  </span>
</template>
