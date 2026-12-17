<script setup lang="ts">
import { mdiCodeBraces, mdiCommentEditOutline, mdiDeleteOutline, mdiFindReplace, mdiNumeric, mdiPencilOutline } from '@mdi/js'
import type { ReviewMode, ThesisComment } from '#shared/types/live'
import { isChange } from '#shared/utils/thesisComments'
import { clearMarks, COMMENT_ATTR, markPassages } from '~/utils/highlight'
import { labels } from '~/utils/labels'
import { type SelectedPassage, selectedPassage } from '~/utils/selectedPassage'

// The thesis with the review on it, like a shared document: commented passages are marked, changed ones struck
// through with the author's words after them; a click shows the comment or the change. In reviewer mode a selection
// opens a box right at it: a comment, or (replace mode) the passage's new text; the box has the mode switch too.
const props = defineProps<{ html: string, loading: boolean, hasCompiled: boolean, comments?: ThesisComment[], reviewing?: boolean }>()
const emit = defineEmits<{
  add: [comment: Omit<ThesisComment, 'id'>]
  update: [id: string, patch: Partial<Pick<ThesisComment, 'comment' | 'replacement'>>]
  remove: [id: string]
  placed: [ids: string[]]
  noSection: []
}>()
const compiled = defineModel<boolean>({ required: true })
const mode = defineModel<ReviewMode>('mode', { default: 'comment' })
const root = ref<HTMLElement | null>(null)

const selection = ref<SelectedPassage | null>(null)
const replacing = computed(() => mode.value === 'replace')
const opened = ref<{ id: string, el: Element, editing: boolean } | null>(null)
const openedComment = computed(() => props.comments?.find(c => c.id === opened.value?.id) ?? null)
const selecting = computed({ get: () => !!selection.value, set: (v: boolean) => { if (!v) selection.value = null } })
const showing = computed({ get: () => !!opened.value && !!openedComment.value, set: (v: boolean) => { if (!v) opened.value = null } })

let placedBefore = ''
function apply() {
  if (!root.value) return
  clearMarks(root.value)
  const placed = markPassages(root.value, (props.comments ?? []).filter(c => c.source !== 'markup'))
  if (placed.join() !== placedBefore) emit('placed', placed)
  placedBefore = placed.join()
}
watch([() => props.html, () => props.comments], () => nextTick(apply), { flush: 'post' })

function onMouseUp() {
  if (!props.reviewing || !root.value || !window.getSelection()?.toString().trim()) return
  const picked = selectedPassage(root.value)
  if (picked) selection.value = picked
  else emit('noSection')
}
function onClick(event: MouseEvent) {
  const mark = (event.target as Element | null)?.closest(`[${COMMENT_ATTR}]`)
  if (mark && !window.getSelection()?.toString().trim()) opened.value = { id: mark.getAttribute(COMMENT_ATTR)!, el: mark, editing: false }
}
function addFromSelection(text: string) {
  const s = selection.value
  const at = s && { section: s.section, passage: s.passage, occurrence: s.occurrence }
  if (at) emit('add', replacing.value ? { ...at, comment: '', replacement: text } : { ...at, comment: text })
  selection.value = null
  window.getSelection()?.removeAllRanges()
}
function saveOpened(text: string) {
  const c = openedComment.value
  if (c) emit('update', c.id, isChange(c) ? { replacement: text } : { comment: text })
  showing.value = false
}

/** Scrolls to the item's mark and shows it (a click in the list beside the thesis). */
function focus(id: string) {
  const mark = root.value?.querySelector(`[${COMMENT_ATTR}="${CSS.escape(id)}"]`)
  if (!mark) return
  mark.scrollIntoView({ behavior: 'smooth', block: 'center' })
  opened.value = { id, el: mark, editing: false }
}
defineExpose({ focus })
</script>

<template>
  <v-card>
    <v-card-item :title="labels.thesis.title">
      <template #append>
        <v-btn-toggle v-model="compiled" mandatory color="primary" variant="outlined" density="compact" divided>
          <v-btn :value="false" :prepend-icon="mdiCodeBraces" :text="labels.thesis.pointers" />
          <v-btn :value="true" :prepend-icon="mdiNumeric" :text="labels.thesis.values" :disabled="!hasCompiled" />
        </v-btn-toggle>
      </template>
    </v-card-item>
    <v-divider />
    <v-progress-linear v-if="loading" indeterminate color="primary" />
    <v-card-text class="px-8 py-6">
      <v-fade-transition mode="out-in" @after-enter="apply">
        <!-- eslint-disable-next-line vue/no-v-html -- markdown-it runs with html:false, the source cannot inject markup -->
        <div v-if="html" ref="root" :key="String(compiled)" @mouseup="onMouseUp" @click="onClick" v-html="html" />
        <v-skeleton-loader v-else-if="loading" type="heading, paragraph, paragraph, paragraph" color="transparent" />
        <div v-else class="text-medium-emphasis">{{ labels.thesis.empty }}</div>
      </v-fade-transition>
    </v-card-text>

    <!-- A new comment or a new text, right at the selected passage. -->
    <v-menu v-model="selecting" :target="selection?.at" location="bottom" :close-on-content-click="false" width="480" max-width="92vw">
      <v-card v-if="selection" :prepend-icon="replacing ? mdiFindReplace : mdiCommentEditOutline" :subtitle="labels.thesis.comment.section(selection.section)">
        <template #append>
          <ThesisModeSwitch v-model="mode" />
        </template>
        <v-card-text class="d-flex flex-column ga-3">
          <div class="text-caption text-medium-emphasis font-italic text-truncate" :class="{ 'text-decoration-line-through': replacing }" :title="selection.passage">„{{ selection.passage }}”</div>
          <ThesisCommentEditor
            v-if="replacing"
            :text="selection.passage"
            :label="labels.thesis.change.field"
            :save-text="labels.thesis.change.save"
            allow-empty
            cancellable
            @save="addFromSelection"
            @cancel="selecting = false"
          />
          <ThesisCommentEditor v-else cancellable @save="addFromSelection" @cancel="selecting = false" />
        </v-card-text>
      </v-card>
    </v-menu>

    <!-- The comment or the change of a clicked mark. -->
    <v-menu v-model="showing" :target="opened?.el" location="bottom" :close-on-content-click="false" width="480" max-width="92vw">
      <v-card v-if="opened && openedComment" :subtitle="labels.thesis.comment.section(openedComment.section)">
        <template #append>
          <v-btn :icon="mdiPencilOutline" size="small" variant="text" :title="labels.thesis.comment.edit" @click="opened.editing = true" />
          <v-btn :icon="mdiDeleteOutline" size="small" variant="text" color="error" :title="labels.thesis.comment.remove" @click="emit('remove', opened.id); showing = false" />
        </template>
        <v-card-text>
          <ThesisCommentEditor
            v-if="opened.editing"
            :text="isChange(openedComment) ? openedComment.replacement : openedComment.comment"
            :label="isChange(openedComment) ? labels.thesis.change.field : undefined"
            :save-text="labels.thesis.comment.edit"
            :allow-empty="isChange(openedComment)"
            cancellable
            @save="saveOpened"
            @cancel="opened.editing = false"
          />
          <ThesisChange v-else-if="isChange(openedComment)" :change="openedComment" />
          <div v-else class="text-body-2">{{ openedComment.comment }}</div>
        </v-card-text>
      </v-card>
    </v-menu>
  </v-card>
</template>
