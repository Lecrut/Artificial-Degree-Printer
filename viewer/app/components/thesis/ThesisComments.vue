<script setup lang="ts">
import { mdiDeleteOutline } from '@mdi/js'
import type { ThesisComment } from '#shared/types/live'
import { labels } from '~/utils/labels'

// The review beside the thesis, one card in three parts: general comments on top, comments on the text under them,
// then the changes of the text (by hand, or read from the LaTeX); a click on one goes to its passage.
// `placed`: the ones marked in the text now.
defineProps<{ general: ThesisComment[], onText: ThesisComment[], changes: ThesisComment[], placed: string[] }>()
const emit = defineEmits<{ focus: [id: string], remove: [id: string] }>()
</script>

<template>
  <v-card>
    <v-card-item :title="labels.thesis.review.general" :subtitle="labels.thesis.review.generalCount(general.length)" />
    <v-sheet class="d-flex flex-column ga-2 px-4 pb-4" color="transparent">
      <span v-if="!general.length" class="text-body-2 text-medium-emphasis">{{ labels.thesis.review.generalEmpty }}</span>
      <CommonHoverCard v-for="c in general" :key="c.id" accent="warning" color="surface-bright" class="pa-3 flex-shrink-0">
        <div class="d-flex align-center ga-1">
          <v-chip size="x-small" color="warning">{{ labels.thesis.comment.wholeThesis }}</v-chip>
          <v-spacer />
          <v-btn :icon="mdiDeleteOutline" size="x-small" variant="text" color="error" :title="labels.thesis.comment.remove" @click="emit('remove', c.id)" />
        </div>
        <div class="text-body-2 mt-1">{{ c.comment }}</div>
      </CommonHoverCard>
    </v-sheet>
    <v-divider />
    <v-card-item :title="labels.thesis.comment.title" :subtitle="labels.thesis.comment.count(onText.length)" />
    <v-sheet class="d-flex flex-column ga-2 px-4 pb-4" color="transparent">
      <span v-if="!onText.length" class="text-body-2 text-medium-emphasis">{{ labels.thesis.comment.empty }}</span>
      <CommonHoverCard v-for="c in onText" :key="c.id" accent="warning" color="surface-bright" class="pa-3 flex-shrink-0" @click="emit('focus', c.id)">
        <div class="d-flex align-center ga-1">
          <v-chip size="x-small" color="warning">{{ labels.thesis.comment.section(c.section) }}</v-chip>
          <v-spacer />
          <v-btn :icon="mdiDeleteOutline" size="x-small" variant="text" color="error" :title="labels.thesis.comment.remove" @click.stop="emit('remove', c.id)" />
        </div>
        <div class="text-caption text-medium-emphasis font-italic text-truncate mt-1" :title="c.passage">„{{ c.passage }}”</div>
        <div class="text-body-2 mt-1">{{ c.comment }}</div>
        <div v-if="!placed.includes(c.id)" class="text-caption text-disabled mt-1">{{ labels.thesis.comment.notFound }}</div>
      </CommonHoverCard>
    </v-sheet>
    <v-divider />
    <v-card-item :title="labels.thesis.change.title" :subtitle="labels.thesis.change.count(changes.length)" />
    <v-sheet class="d-flex flex-column ga-2 px-4 pb-4" color="transparent">
      <span v-if="!changes.length" class="text-body-2 text-medium-emphasis">{{ labels.thesis.change.empty }}</span>
      <CommonHoverCard v-for="c in changes" :key="c.id" accent="success" color="surface-bright" class="pa-3 flex-shrink-0" @click="emit('focus', c.id)">
        <div class="d-flex align-center ga-1">
          <v-chip size="x-small" color="success">{{ labels.thesis.comment.section(c.section) }}</v-chip>
          <v-chip v-if="c.source" size="x-small" variant="outlined">{{ labels.thesis.change.sources[c.source] }}</v-chip>
          <v-spacer />
          <v-btn :icon="mdiDeleteOutline" size="x-small" variant="text" color="error" :title="labels.thesis.comment.remove" @click.stop="emit('remove', c.id)" />
        </div>
        <ThesisChange :change="c" class="mt-1" />
        <div v-if="c.source !== 'markup' && !placed.includes(c.id)" class="text-caption text-disabled mt-1">{{ labels.thesis.comment.notFound }}</div>
      </CommonHoverCard>
    </v-sheet>
  </v-card>
</template>
