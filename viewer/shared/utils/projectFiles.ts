import type { Hypergraph } from '../types/hypergraph'
import type { SourceKind } from '../types/run'

/** `own`: the author's code the plan leaves alone (`adk/hypergraph/existing.py`), shown apart and only on request. */
export type ProjectFileGroup = 'modules' | 'tests' | 'own'

export interface ProjectFile {
  path: string // relative to the project's code, as in the hypergraph
  group: ProjectFileGroup
  state: string // the vertex state in H: stub, impl, verified, failed, stale…
  entry: boolean // the experiment's entrypoint module
  /** The author's file the auditor read (`adk/orchestration/planning/author_files.py`): what it is, and what it holds. */
  role?: string
  summary?: string
  count: number // files the item stands for: a folder of many files of one kind is `folder/*.ext`
}

/** `folder/*.ext`: many files of the author's as one item, not a file that can be opened. */
export const isFolderItem = (path: string): boolean => path.includes('*')

const GROUP: Record<string, ProjectFileGroup> = { code: 'modules', entry: 'modules', test: 'tests' }

const ORDER: Record<ProjectFileGroup, number> = { modules: 0, tests: 1, own: 2 }

/** The files of a run (planned modules, tests, then the author's own: their code and the files the auditor read), in path order, with their state in the hypergraph. */
export function projectFiles(hypergraph: Hypergraph | null): ProjectFile[] {
  const files: ProjectFile[] = []
  for (const [path, vertex] of Object.entries(hypergraph?.vertices ?? {})) {
    const spec = hypergraph?.edges[`I:${path}`]?.spec
    const own = spec?.existing === true
    const group = own ? 'own' : GROUP[vertex.kind]
    if (group) {
      files.push({
        path, group, state: vertex.state, entry: vertex.kind === 'entry', count: Number(spec?.count) || 1,
        ...(own && typeof spec?.role === 'string' ? { role: spec.role } : {}),
        ...(own && vertex.description ? { summary: vertex.description } : {}),
      })
    }
    for (const helper of vertex.files ?? []) {
      if (group && helper !== path) files.push({ path: helper, group, state: vertex.state, entry: false, count: 1 })
    }
  }
  return files.sort((a, b) => (a.group === b.group ? a.path.localeCompare(b.path) : ORDER[a.group] - ORDER[b.group]))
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
