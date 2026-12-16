<script setup lang="ts">
import { mdiCheckCircleOutline, mdiLinkVariantOff, mdiLockReset } from '@mdi/js'
import type { VForm } from 'vuetify/components'
import { passwordLength, required } from '~/utils/cloud/rules'
import { labels } from '~/utils/labels'

// Where the reset link of the e-mail leads (§13a): the new password, twice, then back to logging in.
const { step, email, gaps, error, busy, save } = useNewPassword()
const text = labels.cloud.auth.newPassword
const form = ref<VForm | null>(null)
const password = ref('')
const repeat = ref('')
const same = (value: string | null) => value === password.value || labels.cloud.auth.validation.same

async function submit() {
  if ((await form.value?.validate())?.valid) await save(password.value)
}
</script>

<template>
  <AuthCard v-if="step === 'checking'" :icon="mdiLockReset" :title="text.title">
    <div class="d-flex align-center ga-3"><v-progress-circular indeterminate size="20" width="2" />{{ text.checking }}</div>
  </AuthCard>
  <AuthCard v-else-if="step === 'invalid'" :icon="mdiLinkVariantOff" :title="text.invalidTitle">
    <span class="text-body-1">{{ text.invalid }}</span>
    <v-btn color="primary" variant="flat" block to="/auth/reset" :text="text.requestNew" />
    <v-btn variant="text" block to="/auth/login" :text="labels.cloud.auth.backToLogin" />
  </AuthCard>
  <AuthCard v-else-if="step === 'done'" :icon="mdiCheckCircleOutline" :title="text.doneTitle">
    <span class="text-body-1">{{ text.done }}</span>
    <v-btn color="primary" variant="flat" block to="/auth/login" :text="labels.cloud.auth.login" />
  </AuthCard>
  <AuthCard v-else :icon="mdiLockReset" :title="text.title" :subtitle="text.subtitle(email)">
    <v-form ref="form" class="d-flex flex-column ga-3" @submit.prevent="submit">
      <!-- the account's e-mail, hidden: a password manager saves the new password under it -->
      <input type="email" autocomplete="username" :value="email" hidden readonly>
      <AuthPasswordField v-model="password" autocomplete="new-password" :label="text.password" :rules="[required, passwordLength]" :error-messages="gaps" @update:model-value="gaps = null" />
      <AuthPasswordField v-model="repeat" autocomplete="new-password" :label="text.repeat" :rules="[required, same]" />
      <v-alert v-if="error" type="error" variant="tonal" density="compact" :text="error" />
      <v-btn type="submit" color="primary" variant="flat" block :loading="busy" :prepend-icon="mdiLockReset" :text="text.save" />
    </v-form>
  </AuthCard>
</template>
