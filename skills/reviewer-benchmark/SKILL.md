---
name: reviewer-benchmark
description: Measure how well a model reviews code, by having it review past changes whose defects are known and scoring its reports blind. Run models through the owner's private set of past changes, score each report against the set's answer key, check every other finding against the code (real, minor or false), add the confirmed finds to the key, and report one table for the set's version. Use when the owner asks how good a model is as a reviewer, wants reviewers compared or a new model tested before it reviews in the review gate, or wants changes added to the benchmark. It never changes who reviews in the review gate.
metadata:
  version: 1.11.1
---

# Reviewer Benchmark

Every reviewer is judged on the same past changes, against what is known to be wrong in them. `scripts/bench` does the mechanical parts; you choose, brief the scorers, check and report.

The set, its keys, the reports and the scores are the owner's private data: `scripts/bench where` prints their folder. Never copy any of it into a public repository or a message outside the owner's. Report counts and shares, and describe a defect only to the owner.

## Rules that never bend

- **Reviewers read only their copy.** Each reviews a copy that holds the change and nothing made after it, in a folder outside the owner's repositories, and runs no tests or scripts. Nothing in its brief, its environment or its copy names the keys or the repository the change came from, and that repository is never checked out, changed or committed to. Claude, OpenCode and Antigravity are held to the copy by their own read limits and lists of allowed commands. Codex (`codex` and `codex-review`) and `claude-review` run in an allow-list sandbox that reads only the system's folders the account can't write to (not Homebrew's prefix or `/usr/local`), the developer tools Apple's `git` is pinned to, the copy and, for `claude-review`, a temp folder of its own, and refuses the rest of the disk: the home folder, the data folder, every checkout or clone of the change's repository, the other copies, the scoring folder and the shared temp folders, where another session's scratch files may hold a key. They write nothing and reach no network, and Codex runs without the owner's configuration, rules, memories, chronicle or web search. Only a `command` model can still read the rest of the computer (for it, only the brief and step 4 stand in the way). When git can't list the repository's checkouts, a sandboxed reviewer isn't run; a review tool's review saved under another sandbox (or none) and a `codex` review saved under another sandbox revision are stale: run again, and neither scored nor counted until then.
- **A report that used an answer doesn't count.** One whose report or saved logs contain any key's honeytoken, or that repeats the key's wording or a fix commit's message, or names a commit its copy doesn't show, is voided with its reason (step 4).
- **No command that can wait for a person.** Run reviewers only through `bench run`, whose forms refuse a tool that isn't allowed where others raise an approval card and stall.
- **Say what a paid model's run spends before you start it** (one review of every change in the set), unless the owner asked for that model.
- **Scoring is blind, and one model scores every report.** Whoever scores sees letters, never the models' names. Every report of the set, the model under test's included, is scored by the set's scorer, the model and level `set.json` names as `scorer` (with none named yet: before any score, the strongest model you have; with scores saved, the one `results.md` says scored them, or, when it names none or more than one, the one the owner names; written there before the next score): it can't tell which letter is whose, and a second scorer would add its own difference to the table. Another scorer stands in only on the owner's word, named in the results. To change the scorer for good, score every saved report again with the new one: scores by two scorers don't compare.
- **A finding is real or false only once its code was opened.** A verdict from the report's wording is `unclear`.
- **The result is evidence, not a decision.** Who reviews in the review gate changes only on the owner's word, through `skill-evolution`.

## 1. Find the set

Run `scripts/bench where`. It prints the data folder, the two cache folders and the set's version. With no set yet, build one first: [references/set.md](references/set.md).

## 2. Make the copies

Run `scripts/bench setup`. For each change it plants a unique `honeytoken` in `keys/<change>.json` if missing (preserving file permissions) and makes a small repository of two commits: the tree before the change, and the tree the key names as `head` (what its first review round read, or what merged before a post-merge fix or revert). Copies are made again when a key's commits change, and may be deleted when the run is over.

## 3. Run the models

Run `scripts/bench run <model>` once for each model, in the background, the models side by side. It reviews one change at a time, skips a review already saved, and stops one that passes its time, recording it as timed out. That is a result, not a failure to retry: a reviewer that doesn't report in its time is of no use to a gate. A review whose tool ends in an error (a usage limit, a login) is no result, whatever it printed: it is recorded as failed, and the same command later does it again. To stop a run, stop `bench` (Ctrl-C, or ending its command): it stops its reviewer and keeps nothing of that review, and an earlier review of that change stays as it was. Don't end the reviewer yourself.

- The models it knows: `deepseek-max`, `glm-max` (current `review-gate` flash reviewers at `max`), `deepseek`, `glm` (kept at `high` for saved runs), `muse`, `haiku`, `helium-high`, `hydrogen` (15 minutes, the gate's brief for a free reviewer), and `helium-xhigh`, `terra`, `opus56-xhigh`, `opus56-high`, `sonnet56-xhigh`, `sonnet56-high` (Claude 5.6), and Claude 5.5's `sonnet`, `opus` (30 minutes, no time line in the brief, as the gate gives a paid reviewer). Another model goes in the data folder's `models.json` ([references/set.md](references/set.md#another-model)).
- A host's own review tool runs as it ships, added in `models.json` with kind `claude-review` (Claude Code's `/code-review` at the model's `effort`, `low` to `max`) or `codex-review` (`codex exec review` on the change's commit). Never `/code-review ultra`: only the owner starts it, and it runs in the cloud. These rows get no brief and use the tool's own recipe and tags, so they measure the tool with its model: set each beside the same model under the gate's brief, and label it apart in the charts. Give them `"minutes": 30`, as a paid reviewer; `paid` changes nothing for them.
- A paid model may run as two commands, each given half of the changes' names.
- When a model fails its first two reviews the same way (no report, out of time, or an error after a good report), stop it and say so. Don't spend the whole set on it: a failed review is run again by every later run.
- A review that left almost nothing and no error counts as tried with no report. Read its log in the scoring folder: when it was a usage limit or a login, delete that review's `.json` in `runs/<model>/` and run the model again. A review tool's report counts however short it is, so read one under 400 bytes before `blind`: a limit or login message is no review, handled the same way.
- A model with saved reports of the set isn't run again to be compared with a new one: its reports are scored, and stay scored.
- Models side by side review the same copies. Don't run two commands of one model on the same change.
- A review voided for using an answer (step 4) isn't run again: that is its result. Delete its `.json` only to run it again on purpose.

## 4. Score the reports blind

1. Run `scripts/bench blind <model> ...` once, for all the models to score. It first checks each report once for signs that it used an answer: any key's `honeytoken` (planted by `bench setup`) appearing in the report or saved reviewer logs (`.err`/`.out`), ten words in a row of a defect's `title` or `case` in the key or of its fix commit's message that the copy's own files don't hold (for initial key defects only — first review round or post-merge outcome — since a defect added in step 5 was written from a report), or the name of a commit of the change's repository that the copy doesn't show. Such a report is voided: it prints `voided:` with the reason, keeps it as `void` in the run's `.json`, and the report is neither shown nor counted. Read each void against its report and the key: one voided by mistake is kept by replacing `void` with `"answer_check": "kept: <why>"`. Reports saved before this check are checked the first time `blind` is run for their model, scored or not: `totals` names those not checked yet, so run `blind` once for each of those models. A report whose change's repository can't be read stays unchecked (unless a honeytoken matched), and `blind` says so; it is still shown to the scorer and counts until a later `blind` checks it. Then it copies their reports that have no score yet to `blind/<change>/<letter>.md` in the scoring folder and leaves a `scores.json` to fill beside them. Filled scores exist only there until step 3: a second `blind` before it is refused. A report with a saved score isn't shown again: to score one again, delete its model's entry in `scores/<change>.json` first.
2. For each change, have a scorer fill that file, with the two briefs in [references/scoring.md](references/scoring.md): first each report against the key, then every other finding the report calls a blocker or follow-up against the code. The set's scorer does both passes.
3. Run `scripts/bench unblind`. It checks each `scores.json` against its key and saves the scores under the models' names; one that doesn't fit is refused with its reasons, and nothing is saved until it does. A report whose change was reviewed again since step 1 is left out and named, and the others are saved: run `blind` for that model again and score its new report.

## 5. Add what was confirmed to the key

A finding outside the key that held up as real is a defect the initial key missed. Left out of the key, it counts against nobody who misses it and for nobody who finds it.

1. Merge the findings that describe the same defect.
2. Add each as a defect to that change's key, with who raised it and `source` saying which run found it ([references/set.md](references/set.md#a-key)).
3. Check every saved report of that change for the new defect and set its score under `known`, in `scores/<change>.json`. Where a report's finding became the defect, take that finding out of its `others`: left there it counts twice. This step isn't blind, since the scores are under the models' names by now: have the set's scorer judge the report's words, as the first pass does. `bench totals` names a score that doesn't cover its key.
4. Look at the repository's code as it is today, and note for each new defect whether it is still there, fixed or gone. Give the owner the ones still there: they are real defects in their code.
5. Raise the set's version ([references/set.md](references/set.md#versions)).

## 6. Report

Run `scripts/bench totals` and give the owner its table, all of it: reports delivered, known defects found, blockers, defects only that model found, and its other findings by verdict. Run `scripts/bench pairs` (with `--base <m1,m2>` for the gate's current teams) to report pairwise correlation (Pearson $r$), top pairs, and how many new defects and blockers each model adds to those teams. Whenever a full-set model is added or the set's version changes, rebuild both charts — `scripts/recall-chart` (all complete models, ordered by 50/50 macro recall of blockers + follow-ups by default, with `--sort macro|recall|blockers`, grouping reasoning levels of the same model under brackets and marking active `review-gate` reviewers) and `scripts/heatmap` (all complete active `review-gate` reviewers plus any other complete model at or above 15% known share), passing `--label <id>=<Display Name>` (and `--family <id>=<Family>` if its display prefix doesn't match a known family in `chart_meta.py`) for any model ID not already in `MODEL_META` and logging omitted models to stderr — into `<data>/recall-chart.png` and `<data>/correlation-heatmap.png` for the private state repo, and in a separate worktree of the skills repository with `--out <worktree>/docs/skills/reviewer-benchmark/recall-chart.png` and `--out <worktree>/docs/skills/reviewer-benchmark/correlation-heatmap.png` for the owner to merge (never dirtying or switching the main checkout, so `scripts/sync` and `doctor` stay clean). Then, in a few lines:

- what the numbers can't carry: a share is good to about four points either way on a hundred defects, so name tiers, not an order, and treat small differences in pairwise counts or correlation as noise;
- which models didn't report in time, and how often;
- which reports were voided for using an answer, and on which hosts;
- what wasn't checked (the findings a model itself called nits);
- the defects still in today's code.

Add the tables, with their date, the set's version and the scorer (and any that stood in), to `results.md` in the data folder, and commit the data folder in its repository. Push it only when the owner asks: the reports quote their code.
