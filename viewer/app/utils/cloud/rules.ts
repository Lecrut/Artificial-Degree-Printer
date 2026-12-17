import { isEmail, longEnough, MIN_PASSWORD } from '#shared/utils/authForm'
import { labels } from '~/utils/labels'

// Field rules of the login pages (§13a): a field breaking one turns red with its message.
const text = labels.cloud.auth.validation

export const required = (value: string | null) => !!value?.trim() || text.required
export const passwordLength = (value: string | null) => longEnough(value ?? '') || text.length(MIN_PASSWORD)
export const email = (value: string | null) => isEmail(value ?? '') || text.email
