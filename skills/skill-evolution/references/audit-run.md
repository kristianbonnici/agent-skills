# `scripts/audit-run` reference

`scripts/audit-run` is strictly read-only: it never mutates files inside a run directory and never follows symlinks (rejecting leaf symlinks on `<run directory>` and `--runs-dir`, paths crossing a symlink before `..`, and any symlinked files or subdirectories inside scanned folders).

## Single-run audit

```sh
audit-run <run directory> [--round <N|latest>] [--json]
```

Inspects `facts.json`, `watch.json`, `report/costs.json` (or `facts.costs.file` inside the run directory), `report/summary.txt`, `times.log`, `usage/providers.jsonl`, and gate-artifact `review*/` folders locally and under `computers/`.

### One label parser

Every author, model and reviewer label goes through one single-pass, O(N) parser (`parse_label`), which `reviewer_key`, `_reviewer_effort`, `classify_reviewer` and `normalize_author_model` all share, so they never disagree on a label:

- Trailing commentary after ` — `, ` – ` or `;` is cut; `Harness (T3) · Model` keeps the model side; leading hosts (`Antigravity (T3) `, `T3 Codex `, `OpenCode `) are dropped before the scan and again after it when a group stood between two (`T3 (high) Codex GPT-6.2 Sol` keys as `GPT-6.2 Sol`). A host followed by no model names only its harness, the last one other than `T3` (`Antigravity (high)`, `T3 Codex (high)` key as `Antigravity`, `Codex`); one whose `(...)` parts hold a version or a classifier model word keys as that model (`Antigravity (Helium, Go, high)` is `Helium (Go)`), while any other word there is a note (`Antigravity (Carbon)` names only the harness). A provider path (`antigravity/`, `google/`) stays in the reviewer key and is dropped by `normalize_author_model` from the model's first word, after a trailing `/<effort>` is gone (`gemini-helium/extra high` is `Gemini Helium` at `xhigh`).
- Each `(...)` group is read part by part: `free` / `go` set the tier (` (free)` wins over ` (Go)`); an effort-only part states the effort; any other one-word part is sorted by what it is, then by where it stands:
  - a harness or gate level (`T3`, `Codex`, `Light`) annotates and is never the model;
  - a bare version (`5.5`, `4`; a numbered note such as `r2`, `retry2` or `1M` is a word) or a word the reviewer classifier keys on (`Helium`, `Hydrogen`, `Neon`, `Sol`, `Opus`, `Kimi`, ...) is always the model, wherever it stands, so no note or prefix before it can cost a reviewer its class (`Gemini (fresh) (Helium) (Go)` keys as `Gemini fresh Helium (Go)`, still Helium);
  - any other word is the model only after a lone family or role word, while the text before names no model yet (one name word; versions such as `4`, `6.2`, `V4.1` are not name words): `Gemini (Carbon)`, `Orchestrator (Carbon)` and `GLM-5.3 (Flash)` keep it, while `Claude Sonnet 5.5 (fresh), high` and `Codex GPT-6.2 Sol (retry), medium` key as `Claude Sonnet 5.5` and `GPT-6.2 Sol`. A family word with only a version (`Opus 5.5`, `GLM-5.3`, `Kimi K3.1`) is one name word, so a note after it stays (`Opus 5.5 (fresh)` keys as `Opus 5.5 fresh`, `GLM-5.3 (fresh)` totals as `GLM-5.3 Fresh`), and a note before a variant takes the variant's place (`GLM-5.3 (fresh) (Flash)` keys as `GLM-5.3 fresh`): a separate key, never a lost class.
  - Multi-word parts are always notes (`(fresh look)`).
- A comma whose clause opens with an effort phrase ends the model text and states that clause's **final** effort, through transitions of any length in any arrow form (`, high → xhigh`, `, high -> xhigh`, `, high->xhigh`, `, high > xhigh` state `xhigh`; `, xhigh -> high` states `high`; `, low → medium → high → extra high → above extra high` states `xhigh`). Comma clauses and `(...)` parts share one separator definition (whitespace, `/`, `-`, `->`, `>`, `→`), so `(xhigh > high)` states `high`.
- The effort is the last one stated, in text order, else a trailing slug effort (`gemini-helium-xhigh`); a trailing bare `above` states nothing, so `gemini-helium-xhigh-above` states `xhigh`. `default` is unstated effort, as if none were given.
- Efforts rank `low` < `medium` < `high` < `xhigh` (= `extra high`, `extra-high`, `above extra high`) < `max` < `ultra` / `ultracode` / `ultrathink`.
- The scan only moves forward, skips each `(...)` group whole, reads each comma clause's effort chain word by word with at most three words of lookahead, stopping before the next delimiter, and sorts each `(...)` part once, so even 400,000 unclosed `(` or a 60,000-step transition take well under a second.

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
