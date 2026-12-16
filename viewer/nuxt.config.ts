// ADK Viewer: reads harness runs (git history, results on disk, a running sandbox). See ARCHITECTURE.md.
export default defineNuxtConfig({
  compatibilityDate: '2026-11-01',
  ssr: false,
  devtools: { enabled: false },
  modules: ['vuetify-nuxt-module', '@nuxt/eslint'],
  vuetify: {
    vuetifyOptions: './vuetify.config.ts',
  },
  devServer: { host: '127.0.0.1', port: 3100 },
  // Pages load lazily, so Vite's startup scan misses their deps and finds them on the first visit,
  // re-optimizes and reloads the whole app. Listing them here pre-bundles them at startup.
  vite: {
    optimizeDeps: {
      include: ['@mdi/js', 'cytoscape', 'echarts/core', 'echarts/charts', 'echarts/components', 'echarts/renderers', 'vue-echarts', 'markdown-it'],
    },
  },
  typescript: { strict: true },
  // NUXT_PUBLIC_DEPLOYED=true at `nuxt generate` builds the deployed viewer (§13): history from the snapshot, no live view.
  // With NUXT_PUBLIC_FIREBASE_* it asks for a login, with NUXT_PUBLIC_GATEWAY it reaches the cloud VM (§13a).
  runtimeConfig: { public: { deployed: false, gateway: '', firebase: { apiKey: '', authDomain: '', projectId: '' } } },
  app: {
    head: {
      title: 'ADK Viewer',
      htmlAttrs: { lang: 'pl' },
      link: [{ rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }],
    },
  },
})
