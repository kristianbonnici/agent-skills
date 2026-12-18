# `scripts/audit-run` reference

`scripts/audit-run` is strictly read-only: it never mutates files inside a run directory or follows symlinks.

## Single-run audit

```sh
audit-run <run directory> [--round <N|latest>] [--json]
```

Inspects `facts.json`, `watch.json`, `report/costs.json` (or `facts.costs.file` inside the run directory), `report/summary.txt`, `times.log`, `usage/providers.jsonl`, and gate-artifact `review*/` folders locally and under `computers/`.

### Annotated counted-spend cost checks (`L-KP46`)

Run-wide and round-scoped cost checks (`review_cost_share`, `single_task_cost_outlier`, `unmerged_task_spend`, and `review_exceeds_task_cost`) hard-skip with `[report-sanity]` `costs_incomplete_denominator` **only** when the counted denominator is unusable or structurally incomplete:

- missing or non-object `totals` or `totals.by_role`;
- `totals.total` missing, non-numeric, or `<= 0`;
- `totals.orchestrator_counted` is not `true`;
- `totals.computers_missing` is non-empty (or invalid);
- invalid types or negative values in `totals.malformed`, `totals.malformed_unplaced`, `totals.incomplete`, `totals.threads_not_counted`, or `totals.uncounted_by_role`.

When those hard guards pass and some threads are uncounted (`totals.incomplete` non-empty or `totals.threads_not_counted` non-zero), all cost checks **still run** against counted spend (`totals.total` / `totals.by_role` / counted owner lines) and append an inline caveat — e.g. `(1 uncounted: reviewer)` or `(2 uncounted: 1 reviewer, 1 task)` — combined cleanly with `(N record(s) skipped)` when malformed log records were also skipped. Coverage gaps record the uncounted-thread caveat without emitting a false `costs_incomplete_denominator` suppression.

Role breakdown lookup order:

1. `totals.uncounted_by_role` (`run-costs` 5.55.0+ schema), when non-empty.
2. Uncounted non-`included` rows in scoped `lines` (`usd is None` and not `included`), grouped by `role`.
3. `sum(totals.threads_not_counted.values())` (or `sum(totals.incomplete.values())` / `len(totals.incomplete)`) as generic `N uncounted`.

### Unmerged / stopped-spend rollup

Under `[cost-or-task-outlier]` (`reason: "unmerged_task_spend"`), `audit-run` sums all counted `(task + reviewer + helper)` spend for logical tasks whose final outcome in `facts.json` (falling back to `watch.json` when absent) is non-merged and non-`done` (`ready`, `blocked`, `stopped`, `parked`, `failed`, `replaced`):

- Relaunched attempts (`replaces` and `<task>-prev*`) merge into their canonical logical task via `build_task_owner_resolver`, so a replaced predecessor whose successor later `merged` is counted as merged, while a replaced predecessor whose successor ended `stopped` rolls once into that logical task's unmerged total.
- Completed `"done"` tasks and intentional `"leave on branch"` tasks (`watch.json` `ready_reason: "leave on branch"`, or explicit run-level leave-on-branch policy) are excluded.
- **Formula:** `unmerged_usd / totals.total >= 0.25` (same `totals.total` denominator as `review_cost_share` and `single_task_cost_outlier`). Flags the percentage, dollar total, total counted spend, per-task dollar breakdown sorted descending, and any uncounted/skipped caveat.

## Multi-run `--totals` mode

```sh
audit-run --totals [--since YYYY-MM-DD] [--runs-dir <dir>] [--json]
```

Scans completed run directories under `--runs-dir` (default `${XDG_STATE_HOME:-~/.local/state}/agent-skills/long-horizon-orchestrator`) that hold valid `facts.json`, `report/costs.json`, and/or `watch.json` with `finished`. Symlinks are skipped, malformed JSON files are noted and skipped without failing, and 0 matching runs exits `0` with an informative message. `--since YYYY-MM-DD` filters runs whose start or end date (from `facts.json`, `watch.json`, run folder name `*-YYYYMMDD-*`, or fallback `review.json` dates) is on or after `YYYY-MM-DD`; malformed dates exit `2`.

Prints two Markdown tables by default (or structured JSON with `--json`):

1. **Task-author convergence & cost by `model × level`:** groups completed logical tasks by normalized cross-harness author model (`facts.json` `agent`/`harness`, `review.json` `author`, `watch.json` `model`, or `costs.json` task line `model`) and review level (`Deep`, `Standard`, `Light`, or `unreviewed`). Reports `Tasks (n)`, `1st-pass %` (reviewed tasks whose first non-rework gate passed without any stopped gate or rework folder), `Merge %` (`merged`/`done`), `Avg rounds`, `Median $/merged` (counted `task + reviewer` USD per merged/done task), and `Median min` (worked minutes from `worked_minutes` or `turns`), followed by a one-line observational caveat noting non-random task routing.
2. **Orchestrator run-health trends:** one chronological row per run plus an overall summary row reporting `Run`, `Date`, `Tasks (merged/total)`, `Unmerged spend %`, `Review spend %`, `Avg rounds/gate`, and `Fable opinions` (orchestrator Fable second opinions from `facts.json` `run.helpers` and `costs.json` orchestrator helper lines, deduplicated across sources). Spend percentages evaluated with partial uncounted threads are marked `*`.
