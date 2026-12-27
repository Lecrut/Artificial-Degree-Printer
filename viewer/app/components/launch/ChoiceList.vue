<script setup lang="ts" generic="T extends string">
// Several things to choose from (tasks, variants of the study): one row each, the whole row clicks, the box says what is chosen.
defineProps<{ title: string, items: readonly { value: T, title: string, note?: string }[] }>()
const model = defineModel<T[]>({ required: true })
</script>

<template>
  <v-card color="surface-bright" :border="false">
    <v-list
      v-model:selected="model" select-strategy="leaf" :aria-label="title" bg-color="transparent" color="primary"
      density="compact" class="py-1"
    >
      <v-list-item v-for="item in items" :key="item.value" :value="item.value" :title="item.title">
        <template #prepend="{ isSelected }">
          <v-checkbox-btn :model-value="isSelected" color="primary" density="compact" tabindex="-1" class="me-2" />
        </template>
        <template v-if="item.note" #append>
          <span class="text-caption text-medium-emphasis">{{ item.note }}</span>
        </template>
      </v-list-item>
    </v-list>
  </v-card>
</template>
