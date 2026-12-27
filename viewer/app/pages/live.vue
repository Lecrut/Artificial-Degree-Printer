<script setup lang="ts">
import { mdiAccountQuestionOutline, mdiChartTimelineVariant, mdiConsoleLine, mdiFileCodeOutline, mdiFileDocumentOutline, mdiGraphOutline, mdiPlayCircleOutline, mdiPlaylistPlay, mdiPulse, mdiRobotOutline, mdiRocketLaunchOutline, mdiViewDashboardOutline } from '@mdi/js'
import type { CallsFocus } from '#shared/types/calls'
import { thesisWritten } from '#shared/utils/authorImport'
import { humanExchanges } from '#shared/utils/human'
import { STOPPED_STATUSES } from '#shared/utils/live'
import { commentsKey } from '#shared/utils/thesisComments'
import { labels } from '~/utils/labels'

const { task, events, hypergraph, queue, traceStamp, connected, loaded, failed, reconnect, summary, at } = useLiveRun()
const { question, task: questionTask, sending, error: answerError, answer } = useHumanQuestion()
const history = computed(() => humanExchanges(events.value))
// The deployed viewer reaches the harness on the cloud VM: its card comes first (§13a).
const cloud = useDeployed() && useHasServer()
const running = computed(() => summary.value?.status === 'RUNNING')
// „Eksportuj i wstrzymaj” once there is text to export: an empty thesis has nothing to download or correct.
const written = computed(() => thesisWritten(events.value))
provideRunGoing(running)
// The comment draft of this run (thesis tab), sent with the pause card.
const comments = computed(() => (summary.value && at.value ? commentsKey(at.value.task, summary.value.started) : null))
const tab = ref('overview')
const focusCalls = ref<CallsFocus | null>(null)
// One side panel at a time: a new run (`?launch=1`, the old /launch address), the console of `main.py` (`?console=1`,
// after „Wznów”), the queue. Start opens the console.
type Side = 'launch' | 'console' | 'queue'
const query = useRoute().query
const side = ref<Side | null>(query.launch === '1' ? 'launch' : query.console === '1' ? 'console' : null)
const sideOpen = (which: Side) => computed({
  get: () => side.value === which,
  set: (open: boolean) => { side.value = open ? which : side.value === which ? null : side.value },
})
const [launchOpen, consoleOpen, queueOpen] = [sideOpen('launch'), sideOpen('console'), sideOpen('queue')]
const sides = [
  { value: 'launch', icon: mdiRocketLaunchOutline, text: labels.launch.open },
  { value: 'queue', icon: mdiPlaylistPlay, text: labels.launch.queue.open },
  { value: 'console', icon: mdiConsoleLine, text: labels.launch.console },
] as const

// A pause the author asked for opens where it is answered — unless the review bar's „Wstrzymaj i nanieś poprawki” answers it itself.
const paused = computed(() => question.value?.kind === 'pause')
const { onPaused } = provideReviewPause({ task, question, questionTask, commentsKey: comments, answer, answerError })
watch(paused, async (now) => { if (now && !(await onPaused())) tab.value = 'questions' })

function showCalls(next: CallsFocus) {
  focusCalls.value = { ...next }
  tab.value = 'agents'
}
</script>

<template>
  <div class="d-flex flex-column ga-6">
    <CommonPageHeader :icon="mdiPulse" :title="labels.live.title" :subtitle="labels.live.subtitle">
      <template #actions>
        <v-sheet color="surface" rounded="pill" border class="d-flex ga-1 pa-1">
          <v-btn
            v-for="s in sides" :key="s.value" :prepend-icon="s.icon" :text="s.text" :aria-pressed="side === s.value"
            :variant="side === s.value ? 'flat' : 'text'" :color="side === s.value ? 'primary' : undefined"
            @click="side = side === s.value ? null : s.value"
          />
        </v-sheet>
      </template>
    </CommonPageHeader>
    <LiveMachineCard v-if="cloud" />
    <LaunchPanel v-model="launchOpen" @started="side = 'console'" />
    <LaunchConsolePanel v-model="consoleOpen" />
    <LaunchQueuePanel v-model="queueOpen" />
    <CommonLoadError v-if="!loaded && failed" :message="labels.common.reconnecting" @retry="reconnect()" />
    <CommonPageSkeleton v-else-if="!loaded" :tiles="7" />
    <v-empty-state
      v-else-if="!task || !summary || !at"
      :icon="mdiPlayCircleOutline"
      :title="labels.live.emptyTitle"
      :text="labels.live.emptyText"
    >
      <template #actions>
        <v-btn color="primary" variant="flat" :prepend-icon="mdiRocketLaunchOutline" :text="labels.launch.open" @click="side = 'launch'" />
      </template>
    </v-empty-state>
    <template v-else>
      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="overview" :prepend-icon="mdiViewDashboardOutline" :text="labels.live.overview" />
        <v-tab value="questions" :prepend-icon="mdiAccountQuestionOutline">
          <v-badge :model-value="Boolean(question)" color="warning" content="1" inline>{{ labels.experiment.tab }}</v-badge>
        </v-tab>
        <v-tab value="timeline" :prepend-icon="mdiChartTimelineVariant" :text="labels.tabs.timeline" />
        <v-tab value="graph" :prepend-icon="mdiGraphOutline" :text="labels.tabs.graph" :disabled="!hypergraph" />
        <v-tab value="agents" :prepend-icon="mdiRobotOutline" :text="labels.tabs.agents" />
        <v-tab value="thesis" :prepend-icon="mdiFileDocumentOutline" :text="labels.tabs.thesis" />
        <v-tab value="files" :prepend-icon="mdiFileCodeOutline" :text="labels.tabs.files" :disabled="!hypergraph" />
      </v-tabs>
      <v-tabs-window v-model="tab">
        <v-tabs-window-item value="overview">
          <div class="d-flex flex-column ga-6">
            <div class="d-flex align-center ga-3">
              <v-chip :color="connected ? 'success' : 'error'" variant="flat">{{ connected ? labels.live.connected : labels.live.disconnected }}</v-chip>
              <v-progress-circular v-if="running" indeterminate color="primary" size="20" width="2" />
              <v-spacer />
              <LivePauseButton v-if="running && written" :task="task" :paused="paused" />
            </div>
            <LiveStoppedAlert v-if="STOPPED_STATUSES.has(summary.status)" :task="task" :status="summary.status" :events="events" />
            <RunHeader :summary="summary" :at="at" />
            <v-row>
              <!-- "Teraz" above the board until xl: side by side, the five columns of the board did not fit. -->
              <v-col cols="12" xl="4"><LiveNowCard :events="events" :running="running" /></v-col>
              <v-col cols="12" xl="8"><LiveTaskBoard :queue="queue" :events="events" /></v-col>
            </v-row>
          </div>
        </v-tabs-window-item>
        <v-tabs-window-item value="questions">
          <LiveQuestionsPanel :question="question" :task="questionTask" :history="history" :sending="sending" :error="answerError" :comments-key="comments" @answer="answer" />
        </v-tabs-window-item>
        <v-tabs-window-item value="timeline"><TimelineRunTimeline :events="events" :at="at" newest-first @show-calls="showCalls" /></v-tabs-window-item>
        <v-tabs-window-item value="graph">
          <GraphHypergraphPanel v-if="hypergraph" :hypergraph="hypergraph" :events="events" :active="tab === 'graph'" :at="at" />
        </v-tabs-window-item>
        <v-tabs-window-item value="agents"><AgentsPanel :at="at" :focus="focusCalls" :live-stamp="traceStamp" /></v-tabs-window-item>
        <!-- The thesis and the files are read again with every batch of events, only while their tab is open. -->
        <v-tabs-window-item value="thesis"><LiveThesisPanel :at="at" :stamp="tab === 'thesis' ? events.length : 0" :comments-key="comments" :active="tab === 'thesis'" /></v-tabs-window-item>
        <v-tabs-window-item value="files"><FilesPanel :at="at" :hypergraph="hypergraph" :stamp="tab === 'files' ? events.length : 0" /></v-tabs-window-item>
      </v-tabs-window>
    </template>
  </div>
</template>
