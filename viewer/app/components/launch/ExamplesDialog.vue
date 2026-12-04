<script setup lang="ts">
import type { ExperimentExample } from '#shared/types/experiment'
import { labels } from '~/utils/labels'

defineProps<{ examples: ExperimentExample[], pending: boolean }>()
const open = defineModel<boolean>({ required: true })
const emit = defineEmits<{ pick: [example: ExperimentExample] }>()

function pick(example: ExperimentExample) {
  emit('pick', example)
  open.value = false
}
</script>

<template>
  <v-dialog v-model="open" max-width="760" scrollable>
    <v-card :title="labels.experiment.examplesTitle" :subtitle="labels.experiment.examplesHint">
      <v-card-text class="d-flex flex-column ga-3">
        <v-skeleton-loader v-if="pending" type="list-item-two-line@4" color="transparent" />
        <v-alert v-else-if="!examples.length" type="warning" variant="tonal" :text="labels.experiment.noExamples" />
        <template v-else>
          <CommonHoverCard v-for="example in examples" :key="example.task_id" @click="pick(example)">
            <v-card-item :title="example.title" :subtitle="`${example.task_id} · ${labels.experiment.documents[example.document]}`" />
          </CommonHoverCard>
        </template>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>
