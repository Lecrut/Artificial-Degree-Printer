<script setup lang="ts">
import { mdiClose, mdiHarddisk } from '@mdi/js'
import type { TaskSummary } from '#shared/types/run'
import { labels } from '~/utils/labels'

// The results on disk, larger (a click on their card): every task whole, like a commit's, and — on the cloud VM —
// „Zapisz wyniki” to commit them (ARCHITECTURE.md §13a).
defineProps<{ tasks: TaskSummary[], canSave: boolean }>()
const open = defineModel<boolean>({ required: true })
</script>

<template>
  <v-dialog v-model="open" max-width="1200" scrollable transition="dialog-bottom-transition">
    <v-card min-height="50vh">
      <v-card-item :title="labels.history.current" :subtitle="labels.history.currentHint">
        <template #prepend>
          <v-avatar color="primary" variant="tonal" size="52"><v-icon :icon="mdiHarddisk" size="28" /></v-avatar>
        </template>
        <template #append>
          <div class="d-flex align-center ga-2">
            <CloudSaveResults v-if="canSave" />
            <v-btn :icon="mdiClose" variant="text" size="small" @click="open = false" />
          </div>
        </template>
      </v-card-item>
      <v-divider />
      <v-card-text>
        <v-row>
          <v-col v-for="summary in tasks" :key="summary.task" cols="12" md="6">
            <HistoryCommitTask :summary="summary" :at="{ source: 'results', ref: 'current', task: summary.task }" />
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>
