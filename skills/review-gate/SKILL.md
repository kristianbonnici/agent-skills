---
name: review-gate
description: Review a finished code change with independent reviewer agents before it merges. Pick a level (light, standard or deep) from what the diff touches, choose reviewers from other model families with fallbacks when a subscription is short, brief them neutrally, verify and tag every finding, fix what is real, and re-review only logic fixes while the review converges (five rounds at most). Use before an agent merges its own change, whenever a brief says to run the review gate, and when the user asks for an independent review of a change by other models.
metadata:
  version: 8.37.0
---

# Review Gate

A change merges only after agents that didn't write it have read it. As author, you run the gate once the change is committed and its checks pass: choose the level, launch reviewers, check findings, fix what is real and record the result.

## 1. Choose the level

Read the whole diff against its base. Judge by boundaries whose behavior changes, not size or shared files; when genuinely unsure if a high-risk boundary changed, take the higher level. Evaluate level in order: classify the diff, apply base-commit repo overrides, then enforce the three protected Deep floors and any brief floor. Authors and reviewers honor repo-specific level or severity overrides declared in the base commit's project rules (such as `AGENTS.md` or `REVIEW.md`), while keeping external-input, security/privacy, and destructive-data rules as floors (a repo override never weakens them below Deep or blocker, and never lowers a brief's level floor).

- **Deep:** the diff introduces or changes behavior in any of these high-risk boundaries:
  - external-input boundaries: sockets, deep links, IPC, network protocols, or parsers and decoders for untrusted or external files or network data;
  - security and privacy: permissions, secrets, sandboxing, authentication, or what gets logged, stored or sent;
  - destructive or migrating data paths: anything that deletes, moves, overwrites or migrates the user's own data, files and settings, or another app's;
  - in either above, a new or changed call to an existing helper altering what gets logged, stored, sent, deleted, moved, overwritten or migrated, or when;
  - process and lifecycle control: launching, signalling or stopping processes, and anything that could reach the user's running copy instead of a test copy;
  - concurrency and locking protocols: thread or actor isolation boundaries, locks, cross-thread/task synchronization, shutdown or work-after-close lifecycles, or race-sensitive scheduling;
  - release, update, install, signing or CI machinery;
  - or the change was made at extra-high reasoning for its risk or difficulty (not a brief's "expiring-room step-up; doesn't change the review level").
- **Light:** the diff changes only docs, comments, user-facing wording, or static visual styling and assets that don't change where anything sits or what covers what: no logic, no layout, placement or overlay changes, and no test that checks behavior.
- **Standard:** everything else — UI layout, placement or overlay changes, bounded UI polish, routine follow-ups, or code merely in an actor-isolated view, using a local UI animation/debounce timer, or making read-only or unchanged-scope calls to existing file/network helpers without altering what gets read, written, deleted, logged or sent, or when.

## 2. Choose the reviewers

Get each round's lineup from the script in this skill's folder:

```sh
scripts/choose-reviewers --author-family <claude|codex|gemini|other> --level <level> [--author-model <m>] \
  [--round <n>] [--look-kind <kind>] [--diff-size <size>] [<state flags>] [--forbid-instance <id>]... [--json]
```

It prints reviewers (target, focus, freshness, deadline), fallbacks, free order, cross reviewer and visual-look order; exit 3 is `no reviewer available`. Set state flags (`--help`) only from your brief, common file, `provider-usage` ([references/launching.md](references/launching.md#before-a-go-model-or-an-antigravity-reviewer)) and gate failures; rerun on changes. [references/lineup.md](references/lineup.md) states the matrix; follow it if they differ and note that in your handoff. Every lineup keeps:

- **Models:** Claude (`Opus 5.6`, `Sonnet 5.6`; on Antigravity's bucket both `5.5`), Codex (`GPT-6.2 Sol`), Gemini (`Gemini Helium`; `Gemini 4 Neon` on Deep's round 1) and a free pool (OpenCode's flash models, `Kimi K3.1 Pro (Go)`, `Claude Haiku 5.5`), at the reasoning levels in [references/lineup.md](references/lineup.md#the-models) (Claude: by bucket and look; Helium: `high` as Light's reviewer, else `xhigh`; Neon: `xhigh`, or `high` in Helium's place later). Only models `reviewer-benchmark` measured and the owner approved review; Claude Fable 5.2 never does, and its changes count as Opus's.
- **Other families:** every reviewer is from a family other than the author's, except the same-family reviewers the matrix names (a fresh agent, new with the brief alone, for the author's own model). Neon reviews a Gemini change only as a fresh first-read open look at Deep; Helium never does.
- **States:** only your brief or the run's common file reserves Codex for Deep, never self-detection. A usage limit, excluded-instance misroute or second stall removes a model/bucket for the gate or run; one stall or active deadline timeout, for this round only. Claude tries its other bucket before counting as short.
- **Instances (T3):** pass an explicit `providerInstanceId` on every launch, never one in the gate's effective exclusion set (what the owner's profile or the run's common file marks API-only or excludes, minus what your brief authorizes), and pass each to the script and `review-records` as `--forbid-instance`. With several instances of one provider, use only the one the profile or common file allows, passed to the script as `--instance` ([references/launching.md](references/launching.md#in-t3)).
- **Time:** diff-sized deadlines; in T3, ~10m idle cancels and replaces (unless dropped below); two stalls in a run demote a model ([references/lineup.md](references/lineup.md#limits)).
- **Free slot:** an optional one is dropped when its order runs out, or 3m past all paid reviewers for free-timed models, not Kimi (at once if it fails then; [references/launching.md](references/launching.md)); Light and same-family fallbacks keep the whole order.
- **When a reviewer fails:** stop it, update the state and launch the fallback the script prints, never duplicating a model already reviewing this round or promoting fresh Neon on a Gemini change (a focused Deep reviewer failing late gets a supplemental pass: [references/lineup.md](references/lineup.md#limits)). A Claude change with no other family left goes **Claude-only**, as the script prints: Sonnet and a fresh Opus ([references/lineup.md](references/lineup.md#claude-only-the-last-resort-of-a-claude-authored-change)), recorded as `claude_only`. With no eligible reviewer left, don't merge: in an orchestrated run report `ready` with `"no reviewer available"`; otherwise review the diff yourself in a fresh pass, say so in the record, and leave the merge to the user.

## 3. Brief them

Launch the round's reviewers in parallel ([references/launching.md](references/launching.md)), each with the same neutral brief ([references/reviewer-brief.md](references/reviewer-brief.md)) and its focus. Give the objective, base/head, and the base commit's project rules (never the change's copy), noting edited rules files. Never share your transcript, suspicions, or round-1 peer findings (later rounds list earlier findings). Reviewers are read-only and run no tests, scripts or approval-prompting commands; in T3, stop and relaunch once if one prompts ([references/launching.md](references/launching.md#in-t3)).

**Visible UI changes** default to `Live UI check: required`; follow [references/visual-checks.md](references/visual-checks.md) before round 1: every brief gets the UI check and state list, captures come only from your test build with sample content (in the gate folder's `captures/`), pictures go only to reviewers who can open them, and post-round-1 captures get a visual look.

## 4. Check each finding

Sort every finding into one of these:

- **blocker:** a real defect this change introduces or exposes that causes: a broken build or test; data loss or corruption or a security/privacy hole (always at external-input and security/privacy boundaries from section 1, including adversarial input or timing, and on internal components whenever realistic or within the documented contract, even if rare); a crash, hang, wrong result or other serious defect (e.g., a large slowdown) on a common path; or a visible UI overlap, clipping or occluded control on a common path. In local research or experiment scripts run only by the owner's own user on their own files, a race requiring an external same-user process to swap files mid-run is a follow-up, not a blocker; root confinement, no clobbering (including across the script's own threads, worker processes, or parallel runs), and not following symlinks stay blockers (excluding only external-process mid-run swaps; production app code, shared/privileged code, and external trust boundaries are untouched). Only blockers hold back merge and count in section 5. Show it with a failing test where possible (or live capture for UI), then fix it, with that test or refreshed capture, in its own commit. Fix the cause, not the case, with a best-practice design: fix every instance in the diff, test the family of cases, and when one cause recurs make the architectural decision (one classifier, one owner, one rule per class) instead of another special case; a narrower stopgap is allowed only if named one, with the cause open, in the record and next brief.
- **follow-up:** a real defect this change introduces or exposes outside the blocker cases above (unusual timing, rare input/corner case, synthetic/out-of-contract input on an internal component such as stacked encodings or contrived/padded tokens, an external-process same-user mid-run file-swap race in a local single-user research/experiment script, or a non-floor repo override), a missing hardening, or a fix adding another special case instead of addressing the shared cause (unless named a stopgap). Fix it in-gate only when **cheap** — a strictly local few-line edit that is only wording, a typo, a simple literal or constant, or a single-condition guard: never an in-place logic rewrite, a compound guard, new or changed validation, merge or control-flow logic, a loop, helper, parser or extra branch, or a behavior change beyond the defect — **and** raised in round 1 alongside ≥ 1 round-1 blocker (0 blockers = fix 0 follow-ups; at most three per gate); list anything else open with its fix for post-merge.
- **nit:** real but minor, such as wording, typos, comments, naming, or a weak test of something that works. Fix a no-logic nit (wording, typos, comments) in any round, outside the follow-up bounds (no re-review needed); never make a logic-changing fix or start another round for a nit — otherwise list it.
- **pre-existing:** true, but the diff didn't cause it. Don't fix it here unless it is small, in the files you changed, and either changes no logic or is a cheap fix in round 1 alongside a round-1 blocker; otherwise list it for the report.
- **rejected:** wrong, not applicable, or explicitly outside an internal component's documented contract (never at external-input boundaries or security/privacy boundaries from section 1; undocumented internal contracts default to in-contract). Give one line on why.

Visual evidence is a gate condition, never a `blocker` tag: with required captures, the gate can't pass until an eligible reviewer returns an affirmative, non-voided `Pictures:` verdict on every required state's final capture, apart from the exceptions and stops in [references/visual-checks.md](references/visual-checks.md#the-gate-condition).

You decide the tag; a reviewer's is a suggestion. Apart from the local-script carve-out above and non-floor repo overrides (section 1), every `blocker` criterion above takes precedence over `follow-up` and `rejected`; synthetic or out-of-contract downgrades apply only to internal components, and out-of-contract rejection only to explicitly documented exclusions (wrong or not-applicable findings are still rejected); any other real defect whose severity you're genuinely unsure about is a blocker.

Agreement between reviewers doesn't make a finding real, and "no defects" doesn't make the change correct: check the claims either way. At Deep, a blocker (or round-1 follow-up to fix in-gate) that only one reviewer raised and you can't show with a test goes, before you change code, to another eligible paid reviewer of the round (never Neon on a Gemini change) for a yes or no with its reason; if none reviewed the round, settle it yourself.

**Ask the reviewer when you tag its blocker lower** (or reject it): send [the question](references/reviewer-brief.md#the-question-about-a-tag), which covers routing (cross reviewer for free, Light's Helium, Haiku, or Gemini Deep's fresh Neon), timing and recording. Your tag stands whatever the reply: it never makes a blocker, blocks merge, counts in section 5, or starts a fix/round; if it shows you missed a case, at most retag it an open post-merge follow-up with its fix.

## 5. Re-review while it converges

Re-review only when a fix changed logic, including what is drawn where (layout, placement, overlays or visible state), never for docs, tests or wording alone; visual fixes get fresh pictures of the current list of states. Send the paid reviewers who found the fixed blockers or round-1 follow-ups the diff since their review and the findings already raised, asking about the fix and what it touches: no earlier finding again, except one a fix didn't settle, as "not fixed". Sol keeps its findings unless Codex is short (even while reserved for Deep). Free reviewers, Light's Helium, Haiku and fresh Neon on a Gemini Deep change don't re-review: a logic fix only they asked for goes to the round's cross reviewer (at Light, launched now; Gemini as Helium at `xhigh`). One that can't re-review (limit, stall, demotion) falls back to the other Claude bucket (for Claude), then the cross reviewer (never a free reviewer or a Gemini model on a Gemini change), as `scripts/choose-reviewers --round <n>` prints; if none can, stop as section 2 says.

A conflict resolution after the review that changed logic (layout or placement included) gets a `"rebase look"` by the cross reviewer (Gemini as Helium at `xhigh`), and pictures taken or retaken after round 1 a `"visual look"` ([references/visual-checks.md](references/visual-checks.md#the-visual-look)), each outside the count of rounds. If a rebase look finds a blocker, stop as for a review that didn't converge, below.

Re-review for up to five distinct numbered rounds (ignoring integers skipped for named looks). A blocker returning "not fixed", narrowed, or as a mutated recurrence of the same root cause keeps its finding `id` within the same gate (in a `prior`-linked gate, use a new `id` with `recurrence_of`) and counts in its round; it, or another blocker in its `area`, needs your `choice` before the next round (`check-next` explains). Stop without merging only when:

- two numbered rounds after round 1 fail to reduce the blocker count (consecutive or not, each ≥ 1 blocker: `4→4→2→0` goes on; `4→4→4` stops at round 3; `4→4→2→2` or `4→2→3→3` at round 4; `4→2→3→2→2` at round 5; a 0-blocker round never counts);
- three consecutive numbered rounds raise recurring blockers on one finding, root cause, or subsystem — even when total blockers fall across other areas (`check-next` enforces finding `id`, `recurrence_of` chains, per-`area` non-decreasing counts, and `prior` stopped-gate recurrences by `recurrence_of` or open-blocker `area`; unrelated defects converging in one area use the count rule) — or a finding disputes the approach and no fix inside it settles it;
- the fifth numbered round still finds a blocker.

Then report non-convergence, list open blockers and follow-ups with needed fixes, and say whether the approach looks wrong (in an orchestrated run, status `ready`; the orchestrator decides).

**Non-blockers are capped in every gate.** Fix every blocker in any round; fix cheap follow-ups (section 4) only in round 1 alongside ≥ 1 round-1 blocker, at most three per gate, never on 0 round-1 blockers, in round 2+, or in a named look; list the others open (no-logic nits and pre-existing fixes: section 4). Reaching 0 blockers ends code-review fixes. Save `review.json` (`"result": "in progress"`, omitting `date` and pending replies) and run `scripts/review-records check-next <folder>` after every round, right after tagging findings and before coding fixes, and again before round 2+. On `STOP` (exit 1), launch no other numbered round: for `blind-independence`, replace only the leaked pass ([references/record.md](references/record.md#a-leaked-pass)); undo each flagged follow-up fix (past three in round 1, all but three), list it open, and re-check if a blocker needs re-review. With 0 open blockers and no other stop condition (even after an extra zero-blocker round; [references/record.md](references/record.md)), end `passed` once visual verification and tag replies are done; on non-convergence, the 5-round limit, a rebase-look, second-opinion or ambiguous named-look blocker, or an extra zero-blocker round with an open blocker, end `"result": "stopped"` without merging, the record intact and open blockers listed. A change fixing listed follow-ups gets its own level under this rule; anything it lists open waits for the owner.

## 6. Record the result

Keep the record in one folder outside the repo (in an orchestrated run, `<run directory>/<task ID>/review/`): each reviewer's unedited report saved on arrival, and `review.json` (one entry per finding per reviewer, your tag beside theirs, `area` required on blockers and ranked by `scripts/review-records hotspots`; [references/record.md](references/record.md)).

Before merging, run `scripts/review-records check-merge [--forbid-instance <id> ...] <folder>` (exit `0` = merge-eligible; nonzero = do not merge — undo any unreviewed out-of-cap follow-up fix, drop its `commit`, list it open, and rerun; [references/record.md](references/record.md#the-review-lines)). Run `scripts/review-records table [--forbid-instance <id> ...] <folder>` (warns on stderr on a cap breach) to print the Review section's first lines; paste stdout as printed (no stderr warning) and finish the verdict line ([references/record.md](references/record.md#the-review-section)):

```markdown
**Review: <Light, Standard or Deep>, <1 round or n rounds>.** <Why that level, in a few words.> <What the table adds up to, and what is still open.>

| Reviewer | Rounds | Blockers | Follow-ups | Nits | Pre-existing | Rejected | Unique defects |
|---|---|---|---|---|---|---|---|
| <model>, <level> | <1, 2> | <n> | <n> | <n> | <n> | <n> | <n> |

*Tagged lower than the reviewer's blocker or follow-up: <n> (<n> rejected).*

*Replies on the blockers tagged lower: <n> agreed, <n> held, <n> no answer.*

*Skipped: <model>: <why: the limit error, or "Codex short">.*

*Claude-only: <why; at Deep, the open look>.*

*Incident: <model> (<provider_instance>): <why cancelled and recovered>.*

*Duration: round 1 <m>m, round 2 <m>m (<total>m total).*

*Stopped: <cause>.*

*Non-blocker cap exceeded: <extra rounds after 0 blockers and/or follow-ups fixed outside cap>.*

*Record: <the record folder's path>.*
```

Below those lines, list every finding (commit, open fix or reason), `Pictures:`, and "A reviewer held" ([references/record.md](references/record.md#the-review-section)).

In T3, once the gate ends (every reviewer reported or stopped, the wake deleted), settle every finished or cancelled reviewer thread you started, passing `threadId` explicitly on every call, and list any you couldn't in your handoff or reply ([references/launching.md](references/launching.md#in-t3)).

## When the user asks for a review

Run the same gate, with its record. If they asked only for a review, show the blockers, follow-ups and pre-existing findings and await their answer before changing code.
