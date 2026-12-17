<script setup lang="ts">
import { mdiCloudAlertOutline, mdiWifiCheck, mdiWifiOff } from '@mdi/js'
import { gatewayDown } from '~/utils/cloud/session'
import { labels } from '~/utils/labels'

// Offline: a bar that stays until the network is back; then a short "back online". Online but the cloud gateway
// failing (overloaded, restarting): a bar of its own, until a request gets through again.
const online = useOnline()
const offline = ref(false)
const back = ref(false)
watch(online, now => {
  offline.value = !now
  back.value = now
})
const cloudDown = computed(() => online.value && gatewayDown.value)
</script>

<template>
  <v-snackbar v-model="offline" :timeout="-1" color="warning" location="top">
    <v-icon :icon="mdiWifiOff" start />{{ labels.nav.offline }}
  </v-snackbar>
  <v-snackbar v-model="back" :timeout="3000" color="success" location="top">
    <v-icon :icon="mdiWifiCheck" start />{{ labels.nav.online }}
  </v-snackbar>
  <v-snackbar :model-value="cloudDown && !back" :timeout="-1" color="error" location="top">
    <v-icon :icon="mdiCloudAlertOutline" start />{{ labels.nav.gatewayDown }}
  </v-snackbar>
</template>
