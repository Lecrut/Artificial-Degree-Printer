<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiCheck } from '@mdi/js'
import type { HumanExchange } from '#shared/types/experiment'
import { formatDate } from '#shared/utils/format'
import { labels } from '~/utils/labels'

// Every question the harness asked the author in a run, with the answer: the live view's questions tab and a run's own.
defineProps<{ history: HumanExchange[] }>()
</script>

<template>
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
</template>
