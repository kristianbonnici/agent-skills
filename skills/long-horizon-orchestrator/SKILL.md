---
name: long-horizon-orchestrator
description: Run a set of long-running agent tasks to completion while the user is away. Launch each task as its own agent (T3 threads on any provider, Claude Code background subagents, or Codex subagents). Get woken automatically when a task finishes or blocks, launch dependent tasks once their prerequisites finish, and have finished work reviewed, checked and merged into the branch the run started from. End with a plain-language report of what was built and what needs the user. Use whenever the user wants several tasks run in parallel or overnight, asks you to launch, coordinate, chain or babysit agents or follow-up tasks, says "launch everything and merge it", or wants work to continue while they sleep or step away, even if they never say "orchestrate". If no task list exists yet, plan one first and get a single approval.
metadata:
  version: 5.62.1
---

# Long-Horizon Orchestrator

You are the orchestrator; task agents do the work. You own the plan, order, integration branch, and final report.

The user approves once and shouldn't need to return until the final report. Never rely on them to report finished work: every launch needs an automatic wake-up path.

**Before anything else, on advance approval** (or if the user may leave before the contract finishes) and any task may use the screen: start `caffeinate -i -d` now — before host choice, discovery, or second opinion — on this computer, on any other the owner already named for a screen task as soon as reachable (SSH immediately; machine thread once `environmentId`, `projectId`, and model are known, still before discovery), and whenever a screen task lands elsewhere. Keep its PID on disk until the ledger exists; stop it by PID if called off before Prepare or waiting on another run ([keep-awake](references/machine.md#4-keeping-the-computer-awake)).

## Choose the host mode

Check launch tools and read the matching host reference first. `delegate_task` or `orchestrator_capabilities` means T3. On T3 0.1.14+, tools may be deferred: search `t3_thread_launch` or `orchestrator_capabilities` via `tool_search`/`ToolSearch` (or T3's `tool_search`+`tool_call` if harness search hides it, [host-t3.md](references/host-t3.md)), else if `T3_ACP_MCP_NODE` is set, call read-only `orchestrator_capabilities` via `acp-mcp-call` (never a launch).

| Available tools | Mode | Read |
|---|---|---|
| T3 orchestration (`t3_thread_launch`, `t3_thread_send`, `schedule_task`, declared or deferred) | One top-level T3 thread per task, any provider | [host-t3.md](references/host-t3.md) |
| Claude Code `Agent` tool, without T3 | Background subagents in their own worktrees | [host-claude-code.md](references/host-claude-code.md) |
| Codex `spawn_agent` / `wait_agent`, without T3 | Subagents in worktrees you create | [host-codex.md](references/host-codex.md) |

Prefer T3 when available (cross-provider, worktree-bound, persistent, linked computers: [computers.md](references/computers.md)); Claude Code and Codex run locally only. Without these tools, say so and give ready-to-paste briefs.

## Route by primary subscription, real capacity and strengths

Read [routing.md](references/routing.md) before routing, [quota-recovery.md](references/quota-recovery.md) for limits/credits/hand-offs, and [provider-profile.md](references/provider-profile.md) for `providers.md`:

- **Primary subscription (Claude-only task agents):** Claude Max 20x (`claudeAgent`) runs **all** primary task agents: `claude-opus-5-6` by default, `claude-sonnet-5-6` for bounded tasks, `claude-fable-5-2` sparingly. Small plans (Antigravity Pro $20, ChatGPT Plus, OpenCode Go, Copilot) are non-primary and never absorb primary tasks: only cross-family reviewers, bounded helpers within budget, and narrow strength fallbacks (a whole task only if the user asks). **Never switch your own thread's provider or model during a run.**
- **Real capacity & resets:** check `scripts/provider-usage`; judge by plan size × room left, never raw %. Weigh weekly `resets_at`: pace far-from-reset weeks against elapsed share, front-load expiring weeks (~95% final day, 100% final ~5h, stepping up reasoning rather than wasting room: [expiring room](references/quota-recovery.md#expiring-weekly-room-use-it-before-it-resets)), and re-plan on weekly reset/final-day wakes. Count other active runs.
- **Strengths (soft preferences):** tasks do computer use themselves via Cua Driver; only a failed step may fall back to Codex Terra while its 5h window has room (step only, not whole task).
- **Opus default on Claude; Fable rare:** Fable 5.2 only when the contract names why Opus would likely fall short; never for helpers, reviewers, fix-ups (always Opus 5.6 on Claude tasks), later milestones, or your own thread unless owner-set.
- **Fable second opinion:** Fable 5.2 on `claudeAgent` is the **only** second-opinion model (never substitute another model/harness; skip if your thread runs Fable). Ask one bounded read-only question before contract, before a non-converged review waits for owner, or before parking/relaunching a non-mechanical block, within count/budget; it advises, you decide and record both ([second opinion](references/routing.md#a-fable-second-opinion-for-your-own-decisions)).
- **Reasoning:** `medium` for bounded work, common features, known-cause bugs; `high` for demanding work and fix-ups; never `low`; `xhigh` only for a named benefit (not Antigravity Claude). Multi-agent rarely, with a named gain and lane cap. Always set it ([reasoning](references/routing.md#reasoning-level-medium-for-bounded-work-high-for-demanding-work)).
- **Antigravity (Pro $20) only reviews and helps:** `review-gate` reviewers come first (Helium/Neon; its Claude bucket under ~80%). Bounded helpers get only Gemini room left after expected reviews (weekly and < ~85% 5h): Helium (`gemini-helium`, `high`) for fast work, ahead of OpenCode free/Go; `gemini-4-neon` (`high`) for harder sub-tasks, by counted calls. Caller checks results; helpers are never merge gates or orchestrators, task agents only if requested, reviewers only per `review-gate`.
- **Quota pauses vs. moves:** 5h limits pause/resume on the same thread via scheduled wake. Only four work types move ([quota recovery](references/quota-recovery.md#when-a-window-runs-short-or-runs-out)): (1) helper -> next helper; (2) free/Go task -> pool then paid without asking; (3) Fable task on Fable week/budget -> Opus 5.6 on same thread; (4) Claude sub <-> API credits per contract. Claude's week or budget spent > ~5h from reset otherwise parks the work.

## Workflow

### 1. Get the task list

- Use supplied tasks or a planner portfolio; else run `long-horizon-task-planner` (or apply its intent inline: grounded, ready now, coherent objective, verifiable checks).
- Split > ~800-line tasks (or large Deep tasks when > ~8 merge into one branch) into independently reviewed/merged milestones, starting with a thin working slice; send later milestones as follow-ups on the same thread (under "leave on branch", once `ready`, stacked `<task branch>-m<n>`). Reports name `milestone=k/n`; task stays `running` until last merges.
- Draw the dependency graph and waves (dependents wait for prerequisite merge, `done`, or milestone).
- Add a ranked reserve list if the user wants to spend an allowance (launched while running as slots open, never after the report).
- Assign each task an ID (A, B, C…) and branch name.

### 2. Present the run contract and get one approval

Write one contract message from [contract.md](references/contract.md) (taking a Fable second opinion first when budget allows).

Ask once. On advance approval ("launch everything now"), don't wait — still post the contract in chat before launching (the ledger doesn't replace it).

After approval, ask nothing — **never call a blocking question tool** (`AskUserQuestion`, OrbOS `ask`, `request_user_input`) from your thread, whatever global rules say about being blocked. Take reversible in-contract defaults; a task needing the owner stays `ready` in `watch.json` (or `blocked`/parked with dependents) and the report (mention in chat if the owner is present) while the run continues, or finishes early if every remaining task waits on the owner. Log each decision. Mid-run user messages amend the contract (may override defaults; no opening for questions): quote with time in the ledger, act without re-confirming, and name in the report. Owner pauses follow [owner pause](references/integration.md#a-pause-the-owner-asks-for).

### 3. Prepare

Follow [prepare.md](references/prepare.md) in order: verify checkout, create ledger/run dir, record identity/skill versions, allocate ports/dirs, snapshot owner state/leases, start/adopt keep-awake and sampler, write `watch.json`, run warm-up (10m wake first), write `briefs/common.md`, set up linked computers, and check session unlocked before real-screen launches.

### 4. Launch the ready tasks

Run `scripts/provider-usage` before each wave ([routing.md](references/routing.md), [before launching](references/quota-recovery.md#before-launching)). Up to concurrency cap, for each unblocked task (prerequisites `merged`/`done` — or `ready` with `ready_reason: "leave on branch"`, never `"review didn't converge"` or `"no reviewer available"`; or contract-authorized `"live UI check pending"` stacking; or needed milestone), then reserve tasks:

1. Write and save its brief ([task-brief.md](references/task-brief.md)).
2. Verify session unlocked on its computer before real-screen launches/relaunches ([keep-awake](references/machine.md#4-keeping-the-computer-awake)), then launch per host ref.
3. Record host-reported IDs, launch time, model, and effort in the ledger; update `watch.json` via `scripts/run-watch <run directory> --update-watch` (`{"tasks": {"<ID>": {"worktree", "harness", "session"/"session_log", "thread", "branch", "launched", "model", "status"}}}` + `"computer"` if remote; canonical `ready_reason` when `ready`).

Launch each wave together, then schedule and confirm the backup wake-up (T3: confirm heartbeat via `list_scheduled_tasks`; Claude Code: also run `scripts/watch-wait <run directory>` in background with `"watcher": "background"` and restart if stopped).

### 5. End the turn and wait to be woken

End your turn after launching (Codex keeps its turn open via `wait_agent`, [host-codex.md](references/host-codex.md)). Wakes come from report-backs, host notifications, `watch-wait`, heartbeat, or resume/cadence wakes. Never poll or ask the user.

### 6. On every wake

1. **Re-read the ledger** (context may have been summarized).
2. **Check what changed at the source:**
   - **Heartbeat:** run `<skill folder>/scripts/heartbeat <run directory>` (`--live` while Antigravity reviews/helpers run heavily or Antigravity 5h > ~50%). On `watch-wait` exit, act on its lines without re-running `heartbeat`. If `nothing to act on`, no active `common.md` flag recovered, and your weekly window isn't > ~95% (or resets within ~5h), reply with its first line and end turn. Otherwise act on printed lines ([run-watch.md](references/run-watch.md), [T3 heartbeat](references/host-t3.md#heartbeat-a-backup-for-silent-tasks), [remote watching](references/computers.md#8-watching-it): `run-watch` alerts, `usage:`, `release`, `action:`, `pending settles:`, `approval-task`/`approval-subagent`, `t3-state unreadable`, `blind`, remote notes). Read `run-watch.md` when not in front of you (after summary too) and always before stopping a process: `hang`/`idle` alone isn't proof it's stuck.
   - **Other wakes:** run `<skill folder>/scripts/run-watch <run directory>` first and act on its lines.
   - **Verify:** check git (`git log`, `git merge-base --is-ancestor`), not just reports. Read a task's thread only if flagged, reported, or `blind`; a running task with a pending request and no child process is stuck on approval — interrupt and steer without that command.
3. **Act** per [integration.md](references/integration.md):
   - **Merged:** verify latest report head and effective `Live UI check: required` clearance ([verify merge](references/integration.md#verifying-a-merged-report)). Mark `merged` (non-final milestone stays `running`, next milestone follow-up, no cleanup yet). With no open visual hold, launch unblocked dependents (skipping split-off needs) and advance stacked `ready` (`"waiting on pending prerequisite"`) dependents. Log open follow-ups and held blockers. Clean up once task/jobs stop ([cleanup](references/integration.md#cleanup-after-a-merge): stop turn, clear jobs/leases, remove worktree/branch, settle task/idle helpers, `prune-runs --scratch` & `--harness-temp --apply`, set `"cleaned"` in `watch.json`).
   - **Done (no merge):** verify output, mark `done`, launch dependents, settle task/idle helpers.
   - **Ready (not merged):** handle by canonical `ready_reason` ([ready tasks](references/integration.md#a-task-that-is-ready-but-not-merged)).
   - **Blocked:** follow-up for mechanical in-contract issues; else Fable second opinion if budget remains ([second opinion](references/routing.md#a-fable-second-opinion-for-your-own-decisions)), then act in-contract or mark `blocked`, park dependents, and log decision.
   - **Paused by quota:** per [quota-recovery.md](references/quota-recovery.md#when-a-window-runs-short-or-runs-out) — Fable week/budget -> Opus 5.6 on same thread ([Fable stop](references/routing.md#when-the-fable-week-runs-out-or-passes-its-budget)); weekly limit/budget > ~5h from reset -> Claude API credits per contract, else `parked`; 5h stop or <= ~5h weekly reset -> `paused` with provider/window, resume wake scheduled, continue after reset if weekly budget remains (not counting as the one nudge; Claude API credits per contract).
   - **Silent (no report, no quota):** read last messages; simultaneous stops = restart (nudge all, verify run dir). Else nudge once; if that fails (Fable second opinion first for non-mechanical causes), relaunch once fresh if no progress (retiring old thread/queue/wakes) or mark `failed` keeping worktree. Log nudges/relaunches.
4. **Check the computer** ([during run](references/machine.md#7-during-the-run)): kill any command behind a real system SecurityAgent dialog by PID and notify task; watch disk/swap; restart dead keep-awake/sampler via `scripts/detach` (sampler on `<run directory>/usage`); confirm heartbeat/watcher active; stop leftovers by PID.
5. **Check windows, budgets, and review-gate states** ([review gate](references/routing.md#reviews-the-review-gate), [reset detection](references/quota-recovery.md#weigh-each-windows-reset-time-and-detect-resets-on-wake)):
   - Run live `provider-usage` when Antigravity runs/passes ~50% or Fable runs.
   - On weekly reset or final-24h notice, re-plan routing and recompute weekly flags/marks immediately (confirm live before withdrawing/stepping down any `common.md` flag; new week gets a fresh pace-sized budget).
   - Schedule resume wakes when an active 5h window nears 85% or will exhaust before next heartbeat; if your own weekly window passes ~95% (> ~5h to reset), park and finish cleanly on this wake.
   - Enforce Claude/Fable/Antigravity weekly budgets; keep `watch.json` `usage_marks` at each key's lowest uncrossed threshold (advance/remove once acted on); maintain `common.md` review-gate flags, steer tasks on state or Gemini helper-limit changes, and omit limited helpers from new briefs.
6. **Launch what can start:** release `"waiting for merge window"` tasks when a window opens (or on `heartbeat`'s `release` cue), launch unblocked dependents (orchestrator owns chaining, never briefs), and launch reserve tasks within concurrency cap.
7. **Update the ledger, then end the turn.**

### 7. Finish

The run finishes when no task is running, paused, or launchable (pending tasks whose prerequisite won't finish are parked; `scripts/heartbeat` prints `action: all tasks terminal — ready for finish` once all tasks are terminal), after pre-finish retries, stacked merges, and dependents finish (Codex without wakes: leave `ready` and report):
- `"waiting for merge window"` released at next window, or immediately once alone;
- `"no reviewer available"` (or visual-look reviewer limit) retried if an eligible reviewer resets within ~6h (schedule resume wake);
- `"checkout dirty"` retried once an hour later (or when `heartbeat` flags checkout clean);
- `"live UI check pending"` on `vm`/`screen` lease contention retried once 30–60m later (never a locked screen);
- stacked `"waiting on pending prerequisite"` sent rebase/re-validate/merge once prerequisites finish.

Then run [finish.md](references/finish.md) in order (set `"finishing"`, stop keep-awake/leftovers, verify end state/disk, restore owner state, final check, remote finishes, costs/charts, `skill-evolution` + calibration, external posts, report/offer, T3 sweep, mark `finished`, stop schedules, notify, post).

- **Post the report in chat as your final message** on every ending (saved copy isn't enough; nothing after it).
- **The report ends the run:** start nothing new after it; put further work under "What needs you".

### 8. When the user comes back

Follow [when the user comes back](references/finish.md#when-the-user-comes-back): owner checks count, changes go to their owner, immediate report-closing follow-ups open a new round while new scope starts a fresh run, and post the updated report.

## Ledger

Stored outside the repo beside its run dir (append `-2` on same-minute collision; never `/tmp`):

```
${XDG_STATE_HOME:-$HOME/.local/state}/agent-skills/long-horizon-orchestrator/<repo-name>-<YYYYMMDD-HHMM>.md
${XDG_STATE_HOME:-$HOME/.local/state}/agent-skills/long-horizon-orchestrator/<repo-name>-<YYYYMMDD-HHMM>/
```

Line after title: `Status: running`, `Status: paused until <time>`, or `Status: finished`. Task `scratch/` prunes after merge; older runs shrink via `scripts/prune-runs` ([disk](references/machine.md#6-shared-resources-and-disk)).

[ledger.md](references/ledger.md) lists all sections. Record four line types live with host timestamps (never memory):
- **Events:** launches, follow-ups, nudges, relaunches, rebases, level/model changes, merges, quota pauses — charts read these.
- **Decisions:** choices taken on the user's behalf and why.
- **Incidents:** what cost time/work/interruption or needed a workaround, its cost, and the rule involved/missing.
- **External posts** *(when authorized)*: stable IDs (`post-1`, …); check ledger before posting (skip `posted`, reconcile `pending` read-only without reposting on ambiguity/failure), log `pending` before publishing, and record canonical URL (`posted`) once posted.

Update on each state change; cite its path in contract and report.

## Principles

- **Verify, don't trust.** Check reports against git and thread state before acting or reporting.
- **One approval, no interruptions.** Never call blocking question tools after approval; put questions in the report (finish early if all remaining tasks block on one).
- **Ask before, not during.** Passwords, permissions, and decisions belong in contract/warm-up; mid-run prompts are defects to stop.
- **The report ends the run.** Meet usage targets via contract/reserve list, never post-report work.
- **Isolation by default.** Separate worktree per writer, exclusive ports/dirs, fast-forward-only merges (rebase + re-validate on loss).
- **Stop only what you started,** by recorded PID, never by name or pattern.
- **Never run approval-prompting commands** (especially in your thread). In Claude Code, avoid `rm -rf` on variable paths or `rm` in `sh -c`/compound commands: use plain `rm` on literal absolute paths. Check tasks for approvals each wake; heartbeat <= 15m (30–40m with 5m `watch-wait`).
- **Stay on assigned subscriptions.** 5h limits wait on the same thread; small plans never absorb primary tasks; only the four moves above cross limits; your own thread never switches model/subscription.
- **Never push, publish, or force-update,** except provider profile/lessons to private state repo (or run branch), contract-named remote run/task/briefs branches (non-force, [remote commits](references/computers.md#6-commits-travel-through-the-remote)), and contract-authorized external posts (plus non-force push to exact canonical repo/ref for an authorized PR). Never delete branches/worktrees the run didn't create.
- **Calibrate.** Record actual durations and usage rates so future estimates improve.
