# skill-evolution changelog

## 1.7.0 (2026-12-07)

- **Mechanical post-run audit script (`scripts/audit-run`) and leaner Section 2 audit (`L-X8BV`):** added a read-only Python 3 stdlib script `skills/skill-evolution/scripts/audit-run <run directory> [--json]` anchored to a single root directory descriptor (`O_DIRECTORY | O_NOFOLLOW` traversal and `O_NONBLOCK` regular-file reads for symlink/FIFO safety) that inspects `facts.json`, `report/costs.json`, `report/summary.txt`, `times.log`, and every local and collected remote `computers/<computer>/**/review*/review.json` record (strictly validating consumed fields and reporting missing, malformed, incomplete, symlinked, or depth-truncated >6-level artifacts as coverage gaps instead of crashing). It deterministically flags:
  - `reviewer-tail` and `zero-yield-slot`: rounds stretched `> 2.0m` beyond the slowest paid reviewer (using optional per-pass reviewer timing when present, single-round exact bounds, or gate-wide lower bounds with an explicit attribution coverage gap when multi-round paid minutes prevent bounding), and optional/free reviewers in `>= 3`-paid Deep rounds that added `> 2.0m` tail latency or spent `>= 2.0m` in launched `skipped` attempts for `0` unique blockers;
  - `gate-churn`: stopped or `>= 3`-round gates with every round's actual blocker titles printed inline, version-aware non-blocker cap breaches (`non_blocker_cap_exceeded` on `gate >= 8.16.0`, with pre-8.16 extra zero-blocker rounds surfaced separately as `historical_extra_zero_blocker_round`), and post-gate rework folders (`review-fixup*`, `review-split*`);
  - `cost-or-task-outlier`: complete-denominator review spend `>= 35%`, single-task cost `> 40%` (`>= 3` tasks, relaunch attempts merged), complete task-level pairs where review cost exceeds task cost on `>= 2` tasks, and single-task wall-clock outliers (`> 40%` of round/run active span and `> 40%` of combined task time or `>= 2×` peer median across `>= 3` tasks);
  - `finish-phase-tail` and `report-sanity`: finish phases exceeding `5.0m` after the last task, `summary.txt` `longest wait` values exceeding the longest single round span or `60m` without matching a known within-round pause/sleep, and `review.json` / `costs.json` coverage gaps.
- **Tightened Section 2 ("Post-run efficiency audit"):** replaced the prose-only audit checklist with running `scripts/audit-run <run directory>` first and accounting explicitly for every flagged anomaly (`proposal`, `seen`, or `not an issue: <one-line reason>`) alongside the remaining judgment checks, reducing `SKILL.md` size while closing recurring prose-audit blind spots. Why: prose-only post-run self-audits repeatedly missed measurable inefficiencies already recorded on disk — optional 4th-slot free reviewers stretching Deep round 1 by 10+ minutes for 0 unique blockers, multi-round blocker loops whose titles pointed to rule friction, 8m+ finish-phase verification tails, and inter-round pauses inflating reported `longest wait`.
- **Tests and evidence:** extended `tests/skill-evolution-test` with synthetic fixture coverage for `scripts/audit-run` (clean run, tail/zero-yield slots, multi-round attribution gap, stopped/3-round inline titles, extra zero-blocker round and rework folders, pre-8.16 cap compatibility, complete vs. incomplete `costs.json`, relaunch cost merging, finish-phase tail, multi-round `longest wait` sanity, nested remote `computers/` records, traversal depth-limit gap, malformed JSON/field-type/symlink/FIFO safety, `--json`, and exit `2` on invalid run paths) and added `docs/skills/skill-evolution/evidence.md`.
- **Review (Standard, 2 rounds, 0 blockers in Round 2):** Codex GPT-6.2 Sol (`medium`) and Claude Sonnet 5.5 (`high`). Fixed in Round 1: multi-round paid `reviewer.minutes` attribution gap + optional per-pass timing, single-root-fd `O_DIRECTORY | O_NOFOLLOW` discovery and cost fallback, strict `review.json` field-type validation, relaunch attempt (`<task>-prev` / `replaces`) merging, version-aware `>= 8.16.0` non-blocker cap, remote depth-limit coverage gap, and `evidence.md` non-rechecked source annotation. Open follow-ups for post-merge: expose structured `longest wait` provenance from `run-charts` and share `review-gate`'s reviewer classifier (current `audit-run` implementation is a scoped stopgap); propagate `is_exact` on multi-round free reviewers in `zero-yield-slot`; union overlapping relaunch intervals in wall-clock merging; treat unreadable `gate` versions as pre-8.16 matching `review-records`; decide whether `review-gate/references/record.md` should adopt per-pass `reviewers[].round_minutes`; align `evidence.md` carried-over markers to `(not rechecked <date>: carried from docs/skills/skill-evolution/README.md)`; and restore full-path directory assertions plus positive relaunch/cap test fixtures in `tests/skill-evolution-test`.

## 1.6.0 (2026-12-06)

- **Close post-run efficiency audit blind spots (`L-QM9B`):** Section 2 ("Post-run efficiency audit") now flags single-task wall-clock or complete-cost outliers (for example >50% of run wall clock, review+fix+split rework dwarfing implementation, or stalling independent dependents behind one risky bundled item), inspects all `review*/review.json` folders per task (including `review-fixup*`, `review-split*`, and collected remote gate records or summaries) for multi-round same-subsystem blocker loops and post-gate fix-up, split, or ancestry rework alongside zero-blocker extra rounds, checks for high-risk or `Deep`-triggering changes bundled with routine work, and catches slow deterministic checks or test suites whose repeated runs across fix loops dominate task wall clock (routing project-side flakes and slow test infrastructure to "What needs you"). Why: in a passing multi-task run, a single outlier task that took over 70% of run wall clock across six review looks on one component, bundled a risky `Deep` change with routine fixes, and spent roughly an hour rerunning a passing-but-slow monolithic test suite slipped past the aggregate-only checks.
- **Fix `tests/skill-versions-test` line-ending parsing and git-less `PATH` handling (1.5.0 review follow-ups):** normalize `\r\n` and lone `\r` newlines to `\n` before front-matter parsing while keeping exact raw on-disk byte counts for size warnings and git deltas (with CRLF and lone-CR fixtures), guard git-history self-test fixtures with `shutil.which("git")` plus a git-less `PATH` `--root` fixture asserting `n/a (git unavailable)` and exit `0`, and document the soft `SKILL.md` size-budget warning in `AGENTS.md`.
- **Review (Standard, 1 round, 0 blockers):** Codex GPT-6.2 Sol (`medium`) and Claude Sonnet 5.5 (`high`). Open follow-ups for post-merge: convert discovered tool paths in `tests/skill-versions-test`'s git-less `PATH` fixture to absolute paths so relative `PATH` entries work; add a multi-task floor to the `>50%` wall-clock outlier example in `SKILL.md`; preserve finding titles/subsystems in remote compact review summaries, record per-invocation check counts/durations in handoffs and finish reporting, and move mechanical efficiency checks into `long-horizon-orchestrator`'s `run-charts` script.

## 1.5.0 (2026-12-05)

- **Soft `SKILL.md` size-budget warning in repo checks (`L-ZXPE`):** `tests/skill-versions-test` now emits a soft warning (still exiting `0`) whenever any `skills/*/SKILL.md` exceeds `20,480` bytes (`20 KB`) or `3,000` words, showing byte size, KB, word count, exceeded threshold(s), and byte delta against `HEAD` (when modified in the working tree) or `HEAD~1` (when committed, degrading gracefully when git history is unavailable).
- **Lean-edit rule for already-large skills (`L-ZXPE`):** Section 3.4 ("Write the change small") now explicitly requires that proposals editing an already-large skill above the size budget prefer replacing or tightening existing rules, moving rare fallback branches to `references/`, or using a script check over appending more prose to `SKILL.md`. Why: across incremental proposals, long-lived skills grew well past 20 KB and 3,000 words without a visible size signal, increasing prompt context cost on every run.
- **Review (Standard, 1 round, 0 blockers):** Codex GPT-6.2 Sol (`medium`) and Claude Sonnet 5.5 (`high`). Split the 1.5.0 changelog entry into separate bullets (no-logic nit). Open follow-ups for post-merge: restore universal-newline normalization before front-matter parsing in `tests/skill-versions-test` so CRLF `SKILL.md` files still pass while preserving raw byte sizing; make the default self-test run skip or guard git-backed fixtures when `git` is absent from `PATH` and add a `git unavailable` fixture.

## 1.4.1 (2026-12-05)

- **Tighten run-wide cost-share completeness guards and read collected remote review records (1.4.0 review follow-ups; paired with `long-horizon-orchestrator 5.28.0`):** in Section 2 ("Post-run efficiency audit"), before applying the ~35%+ run-wide review cost-share threshold, now also require `totals.malformed == 0`, `totals.orchestrator_counted` true, and `totals.total > 0` alongside empty `totals.incomplete` and `totals.computers_missing` (falling back to complete task-level pairs and the other checks when any accounting gap exists), and inspect remote `review*/review.json` copies or compact per-round summaries collected at remote finish under `<run directory>/computers/<computer>/` or in the ledger before falling back to aggregated handoff Review tables with a coverage-gap note.
- **Review (Standard, 1 round, 0 blockers — paired with `review-gate 8.17.0` and `long-horizon-orchestrator 5.28.0`):** Claude Opus 5.5 (`high`), Claude Sonnet 5.5 (`high`), and Kimi K3.1 Pro (Go, `high`; Codex short). Open nit: standardize one path and schema for machine-thread remote review summaries (e.g., `computers/<name>/<task>/review-summary.json`).

## 1.4.0 (2026-12-05)

- **Post-run efficiency audit for completed orchestrator runs (`L-Q4C8`; paired with `long-horizon-orchestrator 5.27.0`):** Section 2 ("Collect incidents") now treats systematic overhead on passing runs (any role or phase whose cost or time is out of proportion to what it produced or caught) as collectable incidents and inspects finished run metrics (`report/costs.json` when present, `times.log`, `facts.json`, each task's `review*/review.json` — or handoff Review sections for remote tasks without local gate folders, noting coverage gaps — and handoff check sections) alongside failures and non-convergence: review cost and time share (checking `totals.incomplete` and `totals.computers_missing` before applying run-wide thresholds, flagging ~35%+ complete review cost share, review cost exceeding task cost across multiple tasks, or review+fix time systematically dwarfing implementation), per-round blocker yield across every gate (extra logic-changing rounds after blockers hit `0`), review-level inflation (bounded or polish tasks defaulting to `Deep`), and repeated check friction across tasks (separating project-side flakes for the final report's "Worth checking yourself" / "What needs you" from skill-side over-checking). Why: in a 9-task passing run, `skill-evolution` returned zero proposals even though reviews took ~40% of total run cost, review+fix took ~2× longer than implementation, two-thirds of tasks ran 1–4 zero-blocker follow-up rounds, and all 9 tasks defaulted to `Deep`.
- **Review:** with `review-gate 8.15.0`, paired with `long-horizon-orchestrator 5.27.0` in one Standard gate (2 rounds, 0 blockers in both rounds; Codex GPT-6.2 Sol at medium and Claude Sonnet 5.5 at high). Fixed in round 1: generalized overhead criterion beyond the four sample symptoms, checked `review*/review.json` across later gates and remote handoff Review sections with coverage-gap notes, guarded run-wide cost-share checks against `totals.incomplete` and `totals.computers_missing`, routed repeated project-side flakes to the final report's "Worth checking yourself" / "What needs you", and corrected `facts.json` path naming. Open narrow follow-ups from round 2: also guard run-wide cost shares against `totals.malformed`, and collect remote per-round review summaries during remote finish so remote blocker yield isn't lost in aggregated handoff tables.

## 1.3.0 (2026-11-21)

- **Every change worth making is proposed, not only three** (owner, 2026-11-21): the top three by the cost
  they prevent are shown in full, as before, and the rest one line each with their ID and recommendation,
  so the owner can apply any of them at once. With the cap, three of six proposals were parked for a
  later session, and the owner applied two of them on the spot anyway.

## 1.2.0 (2026-11-14)

- **A newer model generation is a source of proposals** (owner, 2026-11-14): when the owner moves to one, the skill reads each skill for rules that patch an older model's weakness (procedures for what models now do unprompted, checks repeated for reassurance, emphasis in capitals, examples tuned to old mistakes) and proposes removing or softening them, judged on every model that still runs the skill, saying what each guarded against and softening when unsure. Rules that hold the owner's decisions, permissions, safety (guards against destructive or irreversible actions among them) or facts the model can't know are left alone, and only rules worth proposing are recorded. Until now proposals came only from what went wrong or from new research, and a rule that is no longer needed never causes an incident. Anthropic removed over 80% of Claude Code's system prompt for newer models with no measurable loss on its coding evaluations (Thariq Shihipar, July 2026), and in one migration test, six prompts each planted with one of the patterns that "hobble frontier Claude models", removing them cut cost by a further 9% on average (Lance Martin, September 2026).

- From its review (standard, 2 rounds; Codex GPT-6.1 Terra, Claude Haiku 5.5 on trial; no blockers): a rule is judged on every model that still runs the skill, since skills are shared across hosts; guards against destructive or irreversible actions count as safety; only rules worth proposing are recorded; the description names the "still fit" trigger; a model note leaves out the date the script adds. The same review corrected agent-ready-repo's new evidence (the 9% comes from six prompts with planted patterns; the 80% cut was to the system prompt).

## 1.1.0 (2026-10-31)

- **Outside evidence is an incident too** (owner, 2026-10-31): a source the new `skill-evidence` skill verified that contradicts a rule or shows a better one becomes a proposal like an incident from a run, with an `evidence:` incident line, judged by whether the changed rule would stand on better evidence. Until now only what went wrong in a run could propose a change, so a rule the field had moved past stayed until someone noticed.
- From skill-evidence's review (Claude Haiku 5.5, trial): the judging step says outside evidence needs no cost, only a changed rule that would stand on better evidence; a repeat's `lessons note` line leaves out the date, which the script adds.

## 1.0.0 (2026-10-31)

- First version (owner, 2026-10-31): turns incidents with a skill into at most three proposed changes,
  checked against the skill's current text and a private lessons file of earlier proposals (declined
  ones come back only with new evidence; a repeat counts as evidence), each with its evidence, place
  and version bump. Nothing changes until the owner names a proposal; an accepted one is applied with
  a version bump, the repository's checks and the review gate, and never pushed unasked. The
  long-horizon orchestrator runs it at every finish.
- From its review (standard; Codex GPT-6.1 Terra 3 must-fix, GPT-6 Luna on trial 1, all fixed): a new
  lessons file is made in the private state repository and linked, not left local; every write takes a
  lock, pulls, numbers after the highest entry, commits and pushes, and renumbers its own entries if
  another computer took the numbers, before the owner sees them; the owner's decisions are pushed too;
  proposals still waiting compete for the three places each time, and the count of the rest is named.
- Round 2 (Terra, 4 must-fix, no fewer than round 1, so the review stopped as not converging) showed the
  prose git steps were the wrong approach. A first script around one shared file (`begin` and `end`,
  sequential numbers, git's union merge) drew 7 findings from Terra and 3 from Claude Sonnet 5.5,
  among them that the union merge can silently drop a line and that a number shown offline could
  later change. So the lessons are now one file per entry with a random ID (`L-K7Q`) that never
  changes, written only by `scripts/lessons` (`show`, `add`, `set`, `note`): two computers never edit
  the same text, nothing is renumbered, each command holds a short lock tied to its process, pulls,
  commits only its own files and pushes, and an unsent edit that meets another computer's edit of
  the same entry is dropped and named, never leaving a rebase behind; `tests/skill-evolution-test`
  plays two computers against one remote.
- From the per-entry design's review (Claude Sonnet 5.5, and Codex GPT-6.1 Terra 6 must-fix, 2 of them
  the same): a dropped edit is printed with what it said; an entry whose commit failed is committed by the
  next command; the script finds the state repository from a worktree of the skills repository and
  warns when it falls back to local files; IDs have four characters, and an offline ID collision moves
  the second entry to a new ID and says so; `show` lists one line per entry, full text by ID; the skill
  says what to do on each exit, writes entry files outside any repository, and checks an entry is
  still proposed before applying it. Terra's others: a lessons
  command never pushes the owner's other unpushed commits (it leaves the push to them), never stashes
  their uncommitted edits (it doesn't pull then), and skips a rebase step only when it is lessons-only
  and came to nothing; an old `lessons.md` gets a warning.
- Round 2 of the per-entry design (Terra, 3, fewer than round 1): an entry whose commit fails again is
  reported as not committed, never as sent; only the script's own commits (by message and files, one
  parent) count as lessons-only, so the owner's empty or merge commits are never pushed; after an ID
  collision, a later change to the old ID is named for checking.
- Round 3 (Terra, 2, fewer again): a `set` or `note` on an ID its own pull just moved is refused with the
  new ID; pushes go to exactly this branch's upstream, whatever `push.default` says, so the owner's
  other branches never go along.
- Round 4 (Terra, no must-fix: converged): its one note, that `push.followTags` could send the owner's
  tags along, is fixed with `--no-follow-tags` (one flag, unreviewed).
