// Kill switch for a service worker left on this domain by an app hosted here before the viewer (ARCHITECTURE.md §13).
// The viewer has no service worker. A browser still running the old one fetches this script when it checks for an
// update, installs it, and it removes itself and its caches and reloads the open tabs, which then come from the server.
self.addEventListener('install', () => self.skipWaiting())
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    await self.registration.unregister()
    await Promise.all((await caches.keys()).map(key => caches.delete(key)))
    for (const client of await self.clients.matchAll({ type: 'window' })) client.navigate(client.url)
  })())
})
