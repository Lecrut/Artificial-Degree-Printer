import { setAuth } from '~/utils/cloud/session'

// The deployed viewer with a Firebase project (ARCHITECTURE.md §13a) asks for a login; locally this does nothing.
// It waits for Firebase to restore a saved login, so the route middleware already knows who is there.
export default defineNuxtPlugin(async () => {
  const config = useRuntimeConfig().public
  if (!config.deployed || !config.firebase.apiKey) return
  const [{ initializeApp }, { getAuth, onAuthStateChanged }] = await Promise.all([import('firebase/app'), import('firebase/auth')])
  const auth = getAuth(initializeApp({ ...config.firebase }))
  setAuth(auth)
  const user = useState<string | null>('auth-user', () => null)
  await new Promise<void>(resolve => onAuthStateChanged(auth, (signed) => {
    user.value = signed?.email ?? null
    resolve()
  }))
})
