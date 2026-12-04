import { readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { HumanQuestion, LiveQuestion } from '#shared/types/experiment'
import { parseJson } from '#shared/utils/json'
import { liveTask, sandboxOf } from './live'

// The file channel of `adk/core/human.py` in a task's sandbox: the harness writes the question, the viewer the answer.
const stateOf = (task: string, file: string) => join(sandboxOf(task), task, 'state', file)

async function readJson<T>(path: string): Promise<T | null> {
  return parseJson<T>(await readFile(path, 'utf-8').catch(() => null))
}

async function waiting(task: string): Promise<HumanQuestion | null> {
  const question = await readJson<HumanQuestion>(stateOf(task, 'hitl_question.json'))
  const answer = await readJson<{ id?: string }>(stateOf(task, 'hitl_answer.json'))
  return question && answer?.id !== question.id ? question : null
}

/** The question the live run waits on, or null: none asked, or already answered and not yet picked up. */
export async function liveQuestion(): Promise<LiveQuestion | null> {
  const task = await liveTask()
  const question = task ? await waiting(task) : null
  return task && question ? { task, question } : null
}

/** The author's choice; refused when that question is no longer waiting or the choice is not one of its options. */
export async function answerQuestion(task: string, id: string, choice: string): Promise<void> {
  const question = await waiting(task)
  if (!question || question.id !== id || !question.options.includes(choice)) {
    throw createError({ statusCode: 409, statusMessage: 'This question is no longer waiting for an answer' })
  }
  await writeFile(stateOf(task, 'hitl_answer.json'), JSON.stringify({ id, choice }), 'utf-8')
}
