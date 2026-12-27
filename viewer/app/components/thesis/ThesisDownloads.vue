<script setup lang="ts">
import { mdiDownloadOutline, mdiFilePdfBox, mdiFileCodeOutline } from '@mdi/js'
import type { RunRef } from '#shared/types/run'
import { latexApi } from '~/utils/runUrls'
import { labels } from '~/utils/labels'

// One card for what the thesis can be taken away as: its LaTeX and its PDF (they were in two places, the review bar and the figures' header).
defineProps<{ at: RunRef, latex: boolean, pdf: string | null }>()
</script>

<template>
  <v-card v-if="latex || pdf">
    <v-card-item :title="labels.thesis.downloads.title" :prepend-icon="mdiDownloadOutline" />
    <v-card-text class="d-flex ga-3">
      <v-btn v-if="latex" class="flex-1-1-0" size="large" :href="latexApi(at)" download :prepend-icon="mdiFileCodeOutline" color="secondary" variant="flat" :text="labels.thesis.downloads.latex" />
      <v-btn v-if="pdf" class="flex-1-1-0" size="large" :href="pdf" target="_blank" :prepend-icon="mdiFilePdfBox" color="primary" variant="flat" :text="labels.thesis.downloads.pdf" />
    </v-card-text>
  </v-card>
</template>
