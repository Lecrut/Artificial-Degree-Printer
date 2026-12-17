<script setup lang="ts">
import { mdiBookOpenPageVariantOutline, mdiFileMultipleOutline, mdiSourceCommit } from '@mdi/js'
import type { AuditEntry, CommitInfo } from '#shared/types/changelog'
import type { CommitSummary } from '#shared/types/run'
import { formatDate } from '#shared/utils/format'
import { labels } from '~/utils/labels'

// A commit of the history, larger (a click on its card): every task whole, the change and the audit since the
// commit before; ← → go through the commits as filtered on the page.
const props = defineProps<{ commits: CommitSummary[], info: (sha: string) => CommitInfo | undefined, audit: (sha: string) => AuditEntry[] }>()
const index = defineModel<number | null>({ required: true })
const { open, current: commit, move } = useListDialog(index, () => props.commits)
const stat = computed(() => (commit.value ? props.info(commit.value.sha) : undefined))
const entries = computed(() => (commit.value ? props.audit(commit.value.sha) : []))
const openedAudit = ref<number | null>(null)
</script>

<template>
  <CommonBrowseDialog
    v-model="open"
    :position="index ?? 0"
    :total="commits.length"
    :title="commit?.message"
    :icon="mdiSourceCommit"
    :max-width="1200"
    min-height="60vh"
    :keys="openedAudit === null"
    @move="move"
  >
    <template #subtitle>
      <template v-if="commit">
        <span>{{ formatDate(commit.date) }}</span>
        <span class="d-inline-flex align-center">{{ commit.sha }}<CommonCopyButton :text="commit.sha" /></span>
        <template v-if="stat">
          <v-chip :prepend-icon="mdiFileMultipleOutline" size="small">{{ stat.files }}</v-chip>
          <v-chip color="success" size="small">+{{ stat.insertions.toLocaleString('pl-PL') }}</v-chip>
          <v-chip color="error" size="small">−{{ stat.deletions.toLocaleString('pl-PL') }}</v-chip>
        </template>
      </template>
    </template>
    <v-fade-transition mode="out-in">
      <div v-if="commit" :key="commit.sha" class="d-flex flex-column ga-6 py-2">
        <v-row>
          <v-col v-for="summary in commit.tasks" :key="summary.task" cols="12" md="6">
            <HistoryCommitTask :summary="summary" :at="{ source: 'git', ref: commit.sha, task: summary.task }" />
          </v-col>
        </v-row>
        <div v-if="entries.length">
          <div class="d-flex align-center ga-2 text-subtitle-1 font-weight-bold mb-2">
            <v-icon :icon="mdiBookOpenPageVariantOutline" color="secondary" />{{ labels.history.auditAt }}
          </div>
          <v-list density="compact" class="bg-transparent py-0">
            <v-list-item v-for="(entry, i) in entries" :key="entry.id" :title="entry.title" :subtitle="entry.date" link @click="openedAudit = i" />
          </v-list>
        </div>
      </div>
    </v-fade-transition>
    <ChangelogAuditDialog v-if="commit" v-model="openedAudit" :entries="entries" :title="commit.message" />
  </CommonBrowseDialog>
</template>
