/** The files of a run as a folder tree: folders first, then files, each in path order. */
export interface TreeNode {
  id: string // a file: its path; a folder: `dir:` + its path
  title: string
  children?: TreeNode[]
}

export const FOLDER_PREFIX = 'dir:'

export function fileTree(paths: string[]): TreeNode[] {
  const root: TreeNode = { id: '', title: '', children: [] }
  for (const path of [...paths].sort()) {
    const parts = path.split('/')
    let node = root
    parts.slice(0, -1).forEach((part, i) => {
      const id = `${FOLDER_PREFIX}${parts.slice(0, i + 1).join('/')}`
      let child = node.children!.find(c => c.id === id)
      if (!child) {
        child = { id, title: part, children: [] }
        node.children!.push(child)
      }
      node = child
    })
    node.children!.push({ id: path, title: parts[parts.length - 1]! })
  }
  const order = (nodes: TreeNode[]): TreeNode[] => nodes
    .map(n => (n.children ? { ...n, children: order(n.children) } : n))
    .sort((a, b) => Number(!!b.children) - Number(!!a.children) || a.title.localeCompare(b.title))
  return order(root.children!)
}
