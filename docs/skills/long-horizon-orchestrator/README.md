# long-horizon-orchestrator

Runs a set of long agent tasks while the user is away: one approval at the start, each task as its own
agent, reviewed and merged by itself, and a plain-language report at the end. Version and history:
[CHANGELOG.md](CHANGELOG.md). Why it works this way: [evidence.md](evidence.md).

## A run

```mermaid
flowchart TD
  plan([Task list, or plan one]) --> contract["Contract: tasks on Claude, waves,<br/>review levels, budgets, permissions"]
  contract -->|one approval| prep["Prepare: ledger, warm-up,<br/>leases, usage sampler, common file"]
  prep --> launch["Launch a wave: one agent per task,<br/>own worktree, own brief"]
  launch --> work["Task works; may hand research and<br/>simple steps to Helium-first helpers"]
  work --> gate["review-gate: level by what the diff touches,<br/>reviewers of another family, or Claude alone<br/>as a Claude change's last resort (+ visual review)"]
  gate -->|review stopped converging| ready([Report ready: orchestrator decides])
  gate --> checks["Rebase, one full check, live UI check"]
  checks -->|pass| merge["Fast-forward the integration branch"]
  checks -->|"narrow miss or live UI check pending"| ready
  merge --> report["Report back to the orchestrator"]
  report --> wake{"Orchestrator wakes:<br/>report, watcher, heartbeat or resume wake"}
  wake -->|dependents now unblocked| launch
  wake -->|"limit: 5-hour window"| pause["Pause; resume on the same<br/>thread after the reset"]
  pause --> work
  wake -->|"limit: Claude's week or budget, far from its reset"| weekly["Claude API credits if the contract<br/>allows them, else park the rest"]
  weekly -->|on the credits| work
  weekly -->|parked| finish
  wake -->|"limit: Claude's Fable week or its budget"| opus["A Fable task goes on<br/>on Opus 5.6, same thread"]
  opus --> work
  wake -->|"limit: free model"| move["Move on: OpenCode Go ⇄ free ⇄ Helium,<br/>then Terra or Sonnet"]
  move --> work
  wake -->|"down to final tasks; a run waits behind"| nextrun["Start the waiting run:<br/>its start message"]
  wake -->|all tasks done or parked| finish["Finish: final checks, restore the<br/>user's state, run map and report"]
```

## Where the rules are

- `SKILL.md`: the workflow, the routing rules, what every wake checks, and the principles.
- `references/contract.md`, `references/prepare.md`: the contract's parts, and the steps before the first launch.
- `references/run-watch.md`: what each line of the wake's first check means.
- `references/finish.md`: the finish, and what happens when the user comes back.
- `references/ledger.md`: what the ledger holds.
- `references/routing.md`, `references/quota-recovery.md`, `references/provider-profile.md`: contract-time routing/budgets/helpers/review-gate states, mid-run quota recovery and cross-provider hand-offs, and `providers.md` maintenance.
- `references/task-brief.md`: the brief and the common file every task reads.
- `references/final-report.md`: the report and its charts.
- `references/host-*.md`: launching and waking on T3, Claude Code and Codex.
- `../review-gate`: the review each task passes before it merges.
