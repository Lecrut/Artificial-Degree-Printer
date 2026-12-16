<script setup lang="ts">
import type { HumanExchange, HumanQuestion } from '#shared/types/experiment'
import { labels } from '~/utils/labels'

// The questions tab of the live view: the one waiting for an answer, then every question of the run with its answer.
defineProps<{ question: HumanQuestion | null, task: string | null, history: HumanExchange[], sending: boolean, error: string | null, commentsKey?: string | null }>()
const emit = defineEmits<{ answer: [choice: string] }>()
</script>

<template>
  <div class="d-flex flex-column ga-4">
    <!-- A pause ("Eksportuj i wstrzymaj") is answered with the author's LaTeX and notes, not with an option alone. -->
    <LivePauseCard v-if="question?.kind === 'pause' && task" :question="question" :task="task" :sending="sending" :error="error" :comments-key="commentsKey" @answer="choice => emit('answer', choice)" />
    <LiveQuestionCard v-else :question="question" :sending="sending" :error="error" @answer="choice => emit('answer', choice)" />
    <v-alert v-if="!question" type="info" variant="tonal" :text="labels.experiment.nothingWaiting" />
    <RunQuestionHistory :history="history" />
  </div>
</template>
