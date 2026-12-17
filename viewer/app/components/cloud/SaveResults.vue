<script setup lang="ts">
import { mdiSourceCommit } from '@mdi/js'
import { MAX_SAVE_MESSAGE, saveMessage } from '#shared/utils/machine'
import { labels } from '~/utils/labels'

// The cloud VM's results to `cloud-runs` on demand (ARCHITECTURE.md §13a), not only at shutdown.
const { message, busy, result, save } = useSaveResults()
const text = labels.cloud.save
const valid = computed(() => !!saveMessage(message.value))
</script>

<template>
  <div class="d-flex flex-column ga-2">
    <div class="d-flex align-center flex-wrap ga-2">
      <v-text-field
        v-model="message"
        :label="text.message"
        :hint="text.hint"
        :counter="MAX_SAVE_MESSAGE"
        :maxlength="MAX_SAVE_MESSAGE"
        density="compact"
        persistent-hint
        class="flex-grow-1"
        @keydown.enter="valid && !busy && save()"
      />
      <v-btn color="primary" variant="tonal" :loading="busy" :disabled="!valid" :prepend-icon="mdiSourceCommit" :text="text.button" @click="save" />
    </div>
    <v-expand-transition>
      <v-alert v-if="result" :type="result.ok ? 'success' : 'error'" variant="tonal" density="compact" closable :text="result.ok ? text.ok : text.failed" @click:close="result = null">
        <pre v-if="!result.ok || result.output" class="text-caption text-pre-wrap text-break mt-2">{{ result.output }}</pre>
      </v-alert>
    </v-expand-transition>
  </div>
</template>
