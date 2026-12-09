<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiSend } from '@mdi/js'
import type { HumanQuestion } from '#shared/types/experiment'
import { composeAnswer } from '#shared/utils/human'
import { renderMarkdown } from '#shared/utils/markdown'
import { labels } from '~/utils/labels'

// The question the run waits on (`main.py --ask-human`): the options one under another, none chosen until the author
// picks (the first is the asking agent's recommendation, marked as such) — one, or with `multiple` several — and „Wyślij”. `details` is what the
// author judges (a gate shows the plan); with `free_text` the author may add or answer in their own words.
const props = defineProps<{ question: HumanQuestion | null, sending: boolean, error: string | null }>()
const emit = defineEmits<{ answer: [choice: string] }>()

const own = ref('')
// The chosen options: one (radio) or, with `multiple`, several (checkboxes).
const choice = ref<string | string[] | null>(null)
watch(() => props.question?.id, () => {
  own.value = ''
  choice.value = props.question?.multiple ? [] : null
}, { immediate: true })
const details = computed(() => (props.question?.details ? renderMarkdown(props.question.details) : ''))
// An option, the author's words, or both (the words then add to the option).
const answer = computed(() => composeAnswer(props.question?.options ?? [], [choice.value ?? []].flat(), props.question?.free_text ? own.value : ''))

function send() {
  if (answer.value && !props.sending) emit('answer', answer.value)
}
</script>

<template>
  <v-slide-y-transition>
    <v-card v-if="question" :key="question.id" color="primary" variant="tonal">
      <v-card-item :prepend-icon="mdiAccountQuestionOutline" :title="labels.experiment.question" :subtitle="labels.experiment.askedBy(question.asked_by)" />
      <v-card-text class="d-flex flex-column ga-4">
        <div class="text-h6 text-high-emphasis">{{ question.question }}</div>
        <v-sheet v-if="details" class="pa-4 text-high-emphasis overflow-auto" rounded border max-height="50vh">
          <!-- eslint-disable-next-line vue/no-v-html -- markdown-it runs with html:false -->
          <div v-html="details" />
        </v-sheet>
        <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
        <div v-if="question.multiple" class="d-flex flex-column">
          <div class="text-caption text-medium-emphasis">{{ labels.experiment.severalAllowed }}</div>
          <v-checkbox
            v-for="(option, i) in question.options" :key="option" v-model="choice" :value="option" color="primary" :disabled="sending" density="compact" hide-details
          >
            <template #label>
              <span class="text-body-1 text-high-emphasis">{{ option }}</span>
              <v-chip v-if="i === 0" size="x-small" color="primary" variant="tonal" class="ms-2" :text="labels.experiment.recommended" />
            </template>
          </v-checkbox>
        </div>
        <v-radio-group v-else-if="question.options.length" v-model="choice" color="primary" :disabled="sending" hide-details>
          <v-radio v-for="(option, i) in question.options" :key="option" :value="option">
            <template #label>
              <span class="text-body-1 text-high-emphasis">{{ option }}</span>
              <v-chip v-if="i === 0" size="x-small" color="primary" variant="tonal" class="ms-2" :text="labels.experiment.recommended" />
            </template>
          </v-radio>
        </v-radio-group>
        <v-textarea
          v-if="question.free_text"
          v-model="own"
          :label="question.options.length ? labels.experiment.ownAnswer : labels.experiment.ownAnswerOnly"
          :disabled="sending"
          auto-grow
          rows="2"
          variant="outlined"
          hide-details
          @keydown.ctrl.enter="send"
        />
        <div class="d-flex">
          <v-btn color="primary" variant="flat" :prepend-icon="mdiSend" :loading="sending" :disabled="!answer" :text="labels.experiment.send" @click="send" />
        </div>
      </v-card-text>
    </v-card>
  </v-slide-y-transition>
</template>
