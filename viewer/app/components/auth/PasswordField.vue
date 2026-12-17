<script setup lang="ts">
import { mdiEyeOffOutline, mdiEyeOutline, mdiLockOutline } from '@mdi/js'
import { labels } from '~/utils/labels'

// A password field of the login pages: hidden until the eye shows it; `autocomplete` tells a password manager
// whether it is the current password or a new one.
defineProps<{ label: string, autocomplete: 'current-password' | 'new-password', rules?: ((v: string | null) => true | string)[], errorMessages?: string | null }>()
const model = defineModel<string>({ required: true })
const shown = ref(false)
</script>

<template>
  <v-text-field
    v-model="model"
    :type="shown ? 'text' : 'password'"
    :autocomplete="autocomplete"
    :label="label"
    :rules="rules"
    :error-messages="errorMessages ?? undefined"
    :prepend-inner-icon="mdiLockOutline"
    :append-inner-icon="shown ? mdiEyeOffOutline : mdiEyeOutline"
    :aria-label="labels.cloud.auth.showPassword"
    validate-on="blur"
    @click:append-inner="shown = !shown"
  />
</template>
