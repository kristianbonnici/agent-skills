# reviewer-benchmark

How good is a model at reviewing code? The review gate's trial, which ended with review-gate 6.0.0, answered that slowly: one extra review at a
time, each model on different changes, beside different reviewers. This skill answers it in an evening: every
model reviews the same past changes, whose defects are known, and its reports are scored without the scorer
knowing who wrote them.

Version and history: [CHANGELOG.md](CHANGELOG.md). Why it works this way: [evidence.md](evidence.md).

## The flow

```mermaid
flowchart TD
  set[("The set, private:<br/>past changes, each with its answer key")] --> copies["bench setup<br/>a copy of each change:<br/>two commits, nothing after the change"]
  copies --> run["bench run, one command per model<br/>the gate's brief, 15 or 30 minutes,<br/>read-only, no approval prompts,<br/>kept to its copy where the host allows"]
  run -->|"out of time, or no report"| none(["Recorded: no report"])
  run --> blind["bench blind<br/>reports named by letter"]
  blind -->|"contains a key honeytoken,<br/>repeats the key or a fix,<br/>or names a later commit"| void(["Recorded: voided, with why"])
  blind --> first["First pass, per change:<br/>each report against the key<br/>1, a half or 0 for each known defect"]
  first --> second["Second pass, the set's scorer:<br/>every other blocker or follow-up<br/>against the code: real, minor or false"]
  second --> unblind["bench unblind<br/>scores saved under the models' names"]
  unblind -->|"findings that held up as real"| grow["Add them to the key,<br/>check today's code for each,<br/>raise the set's version"]
  grow --> totals
  unblind --> totals["bench totals & bench pairs<br/>per-model scores, pairwise r,<br/>and marginal gain over teams"]
  totals --> report(["Report to the owner:<br/>the tables, their limits,<br/>and the defects still in their code"])
```

## Hosts' own review tools

Besides models under the gate's brief, `bench` can run a host's own review tool as it ships: Claude Code's `/code-review` (kind `claude-review`, at `low` to `max`; never `ultra`, which only the owner starts) and Codex's `codex exec review` (kind `codex-review`). They get no brief of ours and report with their own tags, which the scorers read as the gate's ([scoring.md](../../../skills/reviewer-benchmark/references/scoring.md)). Their rows measure the tool with its model, so they are read beside the same model under the gate's brief: the difference is the tool's recipe. `/code-review` reads the diff with one compound shell command that no allow rule matches, so its shell runs in Claude Code's sandbox; both `codex` and `codex-review` run in a permission profile of their own, without the owner's configuration, rules, memories, chronicle or web search. Both sandboxes read only the system's folders the account can't write to (so not Homebrew's prefix or `/usr/local`: a review runs Apple's tools), the developer tools Apple's `git` is pinned to, the copy and (`claude-review`) a temp folder of its own, and refuse the rest of the disk, the home folder, the keys, the change's repository, the other copies, the scoring folder and the shared temp folders among it; they write nothing and reach no network, and either review tool may run the copy's code.

## What the table says

| Column | What it counts |
|---|---|
| Reports | Reviews that came back with a report, of those tried. One that ran out of time, or was voided for using an answer, counts as none. |
| Known found | Defects of the key the report described: 1 each, a half for the right code without the failing case. |
| Blockers | The same, for the key's blockers alone. |
| Alone | Known defects only that model found in full, among the models that tried every change. |
| Real | Its findings outside the key that held up against the code. They join the key for the next version. |
| Minor | Findings outside the key that are true but trivial, or were there before the change. The author still has to read them. |
| False | Findings outside the key that the code contradicts. |
| False share | False findings among all the blockers and follow-ups it raised. |
| Min/review | Time per review, timed-out ones included. |

## Recall & blocker catch rate (`scripts/recall-chart`)

`scripts/recall-chart` turns one `bench totals --json` result into an Excalidraw horizontal bar chart (via `excalidraw-drawing`, refusing incomplete models and unknown model IDs without `--label`), ordered by 50/50 macro recall (half blocker catch rate + half follow-up recall; `--sort macro|recall|blockers`), showing known-defect recall %, blocker catch rate %, false share, and review time for every complete model, grouping reasoning levels of the same model under brackets and marking active `review-gate` reviewers, rebuilt alongside the heatmap in a separate worktree with `--out` whenever a full-set model is added or the set's version changes:

![Reviewer recall and blocker catch rate](recall-chart.png)

## Pairwise correlation and team gain (`bench pairs`)

Solo recall hides which models catch the same bugs and which ones complement each other. `scripts/bench pairs` computes, directly from `scores/`:

- **Pairwise Pearson `r`:** correlation of each model's known-defect scores (`0`, `0.5`, `1`) across the whole set. Lower `r` means more independent finds; `-` marks the diagonal or a model with zero variance.
- **Top pairs:** the pairs with the most known defects found in full together, with their combined blockers, shared defects, and `r`.
- **Marginal gain (`--base <m1,m2,...>`):** for each named team (repeatable), how many new full defects (`+Defects`) and blockers (`+Blockers`) each other model adds to that team, with its mean and max `r` against the team's members.

By default `bench pairs` includes only complete models (tried every change, at least one scored review, zero unscored or uncovered reports). Explicit comparisons evaluate only defects covered by every compared model and print the covered count when partial; pass `--json` for machine-readable output.

`scripts/heatmap` turns one `bench pairs --json` result into an Excalidraw heatmap (via `excalidraw-drawing`, refusing incomplete models and unknown model IDs without `--label`, keeping every complete active `review-gate` reviewer plus any other complete model at or above the default 15% floor, and logging omitted models to stderr), rebuilt in a separate worktree with `--out` into `docs/skills/reviewer-benchmark/correlation-heatmap.png` whenever a full-set model is added or the set's version changes:

![Reviewer overlap by model family](correlation-heatmap.png)

## Where things live

- **This repository:** the skill, its script and its test, with a made-up set.
- **The owner's private state repository,** `reviewer-benchmark/`: the set, its keys, every model's reports
  and scores, and the table of each run. It quotes the owner's code and never comes here.
- **The cache:** the copies to review in one folder, and the blind copies and logs in another, so that a reviewer
  looking around its copy doesn't find another's report beside it. Deleted freely once scores are saved.
- **The repositories the changes came from:** only read, apart from the names that keep each key's two
  commits from being deleted.

## What it doesn't decide

Who reviews in the review gate. The table is evidence; a change of reviewers is the owner's, through
`skill-evolution`.
