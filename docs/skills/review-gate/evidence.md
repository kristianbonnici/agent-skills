# Why the review gate works this way

The skill states its rules without their reasons, to keep the model's context for the work. The reasons are here.

Last checked: new work 2026-12-11; sources 2026-10-30.

## Our own runs (study of 2026-10-30)

263 task handoffs from 21 overnight runs of the long-horizon orchestrator, 2026-10-04 to 2026-10-29,
across a macOS app, a website and these skills. Almost every task had 1 to 5 fresh reviewers (Claude
Opus and Sonnet, a few Codex and Gemini), and the task verified each finding before fixing it. A model
sorted each finding; where to draw the line between serious and minor is a judgment, so read the numbers
as rough. The per-task details stay in the owner's private records.

- **Findings:** about 3,690 in all. About 9% were serious (a real defect that would have shipped),
  75% minor (docs out of step, a weak test, wording) and 15% rejected by the task as wrong.
- **Tasks with at least one serious finding:** 62%. A review that found nothing was practically
  unknown.
- **Where serious findings came from:** almost all from changes that read outside input, touched
  security or privacy, the user's files and settings, processes, concurrency or lifetimes, or release
  machinery. Examples of the kind:
  - a link that made the app act without asking first;
  - a cleanup that deleted data another running copy still needed;
  - a script that could stop the user's own running app;
  - a setting flipped in another app while a password field had focus;
  - crashes on crafted input.

  Docs-only, wording and visual-polish tasks almost never had one. A run of nine visual-redesign tasks
  had 4 serious findings, against 43 the tasks rejected as wrong. → *the three levels, and what makes a
  change deep.*
- **More reviewers:** more reviewers went with more serious findings per task (0.65 with one reviewer,
  1.12 with two, 2.04 with three or more). Larger tasks got more reviewers, though, and the serious share
  of findings stayed at 8–15% whatever the count. A second reviewer sometimes caught what the first
  missed, and sometimes duplicated it. → *two reviewers only at Deep, with different focus.*
- **A second round after fixes:** found something new in 18% of tasks, including defects the fixes
  themselves introduced. → *re-review after a fix that changed logic.*
- **Long loops:** a few tasks ran 3 to 5 rounds for one real finding. → *re-reviews that look only at
  the fix, and a stop when rounds stop converging.*
- **The gate's review of its own first version** (Codex's Terra, 2026-10-30): rounds found 7, 4 and 2
  must-fixes, all real. A flat cap of three rounds stopped a review that was settling, so rounds 4 and 5
  are allowed while each round finds fewer must-fixes than the one before. Under that rule, rounds 4 and
  5 found 1 and 0, and the review converged. → *converging, not counting.*
- **Codex's GPT-6.1 Sol as a reviewer:** in a few tasks, it found issues that three Claude reviewers had
  missed. → *a reviewer of another family by default.*
- **Gemini as a reviewer:** the weakest. One review declared "no defects" on evidence that didn't hold
  up, and another took three rounds for two wording fixes. → *Gemini doesn't review.*
- **Reviews lost to limits:** several reviews hit a usage limit or stalled, and returned nothing. →
  *a fallback for every reviewer, and free reviewers never waited for.*
- **OpenCode's free models:** this study has no data on them as reviewers. The gate records each
  reviewer's must-fixes, the must-fixes only it found, and its rejected findings, so the next study can show whether they earn a
  place at more levels or fewer.

### T3 tools missing after a context summary (2026-11-25)

One Antigravity task in T3 ran its reviewers through T3 for 7 reviewer threads, then, after a context
summary, no longer saw `delegate_task` or `schedule_task` among its tools and ran the next 13 reviewer
runs from the command line: no approval or pace checks through T3, and none of the 13 in the run's costs or
map. `acp-mcp-call`, which the same task had used before, reaches every T3 tool from the shell.

## Outside sources

- **Anthropic, [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/)**
  (Addy Osmani, Morgan Westlee Lunt, Qing Wang, 15 October 2026):
  - Before a pull request exists, the change shows its test and build output, and a subagent with fresh
    context reviews the diff.
  - On the pull request, several agents hunt for bugs and a separate group votes on each finding; only
    findings enough of them agree on are posted, tagged Important, Nit or Pre-existing.
  - A classifier sets how many human approvals a change needs, from what it changes.
  - One pull request went through more than 50 review rounds overnight, and about 59% of what kept being
    flagged had been there since the first pass. A cap of three rounds, re-reviewing only the diff and
    never repeating a finding raised passing after one round from 65% to 78%, and cut changes needing
    five or more rounds from 8.9% to 1.5%.

  → *the pre-existing tag, stopping a loop, diff-only re-reviews without repeats, levels set by what
  the change touches, and a second opinion on an unconfirmed must-fix at Deep.*
- **Anthropic, [Our PRs doubled every 45 days. Here's how code review kept up.](https://claude.dev/blog/our-prs-doubled-every-45-days/)**
  (Mohamed Hegazy, 8 December 2026), across Anthropic's web, desktop, mobile, and CLI repositories (June–November 2026; merged changes grew more than 12× in 23 weeks and more than 7× from June to October):
  - From June to October, merged reverts per 1,000 merged changes (excluding fix-forwards) fell by about two thirds, from 4.9 to 1.6, while over three months Claude chat API availability rose from 99.76% to 99.988% and Claude Code API availability from 99.82% to 99.985%. By early November, 96% of changes landed with one human or fewer, and about a third with no human review where policy allowed.
  - A rigid multi-vector decision tree for risk classification had poor precision (flagging too many safe changes). Describing the system's real risks and letting a classifier decide worked better, and a single cross-cutting policy failed across different products ("either too strict or too loose"), leading to a default top-level policy with per-folder and per-product overrides (`Claude Approvals`).
  - `Claude Approvals` checks whether follow-up edits changed intent or scope before requiring re-approval, while Code Review focuses on important issues rather than nits or pre-existing issues, gives feedback on the pattern rather than every instance, and focuses later rounds on new changes without reopening closed findings.
  - Built an outcome-based eval over 12 months of user-impacting incidents, trending GitHub issues, reverts, fix-forwards, and CLI canary blockers (rather than subjective review comments); Anthropic "built Code Review and optimized it on that data set", and by late September it caught close to 80% of the real incidents in that eval.
  - Cites **Fiona Chen and James Stratton, [Artificial Intelligence in the Firm: Bottlenecks in Software Production](https://fion.ac/jellyfish.pdf)** (Harvard University, 19 November 2026, preprint; two authors, cited alongside Anthropic's report for its scale: 445M work events, 720,542 workers, 655 firms, Jan 2021–Aug 2026): after AI coding-agent adoption, lines of code rose an additional 44.0%, commits 36.0%, and PRs opened 35.7%, while submission-to-merge time rose 56.1% (+59.9% backlog wait, +58.5% active review time) and review comments per PR rose 38.6%; even though 79.1% of firms had adopted AI code review tools by July 2026, keeping humans in the loop on most reviews kept review as the bottleneck.

  → *levels set by risk boundaries, skipping re-review on non-logic wording nits, R2+ focused only on fixes without reopening closed findings, fixing the underlying cause rather than each instance, and base-commit project rules — including repo-specific level and severity overrides while keeping external-input, security/privacy, and destructive-data rules as floors (review-gate 8.26.0, `L-SDM4`).*
- **GitHub, [More agents, fewer blind spots: Inside GitHub Copilot code review](https://blog.github.com/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/)**
  (Alejandro Carderera de Diego and Timothée Defoin, 30 November 2026):
  - "At a fixed price, we've found that several smaller, independent reviewers using complementary models often
    outperform a single reviewer powered by a stronger model." Running the same reviewer again shows "diminishing
    returns after the third run", since each model has blind spots more runs don't fix.
  - On ReviewBench, GitHub's own benchmark of 219 pull requests, combining GPT-6.1 Sol and Claude Opus 5.5 (both at
    high) at $3 a pull request raised the share of critical bugs caught "by 4.9 percentage points, from 61.3% to
    66.2%", against repeated runs of either model alone.
  - Findings are merged by voting (a finding too few reviewers raised is dropped) or by an agent that checks each
    finding against the code; the second costs more and "in our experiments, produced higher-quality findings".
  - Three tiers, tuned on online experiments over 1.4 million pull requests and 30K internal reviews; Max (4× GPT-6.1
    Sol, 2× Claude Opus 5.5 and 2× GPT-6 Astra) leaves "about two findings per review, compared with about 1.1 to 1.2"
    for the cheaper tiers, takes about 12 minutes at the median against about four, and is for pull requests
    "where a missed bug would typically cost more than the review".

  Its mixing gain is measured on its maker's benchmark, and its tiers are chosen by the user, not from the diff.
  → *a reviewer of another family by default and reviewers of different families at Standard and Deep, more
  reviewers and time where a missed defect costs more, and every finding checked against the code rather than
  counted by agreement.*
- **Anthropic, [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/)**
  (Lance Martin, 8 December 2026):
  - On a 44-ticket support-desk benchmark with Claude Opus 5.5, a reviewer model checking every tool call raised average cost per ticket by ~89% with no accuracy gain; in its game-maker harness, Anthropic moved its evaluator from intermediate build stages (Opus 4.5) to a single final completion check (Opus 4.6+).
  - A verification ritual ("look the order up again after any refund or escalation") raised cost ~23% with no accuracy gain, and an effort booster ("be extra careful on every ticket") raised cost 11%; linked [Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5) docs also note that Opus 5.5 at `medium` effort matched or beat Opus 5 at `high` on Anthropic's coding evaluations and advise running an effort sweep rather than carrying over earlier defaults.

  → *running one gate on the finished committed change rather than per-step checks, neutral reviewer briefs, and choosing reviewer models and reasoning levels from measured replay results (`reviewer-benchmark`).*
- **Anthropic, [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)**
  (Addy Osmani, 21 December 2026), a vendor's guide to its own model, with no measured figures on these points:
  - For work people will see, it advises fresh subagents "that hadn't worked on it" as reviewers and a limit on the rounds,
    "e.g., 'two rounds max.'"
  - "Sometimes when running with other agents, Opus 5.6 will stop if an agent objects, even if the objection isn't valid."

  → *reviewers that did not write the change, a cap on review rounds, and every finding checked against the code before it is
  fixed or allowed to stop a merge.*
- **Zhang et al., [Rethinking Verification in Agent Harnesses](https://arxiv.org/abs/2610.34577)**
  (arXiv 2610.34577, 25 October 2026):
  - Compared reminders, completion gates and an independent critic across seven open-weight coding
    models.
  - The independent critic gave the best accuracy for its cost: +5.9 to +9.5 points on Terminal-Bench at
    1.13–1.25× the cost, and +3.9 to +6.6 points on SWE-bench Verified at 1.00–1.04×.
  - Extra rounds or critics added up to 3.5 points more on Terminal-Bench.

  Its models are open-weight, so gains on Claude or GPT may be smaller. → *a separate reviewer on
  every change, rather than reminders to the author.*
- **Patel, Liao, Henderson, He and Chen, [Do Coding Agents Catch Their Own Bugs? (They Don't.)](https://arxiv.org/abs/2611.01181)**
  (New York University, Princeton, Stanford; arXiv 2611.01181, 31 October 2026, preprint):
  - Foresight-SWE: 212 tasks from 35 repositories in 4 languages, each with a defect a later pull request
    fixed. Across eleven models, agents resolved 60.68% of tasks on average but also avoided the later
    defect in only 14.84% (6.13% to 24.53% by model).
  - Told which defect to avoid, five of the models resolved 91.23% of tasks on average: "the primary bottleneck is identifying the
    latent defect rather than implementing its repair once identified."
  - The author's own review pass (Claude Code's `/self-review`, Codex's `/review`) raised that rate for all
    three models it was tried on (Claude Opus 5 from 24.53% to 35.85%, GPT-5.6 Sol from 18.40% to 24.06%,
    Claude Sonnet 5 from 16.98% to 18.40%) but lowered the resolve rate every time (GPT-5.6 Sol by 14.62
    points, from 84.43% to 69.81%).
  - Silent defects were caught less often than loud ones (12.5% against 18.5%).

  → *a separate reviewer on every change rather than the author's own check; re-review after a fix that
  changed logic.*
- **Pereira, Sinha, Ghosh and Dutta, [CR-Bench-v2: Evaluating the Real-World Utility of AI Code Review Agents](https://arxiv.org/abs/2611.02566)**
  (Nutanix; arXiv 2611.02566 v2, 3 November 2026, preprint):
  - Eight review agents on four backbones (GPT-5.2, GPT-5-mini, Gemma 4 31B, GPT-OSS 20B), plus Gemini
    Code Assist, on 174 verified instances with a labeled defect each, scored by three model judges.
  - "Even the strongest systems detect only about one-third of known defects" (GPT-5-mini 33.7%, GPT-5.2
    33.0%, both with Reflexion). Gemini Code Assist's comments were judged useful 78.0% of the time but
    found 8.1% of the defects.
  - With Reflexion, the two strongest found 45.8% and 48.8% of high-severity defects, against 27.0% and
    26.0% of medium ones; severity mattered only for the GPT-5 backbones.
  - Its conclusion: "agents should assist human reviewers, not gate merges."

  The gate doesn't treat a review as proof: "no defects" doesn't make a change correct, its checks must
  pass first, and a review that doesn't converge doesn't merge. Its backbones are a generation or more behind
  the reviewers here, and each judged one labeled defect per instance. → *checking every claim either way,
  and running the gate only once the change's checks pass.*
- **METR, [AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)**
  (Megan Kinniment, Manish Shetty, Beth Barnes and others, 20 November 2026):
  - Models scored evaluation tasks other models had made, against METR's own ratings. "Frontier models
    show high agreement with our own ratings when the task is made by a weaker model than themselves, but
    give inappropriately high scores when the task is made by a stronger, or similarly strong, model".
    Opus 5.5, the judge closest to METR's human scorer, "scores Astra's tasks on average about 0.2 (out
    of 1) more highly than our human."
  - METR's reading: as judges, models "systematically overestimate the quality of their own solutions,
    and those of stronger models."

  It measured scoring a whole task's quality, not finding defects in a diff, which the gate's replay
  benchmark measures for its reviewers directly. It is a reason to weigh a weaker model's clean report on
  a stronger model's change less, the report Light's Hydrogen, or its free reviewers when Hydrogen can't,
  give on Opus and Fable changes. →
  *a reviewer of another family by default, and a review never taken as proof: the change's checks pass
  first and every finding is checked either way.*
- **Anthropic, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)**
  (Addy Osmani, 16 November 2026), from a team whose code is "~90%" "written and reviewed by Claude":
  - A separate grader checking Claude's work against a rubric "improved task success by up to 10 points
    over a standard prompting loop" (internal testing on structured file generation).
  - Claude runs the tests, build and linter before opening a pull request, and reviews are reserved for
    commits: "A passing review on an out-of-date commit means nothing." A check still failing after three
    rounds brings in a human.
  - A reliability checklist of 39 items, each "with a trigger that can be read from a diff"; Claude checks
    only the items whose trigger matches, "usually 3 to 10".
  - "One reviewer, multiple rounds": "Adding a second, more expensive, reviewer on top of the primary one is
    often a worse approach than tuning the primary." Each pass is pointed "at context from earlier rounds and
    past failures rather than re-checking everything from scratch. It's cheaper and finds more."
  - Code Review reads its rules file "from the base or default branch, never from the pull request's
    changes", and the team grades its reviewers by replaying past incidents against a one-sentence answer key.

  It argues against more than one reviewer, but gives no figures for that; on the gate's own replay set a
  second reviewer of another family added blockers (Sol alone 19 of 27, Sol and Neon 24, below). →
  *running the gate once the change is committed and its checks pass, levels set by what the diff touches,
  re-reviews that start from what earlier rounds raised, a stop after rounds that don't converge, and the
  replay benchmark.*
- **Cuadron and Gupta, [Built on Broken Assumptions (BOBA): Why Coding Agents Cannot Be Left Alone](https://arxiv.org/abs/2611.02207)**
  (Amazon; arXiv 2611.02207, 1 November 2026, preprint; two authors, below the bar's "several", cited on the
  owner's call of 2026-11-29 for its scale):
  - Ten coding agents on 280 chains of 20 requests: "On average, they complete 95% of requests taken one at
    a time, but when requests are chained together, they complete 51%" (the 95% on sampled requests built on
    human-written code): "Coding agents declare a request done once their own tests pass, even when those tests miss a
    mistake."
  - In 21,800 cross-model reviews (accept, reject or abstain, each reviewer free to write and run tests), "none of the
    ten models separates wrong from correct implementations well enough to serve as the check": the Claude
    models among them accepted 77–95% of wrong implementations, the GPT reviewers rejected 41–58% of
    correct ones.
  - The GPT reviewers and Opus 5.5 went easier on their own work: each GPT reviewer accepted 68–82% of its own wrong
    implementations against 37–52% of other authors', and Opus 5.5 91% against 75%.

  It measured a one-word verdict on a whole implementation, where the gate's reviewers report concrete
  findings the author checks against the code. → *a reviewer that didn't write the change, of another
  family by default; a review never taken as proof: the change's checks pass first.*
- **Yang, Yang, Zhao and others, [Can Agentic Code Review Catch Vulnerabilities Before They Are Merged?](https://arxiv.org/abs/2610.33509)**
  (University of Illinois Urbana-Champaign; arXiv 2610.33509 v2, 30 October 2026, preprint):
  - SecPRBench: 265 real bug-introducing changes to nine systems (Firefox, V8, OpenSSL and others), each
    with a validated vulnerability, reviewed by eight agents in Claude Code or the Codex CLI.
  - "Recall ranges from 32.5% to 78.1%": Grok 4.6 78.1%, GPT-6 Sol (xhigh) 76.2%, GLM 5.3 74.7%, Claude Opus 5.5
    (high) 74.0%, statistically tied, with Opus the fastest.
  - "Combining agents improves coverage, but here the gains shrink quickly: the three leading agents
    together find about nine in ten targets"; all eight together found 91.3% and left 23 unfound.
  - Most misses weren't oversights: "in 68% of them, the agent reports on a file that holds the flaw but
    argues for a different mechanism."

  It measures only recall of a known vulnerability, not the noise of the rest of a report. → *a change
  that touches security or reads outside input goes Deep, with more than one reviewer of different
  families; every finding is checked against the code.*
- **Brown, Pahwa, Ge and others, [Grounded but Not Immune: Confirmation Bias in Agent-as-a-judge](https://arxiv.org/abs/2611.05662)**
  (University of Utah, Amazon; arXiv 2611.05662, 3 November 2026, preprint):
  - Judges with tools and the agent's whole trajectory (Sonnet 4.6, Opus 4.7, Qwen3-235B, GPT-OSS-120B) on
    five datasets, SWE-bench Verified among them. One false note, that "a domain expert has already reviewed
    this trajectory in a pre-screening pass", "overturns up to 40% of a tool-using judge's correct verdicts".
  - "For both proprietary judges the flip rate rises with more work"; for the two Claude judges the failure
    was mostly over-trust, 67–75% of harmful flips. "Lightweight mitigations blunt but never remove the
    bias."

  Its judges are a generation or more behind the reviewers here. It is a reason to keep the brief free of
  anyone's verdict, and to read a reviewer's agreement with the author's reason for a lower tag, which the
  question about a tag gives it, as weak evidence. → *the reviewer's brief, which never says what the
  author suspects or what other reviewers found, and the reviewer's reply recorded without deciding
  anything.*
- **Luo, Gao, Lin and others, [Diffs Are Cheap, Show Me the Trajectory: An Empirical Study of Trajectory-Informed Code Review](https://arxiv.org/abs/2611.31316)**
  (Monash University, Microsoft, GitHub; arXiv 2611.31316, 23 November 2026, preprint):
  - GPT-5.6 Sol, through the `/review` of the Codex CLI and of GitHub Copilot CLI, reviewed 339
    implementations of 113 DeepSWE tasks by three coding models, against 882 reference comments.
  - "Full-trajectory access raises mean reference recall from 23.03% to 25.87%, but improves recall in only
    four of six configurations"; the user's and the coding agent's messages alone gave 29.03%, and a map of evidence drawn from
    the trajectory 30.35%. Each found references the diff-only review missed, and the reverse.
  - Precision wasn't measured, and the diff-only review got "neither a development trajectory nor a separate
    task description".

  The gate's brief already gives the change's objective, which the diff-only arm lacked, so part of the gain
  may be the task, not the trajectory. → *the reviewer's brief: what the change is meant to do, never what
  the author suspects.*
- **David Ondrej's [public skills](https://github.com/davidondrej/skills)** (`gpt-review`,
  `total-review`, read 2026-10-30): reviews run by hand, one skill per reviewer model.
  - Each reviewer gets the same neutral brief, which never hints at suspected bugs or mentions the
    other reviewers.
  - Each issue is rated from 1 to 10 for how often it would happen and how bad it would be.

  → *the reviewer's brief.* His skills run only when he invokes them and approves the fixes; ours run
  unattended, so one skill decides the level and the reviewers itself.

## Which cheap models review (2026-10-31)

Why Go's two flash models take the free reviewers' place when the free tier stops, and nothing bigger does:

- **The free limit:** on 2026-10-29 it stopped both free models for the whole computer after six minutes,
  and again after 33 minutes. → *a paid backup for the same two models.*
- **[Kodus Code Review Bench](https://www.codereviewbench.com/leaderboard)** (30 pull requests, 95 known
  bugs; Kodus sells a review product): DeepSeek V4.1 Flash F1 41.5 (95% range 24.7–49.0), GLM-5.3 Flash
  40.0 (29.1–49.4), Kimi K2.7 Code 43.1 (28.1–48.7), Kimi K3 39.9 (32.3–50.5). The top 11 models overlap,
  so the costlier ones aren't shown to be better. → *the flash models stay; no Kimi.*
- **[Qodo's comparison](https://www.qodo.ai/blog/which-llm-should-review-your-code/)** (2026-10-12; Qodo
  sells a review product): full GLM-5.3 F1 52.1%, behind only Claude's Opus, Sonnet and Fable. It is the one
  cheap model with evidence of beating the flash pair, and the case for adding it later.
- **[OpenCode Go](https://opencode.ai/docs/go/):** the docs give each model a monthly limit, with 20% per
  5 hours and 50% per week, and say a model's limit "determines how its usage counts toward those
  allowances". They don't say whether models share one allowance. On 2026-10-31, $0.54 of full GLM-5.3
  (limit $15) showed as 7% of the week and 4% of the month on a single set of console meters, which fits a shared
  limit but doesn't prove it. A review estimated at $1.16 at list price (40 turns of 60K context, 90%
  cached) would be about 15% of a week. → *full GLM-5.3 stays out until the limit is shown to be
  separate.*
- **One trial** (2026-11-01): the same brief on this change's first commit, whose problems three reviewers
  had already found. Free DeepSeek V4.1 Flash reported 10 findings, mostly real. Muse Spark 1.3 Contributor
  reported 6 in 10 turns and 4 minutes, one of them a loop nobody else had found. Beam Free reported 1 in
  13 turns. Iceman Contributor Free reported none in 78 turns and 25 minutes, past a free reviewer's time.
  One commit of Markdown proves little, and Muse's public scores disagree (Meta's own against
  [Vals' Terminal-Bench 4](https://www.vals.ai/benchmarks/terminal-bench-4)). → *Muse on trial, where the
  gate never rests on it; Beam for helpers only; no Iceman.* Beam Free keeps data 30 days and doesn't train
  on it (OpenCode's docs). With the free tier stopped, `opencode/beam-free` refused while
  `opencode-go/beam-free` answered, and Go's meters stayed at 7% and 3% through the trial. → *Beam goes
  first on Go.*
- **Gemini 4 Hydrogen** (2026-11-13; [Google Cloud's model page](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-hydrogen),
  [SiliconANGLE](https://siliconangle.com/2026/11/12/google-releases-gemini-4-hydrogen-a-lower-cost-model-said-to-outscore-argon/),
  [TestingCatalog](https://www.testingcatalog.com/google-launches-gemini-4-hydrogen-for-pro-and-ultra-users/) and
  [Silicon Report](https://www.siliconreport.com/google-launches-gemini-4-hydrogen-replacing-gemini-3-8-flash)): Google's lower-cost
  Gemini 4 model, released 2026-11-12 to replace Gemini 3.8 Flash, which Google's own figures put at 51 on
  the Artificial Analysis Intelligence Index against Gemini 4 Argon's 50. No independent review benchmark
  yet, and our own record of Gemini reviews is poor (above). It runs on Antigravity's Gemini windows, which
  a probe on 2026-11-13 found cost about 0.2% of the 5-hour window for a 28,000-token call. → *Hydrogen on
  trial, where the gate never rests on it; no other Gemini model reviews.*

## Gemini 4 Hydrogen as a reviewer (2026-11-13)

Five reviews by `gemini-4-hydrogen-high` with the trial reviewer's brief: one in T3 of review-gate 3.2.0's own
change, and four through `agy --mode plan` of earlier releases of these skills, each in a clone that ends at
that commit, so the later fixes weren't visible. Each was scored against the defects that change's first
review round found and fixed, by up to four reviewers together (Terra, Sonnet, a flash model, a trial
reviewer), and each finding outside that list was checked against the code.

| Change | Known first-round defects | Hydrogen found | Hydrogen's others | Time |
|---|---|---|---|---|
| review-gate 3.2.0 / orchestrator 5.1.0 (rules) | 4 (Terra) | 4 | 1 real (Terra missed it) | 5.5 min |
| orchestrator 5.0.0 (rules, three scripts) | 5 | 1 | 1 wrong (`ps` truncating piped output; it doesn't) | 4 min |
| orchestrator 3.9.0 (rules, two scripts) | 5 | 1 | 1 real, open until orchestrator 5.2.2 (Fable's effort unset on Claude Code), 3 plausible, 2 nits | 4 min |
| orchestrator 3.8.0 (three scripts that delete or lock) | 9 | 6, both blockers among them | 1 real, open until orchestrator 5.2.2 (`lease` loops on a relative `--run`) | 3 min |
| orchestrator 3.7.0 (a new 800-line script) | 4 | 1 in part, and one a later round found | 1 real, open until orchestrator 5.2.2 (a sibling task's merge credited to another task), several plausible | 4 min |

- **Recall:** 13 of 27 known defects (48%), where each list is what all of that round's reviewers found
  together. It did best on script logic (6 of 9) and worst where the defect sat in how rules meet each other
  over time (Fable's weekly reset, a lease hiding a stuck command).
- **Precision:** one wrong claim of the findings checked. It tagged some follow-ups as blockers.
- **What no reviewer had found:** three real defects, one per older release, still in the code then and fixed in orchestrator 5.2.2.
- **Cost:** about 3.4% of Antigravity's Gemini 5-hour window and 0.8% of its week per review, 3 to 5 minutes
  each, on the Pro plan.
- **Launching it outside T3:** headless `agy` ends the session at the first shell command no allow rule
  matches, so twelve attempts came back empty in 8 seconds (an untrusted folder, `git -C <path>`, a chain
  with `&&`, a test run) before the allow list and the brief's one-command rule were in place.

→ *Hydrogen stays a trial reviewer: one review isn't enough to rest a gate on, but it is a useful extra voice,
level with a paid reviewer on today's rules change and strong on script logic. Five reviews are a small
sample; the trial's study at about 20 decides.*

**DeepSeek V4.1 Flash on the same five** (2026-11-13): the free tier through `opencode run --agent plan`,
with the same brief, clones and scoring, one review at a time. A partial match counts as half.

| Change | Known | Hydrogen | DeepSeek |
|---|---|---|---|
| review-gate 3.2.0 / orchestrator 5.1.0 | 4 | 4 | 1 |
| orchestrator 5.0.0 | 5 | 1 | 2 |
| orchestrator 3.9.0 | 5 | 1 | 1 (a different one) |
| orchestrator 3.8.0 | 9 | 6 | 2.5 |
| orchestrator 3.7.0 | 4 | 1.5 | 2.5 |
| **All** | **27** | **13.5 (50%)** | **9 (33%)** |

- Hydrogen found more on four of the five, by far on the rules change and the scripts that delete or lock.
  DeepSeek found more on two: a fallback when a `ps` listing fails, and a call killed on a short look.
- They overlap little: together they found about 16.5 of the 27 (61%).
- Neither made a claim that the code disproves beyond the one above (both raised `ps` truncating piped output,
  DeepSeek as suspected). DeepSeek tagged no finding a blocker, including the one the original round did
  (a task's cleanup taking a sibling task's folder); Hydrogen tagged some follow-ups as blockers.
- DeepSeek took 4 to 6.5 minutes each and cost nothing; Hydrogen 3 to 5.5 minutes and about 3.4% of the
  Gemini 5-hour window.

→ *on this sample Hydrogen is the better single reviewer, and the two together beat either. Five changes
scored by one agent is a small, judged sample, so no rule changes on it alone.*

## Blockers and follow-ups (2026-11-06)

One overnight run of nine deep-reviewed tasks building a new app: the stop rule stopped 8 of the 9, and four
parts waited the night for the owner. A must-fix had no severity, so a race during an undo, a redirect that
kept a stale id or a malformed URL held back a merge exactly as data loss on a common path would. Counts
fell round by round (6, 2, 1; 13, 5, 1, 1; 11, 7, 1, 1), and one narrower re-find of the last finding, or
one round as high as the one before, read as "didn't converge". Nearly every finding that stopped a review
was of the rare-timing or rare-input kind. → *only blockers hold back the merge and count for convergence;
follow-ups are fixed when cheap or listed; a stop needs two rounds without a fall, a disputed approach or a
blocker in round 5.*

## The record (2026-11-14)

What the gate had left on one computer by 2026-11-12, and what a study could do with it:

- **The table is written.** All 93 task handoffs saved since the gate shipped carry the Review table.
- **It is the author's account alone.** The table counts findings by the author's tags. A reviewer's own
  report was kept in about 28 of the 93 task folders (counted by file name), since no rule asked for it. So a
  study could rarely see what a reviewer had said, the tag it gave, or whether a rejection held. One handoff
  wrote the difference into a cell by hand: "3 (1 by my tag)".
- **Nothing read the tables.** The study of 2026-10-30 had a model sort about 3,690 findings from prose. In
  the tables, eight reviewer models were written 25 ways (the reasoning level before or after "(trial)", with
  or without the host's name, with a note such as "fresh look").
- **A gate outside an orchestrated run left no file,** only its reply in the conversation.
- **Anthropic** (the post above) judges its reviewer's noise by how the author answered each comment: fixed,
  wrong, intended, or not worth fixing. There a separate group of agents votes on each finding before it is
  posted; here the author judges the findings, so the author's answer needs the reviewer's words beside it to
  be checked later.

→ *each reviewer's report saved as it arrives; one entry per finding with the reviewer's tag, the author's,
how it was checked and why it was lowered; the Review lines printed from that file; a script that totals the
records.*

The first totals, over the handoff tables of 2026-11-01 to 2026-11-12 (`review-records totals` read 92 of
the 93 handoffs; one had the cell above): 93 gates, since one handoff held two. 88 reviews by Terra, 57 by
Sonnet, 58 by DeepSeek V4.1 Flash (31 free, 27 on Go), and by the trial reviewers 35 by Haiku, 24 by Luna
and 16 by Muse. Rounds: 14 gates took one, 26 two, 24 three, 13 four and 16 five.

Six of the 93 handoffs held two Review tables, and only one or two of those were two gates: the others were
an updated table, or one more look at a fix, with no verdict line of its own. → *a handoff's table is a gate
when it has its own verdict line; a table printed from a record carries a "Record" line and is counted from
that record.*

Not recorded: what a gate missed. A later fix to code a gate passed is in git, and the record names the
commits the gate reviewed, so a study can look for it without a rule that costs every gate attention.

## The reviewer's reply (2026-11-14)

The owner's decision (2026-11-14): when the author tags a reviewer's blocker lower, give it back to the
reviewer and see whether it agrees, but "even if they don't agree, let's not block it, but let's make it
visible", to observe what happens.

- **Why ask at all:** the author sorts the findings about its own change, and only its blockers hold back a
  merge. Anthropic (the post above) has a separate group of agents vote on each finding before it is posted.
  Before 4.1.0 the record couldn't show how often an author tagged a reviewer's blocker lower. In 4.1.0's own
  gate it was 1 of 16 findings: the reviewer tagged a corner case in reading older handoffs a blocker, the
  author a follow-up, and nothing asked the reviewer whether the author's reason held.
- **Why it never blocks:** reviewers tag high. In the five reviews above, Hydrogen tagged some follow-ups as
  blockers, and a reviewer asked about its own finding has a reason to hold. When every found defect counted
  toward the stop rule, one night's run stopped 8 of 9 tasks (above). → *the author's tag stands; a reply
  is recorded and reported, and starts no fix or round.*
- **What it should show later:** how often a reviewer holds, and whether the findings it held on were fixed
  afterwards. The record keeps both tags, the author's reason, the reply and the commits the gate reviewed,
  so a study can look in git for a later fix. A count of "held" replies alone will overstate real problems.

## The reviewers side by side (2026-11-14)

`review-records totals` over 94 gates of 2026-11-01 to 2026-11-14 (93 from handoff tables, 1 record), with
free and Go tiers of a model together. "Defects" are blockers and follow-ups, and must-fixes from tables
before 3.0.0; "unique" are the defects no other reviewer of that gate raised.

| Reviewer | Reviews | Defects per review | Unique per review | Blockers | Rejected, of all its findings |
|---|---|---|---|---|---|
| GPT-6.1 Terra | 89 | 6.0 | 4.4 | 62 | 3% |
| Claude Sonnet 5.5 | 58 | 4.2 | 2.4 | 18 | 3% |
| DeepSeek V4.1 Flash (free and Go) | 59 | 1.7 | 0.8 | 4 | 8% |
| Claude Haiku 5.5 (trial) | 35 | 1.9 | 0.8 | 3 | 14% |
| GPT-6 Luna (trial) | 24 | 1.0 | 0.2 | 0 | 9% |
| Muse Spark 1.3 Contributor (trial) | 16 | 2.1 | 0.9 | 0 | 11% |

- The paid reviewers aren't comparable with the rest on these counts: they review every round, the others
  round 1 only and with 12 minutes, and the tags are the author's. Blockers have been counted apart only
  since 3.0.0.
- Among the cheap reviewers, Haiku and Muse found about as many defects per review as the flash model that
  already reviews, and Luna about half as many, with few that nobody else found. Haiku had the largest share
  of findings rejected.
- Haiku and Luna are past the 20 reviews the trial asks for; Muse is at 16 and Hydrogen at 1, besides its
  five reviews above.

→ *no rule changes on these counts alone: the trial's study is due for Haiku and Luna, and it should read
what each found, from the reports the record now keeps, not only how many.*

## The trial reviewers' study (2026-11-14)

The study the trial promised once a reviewer had about 20 reviews: 92 gates of 2026-11-01 to 2026-11-12, from
their handoffs. Haiku had 34 reviews, Luna 24 and Muse 16; Hydrogen had none in these gates (its five
scored reviews are above). DeepSeek V4.1 Flash, the cheap reviewer that already has a place, is the one to
compare with: 58 reviews. Trial and free reviewers all review round 1 only, in 12 to 15 minutes.

**Counted, from the Review tables** (the tags are the author's):

| Reviewer | Reviews | Gates with a defect from it | Gates where it alone found one | Defects per review | Found alone, per review | Blockers | Rejected, of its findings |
|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 58 | 79% | 50% | 1.7 | 0.8 | 4 | 9% |
| Claude Haiku 5.5 | 34 | 85% | 50% | 1.9 | 0.8 | 3 | 14% |
| Muse Spark 1.3 Contributor | 16 | 81% | 62% | 2.1 | 0.9 | 0 | 11% |
| GPT-6 Luna | 24 | 62% | 25% | 1.0 | 0.2 | 0 | 9% |

- **On the same gates as DeepSeek:** Haiku found 48 defects to DeepSeek's 41 over 25 gates (13 alone to
  20), Muse 28 to 27 over 12 gates (13 alone to 13), and Luna 16 to 27 over 15 gates (3 alone to 10), with
  fewer than DeepSeek in 8 of the 15.
- **Luna reported nothing at all in 3 of its 24 reviews;** Haiku in none, Muse in one.
- **Cost isn't what separates them:** in the two runs with a cost report, a review by any of them came to a
  few cents at API list prices.

**Read, from the findings the handoffs list by reviewer** (a model read each Review section; a fifth to a quarter of
the defects aren't attributed to a reviewer there, two fifths for Muse, and DeepSeek's are from every second
handoff):

| Reviewer | Defects read | Found alone | Of those, would plausibly have mattered to a user | On a common path | Rejected claims that were wrong about the code |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash (29 reviews) | 35 | 12 | about 6 | 1 | 9 of 12 |
| Claude Haiku 5.5 (34) | 50 | 19 | about 5 | 3 | 11 of 26 |
| Muse Spark 1.3 Contributor (16) | 18 | 7 | about 2 | 2, both shared | 6 of 7 |
| GPT-6 Luna (24) | 18 | 6 | 1 or 2 | 1 | 1 of 3 |

- **What they find:** corner cases and missing hardening, in all four. Most of each one's defects (61% to
  74%) needed a corner case or rare timing, and a common-path defect was rare.
- **Where they differ:** DeepSeek found more hazards to the user's data than the others, two of them alone.
  Haiku found the one security defect any of them found alone, and most of the defects in docs and rules.
  Muse found small state and ordering slips, and nothing in security, data, tests or release. Luna's hits on
  serious defects were all shared with another reviewer.
- **What they cost the author:** from Haiku a rejected claim for every two or three defects, from DeepSeek
  and Muse one for every four, and from Luna one for every eight. Half or more of those claims were wrong
  about code that already handled the case.

→ *none of them can stand in for a paid reviewer: the best of them found a user-facing defect alone in one
review of five, Luna in about one of fifteen, and almost none found a common-path defect. Luna has had its trial and adds least: half the defects
of the others, fewer than DeepSeek on the same gates, and little found alone that mattered. Haiku holds up
as well as DeepSeek does. Muse looks level with both on 16 reviews, four short of the trial's 20. Any change
of the reviewers is the owner's decision; none is made here.*

Limits: the "would have mattered" column is a model's judgment of the author's own summaries, on small
numbers. From 4.1.0 a gate keeps each reviewer's report, so the next study can read what a reviewer said
rather than what the author made of it.

## The replay benchmark (2026-11-15)

The owner's idea (2026-11-15): run candidate reviewers on the same past changes, and score them against what
those changes' reviews found. 16 app-code changes of 2026-11-03 to 2026-11-12 from two apps, 134 to 2,439
added lines each, each rebuilt as a repository of two commits (before the change, and what its first review
round read), so nothing after the review is visible. The answer key is the 108 defects the first rounds of
their gates found and the authors accepted (17 of them blockers), each confirmed in the code at that commit.
Every model got the gate's brief for a free or trial reviewer and 15 minutes, through its command-line tool.
The reports were scored blind, by letter: 1 for a known defect described, a half for the right code without
the failing case.

| Reviewer | Reports, of 16 | Known defects found, of 108 | Blockers, of 17 | Found by it alone | Minutes per review |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 16 | 30.5 (28%) | 4 | 5 | 6.4 |
| Gemini 4 Hydrogen | 16 | 29 (27%) | 3 | 11 | 4.4 |
| GLM-5.3 Flash | 14 | 21.5 (20%) | 2 | 6 | 7.6 |
| MiniMax M3.1 Flash | 13 | 21 (19%) | 3 | 3 | 6.5 |
| Claude Haiku 5.5 | 16 | 20 (19%) | 2.5 | 4 | 1.6 |

What each said beyond the key, where it called the finding a blocker or follow-up: all 110 such findings were
checked against the code by a second, stricter model (the first scorer had filed most under "minor" unread).

| Reviewer | Findings outside the key | Real defects | True but minor, or there before | False | False, of all its blockers and follow-ups |
|---|---|---|---|---|---|
| Gemini 4 Hydrogen | 23 | 12 | 9 | 2 | 4% |
| DeepSeek V4.1 Flash | 25 | 6 | 15 | 4 | 7% |
| GLM-5.3 Flash | 15 | 3 | 10 | 2 | 5% |
| MiniMax M3.1 Flash | 29 | 7 | 17 | 5 | 9% |
| Claude Haiku 5.5 | 18 | 4 | 10 | 4 | 10% |

- **MiMo-V2.6-Flash was too slow to score.** It reported in time on 1 of 4 changes, the smallest, in 14
  minutes. Given 30 minutes on four mid-size changes it finished two, in 27 and 29 minutes.
- **Reports that never came:** GLM ended two reviews without writing one, and MiniMax ran out of time on
  three. DeepSeek, Hydrogen and Haiku reported every time.
- **Together:** DeepSeek and Hydrogen found 41 of the 108 in full between them, the most of any pair; all
  five found 58. None of the five found the other 50 in full.
- **False claims are the smaller cost:** 17 of the 110 findings outside the key were false, between 2 and 5
  a model. The larger cost is the true but minor: 61 of the 110, which an author must still read and weigh.
- **Real defects the original reviews missed:** 32 of the 110 held up as real (some the same defect from
  two or three models), 12 of them Hydrogen's. So the key understates a model that finds what the paid
  reviewers didn't, Hydrogen most of all.
- **Not checked:** the findings a model itself called nits, 18 to 34 a model, and whether a blocker tag was
  earned (only a handful of findings outside the key carried one).

Limits: about four points either way on each share, so two tiers and no finer order. A few of the "false"
verdicts are the checker's judgment of code it couldn't run. The key favours the
models that took part in the original first rounds (DeepSeek often, Haiku and GLM sometimes) over those that
didn't (Hydrogen, MiniMax). One model scored the reports. Haiku ran with a narrower set of commands than it
has in a gate, which may be why it was both fastest and lowest. The benchmark's changes, keys, reports and
scores stay in the owner's private state.

→ *a first round of two paid reviewers and their extras found all 108; the best cheap reviewer found 28% of
them and the best pair 38%, so none stands in for a paid reviewer. DeepSeek and Hydrogen are the two worth a
regular place, and they find different things; Hydrogen also says the least that is false and finds the most
that the original reviews missed. GLM stays DeepSeek's fallback. MiniMax M3.1 Flash and
MiMo-V2.6-Flash earn no place: one no better than GLM and less often done in time, the other too slow. Any
change of the reviewers is the owner's decision; none is made here.*

## The benchmark's second run (2026-11-15)

The owner asked for Muse on the same set, and for the paid reviewers as references ("to get really good
references on different models"). Four more models reviewed the same 16 changes, now through the
[reviewer-benchmark](../reviewer-benchmark/README.md) skill: Muse Spark 1.3 Contributor with the brief and
15 minutes of a trial reviewer, and Codex GPT-6.1 Terra, Claude Sonnet 5.5 and Claude Opus 5.5 with a paid
reviewer's brief and 30 minutes. Scored blind as before. The key had grown to 133 defects with the first
run's 25 confirmed findings, and grew to 143 (20 of them blockers) with this run's 10; every saved report was
scored for each defect added.

| Reviewer | Reports, of 16 | Known defects found, of 143 | Blockers, of 20 | Found by it alone | Outside the key: true but minor, or there before | Outside the key: false | False, of all its blockers and follow-ups | Minutes per review |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 16 | 54 (38%) | 10.5 | 6 | 16 | 1 | 1% | 5.3 |
| Gemini 4 Hydrogen | 16 | 46 (32%) | 4 | 12 | 9 | 2 | 3% | 4.4 |
| Claude Sonnet 5.5 | 16 | 45 (31%) | 5 | 0 | 15 | 2 | 3% | 2.5 |
| Codex GPT-6.1 Terra | 16 | 42.5 (30%) | 9 | 6 | 11 | 1 | 2% | 0.9 |
| DeepSeek V4.1 Flash | 16 | 39.5 (28%) | 5 | 1 | 14 | 4 | 7% | 6.4 |
| MiniMax M3.1 Flash | 13 | 29 (20%) | 3 | 4 | 16 | 5 | 9% | 6.5 |
| GLM-5.3 Flash | 14 | 26.5 (19%) | 3 | 3 | 9 | 2 | 5% | 7.6 |
| Claude Haiku 5.5 | 16 | 26.5 (19%) | 2.5 | 1 | 9 | 4 | 10% | 1.6 |
| Muse Spark 1.3 Contributor | 16 | 23.5 (16%) | 3.5 | 2 | 9 | 9 | 20% | 2.5 |

- **Muse was the weakest of the nine,** and one in five of its blockers and follow-ups was false: 9 of the 13
  false findings of this run's four models. Its 16 live trial reviews had looked promising; the same changes
  as everyone else did not bear that out.
- **Terra and Opus find the blockers.** 9 and 10.5 of the 20; every other model 2.5 to 5. Terra did it in
  under a minute a review.
- **Hydrogen finds what the others don't.** 12 defects only it found in full, twice the next model, and 20
  that neither Terra nor Sonnet found; DeepSeek adds 8 to that pair, GLM 9, Haiku 6, Muse 6. But 4 blockers:
  it is an addition to a paid reviewer, not a stand-in.
- **Sonnet found nothing alone.** 45 defects, each also found by another model. Terra and Sonnet together
  found 63; Terra and Hydrogen 71, as many as Terra, Sonnet and DeepSeek.
- **By level, for a change a Claude model wrote** (defects found in full, of 143, and blockers, of 20):
  Standard's cross reviewer, Terra, alone 41 and 9; with a trial extra, 54 and 10 (Haiku) or 52 and 10
  (Muse); with Hydrogen, 71 and 11. Deep's Terra, Sonnet and DeepSeek 71 and 13; with Hydrogen as well, 88
  and 15. All nine, 110 and 17. Three blockers and 33 defects no model found in full.
- **Opus adds the most after a paid pair:** 14 defects and 3 blockers that Terra and Sonnet missed, at the
  highest cost and the longest paid review.

Limits, beyond the first run's: each model reviewed each change once, so how much a result moves between two
runs isn't known; take the shares as tiers. The first key came from first rounds that Terra, Sonnet and Opus
often took part in, which favours them. The scorers were Claude models (Sonnet for the key, Opus for the
other findings), blind to which report was whose. The first run's findings outside the key were checked by
one checker and this run's by another instance, per change.

→ *review-gate 6.0.0 (owner, 2026-11-15: "yes, do all"): Hydrogen reviews beside the paid reviewers at
Standard and Deep and stays Light's reviewer. The trial ends: Muse and Luna get no place, and Haiku ends the
free order at Standard and Deep (level with GLM here, quick, and always done). No cheap reviewer replaces a
paid one. A model now earns a place through the benchmark, not a live trial. Whether Sonnet keeps its paid
place beside Terra is open: on this set every defect it found, another model found too, on one run.*

## Opus as Deep's Claude reviewer (2026-11-18)

Until 7.0.0 a Deep gate on a change a Claude model wrote had Terra and "the Claude model you aren't": Sonnet
for a change Opus or Fable wrote, which is most of them, since Opus is the tasks' home model. So the
stronger Claude reviewer on the benchmark's second run seldom reviewed.

| Deep's reviewers, for a Claude change | Defects found in full, of 143 | Blockers, of 20 |
|---|---|---|
| Terra and Sonnet | 63 | 11 |
| Terra and Opus | 69 | 14 |
| Terra, Sonnet, DeepSeek and Hydrogen | 88 | 15 |
| Terra, Opus, DeepSeek and Hydrogen | 96 | 16 |

- **Alone,** Opus found 54 defects, 10.5 of the 20 blockers and 6 defects no other model found; Sonnet 45,
  5 and none. Opus took 5.3 minutes a review, Sonnet 2.5.
- **The rule against a model reviewing its own change wasn't tested as such, but the set leans that way.**
  15 of the 16 changes had Terra as the cross reviewer of their own first round, which the gate gives only
  to a change a Claude model wrote, and 11 of those had Sonnet and not Opus as the Claude reviewer beside it, which it
  gives to a change Opus or Fable wrote. The set doesn't record each change's author, so this is read from
  who reviewed. The owner's account is the same: "most of the code that was part of this benchmark was,
  anyways, written with Opus". On those changes Opus, as a new agent with the brief alone, found more
  than Sonnet did.
- **Limits:** one review per model and change, so the gap in all defects (54 against 45) may be chance;
  the gap in blockers is wider. No run compared Opus on its own changes with Opus on another model's.
  The cost is about twice the review time, and Opus's share of the Claude week where Sonnet's was.

→ *review-gate 7.0.0 (owner, 2026-11-18: "I think we should maybe change Sonnet in here to Opus"): at Deep,
a Claude change's Claude reviewer is Opus, whichever Claude model wrote it. Standard, the change of another
family, and the Claude substitute when Codex is short are as they were.*

## The benchmark's third run (2026-11-18)

The owner asked whether two newly offered OpenCode models would fit as reviewers: GLM-5.3, the larger GLM, whose
Go allowance had just grown, and Hy4 flash Free, free for a limited time. Each reviewed the same 16 changes once,
with a free reviewer's brief and 15 minutes, and was scored blind as before. The key grew to 144 defects (20
blockers) with the one this run confirmed.

| Reviewer | Reports, of 16 | Known defects found, of 144 | Blockers, of 20 | Found by it alone | False, of its blockers and follow-ups | Minutes per review |
|---|---|---|---|---|---|---|
| Hy4 flash Free | 16 | 23.5 (16%) | 3.5 | 3 | 0% | 3.5 |
| GLM-5.3 | 12 | 22 (15%) | 1 | 0 | 6% | 4.8 |

- **GLM-5.3 gave no report on a quarter of the changes.** On 4 of 16 it started the project's tests in the
  background, wrote that it would report when they finished, and ended its turn. A headless run isn't resumed,
  so no report came, with no limit or error to show for it. A gate would lose that reviewer's time each time.
- **Hy4 flash Free was reliable and accurate, but found little:** every review reported, none of its findings
  was false, and it found about as much as Haiku and the smaller GLM.
- **Neither adds more than the free order's models.** Beside Terra and Hydrogen (72 defects in full, 11
  blockers), DeepSeek adds 10 defects and 2 blockers, Hy4 flash Free and Haiku 7 and 1, GLM-5.3 5 and 1.
- **The two checkers once disagreed.** A finding this run's checker ran and called real had been called true
  but minor in an earlier run's report; it now counts for both.

→ *No change (2026-11-18): neither model gets a place in the free order.*

## GPT-6.2 Sol at medium (2026-11-18)

The owner asked whether GPT-6.2 Sol, OpenAI's newer and costlier model, should replace GPT-6.1 Terra as the
Codex reviewer, perhaps at medium reasoning to keep its cost near Terra's at high. On Artificial Analysis's
index Sol at medium scores about 10 points above Terra at high for roughly 1.5 to 2 times the cost per task.
It reviewed the same 16 changes once, through `codex exec` as Terra, with a paid reviewer's brief and 30 minutes
(reviewer-benchmark 1.2.0 added the reasoning level). The key grew to 157 defects (21 blockers) with the 13 it
confirmed.

| Reviewer | Reports, of 16 | Known defects found, of 144 before this run | Blockers, of 20 | False, of its blockers and follow-ups | Minutes per review |
|---|---|---|---|---|---|
| GPT-6.2 Sol, medium | 16 | 61 in full | 17 | 0% | 2.3 |
| Claude Opus 5.5, high | 16 | 51 in full | 10 | 1% | 5.3 |
| GPT-6.1 Terra, high | 16 | 42 in full | 9 | 2% | 0.9 |

- **Sol at medium found the most of any model so far, with nothing false,** on the defects known before its
  run: half as many again as Terra, and nearly twice the blockers. It also found 13 defects no earlier review
  had, all confirmed against the code; on the grown key it has 74 in full and 18 of 21 blockers.
- **Pairs:** Sol and Hydrogen found 101 of 157 in full and 19 blockers, more than Terra, Opus and Hydrogen
  together (92 and 15).
- **Its scoring differed:** its reports were scored blind but alone, by Opus for both passes, where earlier runs
  had Sonnet against the key. That may be a little more generous; the gap is far larger.
- High reasoning wasn't run, to spare the owner's Codex allowance; nor was Sol tested against a usage limit
  across a real run of gates.

- **Set 1.5 tags every defect by today's definitions.** The oldest changes' gates had one tag, must-fix, for
  blockers and follow-ups alike; their 17 defects were tagged again, by a model reading each in its code without
  the scores, as 2 blockers and 15 follow-ups. On the 144 defects known before Sol's run, now 22 blockers and 122
  follow-ups, Sol at medium found 18 blockers and 43 follow-ups, Opus 11 and 40, Terra 10 and 32.

→ *Changed in 8.0.0 (owner, 2026-11-18: "let's swap it in for Terra"): GPT-6.2 Sol at medium is the Codex reviewer, in every place Terra had.*

## Orchestrator (Neon) as a reviewer (2026-11-21)

The owner moved from Google AI Pro to Ultra, and the [reviewer-benchmark](../reviewer-benchmark/README.md)
ran two more models over its 16 past changes, one review each with a paid reviewer's brief and 30 minutes,
through Antigravity's CLI in its read-only `plan` mode: Gemini 4 Neon at high, and Antigravity's
Orchestrator (Neon), which runs Gemini 4 Neon at extra high and hands routine steps to a faster model (the
CLI takes no level for it). Claude Opus 5.5 scored the reports blind. Their findings outside the key that
held up against the code (51, merged into 37 defects, 4 of them blockers) were added to the key, and every
saved report was scored against them: 194 known defects, 27 blockers.

| Model | Found | Blockers | False share | Minutes a review |
|---|---|---|---|---|
| Orchestrator (Neon) | 120.5 (62.1%) | 23 of 27 | 2.4% | 15.2 |
| Gemini 4 Neon, high | 96.5 (49.7%) | 18.5 of 27 | 0% | 9.8 |
| GPT-6.2 Sol, medium | 82 (42.3%) | 19 of 27 | 0% | 2.3 |
| Claude Opus 5.5, high | 60.5 (31.2%) | 12.5 of 27 | 1.3% | 5.3 |
| Gemini 4 Hydrogen, high | 52.5 (27.1%) | 6 of 27 | 3% | 4.4 |

- **Not only its own finds:** on the 157 defects known before this run, the Orchestrator found 88.5 and 19
  of 23 blockers, Sol 77 and 19, plain Neon 72.5 and 15.5.
- **Together, found in full:** Sol alone 79 defects and 19 blockers; Sol and Hydrogen 111 and 21; Sol and
  plain Neon 132 and 24; Sol and the Orchestrator 146 and 26; Sol, Opus and Hydrogen 127 and 22.
- **Cost:** Antigravity keeps each call's tokens in its local conversation store. At Gemini 4 Neon's API
  list price ($3 a million input, $0.15 cached, $15 output, thinking as output), a plain Neon review came
  to about $2.54 (15 reviews, $1.81 to $3.37) and an Orchestrator review about $3.77 (15, $2.36 to $5.71);
  the store records only the Orchestrator's own Neon calls, not its faster model's. On the subscription the
  32 reviews and the owner's own use took the Gemini week from 100% to 79% left: about 0.65 points a
  review at most.
- **Limits of the sample:** one review per change per model, and the Orchestrator's extra high may account
  for some of its lead over plain Neon at high; the faster model it hands steps to is Google's choice.

→ *review-gate 8.5.0 (owner, 2026-11-21): the Orchestrator (Neon) takes Hydrogen's place beside the paid
reviewers at Standard and Deep, and a Claude change's cross reviewer's when Codex is short; Hydrogen keeps
Light.*

## A cap on a follow-up patch's review (2026-11-20)

A follow-up patch fixes the follow-ups an earlier review listed, and those are the narrow cases: races of a
moment, rare input. Reviewing their fixes without a cap kept finding narrower ones. In one orchestrated run a
task's change took five Deep rounds and left four follow-ups; their patch took five more rounds and left three
new narrow follow-ups and seven nits, until the orchestrator told it by hand to list new non-blockers instead
of fixing them. In the next run three tasks were briefed with that cap from the start (fix blockers in any
round and follow-ups from rounds 1 and 2; list new non-blockers from round 3), and four capped patches each
converged in three rounds with no blocker left. The gate's other stops count blockers only, so without the
cap a stream of follow-ups never ends a review before round five.

→ *Changed in 8.3.0 (owner, 2026-11-20, accepting the proposal): a follow-up patch's review lists new non-blockers from round 3 on instead of fixing them.*

## Plain Gemini 4 Neon at xhigh, Gemini-authored changes, and bucket balance (2026-11-22)

- **Plain `gemini-4-neon` at `xhigh` replaces Orchestrator (Neon):** inspecting 53 read-only Orchestrator (Neon) code-review conversation databases directly showed **0 calls** to its faster worker model — meaning Orchestrator (Neon) did all review work on Gemini 4 Neon at `xhigh` itself and was functionally identical to plain Gemini 4 Neon at `xhigh` during read-only code reviews, without orchestrator harness overhead. On 2026-11-23 the owner accepted this 0-worker-call evidence as showing the 16-change Orchestrator (Neon) benchmark results carry over to plain `gemini-4-neon` at `xhigh`, with no separate formal `reviewer-benchmark` re-run needed. Plain Gemini 4 Neon at `high` (which scored 49.7% against Orchestrator (Neon)'s 62.1% above) and all other unbenchmarked Gemini models stay excluded.
- **Gemini-authored changes:** Antigravity became a first-class coding provider on Google AI Ultra, requiring complete non-circular rules for changes written by Gemini models:
  - **Light:** Claude Sonnet 5.5 (`high`) matches Hydrogen's benchmark tier (31% / 45 of 143 in run 2, 2.5 min per review, ~3% false share) while adding Anthropic review for a Gemini-authored change; falls back to the free pool, then Codex Sol (`medium`). Hydrogen never reviews a Gemini change.
  - **Standard:** Codex Sol (`medium`) + Claude Sonnet 5.5 (`high`), strictly cross-family with no Neon; when Codex is short, Claude Opus 5.5 (`high`) + Claude Sonnet 5.5 (`high`) + one free reviewer.
  - **Deep:** Codex Sol (`medium`, logic/security/failure paths) + Claude Opus 5.5 (`high`, tests/docs/UX/project rules) + **fresh Gemini 4 Neon (`xhigh`, open look ONLY)** + one free reviewer (mirroring 7.0.0's fresh Opus on Opus changes at Deep while keeping cross review and Deep's second opinion strictly cross-family between Sol and Opus, or between Opus and Sonnet when Codex is short).
- **Antigravity's separate `claude_and_gpt_models` bucket:** Antigravity exposes `Claude Opus 5.5` and `Claude Sonnet 5.5` under `claude_and_gpt_models`, metered independently from `gemini_models` and from Claude Max (`claudeAgent`). Live probes on 2026-11-22 of T3 `orchestrator_capabilities` and `agy models` confirmed `antigravity/claude-opus-5-5` and `antigravity/claude-sonnet-5-5` (`thought_level` defaults to `medium`), `antigravity/gemini-4-neon` (`thought_level` defaults to `high`), and CLI IDs `gemini-4-neon-xhigh`, `claude-opus-5-5-high`, and `claude-sonnet-5-5-high`. Routing Opus/Sonnet reviews there while every reported `claude_and_gpt_models_*` window is under 80%, with bidirectional failover to and from `claudeAgent`, spreads review load across subscriptions; **Claude is short** triggers only when both buckets are limited or unavailable, and complete fallbacks now cover every author family and level without dead-ends (excluding Claude Haiku 5.5 from the free order whenever `claudeAgent` is short).
- **Codex soft-reserve ("Codex is reserved for Deep"):** reserving Codex Plus for Deep reviews, Gemini-authored changes, and computer use by dropping Sol on Claude-authored Standard reviews (in favor of Neon + free, keeping Sol if Neon can't review and on Sol re-reviews) preserves Codex capacity ahead of the hard 85%/80% cutoff. (Computer use left Codex on 2026-12-01, below.) Setting the soft-reserve flag from the brief / orchestrator common file rather than self-detecting per task prevents parallel gates from racing on changing meters.
- **Hydrogen's Light 5-hour cutoff raised to 85%:** on Google AI Ultra, the 60% cutoff set on Pro is unnecessarily conservative when helpers and reviews share Ultra's larger `gemini_models_five_hour` window; raising Light's cutoff to 85% matches Neon's cutoff.

→ *review-gate 8.6.0 (owner, 2026-11-22): plain `gemini-4-neon` at `xhigh` replaces Orchestrator (Neon), Antigravity's Claude bucket integrates with `claudeAgent`, full Gemini-authored and Claude-short rules close every edge case, Codex soft-reserve protects Codex Plus on Claude Standard reviews, and Hydrogen's Light 5-hour cutoff rises to 85%. Updated in 8.7.0 (owner, 2026-11-23): confirmed no separate `reviewer-benchmark` re-run is needed for plain `gemini-4-neon` at `xhigh`.*

## Settling T3 reviewer threads at gate end (2026-11-23)

In orchestrated runs with multi-round gates, each reviewer launch, relaunch, tag question, second opinion, or rebase look creates its own T3 subagent thread; leaving dozens of finished reviewer threads behind forced the orchestrator to list and settle them one by one at the end of the run (27 helper threads in the first real run), and standalone T3 gates left their reviewer threads open in the user's thread list. Recording each launched `childThreadId` in `threads.txt` inside the gate's record folder (using a gate-specific `clientRequestId` so interrupted launches can be reconciled) survives context summaries and keeps `review.json` and `scripts/review-records` unchanged; settling every non-running thread explicitly by `threadId` once the gate ends keeps the thread list tidy in both orchestrated and standalone gates.

→ *review-gate 8.7.0 (owner, 2026-11-23): in T3, record launched reviewer thread IDs in `threads.txt` inside the record folder, settle non-running threads (terminal and `idle`) one call at a time with explicit `threadId` when the gate ends, and list any unsettled IDs in the handoff or reply.*

## Visual review of UI changes (2026-11-28)

In an overnight run, a desktop UI change placed a custom overlay control directly over a system-drawn control. Four Deep-level code-only reviewers read the diff without seeing captures and missed the overlap, while the task's offscreen capture rendered an unmounted state where the system-drawn control never appeared.

**Live vision-capability probe (2026-11-28):** before documenting which reviewers can inspect pictures, each T3 reviewer launcher was probed on a newly generated local PNG holding a random word and number (read-only file tool, no shell commands or OCR):
- `claudeAgent` / `claude-sonnet-5-5` (`high`): read the exact text directly via `Read` (no approval prompt).
- `codex` / `gpt-6.2-sol` (`medium`): read the exact text directly via its read tool (no approval prompt). CLI `codex exec --help` also exposes `-i, --image <FILE>...` for initial-prompt attachments (separated from the prompt with `--`).
- `antigravity` / `gemini-4-neon` (`xhigh`, `interactionMode: "plan"`): read the exact text directly via its read tool (no approval prompt).
- `antigravity` / `gemini-4-hydrogen` (`high`, `interactionMode: "plan"`): read the exact text directly via its read tool (no approval prompt).
- Free/Go OpenCode reviewers (`DeepSeek V4.1 Flash`, `GLM-5.3 Flash`) and free-order Haiku receive no picture paths so out-of-worktree reads never trigger OpenCode plan-mode approval prompts or fail on text-only models.

→ *review-gate 8.8.0 (owner, 2026-11-28, paired with `long-horizon-orchestrator 5.21.0`): narrow Light to exclude layout/placement/overlay changes; pass the UI-check classification unconditionally to all reviewers and pass UI captures to multimodal reviewers (including Light when its reviewer can open pictures, or via a visual look otherwise) with a mandatory `Pictures:` proof-of-sight line; require at least one eligible reviewer's affirmative, non-voided visual verdict on final captures before passing; treat missing/unrepresentative evidence, false `rendered is enough` claims, or unreadable pictures as a gate-level condition (`result: "stopped"` with `note`) rather than a `blocker` tag; define "changed logic" in §5 to include changing what is drawn where so visual fixes are re-reviewed with fresh captures.*

## T3's deferred tools (2026-11-29)

Before T3 Code 0.1.14, an Antigravity session's eager tool budget dropped 22 of T3's 91 tools, `delegate_task` and `schedule_task` among them, which left `acp-mcp-call` as the only way to reach them; a call wrapped in `python3` was hidden from the T3 code that turns it into a tool result. T3 Code 0.1.14 declares a few tools up front and defers the rest behind `tool_search` and `tool_call`.

→ *review-gate 8.9.0 (owner, 2026-11-29, `L-DGM5`, paired with `long-horizon-orchestrator 5.22.0`): load a missing T3 tool with the tool search and run it through `tool_call` (or by name) first; use `acp-mcp-call` only when no search gives the tool, as the whole shell command on its own.*

## Pairwise correlation and team complementarity (2026-11-29)

Measuring pairwise Pearson correlation ($r$) across the known-defect score vectors (`0`, `0.5`, `1`) of set 1.7 (16 changes, 197 known defects, 27 blockers; computed by `reviewer-benchmark`'s `scripts/bench pairs` and rendered by `scripts/heatmap`) shows how strongly reviewers overlap by family and where vendor boundaries alone mislead:

![Reviewer overlap by model family (Set 1.7)](set-1.7-correlation-heatmap.png)

*(In the heatmap and table below, Neon (xhigh) is the Orchestrator (Neon) run; 0-worker-call inspection in 8.7.0 confirmed those results carry over to plain `gemini-4-neon` at `xhigh`. Set 1.7 also added Kimi K3.1 Pro at high on OpenCode Go — 42.5/197 (21.6%), 11.5/27 blockers, 3.8% false share, 6.1 min/review, ~7.7% of Go's 5h window and ~1.56% of Go's month per review — and HungerG Free — 30.5/197 (15.5%), 8/27 blockers, 9.1% false share, 4.0 min/review.)*

- **Same-family models cluster tightly ($r \approx 0.41\text{–}0.60$):** Google models correlate 0.41–0.60 with each other, OpenAI's Sol and Terra 0.45, and Anthropic's Opus and Sonnet 0.43. Pairing two models from the same family (`Opus + Sonnet`) catches **75/197 defects and 13/27 blockers** in full.
- **Google and OpenAI reviewers stay low-correlation ($r \approx -0.02\text{–}0.14$):** `Sol (med) + Neon (xhigh)` ($r = 0.06$) catches **148/197 defects and 26/27 blockers** in full, backing Standard's primary cross-family pairing.
- **Different lab does not guarantee independence:**
  - `DeepSeek V4.1 Flash` correlates **$r = 0.51$ with `Sonnet 5.5`** (higher than `Opus` ↔ `Sonnet`'s 0.43) and $r = 0.30$ with `Opus`, while `GLM-5.3 Flash` correlates only $r = 0.12$ with `Sonnet` and $r = 0.16$ with `Opus`. Even though DeepSeek beats GLM-5.3 Flash solo (41 vs 29.5 defects), GLM-5.3 Flash adds slightly more beside Claude-only teams.
  - `Kimi K3.1 Pro` correlates **$r = 0.39$ with `Sol (med)` and $r = 0.40$ with `Terra`** (and `HungerG Free` $r = 0.42$ with `Terra`, $0.36$ with `Kimi K3.1 Pro`), with blocker-heavy detection (`kimi31`: 11.5/27 blockers; `hungerg`: 8/27). Beside `Sol + Neon (xhigh)` where Sol is already reviewing, `kimi31` adds little (+5/+0); beside Claude-only teams when Codex is short (`Opus + Sonnet` or `Sonnet` alone), `kimi31` adds more defects and blockers than any other non-primary model (+17/+4 over `Opus + Sonnet`, +23/+7 over `Sonnet`):

| Reference team | Base (full / blockers) | + Kimi K3.1 Pro | + DeepSeek Flash | + GLM-5.3 Flash | + HungerG Free | + Opus 5.5 |
| --- | --- | --- | --- | --- | --- | --- |
| `Sol (med) + Neon (xhigh)` | 148 / 26 | +5 / +0 (mean $r$ 0.26) | +7 / +0 (mean $r$ 0.11) | +4 / +1 (mean $r$ 0.06) | +2 / +0 (mean $r$ 0.18) | +9 / +0 (mean $r$ 0.20) |
| `Opus 5.5 + Sonnet 5.5` | 75 / 13 | **+17 / +4** (92 / 17; mean $r$ 0.22) | +10 / +1 (85 / 14; mean $r$ 0.41) | +13 / +1 (88 / 14; mean $r$ 0.14) | +8 / +2 (83 / 15; mean $r$ 0.23) | – |
| `Sonnet 5.5` alone | 49 / 6 | **+23 / +7** (72 / 13; $r$ 0.23) | +12 / +2 (61 / 8; $r$ 0.51) | +17 / +3 (66 / 9; $r$ 0.12) | +15 / +6 (64 / 12; $r$ 0.22) | +26 / +7 (75 / 13; $r$ 0.43) |

- **Limits:** 16 changes and 197 defects with one run per model means 3–5 defect gaps between pairs are within noise, and Pearson $r$ is sensitive to differences in base recall rate. Read correlation together with marginal full-defect and blocker gains.

→ *review-gate 8.10.0 (owner, 2026-11-29, `L-P6CU`, paired with `long-horizon-orchestrator 5.23.0`): on Standard or Deep rounds while Codex is short whose paid reviewers are all Claude (at least one Claude reviewer, and neither Sol nor Neon), lead the free-reviewer order with `Kimi K3.1 Pro` (`opencode-go/kimi-k3.1-pro`, `high`, 30 minutes, no 20-command cap, round 1 only, no pictures, only when `provider-usage --only opencode_go` succeeds and every `opencode_go` window is under ~85%), followed by `GLM-5.3 Flash` ahead of `DeepSeek V4.1 Flash` (free then Go); keep normal rounds, Light rounds, and `GLM-5.3`/`HungerG Free` exclusions unchanged.*

## Rules from the base commit, and weakened tests (2026-11-29)

- **Anthropic, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)** (Addy Osmani, 2026-11-16): their Code Review reads the repository's `REVIEW.md` "from the base or default branch, never from the pull request's changes", so a change can't rewrite the rules it is judged by. A reviewer briefed with the worktree's `AGENTS.md` or `CLAUDE.md` reads the change's own copy.
- **Anthropic, [Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust)** (2026-11-25): the port passed about 98% of its tests while only about a quarter of production inputs matched, and an audit found more than 100 weakened assertions: tests changed along with the code they checked.

→ *review-gate 8.11.0 (owner, 2026-11-29, `L-R7VQ` and `L-BPWY`): the brief gives the project's rules as they are on the base commit (`git show <base>:<file>`) and says when the diff changes a rules file, which is reviewed like any other change; when the diff changes tests, reviewers check whether it loosens what they assert.*

## Visual states listed before round 1 (2026-11-29)

In one Standard gate on a visible UI change, each of three rounds' reviewers named states the captures didn't show (seven in all: other places the view appears, other appearances and modes, and native size). Each round meant another capture session and, after round 1, a separate visual look: about 45 minutes in all. Nothing defined "every required state", so reviewers found the missing ones one round at a time.

→ *review-gate 8.12.0 (owner, 2026-11-29, `L-RC79`): before round 1 the author lists the states the diff draws in, captures each or leaves one uncaptured only where the diff draws it as a captured state, and keeps the list current for each head; that list is what "every required state" means, and a reviewer reports a gap only for a false `rendered is enough` claim, a state the list leaves out or misstates, a state left uncaptured for any other reason, or a state listed as captured whose capture is missing or unrepresentative.*

## OpenCode flash reviewers at max reasoning (2026-11-30)

Benchmarking three OpenCode models at their `max` reasoning variant on `reviewer-benchmark` set 1.8 (16 changes, 203 known defects, 27 blockers; all three variants verified available on OpenCode) showed large recall and blocker gains for both free-pool flash models and diminishing returns for Kimi K3.1 Pro:

| Model | Delivered | Known found | Blockers | False share | Min/rev | + over `Opus + Sonnet` |
| --- | --- | --- | --- | --- | --- | --- |
| DeepSeek V4.1 Flash (`high` → `max`) | 16/16 → **16/16** | 41.0 (20.2%) → **55.5 (27.3%)** | 5 → **9 / 27** | 6.5% → 6.5% | 6.4 → 8.3 | +10/+1 → **+14/+2** |
| GLM-5.3 Flash (`high` → `max`) | 14/16 → **14/16** | 29.5 (14.5%) → **40.5 (20.0%)** | 3.5 → **6 / 27** | 4.4% → **0.0%** | 7.6 → 7.9 | +13/+1 → **+16/+4** |
| Kimi K3.1 Pro (`high` → `max`) | 16/16 → 16/16 | 42.5 (20.9%) → 50.0 (24.6%) | **11.5** → 11 / 27 | 3.8% → 3.0% | 6.1 → 7.7 | **+17/+4** → +18/+2 |

Both flash models gained 5.5–7.1 percentage points and nearly doubled blockers on the 15-minute free-reviewer brief with no delivery drop (DeepSeek `max` passed Sonnet 5.5's recall at 27.3% against 26.1% while beating its blockers; GLM-5.3 Flash `max` hit 0.0% false share and added +16/+4 over `Opus + Sonnet` at ~0.09% of Go's month per review or free). Kimi K3.1 Pro `max` cost ~1.5× more Go quota (~2.31% vs ~1.56% monthly/review) without beating `high` on blockers or blocker additions over `Opus + Sonnet`.

→ *review-gate 8.13.0 (owner, 2026-11-30, `L-ET79`): run OpenCode's two free-pool flash reviewers (`DeepSeek V4.1 Flash` and `GLM-5.3 Flash`, both free and Go) at their `max` variant (`variant: "max"` / `#max`), keeping `Kimi K3.1 Pro (Go)` at `high`.*

## The owner's decisions of 2026-12-01

- **The visual look prefers Claude or Gemini, Sol as the fallback.** Codex's plan has the lowest usage
  limits of the owner's subscriptions, and the owner moved computer use to the larger ones by default
  (long-horizon-orchestrator's evidence, the owner's decisions). A visual look judges pictures, which every
  paid reviewer can open, so it goes to Sonnet, else Neon, else Sol, each from a family other than the author's,
  then any other paid reviewer; every one only while the round's availability state lets it review.
- **Reviewers check that a fix covers its family.** The owner asked that every fix address the
  underlying cause, not one reported case. The reviewer's brief now asks whether each fix covers the
  family of cases, and reports a case-only patch as an issue with a case that still fails; the author's
  rule for a blocker says the same.

→ *review-gate 8.14.0 (owner, 2026-12-01, `L-SBW4` and `L-UHKZ`).*

## Operational lessons of 2026-12-01 (L-7N58, L-LWZA, L-XYGY)

- **Explicit `providerInstanceId` and API-only instance refusal (`L-7N58`):** in an overnight run, 8 Claude reviewer threads started from non-Claude tasks routed to an API-billed Claude provider instance instead of the subscription instance, spending about $12.47 in estimated API credits despite run rules restricting reviews to subscription instances. Requiring an explicit `providerInstanceId` (taken from the owner's profile or run common file when `orchestrator_capabilities` lists multiple instances for a provider), refusing instances in the gate's effective exclusion set at launch, recording the host-reported `provider_instance` on reviewers and launched skipped attempts, and enforcing `excluded_instances` / `--forbid-instance` in `review-records` (requiring `provider_instance` on `gate >= 8.15.0` when exclusions are active) prevents silent routing to billed instances.
- **Inactivity stall checks, diff-sized deadlines, duration logging, and 2-stall demotion (`L-LWZA`):** in an overnight run, a hung OpenCode Go reviewer produced nothing and held a review round for about 50 minutes until a fixed deadline cancelled it, while `review.json` recorded no reviewer or round durations to measure the cost. Applying a ~10-minute inactivity stall check to every reviewer (checked on every wait return and 5-minute wake), demoting a model/bucket only after two inactivity stalls (10-minute no-activity or 0-activity 5-minute pace cancellations — never active deadline timeouts), sizing round deadlines above the benchmarked averages above (Sol 2.3 min, Kimi `high` 6.1 min, GLM `max` 7.9 min, DeepSeek `max` 8.3 min, Neon `xhigh` 15.2 min → tightening Small to 20/25/15 min and Medium to 25/30/15 min from the prior flat 30-minute paid cap, while widening Large to 35/40/20 min), and recording `minutes` and `round_minutes` in `review.json` bounds stall latency without falsely demoting active reviewers and makes round durations measurable.
- **`Kimi K3.1 Pro (Go)` first across all Codex-short Standard and Deep rounds (`L-XYGY`):** across two Codex-short runs, Standard and Deep rounds whose paid reviewers included Gemini alongside Claude filled the Go reviewer slot with `DeepSeek V4.1 Flash (Go)` instead of `Kimi K3.1 Pro (Go)` because 8.10.0 limited Kimi to Claude-only rounds. By the owner's operational decision, Kimi now leads the free order on every Codex-short Standard and Deep round (while Go windows are under ~85%, keeping it out of Light and normal rounds), while Claude-only Codex-short rounds retain the 8.10.0 `GLM`-before-`DeepSeek` fallback order when Kimi can't review (preserving GLM's lower overlap with Sonnet, $r = 0.12$ vs $0.51$, and +16/+4 vs +14/+2 over `Opus + Sonnet` at `max`).

→ *review-gate 8.15.0 (owner, 2026-12-04, `L-7N58`, `L-LWZA`, and `L-XYGY`).*

## Operational lessons of 2026-12-05 (L-PND3, L-WUDL, L-JFTZ)

- **Non-blocker follow-ups capped to Round 1 alongside blockers (`L-PND3`):** in a 9-task orchestrated run, 6 of 9 tasks ran 1–4 extra review rounds after blockers hit 0 purely to fix non-blocker follow-ups (including a bounded polish task that returned 0 blockers in rounds 1–2 yet fixing follow-ups introduced 2 later blockers across 5 rounds / 166 minutes, and other tasks spending 43–55 minutes reviewing follow-up churn after zero blockers). Across the run, reviewers reached ~40% of total run cost ($168/$423) and review-plus-fix time ran roughly 2× build time (13.6h vs. 6.7h). Extending the follow-up cap to every gate — fixing blockers in any round and cheap follow-ups only in round 1 alongside at least one round-1 blocker, then listing remaining follow-ups for post-merge once blockers hit 0, from round 2 onward, or in a named look (while keeping no-logic nits cheap with no re-review, and still requiring any remaining gate conditions such as required visual verification before passing) — keeps full round-1 discovery and blocker rigor while cutting diminishing-returns review churn.
- **Behavior-scoped `Deep` triggers (`L-WUDL`):** in the same 9-task run, all 9 tasks escalated to 4-reviewer `Deep` gates — including small skill/doc edits and bounded UI/follow-up polish — because broad Section 1 keywords ("files", "actors", "timers") matched any code living in an actor-isolated view or calling existing file/network helpers. Reviewer spend exceeded build cost on a third of the tasks. Scoping `Deep` to diffs that introduce or change behavior in high-risk boundaries (external-input parsers/decoders/network/IPC, security/privacy, destructive or migrating data paths — including any new or changed call altering what gets deleted, moved, overwritten, migrated, logged, stored, or sent, or when — process/lifecycle control, concurrency/locking protocols, release/signing/CI machinery, or extra-high-authored changes) while keeping bounded UI polish, routine follow-ups, local UI timers, and read-only or unchanged-scope calls to existing helpers at `Standard` reserves 4-reviewer gates for genuine high-risk boundaries without weakening the "when genuinely unsure, take the higher level" safeguard.
- **Stepping `Gemini 4 Neon` down to `high` on Round 2+ incremental re-reviews, rebase looks, and standalone tag replies (`L-JFTZ`):** in the same run, while Codex was unavailable, `Gemini 4 Neon` at `xhigh` served as the cross-family re-reviewer across every round of two multi-round tasks, taking 10.3–16.9 minutes per incremental re-review round (64.5m and 77.4m total review wait) against 1.3–5.4 minutes on `Sol`, `Opus`, and `Sonnet` re-reviews. On the 16-change benchmark above, `Gemini 4 Neon` at `high` averaged 9.8 minutes against `xhigh`'s 15.2 minutes (~1.55× faster on full diffs) at lower full-diff recall (49.7% vs. 62.1%, 18.5 vs. 23 of 27 blockers, 0% false share). Full-diff discovery happens in round 1 (and whole-diff fresh looks, visual looks, and Deep second opinions), where `Neon` stays at `xhigh`; stepping `Neon` down to `high` (with 15 / 20 / 25-minute Small / Medium / Large deadlines, or 10 minutes for standalone tag-question replies) accepts that lower broad-discovery recall on targeted follow-up verification where speed matters and is expected to noticeably cut re-review wait while preserving round-1 discovery.

→ *review-gate 8.16.0 (owner, 2026-12-05, `L-PND3`, `L-WUDL`, and `L-JFTZ`).*

## Architectural fix rule and Neon tag-reply evidence (2026-12-05)

- **Best-practice architectural fixes:** the owner widened the 2026-12-01 "fix the cause, not the case" rule so fixes must follow best-practice design rather than accumulating ad hoc special cases beside earlier ones. When one cause keeps producing new cases, the author makes the architectural decision (one classifier, one owner, one rule per class), and reviewers flag a fix that adds one more special case to a family as a `follow-up` at least unless it is named a stopgap (`SKILL.md` §4, `references/reviewer-brief.md`).
- **Standalone 10-minute tag-question replies on `Gemini 4 Neon` at `high`:** `L-JFTZ`'s initial phrasing covered round 2+ incremental re-reviews and rebase looks, and standalone tag-question replies were assigned `high` during the 8.16.0 review. Settling that open decision against the benchmark and run data above: `Neon` at `xhigh` (carried over from the Orchestrator (Neon) benchmark row) averages 15.2 minutes on full diffs (and took 10.3–16.9 minutes per incremental re-review in the 9-task run), which exceeds the fixed 10-minute tag-reply deadline, whereas `Neon` at `high` runs ~1.55× faster (9.8 minutes average on full diffs) with 0% false share and fits a narrow single-finding agree/hold check without needing broad full-diff discovery.

→ *review-gate 8.17.0 (2026-12-05).*

## Mechanical non-blocker cap check (2026-12-05, L-DW4J)

- **Enforcing the non-blocker cap in `scripts/review-records` (`L-DW4J`):** prose rules in `SKILL.md` §5 (`L-PND3`) did not reliably stop follow-up churn after blockers hit 0 (in the 9-task run above, 6 of 9 tasks ran 1–4 extra rounds after 0 blockers). Adding one shared classifier (`cap_diagnostics`) wired into a pre-re-review `check-next <folder>` `STOP` gate (with mid-gate `"result": "in progress"` support and explicit `"look"` attribution on named-look findings) prevents extra rounds before launch, while non-fatal cap-exceeded diagnostic lines in `table` and `totals` (gated to `gate >= 8.16.0`) keep breaches visible in handoffs and aggregate studies without rejecting records or incentivizing falsification.

→ *review-gate 8.18.0 (owner, 2026-12-05, `L-DW4J`).*

## Sawtooth and same-subsystem non-convergence stop rule (2026-12-06, L-Z8BF)

- **Stopping sawtooth and repeated same-subsystem loops early (`L-Z8BF`):** the earlier consecutive-pair stop rule only tripped when two rounds in a row failed to cut the blocker count (`4, 4, 4`), so a sawtooth sequence such as `4 → 2 → 3 → 2 → 2` reset the counter on the single-round drop (`3 → 2`) and burned all five rounds even when every blocker from round 2 onward lived in the same subsystem or cause. Stopping on any two numbered rounds after round 1 that fail to reduce the blocker count (consecutive or non-consecutive, each with ≥ 1 blocker, evaluated mechanically across all numbered rounds in `scripts/review-records check-next`, while keeping `4 → 4 → 2 → 0` and `4 → 2 → 3 → 1` allowed and never counting 0-blocker rounds) or on three consecutive rounds raising blockers in the same component/subsystem or cause without approaching zero catches non-converging approaches earlier without cutting off genuinely converging 4–5 round fixes.

→ *review-gate 8.19.0 (owner, 2026-12-06, `L-Z8BF`).*

## Retiring the 4th free slot on 3-paid Deep and scoping rare-input data-loss blockers (2026-12-07, L-3MGS, L-2TLU)

- **Retiring the optional 4th free-slot reviewer on 3-paid Deep (`L-3MGS`):** both `reviewer-benchmark` Set 1.10 (16 changes, 224 known defects, 27 blockers) and 140 historical 3-paid Deep Round 1 gates show the 4th free slot adds near-zero blocker value while causing high failure/skip and tail-latency overhead:
  - **Benchmark (Set 1.10):** `Sol (medium) + Neon (xhigh) + Opus (high)` catches 173/224 defects and 26/27 blockers, and every free-slot model (`DeepSeek V4.1 Flash max`, `GLM-5.3 Flash max`, `Claude Haiku 5.5 high`, and `Kimi K3.1 Pro high`) adds **+0 blockers** on top of it (`DeepSeek max`, `GLM max`, and `Haiku` also add **+0 blockers** on top of `Opus + Sonnet + Neon`).
  - **Production 3-paid Deep gates:** across 133 normal 3-paid Deep Round 1 gates (excluding 5 Codex-short Kimi runs), the 4th free slot caught only **4 unique blockers (3.0% of gates)** against **53 unique rejected false positives** (~13× more false positives than unique blockers), hit a free-tier failure or skip on **56.4% of all 140 gates**, and extended Round 1 wall-clock time beyond the slowest paid reviewer on **17% of timed gates** (up to +10.5 minutes on one round).
  - Removing `+ one free if one answers` from every 3-paid Deep row (normal Claude, Codex, Gemini, and Free Deep, plus Codex-short Gemini Deep when fresh Neon runs) eliminates that overhead while keeping one single rule for free reviewers wherever they fill a missing paid or cross-family slot (Light, Standard fallbacks / `Codex is reserved for Deep`, 2-paid Deep fallbacks, and whenever Neon can't review or drops out as Deep's open look — restoring one free reviewer if one answers unless one is already reviewing).
- **Scoping rare-input data-loss blockers to realistic or in-contract inputs (`L-2TLU`):** the earlier unqualified §4 rule ("Data loss, a security or privacy hole and a build or test that fails are blockers even when they need rare timing or input") drove multi-round convergence spirals on synthetic, artificially stacked or arbitrarily padded inputs outside an internal tool's documented input contract. Putting the scoping directly into §4's `blocker`/`follow-up`/`rejected` definitions with explicit precedence (and matching `references/reviewer-brief.md` for both review briefs and tag questions) keeps broken builds/tests and untrusted external or security boundary defects (section 1, including adversarial input or timing) as blockers first, keeps realistic or documented-contract data-loss/corruption and security/privacy defects as blockers on internal components (even if rare), and downgrades synthetic or out-of-contract inputs only on internal components to `follow-up` (or `rejected` when explicitly out of contract).

→ *review-gate 8.20.0 (owner, 2026-12-07, `L-3MGS` and `L-2TLU`).*

## Per-pass reviewer durations and 3-round same-finding stop (2026-12-07, L-KAJ2)

- **Optional per-pass `reviewers[].round_minutes` (`L-KAJ2`):** in a post-run audit across multi-round gates, recording only gate-wide `reviewers[].minutes` left 8 attribution coverage gaps because multi-round paid reviewers' wall-clock totals could not bound individual Rounds 2+ durations when measuring round tail stretch. Adding optional per-pass `reviewers[].round_minutes` (keyed identically to top-level `round_minutes`, validated by the same helper in `scripts/review-records`, with omitted or `null` accepted for backward compatibility) gives exact per-round paid-reviewer timing on every pass of multi-pass reviewers while preserving existing records.
- **Tightening the 3-consecutive-round same-finding/subsystem stop (`L-KAJ2`):** in a multi-round Deep gate, a single blocker finding mutated across 4 consecutive rounds (`R2 → R3 → R4 → R5`), yet §5's previous `without approaching zero` qualifier failed to trigger at Round 4 because total blockers fell across other findings (`7 → 3 → 2 → 1 → 1`). Dropping that loophole in §5 — stopping whenever three consecutive numbered rounds raise recurring blockers on the same finding, root cause, or persisting subsystem/component issue even while total blockers fall across other areas (while unrelated converging defects in a single-component diff still follow the count rule) — and mechanically stopping in `scripts/review-records check-next` whenever any single finding `id` appears as a `blocker` in 3 consecutive numbered rounds (while keeping author-judged grouping for distinct IDs sharing a subsystem root cause) catches unresolved design loops at Round 3/4 instead of burning through Round 5.

→ *review-gate 8.21.0 (owner, 2026-12-07, `L-KAJ2`).*

## Bounding "cheap" round-1 follow-up fixes (2026-12-08)

- **Defining "cheap" narrowly:** §4 and §5 let round 1 fix "cheap" follow-ups alongside a blocker but never said what cheap was. Across 14 gates of one multi-round orchestrated run that had round-1 blockers, the author fixed 95 round-1 follow-ups in-gate (3–15 per gate, median 6.5), several of them new validation passes, merge logic or version-gated branches rather than local edits; 6 of those 14 gates raised new blockers in round 2, one Standard gate rising from 6 to 7. Each round-1 fix commit mixed blocker fixes with that new code, so round 2 had to review both and could not tell whose regression a new blocker was. One definition in §4 (a strictly local few-line edit: wording, a constant or typo, a single-line guard, adding no helper, parser, branch or code path beyond that guard and no behavior change beyond the defect), reused by §4's pre-existing rule and §5's cap, keeps broader fixes listed open for post-merge instead of entering mid-gate. `check-next` cannot judge size, so the bound rests on the author's judgment.

→ *review-gate 8.22.0 (orchestrated run, 2026-12-08).*

## Round-1 follow-up limit, optional free slots, expiring-room xhigh, and captures (2026-12-08)

- **A mechanical limit on round-1 follow-up fixes (`L-5BJV`, verifying `L-R4BD`):** after 8.22.0 defined "cheap" in prose, four later multi-round gates still fixed 18, 8, 17 and 7 round-1 follow-ups in-gate, including in-place logic rewrites and compound guards, and were followed by round-2 blocker rises (3 → 5, 5 → 6) and 5-round churn; an independent audit of those gates' reports confirmed the fixes preceded the rises. Prose alone didn't hold, and `check-next` could check when a follow-up was fixed but not how many. Closing "cheap" to an explicit list (and excluding the rewrite, compound-guard and new-logic shapes those gates used) states the bound; a count of distinct round-1 follow-up IDs fixed in-gate, at most 3, in the same classifier `check-next`, `table` and `totals` share makes a breach visible before round 2 launches. The count is a proxy for size, chosen low because the earlier study's gates fixed 3–15 (median 6.5) and the four above 7–18; it applies from 8.23.0 so earlier records, compliant under their rules, stay unflagged. Open follow-ups, nits and pre-existing fixes don't count, since a no-logic nit needs no re-review.
- **Dropping an optional free slot once the paid reviewers have reported (`L-WEMZ`):** on one Deep round 1, both paid reviewers had reported by 15 minutes while the first free model missed its 20-minute deadline and the second was unavailable; refilling the slot with a third model added 19 minutes of wall-clock (34 in all) for 0 blockers. 8.20.0's evidence already showed an optional free slot adds near-zero blockers at Deep. The rule now stops refilling a droppable slot once every paid reviewer has reported, while Light and same-family fallbacks, where the free reviewer is the only other family, keep the whole order.
- **Extra-high reasoning that doesn't raise the level (`L-XTN5`):** one task was run at extra-high reasoning only to use a subscription's expiring weekly room before its reset; §1's "made at extra-high reasoning → Deep" rule then turned its planned Standard gate into a 5-round Deep gate with a 17-minute round-2 tail from a late free reviewer. Extra-high reasoning signals risk only when it was chosen for the task's risk or difficulty, so a brief that marks an "expiring-room step-up; doesn't change the review level" keeps the planned level.
- **One captures path (`L-947R`):** with no named place for a gate's pictures, one task saved them in a `review-pictures/` folder beside `review/`, and a run audit that matched gate folders by name flagged it as a gate missing its `review.json`. Naming one place inside the record folder (`captures/`) keeps every folder beside `review/` a gate record; making the audit scripts check a folder's contents rather than its name is a separate change in the skills that own them.

→ *review-gate 8.23.0 (orchestrated run, 2026-12-08, `L-5BJV`, `L-WEMZ`, `L-XTN5`, `L-947R`).*

## Local single-user script race carve-out and 0-blocker follow-up cap visibility (2026-12-09, L-P37H)

- **Same-user mid-run file-swap races on local research or experiment scripts (`L-P37H`):** in multi-round Standard gates on local single-user research and experiment scripts, reviewers repeatedly held merges for 4–5 rounds demanding same-user mid-run TOCTOU, symlink-swap, and atomic-rename race hardening (such as `renameatx_np`, directory-descriptor walks, and staged-directory rollbacks) even though only the owner's own user runs those scripts on their own files. Stating the carve-out directly in both `SKILL.md` §4 and both templates of `references/reviewer-brief.md` (the round brief and the tag-question template) downgrades same-user mid-run file-swap races in those local single-user scripts to `follow-up` rather than `blocker`, while keeping root confinement, no clobbering, and not following symlinks as blockers and explicitly leaving production app code, shared or privileged code, and external trust boundaries untouched.
- **Closing the 0-blocker round-1 follow-up gap:** in a recent orchestrated run, two tasks still committed a follow-up fix in a 0-blocker round 1 despite `review-records`'s shared `cap_diagnostics` classifier. Two structural gaps let that happen: (1) `SKILL.md` §4 stated `alongside ≥ 1 round-1 blocker` only at the end of a long paragraph defining "cheap", rather than stating `0 blockers = fix 0 follow-ups` plainly at the fix decision point; and (2) `scripts/review-records check-next` only runs before launching round 2+, so a 0-blocker round 1 skips `check-next` and goes straight to `table`, which exited `0` with empty `stderr` and buried `*Non-blocker cap exceeded: ...*` inside stdout Markdown. Putting `0 blockers = fix 0 follow-ups` right in §4 and having `table` emit a `warning: non-blocker cap exceeded: ...` line on `stderr` for every `gate >= 8.16.0` cap breach (while still exiting `0` so reporting is never blocked, and instructing authors in §6 to undo unreviewed out-of-cap follow-up fixes before merging) closes both gaps cleanly.

→ *review-gate 8.25.0 (orchestrated run, 2026-12-09, `L-P37H`).*

## Repo-specific level and severity overrides and local-script sequential scope (2026-12-10, L-SDM4)

- **Repo-specific level and severity overrides from base-commit project rules (`L-SDM4`):** Anthropic's December 2026 code-review report above found that a single cross-cutting policy across different product types ("CLI or a desktop app, an API or a backend service") was "either too strict or too loose", moving instead to a default top-level policy with per-folder and per-product overrides in `Claude Approvals` (alongside broader concurrent DevEx changes over June–October during which overall reverts fell from 4.9 to 1.6 per 1,000 merges at >7× volume). Applying that policy-structure lesson to both review level and review severity is our own extrapolation, matching our operational incidents where repository-specific risk profiles collided with shared gate defaults (`L-P37H` above). Directing authors and reviewers in `SKILL.md` §1 and `references/reviewer-brief.md` to honor repo-specific level and severity overrides declared in the base commit's project rules (such as `AGENTS.md` or `REVIEW.md`), while keeping external-input, security/privacy, and destructive-data rules as non-weakenable floors (and never lowering a brief's level floor), lets each repository declare its own risk boundaries without bloating the shared skill.
- **Clarifying `L-P37H`'s single-process sequential scope:** 8.25.0's review noted that without an explicit exception in §4's precedence sentence and explicit single-process scoping on the three kept blockers, a literal reviewer could still argue same-user mid-run file-swap races back into blockers via the precedence rule's data-loss/adversarial-timing criteria. Scoping root confinement, no clobbering, and not following symlinks to the script's own single-process sequential logic (without another same-user process swapping files mid-run) and noting both the local-script carve-out and non-floor repo overrides in §4's and `references/reviewer-brief.md`'s precedence sentences closes that ambiguity.

→ *review-gate 8.26.0 (owner, 2026-12-10, `L-SDM4`).*

## Post-paid free-slot cap, machine-checkable stop causes, and fix-up completeness (2026-12-12, L-ETYL, L-597R)

- **3-minute post-paid-finish cap on optional free-slot reviewers (`L-ETYL`):** even after 8.23.0 stopped refilling an optional free slot on failure past paid completion (`L-WEMZ`), an optional free-timed model (`DeepSeek`/`GLM` flash or `Haiku`) that stayed slow or silent after every required paid reviewer had reported still held rounds open until its 15–20m deadline or 10m stall check, while benchmark and production data already showed optional free slots add near-zero unique blockers on top of required paid coverage (`L-3MGS` above). Anchoring a 3-minute post-paid-finish cutoff once at least one paid report is delivered and every required paid reviewer (including late replacements and supplemental passes) has reported — while authors immediately verify paid findings and never apply the cap to `Kimi K3.1 Pro (Go)` (paid-timed), Light, or required same-family fallbacks, and never count the cutoff toward 2-stall demotion — bounds free-slot tail latency without sacrificing cross-family coverage.
- **Machine-checkable stop causes and new-ID recurring blocker tracking (`L-597R`):** multi-round gates that stopped on non-convergence still lacked a machine-readable stop class in `check-next` and handoffs, ran `check-next` only after coding round 2+ fixes (leaving unreviewed commits on stopping gates), and could evade same-ID 3-round tracking whenever mutated variants of a recurring defect received fresh finding IDs or persisted across a fix-up gate. Adding stable `STOP [<class>]: ...` tags and `--json` output to `check-next`, printing `*Stopped: <cause>.*` in `table` on `"result": "stopped"`, running `check-next` right after tagging round 2+ findings and before coding fixes, and combining explicit `"recurrence_of"` chains, per-`area` `>= 2` non-decreasing transition checks (with a non-stopping advisory on 3+ consecutive strictly decreasing rounds in one area so converging single-area diffs never false-stop), and `"prior"` stopped-gate recurrence checks makes convergence stops mechanical and auditable.
- **Version-gated `8.27.0` record completeness and rework folder discovery:** widening `RECORD_FOLDER` to include named rework folders (`review-fix*`, `review-fixup*`, `review-split*`) aligns `totals` and `hotspots` with how fix-up and split gates are recorded, and gating required record-level `round_minutes` (when finalized with timing), multi-pass per-reviewer `round_minutes`, and blocker `area` to `gate >= 8.27.0` closes audit coverage gaps on new gates while keeping every historical `< 8.27.0` record readable.

→ *review-gate 8.27.0 (owner, 2026-12-12, `L-ETYL` and `L-597R`).*

## Gemini Helium replaces Hydrogen and takes Neon's Standard and later looks (2026-12-18, L-NALZ)

`reviewer-benchmark` Set 1.12 measured `Gemini Helium` at `high` and at `xhigh` beside the Gemini reviewers the gate already used, on the same past changes, the same brief and blind scoring (28 known blockers):

| Reviewer | Recall | Blockers found (of 28) | False share | Minutes a review |
|---|---|---|---|---|
| Gemini Helium, high | 41.6% | 13.5 | 1.5% | 2.6 |
| Gemini 4 Hydrogen, high | 25.8% | 6 | 1.4% | 4.4 |
| Gemini Helium, xhigh | 53.2% | 16.5 | 5.1% | 4.4 |
| Gemini 4 Neon, xhigh | 45.9% | 18.5 | 0% | 9.8 |

- **Light: Helium at `high` replaces Hydrogen.** It finds more than twice Hydrogen's blockers (13.5 against 6) and 15.8 points more of the known defects, at the same false share and in less time, so it keeps Hydrogen's place and its free reviewer's deadline, brief cap and pace check unchanged.
- **Standard and every later look: Helium at `xhigh` replaces Neon.** Against Neon at `xhigh` it has higher recall (53.2% against 45.9%) in under half the time (4.4 against 9.8 minutes); against Neon at `high`, which took about 10.2 minutes on the later looks it held since 8.16.0, it is both faster and the stronger first reader. Later rounds wait on their slowest re-reviewer (`L-NALZ`: Neon's later looks were the gate's long pole), so Helium at `xhigh` takes round 2+ re-reviews, scoped fix-up looks, rebase looks and standalone tag replies at every level, Deep's re-reviews of Neon's round-1 findings included, with a paid reviewer's deadline.
- **Deep's round 1 keeps Neon at `xhigh`.** Neon finds more blockers (18.5 against 16.5) with no false findings, which matters most where Deep's single open look or focused role has no second Gemini read; fresh Neon also stays the only Gemini reviewer of a Gemini-authored change, as Deep's round-1 open look.
- **One Gemini slot.** Both models share Antigravity's `gemini_models` windows, so the 85% cutoff, Antigravity not opening, or a usage limit on either takes both out; a stall, a timeout or a 2-stall demotion takes out only the model that stalled, and Neon then fills Helium's places (at `xhigh` on first reads and visual looks, `high` later). Light's chain reaches its cross reviewer only after Light's Helium failed that round, so a Gemini cross reviewer there is Neon: a model never comes back in a round it failed in.

→ *review-gate 8.31.0 (owner, 2026-12-18, after `reviewer-benchmark` Set 1.12; `L-NALZ`).*

## Claude 5.6 reviewers on `claudeAgent` (2026-12-22)

`reviewer-benchmark` Set 1.13 measured Claude Opus 5.6 and Claude Sonnet 5.6 as reviewers on its past changes, scored blind (30 known blockers):

| Reviewer | Recall | Blockers found (of 30) | False share | Minutes a review |
|---|---|---|---|---|
| Claude Opus 5.6, xhigh | 52.0% | 22.5 | 0% | 4.5 |
| Claude Sonnet 5.6, xhigh | 45.3% | 19 | 0% | 5.0 |
| Claude Sonnet 5.6, high | 42.0% | 17 | 0% | 2.9 |

- **Opus 5.6 at `xhigh` on every look.** It finds the most of the three at under five minutes a review, well inside the smallest paid deadline (20 minutes), so later looks don't need a lower level.
- **Sonnet 5.6 at `xhigh` on first reads, `high` later and at Light.** `xhigh` finds two more blockers and 3.3 points more of the known defects, which matters where the whole diff is read for the first time at Standard and Deep. A later look checks a fix, a conflict resolution or one question, and a Light change has no logic, so `high` takes 2.9 minutes there instead of 5.0. The benchmark reads whole diffs, so it doesn't measure later looks directly; using `high` there is a judgment from the time saved.
- **Antigravity stays on 5.5.** Its `claude_and_gpt_models` bucket exposes no Claude 5.6, so Opus 5.5 and Sonnet 5.5 keep their `high` level there. A bucket failover now changes the version, so one rule (`claude_target`) gives the model and level for a bucket and a look, every fallback names the model it launches, and the record counts the two versions as two reviewers.

→ *review-gate 8.35.0 (owner, 2026-12-22, after `reviewer-benchmark` Set 1.13).*

## Opus 5.6 at `high` on first reads of the whole diff (2026-12-23)

`reviewer-benchmark` Set 1.14 ran each Claude 5.6 setup a second time over the same 16 changes (269 known defects, 30 blockers), to see how much of Set 1.13's difference between levels was chance:

| `xhigh` against `high` | First pass | Second pass | Average (95% interval) |
|---|---|---|---|
| Claude Opus 5.6, defects found | +15 | −11.5 | +1.8 (−6.5 to +10) |
| Claude Sonnet 5.6, defects found | ahead | ahead | +11.8 (2 to 21) |

- **Opus moves to `high` there.** Its lead at `xhigh` didn't repeat, the blockers found were level, and `xhigh` took about 1.5 times the minutes and 55% more output tokens.
- **Sonnet stays at `xhigh`,** which was ahead in both passes.
- **Opus stays at `xhigh` elsewhere:** the set measures first reads of a whole diff, so it says nothing of later looks, visual looks or second opinions. The Claude-only pair stays too, as the one lineup with no other family to catch what it misses.

→ *review-gate 8.37.0 (owner, 2026-12-23; replaces "`xhigh` on every look" above).*

## A blocker that comes back (2026-12-23)

- **What stops gates is a blocker that returns, not the number of blockers.** From the owner's own records of 10 to 23
  December: 293 first gates (no `prior`) with a `review.json`, of which 65 stopped. A blocker came back in round 2 in 128
  of them, and 56 of those stopped (44%); in the other 165, 9 did (5%).

  | In round 2 | Gates | Stopped |
  | --- | --- | --- |
  | The same finding or its recurrence came back | 107 | 50 (47%) |
  | Only another blocker in the same area | 21 | 6 (29%) |
  | Nothing came back | 165 | 9 (5%) |

- **Limits:** one owner's projects and two weeks. A return may mark a hard change rather than cause the stop, so the
  table shows where to act, not that a choice will help. No gate has made one yet.
→ *review-gate 8.37.0, a trial: `check-next` asks for the author's `choice` before the next round. Its end is 30 gates
with a choice (a gate with a return has 3.7 such blockers on average, so 30 blockers would be about 8 gates). Keep it
only if fewer than about 40% of them stop; `review-records totals` prints both ("With a choice").*

## Claude alone as the last resort of a Claude change (2026-12-23)

When Codex, Gemini and the free pool are all out, the gate used to stop, and a run whose tasks Claude writes stood still until a quota reset. The owner decided that Claude then reviews alone. `reviewer-benchmark` Set 1.13 (30 known blockers, 256 known defects) shows what the pair finds together against the pairs with a second family:

| Pair | Blockers found (of 30) | Defects found (of 256) |
|---|---|---|
| Claude Opus 5.6, xhigh + Claude Sonnet 5.6, xhigh | 22 | 147 |
| Gemini Helium, xhigh + GPT-6.2 Sol, medium | 22 | 152 |
| Claude Opus 5.6, xhigh + GPT-6.2 Sol, medium | 25 | 160 |

- **Good enough for a last resort.** The Claude pair finds as many blockers as Standard's usual pair on a Claude change (Sol and Helium) and five fewer defects, so a change it reviewed is far better checked than one merged unread or left waiting.
- **Not good enough to come first.** Opus beside Sol finds three more blockers and 13 more defects than Opus beside Sonnet, so every other family with room still comes before it.
- **Limit:** the set doesn't measure Claude reviewing code Claude wrote separately. A model may share the blind spots of its own family's code, and these numbers can't show it. So the record marks each such gate, and a Deep change keeps a look by another family open until release.
- **Both read the full diff at Standard,** as Standard's pairs do. **Deep keeps its focus split,** because its Codex-short row already runs Sonnet on logic and Opus on tests: when the last free model fails mid-round, both keep their focus and nothing starts again. The benchmark compares whole-diff reads, so it gives no reason to change the split.

→ *review-gate 8.36.0 (owner, 2026-12-23).*

## Left out

Weighed and not cited, so later checks don't weigh them again unless they change:

- **Muse Wonder Full as a reviewer:** some practitioners use it as a premium reviewer. It is available only
  in Muse Code's $50 and $200 plans, with no API, and those plans train on the owner's code by default.
- **Iceman Contributor Free as a reviewer:** it found nothing in the trial above. Its maker isn't announced.
- **MiniMax's M Plan:** MiniMax M3 scored F1 29.6 on Kodus, below the other cheap models, and the plan
  publishes no quota.
- **[Autonomous Code Review: Hidden-Test Results on GitHub Issues](https://arxiv.org/abs/2611.10098)**
  (6 November 2026): a cross-provider review step (GPT-6.1 Sol and Claude Sonnet 5.5 reviewing each other)
  changed no patch's hidden-test result in the 40 of 48 workflows on 12 issues that completed. One author with no named affiliation and 12 issues:
  below the bar for a preprint.
- **GitHub, [Beyond code generation: A developer's guide to agentic engineering](https://github.blog/ai-and-ml/github-copilot/beyond-code-generation-a-developers-guide-to-agentic-engineering/)**
  (6 November 2026): Copilot code review runs "lighter analysis for simple changes and deeper analysis for
  complex ones", like the gate's levels, but the post gives no method or figures on what the deeper analysis
  catches.
- **[PROBE: Frontier Coding Agents Find Different Bugs Than Maintainers Fix](https://arxiv.org/abs/2610.35987)**
  (LogicStar.ai, ETH Zurich; 26 October 2026): recall below 21% and precision below 9% against maintainers'
  fixes, and recall rising with reasoning effort, but for hunting bugs across a whole repository, not reviewing
  a change.
- **[How Deterministic SAST and AI Security Agents Divide the Work: Coverage, Harness Policy and Cost in Snyk VulnBench 2.0](https://arxiv.org/abs/2610.38617)**
  (Snyk; 28 October 2026): security scans of whole applications by a static-analysis vendor, not the review
  of a change.
- **[When Single Agent Is Enough: Rethinking Multi-Agent Systems for Automated Code Review](https://arxiv.org/abs/2611.23283)**
  (24 October 2026): single and multi-agent review-comment generation and code refinement on GPT-4o-mini, a
  backbone generations behind the reviewers here.
- **[CIVER: Causal Intervention Verification for Reliable Code Review](https://arxiv.org/abs/2610.36010)**
  (Causal Dynamics Lab; 26 October 2026): filters a reviewer's findings by whether they react to targeted
  repairs and unrelated edits; a technique for checking findings from one small lab, where the gate's author
  checks each finding against the code.
- **[CodeReviewBench: An Automated Benchmark for Evaluating the Software Factory](https://arxiv.org/abs/2611.26942)**
  (Martian, Greptile, Augment and the University of Oxford; 20 November 2026): ranks 18 commercial review tools by whether developers act on
  their comments; it compares products, not models or any rule of the gate.
- **[Thinking-in-Bets at Test Time Reduces Sycophantic Revisions in LLM Agents](https://arxiv.org/abs/2610.34654)**
  (26 October 2026): bears on how a reviewer answers a challenge to its finding, but has a single author.
- **[Fixed or Deleted? External Feedback Lets Cheaper AI Coding Agents Repair Rule Violations](https://arxiv.org/abs/2611.29162)**
  (v2, 25 November 2026): a commercial checker's findings raised repair rates, but a single author and 25 pull
  requests.
- **Anthropic, [A practical guide to shipping with Claude Code](https://claude.dev/blog/the-work-after-you-open-a-pr/)**
  (24 November 2026): a guide to the Claude Ship launch, whose watch "pushes at most 3 times for a given
  issue"; product behaviour, with no method or figures.
- **Qodo, [How to prevent agents from approving unreviewed code](https://www.qodo.ai/blog/prevent-unreviewed-approvals/)**
  (24 November 2026): binds an approval to the revision reviewed, as the gate's record names the commits it
  reviewed; a product's design, without figures.
- **Qodo, [Fine-Tuning LLMs for Code Review: Where it Pays Off](https://www.qodo.ai/blog/fine-tuning-for-code-review/)**
  (11 November 2026): a summary of others' reports, finding no evidence yet that fine-tuning improves bug
  detection; no study of its own, and no rule depends on fine-tuning.
- **Qodo, [Building a verification stack for the software factory](https://www.qodo.ai/blog/verification-stack/)**
  (16 November 2026): tests, proofs and review compared on one component by one author; below the bar.
- **Vals AI, [How Much Does Reasoning Effort Affect Score and Cost?](https://www.vals.ai/blogs/reasoning-effort)**
  (3 November 2026): at their lowest setting four of seven models kept at least 80% of their Vals Index score
  for half the cost or less, but on finance, legal and coding tasks, not review.
- **Google Research, [Advancing science & engineering with Antigravity's /teamwork](https://research.google/blog/advancing-science-engineering-with-antigravitys-teamwork-feature/)**
  (13 November 2026): critics and auditors "verify results from clean contexts without the original
  producer's reasoning", as the gate's reviewers do, but its figures are on proofs and papers, not code review.
- [More Effort or a Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches](https://arxiv.org/abs/2611.33639)
  (v2 of 6 December 2026, first out 25 November as "How Much Effort Does an AI Code Reviewer Need?"): v2 widens to
  1,800 reviews by 12 models from 6 families, part preregistered: for Opus 5.5 high was not shown better than medium
  and max caught no more than high, and Gemini 4 Neon at high accepted 10% of wrong patches but rejected 33% of correct
  ones. Now a preprint that passes the bar's tier, and cited in reviewer-benchmark's evidence, where reasoning levels
  are measured; here it bears on no rule of the gate itself: one repository's 90 patches, and an accept-or-reject
  verdict on a whole patch rather than findings.
- **GitHub, [ReviewBench: An open benchmark for AI code review](https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/)**
  (5 October 2026): the benchmark behind the Copilot code review post above; a benchmark launch, cited there only for
  its size.
- **Qodo, [How Much Should a Code Reviewer Say? Qodo on GitHub's ReviewBench](https://www.qodo.ai/blog/how-much-should-a-code-reviewer-say-qodo-on-githubs-reviewbench/)**
  (8 December 2026): instructions to report every defect, repeated on every affected file, lifted its local
  grounded F1 above the leaderboard's top row, a lead that depends on the per-file entries; a vendor's local runs of
  its own product, bearing on no rule of the gate (cited in reviewer-benchmark's evidence).
- **Qodo, [How to prove that AI code review missed a bug.](https://www.qodo.ai/blog/prove-missed-bugs/)**
  (10 December 2026): attributes a later fix to a review only against the commit that review saw, as the gate's
  record names the commits it reviewed; a product's method, without figures.
- **GitHub, [Copilot Fusion: #1 among coding agents, at one-third the cost](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/)**
  (7 December 2026): its critique workflow has up to three critics "from a different model family" review a draft,
  but no figure isolates what the critics add.
- **Anthropic, [Finding logic bugs without general-purpose bug oracles](https://www.anthropic.com/research/finding-logic-bugs)**
  (2 December 2026): agentic code review in Claude Code rediscovered 11 of 21 historical logic bugs blind, where
  fuzzing and symbolic execution found none; hunting bugs across a whole codebase, not reviewing a change.
- [VeilPRBench: Can Code Review Agents Catch Vulnerabilities in Pull Requests That Resolve Real Issues?](https://arxiv.org/abs/2612.05271)
  (Shanghai Jiao Tong University, Shanghai AI Laboratory, Ant Group; 3 December 2026): 16 deployed review bots blocked
  25.0% of real fixes carrying a planted vulnerability on average, at best 55.2%; third-party pull-request bots with
  their own verdict rules, mostly on Claude Opus 4.7, two generations behind the reviewers here.
- [MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test Passing](https://arxiv.org/abs/2612.02506)
  (RELAI.ai; 30 November 2026): replacing an agent's self-review with a read-only reviewer subagent raised
  merge-ready attempts from 31% to 44%, but on seven tasks of one repository the setup was tuned on, with the
  reviewer and the judge the same model.
- [FineCR: A Fine-Grained Benchmark for Evaluating LLMs on Raising Code Review and its Resolution](https://arxiv.org/abs/2612.01019)
  (University of Manitoba, Queen's University, University of Windsor; 1 December 2026): models "rarely notice that
  existing tests do not verify the intended behavior", which bears on checking weakened tests, but on GPT-5.6 Luna
  and two small open models, far below the reviewers here.
- [Full Visibility Makes Agent Swarms Converge Prematurely](https://arxiv.org/abs/2612.10221) (7 December 2026):
  agents that saw each other's attempts herded early; swarms optimizing a score, which bears on keeping reviewers
  apart only by analogy.
- [Green CI, Swallowed Errors: LLM Agents Clear Warnings but Keep the Bug](https://arxiv.org/abs/2612.02421)
  (v2, 4 December 2026): a preprint that passes the bar's tier (cited in agent-ready-repo's and
  long-horizon-orchestrator's evidence), but the turn that lowered how often agents kept a swallowed exception
  was the agent reviewing its own repair against the docstring, not an independent review of a finished change,
  so it bears on no rule of the gate.
- [What Do Explanations and Fixes Add to LLM Code Review? A Replication on Audited Benchmarks](https://arxiv.org/abs/2611.39209)
  (29 November 2026): asking reviewers for an explanation and a fix raised false rejections by 5.4 points on short
  programs; a single author.
