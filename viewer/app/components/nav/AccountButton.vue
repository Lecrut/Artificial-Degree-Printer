<script setup lang="ts">
import { mdiAccountCircle, mdiAccountCircleOutline, mdiLogout } from '@mdi/js'
import { labels } from '~/utils/labels'

// Who is signed in to the deployed viewer, and the way out (ARCHITECTURE.md §13a); nothing locally.
// The last thing in the app bar, at the top right, in the app's green.
const { required, user, logout } = useAuth()
</script>

<template>
  <v-menu v-if="required && user">
    <template #activator="{ props }">
      <v-btn v-bind="props" :icon="mdiAccountCircle" color="primary" :title="user" class="me-2" />
    </template>
    <v-list density="comfortable">
      <v-list-item :title="user" :prepend-icon="mdiAccountCircleOutline" />
      <v-list-item :title="labels.cloud.auth.logout" :prepend-icon="mdiLogout" @click="logout" />
    </v-list>
  </v-menu>
</template>
