/** The kind of document, as `main.py` reads it (`template_manager.parse_template_flag`). */
export type ExperimentDocument = 'inzynierska' | 'magisterska' | 'paper'

/** The language the thesis is written in, as `adk/core/language.py` reads it. */
export type ExperimentLanguage = 'pl' | 'en'

/** An own thesis started from the launch panel: `adk/workspace/experiments/<name>/experiment.json`. */
export interface OwnThesis {
  name: string
  title: string
  topic: string
  document: ExperimentDocument
  language: ExperimentLanguage
  /** The author's own project dropped or cloned before the start (`adk/workspace/intake/<id>`), copied to `<name>/input`. */
  intake?: string | null
  /** Folders of that project the author left out (`exclude` of `experiment.json`); the audit suggests the ones that look like noise. */
  exclude: string[]
  /** What the author said the other folders are (`marks` of `experiment.json`); the nearest marked folder decides, unmarked is the project. */
  marks: Record<string, IntakeMark>
  /** The LaTeX thesis of that project the author said is theirs to continue (`author_thesis` of `experiment.json`, a
   * path from `IntakeReport.theses`); none chosen, none continued: a project may hold others (a run's output). */
  authorThesis?: string | null
}

/** A folder of the author's project, for the choice of what goes into the thesis (`adk/benchmarks/intake_folders.py`). */
export type IntakeFolderSign = 'gitignored' | 'copy' | 'many_files' | 'big'
/** What a folder is for the thesis: its code, results already measured (analysed, never measured again), outputs of earlier runs, or left out. */
export type IntakeMark = 'project' | 'results' | 'earlier_run'
export type IntakeRole = IntakeMark | 'skip'
export interface IntakeFolder {
  path: string
  files: number
  bytes: number
  reasons: IntakeFolderSign[]
  role: IntakeRole // what it looks like; the author corrects it
  excluded: boolean // left out in the audit that produced this report
  needed_by: string[] // kept modules that import something only this folder provides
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
  /** Data files that are the project's own measurements, with their shape (columns and rows, keys). */
  results: { file: string, shape: string }[]
  /** The folders with a sign of noise and the project's top folders, the suspicious ones first. */
  folders?: IntakeFolder[]
  /** The LaTeX theses found in the files (a `.tex` with chapters), from the root down: the author says which one is theirs. */
  theses?: IntakeThesis[]
}

export interface IntakeThesis {
  path: string
  files: string[]
  language: 'pl' | 'en'
  chapters: { title: string, words: number, sections: { title: string, words: number }[] }[]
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
