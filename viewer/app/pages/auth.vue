<script setup lang="ts">
import { AUTH_FRAME } from '~/composables/useBackdrop'

// The login pages (§13a: /auth/login, /auth/reset, /auth/action) share one moving backdrop, so it keeps running between them.
const frame = ref<HTMLElement | undefined>()
provide(AUTH_FRAME, frame)
</script>

<template>
  <div>
    <AuthBackdrop :frame="frame" />
    <NuxtPage />
  </div>
</template>
