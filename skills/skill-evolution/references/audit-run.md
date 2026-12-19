# `scripts/audit-run` reference

`scripts/audit-run` is strictly read-only: it never mutates files inside a run directory and never follows symlinks (rejecting leaf symlinks on `<run directory>` and `--runs-dir`, paths crossing a symlink before `..`, and any symlinked files or subdirectories inside scanned folders).

## Single-run audit

```sh
audit-run <run directory> [--round <N|latest>] [--json]
```

Inspects `facts.json`, `watch.json`, `report/costs.json` (or `facts.costs.file` inside the run directory), `report/summary.txt`, `times.log`, `usage/providers.jsonl`, and gate-artifact `review*/` folders locally and under `computers/`.

### One shared label scanner

Every author, model and reviewer label goes through one single-pass, O(N) scanner (`parse_label`, `reviewer_key`, `normalize_author_model`, `effort_rank`, and whole-token `model_token_flags`) owned by sibling `review-gate/scripts/review-records` and imported via `load_review_records`, so `review-records` and `audit-run` never disagree on a label:

- Trailing commentary after ` — `, ` – ` or `;` is cut without Markdown `|` escaping; `Harness (T3) · Model` keeps the model side; one linear prefix pass consumes leading hosts (`Claude Code `, `Antigravity (T3) `, `T3 Codex `, `OpenCode `), pure annotation/tier/effort `(...)` groups before or between them (`T3 (high) OpenCode GLM-5.3 (Flash)` → `GLM-5.3 Flash` at `high`; `Antigravity (xhigh) T3` → bare harness `Antigravity` at `xhigh`), and leading provider/maker path prefixes (`antigravity/`, `opencode/`, `anthropic/`, `google/`, `deepseek/`, `openrouter/deepseek/`, `kimi-for-coding/`) plus trailing slash or OpenRouter colon tier markers (`/free`, `/go`, `:free`, `:go`) while leaving suffix effort tokens in place in textual order (`opencode/glm-5.3 (Flash)` → `GLM-5.3 Flash`, `antigravity/gemini-4-helium/go` → `Gemini Helium (Go)`, `glm-5.3:free` → `GLM-5.3 (free)`, `deepseek/deepseek-v4` → `DeepSeek V4`, `gemini-helium-xhigh/high` → `Gemini Helium` at `high`, `gemini-helium-xhigh/default` → `Gemini Helium` with unstated effort, while non-provider slash names such as `Helium/Neon`, `Qwen3/Coder`, `foo/bar`, and `free/Go models` stay intact). A host followed by no model names only its harness, the last one other than `T3` (`reviewer_key` returns the harness name; `normalize_author_model` returns `None`).
- Each `(...)` group is read part by part: `free` / `go` set the tier (` (free)` wins over ` (Go)`); an effort-only part states the effort; any other one-word part is classified cleanly as identity vs note:
  - multi-word parts (`(fresh look)`) and harness or gate-level annotations (`T3`, `Codex`, `Light`, `Standard`, `Deep`) are always notes;
  - dotted versions (`5.5`, `V4.1`, `K3.1`) stay after any name word (`Claude Sonnet (5.5)`, `DeepSeek Flash (V4.1)`, `Kimi Pro (K3.1)`), while a bare integer (`4`) stays only right after a lone unversioned family word (`Gemini (4) (Neon)`) and is dropped as a note elsewhere (`Claude Opus 5.5 (2)`, `Gemini Helium (2)`);
  - whole-token specific model words (`Helium`, `Hydrogen`, `Neon`, `Opus`, `Sonnet`, `Haiku`, `Fable`, `Sol`, `Terra`) stay while no specific model is named yet (`Gemini (Helium)`, `Gemini (T3, Helium)`, `Antigravity (Helium, Go, high)`, `gemini (helium)`), never after another specific model (`Gemini Helium (Neon)`, `Claude Opus 5.5 (Neon)`) and never inside hyphenated notes (`helium-backup`, `kimi-out`); whole-token free-family words (`Kimi`, `DeepSeek`, `GLM`) or `GPT-<ver>` stay after a bare host (`OpenCode (Kimi, Go)`);
  - any other capitalized plain word (`Carbon`, `Flash`, `Pro`, `Mini`, `Coder`) stays only after a lone family or role word with no specific model yet (counting alphanumeric family words such as `o3` and `Qwen3` as name words, and version tokens such as `4`, `6.2`, `V4.1`, `K3.1`, `V4` as versions): `Orchestrator (Carbon)`, `GLM-5.3 (Flash)`, `o3 (Mini)` and `Qwen3 (Coder)` keep it, while lowercase, numbered or hyphenated notes (`fresh`, `trial`, `retry`, `r2`, `1M`, `helium-backup`) and notes after named models (`Opus 5.5 (fresh)`, `Claude Sonnet 5.5 (Fresh), high`, `Codex GPT-6.2 Sol (retry), medium`) are dropped.
- A comma whose clause opens with an effort phrase ends the model text and states that clause's **final** effort, through transitions of any length in any arrow form (`, high → xhigh`, `, high -> xhigh`, `, high->xhigh`, `, high > xhigh` state `xhigh`; `, xhigh -> high` states `high`; `, low → medium → high → extra high → above extra high` states `xhigh`). Comma clauses and `(...)` parts share one separator definition (whitespace, `/`, `-`, `->`, `>`, `→`), so `(xhigh > high)` states `high`.
- The effort is the last one stated in text order (body groups/clauses, else trailing suffix effort stripped right-to-left across `-`, `/` and eligible space-separated phrases, else prefix-group effort); bare space-separated `Max` / `Ultra` on display names (`Qwen3 Max`, `GPT-5.1 Codex Max`, `Gemini Ultra`) stay part of the model name, a trailing bare `above` states nothing (`gemini-helium-xhigh-above` states `xhigh`), and `default` overrides earlier efforts to unstated (`None`). Efforts rank `low` < `medium` < `high` < `xhigh` (= `extra high`, `extra-high`, `above extra high`) < `max` < `ultra` / `ultracode` / `ultrathink`.
- Known model slugs and display forms canonicalize to one identity shared across `reviewer_key`, `classify_reviewer`, `is_free_timed_reviewer`, and `normalize_author_model` (`Claude Code Opus 5.5` → `Claude Opus 5.5`, `claude-opus-5` → `Claude Opus 5`, `claude-3-5-sonnet-20241022` → `Claude Sonnet 3.5`, `Gemini 4 Helium` / `gemini-4-helium` / `Antigravity (T3) · Gemini (Helium) (xhigh)` → `Gemini Helium`, `deepseek-r1` → `DeepSeek R1`, `GLM 5.3 Flash` → `GLM-5.3 Flash`; `CLAUDE_SLUG_RE` strips hyphenated build/date suffixes only so trailing punctuation such as unclosed `(` is preserved). Classifier matching uses whole whitespace/slash tokens plus family-prefixed slug structure (`deepseek-chat`, `kimi-latest`) so hyphenated notes (`helium-backup`, `kimi-out`) never hijack a reviewer's class or free-timed allowance.
- The scan is strictly linear O(N): even 400,000 unclosed `(` or a 60,000-step transition finish well under a second. If `audit-run` is ever copied standalone outside the repository without sibling `review-records`, it never guesses model classes or author models (`classify_reviewer` returns `"other"`, `normalize_author_model` returns `None`), reports an explicit `"review-records unavailable"` coverage gap covering both skipped cap checks and skipped label classification/normalization in single-run and `--totals` modes, and leaves `--totals`'s `by_model_level` table empty while keeping run-health trends intact.

### Reviewer tier classification

`audit-run` classifies each reviewer and `skipped` entry once via `classify_reviewer` (used across `reviewer-tail`, paid-reviewer skew, `zero-yield-slot`, and `free_reviewer_tail_allowance`):

- **Paid (`"paid"`):** `Opus`, `Sonnet`, `Sol`, `Terra`, `Neon`, `GPT-*`, Codex entries, **Gemini Helium at `xhigh` or above** (`xhigh`, `extra high`, `max`, `ultra*`, in plain, parenthetical-codename or slug form, at any level, including Light cross-reviewer fallbacks, or unstated / `default` effort on Standard/Deep gates), plus historical `Gemini 4 Hydrogen` on `< 8.5.0` Deep gates. Never governed by the 3-minute post-paid free-slot cap.
- **Free (`"free"`):** non-Helium/non-Hydrogen OpenCode entries, `(free)` / `(Go)` tagged entries, `DeepSeek`, `GLM`, `Haiku`, and `Kimi`. Optional free-timed models (OpenCode flash free/Go, Haiku, etc.) share the 3.5-minute round-1 post-paid allowance on Standard/Deep; `Kimi K3.1 Pro (Go)` is paid-timed and stays on the 2.0-minute threshold.
- **Other / Light (`"other"`):** **Gemini Helium at `high` or below** (`low`, `medium`, `high`, or unstated / `default` effort on Light gates) alongside historical **`Gemini 4 Hydrogen`** (`>= 8.5.0` or non-Deep). Resolved before generic `(free)` / `(Go)` / `opencode` rules so neither Helium nor Hydrogen is ever treated as free-timed or granted the 3-minute post-paid cap.

### Annotated counted-spend cost checks (`L-KP46`)

Run-wide and round-scoped denominator checks (`review_cost_share`, `single_task_cost_outlier`, and `unmerged_task_spend`) hard-skip with `[report-sanity]` `costs_incomplete_denominator` **only** when the counted denominator is unusable or structurally incomplete (task-level `review_exceeds_task_cost` still evaluates complete task pairs independently):

- missing or non-object `totals` or `totals.by_role`;
- `totals.total` missing, non-numeric, or `<= 0`;
- `totals.orchestrator_counted` is not `true`;
- `totals.computers_missing` is non-empty (or invalid);
- invalid types or negative values in `totals.malformed`, `totals.malformed_unplaced`, `totals.incomplete`, `totals.threads_not_counted`, or `totals.uncounted_by_role`.

When those hard guards pass and some threads are uncounted or partially qualified (`totals.incomplete` non-empty or `totals.threads_not_counted` non-zero), all cost checks **still run** against counted spend (`totals.total` / `totals.by_role` / counted owner lines) and append an inline caveat — e.g. `(1 uncounted: reviewer)`, `(2 uncounted: 1 reviewer, 1 task)`, or `(1 partial)` for priced-but-qualified sessions — combined cleanly with `(N record(s) skipped)` when malformed log records were also skipped. Non-finite/overflowing cost ratios are skipped with a coverage gap rather than emitting invalid JSON. Coverage gaps record the uncounted/partial caveat without emitting a false `costs_incomplete_denominator` suppression.

Role breakdown lookup order:

1. `totals.uncounted_by_role` (`run-costs` 5.55.0+ schema), when non-empty.
2. Scoped `lines` when present: deduplicates non-`included` `usd is None` rows by `thread` ID per `role` for uncounted threads, and separately counts distinct priced non-`included` threads with a `missing` qualification as `partial` (without mislabeling them as uncounted).
3. When `lines` is absent: `sum(totals.threads_not_counted.values())` as generic `N uncounted`; when `threads_not_counted` is explicitly `{}` while `totals.incomplete` is non-empty, reports `totals.incomplete` as `N partial`, else falls back to `totals.incomplete` as generic `N uncounted`.

### Unmerged / stopped-spend rollup

Under `[cost-or-task-outlier]` (`reason: "unmerged_task_spend"`), `audit-run` sums all counted `(task + reviewer + helper)` spend for logical tasks whose final outcome in `facts.json` (falling back to `watch.json` when absent) is non-merged and non-`done` (`ready`, `blocked`, `stopped`, `parked`, `failed`, `replaced`):

- Relaunched attempts (`replaces` and `<task>-prev*`) merge into their canonical logical task via `build_task_owner_resolver`, so a replaced predecessor whose successor later `merged` is counted as merged, while a replaced predecessor whose successor ended `stopped` rolls once into that logical task's unmerged total.
- Completed `"done"` tasks and intentional `"leave on branch"` tasks (`watch.json` `ready_reason: "leave on branch"`) are excluded.
- **Formula:** `unmerged_usd / totals.total >= 0.25` (same `totals.total` denominator as `review_cost_share` and `single_task_cost_outlier`). Flags the percentage, dollar total, total counted spend, per-task dollar breakdown sorted descending, and any uncounted/partial/skipped caveat.

## Multi-run `--totals` mode

```sh
audit-run --totals [--since YYYY-MM-DD] [--runs-dir <dir>] [--json]
```

Scans completed run directories under `--runs-dir` (default `${XDG_STATE_HOME:-~/.local/state}/agent-skills/long-horizon-orchestrator`). When a valid `watch.json` is present, it must carry a non-empty `finished` timestamp (so active or reopened multi-round runs whose `watch.finished` was cleared are excluded even if prior-round `facts.json` or `report/costs.json` remain on disk); when `watch.json` is absent, valid `facts.json` or `report/costs.json` qualifies the run. Symlinks are refused/skipped, malformed JSON files are noted and skipped without failing, and 0 matching runs exits `0` with an informative message. `--since YYYY-MM-DD` filters runs whose start or end date (from `facts.json`, `watch.json`, run folder name `*-YYYYMMDD-*`, or fallback `review.json` dates) is on or after `YYYY-MM-DD` (runs with no derivable date are excluded under `--since`); malformed dates exit `2`.

Prints two Markdown tables by default (or strictly valid JSON with `--json`):

1. **Task-author convergence & cost by `model × level`:** groups completed logical tasks by normalized cross-harness author model (`facts.json` `agent`/`harness`, `review.json` `author`, `watch.json` `model`, or `costs.json` task line `model`; the one label parser above drops reasoning-effort phrases inside `(...)` or after a comma, keeps `(free)` / `(Go)` as the tier, keeps one-word codenames as words, and normalizes both versioned and versionless Gemini slugs: `Antigravity (T3) · Gemini 4 (Neon)` and `Gemini 4 Neon (high → xhigh)` become `Gemini 4 Neon`, while Helium, which the gate names without a generation, is `Gemini Helium` in every form: `gemini-helium`, `gemini-helium-xhigh`, Antigravity's `gemini-4-helium`, `gemini-4-helium-high`, `gemini-4-helium-xhigh`, `antigravity/gemini-4-helium`, `Gemini 4 Helium` and `Antigravity (T3) · Gemini Helium (High)`; Neon and Hydrogen keep their generation) and review level (`Deep`, `Standard`, `Light`, or `unreviewed`). Reports `Tasks (n)`, `1st-pass %` (share of reviewed tasks whose first non-rework gate passed without any stopped gate or rework folder — a multi-round passing gate counts as 1st-pass, while per-gate round counts appear in `Avg rounds`), `Merge %` (`merged`/`done`), `Avg rounds`, `Median $/merged` (counted `task + reviewer` USD per merged/done task), and `Median min` (worked minutes from `worked_minutes` or `turns`), followed by a one-line observational caveat noting non-random task routing.
2. **Orchestrator run-health trends:** one chronological row per run plus an overall summary row reporting `Run`, `Date`, `Tasks (merged/total)`, `Unmerged spend %`, `Review spend %`, `Avg rounds/gate`, and `Fable opinions` (orchestrator Fable second opinions from `facts.json` `run.helpers` and `costs.json` orchestrator helper lines, deduplicated across sources). Spend percentages (both per-run and overall) that incorporate runs with uncounted or partial-coverage threads are marked `*`.
