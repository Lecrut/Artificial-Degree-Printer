<script setup lang="ts">
import { mdiEmailOutline, mdiLockOutline, mdiLogin } from '@mdi/js'
import { labels } from '~/utils/labels'

// The deployed viewer's door (ARCHITECTURE.md §13a): e-mail and password; a forgotten password gets a reset link.
const { login, reset } = useAuth()
const route = useRoute()
const email = ref('')
const password = ref('')
const busy = ref(false)
const error = ref<string | null>(null)
const sent = ref(false)
// back where the author was headed: an address inside this site only
const next = computed(() => {
  const to = String(route.query.to ?? '/')
  return to.startsWith('/') && !to.startsWith('//') ? to : '/'
})

async function submit() {
  busy.value = true
  error.value = null
  try {
    await login(email.value, password.value)
    await navigateTo(next.value)
  }
  catch (e) {
    error.value = authError(e)
  }
  busy.value = false
}

async function forgot() {
  sent.value = false
  error.value = email.value.trim() ? null : labels.cloud.auth.emailFirst
  if (error.value) return
  await reset(email.value).then(() => { sent.value = true }, (e) => { error.value = authError(e) })
}
</script>

<template>
  <div class="d-flex justify-center py-12">
    <v-card width="420" :title="labels.cloud.auth.title" :subtitle="labels.cloud.auth.subtitle">
      <v-card-text>
        <v-form class="d-flex flex-column ga-3" @submit.prevent="submit">
          <v-text-field v-model="email" type="email" autocomplete="username" :label="labels.cloud.auth.email" :prepend-inner-icon="mdiEmailOutline" />
          <v-text-field v-model="password" type="password" autocomplete="current-password" :label="labels.cloud.auth.password" :prepend-inner-icon="mdiLockOutline" />
          <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
          <v-alert v-if="sent" type="success" variant="tonal" density="compact" :text="labels.cloud.auth.resetSent" />
          <v-btn type="submit" color="primary" variant="flat" block :loading="busy" :prepend-icon="mdiLogin" :text="labels.cloud.auth.login" />
          <v-btn variant="text" block :text="labels.cloud.auth.forgot" @click="forgot" />
        </v-form>
      </v-card-text>
    </v-card>
  </div>
</template>
