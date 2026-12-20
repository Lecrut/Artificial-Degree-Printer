<script setup lang="ts" generic="T extends string | boolean">
// A two-sided switch for a choice of two: a tinted pill with a square knob carrying the chosen side's icon, the left
// word at the left and the right word at the right (either word switches too). Same look as the reviewer's comment / change switch.
interface Side { value: T, label: string, icon: string, color: string }
const props = defineProps<{ sides: readonly [Side, Side] }>()
const model = defineModel<T>({ required: true })
const right = computed(() => model.value === props.sides[1].value)
const chosen = computed(() => props.sides[right.value ? 1 : 0])
function toggle() {
  model.value = props.sides[right.value ? 0 : 1].value
}
</script>

<template>
  <div class="d-flex align-center justify-center ga-3">
    <span
      class="text-body-2 font-weight-bold cursor-pointer"
      :class="right ? 'text-disabled' : `text-${sides[0].color}`"
      @click="model = sides[0].value"
    >{{ sides[0].label }}</span>
    <v-card
      :color="chosen.color"
      variant="tonal"
      rounded="pill"
      :border="false"
      width="52"
      height="28"
      class="d-flex align-center pa-1 flex-shrink-0"
      :class="right ? 'justify-end' : 'justify-start'"
      role="switch"
      :aria-checked="right"
      :aria-label="sides[1].label"
      @click="toggle"
    >
      <v-sheet color="surface-bright" rounded="lg" width="20" height="20" elevation="2" class="d-flex align-center justify-center">
        <v-fade-transition mode="out-in">
          <v-icon :key="String(model)" :icon="chosen.icon" :color="chosen.color" size="14" />
        </v-fade-transition>
      </v-sheet>
    </v-card>
    <span
      class="text-body-2 font-weight-bold cursor-pointer"
      :class="right ? `text-${sides[1].color}` : 'text-disabled'"
      @click="model = sides[1].value"
    >{{ sides[1].label }}</span>
  </div>
</template>
