<script setup lang="ts">
import { mdiBookOpenPageVariantOutline, mdiFileMultipleOutline, mdiSourceCommit } from '@mdi/js'
import type { AuditEntry, CommitInfo } from '#shared/types/changelog'
import type { CommitSummary } from '#shared/types/run'
import { formatDate } from '#shared/utils/format'
import { shownTasks } from '#shared/utils/historyStats'
import { labels } from '~/utils/labels'

// A click on the card opens it larger (`HistoryCommitDialog`); a task row still goes straight to its run.
defineProps<{ commit: CommitSummary, info?: CommitInfo, audit: AuditEntry[] }>()
const emit = defineEmits<{ open: [] }>()
const opened = ref<number | null>(null)
</script>

<template>
  <CommonHoverCard height="100%" class="cursor-pointer" @click="emit('open')">
    <v-card-item :prepend-icon="mdiSourceCommit" :title="commit.message" :subtitle="`${formatDate(commit.date)} · ${commit.short}`">
      <template #append>
        <div class="d-flex flex-wrap justify-end ga-1">
          <v-chip v-if="info" :prepend-icon="mdiFileMultipleOutline" size="x-small">{{ info.files }}</v-chip>
          <v-chip v-if="info" color="success" size="x-small">+{{ info.insertions.toLocaleString('pl-PL') }}</v-chip>
          <v-chip v-if="info" color="error" size="x-small">−{{ info.deletions.toLocaleString('pl-PL') }}</v-chip>
        </div>
      </template>
    </v-card-item>
    <HistoryTaskRows :tasks="shownTasks(commit)" source="git" :at="commit.sha" @click.stop />
    <template v-if="audit.length">
      <v-divider />
      <v-card-text class="d-flex flex-wrap align-center ga-1 py-3" @click.stop>
        <v-icon :icon="mdiBookOpenPageVariantOutline" size="18" color="secondary" class="me-1" />
        <span class="text-caption text-medium-emphasis me-1">{{ labels.history.auditAt }}</span>
        <v-chip
          v-for="(entry, i) in audit.slice(0, 6)"
          :key="entry.id"
          color="secondary"
          size="x-small"
          link
          :title="entry.title"
          @click="opened = i"
        >
          {{ entry.title.split(/[.:—]/)[0] }}
        </v-chip>
        <v-chip v-if="audit.length > 6" size="x-small" link @click="opened = 6">+{{ audit.length - 6 }}</v-chip>
      </v-card-text>
    </template>
    <ChangelogAuditDialog v-model="opened" :entries="audit" :title="commit.message" />
  </CommonHoverCard>
</template>
