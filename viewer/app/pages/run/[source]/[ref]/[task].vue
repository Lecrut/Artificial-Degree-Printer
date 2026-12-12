<script setup lang="ts">
import { mdiChartTimelineVariant, mdiFileCodeOutline, mdiFileDocumentOutline, mdiGraphOutline, mdiRobotOutline } from '@mdi/js'
import type { CallsFocus } from '#shared/types/calls'
import type { RunRef, SourceKind } from '#shared/types/run'
import { commentsKey } from '#shared/utils/thesisComments'
import { labels } from '~/utils/labels'

const route = useRoute()
const at = computed<RunRef>(() => ({
  source: String(route.params.source) as SourceKind,
  ref: String(route.params.ref),
  task: String(route.params.task),
}))
const { data: bundle, pending, error, refresh } = useRunBundle(at)
provideRunGoing(() => bundle.value?.summary.status === 'RUNNING')
const comments = computed(() => (bundle.value ? commentsKey(at.value.task, bundle.value.summary.started) : null))
const tab = ref('timeline')
const focusCalls = ref<CallsFocus | null>(null)

function showCalls(next: CallsFocus) {
  focusCalls.value = { ...next }
  tab.value = 'agents'
}
</script>

<template>
  <div class="d-flex flex-column ga-4">
    <CommonPageSkeleton v-if="pending" :tiles="7" />
    <CommonLoadError v-else-if="error || !bundle" :message="labels.run.notFound" @retry="refresh()" />
    <template v-else>
      <RunHeader :summary="bundle.summary" :at="at" />
      <v-tabs v-model="tab" color="primary">
        <v-tab value="timeline" :prepend-icon="mdiChartTimelineVariant" :text="labels.tabs.timeline" />
        <v-tab value="graph" :prepend-icon="mdiGraphOutline" :text="labels.tabs.graph" />
        <v-tab value="agents" :prepend-icon="mdiRobotOutline" :text="labels.tabs.agents" />
        <v-tab value="thesis" :prepend-icon="mdiFileDocumentOutline" :text="labels.tabs.thesis" />
        <v-tab value="files" :prepend-icon="mdiFileCodeOutline" :text="labels.tabs.files" />
      </v-tabs>
      <v-tabs-window v-model="tab">
        <v-tabs-window-item value="timeline">
          <TimelineRunTimeline :events="bundle.events" :at="at" @show-calls="showCalls" />
        </v-tabs-window-item>
        <v-tabs-window-item value="graph">
          <GraphHypergraphPanel v-if="bundle.hypergraph" :hypergraph="bundle.hypergraph" :events="bundle.events" :active="tab === 'graph'" :at="at" />
          <v-alert v-else type="info" variant="tonal" :text="labels.run.noGraph" />
        </v-tabs-window-item>
        <v-tabs-window-item value="agents">
          <AgentsPanel :at="at" :focus="focusCalls" />
        </v-tabs-window-item>
        <v-tabs-window-item value="thesis">
          <ThesisPanel :at="at" :files="bundle.files" :comments-key="comments" :active="tab === 'thesis'" />
        </v-tabs-window-item>
        <v-tabs-window-item value="files">
          <FilesPanel :at="at" :hypergraph="bundle.hypergraph" />
        </v-tabs-window-item>
      </v-tabs-window>
    </template>
  </div>
</template>
