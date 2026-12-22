<script setup lang="ts">
import { mdiAlertOutline, mdiCheck, mdiClose } from '@mdi/js'
import type { Intake, IntakeReport } from '#shared/types/experiment'
import { labels } from '~/utils/labels'

// The audit of the author's project: what the run gets, which packages are missing (a report, nothing is installed).
const props = defineProps<{ intake: Intake }>()
const emit = defineEmits<{ remove: [] }>()
// The thesis the author says is theirs to continue: the project may hold others (a run's output, a twin project's
// documentation), so none is taken unless chosen. '' in the radio group is „none”.
const thesis = defineModel<string | null | undefined>('thesis', { required: true })
const choice = computed({ get: () => thesis.value ?? '', set: (path: string) => (thesis.value = path || null) })
const chosen = computed(() => report.value.theses?.find(t => t.path === thesis.value) ?? null)
const text = labels.experiment.intake
const report = computed(() => props.intake.report)
const kinds = computed(() => (Object.keys(text.kinds) as (keyof IntakeReport['files'])[])
  .map(kind => ({ kind, files: report.value.files[kind] ?? [] }))
  .filter(({ files }) => files.length))
const missing = computed(() => [...new Set([...report.value.missing_imports, ...report.value.missing_declared])].sort())
</script>

<template>
  <v-card variant="outlined">
    <v-card-title class="d-flex align-center text-body-1">
      <span class="text-truncate">{{ text.report(intake.source) }}</span>
      <v-spacer />
      <v-btn :icon="mdiClose" size="small" variant="text" :aria-label="labels.common.removeFile" @click="emit('remove')" />
    </v-card-title>
    <v-card-text class="d-flex flex-column ga-2">
      <div v-for="{ kind, files } in kinds" :key="kind">
        <span class="font-weight-medium">{{ text.kinds[kind] }} ({{ files.length }}):</span>
        <span class="text-medium-emphasis"> {{ files.slice(0, 12).join(', ') }}{{ files.length > 12 ? ', …' : '' }}</span>
      </div>
      <v-alert v-if="report.theses?.length" type="info" variant="tonal" density="compact" :title="text.thesis.title">
        <div class="text-caption text-medium-emphasis">{{ text.thesis.question }}</div>
        <v-radio-group v-model="choice" density="compact" hide-details class="mt-1">
          <v-radio v-for="t in report.theses" :key="t.path" :value="t.path" :label="text.thesis.candidate(t.path, t.chapters.length)" />
          <v-radio value="" :label="text.thesis.none" />
        </v-radio-group>
      </v-alert>
      <v-alert v-if="chosen" type="success" variant="tonal" density="compact" :title="text.thesis.chosen">
        <div class="text-caption text-medium-emphasis">{{ text.thesis.continues }} {{ text.thesis.language(chosen.language) }}</div>
        <div v-for="chapter in chosen.chapters" :key="chapter.title" class="mt-1">
          <div class="font-weight-medium">{{ text.thesis.chapter(chapter.title, chapter.words + chapter.sections.reduce((n, s) => n + s.words, 0)) }}</div>
          <div v-for="section in chapter.sections" :key="section.title" class="text-caption ms-4" :class="section.words ? '' : 'text-warning'">{{ text.thesis.section(section.title, section.words) }}</div>
        </div>
      </v-alert>
      <div v-if="report.entrypoints.length">
        <span class="font-weight-medium">{{ text.entrypoints }}:</span> {{ report.entrypoints.join(', ') }}
      </div>
      <v-alert v-if="report.results.length" type="success" variant="tonal" density="compact" :title="text.results">
        <div v-for="r in report.results.slice(0, 8)" :key="r.file" class="text-caption">{{ r.file }}<span v-if="r.shape" class="text-medium-emphasis"> — {{ r.shape }}</span></div>
        <div v-if="report.results.length > 8" class="text-caption text-medium-emphasis">{{ text.skippedMore(report.results.length - 8) }}</div>
      </v-alert>
      <div v-else class="text-caption text-medium-emphasis">{{ text.noResults }}</div>
      <v-alert v-if="missing.length" type="warning" variant="tonal" density="compact" :icon="mdiAlertOutline" :title="text.missing">
        <v-chip v-for="name in missing" :key="name" size="small" class="mr-1 mt-1" :text="name" />
      </v-alert>
      <div v-else-if="report.imports.length" class="d-flex align-center ga-1 text-success">
        <v-icon :icon="mdiCheck" size="small" />{{ text.allInstalled }}
      </div>
      <v-alert v-if="report.syntax_errors.length" type="error" variant="tonal" density="compact" :title="text.syntaxErrors">
        {{ report.syntax_errors.map(e => `${e.file}:${e.line ?? '?'} ${e.message}`).join('; ') }}
      </v-alert>
      <div v-if="report.skipped.length" class="text-caption text-medium-emphasis">
        {{ text.skipped }}: {{ report.skipped.slice(0, 6).map(s => `${s.path} (${text.skippedWhy[s.why]})`).join(', ') }}{{ report.skipped.length > 6 ? `, ${text.skippedMore(report.skipped.length - 6)}` : '' }}
      </div>
    </v-card-text>
  </v-card>
</template>
