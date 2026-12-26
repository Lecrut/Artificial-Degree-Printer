<script setup lang="ts">
import { mdiCheckAll, mdiDownload, mdiRestart } from '@mdi/js'
import type { LaunchProvider } from '#shared/types/live'
import type { RunRef } from '#shared/types/run'
import { IMPORT_EXTENSIONS } from '#shared/utils/authorImport'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { taskKey } from '#shared/utils/launch'
import { changes, onText, pinned, reviewNotes } from '#shared/utils/thesisComments'
import type { Snapshot } from '#shared/utils/snapshots'
import { latexApi } from '~/utils/runUrls'
import { labels } from '~/utils/labels'

// Continue a run from a saved state: the harness skips what is verified and builds only the rest. Without a
// snapshot it is the end state of the run; with one, the moment after that task (the run's `logs/snapshots/`).
// From the end state the author may give back the thesis edited in LaTeX and notes: the run takes them in as it
// resumes (`main.py --author-feedback`) — a method to change, an experiment to add, sections to rewrite.
// `latex`: the thesis has text — only then its LaTeX to download and give back edited (notes go always).
// `commentsKey`: the run's review of the thesis tab (comments, the corrected LaTeX), sent with the feedback from the end state.
// `apply`: the review bar's „Nanieś poprawki” — always shown, off until there is a review; a dialog without the file
// and notes (they are in the bar).
const props = defineProps<{ at: RunRef, snapshot?: Snapshot | null, compact?: boolean, here?: boolean, latex?: boolean, commentsKey?: string | null, apply?: boolean }>()
const hasServer = useHasServer()
const going = useRunGoing()
const open = ref(false)
const { items: providers, fallback } = useProviders()
const provider = ref<LaunchProvider>(fallback)
const parallel = ref<number | undefined>(1)
const busy = ref(false)
const error = ref<string | null>(null)
const notes = ref('')
const { comments, file, uploading, problem, error: uploadError, upload, removeFile: remove, clear } = useThesisReview(() => props.commentsKey ?? null, () => props.at)
// A point of the run („stąd”) needs the snapshot saved there; runs from before snapshots have none.
const unavailable = computed(() => !!props.here && !props.snapshot)
const key = computed(() => taskKey(props.at.task))
const experiment = computed(() => (EXPERIMENT_NAME.test(props.at.task) ? props.at.task : null))
const endState = computed(() => !props.snapshot && !props.here)
const where = computed(() => (props.snapshot ? labels.launch.snapshotInfo(props.snapshot) : labels.launch.endState))
const withFeedback = computed(() => endState.value && (Boolean(file.value) || Boolean(notes.value.trim()) || comments.value.length > 0))
const dropError = computed(() => (problem.value ? labels.experiment.pause.problems[problem.value] : uploadError.value))

async function resume() {
  busy.value = true
  error.value = null
  try {
    const from = { source: props.at.source, ref: props.at.ref, snapshot: props.snapshot?.file }
    const target = experiment.value ? { tasks: [], experiment: experiment.value } : { tasks: [key.value] }
    const feedback = withFeedback.value ? { id: file.value?.id ?? null, notes: reviewNotes(comments.value, notes.value), comments: pinned(comments.value) } : null
    await $fetch('/api/launch', { method: 'POST', body: { ...target, provider: provider.value, template: null, parallel: parallel.value, resume: from, feedback } })
    if (feedback) await clear()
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
  <span v-if="(key || experiment) && hasServer && !going" @click.stop>
    <v-btn
      v-if="apply"
      :prepend-icon="mdiCheckAll"
      color="primary"
      variant="flat"
      :disabled="!comments.length && !file"
      :text="labels.thesis.review.apply"
      @click="open = true"
    />
    <v-btn
      v-else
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
      <v-card :title="apply ? labels.thesis.review.apply : labels.launch.resumeTitle" :subtitle="`${at.task} · ${where}`">
        <v-card-text class="d-flex flex-column ga-4">
          <span class="text-body-2">{{ apply ? labels.thesis.review.applyHint : labels.launch.resumeHint }}</span>
          <v-select v-model="provider" :items="providers" :label="labels.launch.provider" hide-details />
          <LaunchParallelSlider v-model="parallel" />
          <v-alert v-if="apply" type="info" variant="tonal" density="compact" :text="labels.thesis.review.summary(onText(comments).length, changes(comments).length, comments.length - pinned(comments).length, !!file)" />
          <template v-else-if="endState">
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
            <v-alert v-if="comments.length" type="info" variant="tonal" density="compact" :text="labels.thesis.comment.sent(comments.length)" />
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
            :prepend-icon="apply ? mdiCheckAll : mdiRestart"
            :text="apply ? labels.thesis.review.apply : withFeedback ? labels.launch.feedback.resume : labels.launch.resume"
            @click="resume"
          />
        </v-card-actions>
      </v-card>
    </v-dialog>
  </span>
</template>
