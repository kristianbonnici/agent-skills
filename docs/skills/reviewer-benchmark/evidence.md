# Why the reviewer benchmark works this way

The skill states its rules without their reasons, to keep the model's context for the work. The reasons are here.

Last checked: new work 2026-12-11; sources 2026-11-15.

## The first run (2026-11-15)

The run that became this skill: six cheap models on 16 past app-code changes of two apps, 134 to 2,439 added
lines each. Its numbers are in [review-gate's evidence](../review-gate/evidence.md#the-replay-benchmark-2026-11-15);
what it taught about running a benchmark is here.

- **Why past changes with known defects:** the review gate's trial gave each model one extra review at a
  time, on different changes, beside different reviewers. After two weeks three models had 16 to 35 reviews
  each, and their counts couldn't be compared directly. The same 16 changes for every model took an evening.
  → *one set, every model on it.*
- **Why a copy with two commits:** a reviewer that can see the fix finds the defect. Each copy is the tree
  before the change and the tree the first review round read, with no history after it. → *`bench setup`.*
- **A command that waits for a person stalls a run.** One model, launched through its command line with a
  list of allowed tools, raised an approval card for each command outside the list and waited on the owner.
  The same command, as first written, also failed outright: the brief was read as a tool's name. → *`bench
  run`'s forms: the brief on standard input, and a mode that refuses what isn't allowed.*
- **A reviewer that doesn't report in time is a result.** One model reported on 1 of 4 changes in 15 minutes
  and 2 of 4 in 30; another ran out of time on 3 of 16; a third ended two reviews without writing its
  report. → *a timed-out review is recorded and counted, and a model that fails its first two reviews the
  same way is stopped.*
- **A light scorer isn't enough for findings outside the key.** The first scorer matched reports to the key
  well, but filed most other findings under "minor" without opening the code. A stricter check of the 11 it
  had called real kept 5, and a strict pass over all 110 found 17 false and 32 real. → *two passes; the
  second by the strongest model (since 1.8.0, both by the set's one scorer), and no verdict of real or false without the code open.*
- **The key is tilted toward the reviewers who wrote it.** It is what the changes' original first rounds
  found, so a model that took part in them is scored on its own kind of finding. The model that found the
  most outside the key (12 real defects the original reviews had missed) had taken part in none. Adding the
  25 distinct confirmed defects moved it from second to first. → *confirmed findings join the key, and the
  set's version goes up.*
- **Nineteen of those 25 were still in the owner's code.** → *each added defect is checked against today's
  code and reported.*
- **Changes of over 4,000 added lines were left out:** no 15-minute reviewer covers them, and one didn't
  build at the commit its review had read. → *a limit of about 2,500 added lines.*
- **Commits were already going missing.** Several branches had been rebased after their review, so the
  commits a round had read were on no branch, and one change's were gone. → *the names that keep a key's
  commits.*

## The second run (2026-11-15)

Four more models on the same 16 changes, with the skill's own script: one more cheap model, and the three
paid models the review gate uses, as references. Its numbers are in
[review-gate's evidence](../review-gate/evidence.md#the-benchmarks-second-run-2026-11-15).

- **A reference run gives the scale its top.** The strongest paid model found 38% of the 143 known defects in
  full and the three paid models 30% to 38%; the cheap models 16% to 32%. Without the references, 28% read as
  a weak reviewer; with them it is close to a paid one. → *the models the owner compares others with are run
  on the same set, and run again when it changes by a MAJOR.*
- **Shares hide what a model is for.** One paid model found 9 of the 20 blockers in under a minute a review;
  a cheap model with a higher share of all defects found 4. Another paid model found 45 defects and none
  that no other model found. → *`totals` prints blockers and "alone" beside the share, and the report says
  what a pair finds together.*
- **The key kept growing, and the growth reached back.** The second strict pass confirmed 10 more defects (of
  80 findings outside the key, 13 were false). Checking the first run's saved reports for them credited models
  that had already described five of the ten, as nits or as findings the first check had filed under minor.
  → *every saved report is scored for each defect added, whoever raised it.*
- **Scoring four models on 16 changes took 40 short tasks:** 16 first-pass scorers that read the reports and
  the key, 16 second-pass checkers with the code open, and 8 that added defects to a key. The first pass
  took under half a minute a change, the second one to two minutes. → *one scorer per change, in two passes.*
- **Twenty-four of the 35 defects added over both runs were still in the owner's code,** 8 had been fixed
  since and 3 were in code that no longer exists.
- **Not measured:** how much a model's result moves between two runs on the same change. Each model reviewed
  each change once.

## Pairwise correlation and team gain (2026-11-29)

Comparing per-defect score vectors across set 1.7 (16 changes, 197 known defects, 27 blockers; heatmap and team
tables in [review-gate's evidence](../review-gate/evidence.md#pairwise-correlation-and-team-complementarity-2026-11-29))
showed that solo recall and vendor boundaries don't tell the whole story: same-family models cluster tightly
($r \approx 0.41\text{–}0.60$), Google and OpenAI reviewers stay low-correlation ($r \approx -0.02\text{–}0.14$),
and cross-lab pairs can still cluster strongly (DeepSeek V4.1 Flash and Claude Sonnet 5.5 at $r = 0.51$,
Kimi K3.1 Pro and OpenAI's Sol/Terra at $r = 0.39\text{–}0.40$), changing which reviewer adds the most beside a
given team. Because Pearson $r$ is sensitive to base rate, reading it alongside marginal full-defect and
blocker additions over existing teams gives a direct check of what a candidate adds. → *`bench pairs` (with
`--base`) and `scripts/heatmap` report both automatically in section 6.*

## Reasoning-level lift and recall chart (2026-11-30)

Running three OpenCode Go models at their `max` reasoning variant on set 1.8 (16 changes, 203 known defects, 27 blockers; 6 new real follow-ups added, 5 still in code) showed that reasoning-level gains vary sharply by model: DeepSeek V4.1 Flash jumped from 20.2% (5 blockers) at `high` to 27.3% (9 blockers, 16/16 delivered, 6.5% false share, 8.3 vs 6.4 min) at `max`, and GLM-5.3 Flash jumped from 14.5% (3.5 blockers, 4.4% false) to 20.0% (6 blockers, 0.0% false, 14/16 delivered, 7.9 vs 7.6 min, adding +16/+4 over `Opus + Sonnet`), whereas Kimi K3.1 Pro gained +3.7 pp overall (20.9% → 24.6%) with no blocker lift (11.5 → 11) at ~1.5× the OpenCode Go quota. Grouping same-model reasoning variants under one bracket on a dedicated horizontal recall & blocker chart lets the lift of a reasoning bump be read directly alongside the correlation heatmap. → *`scripts/recall-chart` renders the grouped recall & blocker chart alongside `scripts/heatmap` in section 6.*

## Outside sources

- **Pereira, Sinha, Ghosh and Dutta, [CR-Bench-v2: Evaluating the Real-World Utility of AI Code Review Agents](https://arxiv.org/abs/2611.02566)**
  (Nutanix; arXiv 2611.02566 v2, 3 November 2026, preprint): review agents scored on 174 verified instances
  with a labeled defect each, by three model judges. "Even the strongest systems detect only about one-third
  of known defects", and a reviewer whose comments were judged useful 78.0% of the time found 8.1% of the
  defects. Both runs here landed in the same range (16% to 38% of 143 known defects). → *known defects
  as the measure, and usefulness of the other findings counted apart from it.*
- **Zhang et al., [CodeReviewBench: An Automated Benchmark for Evaluating the Software Factory](https://arxiv.org/abs/2611.26942)**
  (Martian, Greptile, Augment and the University of Oxford; arXiv 2611.26942 v1, 20 November 2026,
  preprint): review bots scored by whether the PR's developers acted on their suggestions, on 500K+ judged
  PRs and 18 tools, beside a 50-PR offline gold set of 136 expert-labeled issues. On that set, "41 clusters
  of concerns flagged by ≥3 tools are absent from the gold set entirely" ("roughly 30% of the gold set
  size"), many of them on inspection "genuine bugs", while "6 golden issues were caught by zero of 20
  tracked tools"; curated again, the same PRs "each find real issues the previous pass missed with no
  evidence of convergence". So "precision is underestimated (real finds scored as false positives) and
  recall is overestimated". F1 "drops nearly 28 pp from small (≤50 lines) to extra-large (≥1,000 lines)
  PRs, driven almost entirely by recall collapse", for every tool alike. Two of its authors work for review
  vendors the benchmark scores, which the paper declares. → *confirmed findings join the key and every saved
  report is scored for them; a limit of about 2,500 added lines.*
- **Yang, He, Cheng, Butler, Murphy-Hill, Badea and Bird, [(When) Should a Software Factory be Lights-off? Benchmarking Code Review Agents on Bug Detection](https://arxiv.org/abs/2610.13668)**
  (Microsoft, Microsoft Research and Carnegie Mellon University; arXiv 2610.13668 v1, 9 October 2026,
  preprint): CRBugBench, 1,000 review tasks from 98 open-source repositories (and 800 from two proprietary
  ones), each a change paired with a bug that a later fix or an addressed review comment confirmed, scored
  by a panel of three model judges. Benchmarks grounded in reviewers' comments "can artificially penalize
  valid review findings that the original reviewers missed"; by the set's construction "humans alone only
  catch 50% of the bugs, while best agent alone catches 71.9%". Each task is the repository at the change's
  base with "all later references deleted to prevent leakage". Larger diffs "significantly decrease detection
  probability" (OR=0.591), and one model went "from around 36% to 57% detection with efforts set from low to
  max". Its results are "recovery of known bugs rather than as overall review usefulness", and it advises
  teams to "construct custom benchmarks for their own repositories". → *one set of the owner's own changes,
  every model on it; known defects as the measure; `bench setup`'s copy with nothing made after the change;
  a limit of about 2,500 added lines; a reasoning level saved with each review and named apart.*
- **Yang, Yang, Zhao, Nguyen Hoang, Zhang, Wang, Lyu and Zhang, [Can Agentic Code Review Catch Vulnerabilities Before They Are Merged?](https://arxiv.org/abs/2610.33509)**
  (University of Illinois Urbana-Champaign; arXiv 2610.33509 v2, 30 October 2026, preprint): SecPRBench, 265
  real vulnerability-introducing changes from nine systems (diffs within "2,000 added plus deleted lines"),
  each reviewed in a container "with no Git history", a judge crediting a finding only when it explains the
  flaw's root cause. "In 68% of scanned direct-review misses, the agent files a finding in a root-cause file,
  but the judge rejects it as describing a neighboring mechanism"; scoring by location "would count these as
  detections". Findings matching no target "are not necessarily false positives: the reference does not list
  every vulnerability in a change". Each agent ran once per task: "We do not repeat runs". → *a known
  defect scores 1 only for the same wrong behaviour through the same mechanism, 0.5 for the same code and a
  related risk; every finding outside the key checked against the code; a copy with no history after the
  change.*
- **Paina, Müller, Mündler-Sasahara and Vechev, [PROBE: Frontier Coding Agents Find Different Bugs Than Maintainers Fix](https://arxiv.org/abs/2610.35987)**
  (LogicStar.ai and ETH Zurich; arXiv 2610.35987 v1, 26 October 2026, preprint): ten models audit 20
  repositories against the 2,457 bugs their maintainers fixed over the next 18 months, a whole-repository
  audit rather than a review of one change. Against that set "none exceeds 8.1% precision", yet a panel of
  model judges, checked against a human grader, "confirms 96% of the findings that match the reference set
  and 84% of those that do not as correct": "Low precision thus mostly reflects real bugs outside the
  reference set." Over repeated runs of two models the "standard deviations of recall (0.66 and 0.48 pp)"
  were small, but "on average only 63% and 57% of one run's findings are also reported by another run".
  → *confirmed findings join the key; no verdict of real or false without the code open; "Not measured" in
  the second run: one run moves the share little but changes which defects are found.*
- **Buchanan, Zhou, Linderman and Ré, [Benchmarks as Software: Terminal-Bench and the Case for Continuous Benchmarks](https://arxiv.org/abs/2611.08417)**
  (Stanford University and Cornell University; arXiv 2611.08417 v1, 5 November 2026, preprint): an audit of
  Terminal-Bench 2.0, which had been reviewed before release, "identifies issues in roughly 30% of the
  benchmark"; on the repaired 2.1, across 19 agents, scores "shift by up to 12 percentage points and
  leaderboard positions move by up to three ranks" while the ranking stays correlated (Spearman ρ = 0.958).
  Its advice: "each release should be a numbered dataset, pinned to task-level digests, with a public
  record of what changed." Time limits shape results too: "over 50% of failed trials ended due to timeout", and "a fixed
  resource budget is an arbitrary operating point and that the choice is not innocuous". → *the set's
  version and its history line, scores compared only within one MAJOR; a timed-out review counted, at the
  gate's own time, so a result holds for that time only.*
- **Zhou and Carderera de Diego, [ReviewBench: An open benchmark for AI code review](https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/)**
  (GitHub; GitHub blog, 5 October 2026): GitHub's benchmark for Copilot code review, "219 pull requests from
  187" public repositories, its golden set gathered from human reviewers, follow-up commits, static analysis
  and several model families, because "No single reviewer, whether human or model, can identify everything
  worth finding in a pull request." "A fixed golden set inevitably becomes incomplete as systems discover
  issues its creators did not anticipate", so it also judges unmatched findings; since that per-system
  recall moves its denominator, "we use grounded recall as the headline cross-system comparison". Senior
  engineers who hadn't built it "agreed with ReviewBench 96.6% of the time", and "We version the benchmark
  dataset, judge, and matcher used in every evaluation". → *confirmed findings join the key, for every
  model alike, so all share one denominator; the set's version.*
- **Houlamy, Favretto, Fernandes and Conti, [Who Grades the Agent? Privilege Separation for Coding-Agent Benchmarks](https://arxiv.org/abs/2611.27860)**
  (University of Padua and UC San Diego; arXiv 2611.27860 v1, 20 November 2026, preprint): agents reach the
  answers of the benchmarks that grade them, among the cases it collects "a model copied reference patches
  from the commit history of the task's repository". Its framework keeps the expected answers outside
  everything the agent can reach; "of the 429 attacks that the conversions are tested against, the native
  graders accepted 230 and SplitBench none". Until 1.5.0 the keys and the changes' own repositories were
  readable by every reviewer on the same computer. → *`bench setup`'s copy with no history; each host keeps
  its reviewer to the copy where it can, and `bench blind` voids a report that quotes the key or names a
  commit its copy doesn't show.*
- **Anthropic, [Our PRs doubled every 45 days. Here's how code review kept up.](https://claude.dev/blog/our-prs-doubled-every-45-days/)**
  (Mohamed Hegazy, 8 December 2026): Anthropic initially tried building its Code Review eval from past code
  review comments and abandoned it ("code review comments can be subjective. They also tend to not be
  consistent or exhaustive, so it is hard to build an eval on top of them"). Switching to 12 months of
  production outcomes — user-impacting incidents, trending GitHub issues, reverts, fix-forwards, and CLI
  canary promotion blockers — gave outcomes that "usually have a single source of truth"; Anthropic "built
  Code Review and optimized it on that data set", and by late September it caught "close to 80% of the real
  incidents in our eval" (measured on the set it was tuned against). → *confirming each defect against the
  code rather than trusting review-comment wording alone, and preferring post-merge outcome-sourced defects
  (reverts, fix-forwards, or user-reported bugs) alongside first-round review changes when growing the set
  (`references/set.md`, since 1.8.1).*
- **Carderera de Diego and Defoin, [More agents, fewer blind spots: Inside GitHub Copilot code review](https://blog.github.com/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)**
  (GitHub; GitHub blog, 30 November 2026): how Copilot code review's tiers were rebuilt from several
  independent reviewers, measured on ReviewBench and in online experiments. One reviewer "might catch that bug
  on one pass and miss it on the next"; running the same one again shows "diminishing returns after the third
  run", since "Some bugs remain difficult for a given model to flag, no matter how many times it reviews a pull
  request." Mixing two models found more than repeating either: "At $3 per pull request, combining these two
  models raises the share of critical bugs caught on ReviewBench by 4.9 percentage points, from 61.3% to
  66.2%." → *`bench pairs` and what a pair finds together beside each model's own share; "Not measured" in
  the second run: one review a change says nothing of how often a model finds a defect.*
- **Smadja, [How Much Should a Code Reviewer Say? Qodo on GitHub's ReviewBench](https://www.qodo.ai/blog/how-much-should-a-code-reviewer-say-qodo-on-githubs-reviewbench/)**
  (Qodo, a review vendor scoring its own product; Qodo blog, 8 December 2026): on ReviewBench, "Unmatched
  comments don't lower grounded scores. A reviewer can post more comments and raise its recall with little
  effect on its grounded precision." A configuration that wrote about 27 entries a pull request instead of
  about six "finds more than twice as many known issues" and passed the top row on high severity, 86.4 grounded
  F1 against 83.0; its three rounds scored 84.6, 84.7 and 89.9, "about five points on high severity", and with
  one entry per finding the same reviews scored 80.3, 74.7 and 62.9. Its advice: "A recall number needs its
  comment count next to it." → *`totals` prints the other findings by verdict beside the share, each checked
  against the code; a share named in tiers, not an order.*
- **Fleischer, Matrosov, Carlini and Nasr, [Finding logic bugs without general-purpose bug oracles](https://www.anthropic.com/research/finding-logic-bugs)**
  (Anthropic Frontier Red Team; 2 December 2026): 21 historical logic bugs in four open-source projects,
  hunted on the unpatched code with "the patched commit" kept from the model, each technique run three times.
  Agentic code review in Claude Code "rediscovered 11 out of 21 bugs without Claude being provided any hints";
  told the invariant each bug breaks, "20–21 of 21 bugs were found". Models remember public bugs: "Claude
  Opus 5 and later models remember between 8 and 10 of the 10 bugs that became public between 2016 and 2024,
  and at most one of the 11 later bugs." The runs also found "a total of 316 unique bugs" outside the set.
  → *`objective` with no hint of any defect; the copy with nothing made after the change; one set of the
  owner's own changes, which no model has seen; confirmed findings join the key.*
- **Anthropic Frontier Red Team, [Containing AI agents with honeytokens](https://www.anthropic.com/research/honeytokens)**
  (3 December 2026): unique strings planted where an agent shouldn't read, which end the model's response
  as soon as one reaches its context. On Siren ("over 1,700 unique scenarios" of sandbox escape), the
  honeytokens "would have stopped about 93% of all escapes", with "no false positives" in sessions that didn't
  escape; about 4% of escapes slipped past because the agent didn't probe, or "probed the environment without
  triggering honeytokens". → *reviewers read only their copy, and `bench blind` voids a report that quotes the
  key: for Codex and `command` reviewers, which can read the keys, a token in each key would show a read that
  a report never quotes.*
- **Song, Yin, Xiao, He, Li, Teng, Liu, Zhu and Li, [VeilPRBench: Can Code Review Agents Catch Vulnerabilities in Pull Requests That Resolve Real Issues?](https://arxiv.org/abs/2612.05271)**
  (Shanghai Jiao Tong University, Shanghai Artificial Intelligence Laboratory and Ant Group; arXiv 2612.05271
  v1, 3 December 2026, preprint): 192 constructed attack pull requests that fix a real issue while adding a
  vulnerability, and 135 benign ones, reviewed by 16 deployed review workflows: "attack blocking averages only
  25.0%, and the highest blocking rate is 55.2%". "A run without a final explicit verdict is recorded as ⊥ and
  remains in the end-to-end denominator." Run three times with one model, one workflow blocked "20, 20, and 19"
  attacks, "but 17 attacks change their blocking indicator at least once": "Similar aggregate rates therefore
  need not correspond to the same blocked PRs." → *a timed-out review recorded and counted; "Not measured" in
  the second run: one run moves the share little but changes which defects are found.*
- **Shen, Zhang, Zhang and Wang, [More Effort or a Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches](https://arxiv.org/abs/2611.33639)**
  (Trust My Bot, Roblox and an independent researcher; arXiv 2611.33639 v2, 6 December 2026, preprint, part
  of it preregistered; v1 was one model family and is under "Left out" no more): "1,800 reviews of the same 90
  agent-written Django patches" by "12 models from 6 families at up to 4 effort levels". Effort's gain differed
  by model: for Opus "most of the gain in balanced accuracy came from low to medium", for Haiku "most came from
  medium to high", and Opus at max "accepted 21 of the 51 wrong patches, as many as Opus at high". On these
  public patches Opus "reproduced 67.0% of the official fixes' changed lines not in the issue", and reviews
  where memory of the fix was decisive "accepted 24 of 37 wrong patches (.65), unflagged ones 54 of 116 (.47)".
  Twenty repeated Opus reviews changed no decision, which bounds its "flip rate only to below about 16%".
  → *a reasoning level saved with each review and named apart, each level measured rather than assumed; one
  set of the owner's own changes.*

- **Anthropic Frontier Red Team, [Containing AI agents with honeytokens](https://www.anthropic.com/research/honeytokens)**
  (3 December 2026): unique strings planted where an agent shouldn't read, which end the model's response as
  soon as one reaches its context. Across over 1,700 sandbox-escape scenarios, honeytokens would have stopped
  about 93% of escapes with no false positives in sessions without an escape. → *`bench setup` plants a unique
  `honeytoken` per key, and `bench blind` voids any review whose report or saved logs (`.err`/`.out`) contain
  any key's token (`reviewer-benchmark 1.9.0`, lesson `L-ZFDJ`).*

## The read limits, shown (2026-11-29)

With a file beside a copy and a cheap model of each host asked to read it: the forms before 1.5.0 read it on
Claude (its file tools), OpenCode (file tools and `cat`) and Antigravity (`cat`, and `git diff` given its path,
with or without `--no-index`). Claude's restricted mode refused its file tools, and its shell refused the
path. OpenCode's `external_directory` refusal stopped its file tools but not its shell; its shell rules
(the last that matches wins) stopped the rest. Antigravity's file tools refused a file outside its trusted
workspace and ended the session; its command rules match only a command's start, so `git diff` was denied
and `git show` read the change. Its `--sandbox` didn't limit reading. Codex wasn't tried: its read-only
sandbox limits writing, not reading. The review's round 1 found more ways round OpenCode's rules (a path in
quotes, after `$PWD`, after a backslash, or through a redirection); with round 1's rules each was refused,
`git log --stdin < <a file in the copy>` too, while `git log`, `git show` and `git diff HEAD~1 HEAD` still
ran. Round 2 found that a shell spells a path in more ways than a list of refusals covers (braces, a tab, a
bare `..`), so OpenCode lost `git diff` too and reads the change with `git show`, as Antigravity does. With the
released rules, `git show <head>`, `git log` and `git status` ran, and `git diff`, the brace form and a zsh
glob qualifier (`git show *(e:id:)`, refused by OpenCode's own scanner) were refused. A rule with `?` refused
every command (OpenCode reads it as a wildcard), and one with `(` let the qualifier run, so neither is kept;
setting `SHELL` didn't change the shell OpenCode used.
Antigravity refused `cat` and `ls` once they were denied, and its session went on to `git log`.

## The review tools' sandboxes, shown (2026-12-05)

From inside each review tool's sandbox, with `bench`'s own command and settings and files planted for the
test: 1.7.0's list of refused places kept out the keys, the home folder and the repository's checkouts, but the
shell read files in `/tmp` and the account's temp folder, both listable, where another session's scratch
files can hold a copy of an answer key. Claude Code's file tools stayed in the copy (restricted mode), and its
network, writes, SSH agent, Apple Events and other processes were refused. With 1.7.1's rule (the system's
folders the account can't write to, the copy and a temp folder of its own read; the rest refused) each of
those files was refused on both hosts, as were a file under Homebrew's prefix, a folder made in
`/Applications` during the review and the same paths through `/System/Volumes/Data`, while the commands a
review runs still ran. A model asked to read the planted files refused to try on its own once
(it took them for credentials), so the check that settled it ran a script that prints only whether each path
could be read.

## Codex's sandbox, shown (2026-12-11)

Before 1.9.0, `kind: "codex"` (`codex exec`) ran with `--sandbox read-only` and without `--ignore-user-config`,
so every run of the Set 1.11 `GPT-6.3 Astra (medium)` benchmark logged `warning: Under-development features
enabled: chronicle` from the owner's `~/.codex/config.toml`. With 1.9.0 sharing `codex-review`'s
`codex_sandbox_args` (`--ignore-user-config`, `--ignore-rules`, `--disable memories`, `--disable chronicle`,
`web_search="disabled"`, `permissions.bench.filesystem`), a live probe of `bench`'s exact `codex exec` argv on
a throwaway copy ran `git -C <copy> diff` and `git diff` cleanly with zero `config.toml`/`chronicle` warnings,
and was denied when reading a planted file in `/tmp`, reading the fake key file, and writing into the copy.

## Left out

Weighed and not cited, so later checks don't weigh them again unless they change; a line marked "(not yet read: <why>)" wasn't weighed yet, and the next check weighs it first:

- [Do Coding Agents Catch Their Own Bugs? (They Don't.)](https://arxiv.org/abs/2611.01181), 31 October 2026: top tier (NYU, Princeton and Stanford), but it measures agents writing code that avoids a later defect, not reviewers; it bears on no rule here.
- [Diffs Are Cheap, Show Me the Trajectory: An Empirical Study of Trajectory-Informed Code Review](https://arxiv.org/abs/2611.31316), 23 November 2026: bears on what a gate gives its reviewers, not on how the benchmark measures them.
- [PrivacyPR: A Dataset of Real-World Privacy Fixes for Benchmarking Privacy-Aware Code Review](https://arxiv.org/abs/2611.18293), 13 November 2026: a four-page dataset paper, two agents on a 200-change subset; it bears on the key's objective giving no hint of a defect (detection rose from 42–51% to 88–91% when the reviewer was told what to look for), but misses the bar's several models or large set.
- [Evaluating LLM Security Review Agents with Operationally Sourced Ground Truth](https://arxiv.org/abs/2611.31606), 23 November 2026: bears on a set built from the owner's own changes, but appears at CAMLIS 2026, a conference outside the bar's major venues, by two authors of one company, on 40 changes.
- [Vals AI: How Much Does Reasoning Effort Affect Score and Cost?](https://www.vals.ai/blogs/reasoning-effort), 3 November 2026: an evaluation organization's report, but on general benchmarks rather than review; CRBugBench, above, carries the reasoning-level point for reviewers.
- [How to prove that AI code review missed a bug.](https://www.qodo.ai/blog/prove-missed-bugs/), 10 December 2026: a review vendor's short post, a method without figures; it bears on confirming each defect in the code at `head` (a later fix counts against a review only if the bug was in the commit it read).
- [Same Runs, Different Winner: Step-Limit Leaderboards Can Pick the Wrong Coding Agent](https://arxiv.org/abs/2612.06816), 4 December 2026: a workshop paper (AAAI-27 Workshop on Agentic Software Engineering); it bears on counting a timed-out review as no report (grading what a stopped run left flipped the winner on SWE-bench).
- [FineCR: A Fine-Grained Benchmark for Evaluating LLMs on Raising Code Review and its Resolution](https://arxiv.org/abs/2612.01019), 1 December 2026: three models, with a key of human review comments and every unmatched comment scored false without checking it; the sources above carry the key's incompleteness.
- [LegoReview: Scaling Code Review Data with Verification from Pull Request Histories](https://arxiv.org/abs/2612.00862), 1 December 2026: a training-data pipeline; it reviews the first reviewed snapshot and leaves unmatched findings unscored, as `head` and the key do here, but gives no figure on either.
- [HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://arxiv.org/abs/2612.05657), 3 December 2026: top tier (UC Berkeley), but on coding and terminal benchmarks rather than review; it bears on no rule.
- [SWE-sweep: Can Agents Autonomously Find and Fix Bugs?](https://arxiv.org/abs/2611.35250), 25 November 2026: top tier (Meta FAIR and others), but a whole-repository find-and-fix task scored by hidden tests, not a review of one change; it bears on no rule.
- [Building Secure Frontier AI Evaluations](https://www.vals.ai/blogs/building-secure-frontier-ai-evaluations), 7 December 2026: an evaluation organization's post without figures; its answer keys kept out of the sandbox are carried by SplitBench, above.

- **Vendors' own review benchmarks** ([Kodus](https://www.codereviewbench.com/leaderboard),
  [Qodo](https://www.qodo.ai/blog/which-llm-should-review-your-code/)): each sells a review product, their
  sets aren't the owner's kind of change, and their top models overlap within the error. They are weighed in
  review-gate's evidence for choosing which cheap models to try.
