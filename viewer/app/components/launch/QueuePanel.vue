<script setup lang="ts">
import { mdiPause, mdiPlay, mdiPlaylistPlay } from '@mdi/js'
import { labels } from '~/utils/labels'

// The run queue beside the live view: the run going on, the runs waiting for it (up, down, remove), pause, and the ended ones.
const open = defineModel<boolean>({ required: true })
const { state, error, move, remove, setPaused, clearFinished, finish } = useRunQueue()
const { status } = useLauncher()
const q = labels.launch.queue
const items = computed(() => state.value?.items ?? [])
</script>

<template>
  <CommonSidePanel v-model="open" :icon="mdiPlaylistPlay" :title="q.title" :hint="q.hint">
    <v-alert v-if="error" type="error" variant="tonal" density="compact" closable :text="error" @click:close="error = null" />
    <v-alert v-if="state?.paused" type="warning" variant="tonal" density="compact" :text="q.paused" />
    <CommonFormSection :title="q.now">
      <LaunchQueueRun v-if="state?.current" :run="state.current" color="primary" />
      <div v-else class="text-body-2 text-medium-emphasis">{{ status?.running ? q.nowDirect : q.idle }}</div>
    </CommonFormSection>
    <section class="d-flex flex-column ga-3">
      <div class="d-flex align-center">
        <span class="text-overline text-primary me-auto">{{ q.waiting }} ({{ items.length }})</span>
        <v-btn
          size="small" :variant="state?.paused ? 'flat' : 'tonal'" :color="state?.paused ? 'primary' : undefined"
          :prepend-icon="state?.paused ? mdiPlay : mdiPause" :text="state?.paused ? q.resume : q.pause" @click="setPaused(!state?.paused)"
        />
      </div>
      <div v-if="!items.length" class="text-body-2 text-medium-emphasis">{{ q.empty }}</div>
      <v-slide-y-transition group tag="div" class="d-flex flex-column ga-2">
        <LaunchQueueRun
          v-for="(run, i) in items" :key="run.id" :run="run" editable :first="i === 0" :last="i === items.length - 1"
          @move="d => move(run.id, d)" @remove="remove(run.id)"
        />
      </v-slide-y-transition>
    </section>
    <section v-if="state?.finished.length" class="d-flex flex-column ga-2">
      <div class="d-flex align-center">
        <span class="text-overline text-primary me-auto">{{ q.finished }}</span>
        <v-btn size="small" variant="text" :text="q.clear" @click="clearFinished" />
      </div>
      <LaunchQueueRun v-for="run in state.finished" :key="`${run.id}:${run.endedAt}`" :run="run" @finish="finish(run)" />
    </section>
  </CommonSidePanel>
</template>
