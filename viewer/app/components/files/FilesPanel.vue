<script setup lang="ts">
import type { Hypergraph } from '#shared/types/hypergraph'
import type { RunRef } from '#shared/types/run'
import { labels } from '~/utils/labels'

// `stamp`: changes when the run moves on (live), and the files are read again.
const props = defineProps<{ at: RunRef, hypergraph: Hypergraph | null, stamp?: unknown }>()
const { files, current, selected, loading, error, refresh } = useProjectFiles(() => props.at, () => props.hypergraph, () => props.stamp)
const written = computed(() => files.value.filter(f => f.text !== null && !f.skeleton).length)
</script>

<template>
  <CommonLoadError v-if="error" @retry="refresh()" />
  <v-alert v-else-if="!files.length" type="info" variant="tonal" :text="labels.files.empty" />
  <v-row v-else>
    <v-col cols="12" md="4">
      <v-card>
        <v-card-item :title="labels.tabs.files" :subtitle="labels.files.summary(written, files.length)" />
        <v-progress-linear :model-value="(100 * written) / files.length" color="primary" />
        <v-skeleton-loader v-if="loading" type="list-item@6" color="transparent" />
        <FilesList v-else :files="files" :current="current?.path ?? null" @select="selected = $event" />
      </v-card>
    </v-col>
    <v-col cols="12" md="8">
      <v-skeleton-loader v-if="loading" type="article" />
      <FilesViewer v-else :file="current" :live="at.source === 'live'" />
    </v-col>
  </v-row>
</template>
