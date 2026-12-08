import type { Hypergraph } from '../types/hypergraph'
import type { SourceKind } from '../types/run'

export type ProjectFileGroup = 'modules' | 'tests'

export interface ProjectFile {
  path: string // relative to the project's code, as in the hypergraph
  group: ProjectFileGroup
  state: string // the vertex state in H: stub, impl, verified, failed, stale…
  entry: boolean // the experiment's entrypoint module
}

const GROUP: Record<string, ProjectFileGroup> = { code: 'modules', entry: 'modules', test: 'tests' }

/** The planned code files of a run (modules, then tests), in path order, with their state in the hypergraph. */
export function projectFiles(hypergraph: Hypergraph | null): ProjectFile[] {
  const files: ProjectFile[] = []
  for (const [path, vertex] of Object.entries(hypergraph?.vertices ?? {})) {
    const group = GROUP[vertex.kind]
    if (group) files.push({ path, group, state: vertex.state, entry: vertex.kind === 'entry' })
    for (const helper of vertex.files ?? []) {
      if (group && helper !== path) files.push({ path: helper, group, state: vertex.state, entry: false })
    }
  }
  return files.sort((a, b) => (a.group === b.group ? a.path.localeCompare(b.path) : a.group === 'modules' ? -1 : 1))
}

/** Where the project's code lives inside a run folder (ARCHITECTURE.md §4): the sandbox workspace, or `code/`. */
export function codeDir(source: SourceKind): string {
  return source === 'live' ? 'workspace' : 'code'
}

/**
 * A skeleton the harness wrote from the plan: function bodies are `...` or `raise NotImplementedError`, and nothing
 * returns a value yet. A module of constants only (the parameters) is no skeleton.
 */
export function isSkeleton(source: string): boolean {
  const placeholders = /^\s+(\.\.\.|raise NotImplementedError\b.*)$/m.test(source)
  return placeholders && !/^\s+return\b/m.test(source)
}
