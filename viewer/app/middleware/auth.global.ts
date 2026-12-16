import { PUBLIC_PATHS } from '#shared/utils/authForm'

// The deployed viewer with a login (ARCHITECTURE.md §13a): every page but the login pages waits behind /auth/login.
// Locally there is no login: its pages lead home, except under `nuxt dev`, where they stay open to be looked at.
export default defineNuxtRouteMiddleware((to) => {
  const { required, user } = useAuth()
  const open = PUBLIC_PATHS.includes(to.path)
  if (!required) return open && !import.meta.dev ? navigateTo('/') : undefined
  if (!user.value && !open) return navigateTo({ path: '/auth/login', query: { to: to.fullPath } })
  if (user.value && to.path === '/auth/login') return navigateTo('/')
})
