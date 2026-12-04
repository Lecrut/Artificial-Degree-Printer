<script setup lang="ts">
import { mdiAccountQuestionOutline } from '@mdi/js'
import type { HumanQuestion } from '#shared/types/experiment'
import { labels } from '~/utils/labels'

// The question the run waits on (`main.py --ask-human`); the first option is the one the asking agent recommends.
defineProps<{ question: HumanQuestion | null, sending: boolean, error: string | null }>()
const emit = defineEmits<{ answer: [choice: string] }>()
</script>

<template>
  <v-slide-y-transition>
    <v-card v-if="question" :key="question.id" color="primary" variant="tonal">
      <v-card-item :prepend-icon="mdiAccountQuestionOutline" :title="labels.experiment.question" :subtitle="labels.experiment.askedBy(question.asked_by)" />
      <v-card-text class="d-flex flex-column ga-4">
        <div class="text-h6 text-high-emphasis">{{ question.question }}</div>
        <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
        <div class="d-flex flex-wrap ga-2">
          <v-btn
            v-for="(option, i) in question.options"
            :key="option"
            :variant="i === 0 ? 'flat' : 'outlined'"
            color="primary"
            :disabled="sending"
            :text="option"
            @click="emit('answer', option)"
          />
        </div>
      </v-card-text>
    </v-card>
  </v-slide-y-transition>
</template>
