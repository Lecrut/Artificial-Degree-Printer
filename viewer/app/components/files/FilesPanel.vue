<script setup lang="ts">
import type { Hypergraph } from '#shared/types/hypergraph'
import type { RunRef } from '#shared/types/run'
import { mdiFormatListBulleted, mdiFileTreeOutline } from '@mdi/js'
import { labels } from '~/utils/labels'

// `stamp`: changes when the run moves on (live), and the files are read again.
const props = defineProps<{ at: RunRef, hypergraph: Hypergraph | null, stamp?: unknown }>()
const { files, current, selected, loading, error, refresh } = useProjectFiles(() => props.at, () => props.hypergraph, () => props.stamp)
// The author's own code (a repository, often hundreds of files) can be left out of the list; it is not part of the progress.
const showOwn = ref(true)
const tree = ref(false)
const views = [
  { value: false, label: labels.files.view.list, icon: mdiFormatListBulleted, color: 'primary' },
  { value: true, label: labels.files.view.tree, icon: mdiFileTreeOutline, color: 'primary' },
] as const
const own = computed(() => files.value.filter(f => f.group === 'own').length)
const shown = computed(() => (showOwn.value ? files.value : files.value.filter(f => f.group !== 'own')))
const planned = computed(() => files.value.filter(f => f.group !== 'own'))
const written = computed(() => planned.value.filter(f => f.text !== null && !f.skeleton).length)
</script>

<template>
  <CommonLoadError v-if="error" @retry="refresh()" />
  <v-alert v-else-if="!files.length" type="info" variant="tonal" :text="labels.files.empty" />
  <v-row v-else>
    <v-col cols="12" md="4">
      <v-card>
        <v-card-item :title="labels.tabs.files" :subtitle="labels.files.summary(written, planned.length)" />
        <v-progress-linear :model-value="planned.length ? (100 * written) / planned.length : 100" color="primary" />
        <CommonSideSwitch v-model="tree" :sides="views" class="px-4 pb-2" />
        <v-switch v-if="own" v-model="showOwn" color="primary" :label="labels.files.showOwn(own)" hide-details inset density="compact" class="px-4" />
        <v-skeleton-loader v-if="loading" type="list-item@6" color="transparent" />
        <FilesList v-else :files="shown" :current="current?.path ?? null" :tree="tree" @select="selected = $event" />
      </v-card>
    </v-col>
    <v-col cols="12" md="8">
      <v-skeleton-loader v-if="loading" type="article" />
      <FilesViewer v-else :file="current" :live="at.source === 'live'" />
    </v-col>
  </v-row>
</template>
