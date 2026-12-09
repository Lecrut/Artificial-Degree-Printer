/** The kind of document, as `main.py` reads it (`template_manager.parse_template_flag`). */
export type ExperimentDocument = 'inzynierska' | 'magisterska' | 'paper'

/** An own thesis started from the launch panel: `adk/workspace/experiments/<name>/experiment.json`. */
export interface OwnThesis {
  name: string
  title: string
  topic: string
  document: ExperimentDocument
  /** The author's own project dropped or cloned before the start (`adk/workspace/intake/<id>`), copied to `<name>/input`. */
  intake?: string | null
}

/** The audit of the author's project (`adk/benchmarks/intake.py`): a report, nothing is installed. */
export interface IntakeReport {
  files: Record<'code' | 'tests' | 'config' | 'data' | 'notes' | 'unreadable' | 'other', string[]>
  skipped: { path: string, why: 'secret' | 'too_large' | 'too_many' | 'unsafe_path' }[]
  imports: string[]
  missing_imports: string[]
  declared: string[]
  missing_declared: string[]
  syntax_errors: { file: string, line: number | null, message: string }[]
  entrypoints: string[]
}

/** A project taken in: its id (goes with the launch), where it came from, and its audit. */
export interface Intake {
  id: string
  source: string
  report: IntakeReport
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
  /** Markdown: what the author is asked to judge (a promotor gate shows the plan, the interfaces, the thesis). */
  details?: string
  /** The author may answer in their own words beside the options (the options are a proposal). */
  free_text?: boolean
  /** Several options may be ticked (metrics, figures — things that go together); the answer joins them (`MULTI_SEPARATOR`). */
  multiple?: boolean
  /** `pause`: „Eksportuj i wstrzymaj” — the thesis to download, the author's edited LaTeX to drop, notes (`adk/orchestration/run/pause.py`). */
  kind?: 'pause'
  /** A pause with the thesis exported (`state/export/praca.zip`), set by the viewer; false before any text. */
  exported?: boolean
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
