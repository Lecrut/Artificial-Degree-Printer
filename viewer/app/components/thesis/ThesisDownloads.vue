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
    <v-card-text class="d-flex flex-wrap ga-3">
      <v-btn v-if="latex" :href="latexApi(at)" download :prepend-icon="mdiFileCodeOutline" variant="tonal" :text="labels.thesis.downloads.latex" />
      <v-btn v-if="pdf" :href="pdf" target="_blank" :prepend-icon="mdiFilePdfBox" color="primary" variant="flat" :text="labels.thesis.downloads.pdf" />
    </v-card-text>
  </v-card>
</template>
