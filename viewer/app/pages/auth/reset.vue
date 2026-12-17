<script setup lang="ts">
import { mdiEmailCheckOutline, mdiEmailOutline, mdiLockReset, mdiSend } from '@mdi/js'
import type { VForm } from 'vuetify/components'
import { email as emailRule, required } from '~/utils/cloud/rules'
import { labels } from '~/utils/labels'

// A forgotten password (§13a): the e-mail of the account, then word that the link is on its way. Firebase answers
// the same for an unknown address, so the page cannot tell who has an account.
const { sendReset } = useAuth()
const route = useRoute()
const text = labels.cloud.auth.reset
const form = ref<VForm | null>(null)
const email = ref(typeof route.query.email === 'string' ? route.query.email : '')
const busy = ref(false)
const error = ref<string | null>(null)
const sent = ref(false)

async function submit() {
  error.value = null
  if (!(await form.value?.validate())?.valid) return
  busy.value = true
  try {
    await sendReset(email.value)
    sent.value = true
  }
  catch (e) {
    error.value = authError(e)
  }
  busy.value = false
}
</script>

<template>
  <AuthCard v-if="sent" :icon="mdiEmailCheckOutline" :title="text.sentTitle">
    <span class="text-body-1">{{ text.sent(email.trim()) }}</span>
    <v-btn color="primary" variant="tonal" block to="/auth/login" :text="labels.cloud.auth.backToLogin" />
  </AuthCard>
  <AuthCard v-else :icon="mdiLockReset" :title="text.title" :subtitle="text.subtitle">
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
      <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
      <v-btn type="submit" color="primary" variant="flat" block :loading="busy" :prepend-icon="mdiSend" :text="text.send" />
      <v-btn variant="text" block to="/auth/login" :text="labels.cloud.auth.backToLogin" />
    </v-form>
  </AuthCard>
</template>
