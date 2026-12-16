// The deployed viewer with a login (ARCHITECTURE.md §13a): every page waits behind /login. Locally /login leads home.
export default defineNuxtRouteMiddleware((to) => {
  const { required, user } = useAuth()
  if (!required) return to.path === '/login' ? navigateTo('/') : undefined
  if (!user.value && to.path !== '/login') return navigateTo({ path: '/login', query: { to: to.fullPath } })
  if (user.value && to.path === '/login') return navigateTo('/')
})
