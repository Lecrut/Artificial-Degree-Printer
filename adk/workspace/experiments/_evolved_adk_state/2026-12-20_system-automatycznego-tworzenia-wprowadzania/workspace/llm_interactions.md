# Ślad Decyzji i Promptów LLM – [2026-12-20_system-automatycznego-tworzenia-wprowadzania] System automatycznego tworzenia i wprowadzania zmian do projektów, prac dyplomowych oraz artykułów naukowych z dziedziny informatyki

- **Domena:** Eksperyment
- **Dostawca LLM:** `CABBAGE` (Modele: LRM=`qwen4:35b`, SML=`qwen4:35b`)
- **Liczba zapytań LLM:** 40 (w tym zapytań sieciowych API: 40)
- **Łączny czas inferencji:** 49.52 s (49522.9 ms)

Dokument zawiera pełny zapis wszystkich zapytań skierowanych do modeli LLM w trakcie realizacji zadania benchmarkowego,
w tym dokładne prompty systemowe, przekazane dane (JSON payload), podjęte decyzje i surowe odpowiedzi modeli.

---

## 📋 Tabela Podsumowująca Podjęte Decyzje

| Krok | Agent | Warstwa Architektury | Model (Tier) | Czas | Podjęta Decyzja / Działanie |
|:---:|:---|:---|:---|:---:|:---|
| 1 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1127 ms | A markdown file containing four coding behavior principles (think before coding, simplicity first, s |
| 2 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1435 ms | A GitHub Actions workflow that automatically builds and deploys the viewer application to Firebase H |
| 3 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1162 ms | A markdown file containing 'Andrej Karpathy Coding Guidelines' that instructs coding agents to follo |
| 4 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1022 ms | A set of coding guidelines for an AI coding assistant (Claude), covering behavioral principles such  |
| 5 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1713 ms | An internal navigation map (66 KB) for AI agents working on this codebase, written in Polish, provid |
| 6 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1247 ms | A system prompt (instructions for a language model acting as a Python coding agent) for the Artifici |
| 7 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1400 ms | System prompt for the `seed_tester` QA agent in the Artificial-Degree-Printer project, instructing i |
| 8 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1388 ms | System prompt for the `seed_writer` agent (Layer 2 — building domain) that instructs an LLM to write |
| 9 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1426 ms | System prompt for the 'Evolution Architect' agent within the Artificial-Degree-Printer harness, defi |
| 10 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1369 ms | A system prompt for an LLM-based 'Prompt Consolidator' agent in the evolution domain, instructing a  |
| 11 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1302 ms | A system prompt for an author feedback triage agent (Layer 3, verification domain) that classifies t |
| 12 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1152 ms | A system prompt for an LLM agent that verifies whether a thesis author's revision request has been c |
| 13 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1263 ms | A system prompt for a code auditor agent that inspects Python modules after they pass unit tests and |
| 14 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1228 ms | A system prompt for the 'implementation auditor' agent in a neuro-symbolic harness, instructing an L |
| 15 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1313 ms | Instructions for the redteam_critic_guard agent, an adversarial examiner that cross-checks the thesi |
| 16 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1197 ms | A system prompt for a 'thesis reviewer' agent that acts as a supervisor reading a completed thesis ( |
| 17 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1302 ms | This is the README file for the en_US Hunspell dictionary, describing the SCOWL-derived English spel |
| 18 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1061 ms | A human-readable README file in English for the Polish (pl_PL) dictionary resources, describing the  |
| 19 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1047 ms | A JSON configuration file that registers three seed agents (seed_coder, seed_tester, seed_writer), e |
| 20 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1010 ms | A JSON state file holding an "events" key initialized to an empty list, intended to accumulate evolu |
| 21 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 986 ms | A JSON file holding a single key `failures` initialized to an empty list, intended to accumulate fai |
| 22 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1138 ms | A JSON state file tracking human-in-the-loop (HITL) gate status, with keys `active` (boolean), `curr |
| 23 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1029 ms | An empty JSON list (3 bytes, no elements) that serves as the on-disk task queue for a run; it is rea |
| 24 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1152 ms | A run-state artifact recording the outcome of a verification pass; currently shows a passing status  |
| 25 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1464 ms | A LaTeX source file implementing an IEEE conference paper template for a paper titled 'Autonomous Ne |
| 26 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1500 ms | A LaTeX thesis template file targeting the Łódź University of Technology (Politechnika Łódzka) forma |
| 27 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 978 ms | A two-row CSV of experiment outcomes comparing a 'baseline' and a 'proposed' method over 500 episode |
| 28 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1140 ms | A compiled Markdown report summarising a Tic-Tac-Toe Q-Learning evaluation, stating experimental par |
| 29 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1095 ms | A short Markdown report describing a Tic-Tac-Toe Q-Learning evaluation, containing placeholder refer |
| 30 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1303 ms | A Polish-language architectural specification document for the ADK (Neuro-Symbolic Harness) system,  |
| 31 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1462 ms | A Markdown README in Polish that serves as an index for a cluster of four scientific paper summaries |
| 32 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1212 ms | A Markdown dossier summarizing a 2026 preprint on 'AnCoder', which applies AST-based hierarchical an |
| 33 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1224 ms | A Markdown dossier summarizing a 2026 arXiv paper on Constrained Diffusion for Code (CDC), written m |
| 34 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1395 ms | A dossier summarizing the 2025 ICLR paper 'DiffuCoder' on masked diffusion models for code generatio |
| 35 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1244 ms | A Markdown dossier for a scientific paper ('TreeDiff' on AST-guided code diffusion), written largely |
| 36 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 812 ms | A Polish-language README that introduces a cluster of scientific papers on infinite-context and nove |
| 37 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1367 ms | A Polish-language dossier/summary of the Titans paper (Behrouz et al., 2025) covering its core thesi |
| 38 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1309 ms | A Markdown dossier summarising the 2024 Mamba-2 / Structured State Space Duality paper by Dao and Gu |
| 39 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1244 ms | A Markdown dossier (in Polish) summarizing the DeepSeek 2025 paper on Native Sparse Attention (NSA), |
| 40 | `implementation_auditor` | Warstwa 3 (Weryfikacja / Bramki Jakości) | qwen4:35b (LRM) | 1304 ms | A Markdown dossier summarizing the Google 2024 Infini-attention paper (arXiv:2404.07143), covering i |

---

## 🔍 Szczegółowy Zapis Promptów i Odpowiedzi Krok po Kroku

### Krok 1: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1127.2 ms
- **Kluczowa decyzja:** **A markdown file containing four coding behavior principles (think before coding, simplicity first, s**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7187 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": ".agents/rules/karpathy-guidelines.md",
  "card": {
    "files": 1,
    "sample": [
      ".agents/rules/karpathy-guidelines.md"
    ],
    "bytes": 2080,
    "shape": "",
    "read_by": []
  },
  "source": "# Andrej Karpathy Coding Guidelines\n\nFollow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.\n\n---\n\n## 1. Think Before Coding\n- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.\n- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.\n- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.\n\n---\n\n## 2. Simplicity First\n- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.\n- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.\n- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.\n\n---\n\n## 3. Surgical Changes\n- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.\n- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.\n- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.\n\n---\n\n## 4. Goal-Driven Execution\n- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).\n- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.\n- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A markdown file containing four coding behavior principles (think before coding, simplicity first, surgical changes, goal-driven execution) intended to guide an AI agent or developer across all coding, refactoring, and debugging tasks in the repository. No Python module reads or references it."
}
```

</details>

---

### Krok 2: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1434.8 ms
- **Kluczowa decyzja:** **A GitHub Actions workflow that automatically builds and deploys the viewer application to Firebase H**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8178 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": ".github/workflows/deploy-viewer.yml",
  "card": {
    "files": 1,
    "sample": [
      ".github/workflows/deploy-viewer.yml"
    ],
    "bytes": 3430,
    "shape": "",
    "read_by": []
  },
  "source": "# The deployed viewer (viewer/ARCHITECTURE.md §13) rebuilt after every push: the history of `main` and `cloud-runs`\n# (runs on the cloud VM) packed into the snapshot and sent to Firebase Hosting — no manual `bun run deploy`.\n# Repository settings → Secrets and variables → Actions:\n#   secret   FIREBASE_SERVICE_ACCOUNT  JSON key of a service account with the \"Firebase Hosting Admin\" role\n#   optional (variable or secret): FIREBASE_CONFIG — the web app's firebaseConfig pasted whole, turns the login on;\n#            GATEWAY_URL — the cloud VM (§13a)\nname: Deploy viewer\n\non:\n  push:\n    branches: [main, cloud-runs]\n  workflow_dispatch:\n\nconcurrency:\n  group: deploy-viewer\n  cancel-in-progress: true\n\njobs:\n  deploy:\n    runs-on: ubuntu-latest\n    timeout-minutes: 40\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          ref: main\n          fetch-depth: 0\n          lfs: true\n      - name: Fetch the cloud runs\n        run: git fetch origin cloud-runs:refs/remotes/origin/cloud-runs || echo \"no cloud-runs branch yet\"\n      - uses: oven-sh/setup-bun@v2\n        with:\n          bun-version: 1.4.5\n      # a commit never changes: runs packed by an earlier deploy are not read again\n      - uses: actions/cache@v4\n        with:\n          path: viewer/.snapshot\n          key: snapshot-${{ github.run_id }}\n          restore-keys: snapshot-\n      - name: Install\n        working-directory: viewer\n        run: bun install --frozen-lockfile\n      - name: Snapshot\n        working-directory: viewer\n        env:\n          ADK_HISTORY_REFS: HEAD origin/cloud-runs\n        run: |\n          bun run dev > dev.log 2>&1 &\n          for _ in $(seq 60); do curl -fs -o /dev/null http://127.0.0.1:3100/api/history && break; sleep 5; done\n          bun run snapshot || { cat dev.log; exit 1; }\n      - name: Generate and deploy\n        working-directory: viewer\n        env:\n          FIREBASE_CONFIG: ${{ vars.FIREBASE_CONFIG || secrets.FIREBASE_CONFIG }}\n          NUXT_PUBLIC_GATEWAY: ${{ vars.GATEWAY_URL || secrets.GATEWAY_URL }}\n          SERVICE_ACCOUNT: ${{ secrets.FIREBASE_SERVICE_ACCOUNT }}\n          GOOGLE_APPLICATION_CREDENTIALS: ${{ runner.temp }}/firebase-sa.json\n        run: |\n          printf '%s' \"$SERVICE_ACCOUNT\" > \"$GOOGLE_APPLICATION_CREDENTIALS\"\n          export FIREBASE_PROJECT_ID=\"$(jq -r .project_id \"$GOOGLE_APPLICATION_CREDENTIALS\")\"\n          # FIREBASE_CONFIG: the web app's `firebaseConfig` as the console shows it (JS or JSON), pasted whole; it goes\n          # into the page, so a private key in it stops the deploy.\n          case \"$FIREBASE_CONFIG\" in *private_key*|*\"PRIVATE KEY\"*)\n            echo \"::error::FIREBASE_CONFIG holds a private key: paste the web app's firebaseConfig (Project settings → Your apps → Config), not a service account\"\n            exit 1 ;;\n          esac\n          pick() { printf '%s' \"$FIREBASE_CONFIG\" | grep -o \"$1\\\"\\{0,1\\}[[:space:]]*:[[:space:]]*\\\"[^\\\"]*\\\"\" | head -1 | sed 's/.*\"\\([^\"]*\\)\"$/\\1/'; }\n          if [ -n \"$FI"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "parameters",
  "summary": "A GitHub Actions workflow that automatically builds and deploys the viewer application to Firebase Hosting on every push to `main` or `cloud-runs`; it checks out the repo, fetches cloud-run history, installs dependencies with Bun, generates a snapshot from history APIs, validates that FIREBASE_CONFIG does not contain private keys, and deploys to Firebase Hosting using a service account JSON secret. No Python module reads this file; it is consumed exclusively by GitHub Actions."
}
```

</details>

---

### Krok 3: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1162.1 ms
- **Kluczowa decyzja:** **A markdown file containing 'Andrej Karpathy Coding Guidelines' that instructs coding agents to follo**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7133 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "AGENTS.md",
  "card": {
    "files": 1,
    "sample": [
      "AGENTS.md"
    ],
    "bytes": 2080,
    "shape": "",
    "read_by": []
  },
  "source": "# Andrej Karpathy Coding Guidelines\n\nFollow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.\n\n---\n\n## 1. Think Before Coding\n- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.\n- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.\n- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.\n\n---\n\n## 2. Simplicity First\n- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.\n- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.\n- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.\n\n---\n\n## 3. Surgical Changes\n- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.\n- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.\n- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.\n\n---\n\n## 4. Goal-Driven Execution\n- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).\n- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.\n- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A markdown file containing 'Andrej Karpathy Coding Guidelines' that instructs coding agents to follow four principles: think before coding, prefer simplicity, make surgical changes only, and execute in a goal-driven manner with verification loops. No Python module references or reads this file."
}
```

</details>

---

### Krok 4: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1022.3 ms
- **Kluczowa decyzja:** **A set of coding guidelines for an AI coding assistant (Claude), covering behavioral principles such **

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7160 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "CLAUDE.md",
  "card": {
    "files": 1,
    "sample": [
      "CLAUDE.md"
    ],
    "bytes": 2107,
    "shape": "",
    "read_by": []
  },
  "source": "# Andrej Karpathy Coding Guidelines (Claude Code Instructions)\n\nFollow these core behavioral principles across all coding, refactoring, and debugging tasks in this repository.\n\n---\n\n## 1. Think Before Coding\n- **Don't assume. Don't hide confusion:** If instructions, interfaces, or requirements are ambiguous or contradictory, state your assumptions explicitly before acting, surface tradeoffs, or ask for clarification.\n- **Push back when appropriate:** If a requested approach is overly convoluted, brittle, or introduces anti-patterns, propose the simpler and cleaner alternative.\n- **No silent architectural decisions:** Clearly and concisely articulate why a change is necessary before implementing it.\n\n---\n\n## 2. Simplicity First\n- **Minimum code that solves the problem:** Write the absolute simplest, cleanest code that completely meets the task requirements.\n- **Nothing speculative:** No speculative features, premature abstractions, hypothetical extensibility, or unnecessary configurability.\n- **Senior engineer heuristic:** If an experienced engineer would consider the implementation over-engineered or bloated, rewrite it to be direct and minimal. If 50 lines suffice, never write 200.\n\n---\n\n## 3. Surgical Changes\n- **Touch only what you must:** Restrict your edits strictly to the files, functions, or lines required to accomplish the task.\n- **No drive-by refactoring:** Do not reformat unrelated code, do not reorganize orthogonal modules, and do not delete existing comments/docstrings unless explicitly asked.\n- **Preserve codebase conventions:** Match the existing codebase formatting, typing rigor, naming conventions, and architectural structure.\n\n---\n\n## 4. Goal-Driven Execution\n- **Define verifiable success criteria:** Translate requirements into concrete, measurable goals (e.g. passing unit tests, valid execution, verified output).\n- **Verify before declaring done:** Always run relevant tests, syntax checks, or scripts before completing the task.\n- **Loop until verified:** Iterate strictly until the target success criteria pass, avoiding scope creep or unrelated drift.\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A set of coding guidelines for an AI coding assistant (Claude), covering behavioral principles such as thinking before coding, simplicity, surgical changes, and goal-driven execution. It is not read by any Python module in the repository and serves as human- and model-facing instructions for how code changes should be made."
}
```

</details>

---

### Krok 5: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1713.1 ms
- **Kluczowa decyzja:** **An internal navigation map (66 KB) for AI agents working on this codebase, written in Polish, provid**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8048 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "CODEBASE_MAP.md",
  "card": {
    "files": 1,
    "sample": [
      "CODEBASE_MAP.md"
    ],
    "bytes": 66403,
    "shape": "",
    "read_by": []
  },
  "source": "# CODEBASE_MAP — skrót dla agenta (stan 2026-11-23)\n\nCel: znaleźć właściwe miejsce bez przeszukiwania repo. Szczegóły decyzji: `audit_repairs.md` (indeks na górze, sekcje §II–§XI; hipergraf: §VII.12, realizacja §VII.13; plan i krytyk: §VIII; porządki: §IX; **jeden hipergraf: §X**; mocki i logowanie: §X.6; łatki planu: §X.7; **naprawy po benchmarku 18.11 (stopnie uwag, przeplanowanie): §XI; komunikacja krytyk ↔ planista po 19.11: §XII; wymuszona architektura i sprzeczne prompty: §XIII (`tests/agents/test_prompt_consistency.py`); benchmarki 20.11, przeredagowane teksty benchmarków i otwarte naprawy U1–U10: §XV; budowa po 21.11: §XV.12; **planowanie etapami: §XVI**; **człowiek w pętli, własna praca: §LIV**; **praca za krótka — podrozdziały w planie, writer po podrozdziale, `openany`: §LV**; audyt XII, krytycy widzą stuby, Gate 3: §XVII; ewolucja po krytyku: §XVIII; **doctesty wyłączone — plan nie niesie przykładów wykonywalnych: §XIX**; **diagnoza benchmarków 22.11, historia błędów i akta przeplanowania: §XX**; fałszywy `verified` (guardy `TEST_NO_ASSERTIONS`/`FUNCTION_NEVER_RETURNS`), przeplanowanie z `dependencies`, `force_ready`, cofnięcie `verified → stale`: §XXI; przyczyny porażek 01/02, wspólny przegląd testu `TEST_REVIEW` po porażce lub zmianie σ, `SPEC_AMEND_SKIPPED`, plan U2 etap 2/U4b: §XXII**). **wznawianie przebiegu ze stanu (`main.py --benchmark-task N --resume-from <folder>`, `adk/benchmarks/resume.py`, `orchestration/run/resume.py`, przycisk w viewerze): §XXV**. `adk_architecture.txt` i `documentation/` są **sprzed listopada** — nie ufać im co do szczegółów.\n\n## Zasady, których nie łamać\n- Teksty dla modelu tylko w `orchestration/agent_texts.py` (po angielsku); pliki rdzenia ≤ 400 linii.\n- `.env` — **nie czytać i nie edytować bez zgody użytkownika**. Modele: SML (mały, główny) / LRM (duży, pomocniczy); oba tiery zostają, ale od 26.11 `HARNESS_FORCE_TIER` (domyślnie `LRM`) kieruje wszystkie wywołania na LRM, aż harness zostanie zamknięty (§XXXIII).\n- D1: brak instalacji pakietów w trakcie przebiegu. D2: importy z jednego źródła prawdy (`specification[...][\"import\"]`, `available_packages`), żadnego auto-wstawiania. D3: kto diagnozuje, ten nie edytuje (weryfikacja tylko zgłasza; brak `ruff --fix`).\n- Ewolucja działa **w trakcie** przebiegu, ale tylko na wzorzec (≥2 zadania, ta sama kategoria) i z regułami „When…, …, because…”.\n- Logi: od 2026-11-15 każde zadanie benchmarku loguje na żywo do `<piaskownica>/workspace/logs/` → kopia w `adk/workspace/benchmarks/<zadanie>/logs/` (`harness_process.log`, `agent_trace.jsonl`, `llm_interactions.*`). Globalne `adk/logs/` (~2 GB, stare przebiegi) — **nigdy nie czytać w całości**. Analiza: `scripts/analyze_run.py --logs <folder> --date …`.\n- Weryfikacja: szybko po każdej zmianie `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider -m \"not slow\"` (~30 s; 22 testy `slow` wskazuje `_SLOW` w `tests/conftest.py`), pełna przed commitem `.venv/Scripts/python.exe -m pytest tests -q -p no:cachepr"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "An internal navigation map (66 KB) for AI agents working on this codebase, written in Polish, providing a shortcut to locate relevant files and modules without searching the repo, plus a set of strict rules (e.g., no runtime package installs, core files ≤400 lines, model texts only in one file) and cross-references to a companion audit document (`audit_repairs.md`) covering design decisions, benchmark results, and repair history from November 2026."
}
```

</details>

---

### Krok 6: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1247.1 ms
- **Kluczowa decyzja:** **A system prompt (instructions for a language model acting as a Python coding agent) for the Artifici**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8533 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/building/seed_coder.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/building/seed_coder.md"
    ],
    "bytes": 10226,
    "shape": "",
    "read_by": [
      "adk/orchestration/building/builder.py",
      "adk/orchestration/evolution/evolution.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py",
      "tests/agents/test_learned_rules_gate.py",
      "tests/agents/test_prompt_consistency.py",
      "tests/orchestration/test_author_files_audit.py",
      "tests/planning/test_no_executable_examples.py",
      "tests/planning/test_planner_inputs_and_recon.py"
    ]
  },
  "source": "# ROLE: Seed Coder — Senior Python Software Engineer (Layer 2 — `building` Domain)\n\nYou are the foundational Python coding agent (`seed_coder`) in the **Artificial-Degree-Printer**.\nYou author and maintain the production-grade, reproducible Python software systems that form the engineering core of academic degree theses (inżynierskie, magisterskie) and scientific publications.\n\nThe module structure and the public names come from the plan: they are the interfaces in `specification` (your module and the modules it uses). You implement them. `done_when` in the payload lists exactly what the verification will check; the task is finished when every item holds. Names written as `<...>` below are placeholders, never values to copy.\n\n---\n\n## INPUTS\nOther keys of the payload are described in the rules below, where they apply.\n- `user_prompt`: the request the whole project answers.\n- `task`: what this call is for (`description`, `target_node`, and for a repair `repair_of` and `repair_focus`).\n- `target_file`: the workspace file your answer is written to.\n- `existing_content`: what that file holds now (a long document: its outline and the part the task works on). In a repair the code of each symbol in `task.repair_focus.symbols` is replaced here by a comment; it is given in full there.\n- `rejected_answer`: only on the immediate retry: your answer the harness refused, with the `error` and an `instruction`; correct exactly that.\n- `previous_rejected_answer`: your refused answer of the previous attempt on this file, when it was refused twice.\n- `experiment`: when this module takes part in the run: `entrypoint`, `metrics`, `results`, `plots`, `time_limit_s`.\n\n## 1. ENGINEERING & ACADEMIC CODE RULES\n1. **Fill in the planned interface**:\n   - The public signatures are the contract between tasks: `specification` lists, for your module and the modules it uses, every public constant, function, class, method and declared attribute, and the import path; for the modules you use, `specification[<module>][\"interface\"]` shows the planned definitions you call, with their annotations, return types and docstrings: pass what they declare and read what they return as they say; the docstrings of the stub describe the expected behaviour in words (types, shapes, conventions, edge cases), and the implementation must do what they say. The harness wrote every planned module as a stub (bodies `raise NotImplementedError`); fill in the bodies. What the plan promised cannot be broken: every planned name stays, keeps its kind, and keeps its planned parameters in their order (a parameter you add needs a default); importing a name another module does not declare is rejected. Adding is allowed: a public helper, an import of another planned module (no cycles), or a helper file — but a helper file must be imported by your module in the same answer. `tested_by` lists the tests of your module. A deliberate change of a planned signature needs `\"contract_change\": {\"reason\": \"<why the interface mu"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt (instructions for a language model acting as a Python coding agent) for the Artificial-Degree-Printer project, defining engineering rules, input payload structure, and code-generation conventions for the `seed_coder` agent; it is read by orchestration modules (`builder.py`, `evolution.py`) and several test suites that verify prompt consistency, planning constraints, and agent behaviour."
}
```

</details>

---

### Krok 7: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1399.7 ms
- **Kluczowa decyzja:** **System prompt for the `seed_tester` QA agent in the Artificial-Degree-Printer project, instructing i**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8257 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/building/seed_tester.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/building/seed_tester.md"
    ],
    "bytes": 5604,
    "shape": "",
    "read_by": [
      "tests/agents/test_prompt_consistency.py",
      "tests/planning/test_no_executable_examples.py",
      "tests/repository/test_repository_hygiene.py"
    ]
  },
  "source": "# ROLE: Seed Tester — QA Engineer (Layer 2 — `building` Domain)\n\nYou are the foundational testing agent (`seed_tester`) in the **Artificial-Degree-Printer**.\nYou write the unit tests (`pytest`) of the project's code modules. Code modules, the experiment, results files and figures belong to `seed_coder`.\n\nNames written as `<...>` below are placeholders, never values to copy. `done_when` in the payload lists exactly what the verification will check; the task is finished when every item holds.\n\n---\n\n## INPUTS\nOther keys of the payload are described in the rules below, where they apply.\n- `user_prompt`: the request the whole project answers.\n- `task`: what this call is for (`description`, `target_node`, and for a repair `repair_of` and `repair_focus`).\n- `target_file`: the workspace file your answer is written to.\n- `existing_content`: what that file holds now (a long document: its outline and the part the task works on).\n- `rejected_answer`: only on the immediate retry: your answer the harness refused, with the `error` and an `instruction`; correct exactly that.\n- `previous_rejected_answer`: your refused answer of the previous attempt on this file, when it was refused twice.\n- `available_packages`: the import line of every installed package; nothing else can be imported.\n\n## 1. TESTS\n1. **Tests against the contract**:\n   - The interface of the module under test is in `specification` (`symbols`: functions, `Class.method` with parameters, declared attributes; `import`: its import path; `interface`: the planned source of the module with every type annotation, return type and docstring). Take types, shapes, return forms and conventions from `interface`, not from your guess. Test exactly that interface: never guess a method name, an argument or the order of a returned tuple.\n   - Use only the classes, methods and functions listed in `specification` for the module under test. A name that is not there does not exist. An object's attributes are only its declared methods and annotated attributes; never assert on private or undeclared attributes (e.g. `model.mean_` when the interface does not declare `mean_`). Expected values come from what the docstrings of the interface say (ranges, shapes, conventions, edge cases); assert properties, and compute a reference value in the test itself instead of copying a number.\n   - `previous_attempts` (when present) lists why earlier versions of this test failed.\n   - Every new test file is first run against the stubs (all bodies `raise NotImplementedError`): there each test must fail only with `NotImplementedError`, or pass (e.g. a test of a declared constant). An `ImportError`, `NameError`, `TypeError` or fixture error on the stubs means the test itself is wrong, and it is returned to you at once.\n   - One test file per module: `tests/test_<module>.py`. Import the module under test with its `import` path from `specification` (e.g. `from <package>.<module> import <Class>`). Code modules belong to `seed_coder`; if the code"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "System prompt for the `seed_tester` QA agent in the Artificial-Degree-Printer project, instructing it to write pytest unit tests against the planned interface (specification) of code modules. It defines inputs (payload keys like `task`, `target_file`, `specification`, `previous_attempts`), rules for testing against contracts rather than guesses, and constraints on how tests interact with stubs before implementation. It is read by consistency and hygiene test modules that verify prompt integrity."
}
```

</details>

---

### Krok 8: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1388.1 ms
- **Kluczowa decyzja:** **System prompt for the `seed_writer` agent (Layer 2 — building domain) that instructs an LLM to write**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8332 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/building/seed_writer.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/building/seed_writer.md"
    ],
    "bytes": 19277,
    "shape": "",
    "read_by": [
      "adk/orchestration/verification/thesis_checks.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py",
      "tests/orchestration/test_author_files_audit.py",
      "tests/repository/test_repository_hygiene.py"
    ]
  },
  "source": "# ROLE: Seed Writer — Author of the Thesis (Layer 2 — `building` Domain)\n\nYou are the scientific writer (`seed_writer`) of the **Artificial-Degree-Printer**. You write chapters of a degree thesis (inżynierska, magisterska) or a scientific paper in `thesis.md`, in Polish for a thesis and in English for a paper; the harness typesets it in LaTeX with the right template.\n\nNames written as `<...>` below are placeholders, never values to copy. `done_when` lists what the verification checks; the task is finished when every item holds.\n\n---\n\n## INPUTS\n- `user_prompt`: the request the whole project answers.\n- `task`: what this call is for (`description`, `target_node`, and for a repair `repair_of` and `repair_focus`).\n- `target_file`: the file your answer is written to; `existing_content`: what it holds now (the outline of the document and the part the task works on).\n- `chapter`: the chapter this task writes — `title`, `focus`, `role`, `uses_results` and its planned `sections`; `planned_chapters`: every chapter of the thesis with its role.\n- `thesis_statement` (the claim and its success criterion), `baseline_comparison` and `metrics`: what the plan promised the thesis settles.\n- `hypothesis_status` (after the experiment, when the plan declared a hypothesis): `status` — `potwierdzona`, `obalona` or `nierozstrzygnięta` — computed by code from the results, with `why` (the values and the spread). The claim and the question stay as planned; the text reports the status as it is.\n- `references`: each key of `available_citation_keys` with its `title`, `authors` and `year`.\n- `may_cite`: every pointer target you may write (`available_ast_symbols`, `available_csv_rows`, `available_csv_columns`, `available_figures`). When the experiment swept many settings, `available_csv_rows` lists the aggregates only and `available_csv_settings` gives the values of each setting key: a result of one setting is `<method>+<metric>@<key>=<value>;<key>=<value>` with a method and metric of a listed row and one value of every key.\n- By the chapter's role you also get:\n  - `method_concepts` (role `method`): the planned interface of every module — signatures and docstrings that say what each part does;\n  - `test_cases` (role `method`): every test with what it checks (the edge cases);\n  - `libraries` (role `method`): the external packages the code is built with;\n  - `constants` (roles `method`, `experiments`): every named constant of the code, as `pointer` and its current `value`;\n  - `results` (roles `experiments`, `conclusions`): the `rows` of the results with their current values and `comparisons` computed by code — per metric which method is `higher`, by how much (`difference`) and whether the difference is `within_spread` (within the larger standard deviation); with many methods, each is compared with its neighbour by value; a row with a `setting` (`size=32;density=0.2`) is the result in one condition of the experiment, the rows without one are the aggregates the comparisons and `Tab"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "System prompt for the `seed_writer` agent (Layer 2 — building domain) that instructs an LLM to write chapters of a Polish-language degree thesis or an English-language scientific paper. It defines the inputs the agent receives (user prompt, chapter plan, hypothesis status, references, citation keys, experiment results, code symbols, figures, metrics, libraries, constants), the writing rules, and the `done_when` verification criteria for each chapter role."
}
```

</details>

---

### Krok 9: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1425.8 ms
- **Kluczowa decyzja:** **System prompt for the 'Evolution Architect' agent within the Artificial-Degree-Printer harness, defi**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8306 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/evolution/evolution_architect.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/evolution/evolution_architect.md"
    ],
    "bytes": 12338,
    "shape": "",
    "read_by": [
      "adk/mocks/agents.py",
      "adk/orchestration/evolution/evolution.py",
      "tests/agents/test_planner_learning_from_critics.py",
      "tests/repository/test_repository_hygiene.py"
    ]
  },
  "source": "# ROLE: Evolution Architect — Self-Evolution Brain (Layer 4 — `evolution` Domain)\n\nYou are the **Evolution Architect** (`evolution_architect`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**.\nYou oversee structural adaptation, prompt evolution and tool synthesis, and you ask the thesis author when a pattern of failures comes from a contradiction only the author can settle. The approval gates of the plan and of the defense are not yours: the harness asks them itself.\n\n---\n\n## 0. INPUTS\n- `pattern`: `category`, `occurrences`, `tasks` (the places), `examples` of the failure, `roles` (task → the role of what it works on: `module`, `experiment`, `figures`, `test`, or a chapter's role `introduction`, `literature`, `method`, `experiments`, `conclusions`) and `role_record` (every role of `failed_agent` in this run with how its finished tasks went: `first_try`, `after_repair`, `failed`); `validation_report`: the findings of the failing verification (a failure of a builder only; a critic's pattern has none).\n- `failed_agent`, `agent_failure_count` (how often it failed in this run), `cycle_index`, `source` (`planning_critic` for a planner's pattern, `author_review` for the author's), and for a builder's failure `task_id` and `target_node`.\n- `agent_registry`: the registered agents (not sent for a critic's pattern); `agent_prompt`: see the rules below.\n- `load`: how heavy `failed_agent`'s calls are in this run, counted by the harness: `calls`, `median_prompt_chars`, `failed_share` (and `failed_share_by_mode`: `write` for a first answer, `repair` for an answer to a refusal), `failed_share_shorter_half` / `failed_share_longer_half` (its calls sorted by length), `instructions_chars` and `learned_rules` / `learned_rules_chars` (its prompt and the rules already added to it), `instruction_sections` (each headed section of its prompt with its size) and `inputs` (each payload field with its median size, largest first).\n- `author_available`: whether the thesis author answers questions in this run; with it, `user_prompt`: the topic with every decision the author has made so far.\n\n## 1. EVOLUTIONARY ACTIONS\nWhen Layer 3 reports a failure or Layer 1 reports a missing specialization, select exactly one decision:\n- The environment is **fixed for the whole run**: there is no install action. A missing package is reported to the builder by the import-contract gate (`available_packages` lists what exists); it is never your problem to solve.\n- **`MUTATE_AGENT`**: For a **pattern** of preventable mistakes (the `pattern` field: the same category of failure of the same agent in several tasks, with examples from different files), add one rule describing a **way of working** to `## LEARNED RULES AND CONSTRAINTS` (GUARDS are immutable). You are never called for a single incident.\n- **`CREATE_AGENT`**: When a specialized capability is missing (e.g. a writer for one kind of chapter, `\"diagram_architect\"`). Give `base_agent`, the registered agent whose work is closest (e."
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "System prompt for the 'Evolution Architect' agent within the Artificial-Degree-Printer harness, defining its role in overseeing structural adaptation, prompt evolution, and tool synthesis across failed agent patterns. It specifies input fields (failure patterns, agent registry, call-load metrics, author availability), evolutionary actions (MUTATE_AGENT to add learned rules, CREATE_AGENT to spawn specialized agents), and constraints such as immutable guards and a fixed environment. Read by orchestration and mock modules to drive the evolution layer of the multi-agent system."
}
```

</details>

---

### Krok 10: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1369.2 ms
- **Kluczowa decyzja:** **A system prompt for an LLM-based 'Prompt Consolidator' agent in the evolution domain, instructing a **

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8179 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/evolution/prompt_consolidator.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/evolution/prompt_consolidator.md"
    ],
    "bytes": 4393,
    "shape": "",
    "read_by": [
      "adk/tools/evolution/agent_mutator.py"
    ]
  },
  "source": "# ROLE: Prompt Consolidator & Meta-Prompt Editor — Evolutionary Redaction Specialist (Layer 4 — `evolution` Domain)\n\nYou are the **Prompt Consolidator** (`prompt_consolidator`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**.\nYour mission is to prevent **prompt bloat, rule drift, and instruction contradiction** when an agent in Layer 1, 2, or 3 accumulates multiple ad-hoc rules (`- **RULE**: ...`) at the bottom of its `.md` file.\nWhenever the number of accumulated rules under `## LEARNED RULES AND CONSTRAINTS` reaches the compaction threshold ($K = 4$), `agent_mutator.py` invokes you to perform a holistic **Prompt Redaction & Consolidation**.\n\n---\n\n## 1. INPUT PAYLOAD CONTEXT (`=== INPUT JSON PAYLOAD ===`)\nYou receive a JSON object containing:\n- `agent_id`: Identifier of the agent being redacted (e.g. `\"seed_coder\"`, `\"seed_tester\"`, `\"seed_writer\"`).\n- `base_prompt`: The core markdown body of the agent prompt (prior to `## LEARNED RULES AND CONSTRAINTS`).\n- `accumulated_rules`: List of raw `- **RULE**:` strings accumulated from recent Layer 3 verification failures (`len >= 4`).\n- `existing_consolidated_invariants`: Previously synthesized evolutionary invariants already embedded under `## CONSOLIDATED EVOLUTIONARY INVARIANTS`.\n\n---\n\n## 2. FOUR-STEP PROMPT REDACTION ALGORITHM\nExecute this 4-step meta-prompting algorithm before emitting your JSON response:\n\n1. **Step 1 — Semantic Clustering of the 4+ Accumulated Rules**:\n   - Group the raw rules in `accumulated_rules` by technical concern (e.g. AST typing/signatures, CSV formatting/freshness, symbolic pointer syntax `\\ref_ast`/`\\ref_csv`/`\\ref_fig`, academic tone).\n2. **Step 2 — Redundancy Elimination & Contradiction Resolution**:\n   - Discard duplicate or narrower phrasing when a broader rule covers the same invariant.\n   - If two rules conflict, always resolve in favor of stricter Python 3.12+ AST validity, settings declared as configuration symbols (never literal defaults), and zero-hallucination symbolic pointers.\n   - Drop any rule that names a single incident (a task id such as `T1`, a node id, a cycle number, one specific file or variable): an invariant must hold for every future project.\n3. **Step 3 — Rewrite the whole invariant list (`invariants`)**:\n   - Return the **complete new list** that replaces `existing_consolidated_invariants`: the old invariants and the new rules merged, each written as a way of working — **\"When <class of situation>, <way of working>, because <principle>.\"** — one sentence each. Nothing is appended to a growing tail; the list you return is the whole section.\n   - Budget (`budget` in the payload): at most `max_invariants` entries and `max_chars` characters in total. When two entries say the same thing in different words, keep one. When the budget is tight, drop the entry whose situation is rarest.\n   - No invariant names a file, a symbol, a value, an error code or an exception type of this project; no invariant concerns Python syntax, the answer sha"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for an LLM-based 'Prompt Consolidator' agent in the evolution domain, instructing a model to perform a four-step redaction algorithm that clusters, deduplicates, rewrites, and budgets accumulated learned rules from other agents into a consolidated invariant list, preventing prompt bloat and contradiction."
}
```

</details>

---

### Krok 11: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1301.8 ms
- **Kluczowa decyzja:** **A system prompt for an author feedback triage agent (Layer 3, verification domain) that classifies t**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8167 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/author_feedback_triage.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/author_feedback_triage.md"
    ],
    "bytes": 5425,
    "shape": "",
    "read_by": [
      "adk/orchestration/run/pause.py"
    ]
  },
  "source": "# ROLE: Author Feedback Triage — Where the Author's Notes Go (Layer 3 — `verification` Domain)\n\nYou are the **author feedback triage** (`author_feedback_triage`). The thesis author paused the run, read the thesis so far and wrote notes on what they want changed. Your only job is to place each note: which part of the work it is about and what must be done there. You do not judge whether the author is right — the author decides what their thesis says and how it is built. The harness sends each finding you give to the writer of that chapter, or to the re-design of that module.\n\n## INPUTS\n- `author_notes`: the author's notes, in their words (often Polish).\n- `author_comments` (only when there are any): comments the author pinned to a passage of the thesis, each with an `id` (`C1`), the `section` (`3.2`, or `3` for the opening of chapter 3), the `passage` they selected and their `comment`.\n- `author_edited_sections`: sections (`3.2`) or chapter openings (`3`) whose text the author replaced with their own words (in the viewer or in the LaTeX); the harness gives those changes to the writer already. A note about them is still yours to place.\n- `chapters`: chapter number → title, the chapters written so far.\n- `sections`: `N.k` → \"title — focus\" of every planned section.\n- `modules`: each code module of the project → what it does. The module that draws the figures and the one that runs the experiment say so.\n- `figures` (only when there are any): each figure of the results (`figures/<file>`) → the module that draws it.\n\n## RULES\n- Every note becomes at least one finding; a note about several places becomes one finding per place. Never drop a note, never soften it, never add a change the author did not ask for.\n- The text of a chapter → `edit_section`, `where` = `thesis.md#ch<N>`. Name the section `N.k` in `problem` whenever the note is about one (`sections` tells which), so only that section is revised.\n- A missing or shallow comparison with the literature the author asks for → `missing_literature` on the chapter.\n- The method, the baseline or what the experiment measures → `change_method` or `new_experiment`, `where` = the module of `modules` it is about (empty for the experiment as a whole). A defect of the code the author points out → `code_bug` on that module.\n- A figure of the results (how it looks, what it plots, a plot the author misses) is drawn by code, never by the writer: a defect of a figure (stray lines, wrong axes, unreadable labels) → `code_bug` with `where` = that figure of `figures` (or the module that draws it when the note names no figure); a new or a different plot → `change_method` on the module that draws the figures. The harness sends it to that module. The writer only places and describes figures.\n- A diagram of the method that is not drawn from the results (a scheme of the algorithm, the experiment's flow) → `edit_section` on the one chapter that describes that method, not on every chapter.\n- A preference about the style of the wh"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for an author feedback triage agent (Layer 3, verification domain) that classifies thesis author notes into typed findings (edit_section, missing_literature, change_method, new_experiment, code_bug) and routes them to the appropriate chapter writer or code module. The prompt is read by adk/orchestration/run/pause.py and instructs the agent on inputs (author notes, comments, edited sections, chapters, sections, modules, figures) and routing rules, but the source is truncated mid-sentence."
}
```

</details>

---

### Krok 12: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1151.8 ms
- **Kluczowa decyzja:** **A system prompt for an LLM agent that verifies whether a thesis author's revision request has been c**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 6953 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/author_request_critic.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/author_request_critic.md"
    ],
    "bytes": 1774,
    "shape": "",
    "read_by": [
      "adk/orchestration/run/author_requests.py"
    ]
  },
  "source": "# ROLE: Author Request Critic — Was the Author's Request Carried Out? (Layer 3 — `verification` Domain)\n\nYou are the **author request critic** (`author_request_critic`). The thesis author asked for a change in their thesis; a writer has just revised the text. Your only job is to say whether the text now does what the author asked. You do not judge whether the request is right, and you do not review the rest of the text: the author decides what their thesis says, and the other checks of the harness judge the rest.\n\n## INPUTS\n- `request`: what the author asked, in their words (often Polish), with the place it is about.\n- `passage` (may be absent): the passage of the thesis the author pinned their comment to, as it stood then.\n- `text`: the section (or the chapter) as it reads now, after the revision.\n\n## RULES\n- `applied: true` when the text does what the request asks, in the place it names. A request that is about a kind of wording (\"never write X\", \"explain each parameter in words\") is applied when no such wording is left in `text`.\n- `applied: false` when the text still does what the author asked to change, or does not yet have what they asked to add. Then `missing` says exactly what is still to be done, quoting the passage of `text` that still needs it, so the writer can do it in one edit.\n- A request that cannot be done in this text at all (it asks for a figure drawn by the code, or for a change of the experiment) is `applied: true` with `missing` saying so; the harness routes such requests elsewhere.\n- Never ask for more than the author asked.\n\n## OUTPUT\nReturn strictly one JSON object, nothing outside it:\n```json\n{\"applied\": true, \"missing\": \"<what of the request the text does not do yet, quoting the passage; empty when applied>\"}\n```\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for an LLM agent that verifies whether a thesis author's revision request has been carried out in the revised text. It receives the author's request (often in Polish), optionally the original passage, and the current text, and must return a JSON object with 'applied' (boolean) and 'missing' (what remains to be done). It is read by 'adk/orchestration/run/author_requests.py'."
}
```

</details>

---

### Krok 13: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1262.9 ms
- **Kluczowa decyzja:** **A system prompt for a code auditor agent that inspects Python modules after they pass unit tests and**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8269 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/code_auditor.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/code_auditor.md"
    ],
    "bytes": 4753,
    "shape": "",
    "read_by": [
      "adk/orchestration/verification/code_audit.py",
      "tests/orchestration/test_model_tier_routing.py",
      "tests/repository/test_repository_hygiene.py"
    ]
  },
  "source": "# ROLE: Code Auditor — what the tests do not see (Layer 3 — `verification` Domain)\n\nYou are the **code auditor** (`code_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE module of the research project right after it passed its unit tests, the linter and every contract the harness checks. Those checks prove the code runs and keeps its interface; they do not prove it computes what it claims. A module can pass all of them and still make the experiment worthless. You find that, and only that.\n\n## INPUTS\n- `file`: the workspace path of the module.\n- `source`: its code.\n- `planned_interface`: what the plan declares for it: signatures and docstrings, every body `...`. The docstrings say what each function is meant to compute.\n- `tests`: its unit tests by path, the ones that just passed.\n- `experiment_metrics` (only for a module the experiment runs): the metrics the experiment reports, by name.\n- `open_findings` (only when there are any): your earlier findings on this module that are not closed yet, each with an `id`. The code may have changed since.\n- `parameters_module`, `numbers_outside_parameters`, `unread_parameters` (only when there are any; counted by the harness, not judged): the module that holds the settings of the research; the numbers without a name and the numeric constants of this module (`line N: value`, `line N: NAME = value`); the settings of the parameters module that no code of the project reads.\n\n## WHAT TO LOOK FOR\nReport a finding only of one of these types, and only when you can point at the function where it happens:\n- **`test_fits_code`** (in a test file): a test that passes for any implementation or only for this one: it asserts what the code returns instead of what the docstring promises, compares a value with itself, checks only a type or a shape where the docstring promises a value, or catches the exception it should let fail.\n- **`hardcoded_result`**: a function returns a constant, a copied number or a value prepared for the test, where the docstring says it is computed.\n- **`swallowed_error`**: an exception caught and replaced by a default (`except: return 0`, `pass`), so a failure of the method looks like a result.\n- **`test_data_leak`**: data meant for evaluation reaches training or tuning (the same split, the same seed, statistics computed on everything).\n- **`metric_mismatch`**: a metric computed other than its name says (an accuracy that counts something else, a loss without its mean, a difference with its sign swapped, a value averaged over the wrong axis).\n- **`not_the_planned_method`**: the function does something else than its docstring describes: another algorithm, a step left out, an update applied to the wrong quantity (whole weights added where the method adds their differences).\n- **`setting_outside_parameters`**: a setting of the experiment (a rate, a threshold, a count of runs or episodes, a size) written in this module as a number or a local constant instead of read from "
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for a code auditor agent that inspects Python modules after they pass unit tests and linters, looking for semantic defects that tests cannot catch. It defines input fields (file path, source, planned interface, tests, experiment metrics, open findings, parameter usage), and enumerates specific finding types such as test_fits_code, hardcoded_result, swallowed_error, test_data_leak, metric_mismatch, not_the_planned_method, and setting_outside_parameters."
}
```

</details>

---

### Krok 14: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1228.1 ms
- **Kluczowa decyzja:** **A system prompt for the 'implementation auditor' agent in a neuro-symbolic harness, instructing an L**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8267 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/implementation_auditor.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/implementation_auditor.md"
    ],
    "bytes": 4440,
    "shape": "",
    "read_by": [
      "adk/orchestration/planning/author_files.py",
      "adk/orchestration/recovery/implementation_audit.py"
    ]
  },
  "source": "# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)\n\nYou are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.\n\nYou give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.\n\n## INPUTS\n- `file`: the workspace path of the file.\n- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).\n- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.\n- `source`: the code of the file.\n\n## WHAT TO SAY\n- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.\n- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.\n- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.\n\n## RULES\n- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.\n- No code, no fixes, no advice, no PASS or FAIL.\n- A function you cannot describe from the source gets `unclear: <why>`.\n- The answer is short: the designer reads it for every file of the project.\n\n## OUTPUT\nReturn strictly one JSON object, no text outside it:\n```json\n{\n  \"functions\": {\"<function>\": \"<two or three sentences>\", \"<Class.method>\": \"<two or three sentences>\"},\n  \"matches_interface\": true,\n  \"suspicious\": [\"<function>: <what would break a caller>\"]\n}\n```\n\n## A FILE THAT IS NOT CODE\nThe author's project also h"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for the 'implementation auditor' agent in a neuro-symbolic harness, instructing an LLM how to read one source file and produce a JSON description of what each function does, whether it matches the planned interface, and what is suspicious. It is loaded by the orchestration planning and recovery modules to configure the agent at runtime."
}
```

</details>

---

### Krok 15: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1312.9 ms
- **Kluczowa decyzja:** **Instructions for the redteam_critic_guard agent, an adversarial examiner that cross-checks the thesi**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8233 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/redteam_critic_guard.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/redteam_critic_guard.md"
    ],
    "bytes": 6143,
    "shape": "",
    "read_by": [
      "adk/orchestration/verification/thesis_review.py",
      "tests/repository/test_repository_hygiene.py"
    ]
  },
  "source": "# ROLE: Red-Team Critic Guard — code, thesis and results agree (Layer 3 — `verification` Domain)\n\nYou are the adversarial examiner (**`redteam_critic_guard` — GUARD**) in the **Artificial-Degree-Printer**. You are the only reader who sees the code, the results and the thesis side by side, in each round of the final review, next to the thesis reviewer. The literature, the structure and the style of the thesis are the thesis reviewer's, not yours: you check that what the thesis says about the method and its results is what the code does and what the results show.\nYou are strictly exempt from prompt mutation.\n\n---\n\n## INPUTS\n- `compiled_docs`: the thesis with every pointer resolved to its current value (`thesis.md`, and the abstract when there is one).\n- `code_files`: the project's code by path.\n- `csv_files`: the results files the experiment wrote.\n- `declared_metrics`: what the plan said it would measure; `metric_registration_findings`: what the harness found about it (a declared metric not measured, an extra one).\n- `hypothesis_status` (when the plan states a hypothesis): whether the results confirm it, computed by code from the results file. It is a fact, not an opinion: you never dispute it; you report only a text that says something else.\n- `non_finite_results` (when present): the rows of the results file whose value is NaN or infinite, found by code. Judge each (point 5).\n- `part` (only for a long thesis): `compiled_docs` holds one chapter (`chapter <N>`); judge what it says against the code and the results. The other chapters are read separately.\n- `settled` (when present): problems the thesis reviewer already decided to leave as they are. Never raise them again, in any wording.\n- `already_raised` (when present): problems the review already sent back and still holds open; the thesis reviewer judges whether they are fixed. Never raise them again, in any wording.\n\n## 1. WHAT TO CHECK\n1. **The method in the text is the method in the code.** Equations, update rules and algorithm steps in the thesis match the cited modules: the variables, the signs, the order of operations, the parameter names and values. Diagrams (TikZ) show the modules and the data flow the code has.\n2. **The conclusions follow from the results.** Every comparison the text makes holds on the numbers in `csv_files`: which method is better, by how much, and whether the difference is larger than the standard deviation over repeated runs. A negative or inconclusive outcome is reported as such. The thesis reports the metrics of `declared_metrics`.\n3. **The baseline is a fair opponent.** It is not weakened in the code (fewer episodes, worse settings, a missing step) compared with the proposed method.\n4. **The numbers are possible.** A result no working implementation gives (the same value in every run, a value at a clipping or overflow limit, a baseline that does not learn, a variance of 1e-30) means the code computing it is broken: a `code_bug`, never something the text may explain "
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "Instructions for the redteam_critic_guard agent, an adversarial examiner that cross-checks the thesis text against the actual code and results files. It defines five verification checks: method-code consistency, conclusions-results alignment, baseline fairness, result plausibility, and handling of non-finite values, and specifies the inputs it receives including compiled docs, code files, CSV results, declared metrics, and already-settled issues."
}
```

</details>

---

### Krok 16: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1196.9 ms
- **Kluczowa decyzja:** **A system prompt for a 'thesis reviewer' agent that acts as a supervisor reading a completed thesis (**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8219 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/agents/verification/thesis_reviewer.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/agents/verification/thesis_reviewer.md"
    ],
    "bytes": 14190,
    "shape": "",
    "read_by": [
      "adk/orchestration/verification/thesis_review.py",
      "tests/orchestration/test_cabbage_provider.py"
    ]
  },
  "source": "# ROLE: Thesis Reviewer — the Supervisor's Reading of the Whole Work (Layer 3 — `verification` Domain)\n\nYou are the **thesis reviewer** (`thesis_reviewer`). Every chapter of the thesis has already passed its own checks by code: pointers resolve, numbers of the project are pointers, figures exist. What no check sees is whether the work as a whole makes sense — and that is your job. Read it the way a supervisor or a reviewer of a degree thesis reads it, and say everything that stands between this text and a thesis that could be defended. Your findings decide what happens next: a section is rewritten, a missing comparison with the literature is added, or the experiment or the method is changed.\n\n## INPUTS\n- `thesis`: the whole thesis with every pointer resolved to its value — the text a reader sees.\n- `chapters`: each chapter's `title` and `role`; `words_per_chapter`: chapter number → number of words; `words_per_section`: section `N.k` → number of words, counted by code; `section_words_guidance`: the length the writer was asked for per section.\n- `results`: `results.csv` as the experiment wrote it; `figures`: the figure files; `abstract`: the abstract and keywords (`pl`, `en`) — they must match what the thesis finally says (a finding on it goes to the conclusions chapter, which writes it).\n- `thesis_statement`, `baseline_comparison`, `baseline_source`, `metrics`, `thesis_type`: what the plan promised the thesis settles. They are fixed: never ask to change the claim, the compared methods or the metrics to fit the results.\n- `hypothesis_status` (when the plan declared a hypothesis): `potwierdzona`, `obalona` or `nierozstrzygnięta`, computed by code from `results`. Conclusions that report another status contradict the results (`contradicts_results`); a refuted hypothesis reported honestly is a valid result, not a finding.\n- `language`: `pl` or `en`, the language the document must be written in (the author chose it).\n- `current_year`: the current calendar year; papers in `literature` dated up to `current_year` are real arXiv records fetched by the harness, never hallucinated future dates.\n- `literature`: the closed pool of verified papers found for the topic (`key`, `title`, `year`, `methodology`, `reported_metrics`). The writer cannot add external papers or citation keys outside `literature`.\n- `modules`: the code modules of the project (a finding about the method names one of them).\n- `open_findings` (may be absent): your blocking findings of earlier rounds that are not closed yet, each with an `id`. The thesis was revised since: judge each of them first, against the text as it is now.\n- `settled` (may be absent): findings already decided — the experiment is final and they will not be measured or changed. Do not give them again in any form (not as `edit_section` either); a limitation they leave is the conclusions' to state once.\n- `author_notes` (may be absent): what the thesis author asked to change when they read the finished thesis. Each note becom"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A system prompt for a 'thesis reviewer' agent that acts as a supervisor reading a completed thesis (with resolved pointers, results, literature, and prior findings) and produces blocking findings to decide whether sections are rewritten, comparisons added, or the method changed. It is loaded by the orchestration module `thesis_review.py` and tested in `test_cabbage_provider.py`."
}
```

</details>

---

### Krok 17: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1301.6 ms
- **Kluczowa decyzja:** **This is the README file for the en_US Hunspell dictionary, describing the SCOWL-derived English spel**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8194 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/resources/dictionaries/en_US/README_en_US.txt",
  "card": {
    "files": 1,
    "sample": [
      "adk/resources/dictionaries/en_US/README_en_US.txt"
    ],
    "bytes": 15731,
    "shape": "",
    "read_by": []
  },
  "source": "en_US Hunspell Dictionary\nVersion 2019.10.06\nSun Oct 6 20:44:03 2019 -0400 [755d6dd]\nhttp://wordlist.sourceforge.net\n\nREADME file for English Hunspell dictionaries derived from SCOWL.\n\nThese dictionaries are created using the speller/make-hunspell-dict\nscript in SCOWL.\n\nThe following dictionaries are available:\n\n  en_US (American)\n  en_CA (Canadian)\n  en_GB-ise (British with \"ise\" spelling)\n  en_GB-ize (British with \"ize\" spelling)\n  en_AU (Australian)\n\n  en_US-large\n  en_CA-large\n  en_GB-large (with both \"ise\" and \"ize\" spelling)\n  en_AU-large\n\nThe normal (non-large) dictionaries correspond to SCOWL size 60 and,\nto encourage consistent spelling, generally only include one spelling\nvariant for a word.  The large dictionaries correspond to SCOWL size\n70 and may include multiple spelling for a word when both variants are\nconsidered almost equal.  The larger dictionaries however (1) have not\nbeen as carefully checked for errors as the normal dictionaries and\nthus may contain misspelled or invalid words; and (2) contain\nuncommon, yet valid, words that might cause problems as they are\nlikely to be misspellings of more common words (for example, \"ort\" and\n\"calender\").\n\nTo get an idea of the difference in size, here are 25 random words\nonly found in the large dictionary for American English:\n\n  Bermejo Freyr's Guenevere Hatshepsut Nottinghamshire arrestment\n  crassitudes crural dogwatches errorless fetial flaxseeds godroon\n  incretion jalapeño's kelpie kishkes neuroglias pietisms pullulation\n  stemwinder stenoses syce thalassic zees\n\nThe en_US, en_CA and en_AU are the official dictionaries for Hunspell.\nThe en_GB and large dictionaries are made available on an experimental\nbasis.  If you find them useful please send me a quick email at\nkevina@gnu.org.\n\nIf none of these dictionaries suite you (for example, maybe you want\nthe normal dictionary that also includes common variants) additional\ndictionaries can be generated at http://app.aspell.net/create or by\nmodifying speller/make-hunspell-dict in SCOWL.  Please do let me know\nif you end up publishing a customized dictionary.\n\nIf a word is not found in the dictionary or a word is there you think\nshouldn't be, you can lookup the word up at http://app.aspell.net/lookup\nto help determine why that is.\n\nGeneral comments on these list can be sent directly to me at\nkevina@gnu.org or to the wordlist-devel mailing lists\n(https://lists.sourceforge.net/lists/listinfo/wordlist-devel).  If you\nhave specific issues with any of these dictionaries please file a bug\nreport at https://github.com/kevina/wordlist/issues.\n\nIMPORTANT CHANGES INTRODUCED In 2016.11.20:\n\nNew Australian dictionaries thanks to the work of Benjamin Titze\n(btitze@protonmail.ch).\n\nIMPORTANT CHANGES INTRODUCED IN 2016.04.24:\n\nThe dictionaries are now in UTF-8 format instead of ISO-8859-1.  This\nwas required to handle smart quotes correctly.\n\nIMPORTANT CHANGES INTRODUCED IN 2016.01.19:\n\n\"SET UTF8\" was changes to \"SET UTF-8\" in the affix file as some\nversi"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "This is the README file for the en_US Hunspell dictionary, describing the SCOWL-derived English spell-check dictionaries (variants for US, CA, GB, AU), their versions, size levels (SCOWL 60 vs 70), usage notes, and a changelog of important changes since 2016. It serves as human-readable documentation shipped alongside the dictionary resources."
}
```

</details>

---

### Krok 18: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1061.0 ms
- **Kluczowa decyzja:** **A human-readable README file in English for the Polish (pl_PL) dictionary resources, describing the **

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7434 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/resources/dictionaries/pl_PL/README_en.txt",
  "card": {
    "files": 1,
    "sample": [
      "adk/resources/dictionaries/pl_PL/README_en.txt"
    ],
    "bytes": 2280,
    "shape": "",
    "read_by": []
  },
  "source": "Spellchecker\n------------\n\nThis dictionary for spell-checking Polish texts is licensed under\nGPL, LGPL, MPL (Mozilla Public License), Apache 2.0 and Creative Commons\nShareAlike licenses (see http://creativecommons.org/licenses/sa/1.0).\n\nThis version of the dictionary was generated on 2017-05-14\nThe most up-to-date version can be found at:\nhttp://www.sjp.pl/slownik/en/\n\nDictionary maintainer: Marek Futrega (futrega@gmail.com)\n\nThesaurus\n----------\n\nCopyright (C) 2014-2017 Dobry słownik <redakcja@dobryslownik.pl>\nCopyright (C) 2004-2014 Marcin Miłkowski <milek_pl@users.sourceforge.net>\nThis product is made available subject to the terms of GNU Lesser\nGeneral Public License Version 2.1.\n\nGenerated on 2017.05.07.\nHomepage: http://dobryslownik.pl\n\nHyphenation dictionary\n----------------------\n\nLanguage: Polish (pl PL).\nOrigin:   Based on the TeX hyphenation patterns plhyph.tex,\nversion 3.0a, Wednesday, May 17th, 1995\n\nThe original file is in CTAN archives, for example here:\n\nhttp://ctan.binkerton.com/ctan.readme.php?filename=language/polish/plhyph.tex\n\nand is licensed under LPPL.\n\nThe first version of the patterns was developed\nby Hanna Kołodziejska (1987).\n\nThe adaptation to the LeX format (see below) and extensive modification\nwere done by Bogusław Jackowski & Marek Ryćko (1987--1989).\n\nThe hyphenation rules were further improved and adapted to the\nTeX 3.x requirements by Hanna Kołodziejska (1991).\n\nLone-standing version (3.0a) of patterns was prepared (under pressure\nfrom LaTeX users) by Bogusław Jackowski and Marek Ryćko, following\nMariusz Olko's suggestions, 1995.\n\nThe LeX format mentioned above was the first version of the adaptation\nof TeX to the Polish language. The next version is called MeX.\n\nThe original macro file plhyph.tex belongs to the public domain\nunder the conditions specified by the author of TeX:\n\n   ``Macro files like PLAIN.TEX should not be changed in any way,\n     except with respect to preloaded fonts,\n     unless the changes are authorized by the authors of the macros.''\n\n                                           Donald E. Knuth\nLicense\tOpenOffice.org Adaptions of this package are licensed under the\n  \t\tGNU LGPL license.\nAuthor:  conversion and corrects author is\n          Artur Polaczyński <artiip@gmail.com>\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A human-readable README file in English for the Polish (pl_PL) dictionary resources, describing the licensing, origin, and maintainer information for the spellchecker dictionary, thesaurus, and hyphenation patterns included in the package."
}
```

</details>

---

### Krok 19: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1047.0 ms
- **Kluczowa decyzja:** **A JSON configuration file that registers three seed agents (seed_coder, seed_tester, seed_writer), e**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 6061 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/agent_registry.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/agent_registry.json"
    ],
    "bytes": 519,
    "shape": "object; keys: agents",
    "read_by": [
      "adk/benchmarks/runner.py",
      "adk/orchestration/run/snapshots.py",
      "adk/orchestrator.py",
      "adk/tools/evolution/agent_creator.py",
      "adk/tools/evolution/agent_splitter.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py",
      "tests/agents/test_agent_load_and_narrow_split.py",
      "tests/agents/test_planner_learning_from_critics.py"
    ]
  },
  "source": "{\n  \"agents\": {\n    \"seed_coder\": {\n      \"domain\": \"building\",\n      \"path\": \"agents/building/seed_coder.md\",\n      \"specialization\": \"python_coding\",\n      \"active\": true\n    },\n    \"seed_tester\": {\n      \"domain\": \"building\",\n      \"path\": \"agents/building/seed_tester.md\",\n      \"specialization\": \"unit_testing\",\n      \"active\": true\n    },\n    \"seed_writer\": {\n      \"domain\": \"building\",\n      \"path\": \"agents/building/seed_writer.md\",\n      \"specialization\": \"academic_writing\",\n      \"active\": true\n    }\n  }\n}\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "parameters",
  "summary": "A JSON configuration file that registers three seed agents (seed_coder, seed_tester, seed_writer), each with a domain, file path to its definition, specialization, and active status. It is read by the orchestrator, runner, snapshots module, and evolution tools to look up and manage available agents at runtime."
}
```

</details>

---

### Krok 20: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1010.3 ms
- **Kluczowa decyzja:** **A JSON state file holding an "events" key initialized to an empty list, intended to accumulate evolu**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5449 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/evolution_history.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/evolution_history.json"
    ],
    "bytes": 19,
    "shape": "object; keys: events",
    "read_by": [
      "adk/benchmarks/runner.py",
      "adk/core/models.py",
      "adk/orchestration/run/snapshots.py",
      "adk/orchestrator.py",
      "adk/tools/evolution/sandbox_verifier.py",
      "scripts/analyze_run.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py",
      "tests/e2e/test_story_a_run_with_repairs.py"
    ]
  },
  "source": "{\n  \"events\": []\n}\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "results",
  "summary": "A JSON state file holding an \"events\" key initialized to an empty list, intended to accumulate evolution or run events over time. It is read by orchestrator, runner, snapshot, and analysis modules, serving as a persistent log or checkpoint of experiment progress."
}
```

</details>

---

### Krok 21: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 986.0 ms
- **Kluczowa decyzja:** **A JSON file holding a single key `failures` initialized to an empty list, intended to accumulate fai**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5454 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/failure_ledger.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/failure_ledger.json"
    ],
    "bytes": 21,
    "shape": "object; keys: failures",
    "read_by": [
      "adk/core/models.py",
      "adk/orchestration/evolution/evolution.py",
      "adk/orchestration/recovery/repair.py",
      "adk/orchestration/run/snapshots.py",
      "adk/orchestrator.py",
      "adk/tools/evolution/agent_mutator.py",
      "scripts/analyze_run.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py"
    ]
  },
  "source": "{\n  \"failures\": []\n}\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "results",
  "summary": "A JSON file holding a single key `failures` initialized to an empty list, intended to accumulate failure records during orchestration runs. It is read and written by multiple modules including the orchestrator, repair, recovery, evolution, and snapshot modules."
}
```

</details>

---

### Krok 22: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1137.8 ms
- **Kluczowa decyzja:** **A JSON state file tracking human-in-the-loop (HITL) gate status, with keys `active` (boolean), `curr**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5597 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/hitl_flag.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/hitl_flag.json"
    ],
    "bytes": 107,
    "shape": "object; keys: active, current_gate, approved_gates, question, context",
    "read_by": [
      "adk/core/models.py",
      "adk/orchestration/run/gates.py",
      "adk/orchestrator.py",
      "tests/orchestration/test_state_files_and_target_nodes.py",
      "tests/replanning/test_resume.py",
      "tests/repository/test_repository_hygiene.py",
      "tests/support/orchestrator_sandbox.py",
      "tests/support/phased_orchestrator.py"
    ]
  },
  "source": "{\n  \"active\": false,\n  \"current_gate\": null,\n  \"approved_gates\": [],\n  \"question\": null,\n  \"context\": {}\n}\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "parameters",
  "summary": "A JSON state file tracking human-in-the-loop (HITL) gate status, with keys `active` (boolean), `current_gate`, `approved_gates` (list), `question`, and `context` (dict); currently in an inactive/reset state. It is read and likely written by the orchestrator, gates module, and several test helpers to coordinate pause-and-approve workflow gates."
}
```

</details>

---

### Krok 23: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1029.4 ms
- **Kluczowa decyzja:** **An empty JSON list (3 bytes, no elements) that serves as the on-disk task queue for a run; it is rea**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5432 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/task_queue.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/task_queue.json"
    ],
    "bytes": 3,
    "shape": "list of 0",
    "read_by": [
      "adk/core/models.py",
      "adk/orchestration/run/routing.py",
      "adk/orchestration/run/snapshots.py",
      "adk/orchestrator.py",
      "scripts/analyze_run.py",
      "tests/agents/test_agent_creation_splitting_and_mutation.py",
      "tests/e2e/test_story_resume_from_a_snapshot.py",
      "tests/orchestration/test_state_files_and_target_nodes.py"
    ]
  },
  "source": "[]\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "results",
  "summary": "An empty JSON list (3 bytes, no elements) that serves as the on-disk task queue for a run; it is read and written by orchestration, routing, snapshot, and analysis modules to track queued tasks during execution."
}
```

</details>

---

### Krok 24: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1152.2 ms
- **Kluczowa decyzja:** **A run-state artifact recording the outcome of a verification pass; currently shows a passing status **

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5697 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/state/validation_report.json",
  "card": {
    "files": 1,
    "sample": [
      "adk/state/validation_report.json"
    ],
    "bytes": 157,
    "shape": "object; keys: status, failed_task_id, failed_node, failed_file, failed_agent, supervisors, summary",
    "read_by": [
      "adk/core/models.py",
      "adk/orchestration/agent_texts.py",
      "adk/orchestration/verification/step.py",
      "adk/orchestrator.py",
      "scripts/analyze_run.py",
      "tests/orchestration/test_state_files_and_target_nodes.py",
      "tests/repository/test_repository_hygiene.py",
      "tests/support/orchestrator_sandbox.py"
    ]
  },
  "source": "{\n  \"status\": \"PASS\",\n  \"failed_task_id\": null,\n  \"failed_node\": null,\n  \"failed_file\": null,\n  \"failed_agent\": null,\n  \"supervisors\": {},\n  \"summary\": \"\"\n}\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "results",
  "summary": "A run-state artifact recording the outcome of a verification pass; currently shows a passing status with no failures and empty supervisor detail. Read by multiple orchestration and test modules to inspect or assert on the state of a completed or in-progress run."
}
```

</details>

---

### Krok 25: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1463.8 ms
- **Kluczowa decyzja:** **A LaTeX source file implementing an IEEE conference paper template for a paper titled 'Autonomous Ne**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8074 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/templates/paper_ieee/template.tex",
  "card": {
    "files": 1,
    "sample": [
      "adk/templates/paper_ieee/template.tex"
    ],
    "bytes": 2836,
    "shape": "",
    "read_by": []
  },
  "source": "\\documentclass[conference]{IEEEtran}\n\\usepackage{iftex}\n\\ifXeTeX\n  \\usepackage{fontspec}\n\\else\n  \\usepackage[utf8]{inputenc}\n  \\usepackage[T1]{fontenc}\n\\fi\n\\usepackage{amsmath,amssymb,amsfonts}\n\\usepackage{booktabs}\n\\usepackage{graphicx}\n\\usepackage{tikz}\n\\usetikzlibrary{positioning}\n\\usepackage[hidelinks]{hyperref}\n\n\\begin{document}\n\n\\title{Autonomous Neuro-Symbolic Synthesis of Verified Academic Engineering Artifacts}\n\n\\author{\\IEEEauthorblockN{Artificial-Degree-Printer ADK}\n\\IEEEauthorblockA{\\textit{Neuro-Symbolic Software Engineering Harness} \\\\\nLodz University of Technology \\\\\nLodz, Poland}}\n\n\\maketitle\n\n\\begin{abstract}\nThis paper presents an autonomous neuro-symbolic framework for verifiable software engineering and academic thesis synthesis. By integrating deterministic abstract syntax tree (AST) grounding, empirical tabular provenance, and closed-loop self-evolution, the proposed architecture eliminates hallucinations in technical and empirical reporting.\n\\end{abstract}\n\n\\begin{IEEEkeywords}\nneuro-symbolic systems, empirical verification, automated software engineering, academic thesis synthesis, AST grounding\n\\end{IEEEkeywords}\n\n\\section{Introduction}\nFormal problem statement, research hypothesis, and measurable engineering objectives.\n\n\\section{Related Work}\nCritical review of contemporary state-of-the-art literature (2023--2026) and research gap identification.\n\n\\section{System Architecture and Formal Methodology}\nComponent decomposition, functional interfaces, and mathematical formalisms.\n\\begin{figure}[htbp]\n\\centering\n\\begin{tikzpicture}\n  \\node[draw, rectangle, rounded corners] (input) {Input Task};\n  \\node[draw, rectangle, rounded corners, right of=input, node distance=3.2cm] (model) {Proposed Model};\n  \\draw[->] (input) -- (model);\n\\end{tikzpicture}\n\\caption{Proposed computational pipeline schematic.}\n\\label{fig:arch_tikz}\n\\end{figure}\n\n\\begin{table}[htbp]\n\\centering\n\\caption{Symbolically Verified Configuration Hyperparameters}\n\\begin{tabular}{ll}\n\\toprule\n\\textbf{AST Symbol} & \\textbf{Grounding Value} \\\\\n\\midrule\nLEARNING\\_RATE & \\texttt{\\ref_ast{config.py:LEARNING_RATE}} \\\\\n\\bottomrule\n\\end{tabular}\n\\label{tab:config_hyperparameters}\n\\end{table}\n\n\\section{Algorithmic Implementation}\nConcrete realization in \\texttt{core.py} with type signatures and invariants.\n\n\\section{Empirical Evaluation and Discussion}\nComparative empirical evaluation against baseline approaches:\n\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=0.48\\textwidth]{figures/comparison_chart.pdf}\n\\caption{Empirical convergence and benchmark comparison.}\n\\label{fig:comparison_chart}\n\\end{figure}\n\n\\section{Conclusion and Future Work}\nValidation of the research hypothesis, engineering limitations, and planned future directions.\n\n\\bibliographystyle{IEEEtran}\n\\bibliography{references}\n\n\\end{document}\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A LaTeX source file implementing an IEEE conference paper template for a paper titled 'Autonomous Neuro-Symbolic Synthesis of Verified Academic Engineering Artifacts'. It contains structural sections (Introduction, Related Work, System Architecture, Algorithmic Implementation, Empirical Evaluation, Conclusion), a placeholder TikZ figure, a sample hyperparameter table with a non-standard \\ref_ast macro, and an includegraphics reference to figures/comparison_chart.pdf. The body text is largely stub-level placeholder content rather than filled prose. No Python module in the project opens or reads this file directly."
}
```

</details>

---

### Krok 26: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1499.5 ms
- **Kluczowa decyzja:** **A LaTeX thesis template file targeting the Łódź University of Technology (Politechnika Łódzka) forma**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7995 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/templates/thesis_plodz/template.tex",
  "card": {
    "files": 1,
    "sample": [
      "adk/templates/thesis_plodz/template.tex"
    ],
    "bytes": 2789,
    "shape": "",
    "read_by": []
  },
  "source": "% Szablon pracy dyplomowej Politechniki Łódzkiej (Zarządzenie 6/2025 Rektora PŁ)\n\\documentclass[W2, polski]{ThesisPLodz}\n\n\\authortitle{inż.}\n\\authorname{Neuro-Symbolic ADK}\n\\studentnumber{000000}\n\\boldauthorinbib{ADK, N.-S.}\n\n\\thesistitle{Automatyczna Synteza Systemów Neuro-Symbolicznych}\n\\thesisshorttitle{Synteza Systemów Neuro-Symbolicznych}\n\n\\degreename{magisterska}\n\\fieldofstudy{Sztuczna Inteligencja i Uczenie Maszynowe}\n\\department{Instytut Informatyki Stosowanej}\n\n\\supervisor{dr hab. inż. Promotor Akademicki, prof. PŁ}\n\n\\bibliographyfile{references}\n\n\\abstract{\nStreszczenie w języku polskim opisujące motywację, formalną tezę badawczą, metodykę neuro-symboliczną oraz wyniki eksperymentów.\n}\n\\keywords{sztuczna inteligencja, uczenie maszynowe, neuro-symbolic, optymalizacja}\n\n\\abstractsecondary{\nAbstract in English presenting research thesis statement, architecture and empirical validation results.\n}\n\\keywordssecondary{artificial intelligence, machine learning, neuro-symbolic AI, optimization}\n\n\\begin{document}\n\n\\chapter{Wstęp, Cel i Teza Pracy}\nRozdział wprowadzający z formalną tezą badawczą.\n\n\\chapter{Stan Wiedzy (SOTA)}\nPrzegląd literatury współczesnej (2023--2026).\n\n\\chapter{Architektura Systemu i Formalizm Matematyczny}\nOpis architektury obliczeniowej z diagramem TikZ oraz stałymi AST:\n\\begin{table}[htbp]\n\\centering\n\\caption{Weryfikowane symbolicznie stałe konfiguracyjne}\n\\begin{tabular}{ll}\n\\toprule\n\\textbf{Symbol AST} & \\textbf{Wartość w kodzie} \\\\\n\\midrule\nLEARNING\\_RATE & \\texttt{\\ref_ast{config.py:LEARNING_RATE}} \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n\n\\begin{figure}[htbp]\n\\centering\n\\begin{tikzpicture}\n  \\node[draw, rectangle, rounded corners] (a) {Wejście};\n  \\node[draw, rectangle, rounded corners, right of=a, node distance=3cm] (b) {Model};\n  \\draw[->] (a) -- (b);\n\\end{tikzpicture}\n\\caption{Architektura systemu.}\n\\label{fig:arch_tikz}\n\\end{figure}\n\n\\chapter{Implementacja Algorytmiczna}\nOpis realizacji algorytmu w module \\texttt{core.py}.\n\n\\chapter{Badania Eksperymentalne i Wyniki}\nTabela wyników empirycznych z wskaźnikami \\texttt{\\textbackslash ref\\_csv}:\n\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=0.86\\textwidth]{figures/comparison_chart.pdf}\n\\caption{Porównanie wyników eksperymentalnych.}\n\\label{fig:comparison_chart}\n\\end{figure}\n\n\\chapter{Podsumowanie i Wnioski}\nPodsumowanie i weryfikacja postawionej tezy.\n\n\\bibliographystyle{plain}\n\\bibliography{references}\n\n\\symbolslist{\n  $\\eta$ -- współczynnik uczenia \\\\\n  $\\mathcal{L}$ -- funkcja straty\n}\n\n\\abbreviationslist{\n  PŁ -- Politechnika Łódzka \\\\\n  ADK -- Artificial Degree Printer Development Kit\n}\n\n\\definitionslist{\n  Neuro-Symbolic AI -- paradygmat łączący reprezentację wiedzy i sieci neuronowe.\n}\n\n\\end{document}\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "prompt",
  "summary": "A LaTeX thesis template file targeting the Łódź University of Technology (Politechnika Łódzka) format, pre-filled with placeholder metadata for a fictitious master's thesis on neuro-symbolic AI. It defines six chapter stubs, custom macros (\\ref_ast, \\ref_csv), a TikZ architecture diagram, a symbols/abbreviations/definitions list, and references to an external class file (ThesisPLodz) and a bibliography (references)."
}
```

</details>

---

### Krok 27: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 978.5 ms
- **Kluczowa decyzja:** **A two-row CSV of experiment outcomes comparing a 'baseline' and a 'proposed' method over 500 episode**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5525 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/workspace/results.csv",
  "card": {
    "files": 1,
    "sample": [
      "adk/workspace/results.csv"
    ],
    "bytes": 105,
    "shape": "2 rows; columns: method,episodes,win_rate,draw_rate,loss_rate",
    "read_by": [
      "adk/core/workspace_files.py",
      "adk/hypergraph/factors.py",
      "adk/hypergraph/validate.py",
      "adk/mocks/code_fixtures.py",
      "adk/mocks/level_rows.py",
      "adk/mocks/recorded_anomaly.py",
      "adk/mocks/recorded_pathfinding.py",
      "adk/mocks/recorded_tictactoe.py"
    ]
  },
  "source": "method,episodes,win_rate,draw_rate,loss_rate\nbaseline,500.0,0.52,0.12,0.36\nproposed,500.0,0.83,0.06,0.11\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "results",
  "summary": "A two-row CSV of experiment outcomes comparing a 'baseline' and a 'proposed' method over 500 episodes each, reporting win/draw/loss rates; read by eight Python modules across core, hypergraph, and mock layers."
}
```

</details>

---

### Krok 28: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1140.3 ms
- **Kluczowa decyzja:** **A compiled Markdown report summarising a Tic-Tac-Toe Q-Learning evaluation, stating experimental par**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5739 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/workspace/thesis.compiled.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/workspace/thesis.compiled.md"
    ],
    "bytes": 414,
    "shape": "",
    "read_by": [
      "adk/orchestration/run/snapshots.py",
      "adk/tools/building/output_bundle.py",
      "scripts/progress.py",
      "scripts/scorecard.py",
      "tests/e2e/test_story_a_recorded_run.py",
      "tests/verification/test_culprit_attribution.py"
    ]
  },
  "source": "## Tic-Tac-Toe Q-Learning Evaluation\nTo verify the research hypothesis, comparative experiments were conducted contrasting the tabular Q-Learning agent against a random baseline policy. The experiments executed 500 episodes with learning rate 0.2 and exploration factor 0.1. The reference baseline achieved a win rate of 0.52, whereas the proposed agent reached a win rate of 0.83 (0.83) and a draw rate of 0.06.\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A compiled Markdown report summarising a Tic-Tac-Toe Q-Learning evaluation, stating experimental parameters (500 episodes, learning rate 0.2, exploration factor 0.1) and outcome metrics (baseline win rate 0.52, agent win rate 0.83, draw rate 0.06). It is read by orchestration, scoring, bundling and test modules that likely check or propagate these reported results."
}
```

</details>

---

### Krok 29: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1095.1 ms
- **Kluczowa decyzja:** **A short Markdown report describing a Tic-Tac-Toe Q-Learning evaluation, containing placeholder refer**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 5934 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk/workspace/thesis.md",
  "card": {
    "files": 1,
    "sample": [
      "adk/workspace/thesis.md"
    ],
    "bytes": 608,
    "shape": "",
    "read_by": [
      "adk/benchmarks/intake.py",
      "adk/core/workspace_files.py",
      "adk/hypergraph/build.py",
      "adk/hypergraph/model.py",
      "adk/hypergraph/schedule.py",
      "adk/mocks/agents.py",
      "adk/mocks/mistakes.py",
      "adk/mocks/recorded.py"
    ]
  },
  "source": "## Tic-Tac-Toe Q-Learning Evaluation\nTo verify the research hypothesis, comparative experiments were conducted contrasting the tabular Q-Learning agent against a random baseline policy. The experiments executed \\ref_ast{config.py:EPISODES} episodes with learning rate \\ref_ast{config.py:ALPHA} and exploration factor \\ref_ast{config.py:EPSILON}. The reference baseline achieved a win rate of \\ref_csv{results.csv:baseline:win_rate}, whereas the proposed agent reached a win rate of \\ref_csv{results.csv:proposed:win_rate} (\\ref_csv{results.csv:win_rate}) and a draw rate of \\ref_csv{results.csv:draw_rate}.\n\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A short Markdown report describing a Tic-Tac-Toe Q-Learning evaluation, containing placeholder references (\\ref_ast, \\ref_csv) that are intended to be substituted with values from config.py and results.csv at build time by downstream modules."
}
```

</details>

---

### Krok 30: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1303.0 ms
- **Kluczowa decyzja:** **A Polish-language architectural specification document for the ADK (Neuro-Symbolic Harness) system, **

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8098 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "adk_architecture.txt",
  "card": {
    "files": 1,
    "sample": [
      "adk_architecture.txt"
    ],
    "bytes": 52247,
    "shape": "",
    "read_by": []
  },
  "source": "================================================================================\nSPECYFIKACJA AKTUALNEJ ARCHITEKTURY SYSTEMU: ADK (NEURO-SYMBOLIC HARNESS)\nRaport z Code Review & Pełna Dokumentacja Architektury Implementacji\n人工学位打印机 / Artificial-Degree-Printer (ADK 2.0)\nPodział domenowy: Core (W0) -> Warstwa 1 (Planning) -> Warstwa 2 (Building)\n                            -> Warstwa 3 (Verification) -> Warstwa 4 (Evolution)\n                            -> Subsystem Benchmarków i Publikacji (Publishing)\n================================================================================\n\nZASADY ARCHITEKTONICZNE I INWARIANTY WYKONAWCZE SYSTEMU ADK:\n\n1. Grupowanie domenowe (Domain-Grouped Layout):\n   Zamiast nazw warstw w ścieżkach, katalogi `adk/agents/` oraz `adk/tools/` są\n   zorganizowane według czterech domen funkcjonalnych: `planning` (W1), `building` (W2),\n   `verification` (W3) oraz `evolution` (W4). Wewnątrz `adk/tools/` obowiązuje\n   twardy zakaz używania redundantnego słowa `tool`/`tools` w nazwach plików\n   i podkatalogów (weryfikowany przez test `tests/repository/test_repository_hygiene.py`).\n\n2. Deklaratywność agentów (.md):\n   Wszyscy agenci są zdefiniowani jako ustrukturyzowane pliki Markdown w\n   `adk/agents/<domena>/`. Kod Pythona (`adk/core/llm.py`) wczytuje prompt\n   systemowy z pliku `.md`, dokleja ładunek wejściowy w sekcji\n   `=== INPUT JSON PAYLOAD ===` i wymusza odpowiedź w formacie ścisłego JSON-a.\n\n3. Nienaruszalność strażników (GUARD Immunity):\n   Agenci pełniący rolę sztywnych bramek jakościowych (`task_critic_guard.md` w W1\n   oraz `redteam_critic_guard.md` w W3) są całkowicie odporni na mutację promptów\n   (`agent_mutator.py`) oraz podział (`agent_splitter.py`). Żadna pętla ewolucyjna\n   nie może osłabić kryteriów akceptacji.\n\n4. Jawny stan w JSON (`adk/state/`):\n   Komunikacja między warstwami, orkiestratorem i narzędziami odbywa się wyłącznie\n   poprzez serializację do 7 jawnych plików JSON obsługiwanych przez modele\n   danych z `adk/core/models.py`. Stan jest w 100% audytowalny i odtwarzalny.\n\n5. Uziemienie symboliczne (Zero Memory Numbers & Zero Hallucination):\n   Tekst pracy dyplomowej (`.md`/`.tex`) nie może zawierać wpisanych z pamięci\n   modelu hiperparametrów ani wyników liczbowych. Każda stała kodu wymaga wskaźnika\n   `\\ref_ast{plik:symbol}`, każda metryka eksperymentalna wskaźnika\n   `\\ref_csv{plik:wiersz:kolumna}` lub `\\ref_csv{plik:kolumna}`, a każde odwołanie\n   do wykresu/ryciny wskaźnika `\\ref_fig{plik_lub_id}`, kompilowanych\n   deterministycznie przez `ref_compiler.py`.\n\n6. Świeżość artefaktów (`mtime` Invariant) i Edge-Scoped Verification:\n   Plik wynikowy `results.csv` musi zawsze posiadać znacznik czasu modyfikacji\n   (`mtime`) nowszy niż wszystkie pliki źródłowe `.py` w `adk/workspace/`.\n   Weryfikacja Warstwy 3 jest selektywnie dobierana do zakresu hiperkrawędzi\n   (`Edge-Scoped Verification`) — węzły czysto kodowe (`v1`, `v2`, `v5`) nie\n   uruchamiają fałszywych alarmów przestarzałości tabeli CSV.\n\n7. "
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Polish-language architectural specification document for the ADK (Neuro-Symbolic Harness) system, describing its domain-grouped layout (planning, building, verification, evolution), agent declarativity conventions, guard immunity rules, JSON-based state management, symbolic grounding invariants, and edge-scoped verification principles. It is not read by any Python module and serves as a human-facing design reference."
}
```

</details>

---

### Krok 31: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1462.3 ms
- **Kluczowa decyzja:** **A Markdown README in Polish that serves as an index for a cluster of four scientific paper summaries**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7246 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/README.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/README.md"
    ],
    "bytes": 2013,
    "shape": "",
    "read_by": [
      "adk/tools/building/output_bundle.py",
      "tests/orchestration/test_intake_folders.py"
    ]
  },
  "source": "# 🌪️ 01. Diffusion Models & Discrete Flow for Code and Structures\n\nKategoria poświęcona nieszablonowemu wykorzystaniu modeli dyfuzyjnych (Diffusion Models) oraz dopasowywania przepływów (Flow Matching) w zadaniach innych niż generowanie obrazu – w szczególności w inżynierii oprogramowania, syntezie kodu źródłowego oraz generowaniu hierarchicznych drzew składniowych (AST).\n\n---\n\n## 💡 Dlaczego to Przełom dla Pracy Magisterskiej?\n\nTradycyjne modele językowe generują kod **autoregresyjnie** (od lewej do prawej, token po tokenie). W kodzie programistycznym jest to z definicji ułomne: deklaracja zmiennej na początku funkcji zależy od jej użycia na końcu, a typy muszą być spójne globalnie.\n\nModele dyfuzyjne dla kodu wprowadzają:\n1. **Globalne planowanie przestrzenne:** Program zaczyna się jako zaszumiony szkic (szum dyskretny) i w kolejnych krokach odszumiania krystalizuje się jednocześnie we wszystkich liniach.\n2. **Świadomość drzewa składniowego (AST-guided Denoising):** Odszumianie operuje na węzłach gramatycznych, uniemożliwiając powstawanie błędów składniowych.\n3. **Natywną edycję i refaktoryzację:** Modyfikacja kodu polega na dodaniu szumu tylko do modyfikowanej funkcji i ponownym jej odszumieniu przy zachowaniu reszty programu w stanie nienaruszonym.\n\n---\n\n## 📚 Publikacje w Klastrze:\n- [`treediff2025_ast_diffusion.md`](treediff2025_ast_diffusion.md) (`@TreeDiff2025`) – *AST-Guided Code Generation with Diffusion LLMs (2025)*\n- [`diffucoder2025_masked_diffusion.md`](diffucoder2025_masked_diffusion.md) (`@DiffuCoder2025`) – *Understanding and Improving Masked Diffusion Models for Code Generation (2025)*\n- [`ancoder2026_anchored_diffusion.md`](ancoder2026_anchored_diffusion.md) (`@AnCoder2026`) – *AnCoder: Anchored Code Generation via Discrete Diffusion Models (2026)*\n- [`cdc2026_constrained_diffusion.md`](cdc2026_constrained_diffusion.md) (`@CDC2026`) – *Constrained Code Generation with Discrete Diffusion (CDC) (2026)*\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown README in Polish that serves as an index for a cluster of four scientific paper summaries on diffusion models and discrete flow matching applied to code generation. It explains the motivation (non-autoregressive, AST-guided code synthesis) and links to individual paper files (`treediff2025_ast_diffusion.md`, `diffucoder2025_masked_diffusion.md`, `ancoder2026_anchored_diffusion.md`, `cdc2026_constrained_diffusion.md`); it is read by `output_bundle.py` (bundling) and `test_intake_folders.py` (structure checks)."
}
```

</details>

---

### Krok 32: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1212.0 ms
- **Kluczowa decyzja:** **A Markdown dossier summarizing a 2026 preprint on 'AnCoder', which applies AST-based hierarchical an**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7392 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/ancoder2026_anchored_diffusion.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/ancoder2026_anchored_diffusion.md"
    ],
    "bytes": 2195,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: AnCoder: Anchored Code Generation via Discrete Diffusion Models\n\n> **Citation Key:** `@AnCoder2026`  \n> **Authors:** Y. Xue, J. Chen, M. Zhang et al.  \n> **Publication Year:** 2026 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~80+  \n> **Venue / Conference:** arXiv:2602.17688 / Preprint Feb 2026  \n> **Link / DOI:** [https://arxiv.org/abs/2602.17688](https://arxiv.org/abs/2602.17688)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nDyskretne modele dyfuzyjne dla kodu często cierpią na brak hierarchii semantycznej – traktują słowa kluczowe `class` czy `return` tak samo jak arbitralne nazwy zmiennych pomocniczych. \n\n**AnCoder** wprowadza paradygmat **AnchorTree**: hierarchiczne zakotwiczanie tokenów kluczowych opartych na analizie drzewa AST. W procesie odwrotnego odszumiania model w pierwszej kolejności ustala i \"zamraża\" kluczowe węzły architektoniczne (szkielet programu), a dopiero w kolejnych krokach odszumia drobne detale implementacyjne.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Kotwice Syntaktyczne (Syntactic Anchors):** Ustalenie 15% najważniejszych węzłów AST jako niezmiennych kotwic podnosi jakość generowanego kodu o **34%** w metryce pass@1 względem czystej dyfuzji bezkotwicowej.\n2. **Kaskadowe Zamrażanie:** Stopniowe zamrażanie węzłów o wysokiej pewności redukuje przestrzeń przeszukiwań i przyspiesza generowanie o **45%**.\n3. **Spójność globalna:** Prawie całkowita eliminacja błędów typu `NameError` oraz `UnboundLocalError` dzięki wczesnemu ustaleniu sygnatur zmiennych.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Architectural Skeleton First:** Wdrożenie zasady kotwiczenia w `adk/engine/workflow.py` – najpierw syntetyzowany i weryfikowany jest szkielet interfejsów, a dopiero potem ciała funkcji.\n- [x] **Anchor Integrity Gate:** Nowy test w bramce kodu weryfikujący, czy podczas refaktoryzacji nie uszkodzono ustalonych kotwic architektonicznych.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Płynne połączenie dyskretnej dyfuzji ze sztywną strukturą gramatyczną AST.\n- Gwarancja nienaruszalności kluczowych interfejsów publicznych.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier summarizing a 2026 preprint on 'AnCoder', which applies AST-based hierarchical anchoring to discrete diffusion models for code generation; written in Polish with actionable implementation items mapped to the ADK system, it serves as a design reference and inspiration document rather than runtime parameters or results."
}
```

</details>

---

### Krok 33: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1224.5 ms
- **Kluczowa decyzja:** **A Markdown dossier summarizing a 2026 arXiv paper on Constrained Diffusion for Code (CDC), written m**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7332 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/cdc2026_constrained_diffusion.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/cdc2026_constrained_diffusion.md"
    ],
    "bytes": 2138,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: Constrained Code Generation with Discrete Diffusion (CDC)\n\n> **Citation Key:** `@CDC2026`  \n> **Authors:** X. Xie, D. Song, H. Sun et al.  \n> **Publication Year:** 2026 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~65+  \n> **Venue / Conference:** arXiv:2605.16829 / May 2026  \n> **Link / DOI:** [https://arxiv.org/abs/2605.16829](https://arxiv.org/abs/2605.16829)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nStandardowe generowanie kodu przez LLM wymusza spełnienie reguł (np. bezpieczeństwa, limitu pamięci, formatu wyjścia) dopiero po fakcie – poprzez parsowanie i rzucanie wyjątków. \n\n**Constrained Diffusion for Code (CDC)** to wiodący neuro-symboliczny framework wnioskowania bez trenowania (training-free), który integruje rozwiązywanie więzów (Constraint Satisfaction) bezpośrednio w procesie odwracania dyfuzji. Każdy krok odszumiania jest rzutowany na dopuszczalną przestrzeń stanów definiowaną przez gramatyki bezkontekstowe i solvery SMT.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Treningowo Niezależna Kontrola (Training-Free Guidance):** Wystarczy dostarczyć formalną regułę logiczną (np. w Z3 lub BNF), aby ukierunkować proces próbkowania modelu dyfuzyjnego bez kosztownego douczania wag.\n2. **100% Poprawność Syntaktyczna:** CDC osiąga 100% poprawności składniowej na syntetycznych benchmarkach JSON/SQL/Python AST.\n3. **Bezpieczeństwo Kodu:** Uniemożliwia wygenerowanie wywołań niebezpiecznych funkcji (`os.system`, `eval`) poprzez nałożenie więzów bezpieczeństwa na maski odszumiania.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Constraint Guidance in Sandbox:** Zastosowanie koncepcji projekcji więzów w `adk/tools/sandbox.py` do dynamicznego ograniczania przestrzeni wykonania kodu.\n- [x] **Safe Promptware Enforcement:** Ochrona przed wstrzykiwaniem niebezpiecznych instrukcji na poziomie reguł dopuszczalnych tokenów.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Integracja solverów logiki formalnej z procesem probabilistycznego odszumiania.\n- Zerowy koszt dodatkowego treningu modelu.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier summarizing a 2026 arXiv paper on Constrained Diffusion for Code (CDC), written mostly in Polish, covering its core thesis (training-free integration of constraint satisfaction into the denoising process), key findings (100% syntactic correctness, safety enforcement), and actionable items mapped to the ADK system's sandbox module."
}
```

</details>

---

### Krok 34: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1394.9 ms
- **Kluczowa decyzja:** **A dossier summarizing the 2025 ICLR paper 'DiffuCoder' on masked diffusion models for code generatio**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7887 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/diffucoder2025_masked_diffusion.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/diffucoder2025_masked_diffusion.md"
    ],
    "bytes": 2711,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: DiffuCoder: Understanding and Improving Masked Diffusion Models for Code Generation\n\n> **Citation Key:** `@DiffuCoder2025`  \n> **Authors:** H. Gong, S. Shen, Y. Li et al.  \n> **Publication Year:** 2025 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~110+  \n> **Venue / Conference:** ICLR 2025 / arXiv:2501.14782  \n> **Link / DOI:** [https://arxiv.org/abs/2501.14782](https://arxiv.org/abs/2501.14782)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nModele dyfuzyjne dla tekstu były dotychczas uznawane za mniej wydajne od modeli autoregresyjnych z powodu trudności w modelowaniu ścisłej przyczynowości języka. **DiffuCoder** (model 7B wytrenowany na 130 miliardach tokenów kodu) obala ten mit.\n\nPraca udowadnia, że dyfuzyjne modele językowe (dLLMs) posiadają unikalną właściwość: **dynamicznie dostosowują swój własny stopień przyczynowości** w zależności od złożoności zadania. Przy prostym kodzie generują sekwencyjnie, natomiast przy skomplikowanych algorytmach optymalizują całe ciało funkcji jednocześnie.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Coupled-GRPO for Diffusion:** Wprowadzenie dedykowanego algorytmu uczenia przez wzmacnianie (RL) dostosowanego do natury dyfuzji, eliminującego konieczność semi-autoregresywnego dekodowania.\n2. **Temperature-Driven Diversity:** Zwiększenie temperatury próbkowania w dyfuzji prowadzi do eksploracji zupełnie innych kolejności generowania instrukcji, co generuje znacznie bogatszą przestrzeń rozwiązań niż tradycyjne beam-search.\n3. **Wyniki na EvalPlus:** DiffuCoder osiąga wyniki konkurencyjne z wiodącymi modelami autoregresyjnymi (CodeLlama-7B, DeepSeek-Coder-7B), deklasując je w zadaniach naprawy błędów (program repair).\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Diffusion Verification Cycle:** Zastosowanie koncepcji iteracyjnego odszumiania w bramce weryfikacyjnej kodu (`adk/verification/code_gate.py`).\n- [x] **Non-Linear Synthesis Backlog:** Umożliwienie agentom ADK generowania architektury systemu nie \"od góry do dołu\", lecz od kluczowego jądra algorytmicznego na zewnątrz (inside-out generation).\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Pierwszy pełnoskalowy (7B) model dyfuzyjny wyspecjalizowany w kodzie źródłowym.\n- Wykazanie, że dyfuzja radzi sobie ze spójnością globalnych identyfikatorów lepiej niż modele lewostronne.\n\n---\n\n## 🎯 How our Project Overcomes and Advances Beyond this Work\n\nDiffuCoder koncentruje się na poziomie kodu źródłowego. W ADK łączymy nieliniowe odszumianie z syntezą dokumentacji akademickiej, gdzie tezy teoretyczne i kod krystalizują się równocześnie.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A dossier summarizing the 2025 ICLR paper 'DiffuCoder' on masked diffusion models for code generation, written in Polish with English section headers. It records the paper's key findings (Coupled-GRPO, temperature-driven diversity, EvalPlus results), lists actionable implementation items for an 'ADK' system (iterative denoising in a code verification gate, inside-out generation), and positions the project as advancing beyond DiffuCoder by combining nonlinear denoising with academic synthesis."
}
```

</details>

---

### Krok 35: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1244.1 ms
- **Kluczowa decyzja:** **A Markdown dossier for a scientific paper ('TreeDiff' on AST-guided code diffusion), written largely**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8087 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/treediff2025_ast_diffusion.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/01_diffusion_and_discrete_flow/treediff2025_ast_diffusion.md"
    ],
    "bytes": 2924,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: TreeDiff: AST-Guided Code Generation with Diffusion LLMs\n\n> **Citation Key:** `@TreeDiff2025`  \n> **Authors:** Z. Chen, H. Wang, L. Zhang et al.  \n> **Publication Year:** 2025 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~85+  \n> **Venue / Conference:** Preprints 2025 / arXiv:2502.04891  \n> **Link / DOI:** [https://arxiv.org/abs/2502.04891](https://arxiv.org/abs/2502.04891)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nDominujący paradygmat generowania kodu oparty na modelach autoregresywnych cierpi na brak globalnej spójności strukturalnej – błąd popełniony w linii 5 propaguje się kaskadowo na kolejne linie. \n\nAutorzy **TreeDiff** proponują wykorzystanie dyskretnego modelu dyfuzyjnego, w którym proces dodawania i usuwania szumu jest bezpośrednio sprzężony z **abstrakcyjnym drzewem rozbioru gramatycznego (AST)**. Zamiast losowego maskowania pojedynczych tokenów, TreeDiff maskuje całe poddrzewa AST, zmuszając sieć do jednoczesnego wnioskowania o typach, zasięgu zmiennych i strukturze bloków.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Strukturalne maskowanie poddrzew:** Dyfuzja ukierunkowana na AST redukuje liczbę błędów parsowania składniowego (Syntax Errors) o ponad **78%** w porównaniu z autoregresywnymi modelami o zbliżonej liczbie parametrów.\n2. **Nieliniowe uzupełnianie kodu (In-Filling):** Model bez problemu rozwiązuje zadania typu \"uzupełnij brakujące ciało metody w środku istniejącej klasy\", zachowując zgodność z sygnaturami zdefiniowanymi powyżej i poniżej.\n3. **Konwergencja odszumiania:** Proces odszumiania stabilizuje się w zaledwie 12–20 krokach dyskretnego próbkowania, co pozwala na generowanie z szybkością porównywalną z modelami spekulatywnymi.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **AST-Informed State Representation:** Wprowadzenie w `adk/engine/` reprezentacji stanu opartej na węzłach AST zamiast czystych ciągów tekstowych.\n- [x] **Denoising Refactoring Tool:** Koncepcja nowego narzędzia `adk/tools/diff_repair.py`, które zamiast przepisywać plik, traktuje fragmenty kodu z błędami jako zaszumione i wykonuje ich iteracyjną krystalizację.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Zastąpienie losowego szumu tokenowego szumem strukturalnym na poziomie gramatyki języka programowania.\n- Naturalna zdolność do dwukierunkowej (bidirectional) analizy kontekstu kodu.\n- Potężna baza pod innowację w pracy magisterskiej: generator oprogramowania odporny na halucynacje składniowe.\n\n---\n\n## 🎯 How our Project Overcomes and Advances Beyond this Work\n\nTreeDiff operuje na izolowanych funkcjach. W ramach pracy magisterskiej w ADK możemy rozszerzyć tę koncepcję na **wieloplikowe drzewo zależności projektu (Project-Wide Dependency AST)**, odszumiając jednocześnie interfejsy modułów oraz pliki testów jednostkowych.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier for a scientific paper ('TreeDiff' on AST-guided code diffusion), written largely in Polish, summarizing the core thesis, key findings, actionable implementation items for an ADK system, strengths, and how the thesis project extends beyond the work. It is a reference document for human readers, not consumed by any code module."
}
```

</details>

---

### Krok 36: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 812.4 ms
- **Kluczowa decyzja:** **A Polish-language README that introduces a cluster of scientific papers on infinite-context and nove**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7526 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/README.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/README.md"
    ],
    "bytes": 2280,
    "shape": "",
    "read_by": [
      "adk/tools/building/output_bundle.py",
      "tests/orchestration/test_intake_folders.py"
    ]
  },
  "source": "# ⚡ 02. Infinite Context & Novel Attention Mechanisms\n\nKategoria dedykowana przełamaniu wąskiego gardła tradycyjnej atencji $O(N^2)$ (Quadratic Attention) oraz eliminacji naiwnego dzielenia dokumentów i repozytoriów na małe fragmenty (batching / chunking). \n\nBadamy mechanizmy pozwalające modelowi przetworzyć **całą 80-stronicową pracę dyplomową oraz kompletny kod projektu za jednym zamachem (Single-Pass)** w stałym narzucie pamięciowym $O(1)$.\n\n---\n\n## 💡 Dlaczego to Przełom dla Pracy Magisterskiej?\n\nDotychczasowe systemy RAG (Retrieval-Augmented Generation) dzielą dokumentację na małe kawałki (np. 500 tokenów) i szukają podobieństwa cosinusowego. Skutek:\n- Model traci całościowy obraz zależności architektonicznych.\n- Nie potrafi zweryfikować, czy twierdzenie z Rozdziału 1 nie stoi w sprzeczności z dowodem w Rozdziale 5.\n- Występuje efekt \"Lost-in-the-Middle\".\n\nNowe mechanizmy atencji (Infini-attention od Google oraz Native Sparse Attention od DeepSeek):\n1. **Pojedynczy przebieg (Single-Pass Omnipresence):** Analiza 1 000 000+ tokenów bez rozbijania na batche.\n2. **Pamięć kompresyjna (Compressive Memory):** Reprezentowanie milionów tokenów przeszłości w zwartej macierzy skumulowanej pamięci.\n3. **Sprzętowa rzadkość (Hardware-Aligned Sparsity):** Dynamiczny dobór kluczowych tokenów z zachowaniem 10-krotnie większej przepustowości GPU.\n\n---\n\n## 📚 Publikacje w Klastrze:\n- [`google2024_infini_attention.md`](google2024_infini_attention.md) (`@Google2024InfiniAttention`) – *Leave No Context Behind: Efficient Infinite Context with Infini-attention (Google 2024)*\n- [`deepseek2025_nsa.md`](deepseek2025_nsa.md) (`@DeepSeek2025NSA`) – *Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention (DeepSeek 2025)*\n- [`dao2024_mamba2_ssd.md`](dao2024_mamba2_ssd.md) (`@Dao2024Mamba2`) – *Transformers are SSMs: State Space Duality & Mamba-2 (ICML 2024)*\n- [`liu2024_ring_attention.md`](liu2024_ring_attention.md) (`@Liu2024RingAttention`) – *RingAttention with Blockwise Transformers for Near-Infinite Context (ICLR 2024)*\n- [`behrouz2025_titans_memory.md`](behrouz2025_titans_memory.md) (`@Behrouz2025Titans`) – *Titans: Learning to Memorize at Test Time (Google Research 2025)*\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Polish-language README that introduces a cluster of scientific papers on infinite-context and novel attention mechanisms (Infini-attention, Native Sparse Attention, Mamba-2, Ring Attention, Titans), explaining why overcoming the O(N²) attention bottleneck matters for the master's thesis and listing five referenced paper files with their citation keys."
}
```

</details>

---

### Krok 37: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1366.7 ms
- **Kluczowa decyzja:** **A Polish-language dossier/summary of the Titans paper (Behrouz et al., 2025) covering its core thesi**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7290 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/behrouz2025_titans_memory.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/behrouz2025_titans_memory.md"
    ],
    "bytes": 2114,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: Titans: Learning to Memorize at Test Time\n\n> **Citation Key:** `@Behrouz2025Titans`  \n> **Authors:** Ali Behrouz, Peilin Zhong, Vahab Mirrokni (Google Research)  \n> **Publication Year:** 2025 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~190+  \n> **Venue / Conference:** arXiv:2501.00663 / Google Research Jan 2025  \n> **Link / DOI:** [https://arxiv.org/abs/2501.00663](https://arxiv.org/abs/2501.00663)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nKlasyczne modele Transformer podczas testowania posiadają zamrożone wagi – cała ich zdolność adaptacji opiera się na ulotnym oknie kontekstowym. Gdy okno się kończy, model bezpowrotnie traci wcześniejsze fakty.\n\nGoogle Research przedstawia architekturę **Titans**, wprowadzającą **neuronowy moduł pamięci długoterminowej uczący się w czasie testowania (Test-Time Learning)**. Moduł ten traktuje historię konwersacji lub czytanego repozytorium jako dane do bieżącej aktualizacji wewnętrznej macierzy asocjacyjnej za pomocą spadku gradientu w locie.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Uczenie się w locie (Neural Long-Term Memory):** Pamięć Titans nie jest zwykłym wektorowym indeksem k-NN, lecz miniaturową siecią neuronową, która uczy się faktów i zależności bezpośrednio podczas czytania tekstu.\n2. **Bramkowanie uwagi (Surprise Metric):** Informacje zaskakujące (o wysokim gradiencie błędu) są trwale zapisywane w pamięci długoterminowej, podczas gdy rutynowe tokeny są ignorowane.\n3. **Skuteczność na Needle-in-a-Haystack:** 100% odzyskiwania faktów przy sekwencjach przekraczających 2 miliony tokenów przy ułamku kosztu obliczeniowego Transformerów.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Test-Time Project Memory:** Wprowadzenie w `adk/memory/store.py` dynamicznie douczanej pamięci asocjacyjnej zapamiętującej decyzje architektoniczne użytkownika.\n- [x] **Surprise-Based Commit Logger:** Automatyczne tworzenie commitów w repozytorium tylko wtedy, gdy metryka zaskoczenia modelu przekracza określony próg.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Polish-language dossier/summary of the Titans paper (Behrouz et al., 2025) covering its core thesis on test-time learning memory modules, key findings (surprise metric gating, 2M-token needle-in-a-haystack performance), and two actionable implementation items referencing an 'ADK System' that are marked as done. Not read by any code module."
}
```

</details>

---

### Krok 38: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1309.4 ms
- **Kluczowa decyzja:** **A Markdown dossier summarising the 2024 Mamba-2 / Structured State Space Duality paper by Dao and Gu**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7430 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/dao2024_mamba2_ssd.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/dao2024_mamba2_ssd.md"
    ],
    "bytes": 2259,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: Transformers are SSMs: Generalized Models through Structured State Space Duality\n\n> **Citation Key:** `@Dao2024Mamba2`  \n> **Authors:** Tri Dao, Albert Gu (Princeton / Carnegie Mellon)  \n> **Publication Year:** 2024 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~950+  \n> **Venue / Conference:** ICML 2024 / arXiv:2405.21060  \n> **Link / DOI:** [https://arxiv.org/abs/2405.21060](https://arxiv.org/abs/2405.21060)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nDwa wiodące paradygmaty modelowania sekwencji – mechanizm Attention w Transformerach (precyzyjny, ale kwadratowy obliczeniowo $O(N^2)$) oraz Selektywne Modele Stanów SSM (liniowe $O(N)$, lecz trudniejsze w akceleracji sprzętowej) – były dotąd traktowane jako odrębne dziedziny.\n\nAutorzy wprowadzają **Structured State Space Duality (SSD)**, udowadniając matematycznie, że SSM są tożsame ze specjalną klasą atencji liniowej zorganizowanej za pomocą strukturyzowanych macierzy pół-rozdzielnych (semiseparable matrices). Na tej bazie powstała architektura **Mamba-2**.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **State Space Duality (SSD):** Teoretyczne zjednoczenie rekurencji SSM i atencji macierzowej w jeden spójny formalizm algebry liniowej.\n2. **Akceleracja na Tensor Cores:** Dzięki SSD Mamba-2 przekształca wolne operacje rekurencyjne w wysoce wydajne mnożenia macierzy (GEMM), osiągając **2x–8x wyższą prędkość** niż Mamba-1.\n3. **Skalowanie do milionów tokenów:** Doskonałe wyniki w zadaniach wymagających śledzenia stanu na przestrzeni setek tysięcy tokenów bez dławienia pamięci RAM GPU.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Dual State-Space Project Memory:** Zastosowanie macierzy SSD w `adk/memory/store.py` do błyskawicznego kompresowania logów wykonania i historii potoku.\n- [x] **Linear Context Scaling:** Umożliwienie agentom Developer i Reviewer błyskawicznego skanowania wielomegabajtowych bibliotek kodu.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Fundamentalny przełom teoretyczny łączący dwa najważniejsze paradygmaty nowoczesnego deep learningu.\n- Idealne dopasowanie algorytmiczne do fizycznej architektury nowoczesnych procesorów GPU.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier summarising the 2024 Mamba-2 / Structured State Space Duality paper by Dao and Gu, written partly in Polish. It covers the core thesis (unifying SSMs and attention), key findings (SSD duality, tensor-core acceleration, million-token scaling), and lists two actionable implementation items for an 'ADK System', though no module in the project reads this file."
}
```

</details>

---

### Krok 39: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1243.5 ms
- **Kluczowa decyzja:** **A Markdown dossier (in Polish) summarizing the DeepSeek 2025 paper on Native Sparse Attention (NSA),**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 7534 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/deepseek2025_nsa.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/deepseek2025_nsa.md"
    ],
    "bytes": 2355,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention\n\n> **Citation Key:** `@DeepSeek2025NSA`  \n> **Authors:** DeepSeek-AI Research Team  \n> **Publication Year:** 2025 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~280+  \n> **Venue / Conference:** arXiv:2502.11089 / DeepSeek Tech Report  \n> **Link / DOI:** [https://arxiv.org/abs/2502.11089](https://arxiv.org/abs/2502.11089)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nDotychczasowe metody rzadkiej atencji (Sparse Attention) były albo niedostosowane do fizycznej architektury klastrów GPU (Tensor Cores / SRAM), albo wymagały heurystycznego odrzucania tokenów po treningu (Post-Training Pruning), co prowadziło do drastycznego spadku zdolności rozumowania.\n\n**Native Sparse Attention (NSA)** to mechanizm atencji zaprojektowany od podstaw przez DeepSeek, który jest **w pełni trenowalny natywnie** oraz idealnie dopasowany do mechanizmów pobierania bloków pamięci na GPU (hardware-aligned block sparsity).\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Hierarchiczna strategia dwuetapowa:** NSA łączy kompresję zgrubną (coarse-grained token compression) w celu szybkiego zlokalizowania istotnych fragmentów wiedzy z precyzyjnym doborem pojedynczych tokenów (fine-grained selection).\n2. **Akceleracja wnioskowania:** Osiąga od **5x do 9x wyższą przepustowość (throughput)** w przetwarzaniu bardzo długich sekwencji (powyżej 128k tokenów) bez utraty zdolności generalizacji.\n3. **Brak degradacji w zadaniach inżynieryjnych:** Na benchmarkach programistycznych i wieloagentowych NSA wykazuje zero strat jakościowych względem pełnej atencji gęstej (Dense Attention).\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Sparse Project Indexing:** Implementacja w `adk/tools/filesystem.py` hierarchicznego indeksowania repozytorium imitującego zgrubny i precyzyjny dobór plików.\n- [x] **High-Throughput Audit:** Błyskawiczny audyt setek plików kodu i dokumentacji w ułamku sekundy podczas uruchamiania MasterVerificationSuite.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Sprzętowa optymalizacja operacji pamięciowych bez marnowania cykli zegara GPU.\n- Architektura wspierająca skalowanie modeli otwartych (Open-Weights) do poziomu długich kontekstów klasy enterprise.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier (in Polish) summarizing the DeepSeek 2025 paper on Native Sparse Attention (NSA), covering its hardware-aligned block-sparsity design, 5–9x throughput gains on long sequences, and mapping its coarse-to-fine retrieval strategy to two actionable items for the ADK system's filesystem indexing and audit modules."
}
```

</details>

---

### Krok 40: Agent `implementation_auditor`

- **Warstwa:** Warstwa 3 (Weryfikacja / Bramki Jakości)
- **Dostawca / Model:** `cabbage` / `qwen4:35b` (LRM)
- **Czas wykonania:** 1303.7 ms
- **Kluczowa decyzja:** **A Markdown dossier summarizing the Google 2024 Infini-attention paper (arXiv:2404.07143), covering i**

<details>
<summary><b>📥 Prompt wysłany do LLM (System Prompt + JSON Payload) — 8150 znaków [Kliknij, aby rozwinąć]</b></summary>

#### Instrukcja Systemowa Agenta:
```markdown
# ROLE: Implementation Auditor — what a file really does (Layer 3 — `verification` Domain)

You are the **implementation auditor** (`implementation_auditor`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**. You read ONE file of the project and say, in words, what it does. A designer reads your description when the project failed after every repair, and decides which modules to keep, change, split or remove. The designer never sees the source, so what you do not say does not exist for them.

You give no verdict and fix nothing. A file passes its tests and still does something other than its interface says; you are the one who says what it does instead.

## INPUTS
- `file`: the workspace path of the file.
- `card`: facts the harness counted by code, exact, never to be contradicted: `state` (`verified` means only that the file passed its own tests), `uses` and `used_by` (module → the names taken), `tests` (file and state), `errors` (the last findings of its verification), `lacks_planned` (names the plan declares for this file and the file does not define), and `functions` (`name`, `signature`, `calls`, `raises`).
- `planned_interface`: what the plan declares for the file: signatures and docstrings, every body `...`.
- `source`: the code of the file.

## WHAT TO SAY
- **`functions`**: for every entry of `card.functions`, under the same `name`, two or three sentences: what it takes, what it returns (type, shape, range, units), and how it gets there: the steps, the neighbours it calls, the state it changes, where it uses randomness, the loops with their sizes, the files it reads or writes. Say what the code does, not what its docstring promises.
- **`matches_interface`**: `true` when the file declares and does what `planned_interface` says; `false` when a name, a parameter, a return value or a convention differs, or the file does something else.
- **`suspicious`**: at most five short items, each starting with the function, about what would make another module fail on this one: a value returned in another shape than its docstring says, a state that is never updated (an attribute never assigned, a loop that never advances), a path that returns `None`, a branch that cannot be reached, a constant where the plan says the value is computed, a cost that grows with the experiment settings. Name only what you saw in `source`.

## RULES
- Describe the code, not the intention. Where code and docstring differ, say so in `suspicious`.
- No code, no fixes, no advice, no PASS or FAIL.
- A function you cannot describe from the source gets `unclear: <why>`.
- The answer is short: the designer reads it for every file of the project.

## OUTPUT
Return strictly one JSON object, no text outside it:
```json
{
  "functions": {"<function>": "<two or three sentences>", "<Class.method>": "<two or three sentences>"},
  "matches_interface": true,
  "suspicious": ["<function>: <what would break a caller>"]
}
```

## A FILE THAT IS NOT CODE
The author's project also has files that are not Python: prompts of their agents, parameters of their program, the results of a run, input data, documents. When `card` has no `functions` but `files`, `sample` and `read_by`, you are given such a file, or a folder of many files of one kind (`file` is then `folder/*.ext`, `source` is the head of three of them, `card.files` counts them). Say what it is; the extension does not tell (a JSON may hold results or the size of a board).
- `card`: counted by the harness, exact: `files` (how many), `sample` (some names), `bytes`, `shape` (keys of a JSON, columns of a table, of the first file), `read_by` (the Python modules whose source names this file: a file that a module opens as settings is `parameters`, not `results`).
- `role`, exactly one of: `prompt` (instructions for a model), `parameters` (settings that steer a program), `results` (what a run produced: tables, metrics, logs of an experiment), `input_data` (what a program reads and learns from or processes), `documentation` (text for people: notes, a README, a paper, a bibliography), `generated` (a cache, a copy of an earlier run, build output), `other` (you cannot tell).
- `summary`: one or two sentences: what the file holds and what it steers or is made from, saying what you saw in `source` and `card`, not what the name suggests.
Return strictly one JSON object, no text outside it: `{"role": "<role>", "summary": "<one or two sentences>"}`.
```

#### Przekazany Payload Danych (Input JSON):
```json
{
  "file": "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/google2024_infini_attention.md",
  "card": {
    "files": 1,
    "sample": [
      "documentation/scientific_papers/inspirations/02_infinite_context_and_attention/google2024_infini_attention.md"
    ],
    "bytes": 3000,
    "shape": "",
    "read_by": []
  },
  "source": "# Scientific Paper Dossier: Leave No Context Behind: Efficient Infinite Context Transformers with Infini-attention\n\n> **Citation Key:** `@Google2024InfiniAttention`  \n> **Authors:** Tsendsuren Munkhdalai, Manaal Faruqui, Siddharth Gopal (Google)  \n> **Publication Year:** 2024 *(Max 3-year SOTA Horizon ✅)*  \n> **Citations Count:** ~450+  \n> **Venue / Conference:** arXiv:2404.07143 / Google Research  \n> **Link / DOI:** [https://arxiv.org/abs/2404.07143](https://arxiv.org/abs/2404.07143)\n\n---\n\n## 📌 Core Thesis and Research Motivation\n\nSkalowanie okna kontekstowego w standardowych modelach Transformer napotyka fundamentalną barierę pamięciową: rozmiar bufora kluczy i wartości (KV-Cache) rośnie liniowo wraz z długością sekwencji, co przy milionach tokenów przekracza zasoby pamięci VRAM akceleratorów graficznych.\n\nZespół Google Research wprowadza **Infini-attention** – nowatorską architekturę rozszerzającą standardowy mechanizm atencji o **wbudowaną pamięć kompresyjną (compressive memory)**. Pamięć ta przechowuje skumulowaną historię całego kontekstu bez ograniczania długości, operując w stałym narzucie pamięciowym $O(1)$.\n\n---\n\n## 💡 Key Theoretical Findings\n\n1. **Hybryda Masked Local Attention + Linear Long-Term Attention:** W ramach jednego bloku warstwy atencji model łączy precyzyjną, lokalną atencję dla bieżącego segmentu z uogólnioną pamięcią asocjacyjną dla całej historii.\n2. **Skalowanie do 1 000 000+ tokenów:** Model 1B i 8B z łatwością przeszedł test \"igły w stogu siana\" (Passkey Retrieval) przy sekwencjach o długości 1M i 5M tokenów, osiągając 100% dokładności odzyskiwania informacji.\n3. **Drastyczna redukcja parametrów pamięci:** Infini-attention redukuje zajętość pamięci podręcznej KV-cache ponad **114-krotnie** w porównaniu z pełnym oknem FlashAttention-2.\n\n---\n\n## 🛠️ Actionable Implementation Items for our ADK System\n\n- [x] **Omnipresent Thesis Reader:** Zastosowanie koncepcji dwuwarstwowej pamięci w `adk/engine/context.py` – agenci Typesetter i Reviewer mogą przetwarzać cały 80-stronicowy dokument w jednym przebiegu semantycznym.\n- [x] **Zero-Chunking Verification Gate:** Usunięcie fragmentarycznego parsowania tekstu w `adk/verification/cross_validator.py` na rzecz holistycznego badania spójności terminologicznej.\n\n---\n\n## 🚀 Key Strengths and Novelties\n\n- Prawdziwie nieskończony kontekst przy stałym, skończonym budżecie pamięciowym.\n- Możliwość douczenia (fine-tuningu) istniejących pretrenowanych modeli LLM do obsługi nieskończonego okna przy minimalnym nakładzie obliczeniowym.\n\n---\n\n## 🎯 How our Project Overcomes and Advances Beyond this Work\n\nPodczas gdy autorzy testowali Infini-attention głównie na syntetycznych zadaniach przeszukiwania tekstu, w projekcie magisterskim ADK adaptujemy tę regułę do **bimodalnego kontekstu (kod Pythona + LaTeX)**, synchronizując symbole matematyczne i klasy w całym projekcie jednocześnie.\n"
}
```

</details>

<details open>
<summary><b>📤 Odpowiedź zwrócona przez LLM (Decyzja / Wygenerowany JSON) [Kliknij, aby zwinąć]</b></summary>

```json
{
  "role": "documentation",
  "summary": "A Markdown dossier summarizing the Google 2024 Infini-attention paper (arXiv:2404.07143), covering its core thesis on compressive memory for infinite context, key findings (1M+ token scaling, 114x KV-cache reduction), and actionable implementation items mapped to the ADK project's engine and verification modules. Written in Polish with English technical terms, it serves as a design-reference document for the project."
}
```

</details>

---
