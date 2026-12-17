<script setup lang="ts">
import { mdiSourceCommit } from '@mdi/js'
import { defaultSaveMessage, MAX_SAVE_MESSAGE, saveMessage } from '#shared/utils/machine'
import { labels } from '~/utils/labels'

// The cloud VM's results to `cloud-runs` on demand (ARCHITECTURE.md §13a), not only at shutdown: one button, and the
// commit name, the saving and what git said in a dialog.
const { message, busy, result, save } = useSaveResults()
const text = labels.cloud.save
const valid = computed(() => !!saveMessage(message.value))
const open = ref(false)

function start() {
  message.value = defaultSaveMessage()
  result.value = null
  open.value = true
}
</script>

<template>
  <div>
    <v-btn color="primary" variant="tonal" :prepend-icon="mdiSourceCommit" :text="text.button" @click="start" />
    <v-dialog v-model="open" max-width="640" :persistent="busy">
      <v-card :prepend-icon="mdiSourceCommit" :title="text.button" :subtitle="text.hint">
        <v-card-text class="d-flex flex-column ga-3">
          <v-text-field
            v-model="message"
            :label="text.message"
            :counter="MAX_SAVE_MESSAGE"
            :maxlength="MAX_SAVE_MESSAGE"
            :disabled="busy"
            autofocus
            @keydown.enter="valid && !busy && save()"
          />
          <v-expand-transition>
            <v-alert v-if="result" :type="result.ok ? 'success' : 'error'" variant="tonal" density="compact" :text="result.ok ? text.ok : text.failed">
              <pre v-if="!result.ok || result.output" class="text-caption text-pre-wrap text-break mt-2">{{ result.output }}</pre>
            </v-alert>
          </v-expand-transition>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :disabled="busy" :text="result?.ok ? text.close : text.cancel" @click="open = false" />
          <v-btn v-if="!result?.ok" color="primary" variant="flat" :loading="busy" :disabled="!valid" :prepend-icon="mdiSourceCommit" :text="text.button" @click="save" />
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>
