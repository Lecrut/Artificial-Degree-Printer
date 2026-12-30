import { ablationOf } from '#shared/utils/ablation'
import { groupOf, OWN_GROUP, type RunVariant } from '#shared/utils/taskGroups'
import { labels } from './labels'

/** A task group as the author calls it: `01 · Q-learning, kółko i krzyżyk`, or the own theses. */
export function groupLabel(key: string): string {
  if (key === OWN_GROUP) return labels.history.own
  return labels.launch.tasks[String(Number(key.slice(0, 2)))] ?? key
}

export function variantLabel(variant: RunVariant): string {
  return variant === 'ordinary' ? labels.history.ordinary : labels.launch.ablation.variants[variant] ?? variant
}

/** A run under the heading of its group: the variant and its number, or the day and topic of an own thesis. */
export function runLabelInGroup(task: string): string {
  const ablation = ablationOf(task)
  if (ablation) return labels.launch.ablation.chip(variantLabel(ablation.variant), ablation.repeat)
  return groupOf(task) === OWN_GROUP ? `${task.slice(0, 10)} · ${task.slice(11).replaceAll('-', ' ')}` : labels.history.ordinary
}
