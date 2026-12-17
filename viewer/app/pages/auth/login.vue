<script setup lang="ts">
import { mdiEmailOutline, mdiLogin } from '@mdi/js'
import type { VForm } from 'vuetify/components'
import { returnPath } from '#shared/utils/authForm'
import { email as emailRule, passwordLength, required } from '~/utils/cloud/rules'
import { labels } from '~/utils/labels'

// The deployed viewer's door (ARCHITECTURE.md §13a): e-mail and password, checked here before Firebase is asked.
const { login } = useAuth()
const route = useRoute()
const form = ref<VForm | null>(null)
const email = ref('')
const password = ref('')
const busy = ref(false)
const error = ref<string | null>(null)

async function submit() {
  error.value = null
  if (!(await form.value?.validate())?.valid) return
  busy.value = true
  try {
    await login(email.value, password.value)
    await navigateTo(returnPath(route.query.to))
  }
  catch (e) {
    error.value = authError(e)
  }
  busy.value = false
}
</script>

<template>
  <AuthCard :icon="mdiLogin" :title="labels.cloud.auth.title" :subtitle="labels.cloud.auth.subtitle">
    <v-form ref="form" class="d-flex flex-column ga-3" @submit.prevent="submit">
      <v-text-field
        v-model="email"
        type="email"
        autocomplete="username"
        :label="labels.cloud.auth.email"
        :rules="[required, emailRule]"
        :prepend-inner-icon="mdiEmailOutline"
        validate-on="blur"
      />
      <AuthPasswordField v-model="password" autocomplete="current-password" :label="labels.cloud.auth.password" :rules="[required, passwordLength]" />
      <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
      <v-btn type="submit" color="primary" variant="flat" block :loading="busy" :prepend-icon="mdiLogin" :text="labels.cloud.auth.login" />
      <v-btn variant="text" block :to="{ path: '/auth/reset', query: email ? { email } : {} }" :text="labels.cloud.auth.forgot" />
    </v-form>
  </AuthCard>
</template>
