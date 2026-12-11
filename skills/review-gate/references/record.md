# The gate's record

Every gate leaves one folder: what each reviewer said, and what you did with each finding. A later study counts from it, so it holds the reviewers' own words and tags beside yours.

## Where

- **In an orchestrated run:** `<run directory>/<your task ID>/review/`. A later gate of the same task (a later milestone, or a gate run again once a reviewer has room) goes in `review-2/`, then `review-3/`, and so on; scoped fix-up or split looks write their own `review.json` in named rework folders (`review-fix/`, `review-fixup/`, `review-split/`, with optional `-<n>` suffixes such as `review-fixup-2/`), validated via `scripts/review-records table` and optionally pointing back to the prior stopped gate via `"prior"`.
- **Otherwise:** `${XDG_STATE_HOME:-~/.local/state}/agent-skills/review-gate/<YYYYMMDD-HHMM>-<the repository's folder name>/`, named for when the gate started; if that name is taken, the same name with `-2`, then `-3`, and so on.

Make the folder yourself with plain `mkdir`, after `mkdir -p` on the folder above it, never `mkdir -p` on the folder itself. If `mkdir` fails because the folder exists, another gate has that name: try the next number in the same sequence (after `review-2/` comes `review-3/`, never `review-2-2/`) until it succeeds. Write only into a record folder this gate made.

Never inside the repository under review: the reports quote its code, and the record isn't part of the change.

## The reports

Save each reviewer's report when it arrives, whole and unedited, as `round-<n>-<reviewer>.md` (`round-1-terra.md`, `round-2-terra.md`). A supplemental pass covering an uncovered Deep focus in the same round ([lineup.md](lineup.md)) is saved as `round-<n>-<reviewer>-supplemental.md` and listed beside its first report under the same reviewer's `reports` (never as a second reviewer entry). A second opinion, a look after a rebase, or a visual look is `look-<n>-<reviewer>.md`. Save its final report only, not its commands or the files it read. In T3 the folder also holds `wake.txt`, the ID of the gate's wake while it is set, and `threads.txt`, the thread IDs the gate launched (one per line, settled when the gate ends) ([launching.md](launching.md#in-t3)). Pictures of a visible UI change ([visual-checks.md](visual-checks.md)) go in the folder's `captures/`, never in a folder beside it such as `review-pictures/`, so every folder beside `review/` is a gate's record. A reviewer that was limited and reported nothing has no file: it goes under `skipped`. A reviewer's reply about a blocker you tagged lower is `reply-<the finding's id>-<reviewer>.md`, and one about the same finding in a later round `reply-<id>-<reviewer>-round-<n>.md`: never write over a saved reply.

## review.json

Add each finding as you settle it, and finish the file before you write the Review section.

```json
{
  "gate": "8.27.0",
  "date": "2026-11-14",
  "repository": "notes-app",
  "base": "3f2a91c",
  "head": "b81d7e4",
  "author": "Claude Opus 5.5, high",
  "level": "deep",
  "result": "passed",
  "round_minutes": {"1": 11.5, "2": 4.5},
  "reviewers": [
    {"name": "Codex GPT-6.1 Terra, high", "provider_instance": "codex", "minutes": 7.5, "round_minutes": {"1": 5.0, "2": 2.5}, "rounds": [1, 2],
     "reports": ["round-1-terra.md", "round-2-terra.md", "reply-2-terra.md", "reply-3-terra.md"]},
    {"name": "Claude Sonnet 5.5, high", "provider_instance": "claudeAgent", "minutes": 6.0, "rounds": [1],
     "reports": ["round-1-sonnet.md"]},
    {"name": "Gemini 4 Hydrogen, high", "provider_instance": "antigravity", "minutes": 5.5, "rounds": [1],
     "reports": ["round-1-hydrogen.md"]}
  ],
  "skipped": [
    {"name": "Claude Opus 5.5", "provider_instance": "claudeAgent", "minutes": 0.2, "why": "usage limit"},
    {"name": "DeepSeek V4.1 Flash (free)", "provider_instance": "opencode", "minutes": 0.1, "why": "Free usage limit reached"}
  ],
  "findings": [
    {"id": 1, "round": 1, "reviewer": "Codex GPT-6.1 Terra, high", "reviewer_tag": "blocker", "tag": "blocker",
     "checked": "test", "commit": "9c4e2aa", "title": "A crafted link opens a note without asking", "area": "src/links"},
    {"id": 1, "round": 1, "reviewer": "Claude Sonnet 5.5, high", "reviewer_tag": "follow-up", "tag": "blocker",
     "checked": "test", "commit": "9c4e2aa", "title": "A crafted link opens a note without asking", "area": "src/links"},
    {"id": 2, "round": 1, "reviewer": "Codex GPT-6.1 Terra, high", "reviewer_tag": "blocker", "tag": "follow-up",
     "checked": "run", "title": "Two saves within a second keep the older text", "area": "src/notes/save",
     "why": "Needs two windows saving the same note in the same second", "reply": "holds"},
    {"id": 3, "round": 1, "reviewer": "Gemini 4 Hydrogen, high", "reviewer_tag": "blocker", "tag": "rejected",
     "checked": "read", "title": "The import reads files outside the chosen folder",
     "why": "The path is resolved and checked against the folder two lines above",
     "reply": "agrees", "reply_from": "Codex GPT-6.1 Terra, high"},
    {"id": 4, "round": 1, "reviewer": "Claude Sonnet 5.5, high", "reviewer_tag": "nit", "tag": "nit",
     "checked": "read", "commit": "b81d7e4", "title": "The error names the wrong setting"}
  ]
}
```

The example's Codex reviewer is GPT-6.1 Terra, Codex's reviewer before 8.0.0; from 8.0.0 it is `Codex GPT-6.2 Sol, medium`. Its Gemini reviewer at Deep is Hydrogen, before 8.5.0; in 8.5.0 it was `Antigravity Orchestrator (Neon), extra high`, from 8.6.0 it is `Gemini 4 Neon, xhigh`, and from 8.16.0 it steps down to `Gemini 4 Neon, high` on round 2+ incremental re-reviews, rebase looks, and standalone tag-question replies (when Neon runs at `xhigh` in round 1 and steps down to `high` in later review rounds or rebase looks, record two reviewer entries so reasoning-level attribution stays visible in `review.json` and `table`; when `Gemini 4 Neon, high` is launched **only** to answer a standalone tag question with `"rounds": ["reply"]`, keep its entry in `review.json` and set `reply_from` to `"Gemini 4 Neon, high"` on the finding(s) it answered so attribution stays visible in `review.json`, while `table` omits reply-only entries as below; `review-records` strips the host prefix and reasoning level to group both under `Gemini 4 Neon`, separate from `Orchestrator Neon`, when deciding whether a defect is unique and when deduplicating `Replies` and `totals`, while `table` counts each displayed row's own findings — so a defect raised by `xhigh` and returned `"not fixed"` by `high` counts in each row in `table` and deduplicates to one in `totals`, matching same-gate Claude bucket failover). When a Claude reviewer runs through Antigravity's `claude_and_gpt_models` bucket, name it `"Antigravity Claude Opus 5.5, high"` or `"Antigravity Claude Sonnet 5.5, high"` in `review.json` (and the Review table) so subscription attribution stays visible; a same-gate Claude bucket failover keeps two reviewer entries in `review.json` (and `table`) while `review-records` groups by canonical model (`Claude Opus 5.5` / `Claude Sonnet 5.5`) for uniqueness, `Replies`, and `totals`.

The gate:

- `gate`: this skill's `metadata.version`. `date`: the day the gate ended.
- `repository`: the repository's folder name. `base` and `head`: the commits the gate reviewed between, `head` being the last one after the fixes.
- `author`: the model that made the change, with its reasoning level.
- `level`: `light`, `standard` or `deep`.
- `result`: `passed` (no blocker left — including an earlier extra zero-blocker round that left 0 open blockers, retaining `*Non-blocker cap exceeded:*` — and all required visual evidence verified, or cleared by a recorded orchestrator fallback inspection when every eligible reviewer could not open valid captures or had its verdict voided, or verified directly by the owner on the final window-drawing commit, noted in `note`), `stopped` (the review didn't converge, an earlier extra zero-blocker round raised an open blocker, or a visual-evidence gap / unable-to-open pictures / visual-look reviewer limit held the gate — explain in `note`, such as `"live UI check pending: <why>"`), `no reviewer` (none had room; `reviewers` and `findings` are then empty), or `reported` (the user asked for a review only, and you changed nothing). While a gate is still open before launching round 2+, set `"result": "in progress"` explicitly (omitting `date` and pending round-2 `reply` values until the gate finishes): `check-next` requires `result` to be present, applies mid-gate relaxations only when `"result"` is `"in progress"` (finalized `result` values undergo full finalized validation), `totals` skips valid `"in progress"` records so unfinished gates are never counted as finished, and `table` refuses `"in progress"` until finalized.
- `reviewers`: every reviewer that reported, named as the Review table names them. `rounds` lists the rounds it reviewed, and by name any look outside the count of rounds (`"second opinion"`, `"rebase look"`, `"visual look"`). `reports` lists its files in the folder, its replies about tags among them. Optional `provider_instance`: the `providerInstanceId` **reported by the host** (`delegate_task` response or `t3_thread_read`, not merely what was intended) — required on T3 gates from `8.15.0` whenever excluded instances are enforced (`excluded_instances` or `--forbid-instance`); omitted on older records and command-line-only gates outside T3 (which also omit `excluded_instances` and `--forbid-instance`). Optional `minutes`: total wall-clock minutes that reviewer spent across its passes (non-negative finite number; omitted on older records). `round_minutes`: object mapping stringified round numbers (`"1"`, `"2"`, …) or documented look labels (`"second opinion"`, `"rebase look"`, `"visual look"`, `"reply"`, matching top-level `round_minutes`, where every non-`"reply"` key must appear in that reviewer's `rounds`) to that reviewer's combined non-negative finite minutes for that round or look label (e.g. `{"1": 4.2, "2": 1.3}`; sum passes that share a key, such as a supplemental Deep pass in the same round or repeated visual looks). From `gate >= 8.27.0`, per-reviewer `round_minutes` covering every non-`"reply"` pass in `rounds` is **required** on finalized records whenever a reviewer attended 2+ non-`"reply"` passes (historical `< 8.27.0` records stay readable; omit on single-pass reviewers when not recorded — never emit `null`; `review-records` tolerates `null` solely for backward compatibility, and `totals` derives a reviewer's duration from `round_minutes` when `minutes` is omitted only if every non-`"reply"` pass in `rounds` is present). A reviewer launched only to answer about a tag has `"rounds": ["reply"]`: it reviewed nothing, so it gets no row in the table and no review in the totals, and no finding is its own. If it reports a defect while answering, give it the round it did that in.
- `skipped`: every model that was skipped or that a reviewer moved on from, and why; a reviewer stopped on an approval prompt and relaunched is listed too, with why `"asked for approval, relaunched"`, a stalled reviewer with why `"stalled (no activity for 10m)"` or `"stalled (no activity at 5m pace check)"`, a slow or timed-out active reviewer with `"slow pace"` or `"no answer by deadline"`, an optional free-timed reviewer dropped 3 minutes after paid reviewers finished with `"dropped 3m after paid reviewers finished"`, and a demoted model with `"demoted after 2 stalls"` ([launching.md](launching.md#in-t3)). For attempts that were **actually launched** in T3 (then cancelled, stalled, or failed), record the host-reported `provider_instance` and elapsed `minutes` (and optionally `"launched": true`). For models skipped or refused **before launch** (no thread launched), omit `provider_instance` and `minutes` and set `"launched": false` when exclusions are active. On `gate >= 8.15.0` with exclusions enforced, every `skipped` entry must either carry an allowed `provider_instance` or explicitly set `"launched": false` (without `provider_instance` or `minutes`), and any `skipped` entry carrying an excluded `provider_instance` fails the check.
- `incidents`: optional list of `{"name", "provider_instance", "why", ...optional "minutes"}` objects recording a T3 thread that the host placed on an excluded instance and that the gate cancelled and discarded before marking that route unavailable and falling back ([launching.md](launching.md#in-t3)). Each incident's `provider_instance` must appear in the record's own `excluded_instances` (so `table` and `totals` agree; ordinary failures on allowed instances belong under `skipped`). Keeping such a cancelled attempt under `incidents` instead of `reviewers` or `skipped` preserves the audit trail (and prints a visible `*Incident: ...*` line in `table`) while letting the recovered gate validate cleanly and be counted in `totals`.
- `round_minutes`: object mapping each round number as an ASCII positive integer string (`"1"`, `"2"`, …) or documented look label (`"second opinion"`, `"rebase look"`, `"visual look"`, `"reply"`) to its wall-clock minutes (non-negative finite number, from first launch to last report or cancellation). From `gate >= 8.27.0`, required on finalized records (`passed`, `stopped`, `reported`) whenever timing is recorded on any reviewer, `skipped`, or `incidents` entry, covering every non-`"reply"` pass in `reviewers[].rounds`. Historical `< 8.27.0` records without `round_minutes` remain valid.
- `prior`: optional folder path (relative to this record folder such as `"../review"`, bare sibling rework folder name such as `"review"`, or absolute path; symlinks and self-references/cycles are refused) pointing to an earlier gate's record folder for a fix-up or follow-up gate. When the prior gate ended `"stopped"`, any blocker in this gate whose `id` or `recurrence_of` chain was already a blocker in the prior stopped gate is flagged as recurring by `check-next` (`STOP [non-convergence]`) and `table`.
- `excluded_instances`: optional list (T3 gates only) of `providerInstanceId` strings in the gate's **effective exclusion set** (profile/common-file API-only or excluded instances minus any instance your brief explicitly authorizes for this gate). Command-line-only gates outside T3 omit `excluded_instances` and `--forbid-instance`. Any entry in `reviewers` or `skipped` whose `provider_instance` matches `excluded_instances` or `--forbid-instance <id>` fails the check.
- `note`: optional, one line on what a reader of the record must know and no field holds. When no reviewer had room and you read the diff yourself in a fresh pass, say that here and what you found: your own pass isn't a review, so it has no reviewer and no findings.

Each finding:

- **One entry per finding per reviewer who raised it.** Two reviewers raising the same finding are two entries with the same `id`, and the same `tag`. A finding that comes back "not fixed", narrowed, or as a mutated recurrence of the same root cause is another entry with its original `id` and the later round. When a named look (`"visual look"` or `"rebase look"`) raises one or more findings (or marks earlier ones "not fixed"), compute **one** integer round number for the entire look before adding any of its findings (`look_round = max(all existing finding rounds and reviewer numbered rounds) + 1`), assign every finding from that look to `look_round`, set `"look"` to that look's name (`"visual look"`, `"rebase look"`, or `"second opinion"`) so adjacent looks by one reviewer stay unambiguous, and keep the look's name in `reviewers[].rounds` (leaving the printed count of distinct numbered rounds unchanged). Any subsequent numbered re-review round triggered by fixing look findings uses `look_round + 1` in both `reviewers[].rounds` and `findings[].round` (`review-records` counts distinct numbered rounds in `reviewers[].rounds`, so the skipped integer does not inflate the printed round count or consume a round of the five-round limit), ensuring a `"not fixed"` recurrence from either the same or a fallback reviewer stays recordable without colliding with the look's fix commit.
- `look`: optional pass label for named-look findings (`"visual look"`, `"rebase look"`, or `"second opinion"`). Must appear in that reviewer's `rounds` and must not be set on any numbered round of the gate. Older records without `"look"` still validate; if a reviewer ran adjacent `"visual look"` and `"rebase look"` passes without `"look"` on a blocker, `check-next` treats the blocker as ambiguous and returns `STOP`.
- `reviewer_tag`: the tag that reviewer gave it (`blocker`, `follow-up`, `nit`, `pre-existing`), or `none` if it gave none.
- `tag`: yours (`blocker`, `follow-up`, `nit`, `pre-existing`, `rejected`).
- `checked`: how you settled whether it is real. `test`: a test that fails on it, or passes where it said one would fail. `run`: you ran the case. `read`: you traced it through the code. `second opinion`: Deep's yes or no from another paid reviewer.
- `commit`: the commit that fixed it. Leave it out while the finding is open or needs no change. A finding that came back "not fixed" carries, on its later entry, the commit that settled it then.
- `title`: the finding in a few words.
- `area`: the repository-relative path or module prefix the defect lives in (`"src/links"`, `"skills/review-gate/scripts"`): the narrowest folder or module that holds it, the same on every entry of the finding, so `hotspots` (below) and per-area non-convergence checks can track where defects keep turning up. Required on every `tag == "blocker"` finding from `gate >= 8.27.0` (optional on non-blockers and historical `< 8.27.0` records). Write it from the repository's root with `/` between parts: not empty, no leading `/` or `~`, no drive (`C:`), no `..`, `.` or empty part, no backslash, control character or spaces around it, at most 300 characters; one trailing `/` is dropped. A record whose `area` breaks these, or whose entries of one finding name two different areas, fails its check. Historical `< 8.27.0` records without `area` stay valid.
- `recurrence_of`: optional positive integer finding ID naming an earlier finding (in this record, or in the `prior` gate when `prior` is set) that this finding is a variant or recurrence of (must not equal `id`, must not form a cycle, and must agree across entries of one `id`). `check-next` follows `recurrence_of` chains across rounds so a 3-consecutive-round blocker streak stops even when a new finding ID was assigned.
- `why`: one line, needed when you rejected the finding or gave it a lower tag than the reviewer did (a blocker as a follow-up, a follow-up as a nit or pre-existing).
- `reply`: needed when the reviewer's tag was `blocker` and yours is lower or `rejected`: what the reviewer answered when you asked (SKILL.md, section 4): `agrees`, `holds` or `no answer`. Give it nowhere else. `reply_from`: the reviewer that answered, on every entry it didn't raise itself. A reviewer gives one answer about a finding in a round, so the entries it answered for carry the same `reply`.

## The Review lines

`scripts/review-records check-next [--json] <folder>` checks `<folder>/review.json` before launching round 2+ — on round 2+, save `review.json` (`"result": "in progress"`, omitting `date` and pending replies) and run `check-next` right after tagging findings and **before** coding fixes, so a stopping gate does not write unreviewed commits. It requires `"result"` to be present, applies mid-gate relaxation of omitted `date`, uncommitted blockers, pending round-2 `reply` values, and finalized timing requirements only when `"result"` is `"in progress"`, enforces full finalized validation on finalized `result` values, and shares the same classifier as `table` and `totals`. With `--json`, it prints the structured decision (`"OK"` or `"STOP"`), `stop_class`, `stops`, `advisories`, and per-rule diagnostics with the same exit codes:

- **Exit 0 (`OK: ...`):** the latest numbered round (or an unambiguous post-round `"visual look"`) has at least one blocker, blocker counts are still converging under the 5-round limit (fewer than two non-decreasing numbered rounds after round 1 overall and per `area`, no finding `id` or `recurrence_of` chain appearing as a blocker in 3 consecutive numbered rounds, and no blocker recurring from a `prior` stopped gate), no rebase-look, ambiguous-look, or post-round non-visual named-look blocker is present, and no cap breach is present; proceed to re-review if fixes changed logic. When an `area` has blockers in 3+ consecutive *decreasing* rounds (e.g. `3 -> 2 -> 1`), exit stays `0` with a one-line `Note:` advisory to verify they aren't variants of one root cause.
- **Exit 1 (`STOP [<class>]: ...`):** do not launch another numbered round — prints a stable stop-class tag (`non-convergence`, `round-cap`, `look`, `cap-breach`, `zero-blockers`, or `no-rounds`) and concrete reason(s) when there are 0 completed rounds, the latest numbered round has 0 blockers, any `"rebase look"` or ambiguous named-look blocker is recorded (regardless of round ordering), a post-round non-visual named look (such as `"second opinion"` or an unrecognized named look) raised a blocker, two numbered rounds after round 1 failed to reduce the blocker count overall or within any single `area` (consecutive or sawtooth, each with ≥ 1 blocker), any finding `id` or `recurrence_of` chain appeared as a blocker in 3 consecutive numbered rounds (even while total blockers fell across other areas), a blocker recurs from a `prior` stopped gate, 5 numbered rounds already ran, an extra zero-blocker round is recorded, or any `follow-up` carries a `commit` outside round 1 alongside at least one round-1 blocker (round 1 with 0 blockers, round 2+, or a named look), or (from `gate >= 8.23.0`) more than 3 distinct `follow-up` IDs carry a `commit` in round 1 (`undo all but 3 and list the undone ones open`).
- **Exit 64:** command mistake, or `review.json` (or its `prior` record) is missing, unreadable, omits `"result"`, or fails schema validation (printed to stderr).

`scripts/review-records table [--forbid-instance <id> ...] <folder>` checks the finalized record (refusing `"result": "in progress"`, missing `date`, or missing `reply`; flagging any reviewer or `skipped` entry whose `provider_instance` matches `excluded_instances` or `--forbid-instance`; requiring `provider_instance` on `reviewers` and on every `skipped` entry without `"launched": false` for `gate >= 8.15.0` when exclusions are active; requiring each `incidents` entry to name an instance in `excluded_instances`; and for `gate >= 8.27.0`, requiring record-level `round_minutes` when finalized with timing, per-reviewer `round_minutes` covering every non-`"reply"` pass when a reviewer attended 2+ non-`"reply"` passes, and `area` on every `blocker`) and prints the lines the Review section starts with (including `*Stopped: <cause>.*` whenever `"result"` is `"stopped"`). From `gate >= 8.16.0`, when a valid record contains extra numbered rounds after blockers hit 0, any `follow-up` fixed outside round 1 alongside a round-1 blocker, or (from `gate >= 8.23.0`) more than 3 distinct follow-ups fixed in round 1, `table` still exits 0, prints a `*Non-blocker cap exceeded: ...*` diagnostic line on stdout before `*Record: ...*`, and emits a `warning: non-blocker cap exceeded: ...` line on stderr (both omitted when no breach occurred or on pre-8.16.0 records). For the record above:

```markdown
**Review: Deep, 2 rounds.**

| Reviewer | Rounds | Blockers | Follow-ups | Nits | Pre-existing | Rejected | Unique defects |
|---|---|---|---|---|---|---|---|
| Codex GPT-6.1 Terra, high | 1, 2 | **1** | 1 | – | – | – | 1 |
| Claude Sonnet 5.5, high | 1 | **1** | – | 1 | – | – | – |
| Gemini 4 Hydrogen, high | 1 | – | – | – | – | 1 | – |

*Tagged lower than the reviewer's blocker or follow-up: 2 (1 rejected).*

*Replies on the blockers tagged lower: 1 agreed, 1 held, 0 no answer.*

*Skipped: Claude Opus 5.5: usage limit; DeepSeek V4.1 Flash (free): Free usage limit reached.*

*Duration: round 1 11.5m, round 2 4.5m (16m total).*

*Record: /Users/you/.local/state/agent-skills/review-gate/20261114-0930-notes-app.*
```

Keep the "Record" line right under the table: it says where the record is, and it tells a later count that this table is already in that record, so the handoff's copy isn't counted as another gate.

A gate in which no reviewer reported prints `no round` and a table without rows. A record that fails its check prints what it lacks instead: fix the record and run it again. If the script can't run (no `python3`), write the same lines by hand, the "Record" line too.

`scripts/review-records hotspots [--json] [--min-count <n>] [--levels <tag>,...] <folder or review.json>...` ranks the areas findings name across finished records. It walks each folder given (a run directory, the whole state folder, one gate's folder) for `review.json` files without following links (inside the folders, or a link given by name, with or without a trailing `/`), and leaves out, naming each on stderr, a folder or record it can't read, a record still in progress, and one that fails its check. It counts each finding once per gate (blockers and follow-ups by default; `--levels` picks among `blocker`, `follow-up`, `nit` and `pre-existing`; rejected findings never count) by its repository and `area`, and prints the areas with at least `--min-count` findings (default 1), most first: blockers and follow-ups apart, how many gates, tasks and runs they came from, and up to three titles. Findings without an `area` aren't counted, so older records add nothing. `--json` prints `{"records", "levels", "min_count", "hotspots": [{"repository", "area", "findings", "blockers", "follow_ups", "nits", "pre_existing", "gates", "tasks", "runs", "samples"}], "skipped": [{"path", "why"}]}`. A planner reads it to name the areas that keep producing defects.

`scripts/review-records totals` adds up every finished record on this computer (skipping valid `"result": "in progress"` records), for a study of the gate. When any `gate >= 8.16.0` `review.json` record exceeds the non-blocker cap, `totals` exits 0 and prints a `Non-blocker cap exceeded (review.json only): ...` line (omitted when 0 gates breached), and `totals --json` includes `"non_blocker_cap": {"gates", "extra_rounds", "fixed_follow_ups", "round1_over_limit"}`, where `round1_over_limit` sums, over the gates past the limit, the round-1 follow-up fixes beyond 3 (a gate that fixed 5 adds 2), as `extra_rounds` and `fixed_follow_ups` count only what breached.

## The Review section

The handoff's (or reply's) Review section starts with the lines `table` prints (SKILL.md, section 6), the verdict line finished by hand:

- Name each model in plain words, with its reasoning level: `Codex GPT-6.2 Sol, medium`, `Gemini 4 Neon, xhigh`, `Gemini 4 Neon, high` (round 2+ re-reviews, rebase looks and standalone tag replies; the `review.json` section above has how to record and group both). Prefix Antigravity Claude reviewers with `Antigravity` (`Antigravity Claude Opus 5.5, high`) so subscription attribution stays visible, and mark OpenCode's with `(free)` or `(Go)`, so the two tiers stay apart. The table takes the names from `review.json`.
- A zero is `–`, and a blocker count above zero is bold.
- "Unique defects" counts the blockers and follow-ups no other reviewer raised.
- The "Tagged lower" line counts the findings a reviewer called a blocker or follow-up that you tagged lower or rejected. It is left out when there are none.
- The "Replies" line counts what the reviewers answered about the blockers among them (SKILL.md, section 4). It is left out when you asked none.
- The skipped line names every model that was skipped or that a reviewer moved on from, separated by semicolons. It is left out when there are none.
- The incident line names any excluded launch cancelled and recovered under `incidents`. It is left out when there are none.
- The duration line prints each round's and look's wall-clock minutes from `round_minutes` (with `(<total>m total)` when two or more entries are recorded). It is left out when `round_minutes` is absent or empty.
- The stopped line (`*Stopped: <cause>.*`) is printed by `table` whenever `"result"` is `"stopped"` so handoffs carry the exact stop class and cause (or `note` when stopped outside the numeric rules, such as a visual-evidence gap or disputed approach). It is left out otherwise.
- The non-blocker cap line is printed by `table` on stdout alongside a stderr warning (never failing validation) for an `8.16.0+` gate that breached SKILL.md section 5's cap: extra numbered rounds after 0 blockers, a follow-up fixed out of place, or (from 8.23.0) over three fixed in round 1; `totals` sums them. Both are left out otherwise.
- The record line says where the record is. Keep it: a later count takes a table without it for a gate that has no record.

After the lines, list each blocker with its commit, each follow-up with its commit or, if open, the fix it needs, the open nits and pre-existing findings, and the rejected findings with their reasons. When reviewers inspected pictures, include a short `Pictures:` line quoting what each reviewer saw (or noting if no other-family reviewer could open them). Under its own heading, "A reviewer held", list each blocker you rejected or tagged lower whose reviewer held: what it says goes wrong and when, and your reason for your tag.
