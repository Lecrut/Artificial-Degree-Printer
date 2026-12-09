<script setup lang="ts">
import { mdiClose } from '@mdi/js'
import { useDisplay } from 'vuetify'

// A side panel of the live page (launch, console, queue): one width, one header; the content scrolls, `actions` stay at the bottom.
const open = defineModel<boolean>({ required: true })
// `fill`: the content takes the panel's height (the console), otherwise it is as tall as it is.
defineProps<{ icon: string, title: string, hint: string, fill?: boolean }>()
const { smAndDown } = useDisplay()
</script>

<template>
  <v-navigation-drawer v-model="open" location="end" :width="smAndDown ? 360 : 520" :temporary="smAndDown" border="s" color="surface">
    <template #prepend>
      <div class="d-flex align-center ga-3 pa-4">
        <v-avatar color="primary" variant="tonal" size="40"><v-icon :icon="icon" /></v-avatar>
        <div class="flex-grow-1">
          <div class="text-subtitle-1 font-weight-bold">{{ title }}</div>
          <div class="text-caption text-medium-emphasis">{{ hint }}</div>
        </div>
        <v-btn :icon="mdiClose" variant="text" size="small" @click="open = false" />
      </div>
      <v-divider />
    </template>
    <div class="d-flex flex-column ga-6 pa-4" :class="{ 'fill-height': fill }">
      <slot />
    </div>
    <template v-if="$slots.actions" #append>
      <v-divider />
      <div class="pa-4">
        <slot name="actions" />
      </div>
    </template>
  </v-navigation-drawer>
</template>
