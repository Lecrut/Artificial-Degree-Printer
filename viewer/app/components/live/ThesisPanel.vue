<script setup lang="ts">
import type { RunRef } from '#shared/types/run'

// The thesis of the running sandbox: which files exist so far is read again with the texts on every `stamp`.
const props = defineProps<{ at: RunRef, stamp: unknown, commentsKey?: string | null, active: boolean }>()
const { data: files, error, refresh } = useRunFiles(() => props.at, () => props.stamp)
</script>

<template>
  <CommonLoadError v-if="error && !files" @retry="refresh()" />
  <v-skeleton-loader v-else-if="!files" type="article" />
  <ThesisPanel v-else :at="at" :files="files" :stamp="stamp" :comments-key="commentsKey" :active="active" />
</template>
