import { NAV_PAGES } from '~/utils/nav'

/** The pages of the menu; without a server (deployed, no cloud gateway) it leaves out those that need the harness. */
export function useNavPages() {
  const hasServer = useHasServer()
  return computed(() => NAV_PAGES.filter(page => hasServer || !page.localOnly))
}
