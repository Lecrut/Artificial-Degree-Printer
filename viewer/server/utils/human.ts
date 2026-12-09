import { access, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { HumanQuestion, LiveQuestion } from '#shared/types/experiment'
import { acceptedAnswer } from '#shared/utils/human'
import { parseJson } from '#shared/utils/json'
import { liveTask, sandboxOf } from './live'

// The file channel of `adk/core/human.py` in a task's sandbox: the harness writes the question, the viewer the answer.
const stateOf = (task: string, ...parts: string[]) => join(sandboxOf(task), task, 'state', ...parts)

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
  if (!task || !question) return null
  // A pause before any text has no export (`pause.py` makes none): nothing to download or give back, only notes.
  if (question.kind === 'pause') question.exported = await access(stateOf(task, 'export', 'praca.zip')).then(() => true, () => false)
  return { task, question }
}

/** The author's answer; refused when that question is no longer waiting, or the answer is neither one of its options
 *  nor (where the question allows it) the author's own words. */
export async function answerQuestion(task: string, id: string, choice: string): Promise<void> {
  const question = await waiting(task)
  if (!question || question.id !== id) {
    throw createError({ statusCode: 409, statusMessage: 'This question is no longer waiting for an answer' })
  }
  const answer = acceptedAnswer(question, choice)
  if (answer === null) throw createError({ statusCode: 400, statusMessage: 'Choose an option or write an answer' })
  await writeFile(stateOf(task, 'hitl_answer.json'), JSON.stringify({ id, choice: answer }), 'utf-8')
}
