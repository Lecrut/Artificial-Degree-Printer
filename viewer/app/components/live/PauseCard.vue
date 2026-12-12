<script setup lang="ts">
import { mdiDownload, mdiPauseCircleOutline, mdiPlay, mdiSend } from '@mdi/js'
import type { HumanQuestion } from '#shared/types/experiment'
import { IMPORT_EXTENSIONS } from '#shared/utils/authorImport'
import { renderMarkdown } from '#shared/utils/markdown'
import { pinned, reviewNotes } from '#shared/utils/thesisComments'
import { labels } from '~/utils/labels'

// The run paused by „Eksportuj i wstrzymaj” (`adk/orchestration/run/pause.py`): download the thesis as LaTeX, drop it
// back edited, write notes — or go on without them. Options: [continue without notes, I send my edits].
// `commentsKey`: the run's review of the thesis tab (comments, the corrected LaTeX), given to the harness with the answer.
const props = defineProps<{ question: HumanQuestion, task: string, sending: boolean, error: string | null, commentsKey?: string | null }>()
const emit = defineEmits<{ answer: [choice: string] }>()

const notes = ref('')
const { comments, file, uploading, problem, error: uploadError, upload, removeFile: remove, clear } = useThesisReview(() => props.commentsKey ?? null, () => ({ source: 'live', ref: 'current', task: props.task }))
const details = computed(() => (props.question.details ? renderMarkdown(props.question.details) : ''))
const exportUrl = computed(() => `/api/live/export?task=${encodeURIComponent(props.task)}`)
const continueOption = computed(() => props.question.options[0] ?? '')
const sendOption = computed(() => props.question.options[1] ?? '')
const commentError = ref<string | null>(null)
const canSend = computed(() => !props.sending && !uploading.value && (Boolean(file.value) || Boolean(notes.value.trim()) || comments.value.length > 0))
const dropError = computed(() => (problem.value ? labels.experiment.pause.problems[problem.value] : uploadError.value))

async function send() {
  if (!canSend.value) return
  commentError.value = null
  const answer = reviewNotes(comments.value, notes.value) || sendOption.value
  try {
    await $fetch('/api/live/review', { method: 'POST', body: { task: props.task, comments: pinned(comments.value), fileId: file.value?.id ?? null } })
  }
  catch (e) {
    commentError.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    return
  }
  await clear()
  emit('answer', answer)
}
</script>

<template>
  <v-card color="warning" variant="tonal">
    <v-card-item :prepend-icon="mdiPauseCircleOutline" :title="labels.experiment.pause.title" :subtitle="question.question" />
    <v-card-text class="d-flex flex-column ga-4">
      <v-sheet v-if="details" class="pa-4 text-high-emphasis overflow-auto" rounded border max-height="40vh">
        <!-- eslint-disable-next-line vue/no-v-html -- markdown-it runs with html:false -->
        <div v-html="details" />
      </v-sheet>
      <template v-if="question.exported">
      <div>
        <v-btn :href="exportUrl" download color="primary" variant="flat" :prepend-icon="mdiDownload" :text="labels.experiment.pause.download" />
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
      <v-alert v-else type="info" variant="tonal" density="compact" :text="labels.experiment.pause.noExport" />
      <v-textarea
        v-model="notes"
        :label="labels.experiment.pause.notes"
        :hint="labels.experiment.pause.notesHint"
        persistent-hint
        :disabled="sending"
        auto-grow
        rows="3"
        variant="outlined"
        @keydown.ctrl.enter="send"
      />
      <v-alert v-if="comments.length" type="info" variant="tonal" density="compact" :text="labels.thesis.comment.sent(comments.length)" />
      <v-alert v-if="error || commentError" type="error" variant="tonal" density="compact" :text="error ?? commentError ?? ''" />
      <div class="d-flex flex-wrap ga-2">
        <v-btn color="primary" variant="flat" :prepend-icon="mdiSend" :disabled="!canSend" :text="labels.experiment.pause.send" @click="send" />
        <v-btn variant="outlined" :prepend-icon="mdiPlay" :disabled="sending || uploading" :text="continueOption" @click="emit('answer', continueOption)" />
      </div>
    </v-card-text>
  </v-card>
</template>
