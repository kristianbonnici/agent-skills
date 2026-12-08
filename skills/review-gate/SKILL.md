---
name: review-gate
description: Review a finished code change with independent reviewer agents before it merges. Pick a level (light, standard or deep) from what the diff touches, choose reviewers from other model families with fallbacks when a subscription is short, brief them neutrally, verify and tag every finding, fix what is real, and re-review only logic fixes while the review converges (five rounds at most). Use before an agent merges its own change, whenever a brief says to run the review gate, and when the user asks for an independent review of a change by other models.
metadata:
  version: 8.24.0
---

# Review Gate

A change merges only after agents that didn't write it have read it. You, the agent that made the change, run the gate: choose the level, launch the reviewers, check what they find, fix what is real and record the result. Run it once the change is committed and its checks pass.

## 1. Choose the level

Read the whole diff against its base. Judge by the boundaries whose behavior it introduces or changes, not by its size or what happens to share a file. When genuinely unsure whether a high-risk boundary changed, take the higher level. A level your brief names is the lowest you may use; raise it if the diff changes behavior in a deep area.

- **Deep:** the diff introduces or changes behavior in any of these high-risk boundaries:
  - external-input boundaries: sockets, deep links, IPC, network protocols, or parsers and decoders for untrusted or external files or network data;
  - security and privacy: permissions, secrets, sandboxing, authentication, or what gets logged, stored or sent;
  - destructive or migrating data paths: anything that deletes, moves, overwrites or migrates the user's own data, files and settings, or another app's;
  - in either of the two above, a new or changed call to an existing helper that changes what gets logged, stored, sent, deleted, moved, overwritten or migrated, or when;
  - process and lifecycle control: launching, signalling or stopping processes, and anything that could reach the user's running copy instead of a test copy;
  - concurrency and locking protocols: thread or actor isolation boundaries, locks, cross-thread/task synchronization, shutdown or work-after-close lifecycles, or race-sensitive scheduling;
  - release, update, install, signing or CI machinery;
  - or the change was made at extra-high reasoning for its risk or difficulty (not a brief's "expiring-room step-up; doesn't change the review level").
- **Light:** the diff changes only docs, comments, user-facing wording, or static visual styling and assets that don't change where anything sits or what covers what: no logic, no layout, placement or overlay changes, and no test that checks behavior.
- **Standard:** everything else — including UI layout, placement or overlay changes, bounded UI polish, routine follow-ups, and code that merely lives in an actor-isolated view, uses a local UI animation or debounce timer, or makes read-only or unchanged-scope calls to existing file or network helpers without altering what gets read, written, deleted, logged or sent, or when.

## 2. Choose the reviewers

Get each round's lineup from the script in this skill's folder:

```sh
scripts/choose-reviewers --author-family <claude|codex|gemini|other> --level <level> [--author-model <m>] \
  [--round <n>] [--diff-size <size>] [<state flags>] [--forbid-instance <id>]... [--json]
```

It prints the reviewers (target, focus, freshness, deadline), their fallbacks, the free order, the cross reviewer and visual look's order; exit 3 is `no reviewer available`. Set its state flags (`--help`) only from your brief, the run's common file, `provider-usage` ([references/launching.md](references/launching.md#before-a-go-model-or-an-antigravity-reviewer)) and failures in this gate; rerun on any change. [references/lineup.md](references/lineup.md) states the matrix it encodes: read it when a case is unclear, and follow it if they ever differ, saying so in your handoff. Every lineup keeps these:

- **Models:** Claude (`Opus 5.5`, `Sonnet 5.5`), Codex (`GPT-6.2 Sol`), Gemini (`Gemini 4 Neon`; `Gemini 4 Hydrogen` at Light) and a free pool (OpenCode's flash models, `Kimi K3.1 Pro (Go)`, `Claude Haiku 5.5`), at the reasoning levels in [references/lineup.md](references/lineup.md#the-models) (Neon: `xhigh` on first full-diff reads, `high` on round 2+ re-reviews, rebase looks and standalone tag replies). Only models `reviewer-benchmark` measured and the owner approved review; Claude Fable 5.2 never does, and its changes count as Opus's.
- **Other families:** every reviewer is from a family other than the author's, except the same-family fallbacks the matrix names (a fresh agent, new with the brief alone, for the author's own model). Neon reviews a Gemini change only as a fresh round-1 open look at Deep; Hydrogen reviews only at Light in round 1, never a Gemini change.
- **States:** only your brief or the run's common file reserves Codex for Deep, never self-detection. A usage limit, an excluded-instance misroute or a second stall in the run takes a model or bucket out for the rest of the gate or run; one stall or active deadline timeout, for this round only. Claude reviewers try the other bucket before Claude counts as short.
- **Instances (T3):** pass an explicit `providerInstanceId` on every launch, never one in the gate's effective exclusion set (what the owner's profile or the run's common file marks API-only or excludes, minus what your brief authorizes), and pass each to the script and `review-records` as `--forbid-instance`. With several instances of one provider, use only the one the profile or common file allows, passed to the script as `--instance` ([references/launching.md](references/launching.md#in-t3)).
- **Time:** deadlines are sized to the round's diff; in T3 one idle about 10 minutes is cancelled and its fallback launched at once; a model stalling twice in a run is demoted for the rest of it ([references/lineup.md](references/lineup.md#limits)).
- **Free slot:** an optional one is dropped when its order runs out, or when a free model fails in any way after every paid reviewer of the round reported; Light and same-family fallbacks keep the whole order.
- **When a reviewer fails:** stop it, update the state and launch the fallback the script prints, never duplicating a model already reviewing this round or promoting fresh Neon on a Gemini change (a focused Deep reviewer failing late gets a supplemental pass: [references/lineup.md](references/lineup.md#limits)). With no eligible reviewer left, don't merge: in an orchestrated run report `ready` with `"no reviewer available"`; otherwise review the diff yourself in a fresh pass, say so in the record, and leave the merge to the user.

## 3. Brief them

Launch the round's reviewers in parallel ([references/launching.md](references/launching.md) says how on each host), each with the same neutral brief from [references/reviewer-brief.md](references/reviewer-brief.md) and its own focus. Give the objective, the base and head, and the project's rules as on the base commit (never the change's own copy), saying when the diff changes a rules file. Never give your transcript or your suspicions, nor in round 1 the other reviewers' findings (later rounds list every finding already raised, section 5). Reviewers are read-only and run no tests, scripts or command that may ask for approval; in T3, one that asks anyway is stopped and relaunched once ([references/launching.md](references/launching.md#in-t3)).

**Visible UI changes** default to `Live UI check: required`; follow [references/visual-checks.md](references/visual-checks.md) from before round 1: every brief gets the UI check and the list of states, captures come only from your own test build with sample content (in the gate folder's `captures/`), pictures go only to reviewers able to open them, and those taken after round 1 get a visual look.

## 4. Check each finding

Sort every finding into one of these:

- **blocker:** a real defect this change introduces or exposes that causes: a broken build or test; data loss or corruption or a security/privacy hole (always at external-input boundaries and security/privacy boundaries from section 1, including adversarial input or timing, and on internal components whenever realistic or within the component's documented contract, even if rare); a crash, hang, wrong result or other serious defect (e.g., a large slowdown) on a common path; or a visible UI overlap, clipping or occluded control on a common path. Only blockers hold back the merge and count in section 5. Show it with a failing test where you can (or a live capture for a visual defect), then fix it, with that test or a refreshed capture, in its own commit. Fix its cause, not the reported case, with a best-practice design: fix every instance of that kind of bug in the diff, test the family of cases, not only the example, and when one cause keeps producing new cases make the architectural decision (one classifier, one owner, one rule per class) rather than adding another special case beside the old ones. A narrower stopgap is allowed only when you name it one, with the cause left open, in the record and in the next round's brief.
- **follow-up:** a real defect this change introduces or exposes outside the blocker cases above (unusual timing, rare input/corner case, or synthetic/out-of-contract input on an internal component such as stacked encodings or contrived/padded tokens), a missing hardening, or a fix adding another special case instead of addressing the shared cause (unless named a stopgap). Fix it in-gate only when it is **cheap** — a strictly local few-line edit that is only wording, a typo, a simple literal or constant, or a single-condition guard: never an in-place logic rewrite, a compound guard, new or changed validation, merge or control-flow logic, a loop, helper, parser or extra branch, or a behavior change beyond the defect — **and** raised in round 1 alongside ≥ 1 round-1 blocker; list anything else open with the fix it needs for post-merge, which an orchestrator makes a follow-up task.
- **nit:** real but minor, such as wording, typos, comments, naming, or a weak test of something that works. Fix a no-logic nit (wording, typos, comments) in any round, outside the follow-up bounds (no re-review needed); never make a logic-changing fix or start another round for a nit — otherwise list it.
- **pre-existing:** true, but the diff didn't cause it. Don't fix it here unless it is small, in the files you changed, and either changes no logic or is a cheap fix in round 1 alongside a round-1 blocker; otherwise list it for the report.
- **rejected:** wrong, not applicable, or explicitly outside an internal component's documented contract (never at external-input boundaries or security/privacy boundaries from section 1; undocumented internal contracts default to in-contract). Give one line on why.

Visual evidence is a gate condition, never a `blocker` tag: with required captures, the gate can't pass until an eligible reviewer returns an affirmative, non-voided `Pictures:` verdict on every required state's final capture, apart from the exceptions and stops in [references/visual-checks.md](references/visual-checks.md#the-gate-condition).

You decide the tag; a reviewer's is a suggestion. Every `blocker` criterion above takes precedence over `follow-up` and `rejected`; synthetic or out-of-contract downgrades apply only to internal components, and out-of-contract rejection only to explicitly documented exclusions (wrong or not-applicable findings are still rejected); any other real defect whose severity you're genuinely unsure about is a blocker.

Agreement between reviewers doesn't make a finding real, and "no defects" doesn't make the change correct: check the claims either way. At Deep, a blocker (or a round-1 follow-up you plan to fix in-gate beside a round-1 blocker) that only one reviewer raised and you can't show with a test goes, before you change code, to another eligible paid reviewer of the round (never Neon on a Gemini change) for a yes or no with its reason; if none reviewed the round, settle it yourself.

**Ask the reviewer when you tag its blocker lower** (or reject it): send [the question](references/reviewer-brief.md#the-question-about-a-tag), which says who answers (the round's cross reviewer for a free reviewer's, Hydrogen's, Haiku's or fresh Neon's on a Gemini Deep change), when, and how to record the reply. Your tag stands whatever the answer: a reply never makes a blocker, holds back the merge, counts in section 5, or starts a fix or a round in this gate; if it shows a case you got wrong, at most retag the finding a follow-up, listed open with the fix it needs, for after the merge.

## 5. Re-review while it converges

Re-review only when a fix changed logic, including what is drawn where (layout, placement, overlays or visible state), never for docs, tests or wording alone; visual fixes get fresh pictures of the current list of states. Send the paid reviewers who found the fixed blockers or round-1 follow-ups the diff since their review and the findings already raised, asking about the fix and what it touches: no earlier finding again, except one a fix didn't settle, as "not fixed". Sol keeps its findings unless Codex is short (even while reserved for Deep). Free reviewers, Hydrogen, Haiku and fresh Neon on a Gemini Deep change don't re-review: a logic fix only they asked for goes to the round's cross reviewer (at Light, launched now; Neon at `high`). One that can't re-review (limit, stall, demotion) falls back to the other Claude bucket (for Claude), then the cross reviewer (never a free reviewer or Neon on a Gemini change), as `scripts/choose-reviewers --round <n>` prints; if none can, stop as section 2 says.

A conflict resolution after the review that changed logic (layout or placement included) gets a `"rebase look"` by the cross reviewer (Neon at `high`), and pictures taken or retaken after round 1 a `"visual look"` ([references/visual-checks.md](references/visual-checks.md#the-visual-look)), each outside the count of rounds. If a rebase look finds a blocker, stop as for a review that didn't converge, below.

Re-review for up to five distinct numbered rounds (ignoring integers skipped for named looks). A blocker returning "not fixed", narrowed, or as a mutated recurrence of the same root cause keeps its finding `id` and counts in its round; one returning narrower is progress while the count falls, up to the three-round limit below. Stop without merging only when:

- two numbered rounds after round 1 fail to reduce the blocker count (consecutive or not, each ≥ 1 blocker: `4, 4, 2, 0` goes on; `4, 4, 4` stops at round 3; `4, 4, 2, 2` or `4, 2, 3, 3` at round 4; `4, 2, 3, 2, 2` at round 5; a 0-blocker round never counts);
- three consecutive numbered rounds raise recurring blockers on the same finding, root cause, or persisting subsystem/component issue — even when total blockers fall across other areas (`check-next` enforces it per finding `id`; you judge distinct IDs sharing a subsystem root cause, while unrelated defects converging cleanly in a single-component diff follow the count rule above) — or a finding disputes the approach itself and no fix inside it settles it;
- the fifth numbered round still finds a blocker.

Then report that the review didn't converge, list the open blockers and follow-ups with the fix each needs, and say whether the approach itself looks wrong (in an orchestrated run, status `ready`; the orchestrator decides).

**Non-blockers are capped in every gate.** Fix every blocker in any round; fix cheap follow-ups (section 4) only in round 1 alongside ≥ 1 round-1 blocker, at most three per gate, never on 0 round-1 blockers, in round 2+, or in a named look; list the others open (no-logic nits and pre-existing fixes: section 4). Reaching 0 blockers ends code-review fixes. Before round 2+, save `review.json` (`"result": "in progress"`, omitting `date` and pending replies) and run `scripts/review-records check-next <folder>`. On `STOP` (exit 1), launch no other numbered round: undo each flagged follow-up fix (past three in round 1, all but three), list it open, and re-check if a blocker needs re-review. With 0 open blockers and no other stop condition (even after an extra zero-blocker round; [references/record.md](references/record.md)), end `passed` once visual verification and tag replies are done; on non-convergence, the 5-round limit, a rebase-look, second-opinion or ambiguous named-look blocker, or an extra zero-blocker round with an open blocker, end `"result": "stopped"` without merging, the record intact and open blockers listed. A change fixing listed follow-ups gets its own level under this rule; anything it lists open waits for the owner.

## 6. Record the result

Keep the gate's record in one folder outside the repository (in an orchestrated run, `<run directory>/<your task ID>/review/`): each reviewer's report, whole and unedited, saved when it arrives, and `review.json`, the gate's facts with one entry per finding per reviewer who raised it, your tag beside the reviewer's, and optionally the finding's `area` (ranked across gates by `scripts/review-records hotspots`). [references/record.md](references/record.md) has the rest: where, and each field.

Then run `scripts/review-records table [--forbid-instance <id> ...] <folder>`: it checks the record and prints the Review section's first lines. Start your handoff's (or reply's) Review section with those lines as printed (later studies count them) and finish the verdict line yourself ([references/record.md](references/record.md#the-review-section) says what each line holds):

```markdown
**Review: <Light, Standard or Deep>, <1 round or n rounds>.** <Why that level, in a few words.> <What the table adds up to, and what is still open.>

| Reviewer | Rounds | Blockers | Follow-ups | Nits | Pre-existing | Rejected | Unique defects |
|---|---|---|---|---|---|---|---|
| <model>, <level> | <1, 2> | <n> | <n> | <n> | <n> | <n> | <n> |

*Tagged lower than the reviewer's blocker or follow-up: <n> (<n> rejected).*

*Replies on the blockers tagged lower: <n> agreed, <n> held, <n> no answer.*

*Skipped: <model>: <why: the limit error, or "Codex short">.*

*Incident: <model> (<provider_instance>): <why cancelled and recovered>.*

*Duration: round 1 <m>m, round 2 <m>m (<total>m total).*

*Non-blocker cap exceeded: <extra rounds after 0 blockers and/or follow-ups fixed outside cap>.*

*Record: <the record folder's path>.*
```

After the lines, list every finding with its commit, open fix or reason, a `Pictures:` line and "A reviewer held", as [references/record.md](references/record.md#the-review-section) says.

In T3, once the gate ends (every reviewer reported or stopped, the wake deleted), settle every finished or cancelled reviewer thread you started, passing `threadId` explicitly on every call, and list any you couldn't in your handoff or reply ([references/launching.md](references/launching.md#in-t3)).

## When the user asks for a review

Run the same gate, with its record. If they asked only for a review, show the blockers, follow-ups and pre-existing findings and await their answer before changing code.
