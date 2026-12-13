<script setup lang="ts">
import { mdiDownload, mdiMessageDraw, mdiPauseCircleOutline } from '@mdi/js'
import type { ReviewMode } from '#shared/types/live'
import type { RunRef } from '#shared/types/run'
import { IMPORT_EXTENSIONS } from '#shared/utils/authorImport'
import { changes, general, onText } from '#shared/utils/thesisComments'
import { latexApi } from '~/utils/runUrls'
import { labels } from '~/utils/labels'

// Above the thesis: the author's review of it — reviewer mode and in it a two-sided switch: comment (orange) or change (red, a selection is replaced),
// the LaTeX to download and the corrected one to drop back (read into changes of the text), and „Nanieś poprawki”; comments are written in the text and in the box at the bottom, listed beside the thesis (a resume of the ended run, or the pause card of a live one).
const props = defineProps<{ at: RunRef, commentsKey: string, latex: boolean }>()
const reviewing = defineModel<boolean>('reviewing', { required: true })
const mode = defineModel<ReviewMode>('mode', { required: true })
const going = useRunGoing()
// While a live run goes: „Wstrzymaj i nanieś poprawki” pauses it and sends the review once it pauses.
const pause = useReviewPause()
const { comments, file, error, uploading, problem, upload, removeFile } = useThesisReview(() => props.commentsKey, () => props.at)
const dropError = computed(() => (problem.value ? labels.experiment.pause.problems[problem.value] : error.value))
</script>

<template>
  <v-card>
    <v-card-item :prepend-icon="mdiMessageDraw" :title="labels.thesis.review.title" :subtitle="labels.thesis.review.summary(onText(comments).length, changes(comments).length, general(comments).length, !!file)">
      <template #append>
        <div class="d-flex flex-wrap align-center ga-3">
          <v-btn v-if="latex" :href="latexApi(at)" download :prepend-icon="mdiDownload" variant="tonal" size="small" :text="labels.thesis.review.download" />
          <v-switch v-model="reviewing" color="warning" :label="labels.thesis.review.reviewer" hide-details inset density="compact" />
        </div>
      </template>
    </v-card-item>
    <v-expand-transition>
      <div v-if="reviewing">
        <v-alert :type="mode === 'replace' ? 'error' : 'warning'" variant="tonal" density="compact" rounded="0" :text="labels.thesis.review.reviewerHint[mode]" />
        <v-card-text>
          <CommonFileDrop
            v-if="latex"
            :accept="IMPORT_EXTENSIONS"
            :title="labels.thesis.review.drop"
            :hint="labels.thesis.review.dropHint(IMPORT_EXTENSIONS.join(', '))"
            :file="file"
            :busy="uploading"
            :error="dropError"
            @pick="upload"
            @remove="removeFile"
          />
          <v-alert v-if="going" type="info" variant="tonal" density="compact" :class="latex ? 'mt-4' : ''" :text="pause ? labels.thesis.review.goingPause : labels.thesis.review.going" />
          <v-alert v-if="pause?.error" type="error" variant="tonal" density="compact" class="mt-4" :text="pause.error" />
        </v-card-text>
      </div>
    </v-expand-transition>
    <v-card-actions v-if="reviewing" class="px-4 pb-4">
      <ThesisModeSwitch v-model="mode" />
      <v-spacer />
      <LaunchResumeButton v-if="!going" :at="at" :latex="latex" :comments-key="commentsKey" apply />
      <div v-else-if="pause" class="d-flex align-center ga-2">
        <v-chip v-if="pause.pending" color="warning" variant="tonal" :text="labels.thesis.review.pausePending" />
        <v-btn
          color="primary"
          variant="flat"
          :prepend-icon="mdiPauseCircleOutline"
          :disabled="pause.pending || (!comments.length && !file)"
          :text="labels.thesis.review.pauseApply"
          @click="pause.request()"
        />
      </div>
    </v-card-actions>
  </v-card>
</template>
