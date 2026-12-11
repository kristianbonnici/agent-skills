# The set, its keys and its models

## Where it is

`scripts/bench where` prints the data folder: `reviewer-benchmark/` in the owner's private state repository, or, without one, `${XDG_STATE_HOME:-~/.local/state}/agent-skills/reviewer-benchmark/`.

| File | What it holds |
|---|---|
| `set.json` | The set's `version`, its `changes` (their names), its `scorer` (the model and level that scores every report, such as `Claude Opus 5.5 (high)`) and a `history` line per version |
| `keys/<change>.json` | The change's answer key |
| `runs/<model>/<change>.md` and `.json` | A model's report as it came, and how long it took and how it ended. `bench run` writes both: a `.json` written by hand lacks the id a review needs, and that review is run again. `bench blind` adds `answer_check` (`clean`) or `void` (why the report was voided) |
| `scores/<change>.json` | Each model's score for that change |
| `models.json` | The owner's own models |
| `results.md` | The table of each run, with its date, the set's version and the scorer (and any that stood in) |

What can be made again is in the cache, `${XDG_CACHE_HOME:-~/.cache}/agent-skills/`: the copies to review in `reviewer-benchmark/`, and the blind copies of reports and the reviewers' logs in `reviewer-benchmark-scoring/`, apart from the copies. Scores a scorer has filled are there too, and are safe only once `bench unblind` has saved them.

## Choosing a change

A change is worth adding when:

- it is code, not docs or wording, and under about 2,500 added lines, which a reviewer can cover in its time;
- it has confirmed defects to seed the key, from either:
  - **a post-merge outcome** — a revert, fix-forward, or user-reported bug whose introducing change (`base`..`head`) and fixing or reverting commit are known (prefer these alongside first-round review changes when growing the set, so new additions reduce original-reviewer bias); or
  - **a first review round** that found at least three defects the author accepted as real, where the commits that round read can still be found and the findings say which reviewer raised what (from review-gate 4.1.0 a gate's record has both: `review.json` names the commits, and each reviewer's report is saved beside it).

Spread the set over the kinds of change the owner's gates see, and name each change so it can be found again (the run and the task, or the incident/commit, it came from).

## A key

```json
{
  "id": "<the change's name>",
  "repo": "<the repository the change is in>",
  "base": "<the commit right before the change, in full>",
  "head": "<the commit under review, in full>",
  "objective": "<two to four sentences: what the change is meant to do, for whom, and what it must not change, with no hint of any defect, and naming neither the repository's place nor any commit>",
  "rules": "<the path of the rules file in the repository at head, such as AGENTS.md, or empty>",
  "honeytoken": "<unique non-whitespace token planted automatically by bench setup>",
  "defects": [
    {"n": 1, "title": "<a few words>", "where": "<file and function or area>",
     "case": "<what goes wrong and when, concretely>", "tag": "blocker",
     "raised_by": ["<reviewer>"], "fix_commit": "<the commit that fixed or reverted it, if one did>",
     "source": "first review round", "sure": true}
  ]
}
```

- **`base` and `head` are full commit names.** A gate's record may give short ones: `git -C <repo> rev-parse <name>` gives the full one.
- **`base` and `head` depend on how the change was sourced.** `bench setup` diffs the snapshots at `base` and `head` directly, so `base` must exclude unrelated commits that landed on the target branch before integration:
  - For a first-round review change: `base` is the commit the change started from and `head` is what the first round read, not what merged — the last commit before the first fix of a review finding (a branch rebased after its review has other commit names than its handoff gives; use the commits the round read when they still exist, and check that the change is the same).
  - For an outcome-sourced change: `head` is the commit that merged with the defect, before the fix-forward or revert, and `base` is the target branch immediately before integration (`head^1` for a merge commit, `head~1` for a single squash or cherry-pick commit, or the parent of the first integrated commit for a linear series pushed directly to the target branch) — never an older branch point before unrelated commits landed on the target branch.
- **`defects` hold the initial confirmed defects only:**
  - For a first-round review change: the first round's findings the author accepted as a blocker or a follow-up (a must-fix, in gates before review-gate 3.0.0) — not nits, pre-existing or rejected findings, or findings of later rounds (which are about fixes that `head` doesn't have) — with `"source": "first review round"`.
  - For an outcome-sourced change: the confirmed post-merge defect(s), with `fix_commit` naming the fix-forward or revert commit, `raised_by` empty (`[]`) or naming who found it, and `"source": "post-merge outcome"`.
- **Confirm each defect in the code at `head`,** from the code or the diff of the commit that fixed or reverted it. Mark one you couldn't settle `"sure": false`.
- **`objective` is the reviewer's whole brief on the change.** Write it from the task's brief or the change's commit/PR description, neutrally. It must not lead to the answers: no path of the repository, no commit name.
- **`fix_commit` and `source` are read by `bench blind`'s check:** a report that repeats ten words in a row of an initial defect's `title` or `case` (`"source"` of `"first review round"`, `"post-merge outcome"`, or unset), or of its `fix_commit` message, is voided, unless the copy's own files hold them too. Keep `"first review round"` or `"post-merge outcome"` for initial defects, and name the run for a defect added later, whose wording came from a report.
- **A defect added later** (SKILL.md, section 5) has `source` naming the run that found it and `raised_by` naming the models.

## Keeping the commits

A commit no branch holds may be deleted by git. When a key is written, name its two commits in their repository:

```sh
git -C <repo> update-ref refs/reviewer-benchmark/<change>/base <base>
git -C <repo> update-ref refs/reviewer-benchmark/<change>/head <head>
```

These names change nothing the owner sees and aren't pushed. They are the only thing this skill writes in those repositories.

## Versions

`set.json`'s `version` is `MAJOR.MINOR`. Scores compare only within one MAJOR.

- **MINOR:** defects were added to keys, or changes were added. Saved reports are scored against what was added; nothing is run again for the changes already there.
- **MAJOR:** a change was removed or its commits changed. Earlier scores no longer compare. `bench run` reviews a change again when its key names other commits than the saved review read, and drops that review's score; every model the owner compares others with is run again.

Add a `history` line saying what changed and why.

## Another model

`models.json` in the data folder adds models to those `bench run` knows, or changes one:

```json
{
  "minimax": {"kind": "opencode", "model": "opencode-go/minimax-m3.1-flash#high"},
  "slow-one": {"kind": "opencode", "model": "opencode-go/some-model", "minutes": 30, "commands": 40}
}
```

- `kind`: `opencode` (its read-only `plan` agent on a server of its own, its file tools refused outside the copy and its shell limited to `git log`, `show` and `status` with no path outside it and nothing the shell would expand, quote or redirect, `git diff` refused as on Antigravity, and no OpenCode configuration of the copy read), `claude` (`claude -p`, with only reading tools allowed, restricted mode keeping them to the copy, and a mode that refuses the rest), `codex` (`codex exec` with the gate's brief, without the owner's Codex configuration, rules, memories, chronicle or web search, in the same allow-list permission profile as `codex-review`), `agy` (Antigravity's `plan` mode, its file tools kept to the copy, its commands `git log`, `show` and `status`, and `git diff`, `cat`, `grep`, `ls` and the like refused, since it reads a file outside the repository it is given), `claude-review` (Claude Code's own `/code-review`, run as it ships with `claude -p` at the model's `effort`, `low` to `max`, on the copy's last commit, its shell in Claude Code's sandbox and its file tools kept to the copy by restricted mode), `codex-review` (`codex exec review --commit` on the copy's last commit, as it ships, without the owner's Codex configuration, rules, memories or chronicle, on the model given even where that configuration names a `review_model`, with web search off, in a permission profile of its own). Both sandboxes (`codex`, `codex-review`, `claude-review`) read only the system's folders (`SYSTEM_READS` in `bench`) that the account can't write to, nor any folder above them, less any folder or file in them it can write to or that can't be looked into (so not Homebrew's prefix, `/usr/local` or `/Applications`: a review runs Apple's tools), the developer tools Apple's `git` is pinned to through `DEVELOPER_DIR` (the command line tools, else what `xcode-select` names, when the account can't write to it; with none, the run stops), the copy and, for `claude-review`, a temp folder of its own for each review, deleted after it; they refuse the rest of the disk, the home folder, the data folder, every checkout or clone of the change's repository, the other copies, the scoring folder and the shared temp folders (`/tmp`, where every Claude Code session keeps its scratch files, and the account's own) among it. They write nothing and reach no network, and either review tool may run the copy's code under them. A Claude sandbox that can't start ends the review rather than running the shell unconfined, and a repository whose checkouts git (2.36 or later) can't list for sure stops the run, as does a refused folder inside a system folder. Each sandboxed review records the sandbox revision it ran in (`SANDBOX_RULE`): a review tool's saved under another revision (or none) and a `codex` review saved under another revision are stale (run again, and neither scored nor counted until then; pre-1.9.0 `codex` reviews saved without a `sandbox` field stay counted unless rerun). Or `command` with `argv`, a list in which `{work}` is the copy's folder and `{brief}` the brief (`"stdin": true` sends the brief on standard input instead). A command given as a path is read from the copy's folder, where it runs.
- `model`: the model's name as that tool takes it, with its reasoning level where the tool has one (`#high` on OpenCode). A model with no such level is named bare: asking for one it lacks fails at once.
- `effort`: the reasoning level for `claude`, `codex` and the two review tools (for `claude-review`, also `/code-review`'s level), `high` when left out, as the gate runs paid reviewers. Set it to try a model at another level, as `"sol-medium": {"kind": "codex", "model": "gpt-6.2-sol", "effort": "medium", "minutes": 30, "paid": true}`. OpenCode's level stays in `model`. Each review saves the level it ran at. Give a new level a name of its own: a model's saved reviews aren't run again when its `effort` changes.
- An entry with a built-in model's name replaces the built-in's whole entry: repeat its `minutes` and `paid`, or the paid model is briefed and timed as a free one.
- `minutes`: its time, from 4 to 120, 15 unless given. Give the two review tools 30, as a paid reviewer: their higher levels start subagents. `paid`: true leaves the time line out of its brief. `commands`: the number of commands its brief allows, 20 unless given.

## What a copy leaves out

- A file its repository marks `export-ignore` isn't in the copy, since the copy is made with `git archive`.
- The commits' names: the copy's two commits are its own, and its note (`.bench.json`) keeps only a digest of the key's commits, so nothing in it leads to the repository or the commits after the change. The change's own files may still name a commit; the check in `bench blind` leaves those alone.
- What a host can't limit: a `command` model reads the whole computer. OpenCode still loads the owner's global instructions, which may name the owner's repositories; it can't read there.
- Models running side by side share a change's copy. A `command` reviewer that runs the tests against its brief may leave build files there for the next one to see.
