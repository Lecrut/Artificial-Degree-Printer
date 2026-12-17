import { launchProviders } from '#shared/utils/launch'
import { labels } from '~/utils/labels'

/** The model providers to offer: on the deployed viewer (the cloud machine, §13a) only the proxy and Gemini.
 *  `fallback`: the default, and what a run made with a provider not offered here continues with. */
export function useProviders() {
  const allowed = launchProviders(!!useRuntimeConfig().public.deployed)
  return { allowed, fallback: allowed[0]!, items: allowed.map(value => ({ value, title: labels.launch.providers[value] })) }
}
