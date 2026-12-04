/** The kind of document, as `main.py` reads it (`template_manager.parse_template_flag`). */
export type ExperimentDocument = 'inzynierska' | 'magisterska' | 'paper'

/** An own thesis started from the launch panel: `adk/workspace/experiments/<name>/experiment.json`. */
export interface OwnThesis {
  name: string
  title: string
  topic: string
  document: ExperimentDocument
}

/** A benchmark topic offered as an example (`main.py --list-examples`). */
export interface ExperimentExample {
  task_id: string
  title: string
  topic: string
  document: ExperimentDocument
}

/** The question a running task waits on (`state/hitl_question.json`, written by `adk/core/human.py`). */
export interface HumanQuestion {
  id: string
  asked_by: string
  question: string
  options: string[]
  asked_at: string
}

/** One question to the author and the answer, from the run's events (`HUMAN_ASKED` / `HUMAN_ANSWERED`). */
export interface HumanExchange {
  id: string
  askedBy: string
  question: string
  options: string[]
  askedAt: string
  /** null while the run still waits (or it was stopped before an answer). */
  choice: string | null
  answeredAt: string | null
}

/** The question of the live run, with the task it belongs to (`/api/live/question`). */
export interface LiveQuestion {
  task: string
  question: HumanQuestion
}
