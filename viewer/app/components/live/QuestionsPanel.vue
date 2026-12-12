<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiCheck } from '@mdi/js'
import type { HumanExchange, HumanQuestion } from '#shared/types/experiment'
import { formatDate } from '#shared/utils/format'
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
    <v-card :title="labels.experiment.history">
      <v-card-text v-if="!history.length" class="text-medium-emphasis">{{ labels.experiment.noHistory }}</v-card-text>
      <v-list v-else bg-color="transparent" lines="three">
        <v-list-item v-for="item in history" :key="item.id" :prepend-icon="item.choice ? mdiCheck : mdiAccountQuestionOutline">
          <v-list-item-title class="text-wrap">{{ item.question }}</v-list-item-title>
          <v-list-item-subtitle>{{ labels.experiment.askedBy(item.askedBy) }} · {{ formatDate(item.askedAt) }}</v-list-item-subtitle>
          <div class="d-flex flex-wrap ga-2 mt-2">
            <v-chip
              v-for="option in item.options"
              :key="option"
              :color="option === item.choice ? 'primary' : undefined"
              :variant="option === item.choice ? 'flat' : 'outlined'"
              size="small"
              :text="option"
            />
            <v-chip v-if="item.choice && !item.options.includes(item.choice)" color="primary" variant="flat" size="small" class="text-wrap h-auto py-1" :text="labels.experiment.ownAnswerChip(item.choice)" />
            <v-chip v-if="!item.choice" color="warning" size="small" :text="labels.experiment.unanswered" />
          </div>
        </v-list-item>
      </v-list>
    </v-card>
  </div>
</template>
