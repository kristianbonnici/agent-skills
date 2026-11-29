# skill-evidence

Each skill's `evidence.md` here says which sources and studies its rules rest on. Those files go stale
quietly: a preprint gets published or withdrawn, a lab posts newer figures, a result measured on
last year's models stops holding. This skill keeps them current. It searches for new top-tier work
that bears on each skill's rules, rechecks the sources already cited, and prepares the edits on a
branch for the owner to merge. A finding that undercuts a rule becomes a skill-evolution proposal,
so rules still change only with the owner's yes.

Version and history: [CHANGELOG.md](CHANGELOG.md).

## The flow

```mermaid
flowchart TD
  start(["Scheduled run, or the owner asks"]) --> due{Any file's new work<br/>checked 10+ days ago?}
  due -->|no| quiet(["One line: checked recently"])
  due -->|yes| branch["Clean up merged evidence branches;<br/>reuse the one still waiting, or make one"]
  branch --> read["Read the file and its skill:<br/>which rules each source supports"]
  read --> watch["Watched publishers' feeds:<br/>screen every post since the date"]
  read --> search["Search for new work by the rules;<br/>forward from each cited source"]
  watch --> bar
  read --> recheck["Sources 8+ weeks since checked:<br/>revised, published, withdrawn,<br/>superseded, dated, gone"]
  search --> bar{Top tier, recent,<br/>bears on a rule?}
  bar -->|no| left["Left out, with why"]
  bar -->|yes| entry["Entry with figures checked<br/>against the source"]
  recheck --> entry
  entry --> against{Undercuts a rule?}
  against -->|yes| prop["skill-evolution proposal<br/>(lessons, owner decides)"]
  against -->|no| commit
  prop --> commit["Commit on the branch,<br/>checks, review gate at Light"]
  left --> commit
  commit --> report(["Report: per file, the branch,<br/>proposals; never pushed or merged"])
```

## The schedule

A T3 scheduled task in the agent-skills project runs it every Friday morning; the skill itself skips
files checked under 10 days ago, so each file is searched about every two weeks and its cited sources
rechecked about every two months. Each run posts its report in a thread of its own. The owner's
personal reading digest is separate: it takes anything worth reading that week, this only what meets
the bar and bears on a rule.

## Where things live

- **The watched publishers** are in the skill ([references/watch.md](../../../skills/skill-evidence/references/watch.md)):
  evaluation organizations, labs and makers of coding agents whose feeds or sitemaps `scripts/watch`
  reads on every run, so their new reports are screened whether or not a search surfaces them, and a
  saved arXiv search for papers on coding agents, code review and agents' context files.
- **The bar** for a source is in the skill ([references/bar.md](../../../skills/skill-evidence/references/bar.md)):
  first-party reports by labs and makers of coding agents, peer-reviewed main-track papers, evaluation
  organizations, and preprints from established groups, from the last 24 months, tying to a named rule.
- **Each evidence file** starts with `Last checked: new work <date>; sources <date>.` and ends with
  "Left out": what a run weighed and rejected, with why, so the next run doesn't weigh it again.
- **The edits** wait on one branch, `evidence/<date>`, in a worktree beside the repository, until the
  owner merges it with `git merge --ff-only`; a later run cleans up merged ones and adds to one still
  waiting.

## Why

The orchestrator's evidence file was written on 2026-10-31, and a first-party article that bore on
its rules (Anthropic on folding subagents into one loop, 22 October 2026) was found only because the
owner asked about it that same day. A file checked by hand once is out of date within weeks in a field
that moves this fast.

On 2026-11-29 the owner found a METR report of 20 November that bore on the orchestrator's rules and
that the run of 27 November had missed: its search went rule by rule, and the report's title named none
of them, while METR's own feed listed it. Since then each run reads the watched publishers' feeds first.
The same day Artificial Analysis, Vals AI, Scale AI, Google Research, Qodo and an arXiv search were
added: arXiv holds most of the papers the evidence cites, and most of the others are evaluation
organizations or a lab's research blog that the rule-by-rule search reaches only by luck.
