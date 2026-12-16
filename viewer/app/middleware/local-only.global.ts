import { LOCAL_ONLY } from '~/utils/nav'

// Without a server (the deployed viewer with no cloud gateway) there is no live view and no launching:
// their addresses lead to the history.
export default defineNuxtRouteMiddleware((to) => {
  if (!useHasServer() && LOCAL_ONLY.some(path => to.path.startsWith(path))) return navigateTo('/')
})
