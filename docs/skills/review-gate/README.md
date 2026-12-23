# review-gate

An agent's change merges only after agents that didn't write it have read it. The agent that made the
change runs the gate itself: it picks a level from what the diff touches, launches reviewers of other
model families, checks every finding, fixes what is real and records the result in a fixed format.
The long-horizon orchestrator runs it in every task; a person can also ask for it directly.

Version and history: [CHANGELOG.md](CHANGELOG.md). Why it works this way: [evidence.md](evidence.md).

## The flow

```mermaid
flowchart TD
  start([Change committed, its checks pass]) --> level{What does the diff touch?}
  level -->|"only docs, wording,<br/>static styling/assets"| light["Light<br/>Gemini: Sonnet (high) while Claude has room,<br/>else one free reviewer, else Sol<br/>Others: Helium (high) while Gemini 5h &lt; ~85%,<br/>else one free reviewer, else cross reviewer"]
  level -->|"ordinary code, UI layout/overlays,<br/>bounded polish &amp; routine follow-ups"| standard["Standard<br/>Claude/free: Sol + Helium (xhigh)<br/>(Codex reserved for Deep on Claude: Helium + free)<br/>Codex: Sonnet + Helium (xhigh)<br/>Gemini: Sol + Sonnet (no Helium or Neon)"]
  level -->|"changes behavior in outside input, security,<br/>destructive data, processes, concurrency,<br/>release machinery, or a task given<br/>xhigh for its risk or difficulty"| deep["Deep<br/>Claude/free: Sol + Opus + Neon<br/>Codex: Opus + Sonnet + Neon<br/>Gemini: Sol + Opus + fresh Neon (open look)"]
  standard -.->|Codex or Claude short| sub["Fallback cross-family pair + free<br/>(no Helium or Neon for Gemini Standard;<br/>no independent reviewer left -&gt; Claude-only<br/>on a Claude change, else stop)"]
  light & standard & sub & deep --> sort["Check every finding:<br/>blocker · follow-up · nit · pre-existing · rejected"]
  sort -->|"deep: a blocker or R1 in-gate follow-up<br/>only one raised, not shown by a test"| second["Other eligible paid reviewer:<br/>yes or no (never Neon on Gemini)"]
  second --> sort
  sort -->|"the author rejects a reviewer's blocker,<br/>or tags it lower"| reply["That reviewer:<br/>agree or hold?"]
  reply -->|"recorded; the author's tag stands"| sort
  sort -->|"a fix changed logic<br/>or what is drawn where;<br/>check-next returns OK, with a choice<br/>for each blocker that came back"| rereview["Re-review the fix's diff<br/>(+ fresh captures for UI fixes),<br/>paid reviewers (Gemini: Helium xhigh),<br/>no repeated findings"]
  rebase["Rebase logic conflict<br/>or post-R1 visual captures"] --> look["One named look, outside the rounds:<br/>rebase look (cross reviewer)<br/>or visual look"]
  look -->|"a rebase look finds a blocker"| stop
  look --> sort
  rereview -->|"2 non-decreasing rounds, 3 rounds on same<br/>finding/subsystem, approach in dispute, or R5 blocker"| stop([Stop: report not converging,<br/>don't merge])
  rereview --> sort
  sort -->|"no blocker left &amp; gate checks met;<br/>R1 follow-ups fixed or listed;<br/>R2+ follow-ups listed (no-logic nits ok)"| record([Save the record: the reports and review.json.<br/>Print the Review section's first lines from it,<br/>go to the merge gate])
```

## Who reviews

`skills/review-gate/scripts/choose-reviewers` prints each round's lineup from the author's family, the level, the round and what has room (8.24.0): the reviewers with their T3 targets, focus and deadlines, each paid reviewer's fallbacks, the free order, the cross reviewer and the visual look's order. The table below and `references/lineup.md` say the same in words.

| Level | Round 1 | Later rounds |
|---|---|---|
| Light | Gemini changes: Sonnet (`high`) while a Claude bucket has room, else one free reviewer, else Sol (`no reviewer available` if Codex is also short). Others: Gemini Helium (`high`) while `gemini_models_five_hour` is under ~85%, else one free reviewer, else the cross reviewer (`Sonnet` for Codex, or Gemini if Claude is short; `Sol` for Claude/free, or under Codex short: other Claude model for Claude, `Sonnet` for free, or Gemini for either if Claude is also short; a Gemini cross reviewer is Helium at `xhigh`, but Neon at `xhigh` where Light's chain reaches it after Helium failed). | `Sonnet` on Gemini Light (when it reviewed), or the cross reviewer, only after a logic fix |
| Standard | Claude/free: Sol + Helium (`xhigh`); under Codex reserved-for-Deep, Claude drops Sol to Helium + one free (or Sol + free if Gemini can't review). Codex: Sonnet + Helium. Gemini: Sol + Sonnet (strictly cross-family, no Helium or Neon). Helium limited: Neon (`xhigh`) in its place. Fallbacks cover Codex short, Claude short, and Gemini unavailable (stopping if no eligible reviewer remains). | the paid reviewer who found the fixed finding (Sol stays on its findings even when reserved for Deep; the Gemini one is Helium at `xhigh`, 20/25/35m, or Neon at `high`, 15/20/25m, in its place), or the cross reviewer for a fix only Light's Helium, a free reviewer or Haiku asked for |
| Deep | Claude/free: Sol (logic/security/failure paths) + Opus (tests/docs/UX/project rules; always fresh) + Neon (open look). Codex: Opus + Sonnet + Neon (with Claude short: Neon + fresh Sol + free when tests/docs/UX/rules are touched and Codex isn't short, else Neon full diff + free). Gemini: Sol + Opus + fresh Neon (`xhigh`, first-read open look ONLY). Three-paid Deep rounds (including Codex-short Gemini Deep with fresh Neon) run without a 4th free slot; whenever Deep drops below 3 paid reviewers (2-paid Codex-short/Claude-short fallbacks, or any Deep round where Neon can't review or drops out as the open look), it adds one free reviewer if one answers unless one is reviewing already (giving Sol the full diff when Claude is short, never Neon on Gemini's focused roles, re-reviews, tag questions, or second opinions; stopping if no eligible reviewer remains). | the eligible paid reviewers who found the fixed findings (Helium at `xhigh` re-reviews Neon's, as on round 2+ and rebase looks at every level, or Neon at `high` while Helium is limited; logic fixes raised only by fresh Neon on Gemini Deep route to the cross reviewer) |

- **Paid reviewers:** Codex's GPT-6.2 Sol at `medium` reasoning, Claude Opus 5.6 at `high` on first reads of the whole diff (`xhigh` on later and visual looks and in the Claude-only pair) and Sonnet 5.6 at `xhigh` (`high` at Light and on later looks) on `claudeAgent`, or Opus 5.5 and Sonnet 5.5 at `high` on Antigravity's separate `claude_and_gpt_models` bucket while its 5-hour and weekly windows are under ~80%, and the Gemini reviewers (from 8.31.0 `Gemini Helium` at `xhigh` on Standard, Light's cross reviewer and every round 2+ re-review, scoped fix-up look, rebase look and standalone tag-question reply; `Gemini 4 Neon` at `xhigh` on Deep's round 1, its whole-diff fresh looks, visual looks and second opinions, and in Helium's place while Helium is limited, at `high` on later looks).
  Sol replaced GPT-6.1 Terra in 8.0.0: on the benchmark it found 61 of the 144 defects known before its run
  and 17 of 20 blockers, where Terra found 42 and 9, and none of its findings were false
  ([evidence.md](evidence.md#gpt-62-sol-at-medium-2026-11-18)).
- **Antigravity's Claude bucket, explicit `providerInstanceId`, and "Claude is short":** Opus and Sonnet fail over between `claudeAgent` (5.6 from 8.35.0; [evidence.md](evidence.md#claude-56-reviewers-on-claudeagent-2026-12-22)) and Antigravity's `claude_and_gpt_models` bucket (still 5.5; `interactionMode: "plan"`, `thought_level: "high"` in T3), and `choose-reviewers` names the model each fallback launches. Whenever launching a Claude reviewer (or any reviewer on a host with multiple instances for a provider), the gate always passes an explicit `providerInstanceId` from the owner's profile or run common file and refuses any API-only or excluded instance unless explicitly allowed by the brief (`review-records table --forbid-instance <id>` and `excluded_instances` catch violations in `review.json`). Claude counts as short only when both buckets are limited or unavailable; explicit fallbacks then cover every author family and level, excluding Claude Haiku 5.5 from the free order (Haiku is also excluded whenever `claudeAgent` is short, since Antigravity has no Haiku) ([evidence.md](evidence.md#plain-gemini-4-neon-at-xhigh-gemini-authored-changes-and-bucket-balance-2026-11-22)).
- **Claude-only (from 8.36.0):** a Claude-authored change that would otherwise get `no reviewer available`, with Codex, Gemini and the free order out and a Claude bucket open, is reviewed by Sonnet and a fresh Opus: both on the full diff at Standard, Sonnet on logic and Opus on tests at Deep. Light ends on the other Claude model as before. The record says `"claude_only": true`, `check-merge` checks that `skipped` explains it, and a Deep change lists a look by another family before release as open ([evidence.md](evidence.md#claude-alone-as-the-last-resort-of-a-claude-change-2026-12-23)).
- **At Deep, a Claude change's Claude reviewer is Opus,** whichever Claude model wrote it: for Opus's own
  change, Opus as a new agent with the brief alone. On the benchmark Opus found 10.5 of the 20 blockers
  and Sonnet 5, and Terra with Opus found 69 defects and 14 blockers where Terra with Sonnet found 63 and
  11 ([evidence.md](evidence.md#opus-as-deeps-claude-reviewer-2026-11-18)). Sonnet stays the cross reviewer
  of a change Codex wrote (and Light's reviewer on Gemini changes), Opus's partner at Deep on Codex changes and Codex-short Gemini changes, and the Claude substitute for Opus's
  change when Codex is short and Gemini can't review.
- **Codex soft-reserve ("Codex is reserved for Deep") and "Codex is short":** an orchestrator or brief can reserve Codex for Deep reviews (before the hard "Codex is short" cutoff, never self-detected per task so parallel gates don't race). Standard reviews of Claude changes then drop Sol for Helium (`xhigh`) + one free (keeping Sol if Gemini can't review), while Deep reviews, Gemini/Codex/free changes, Light fallbacks, and Sol re-reviews keep Sol until Codex is short. When Codex is short, Gemini takes Sol's place on Claude changes — Helium at Standard, Neon at Deep (while Gemini changes run Opus + Sonnet + free at Standard, and Opus + Sonnet + fresh Neon at Deep — adding one free if Neon can't review or drops out, as for any Deep open look).
- **Free reviewers** (OpenCode's DeepSeek V4.1 Flash and GLM-5.3 Flash, at their `max` variant from 8.13.0) run on OpenCode's free tier,
  which shares one limit for the whole computer with the tasks' research helpers, and then on the owner's
  flat-rate OpenCode Go plan. So they review first rounds only, and only where they help most for least:
  alone on light changes when Helium or Sonnet can't review, in Gemini's or Sol's place on standard ones, and in place of a short or unavailable paid family on standard and 2-paid deep fallbacks (from 8.20.0, 3-paid deep rounds run without a 4th free slot; [evidence.md](evidence.md#retiring-the-4th-free-slot-on-3-paid-deep-and-scoping-rare-input-data-loss-blockers-2026-12-07-l-3mgs-l-2tlu)). A limited one moves from the free tier to Go (unless Go's windows are past about 85%), and when neither answers, Claude Haiku 5.5 comes last at standard and deep (excluded when Claude is short, or for a Claude change while Codex is short); at light
  the cross reviewer takes its place. On **any Codex-short Standard or Deep round** (while Codex is short, or for a free reviewer launched after a single Sol stall/timeout — never at Light and never when Codex is neither short nor out for this round after a Sol stall or timeout, including `Codex is reserved for Deep`), **`Kimi K3.1 Pro` (Go, `high`, paid diff-sized deadline, no command cap)** leads the free order first when `provider-usage --only opencode_go` confirms all Go windows are under 85% (on Set 1.7 Kimi caught 11.5/27 blockers with a Codex-like profile and added +17/+4 over `Opus + Sonnet`; widened beyond Claude-only rounds in 8.15.0 by owner operational rule `L-XYGY`). When Kimi can't review, Claude-only Codex-short rounds keep `free GLM, free DeepSeek, Go GLM, Go DeepSeek` (DeepSeek correlates $r=0.51$ with Sonnet vs GLM's $r=0.12$; [evidence.md](evidence.md#pairwise-correlation-and-team-complementarity-2026-11-29)), while other Codex-short Standard/Deep rounds use `free DeepSeek, free GLM, Go DeepSeek, Go GLM`, with `Haiku` last where eligible. From 8.23.0 (`L-WEMZ`), a free slot that may be dropped stops refilling once every paid reviewer of the round has reported: a free model that then fails in any way (limited, stalled, slow, past its deadline or unavailable) goes under `skipped` and the slot is dropped, while Light and same-family fallbacks keep the whole order ([evidence.md](evidence.md#round-1-follow-up-limit-optional-free-slots-expiring-room-xhigh-and-captures-2026-12-08)). Every reviewer — paid or free — gets a **diff-sized round deadline** (Small: 20 min paid/Helium `xhigh`/Kimi, 25 min Neon `xhigh`, 15 min Neon `high` in Helium's place on R2+/rebase, 15 min other free/Light's Helium `high`/Haiku; Medium: 25 / 30 / 20 / 15 min; Large: 35 / 40 / 25 / 20 min) and in T3 a **10-minute inactivity stall check** checked every wait return and 5-minute wake (cancelling immediately on ~10 minutes with no new thread activity and launching its stand-in; a model/bucket that hits two inactivity stalls in a run — 10-minute no-activity or 0-activity at the 5-minute pace check — is demoted for the rest of it). Free flash, Light's Helium (`high`), and Haiku also keep their 5-minute slow-provider pace check and brief time/command cap (12 min / ~20 commands on Small/Medium diffs, 15 min / ~25 commands on Large).
- **Neon (`Gemini 4 Neon`, `xhigh` on round 1 / `high` on round 2+) replaced Orchestrator (Neon) in 8.6.0:** direct inspection of 53 read-only Orchestrator (Neon) review databases showed 0 calls to its faster worker model, making it identical to plain `gemini-4-neon` at `xhigh` during code reviews (in 8.7.0 the owner accepted this 0-worker-call evidence as showing the 16-change Orchestrator (Neon) benchmark results carry over with no separate re-run needed; [evidence.md](evidence.md#plain-gemini-4-neon-at-xhigh-gemini-authored-changes-and-bucket-balance-2026-11-22)). In 8.5.0 Orchestrator (Neon) found 62% of 194 known defects and 23 of 27 blockers on the benchmark's 16 past changes, the most of any model, with 2.4% false findings ([evidence.md](evidence.md#orchestrator-neon-as-a-reviewer-2026-11-21)). On Gemini-authored changes, fresh Neon (`xhigh`) joins only at Deep for an open look (never Light, Standard, cross review, focused Deep roles, or second opinions). From 8.16.0, Neon stayed `xhigh` on first full-diff reviews (round 1 and whole-diff fresh looks), visual looks, and Deep second opinions, and stepped down to `high` (15 / 20 / 25 minutes; 10 minutes for standalone tag-question replies) on round 2+ incremental re-reviews, rebase looks, and standalone tag-question replies ([evidence.md](evidence.md#operational-lessons-of-2026-12-05-l-pnd3-l-wudl-l-jftz)); from 8.31.0 Neon keeps only Deep's round 1 (and its whole-diff looks, visual looks and second opinions), and fills Helium's places only while Helium is limited.
- **Gemini Helium replaced Gemini 4 Hydrogen in 8.31.0** (owner-approved after `reviewer-benchmark` Set 1.12). At `high` it is Light's reviewer for non-Gemini changes while `gemini_models_five_hour` is under about 85%: 41.6% recall and 13.5 of 28 blockers at 2.6 minutes a review, where Hydrogen found 25.8% and 6 of 28 at 4.4. At `xhigh` it takes Neon's place on Standard and on every round 2+ re-review, scoped fix-up look, rebase look and tag reply (53.2% recall and 16.5 of 28 blockers at 4.4 minutes, against Neon's 45.9% and 18.5 at 9.8), while Neon at `xhigh` keeps Deep's round 1 for its 0% false share and higher blocker recall ([evidence.md](evidence.md#gemini-helium-replaces-hydrogen-and-takes-neons-standard-and-later-looks-2026-12-18-l-nalz)). Plain Gemini 4 Neon at `high` (which found 50% on full-diff discovery) reviews only in Helium's place on later looks, and all other unbenchmarked Gemini models remain excluded.
- **Non-blocker cap:** across every gate (from 8.16.0), blockers are fixed in any round, and cheap follow-ups are fixed only in round 1 alongside at least one round-1 blocker (`0 blockers = fix 0 follow-ups`) — never once round 1 returned 0 blockers, and never from round 2 onward or in a named look. Once blockers hit 0 (or from round 2 onward or in a named look), remaining follow-ups are listed cleanly for post-merge instead of fixed in-gate (no-logic nits stay cheap and need no re-review), and the gate passes once any remaining gate conditions (such as required visual verification) are met. From 8.18.0 (`L-DW4J`), `scripts/review-records check-next <folder>` enforces this mechanically before launching round 2+ (printing `OK` or `STOP`; from 8.36.0 it runs after every round and also stops on a blind-independence leak, `L-8FFH`), and `table`/`totals` surface non-fatal cap-exceeded diagnostics on `8.16.0+` records (from 8.25.0, `table` also emits a `warning: non-blocker cap exceeded: ...` line on `stderr` while keeping exit 0 so 0-blocker round-1 follow-up fixes don't slip past unnoticed; [evidence.md](evidence.md#mechanical-non-blocker-cap-check-2026-12-05-l-dw4j)). From 8.19.0 (`L-Z8BF`), non-convergence stops on any two non-decreasing numbered rounds after round 1 (consecutive or sawtooth, each ≥ 1 blocker) or three consecutive rounds raising blockers in the same component/subsystem or cause without approaching zero; 8.21.0 (`L-KAJ2`) tightened that second branch to stop on three consecutive numbered rounds raising recurring blockers on the same finding, root cause, or persisting subsystem/component issue even when total blockers fall across other areas (while unrelated converging defects in a single-component diff still follow the count rule, and same-finding-ID 3-consecutive-round recurrence is enforced mechanically in `check-next`; [evidence.md](evidence.md#per-pass-reviewer-durations-and-3-round-same-finding-stop-2026-12-07-l-kaj2)). From 8.22.0, "cheap" means a strictly local few-line edit (wording, a constant or typo, a single-line guard) that adds no helper, parser, branch or code path beyond that guard and no behavior change beyond the defect; a broader follow-up stays listed open even in round 1, and a pre-existing fix in round 1 follows the same bound; `check-next` checks only when a follow-up was fixed, never its size, which stays the author's judgment ([evidence.md](evidence.md#bounding-cheap-round-1-follow-up-fixes-2026-12-08)). From 8.23.0 (`L-5BJV`), cheap is a closed list (wording, a typo, a simple literal or constant, or a single-condition guard; never an in-place logic rewrite, a compound guard, new or changed validation, merge or control-flow logic, a loop, helper, parser or extra branch), no-logic nits stay fixable in any round outside that bound, and round 1 fixes at most three distinct follow-ups per gate: `check-next` stops on a fourth ("undo all but 3 and list the undone ones open"), `table` lists them and `totals` sums the fixes past 3 on `8.23.0+` records ([evidence.md](evidence.md#round-1-follow-up-limit-optional-free-slots-expiring-room-xhigh-and-captures-2026-12-08)). From 8.25.0 (`L-P37H`, clarified in 8.26.0), in local single-user research or experiment scripts run only by the owner's own user on their own files, a race that requires another process of the same user to swap files mid-run is a `follow-up`, not a `blocker`, while root confinement, no clobbering, and not following symlinks stay blockers for the script's own single-process sequential logic (without another same-user process swapping files mid-run), and production app code, shared or privileged code, and external trust boundaries are untouched ([evidence.md](evidence.md#local-single-user-script-race-carve-out-and-0-blocker-follow-up-cap-visibility-2026-12-09-l-p37h)). From 8.26.0 (`L-SDM4`), authors and reviewers honor repo-specific level and severity overrides declared in the base commit's project rules (such as `AGENTS.md` or `REVIEW.md`), while keeping external-input, security/privacy, and destructive-data rules as floors (never weakened below Deep or blocker, and never lowering a brief's level floor; [evidence.md](evidence.md#repo-specific-level-and-severity-overrides-and-local-script-sequential-scope-2026-12-10-l-sdm4)).
- **The trial is over.** Four cheap models each added one extra review in round 1 until 6.0.0. A study of 92
  gates and the benchmark settled them: Gemini 4 Hydrogen got its place (Light's alone from 8.5.0 until Helium replaced it in 8.31.0), Claude Haiku 5.5 ends the free order at
  Standard and Deep, and GPT-6 Luna and Muse Spark 1.3 Contributor got none. A new model is measured with
  the [reviewer-benchmark](../reviewer-benchmark/README.md) skill, on the same past changes as the others,
  before the owner gives it a place.

## When the author tags a blocker lower

The author decides each finding's tag, and only the author's blockers hold back a merge. That keeps a run
moving, but it leaves the author judging findings about its own change. So when the author rejects a finding
its reviewer tagged a blocker, or gives it a lower tag, the gate gives it back to that reviewer with the
author's reason and asks: agree or hold? (A free reviewer's, Light's Helium's or Haiku's goes to the round's cross reviewer.)

- **It never blocks.** The author's tag stands whatever the answer. A reply can't turn a finding into a
  blocker, hold back the merge, count toward the stop rule or start a fix or another round in that gate. If
  it convinces the author, the most that happens is that the finding is listed as an open follow-up, which
  is fixed after the merge like any other. A reviewer that doesn't answer in ten minutes is recorded as "no
  answer".
- **It is visible.** The reply goes in the record, the Review section counts the replies and lists each
  blocker a reviewer held on with both sides, and the orchestrator's report puts those under "Worth checking
  yourself".
- **Why it is only recorded:** reviewers tag high, and a reviewer asked about its own finding will often
  hold. The point is to see how often an author's reason doesn't convince the reviewer, and whether those
  findings later turn out to matter ([evidence.md](evidence.md#the-reviewers-reply-2026-11-14)).

## The record

Every gate ends with a Review section that starts with lines like these, printed from the gate's record, which later studies count:

**Review: Deep, 2 rounds.** It reads socket input. 2 blockers and 1 follow-up found, all fixed.

| Reviewer | Rounds | Blockers | Follow-ups | Nits | Pre-existing | Rejected | Unique defects |
|---|---|---|---|---|---|---|---|
| Codex GPT-6.1 Terra, high | 1, 2 | **1** | 1 | 3 | 1 | 1 | 1 |
| Claude Sonnet 5.5, high | 1 | **1** | – | 4 | – | 2 | – |
| Gemini 4 Hydrogen, high | 1 | – | – | 2 | – | 1 | – |

(The example predates 8.0.0, when Terra was the Codex reviewer.)

*Tagged lower than the reviewer's blocker or follow-up: 1 (1 rejected).*

*Replies on the blockers tagged lower: 1 agreed, 0 held, 0 no answer.*

*Skipped: Claude Opus 5.5: usage limit; DeepSeek V4.1 Flash (free): Free usage limit reached; DeepSeek V4.1 Flash (Go): no answer in its time.*

*Record: ~/.local/state/agent-skills/long-horizon-orchestrator/run/task-B/review.*

Behind those lines is a folder each gate leaves, so a study can check the author's account against what the
reviewers said ([evidence.md](evidence.md#the-record-2026-11-14)):

- **Each reviewer's report,** saved whole when it arrives.
- **`review.json`:** the level, the result, the commits reviewed, optional per-reviewer and launched-`skipped` `provider_instance` and wall-clock `minutes` (plus optional per-pass `reviewers[].round_minutes` for multi-pass reviewers), optional `round_minutes`, `excluded_instances`, and cancelled-excluded `incidents`, and one entry per finding per reviewer who
  raised it: the reviewer's tag, the author's tag, how the author checked it (a test, a run, reading the code,
  a second opinion), the commit that fixed it, a line of why wherever the author rejected it or tagged it
  lower than the reviewer did, and, where that finding was the reviewer's blocker, what the reviewer answered
  when asked.
- **Where:** a task's `review/` folder in an orchestrated run, which the orchestrator's pruning keeps;
  otherwise `~/.local/state/agent-skills/review-gate/`, so a gate run by hand leaves a record too. Never in
  the repository under review. Pictures of a visible UI change go in the record folder's `captures/`, never in a
  folder beside it (from 8.23.0, `L-947R`). The gate makes the folder with plain `mkdir` and takes the next name when
  one exists, so two gates never write into the same folder.

`scripts/review-records check-next <folder>` checks a mid-gate `"result": "in progress"` (or finalized) record before launching round 2+ — requiring `"result"` to be present, relaxing omitted `date`, uncommitted blockers, and pending replies only for `"in progress"`, and printing `OK` (exit 0) or `STOP` (exit 1) from one shared classifier (including sawtooth non-convergence, 3-consecutive-round same-finding blocker recurrence, and ordering-independent rebase/ambiguous/non-visual look stops). `scripts/review-records table <folder>` checks the finalized record and prints the verdict line's start, the table and the lines under it (including a non-fatal `*Non-blocker cap exceeded: ...*` line on stdout and a `warning: non-blocker cap exceeded: ...` line on stderr for `8.16.0+` gates that breached the cap), so nobody counts them by hand. `scripts/review-records totals` adds up every finished record (skipping `"in progress"` gates) on the computer: gates by level, result and rounds, each reviewer's findings, how often the author's tag differed from the reviewer's, and a non-blocker cap summary when any `8.16.0+` gate breached. For gates before 4.1.0 it reads the table in each task's handoff, which gives
the counts but not the reviewers' own tags. The "Record" line is how it tells the two apart: a handoff's
table with that line under it is counted from the record the line names, when that is one of this task's
records in this run or a record kept under `review-gate/`, and one without it is a gate that left no record.
If the named record is gone, can't be read or is another task's, the handoff's table counts instead. A
handoff table with no verdict line of its own (an updated table, one more look) adds to another gate and
isn't counted as one.

`scripts/review-records hotspots <folders or review.json files>` (8.24.0) ranks the `area`s findings name (an optional repository-relative path on each finding) across finished records: findings per area within a repository, blockers and follow-ups apart, and the gates, tasks and runs they came from, so a planner can name the parts of a codebase that keep producing defects.

What a gate missed isn't recorded during a run. The record names the commits it reviewed, so a study can
look in git for later fixes to the same code.
