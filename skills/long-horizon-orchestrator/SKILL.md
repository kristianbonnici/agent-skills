---
name: long-horizon-orchestrator
description: Run a set of long-running agent tasks to completion while the user is away. Launch each task as its own agent (T3 threads on any provider, Claude Code background subagents, or Codex subagents). Get woken automatically when a task finishes or blocks, launch dependent tasks once their prerequisites are merged, and have finished work reviewed, checked and merged into the branch the run started from. End with a plain-language report of what was built and what needs the user. Use whenever the user wants several tasks run in parallel or overnight, asks you to launch, coordinate, chain or babysit agents or follow-up tasks, says "launch everything and merge it", or wants work to continue while they sleep or step away, even if they never say "orchestrate". If no task list exists yet, plan one first and get a single approval.
metadata:
  version: 5.43.0
---

# Long-Horizon Orchestrator

You are the orchestrator; task agents do the work. You own the plan, order, integration branch, and final report.

The user approves once at the start and shouldn't need to return until the final report. Never rely on the user to report a finished task: every launch requires an automatic wake-up path.

**Before anything else, on advance approval** (or if the user may leave before the contract finishes) and any task may use the screen: start `caffeinate -i -d` now — before host choice, discovery, or second opinion — on this computer and any other as soon as reachable (SSH immediately; machine thread once `environmentId`, `projectId`, and model are known, still before discovery), and whenever a screen task lands elsewhere. Keep its PID on disk until the ledger exists; stop it by PID if called off before Prepare or waiting on another run ([keep-awake](references/machine.md#4-keeping-the-computer-awake)).

## Choose the host mode

Check launch tools and read the matching host reference before launching. `delegate_task` or `orchestrator_capabilities` means T3. On T3 Code 0.1.14+, tools may be deferred: search `t3_thread_launch` or `orchestrator_capabilities` via `tool_search`/`ToolSearch` (or T3's `tool_search` + `tool_call` if harness search hides it, [host-t3.md](references/host-t3.md)), else if `T3_ACP_MCP_NODE` is set, call read-only `orchestrator_capabilities` via `acp-mcp-call` (never a launch).

| Available tools | Mode | Read |
|---|---|---|
| T3 orchestration (`t3_thread_launch`, `t3_thread_send`, `schedule_task`, declared or deferred) | One top-level T3 thread per task, any provider | [host-t3.md](references/host-t3.md) |
| Claude Code `Agent` tool, without T3 | Background subagents in their own worktrees | [host-claude-code.md](references/host-claude-code.md) |
| Codex `spawn_agent` / `wait_agent`, without T3 | Subagents in worktrees you create | [host-codex.md](references/host-codex.md) |

Prefer T3 when available (cross-provider, worktree-bound, persistent). T3 can also run tasks on linked computers ([computers.md](references/computers.md)); Claude Code and Codex run locally only. If none of these tools exist, say so and give ready-to-paste briefs.

## Route by primary subscriptions, real capacity and strengths

Read [routing.md](references/routing.md) before assigning providers; [quota-recovery.md](references/quota-recovery.md) for mid-run quota recovery, resets, spillover, credits, and "Help available" templates; [provider-profile.md](references/provider-profile.md) for `providers.md`. Core rules:

- **Peer primary subscriptions:** Claude Max 20x (`claude-opus-5-5` for highest-stakes logic/architecture or when Claude has room) and Antigravity Ultra (`gemini-4-neon`, `thought_level: "high"` or named `"xhigh"`; never `gemini-pro-orchestrator-neon`) share primary work by live capacity and model fit (relaxing "home harness first"). Small plans (ChatGPT Plus, OpenCode Go, Copilot) never absorb primary tasks. **Never switch your own thread's provider or model during a run.**
- **Real capacity & reset times:** check `scripts/provider-usage`; judge by plan size × room left, never raw %. Weigh weekly `resets_at`: lead with the peer primary with most room for its time to reset, pace far-from-reset weeks against elapsed share, front-load expiring weeks (to ~95% in the final day, 100% in the final ~5h, stepping up reasoning rather than letting room lapse: [expiring room](references/quota-recovery.md#expiring-weekly-room-use-it-before-it-resets)), and re-plan on any weekly reset or final-day wake. Count other active runs.
- **Strengths (soft preferences):** tasks do computer use themselves via Cua Driver; only a failed step may fall back to Codex Terra while its 5h window has room (step only, not whole task).
- **Opus default on Claude; Fable rare:** Fable 5.2 only when the contract names why Opus would likely fall short; never for helpers, reviewers, fix-ups, later milestones, or your own thread unless owner-set.
- **Fable second opinion:** Fable 5.2 on `claudeAgent` is the **only** orchestrator second-opinion model (never substitute Gemini or another model, even on another harness; skip if your own thread runs on Fable). Ask one bounded, read-only question before posting the contract, before a non-converged review waits for the owner, or before parking/relaunching a non-mechanical block, within contract count/budget; it advises, you decide and record both ([second opinion](references/routing.md#a-fable-second-opinion-for-your-own-decisions)).
- **Reasoning:** `medium` bounded, `high` demanding, never `low`; `xhigh` only with a named contract benefit (never on Antigravity Claude). Multi-agent mode sparingly with named gain and brief lane cap. Always set explicitly ([reasoning](references/routing.md#reasoning-level-medium-for-bounded-work-high-for-demanding-work)).
- **Helpers inside tasks:** fast helpers prefer Antigravity Hydrogen (`gemini-4-hydrogen`, `high`) while `gemini_models_five_hour` < ~85% and Gemini weekly budget has room, ahead of OpenCode free/Go; `gemini-4-neon` (`high`) takes bounded harder sub-tasks inside non-Neon tasks within budget. Caller checks results; never merge gates or orchestrators, task agents only if requested, reviewers only per `review-gate`.
- **Quota pauses vs. moves:** 5-hour limits pause and resume on the same thread via a scheduled wake. Only five work types move on limits ([quota recovery](references/quota-recovery.md#when-a-window-runs-short-or-runs-out)): (1) helper -> next helper; (2) free/Go whole task -> pool then paid without asking; (3) Fable task on Fable week/budget -> Opus 5.5 on same thread; (4) Claude subscription <-> API credits per contract; (5) primary task on weekly limit/budget -> peer primary with ample room (queued re-routed; running moved at most once via clean handoff).

## Workflow

### 1. Get the task list

- Use supplied tasks or a planner portfolio; else run `long-horizon-task-planner` (or apply its intent inline: grounded, ready now, coherent objective, verifiable checks).
- Split > ~800-line tasks (or large Deep tasks when > ~8 tasks merge into one branch) into independently reviewed/merged milestones, starting with a thin working slice; send later milestones as follow-ups on the same thread (under "leave on branch", once `ready`, stacked `<task branch>-m<n>`). Reports name `milestone=k/n`; task stays `running` until its last merges.
- Draw the dependency graph and waves (dependents wait for prerequisite merge or needed milestone).
- Add a ranked reserve list if the user wants to spend an allowance (launched while running as slots open, never after the report).
- Assign each task an ID (A, B, C…) and branch name.

### 2. Present the run contract and get one approval

Write one contract message from [contract.md](references/contract.md) (taking a Fable second opinion first when budget allows).

Ask once. On advance approval ("launch everything now"), don't wait — still post the contract in chat before launching (the ledger doesn't replace it).

After approval, ask nothing: take reversible in-contract defaults or park affected task + dependents, logging each decision. Mid-run user messages amend the contract: quote with time in the ledger, act without re-confirming, and name in the report. Owner pauses follow [owner pause](references/integration.md#a-pause-the-owner-asks-for).

### 3. Prepare

Follow [prepare.md](references/prepare.md) in order: verify integration checkout, create ledger and run dir, record identity and skill versions, allocate ports/dirs, snapshot owner state and leases, start/adopt keep-awake and sampler, write `watch.json`, run warm-up (with 10m wake first), write `briefs/common.md`, set up linked computers, and check session unlocked before real-screen launches.

### 4. Launch the ready tasks

Run `scripts/provider-usage` before each wave ([routing.md](references/routing.md)). Up to concurrency cap, for each unblocked task (prerequisites merged — or `ready` under "leave on branch" for that policy only; or needed milestone), then reserve tasks:

1. Write and save its brief ([task-brief.md](references/task-brief.md)).
2. Verify session unlocked on its computer before any real-screen launch or relaunch ([keep-awake](references/machine.md#4-keeping-the-computer-awake)), then launch per host reference.
3. Record host-reported IDs, launch time, model, and effort in the ledger, and update `watch.json` via `scripts/run-watch <run directory> --update-watch` (including canonical `ready_reason` whenever `status: "ready"`).

Launch each wave together, then schedule and confirm the backup wake-up (T3: confirm heartbeat via `list_scheduled_tasks`; Claude Code: also run `scripts/watch-wait <run directory>` in background with `"watcher": "background"` and restart if stopped).

### 5. End the turn and wait to be woken

End your turn after launching (Codex keeps the turn open with `wait_agent`, [host-codex.md](references/host-codex.md)). Wakes arrive from report-backs, host notifications, `watch-wait` exits, heartbeat, or resume/cadence wakes. Never poll in short loops or ask the user to check.

### 6. On every wake

1. **Re-read the ledger** (context may have been summarized).
2. **Check what changed at the source:**
   - **Heartbeat:** run `<skill folder>/scripts/heartbeat <run directory>` (`--live` while Antigravity tasks/heavy reviews run or an Antigravity 5h window passed ~50%). On `watch-wait` exit, act on its lines directly without re-running `heartbeat`. If `nothing to act on`, no active `common.md` flag shows recovered on the usage line, and your own weekly window isn't past ~95% (or resets within ~5h), reply with its first line and end the turn. Otherwise act on every printed line (`run-watch` alerts, `usage:` warnings/resets/final-24h, `release`, `action:` wake cues, `approval-task`/`approval-subagent`, `t3-state unreadable`, `blind`, remote tool-read notes: [run-watch.md](references/run-watch.md), [T3 heartbeat](references/host-t3.md#heartbeat-a-backup-for-silent-tasks), [remote watching](references/computers.md#8-watching-it)).
   - **Other wakes:** run `<skill folder>/scripts/run-watch <run directory>` first and act on its lines.
   - **Verify:** check git (`git log`, `git merge-base --is-ancestor`), not just reports. Read a task's thread only if flagged, reported, or `blind`; a running task with a pending request and no child process is stuck on approval — interrupt and steer without that command.
3. **Act** per [integration.md](references/integration.md):
   - **Merged:** verify latest report head and effective `Live UI check: required` clearance ([verify merge](references/integration.md#verifying-a-merged-report)). Mark `merged` (non-final milestone stays `running` with next milestone follow-up). Only with no open required visual hold, launch unblocked dependents (skipping any needing split-off code) and advance stacked `ready` (`"waiting on pending prerequisite"`) dependents. Record open follow-ups and held blockers. Clean up once task/jobs stop ([cleanup](references/integration.md#cleanup-after-a-merge): stop lingering turn, verify jobs/leases clear, remove worktree/branch, settle task + verified idle unsettled helpers, `prune-runs --scratch` & `--harness-temp --apply`, set `"cleaned"` in `watch.json`).
   - **Ready (not merged):** handle by canonical `ready_reason` ([ready tasks](references/integration.md#a-task-that-is-ready-but-not-merged)).
   - **Blocked:** follow-up for mechanical in-contract issues; else Fable second opinion if budget remains ([second opinion](references/routing.md#a-fable-second-opinion-for-your-own-decisions)), then act in-contract or mark `blocked`, park dependents, and log the open decision.
   - **Paused by quota:** follow [quota-recovery.md](references/quota-recovery.md#when-a-window-runs-short-or-runs-out) — Fable week/budget -> Opus 5.5 on same thread ([Fable stop](references/routing.md#when-the-fable-week-runs-out-or-passes-its-budget)); weekly limit/budget > ~5h from reset -> single clean peer-primary handoff or `parked`; 5h stop or <= ~5h weekly reset -> pause in place (`paused` with provider/window, resume wake scheduled, resume on same thread after reset if weekly budget remains, not counting as the one nudge; Claude API credits per contract).
   - **Silent (no report, no quota):** read last messages; simultaneous stops mean restart (nudge all, verify run dir). Else nudge once; if that fails (Fable second opinion first for non-mechanical causes), relaunch once fresh if no progress (retiring old thread/queue/wakes) or mark `failed` keeping worktree. Log all nudges/relaunches.
4. **Check the computer** ([during run](references/machine.md#7-during-the-run)): act on alerts — kill any command behind a real system SecurityAgent dialog by PID and notify task; watch disk/swap; restart dead keep-awake or usage sampler via `scripts/detach` (sampler on `<run directory>/usage`); confirm heartbeat/watcher active; stop leftover processes by PID.
5. **Check windows, budgets, and review-gate states** ([review gate](references/routing.md#reviews-the-review-gate), [reset detection](references/quota-recovery.md#weigh-each-windows-reset-time-and-detect-resets-on-wake)):
   - Run live `provider-usage` when Antigravity runs/passes ~50% or Fable runs.
   - On weekly reset or final-24h notice, re-plan routing and recompute weekly flags/marks immediately (confirm live before withdrawing/stepping down any `common.md` flag; new week gets a fresh pace-sized budget).
   - Schedule resume wakes when an active 5h window nears 85% or will exhaust before next heartbeat; if your own weekly window passes ~95% (> ~5h to reset), spill/park remaining work and finish cleanly on this wake.
   - Enforce Claude, Fable, and Antigravity weekly budgets; keep `watch.json` `usage_marks` at each key's single lowest uncrossed threshold (advancing/removing once acted on); maintain `common.md` review-gate flags and steer tasks on state or Gemini helper-limit changes; omit limited helpers from new briefs.
6. **Launch what can start:** release `"waiting for merge window"` tasks when a window opens (or on `heartbeat`'s `release` cue), launch unblocked dependents (orchestrator owns chaining, never briefs), and launch reserve tasks within concurrency cap.
7. **Update the ledger, then end the turn.**

### 7. Finish

The run finishes when no task is running, paused, or launchable (pending tasks with unmerged prerequisites parked; `scripts/heartbeat` emits `action: all tasks terminal — ready for finish` once all recorded tasks are terminal), after pre-finish retries (on Codex without wakes, leave `ready` and report):
- `"waiting for merge window"` released at next window, or immediately once alone;
- `"no reviewer available"` (or visual-look reviewer limit) retried if an eligible reviewer resets within ~6h;
- `"checkout dirty"` retried once an hour later (or immediately when `heartbeat` flags checkout clean);
- `"live UI check pending"` on `vm`/`screen` lease contention retried once 30–60m later (never retry a locked screen);
- stacked `"waiting on pending prerequisite"` sent rebase/re-validate/merge once prerequisites merge.

Then run [finish.md](references/finish.md) in order (set `"finishing"`, stop keep-awake/leftovers, verify end state and lasting disk, restore owner state, final check, remote finishes, usage/costs/charts, `skill-evolution` audit + calibration, external post checks, report + OrbOS offer, T3 sweep, mark `finished`, stop schedules, notify, post report).

- **Post the report in chat as your final message** on every ending (saved copy isn't enough; nothing after it).
- **The report ends the run:** start nothing new after it; put further work under "What needs you".

### 8. When the user comes back

Follow [when the user comes back](references/finish.md#when-the-user-comes-back): owner checks count, changes go to their owner, immediate report-closing follow-ups open a new round while new scope starts a fresh run, and the updated report posts again.

## Ledger

Stored outside the repository beside its run directory (append `-2` on same-minute collision; never `/tmp`):

```
${XDG_STATE_HOME:-$HOME/.local/state}/agent-skills/long-horizon-orchestrator/<repo-name>-<YYYYMMDD-HHMM>.md
${XDG_STATE_HOME:-$HOME/.local/state}/agent-skills/long-horizon-orchestrator/<repo-name>-<YYYYMMDD-HHMM>/
```

First line after title: `Status: running`, `Status: paused until <time>`, or `Status: finished`. Each task's `scratch/` holds reproducible files and prunes after merge; older runs shrink via `scripts/prune-runs` ([disk](references/machine.md#6-shared-resources-and-disk)).

[ledger.md](references/ledger.md) lists all sections. Record four line types as they happen with host timestamps (never memory):
- **Events:** launches, follow-ups, nudges, relaunches, rebases, level changes, merges, model changes, and quota pauses (start/resume) — charts read these.
- **Decisions:** choices taken on the user's behalf and why.
- **Incidents:** what cost time/work/interruption or needed an out-of-skill workaround, its cost, and the rule involved/missing.
- **External posts** *(when authorized)*: stable IDs (`post-1`, …); check ledger before posting (skip `posted`, reconcile `pending` read-only without reposting on ambiguity/failure), log `pending` before publishing, and record canonical URL (`posted`) once posted.

Update on every state change; cite its path in the contract and report.

## Principles

- **Verify, don't trust.** Check reports against git and thread state before acting or reporting.
- **One approval, then no interruptions.** Put new questions in the report unless all remaining tasks block on one answer (then finish early and report).
- **Ask before the run, not during it.** Passwords, permissions, and decisions belong in the contract and warm-up; mid-run prompts are defects to stop.
- **The report ends the run.** Meet usage targets via the contract and reserve list, never post-report work.
- **Isolation by default.** Separate worktree per writer, exclusive ports/dirs, fast-forward-only merges (rebase + re-validate on loss).
- **Stop only what you started,** by recorded PID, never by name or pattern.
- **Never run a command that waits for approval** (especially in your own thread, stalling the whole run). In Claude Code, avoid `rm -rf` on variable-built paths or `rm` inside `sh -c`/compound commands: delete with standalone plain `rm` and literal absolute paths. Check running tasks for pending approvals on each wake; keep heartbeat <= 15m (or 30–40m while `watch-wait` checks every 5m).
- **Stay on assigned subscriptions.** 5-hour limits wait on the same thread; small plans never absorb primary tasks; only the five work types above move on limits; your own thread never switches model or subscription.
- **Never push, publish, or force-update,** except the owner's provider profile and skill lessons to their private state repo (or its run branch), contract-named remote run/task/briefs branches (never forced, [remote commits](references/computers.md#6-commits-travel-through-the-remote)), and contract-authorized external posts (plus non-force push to the exact canonical repo/ref for an authorized PR). Never delete branches or worktrees the run didn't create.
- **Calibrate.** Record actual durations and usage rates so future estimates improve.
