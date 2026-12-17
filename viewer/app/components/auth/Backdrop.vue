<script setup lang="ts">
// The login pages' moving backdrop (§13a): drawn on a canvas behind the card, hidden from screen readers.
// frame: the login card, which gets the flowing rainbow ring drawn round it.
const props = defineProps<{ frame?: HTMLElement }>()
const canvas = ref<HTMLCanvasElement | null>(null)
useBackdrop(canvas, () => props.frame)
</script>

<template>
  <canvas ref="canvas" class="position-fixed top-0 left-0 w-100 h-100" aria-hidden="true" />
</template>
