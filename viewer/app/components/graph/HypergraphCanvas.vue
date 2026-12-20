<script setup lang="ts">
import { mdiFitToScreenOutline } from '@mdi/js'
import type { GraphElements } from '#shared/utils/graph'
import { labels } from '~/utils/labels'

const props = defineProps<{ elements: GraphElements, files: boolean, order: boolean, own: boolean }>()
const selected = defineModel<string | null>({ default: null })

const container = ref<HTMLElement | null>(null)
// Files (extra nodes) and the order links between bags are hidden by default to keep the graph readable.
// The author's own code (a repository: hundreds of modules) can be left out, with every link that touches it.
const shown = computed<GraphElements>(() => {
  const nodes = props.elements.nodes.filter(n => (props.files || n.group !== 'helper') && (props.own || !n.own))
  const ids = new Set(nodes.map(n => n.id))
  const links = props.elements.links.filter(l => ids.has(l.source) && ids.has(l.target) && (l.group === 'member' || (l.group === 'order' ? props.order : props.files)))
  return { nodes, links }
})
const { fit } = useCytoscape(container, shown, selected)
</script>

<template>
  <v-sheet height="640" rounded="xl" color="background" border class="position-relative">
    <div ref="container" class="fill-height w-100" />
    <v-btn
      :icon="mdiFitToScreenOutline"
      :title="labels.graph.fit"
      size="small"
      variant="tonal"
      class="position-absolute top-0 right-0 ma-3"
      @click="fit"
    />
  </v-sheet>
</template>
