<script setup lang="ts">
import type { RunFiles, RunRef } from '#shared/types/run'
import type { ReviewMode, ThesisComment } from '#shared/types/live'
import { changes, general, onText } from '#shared/utils/thesisComments'
import { labels } from '~/utils/labels'

// `stamp`: changes when the run moves on (live), and the thesis, results and figures are read again.
// `commentsKey`: the run's review draft (`commentsKey`); without it (or in the static snapshot) there is no review.
// `active`: its tab is open — the general-comment box is a window footer and must go with the tab.
const props = defineProps<{ at: RunRef, files: RunFiles, stamp?: unknown, commentsKey?: string | null, active: boolean }>()
const { compiled, html, results, figures, pdf, pending, error, refresh, hasCompiled } = useThesis(() => props.at, () => props.files, () => props.stamp)
const hasServer = useHasServer()
const key = computed(() => (!hasServer ? null : props.commentsKey ?? null))
const { comments, add, update, remove } = useThesisReview(key)
const textComments = computed(() => onText(comments.value))
const textChanges = computed(() => changes(comments.value))
const generalComments = computed(() => general(comments.value))
const showComments = computed(() => !!key.value && reviewing.value)
const NONE: ThesisComment[] = []
const marked = computed(() => (showComments.value ? [...textComments.value, ...textChanges.value] : NONE))
const reviewing = ref(false)
const mode = ref<ReviewMode>('comment')
const placed = ref<string[]>([])
const noSection = ref(false)
const documentView = ref<{ focus: (id: string) => void } | null>(null)
</script>

<template>
  <CommonLoadError v-if="error" @retry="refresh()" />
  <div v-else class="d-flex flex-column ga-4">
    <ThesisReviewBar v-if="key" v-model:reviewing="reviewing" v-model:mode="mode" :at="at" :comments-key="key" :latex="files.latex" />
    <v-row>
      <v-col cols="12" lg="8">
        <ThesisDocument
          ref="documentView"
          v-model="compiled"
          v-model:mode="mode"
          :html="html"
          :loading="pending"
          :has-compiled="hasCompiled"
          :comments="marked"
          :reviewing="reviewing"
          @add="add"
          @update="update"
          @remove="remove"
          @placed="ids => placed = ids"
          @no-section="noSection = true"
        />
      </v-col>
      <v-col cols="12" lg="4" class="d-flex flex-column ga-4">
        <ThesisComments v-if="showComments" :general="generalComments" :on-text="textComments" :changes="textChanges" :placed="placed" @focus="id => documentView?.focus(id)" @remove="remove" />
        <ThesisDownloads :at="at" :latex="files.latex" :pdf="pdf" />
        <ThesisFigureGallery :figures="figures" />
        <ThesisResultsTable :headers="results.headers" :rows="results.rows" :loading="pending" />
      </v-col>
    </v-row>
    <ThesisGeneralComment v-if="key && reviewing && active" @add="text => add({ section: '', passage: '', comment: text })" />
    <v-snackbar v-model="noSection" color="warning" :text="labels.thesis.comment.noSection" />
  </div>
</template>
