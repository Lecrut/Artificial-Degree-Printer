<script setup lang="ts">
// /auth alone is only the frame of the login pages (pages/auth.vue): it leads to logging in.
definePageMeta({ redirect: '/auth/login' })
</script>

<template>
  <div />
</template>
