import { resetCode } from '#shared/utils/authForm'

type Step = 'checking' | 'form' | 'done' | 'invalid'

/**
 * The page a reset link opens (§13a; Firebase console → Authentication → Templates → Password reset → action URL):
 * the link is checked first (whose account, still valid?), then the new password is set. `gaps`: what the password
 * policy still misses, shown on the field instead of a refusal from Firebase.
 */
export function useNewPassword() {
  const { emailOf, passwordGaps, setPassword } = useAuth()
  const code = resetCode(useRoute().query)
  const step = ref<Step>(code ? 'checking' : 'invalid')
  const email = ref('')
  const gaps = ref<string | null>(null)
  const error = ref<string | null>(null)
  const busy = ref(false)

  onMounted(async () => {
    if (!code) return
    await emailOf(code).then((found) => {
      email.value = found
      step.value = 'form'
    }, () => {
      step.value = 'invalid'
    })
  })

  async function save(password: string) {
    if (!code) return
    error.value = null
    busy.value = true
    gaps.value = await passwordGaps(password)
    if (!gaps.value) {
      await setPassword(code, password).then(() => {
        step.value = 'done'
      }, (e) => {
        error.value = authError(e)
      })
    }
    busy.value = false
  }

  return { step, email, gaps, error, busy, save }
}
