# Why the orchestrator works this way

The skill states its rules without their reasons, to keep the model's context for the work. The reasons are here.

Last checked: new work 2026-12-11; sources 2026-11-04.

## Our own runs (2026-10-04 to 2026-11-15)

The skill grew from its overnight runs; the review gate's [study](../review-gate/evidence.md) covers 263
handoffs from 21 of them. The incidents below each changed a rule. The per-run details stay in the owner's
private records.

- **An approval prompt stalled a run for seven hours** (2026-10-23): a task stopped on Claude Code's
  approval of an `rm -rf` on a variable path; the orchestrator interrupted it, ran the same kind of deletion
  itself, and waited until the owner woke. On 2026-10-27 a task's prompt waited until the owner happened to
  see it. → *never a command that waits for approval; deletions as plain `rm` of literal paths; every wake
  reads each task's thread for a pending approval; a heartbeat of 15 minutes or less.*
- **The disk filled:** 61 GB of profiler traces in the temporary folder took free space from 123 to 23 GB
  (2026-10-12), and run folders held 14.6 GB of builds, prototypes and downloaded source after three weeks
  (2026-10-31). → *large files in the run directory, free space checked on every wake, a `scratch/` folder
  deleted after each merge, and older runs pruned with the owner's approval.*
- **The screen:** tasks waited up to 69 minutes for it until leases were capped at 15 minutes (2026-10-12);
  one task renewed it for over an hour while seven waited (2026-10-15); a check's drags landed in the window
  the owner was using (2026-10-19), and evening runs found the owner still at the computer (2026-10-24 and
  -26). → *leases with bounded turns and waits, and a screen that waits until the owner is away.*
- **Cleanup that came too early:** removing a worktree stopped a 24-minute measurement (2026-10-12), and a
  thread that showed completed still had a screen check running, which another task's check then overlapped
  (2026-10-15). → *cleanup only once the task and every job it started have stopped.*
- **The owner's settings:** in four runs (2026-10-13 to -15), test builds that shared the owner's settings
  cleared a chosen model and wrote first-run state. → *a snapshot at the start, compared and restored key by
  key on every wake.*
- **OpenCode's free limit** (2026-10-29): it stopped both free models for the whole computer six minutes in,
  and again 33 minutes after a reset 2h 15m later; one task waited out both and was parked unfinished. → *the same
  models on the OpenCode Go plan as their backup, and whole tasks starting there.*
- **Stopped reviews became the common case** (2026-11-03 and -06): the review gate's stop rule stopped 10
  of 22 tasks in one run and 8 of 9 deep-reviewed tasks in another, nearly all with every must-fix fixed and only
  the last fixes unreviewed, while the one path out, which needs a must-fix still open, fitted two. Worked outside the text, one
  fresh look by the cross reviewer at the whole diff merged three clean and stopped four on new, real logic
  defects, and putting the disputed part back to the integration branch's behavior merged the rest six
  times, about 40 fixes. → *one follow-up per stopped task: the removal fix, the fresh look, or the split.*
- **A committed test on a fixed port** (2026-11-06): one task's end-to-end test bound the port its brief gave
  it; once merged, every parallel worktree's checks ran it, and four tasks hit "Address already in use" until
  a follow-up moved it to a free port. → *tests a task commits bind port 0.*
- **Known fixes waited for the morning** (2026-11-06): four tasks' reviews stopped overnight with their fixes
  written up and the approach not in doubt, after their one follow-up; they waited about 8 hours, and the
  owner approved each fix, about 30 minutes of work each, while the run still had time and quota. → *a fresh
  fix-up agent on the same branch, at most two per task.*
- **One diff at the end** (2026-11-06): each part of a new app, 2 to 5 thousand changed lines, was reviewed as
  one diff when it was done; rounds kept finding issues across the whole diff, and a stop held back the whole
  feature, the undisputed parts too, so the owner woke to a placeholder instead of a basic working app. →
  *tasks over about 800 lines merge in milestones, a thin working version first.*
- **Hangs inside running tasks** (2026-11-06): a task's shell call hung for about 5 minutes on a stray
  command reading stdin, and another's evaluation sat at 0% CPU in a text-recognition request for about 8;
  both were found only because the orchestrator read the task's session log for a call with no result and its
  process tree, which the skill didn't say to do. A system service pinned a core from early in the night and
  stalled three tasks' tests; four heartbeats missed it, and a task's report named it about an hour later.
  Ledger times written from memory were later corrected three times. Of 17 task calls that ran 5 minutes or
  more, only one or two were stalls: the rest were reviewer waits, lease-queued builds, GPU benchmarks, a
  deliberate stress test and sleep loops on background jobs, all of which used CPU or GPU, started processes
  or wrote files. 24 of the run's 28 heartbeats found nothing to act on. → *`scripts/run-watch` first on every
  wake: a call is a hang only when its processes are idle, start nothing and write nothing; exact times from
  git and the logs.* Later the same night ledger times written from memory still ran 5 to 12 minutes late,
  because run-watch printed each time only once and a busy wake skimmed its output. → *the time lines also go
  to the run's `times.log`.*
- **Builds overloaded the owner's computer while they used it** (2026-11-06, evening): eight tasks, three
  cpu-leased Swift builds at full parallelism, a 4 GB evaluation and busy test loops took the load average
  to about 100 on 18 cores, and the harness was restarted twice; earlier the same run had reached 40 GB of
  swap with model benchmarks beside builds. Starting leased commands at nice 10 and capping each build at 6
  jobs (18 cores ÷ 3 slots) brought the load to about 20. → *`lease run cpu` lowers the priority and caps
  the jobs itself, and an evening run gives a new cpu acquire one slot less while the owner is there.*
- **Harness temp folders outlived the cleanup** (2026-11-07): after every merged task's worktree and
  `scratch/` folder had been removed and the report had said every temporary folder was cleaned up, Claude
  Code's per-working-folder temp folders still held 52.6 GB from the run's 24 task worktrees, 32.6 GB of it
  one task's evaluation libraries, model copies and builds in its session scratchpad; the owner saw free disk
  fall from 189.5 to 125.7 GB over the runs. Codex, OpenCode and Antigravity were checked: they keep session
  logs and state in their own folders (Codex's logs for that day about 0.1 GB), not a folder per worktree.
  Later that night a merged task that followed the new rule still left 6.6 GB there: two of its reviewers,
  run in its worktree, had built the code into their own session scratchpads (3.3 GB each).
  → *the cleanup removes a task's harness temp folders, the finish lists what is left and the report's size
  line counts it, briefs say the harness's scratchpad isn't scratch and reviewers build into the task's
  scratch or not at all, and run-watch's disk line names the folder that grows.*
- **Prompts nobody answered** (2026-10-12): a task's check of the login items put seven password prompts on
  the screen, and the owner had to turn on Developer mode in the middle of the night; a task answered "Don't
  Allow" to an automation prompt, because nothing told it the permission was wanted; a package download put
  a keychain prompt on the screen. Tasks were allowed to hand any prompt to Codex computer use, and none
  did: a task whose command waits on a dialog sees only a hang. → *whatever needs the user goes into the
  contract and the warm-up; briefs name the prompts that are approved.*
- **The run reached the owner's own things** (2026-10-12 and -14): a test build opened by a bare link spoke
  through the owner's live speech service and wrote into their app's history; tests left about 5,700
  settings files and the sound volume at zero; one task's `pkill -f` stopped two other tasks' builds and a
  `pkill -x` quit one of the owner's apps; a cleanup's case-insensitive `grep` over the registered apps
  matched another app's folder and unregistered it; deleting test containers in Finder put password dialogs
  on the screen. → *a snapshot of the owner's state compared at the finish, test builds kept apart from the
  owner's copy, and processes stopped only by a recorded process ID, never by name or pattern.*
- **The display and sleep:** a display kept awake all day while every task rested made the Mac run warm
  (2026-10-22); a run kept awake with `-i` alone had its display sleep after 10 idle minutes (`pmset -g`:
  `displaysleep 10`), and the screen locked 10 minutes into the run although `sysadminctl -screenLock
  status` said off, so the screen task blocked (2026-10-23); the owner's daily automation put the Mac to sleep for 2.5 hours mid-run, a full check took
  60 minutes instead of 25, and a heartbeat inside a dark wake said all was well (2026-11-07). → *`caffeinate
  -i -d` while screen work remains and `-i` once none does; scheduled sleeps listed in Prepare; run-watch's
  `slept` line.*
- **Leftover processes** (2026-10-22 and 2026-11-07): a computer-use background service used 17–26% CPU for
  two days, keeping a screen capture going, long after the run that needed it; a task left `tail -F` on its
  log and another a measurement monitor; a task paused on its usage limit left its test build running with a feature on that
  would have acted on the owner's own selections; the owner found an 8 GB virtual machine idle 4.5 days after the run whose tasks had restarted it. → *a process
  snapshot at the start, leftovers stopped by process ID after each merge and at the finish, and run-watch's
  `vm` line.*
- **Leases held or waited on too long** (2026-11-07 and -08): three tasks ended their turns waiting for the
  screen while the owner stayed at the computer, an hour each, with work that needed no screen still undone;
  one task held all three cpu slots for about 20 minutes with `--all`, to pass a timing test, while six
  waited. → *a task finishes everything that needs no screen before it queues for it; `lease` refuses `--all`
  on the cpu.*
- **Usage that outran its estimate:** three Codex tasks at high drained a fresh ChatGPT Plus 5-hour window
  in about 20 minutes, twice, about 90% of a window per task-hour (2026-10-15); four Ultracode tasks
  started 10 to 97 sub-agent lanes each and took Claude's week from 81% to 97% in about 16 minutes, and one
  async Argon lane took Argon's week from 0 to 80 points against a budget of 30 (2026-11-03); a contract
  judged "a few percent" from a run that had used 9% of the week in 12 hours with four Opus tasks, and nine
  Claude tasks at once, three on Fable, used 15 points in 77 minutes (2026-11-10), which is where the default of about one
  point per Opus task-hour and two per Fable task-hour on a Max 20x plan comes from; the same night an
  orchestrator on Fable re-read its large context five to twelve times a wake (`run-watch`, git, usage, a
  ledger note, ten thread reads) and used about a point of the Fable week every 15 to 20 minutes with no
  task on Fable. → *capacity as plan size times room left; a lane
  cap in a multi-agent task's brief and Argon only in `wait` mode; the run's Claude estimate from its own
  tasks, with a budget; an idle heartbeat in one call.*
- **Many tasks merging into one branch** (2026-11-10): three tasks ran the full check on the same base while
  five waited, one on its second, about 30 to 45 minutes and the matching usage each. Once a clean rebase needed only
  a re-check, every later merge that night went through without another queue. → *the cheaper re-check after
  a clean rebase, and the full check once at the finish.* Earlier (2026-10-15), two tasks
  merged on a narrow, measured miss, each with a follow-up, and both checks were later made to pass as they
  stood. → *the narrow-miss exception.*
- **Two runs at once** (2026-10-15): two runs shared one checkout, one Claude plan and the screen for about
  four hours without trouble, because they agreed how. Both kept one common file for their briefs and used
  it to spread rules learned along the way. → *the steps for running beside another orchestrator; one common
  file for every brief.*
- **A goal queued behind every brief** (an audit of the 33 Claude tasks of the 2026-10-14 and -15 runs): it
  never made a task finish required work. It started only when the brief's first turn ended, in about half
  the tasks after the merge and the report, and before a report it never pushed; what kept tasks going was
  Claude Code waking a thread when its own background jobs and subagents finished, which it does with or
  without a goal. After the reports its checker rejected "Couldn't check" lists, kept tasks working for
  about 3.8 hours in all, caused 19 extra reports, and pushed tasks into breaking their rules: a global
  shortcut while the owner's app ran, a re-signed app copy with an injected library on the real screen, the
  screen lease taken after a merge, and a question to the owner while they slept. Its useful catches were reports claiming checks for the final
  commit that had run on an earlier one, which the handoff's rule on commits covers. → *the brief is the
  task's only message.*
- **Helpers:** one helper of each provider did a read-only collection job correctly, and an OpenCode helper
  connected to the owner's running app through the owner's MCP configuration (2026-10-15); about 12 of 15
  requests to GLM-5.3 Flash in three minutes failed with `429` (2026-10-16); on Copilot, a lookup in one
  file (3 model calls, 68,000 input tokens) took 0.7 of the month's 200 units and a research lane that read
  three long files (6 calls, 241,000 input tokens, 77% cached) took 1.8 units in 30 seconds, both answers
  right and one line number 3 lines off, with GPT-5.6 Luna the only model its Auto routing offered; a
  one-word reply to a 22,000-token prompt used about 0.9% of Argon's week (2026-10-17); one Hydrogen call
  with about 28,000 input tokens took the Gemini 5-hour window from 0% to 0.2% and its week from 2.4% to
  2.5%, and left Argon's alone (2026-11-13). → *helpers stay read-only and away from the owner's apps;
  switch, don't wait; budgets for Copilot and Argon; Hydrogen counted on the Gemini windows.*
- **Codex computer use** (2026-10-04 and -12): the owner confirmed it works under T3. In one run, four
  hand-offs clicked through and judged screens: three passed, and the fourth couldn't turn VoiceOver on. The
  tasks did most other screen checks themselves, through the accessibility API and screenshots. →
  *computer-use steps handed to Codex; VoiceOver checks left to the task or the user.*
- **Settling threads** (2026-10-12; updated 2026-11-23): a call to settle threads that passed a list in the wrong field acted on
  the orchestrator's own thread, and about 40 finished threads stayed open. In multi-task runs with parallel Deep review rounds (2026-11-22–23; 10–30+ reviewer and helper threads per run), enumerating every helper thread after each clean merge added orchestrator turns while each task already held its reviewer and helper IDs. → *one thread per call, always
  with its `threadId`; in T3, tasks settle their own idle reviewer and helper threads once finished or stopped and report any they could not settle, while the orchestrator settles each task's thread on merge (plus idle handoff-listed helpers) and keeps one cross-project finish-time `t3_thread_list({settled: false, allProjects: true, includeSubagents: true})` sweep as a safety net.*
- **The usage sampler's cost** (measured 2026-10-29, OpenCode Go's reading 2026-11-02): a Mac sample 0.06 s
  of processor time, a cached reading 0.14 s with half a second waiting for Go, a live reading 22 s; about
  30 s an hour in all. The known limits of the Claude API credits' report were left after five review rounds
  (2026-10-30). → *the sampler runs for the whole run.*
- **The first run across two computers** (2026-11-15), placed by hand, linked in T3. The two computers
  differed in what the run had to read from each of them: the model targets their T3 offered, the
  installed skill's version, and how their checkouts stood against the remote; and `run-watch` saw only
  the orchestrator's computer. Briefs travelled on a throwaway branch of the private state repository,
  commits on a run branch on the remote. → *[computers.md](../../../skills/long-horizon-orchestrator/references/computers.md):
  targets read per computer, a pre-flight there, the run branch, tasks elsewhere named `blind` on purpose.*
- **`delegate_task`'s wait is capped** (2026-11-20): T3's tool now says a wait lasts at most 45 seconds
  and a timeout does not cancel the child. Followed as written, the Fable second opinion's 15-minute wait
  would have been cancelled after 45 seconds; the orchestrator started it async instead, and its completion
  woke it. The same day a task read a wait that returned in seconds as elapsed time and stopped a free
  reviewer after 3 of its 15 minutes. → *second opinions, longer helper work and Neon run async; a wait only
  for a step of seconds; a helper's time judged from its thread's `createdAt`; Neon bounded by its count of
  calls, one at a time.*
- **Whole-diff fix-up looks failed to converge** (2026-12): sending every incremental fix-up to a fresh whole-diff
  look repeatedly surfaced unrelated findings across large branches, so 0 of 7 fix-ups converged in a recent
  run. → *scope incremental fix-up looks to everything since the last reviewed head plus all open findings
  (reserving whole-diff fresh looks for when the fix-up itself splits, implements a pre-recorded `approach changed`
  replacement architecture, or lacks a verified ancestor anchor SHA — including an amended first-look commit), with
  one extra scoped re-review round for 1–2 new, non-recurring surgical residual blockers inside the two-fix-up hard
  cap.*
- **Blocking question tools after approval** (2026-12): global instructions about calling a question tool when
  blocked could stall an unattended orchestrator thread mid-run. → *explicitly ban calling blocking question tools
  (`AskUserQuestion`, OrbOS `ask`, `request_user_input`) from the orchestrator thread after approval; tasks needing
  the owner stay `ready` in `watch.json` and the report while the run continues or finishes early.*
- **Unsettled superseded and no-merge threads** (2026-12): superseded threads after fix-ups or relaunches, finished
  no-merge tasks (studies, probes), and threads whose settle was refused while still running stayed open until the
  finish sweep. → *settle superseded threads on the launching wake and finished no-merge tasks on the verifying wake
  once idle; record `settle pending <threadId>` on refusal so `scripts/heartbeat` mechanically surfaces unresolved
  entries as `pending settles:` until cleared.*
- **Concurrent runs misclassified sibling VMs and builds** (2026-12): fuzzy lease-owner prefix matching allowed
  one run's prefixed owner to match another run's overlapping task ID, all-or-nothing VM lease checks suppressed
  unrelated VMs indiscriminately while unleased sibling VMs prompted `"stop it at the finish"`, and raw substring
  path checks misattributed sibling processes and sibling-prefix worktrees. → *auto-discover active sibling runs
  with liveness proofs, enforce strict `<run>/<task>` / `^<prefix>[-:]<task>($|-)` matching, persist bounded
  `vm_history` in `locks/state.json`, classify VMs per `(vkey, name)` into Mine / Another active run's / Unowned
  with a 10-minute debounce and diagnostic-only unowned wording, and unify boundary-safe `run_owned_pids` for `hog`.*
- **Opaque shared CPU lease saturation and silent clamping** (2026-12): silent `--minutes` clamping and exit-124
  timeouts without queue visibility caused tasks to rerun full build/test suites whole under CPU contention while
  concurrent orchestrators lacked a backpressure signal. → *expose effective config and queue depth/oldest-wait age
  in `lease status`, warn on `stderr` when explicit `--minutes` is clamped, include waiter counts and split guidance
  on exit 124, and emit a `lease cpu:` backpressure line in `run-watch` after 10 minutes of `waiters > slots`.*
- **Fix-up merges without finalized `review.json`** (2026-12): fix-up review folders holding markdown round reports
  without a finalized `review.json` could be missed until after reviewer threads were settled. → *emit a one-line
  `review:` cue in `run-watch` whenever a newly observed `merged <task>` has unfinalized `review*` markdown folders,
  and require every follow-up, split, or fix-up look to write and validate its own finalized `review.json` carrying
  `"prior"` before reporting.*
- **Non-convergence stops routed into extra patch passes** (2026-12): evaluating `"Only the last fixes unreviewed"`
  before checking why the gate stopped let recurring or non-decreasing stalls take another incremental pass instead
  of stepping back to a second opinion or a split. → *classify the stop reason first (`*Stopped: <cause>.*` /
  `check-next`), exclude every non-convergence stop from `"Only the last fixes unreviewed"` and from fix-up extra
  scoped rounds, drop `"One fix that removes code"`, and fall back strictly to whole-diff when an amended first
  fix-up look commit is no longer an ancestor of `HEAD`.*
- **Late environment-specific failures vs billed CI loops** (2026-12): deferring older-OS/VM or CI-only checks until
  finish let boundary-touching regressions pile up, while unbudgeted remote CI retries risked push-and-pray billing
  loops. → *declare an Environment-specific checks boundary table in the contract with hard billed-CI caps (default
  2–3 runs, final run budgeted first), run unbilled local VM checks early on boundary-touching heads or wave ends,
  coalesce billed CI to one canary after the first boundary-touching merge, reproduce failures locally/in VM before
  pushing a fix, and skip at finish only when the recorded tested SHA covers every boundary-touching commit on the
  integration head.*
- **Shared CPU saturation and long leased suites** (2026-12): concurrent runs inflating `cpu.slots` or rerunning
  whole suites after exit-124 timeouts amplified queue starvation. → *keep `cpu.slots` hardware-sized, cap combined
  build-heavy concurrency across active runs at `<= 2 × cpu.slots` while honoring `lease cpu:` backpressure, and run
  long suites piece-wise (compile once, enumerate authoritative inventory once, run disjoint `< 50%` `turn_minutes`
  shards on one immutable `HEAD`, reconcile `executed == enumerated`).*
- **Live-UI pasteboard and capture leaks** (2026-12): clipboard checks on the general pasteboard or full-screen /
  unfocused captures risked touching the owner's clipboard or capturing unrelated windows. → *require private named
  pasteboards, window-ID-only captures, frontmost-under-pointer verification before input gestures, and immediate
  deletion of stray captures.*
- **Retired-orchestrator reply loops and provider-400 thread corruption** (2026-12): bare acknowledgements or replies
  to retired/finished orchestrators woke dead threads unnecessarily, and consecutive provider `400` /
  `INVALID_ARGUMENT` failures on a thread that had already committed real progress risked stranding work as `failed`.
  → *enforce one-way `[one-way, do not reply]` orchestrator handoffs with no replies to retired threads, and recover
  consecutive provider-400 failures after real progress via a fresh `existing_worktree` continuation thread.*
- **Misspelled `usage_marks` keys silently disabled quota threshold alerts** (2026-12): `run-watch --update-watch` and
  per-wake `watch:` checks validated top-level `watch.json` keys but accepted arbitrary string keys inside
  `usage_marks`, so a shorthand or misspelled window name (such as omitting `_models_` or writing `5h` for
  `five_hour`) never matched `heartbeat`'s `f"{provider}.{window}"` lookup and never fired. → *validate `usage_marks`
  keys and numeric values against one canonical `USAGE_MARK_KEYS` table (plus observed `providers.jsonl` windows for
  known providers), refusing typos with nearest-name suggestions in `--update-watch`, warning per wake (and in
  `heartbeat`'s fallback) without crashing, and holding the table against `provider-usage` and references in tests.*
- **Rebase-only re-check shortcut displaced the pre-merge full check** (2026-12): in a multi-task run, the shared
  common file turned the clean-rebase re-check exception into the default and 17 of 19 code-task briefs omitted the
  full-check command; a deterministic lint failure landed on the integration branch, three subsequent merges stacked
  on a red branch for nearly three hours, and fixing it consumed a standing-VM slot plus a 33-minute follow-up task.
  → *declare the contract's full-check command in `contract.md` and unconditionally in `briefs/common.md`, require
  every code task to pass it on the final head of its own commits for each merge or milestone (invalidating an earlier
  pass on any later own commit and reserving quick/targeted checks strictly for a later clean rebase), require a
  machine-checkable `Full check: <command> PASS on <sha>` (or `Full check: none (docs/read-only)`) line in each
  handoff, gate merge verification on it, and emit a `full-check:` cue in `run-watch` whenever a merged task's handoff
  lacks a valid line.*

### The owner's decisions

Rules that are the owner's choice, with when they made it:

- **2026-10:** Codex's computer use is stronger, so its steps go there; from 2026-10-28 on GPT-6.1 Terra,
  which is cheaper than Sol and faster at computer use. (Replaced on 2026-12-01, below.)
- **2026-10-16:** fast helpers are used freely for research and retrieval, and only two of OpenCode's free
  models are good enough for it. Simple, fully specified steps go to them too (2026-10).
- **2026-10-17:** bounded harder sub-tasks may go to Gemini 4 Argon, within a budget.
- **2026-10-30:** a task on a free model moves along the free and low-cost pool always, and then to a paid
  model without asking ("the run is mostly on paid subscriptions anyway"). The owner's API account had no
  payment method then, which is what makes the API credits safe to use.
- **2026-11-01:** OpenCode Go backs up the free tier, and a whole task given to that pool starts on Go.
- **2026-11-11:** Fable only "when the demand is such that it would probably clearly be the best, but
  otherwise, for most even complex tasks, Opus is more than good enough".
- **2026-11-12:** "we can more easily use medium reasoning than what we would normally use", with high kept
  for demanding tasks; Fable's budget stays a quarter of what is left of its week; the one-call heartbeat is
  T3's only; and for a task's options, "one image with the options should be enough, not this huge list of
  images with the same options in many different images".
- **2026-11-13:** Gemini 4 Hydrogen replaces Gemini 3.8 Flash as Antigravity's fast helper and takes harder
  sub-tasks before Argon; the orchestrator asks Fable for a second opinion on its hardest decisions.
- **2026-11-15:** a run may place tasks on another linked computer, to keep the daily one free or spare a
  weak one, and its tasks may push narrow, named run branches; whether runs default to the always-on
  computer is left open.
- **2026-11-21:** on Google AI Ultra (from Pro), Gemini 4 Neon takes the advanced sub-tasks and Argon is
  dropped ("Argon is anyways not the good option for the Gemini lineup"); Hydrogen stays for "cheap, fast
  tasks", and Claude stays the daily driver, since Ultra's usage "is still not there what I have with
  Claude".
- **2026-11-22:** helpers and second opinions follow `delegate_task`'s 45-second wait ("Apply this also on the next run").
- **2026-11-22:** Claude Max 20x and Google AI Ultra ($200) operate as peer primary subscriptions (relaxing "home harness first"); weekly limits or weekly budgets may spill queued or running tasks once per running task between peer primary subscriptions via clean handoff (while 5-hour resets pause on the same thread, and small plans never absorb primary tasks); fast helpers prefer Hydrogen first while its 5-hour window is under ~85% and the Gemini weekly budget has room; Antigravity's `claude_and_gpt_models` bucket carries Claude reviews (under ~80%) and optional bounded Claude tasks (never `GPT-OSS 120B`); Fable 5.2 stays the only orchestrator second-opinion model; plain `gemini-4-neon` at `xhigh` replaces `Orchestrator (Neon)` in `review-gate 8.6.0`.
- **2026-11-26:** plain `gemini-4-neon` (`high`, or `xhigh` with a named benefit) replaces `gemini-pro-orchestrator-neon` (Orchestrator (Neon)) for all Antigravity primary tasks after a 33-task trace analysis showed Orchestrator (Neon) ran ~75% of tokens on Hydrogen while prompt-cache misses on model switches erased the price discount.
- **2026-12-01:** computer use no longer prefers Codex. Codex's plan has the lowest usage limits of the
  owner's subscriptions, so the larger ones, Claude and Antigravity, do computer use by default with Cua
  Driver from the task's own harness; Codex's computer use, which "might be better", is tried only as a
  fallback for a step their attempt failed, logged with that failure. The graded comparison of 2026-11-25
  (below) supports it: Cua Driver from Claude Code or Antigravity did nearly as well as Codex (21/24 against
  23/24), and only Cua Driver saw the app's own panels. The review gate's visual look follows: Claude or
  Gemini reviewers first, Sol as the fallback.
- **2026-12-01:** "fix the cause, not the case" is a rule every task gets: the owner asked that every fix
  "investigate and fix the underlying cause", not "ad hoc … quick and dirty fixes that only apply to one
  specific case", as "a very important principle … generalized to all kinds of things you do, and all
  agents do".
- **2026-12-05:** the owner widened that principle so fixes must also follow best-practice architectural
  design rather than adding another special case beside earlier ones when one cause keeps producing new
  cases (making one classifier, one owner, or one rule per class, with reviewers flagging another special
  case added to a family as a follow-up at least unless named a stopgap).
- **2026-12-18:** Gemini Helium (`gemini-helium`, `high`) replaces Gemini 4 Hydrogen (`gemini-4-hydrogen`, `high`) as Antigravity's fast helper. Published standard-tier API rates for `gemini-helium` in `scripts/run-costs`'s `FALLBACK_PRICES` (used only when absent from LiteLLM's cached price table) come from [Google Cloud Vertex AI Generative AI pricing](https://cloud.google.com/gemini-enterprise-agent-platform/generative-ai/pricing) (checked 2026-12-18, standard tier, 1M-token context window, matching LiteLLM's `vertex_ai/gemini-helium` listing): $1.50 / 1M input tokens, $0.075 / 1M cached-read input tokens, and $7.50 / 1M output tokens (including reasoning tokens) — the same API rates as `gemini-4-hydrogen`.
- **2026-12-22:** Antigravity moves from Google AI Ultra ($200) to Google AI Pro ($20), so Claude models on `claudeAgent` are the only primary task agents. This ends the peer-primary routing and spillover of 2026-11-22 and the Antigravity primary tasks of 2026-11-26: Antigravity joins ChatGPT Plus, OpenCode Go and Copilot as a small plan, for reviews and bounded helpers. Points measured on Ultra (next section) are a floor on Pro, whose windows are smaller; Pro isn't calibrated yet.

### Ultra $200 calibration observations and dual-primary routing (2026-11-22, superseded 2026-12-22)

- **Antigravity `claude_and_gpt_models` bucket:** owner-approved initial Ultra $200 estimates put an Antigravity Sonnet 5.5 `high` review round at ~0.8 percentage points of `claude_and_gpt_models_weekly` (~1.15 pt of `claude_and_gpt_models_five_hour`) and an Antigravity Opus 5.5 `high` review round at ~3 pt weekly (~6 pt 5h). The bucket comfortably absorbs many code reviews under the ~80% cutoff while sparing Claude Max, whereas full Opus coding tasks on Antigravity should be budgeted conservatively until calibrated on full tasks. Antigravity exposes `thought_level` up to `high` on its Claude models (never `xhigh`), and `GPT-OSS 120B` stays excluded from reviews and primary coding tasks.
- **Antigravity `gemini_models` bucket:** owner-approved initial Ultra $200 sizing defaults put `gemini-4-neon` / `gemini-pro-orchestrator-neon` primary tasks at ~0.5 pt of `gemini_models_weekly` per task-hour and plain `gemini-4-neon` `xhigh` reviews at ~0.2–0.3 pt per review round (beside the earlier 2026-11-21 mixed-benchmark observation of ≤0.65 pt/review across Neon/Orchestrator runs), superseded by the owner's profile calibration once populated.
- **Hydrogen-first fast helpers and 85% Light cutoff:** on Pro (2026-11-13 probe), a ~28,000-input-token Hydrogen call consumed ~0.2 pt of `gemini_models_five_hour` (~0.1 pt weekly); on Google AI Ultra ($200), calls take less, leaving ample room to run Hydrogen ahead of OpenCode's free and Go tiers until `gemini_models_five_hour` reaches ~85% or `gemini_models_weekly` hits its run budget (matching `review-gate 8.6.0`'s 85% Light cutoff).
- **Peer weekly-limit spillover:** while short 5-hour resets pause cleanly in place to preserve context, weekly limits or exhausted run budgets can sit hours or days from reset; allowing queued tasks and at most one clean handoff per running task between peer primary subscriptions prevents multi-day stalls when the peer primary subscription has room.

### Antigravity conversation database schema (2026-11-22)

Verified read-only against Antigravity `1.5.14` across 232 local conversation databases under
`providers/antigravity/*/antigravity-acp/conversations/*.db` for `scripts/run-costs`:

- **Tables:** `gen_metadata(idx, data)`, `steps(idx, metadata)` and `trajectory_metadata_blob(id, data)` (SQLite WAL mode).
- **Protobuf wire layout:** `gen_metadata` wraps the generation message in root field 1 (model ID field 3, model names fields 19 and 21, primary usage field 4, repeated retries field 17 → usage field 2, timestamp field 9 → field 4); `steps.metadata` holds the model object in field 24 (ID field 1, names fields 12 and 8), primary usage field 9, repeated retries field 28 → usage field 2, and timestamp field 8 (fallback field 1); `trajectory_metadata_blob` carries a fallback timestamp in field 2.
- **Usage message fields:** 1 (`modelId`), 2 (uncached input), 3 (total output), 4 (cache creation), 5 (cached input), 9 (reasoning), 10 (completion), with total output equal to `max(field 3, field 9 + field 10)` so reasoning is not double-counted; merge/dedupe IDs in UTF-8 fields 11, 12 and 7.
- **Observed invariants:** in 5 multi-turn conversations totaling 653 generations (249, 47, 85, 206, 66 rows), fields 11 and 7 were strictly 1-to-1 per generation (never shared across distinct turns) while matching across `gen_metadata`, retries and `steps`; field 12 did not appear in the 232 sampled `1.5.14` databases (`0` rows) and is kept as a defensive merge key; every `gen_metadata` row without a row timestamp matched a `steps` row carrying one (`2,946` matched, `0` unmatched across 60 recent databases); Orchestrator (Neon) databases recorded both orchestrator turns (`1537`, `gemini-pro-orchestrator-neon`) and worker turns (`1669`, `gemini-flash-worker-agy` / `Gemini 4 Hydrogen (Orchestrator)`). Known numeric model IDs observed: `1320` (`gemini-3.8-flash`), `1402` (`claude-opus-5-5`), `1405` (`claude-sonnet-5-5`), `1525`/`1530` (`gemini-4-hydrogen`), `1532`/`1535` (`gemini-4-neon`), `1537` (`gemini-pro-orchestrator-neon`), `1669` (`gemini-4-hydrogen-orchestrator`).
- **Drift handling:** if a future Antigravity release changes table or field numbers, malformed wire payloads are counted and flagged, and threads whose records lack row timestamps or known model names are flagged incomplete rather than reported as a clean `$0.00`.

### Wakes, the owner's settings and a run waiting behind (2026-11-26)

- **Settings drift, three runs running (2026-11-22 to 25):** a test build changed the owner's app settings
  in two runs; once the change was judged the owner's own and left, once it was noticed only hours later,
  when a merge prompted a manual comparison. The rule to compare on every wake was in the skill, but the
  heartbeat didn't run it, so wakes skipped it. Hence `run-watch`'s `settings` line.
- **A run told to start after another (2026-11-25):** it polled every 30 minutes for about 12 hours, while
  the run ahead had been down to its last task, in another repository, for over 7 of them. The owner's
  later word: the waiting run "unnecessarily used the heartbeat for the entire time of the previous run …
  it just uses unnecessary credits". Hence a waiting run that schedules nothing, and the leader's
  `next-run` line.
- **Computer use (2026-11-25), a graded comparison of 8 tasks × 3 seeds:** Codex's own computer use scored
  23/24 and was fastest; Cua Driver from Claude Code (Opus), from Antigravity Neon and from Hydrogen each
  scored 21/24, every Cua loss the same double mouse-down on a drawn canvas (background delivery). In the
  run's real checks, Claude Code with Cua Driver verified 9 of 11; Codex couldn't see a non-activating
  panel of the app and twice fell back to Cua Driver, and Codex's 5-hour window ran out under reviews, at
  about 1% a computer-use run. One day's numbers, with one seed for some models.
- **The heartbeat's tool reads:** an idle T3 heartbeat cost one script call plus a paginated
  `t3_thread_list` and a `t3_thread_read` for each running subagent and Antigravity task. T3's state
  database holds the same facts: read-only on 2026-11-26, `orchestration_v2_projection_runtime_requests`
  had 45 rows (`kind` `command` or `user_input`; `status` `pending`, `resolved`, `cancelled` or `expired`),
  and the parent of 3,810 of 4,709 threads was in their `payload_json` (`$.lineage.parentThreadId`), with
  `orchestration_v2_projection_subagents` linking delegated children too.
- **Waking without the model (2026-11-26):** in a Claude Code thread in T3, a background command that slept
  20 seconds and exited after the turn had ended started the next turn about 5 seconds after its exit. A
  detached process started from an Antigravity turn in T3, calling `acp-mcp-call t3_thread_send` 75
  seconds after that turn ended, got HTTP 401: the credentials in a turn's environment end with the turn,
  so Antigravity and Codex orchestrators keep the scheduled heartbeat. One `watch-wait` loop (heartbeat with
  `run-watch` and the T3 read, one running task) used 1.8 s of processor time (1.4 s user, 0.45 s
  system) in 1.7 s, at most 60 MB; every 5 minutes that is about 0.6% of one core, and nothing while it
  sleeps.
- **Plain `gemini-4-neon` vs. `gemini-pro-orchestrator-neon` (2026-11-26), 33 Antigravity coding tasks at
  `high` (2026-11-22 to -26; 13,373 tool calls, 1.89B tokens; 19 timed tasks totaling 56.7 active hours):**
  plain `gemini-4-neon` (17 tasks; 2,987 tool calls; 0.42B tokens; 11 timed = 17.1 h) ran 100% of tokens on
  Neon in one unbroken context with a **96.6%** prompt cache hit (`0.47M` uncached input tokens per 100 tool
  calls) at **$4.63** per 100 tool calls at API list prices (`$6.83/hr`, 145 tool calls/hr).
  `gemini-pro-orchestrator-neon` (16 tasks; 10,386 tool calls; 1.47B tokens; 8 timed = 39.6 h) ran in a single
  thread (`0` sub-trajectories, `0` concurrent calls within 2 s) switching between Neon (`1537`) and Hydrogen
  (`1669`) **433 times** (~27× per task), placing **74.5%** of tokens (63.9%–82.8% on every task; 73.3% of
  turns) on Hydrogen and **25.5%** on Neon. Because prompt caches are not shared across models, cache hit fell
  to **91.0%** (`1.27M` uncached input tokens per 100 tool calls — **2.7×** plain Neon, with 33.7% of all
  uncached input occurring directly on model switches), leaving API-list cost at **$4.58** per 100 tool calls
  (`$7.86/hr`, 172 tool calls/hr) — within 1% of plain Neon despite Hydrogen's half-price token rate (at 96.6%
  cache hit it would have been `$3.17` per 100 tool calls: `+$1.41` cache-miss tax vs. `-$1.46` discount).
  Both used ~0.4–0.6 points of `gemini_models_weekly` per task-hour on Ultra $200. → *plain `gemini-4-neon`
  (`high`, or `xhigh` with a named benefit) takes all Antigravity primary tasks; `gemini-pro-orchestrator-neon`
  is retired from task routing (`long-horizon-orchestrator 5.20.0`; Antigravity primary tasks superseded
  2026-12-22 by `5.61.0` after downgrading to Google AI Pro $20 — see above).*

### Leases and live flag-recovery checks (2026-11-27)

- **Two concurrent uses of one resource under one lease owner:** when a task holds one slot of a shared
  resource for a long-running check and queues a whole-resource measurement under the same owner name while
  another task waits, `lease` treats the second acquire as that owner's turn ending and releases the first
  slot, allowing the waiter onto the resource while the first check is still active and forcing repeated
  measurements. → *concurrent uses of one resource by the same task each take their own owner name
  (`<owner prefix><your task ID>-<use>`), and `run-watch`'s `next-run` lease check matches that suffix.*
- **Review-gate flag withdrawn on a stale sampled reading:** when the usage sampler reports a provider's
  window well below a live reading across multiple heartbeats, withdrawing a review-gate state such as
  `Codex is short` on the sampled figure alone causes the flag to flap back on shortly after, adding extra
  steers and risking reviews against the reserve. → *withdraw or step down a review-gate state only after a
  live reading (`scripts/provider-usage --only <provider>` with a live `source`, not a cached fallback)
  confirms the recovery; a sampled reading alone never withdraws one.*

### Live UI verification and visual review (2026-11-28)

- **Offscreen capture masking an overlay collision on system chrome:** in an overnight run, a desktop UI task placed a custom overlay control directly over a system-drawn control. Four layers missed it: (1) the task's offscreen capture rendered an unmounted state where the system-drawn control never appeared, and its offscreen window check never triggered interactive hover chrome; (2) a concurrent run dropped the `screen` lease to avoid sharing it, and the skill told tasks to prefer offscreen renders and merge anyway under "Couldn't check" when a real-screen check could not run; (3) `review-gate` was code-only and never showed captures to multimodal reviewers; (4) `pictures/` was framed as report decoration ("prefer pictures your checks already made") rather than a verification gate. → *`long-horizon-orchestrator 5.21.0` paired with `review-gate 8.8.0`: invert the default for visible UI changes to `Live UI check: required` classified in the contract (offscreen allowed only when all pixels are project-drawn, no input/time is needed, and the shipped view tree is rendered); define live by the running build, real input, and compositor/browser capture; keep evening-run review-before-screen ordering with a post-capture `"visual look"`; share `screen` across concurrent runs rather than dropping it; gate merges (including clean rebases that touch window-drawing files and stacked dependents) on `"live UI check pending"` (retrying lease contention once, never scheduling waits for a locked screen) and verify recorded handoff facts on merge with orchestrator inspection before merge only as fallback when no eligible reviewer could open the captures.*

### Keep-awake before discovery (2026-11-29)

- **A display timer that ran out during the contract:** in one run the owner approved in advance and stepped away with display sleep set to 10 minutes. Discovery and the contract's second opinion took 19 minutes before the keep-awake started; the display had turned off at minute 14, the session then read locked (`CGSSessionScreenIsLocked` true) although automatic screen lock was off, and `caffeinate -d` started afterwards couldn't wake it. All five tasks with live UI checks stopped at `ready` with the check pending.
- **T3's deferred tools:** before T3 Code 0.1.14, an Antigravity orchestrator's eager tool budget (about 28 KB) dropped 22 of T3's 91 tools, among them `html_render`, `delegate_task`, `t3_thread_launch` and `schedule_task`, so the run fell back to `acp-mcp-call`; one `acp-mcp-call html_render` wrapped in `python3` was never turned into a drawn page, and the run map didn't show. T3 Code 0.1.14 declares a few tools up front and defers the rest behind `tool_search` and `tool_call`.

→ *long-horizon-orchestrator 5.22.0 (owner, 2026-11-29, `L-CR5Y` and `L-DGM5`): start the display keep-awake before discovery when approval comes in advance, check the session's lock state before launching screen tasks, and prefer T3's deferred tools over `acp-mcp-call`, which runs only as a top-level command.*

### Post-run efficiency audit and finish ordering (2026-12-05)

- **`skill-evolution` ran before `run-costs` and `run-charts`:** in a 9-task run where every task passed and merged, `skill-evolution` returned zero proposals at finish step 6 while step 8 later revealed that reviews took ~40% of total run cost, review+fix took ~2× longer than implementation, two-thirds of tasks ran 1–4 zero-blocker follow-up rounds, and all 9 tasks defaulted to `Deep`.

→ *long-horizon-orchestrator 5.27.0 paired with skill-evolution 1.4.0 (owner, 2026-12-05, `L-Q4C8`): finish step 6 takes the final usage snapshot, fetches remote samples/costs, stops the sampler, and runs `run-costs --to <now>` and `run-charts` (`costs.json` and `facts.json`) before step 7 runs `skill-evolution`'s post-run efficiency audit and updates/pushes the provider profile; step 8 then checks authorized external posts and writes the final report, and step 10 sets `"finished"` in `watch.json`.*

### Full checks repeated during a task (2026-12-23)

- **Tasks ran the full check while they were still working:** in a run of Claude Opus 5.6 task agents, 12 tasks had recorded 61 full checks before the run was over, up to 11 on one task, at about 6.7 minutes each through the shared `cpu` lease. The run before had 20 across 10 tasks. Task size, milestones and how checks were recorded differ, so it isn't a clean comparison.

→ *long-horizon-orchestrator 5.62.0 (owner, 2026-12-23, `L-GCB3`): only the tests of what changed until the review gate passes, then the full check once on the commit to merge.*

## Outside sources

- **Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)**
  (Justin Young, 26 November 2025):
  - Each new session starts with no memory, and compaction alone wasn't enough. What worked: a progress file
    and git history that every session reads first, and one feature at a time.
  - Two failures: building too much at once and running out of context midway, and later sessions that saw
    progress and "declare the job done" with features still missing.
  - The agent marked features complete after unit tests or `curl` checks; telling it to test "as a human
    user would", through a browser, substantially improved the results.

  → *the ledger and handoff files a fresh context resumes from; one coherent objective per task with checks
  that prove it; a report checked against git before it is believed; checks on the real screen.*
- **Anthropic, [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps)**
  (Prithvi Rajasekaran, 24 March 2026):
  - Agents rate their own work too highly; a separate evaluator helped, once its prompt made it skeptical.
  - A solo run took 20 minutes and $9 and its core feature didn't work; the three-agent harness took 6 hours
    and $200 and worked noticeably better.
  - Parts of the harness stopped earning their cost as models improved (context resets after Opus 4.5, the
    sprint structure after Opus 4.6): "find the simplest solution possible, and only increase complexity
    when needed."

  → *review by agents that didn't write the change ([review-gate](../review-gate/evidence.md)); the run's
  expected cost in the contract; a version per skill, so a rule that stops helping can be found and
  removed.*
- **Anthropic, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)**
  (Addy Osmani, 16 November 2026):
  - A separate grader checking Claude's work against a rubric "improved task success by up to 10 points over
    a standard prompting loop, with the largest gains on the hardest problems" (internal testing on structured
    file generation; no task count or model given).
  - Checks are what allow parallel work: "Without them, you can really only run one or two Claudes at a
    time… With them, you can run dozens or hundreds in parallel." "A passing review on an out-of-date commit
    means nothing"; "Running the app end to end matters more than tests"; "If a check is still failing after
    three rounds, Claude stops and brings in a human."

  → *checks seen passing on a task's final commit before it merges; review by agents that didn't write the
  change; checks on the real screen; a review that doesn't converge stops and goes to the owner.*
- **Anthropic, [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)**
  (21 December 2026): suggests telling Opus 5.6 "Run the tests for what you changed, once. Run the full suite
  once at the end. Don't benchmark, compare old and new, or re-run passing tests unless I ask", with an
  exception for "a bug that's hard to reproduce, or a risky change like a migration". Advice, with no numbers.

  → *the common file's `full-check` rule: one full check per merge, after the review gate.*
- **Anthropic, [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/)**
  (Lance Martin, 8 December 2026), with linked [Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5), [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), and [Claude API `harness-audit`](https://github.com/anthropics/skills/tree/main/skills/claude-api):
  - On a 44-ticket support-desk benchmark with Claude Opus 5.5: requiring specialist fact-finding delegation raised average cost per ticket by ~55% over offering the specialist optionally; a per-tool-call reviewer raised cost ~89% with no accuracy gain; a verification ritual raised cost ~23% with no accuracy gain; an effort booster ("be extra careful") raised cost 11%; and a 6,000-token budget countdown left 41% (37/90) of late-shift tickets resolved across 18 shifts against 100% (90/90) with a 40,000-token countdown as Claude stopped early and wrote uncollected handoff notes.
  - In Anthropic's Fermat's Last Theorem formalization, a later run starting with parts of the earlier proof replaced Prove2Me ("a platform that organized how agents split and tracked the work", run with an internal model comparable to Fable 5.1) with general tools (git and a shared SQL database) and an early Fable 5.2, finishing faster using one-third of the output tokens.
  - Advises giving unattended runs an explicit path to report task or environment problems (missing files, broken credentials, silent tool failures), showing real resource limits rather than hiding or undersizing them, and noting that Opus 5.5 paces parallel subagents faster when shown elapsed time against a budget (`elapsed 340s / 1200s`). In Anthropic's Fable 5.2 testing on small coding tasks, adding the ownership sentence ("You are the owner and long-term maintainer of this codebase, and its design is up to you.") raised duplicate-code consolidation from under 10% to about 75%, while raising output tokens 70–80% and adding unasked changes; in a separate test where "No drive-by refactors, renames or cleanups" also appeared, consolidation still happened in more than half of runs.

  → *single-agent tasks without mandatory internal specialist delegation, final completion gates instead of per-step evaluators, general tools (git/shell), explicit `blocked` / `"Couldn't check"` problem reporting in unattended runs, and real budget/quota visibility in briefs and contracts.*
- **Anthropic, [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)**
  (Addy Osmani, 21 December 2026), a vendor's guide to its own model, with no measured figures on these points:
  - Opus 5.6 "does more checks than Opus 5.5 and waits for them to finish, so some tasks take longer". Its suggested
    project rule: "Run the tests for what you changed, once. Run the full suite once at the end. Don't benchmark, compare
    old and new, or re-run passing tests unless I ask.", and "For a bug that's hard to reproduce, or a risky change like a
    migration, check as much as you need to."
  - "Start with medium effort, which is the default. The levels don't map across models, so whatever you ended up using
    with Opus 5.5 should be retested." Its table starts common features and bug fixes on "Opus 5.6 at medium".
  - "Fable 5.2 is still our choice for leading other agents and for days of unattended work."
  - It advises a full problem with a way to check the result, and key rules written in the instruction file "rather than
    relying on another agent to relay them".

  → *when the full check runs; a task's reasoning level, medium for well-specified work and, as a trial of five tasks since the
  guide gives no figures, for common features and known-cause bugs, high for demanding work; briefs
  that state the outcome and its checks; rules every task needs in the common file. It argues against an Opus orchestrator
  for long unattended runs, without figures.*
- **Anthropic, [Our PRs doubled every 45 days. Here's how code review kept up.](https://claude.dev/blog/our-prs-doubled-every-45-days/)**
  (Mohamed Hegazy, 8 December 2026), across web, desktop, mobile, and CLI repos:
  - As weekly merged changes grew >12× in 23 weeks (>7× June–October), reverts per 1,000 merged changes dropped by about two thirds (4.9 → 1.6), claude.ai web median first-push-to-production fell from 21 hours to 8 hours (approval wait 5h → 2h, land-to-prod 11h → 4h), and `PR Steward` coordinated post-approval conflict resolution and test fixes around `main` (waiting when `main` is broken rather than having every branch try to fix it).
  - Cites **Fiona Chen and James Stratton, [Artificial Intelligence in the Firm: Bottlenecks in Software Production](https://fion.ac/jellyfish.pdf)** (Harvard University, 19 November 2026, preprint; two authors, cited for its 655-firm, 720,542-worker scale): AI coding agents increased PRs opened by an additional 35.7% (with calibrated model coding productivity up 73.7%), yet review submission-to-merge time rose 56.1% because review stayed human-bottlenecked even where 79.1% of firms used AI review tools.

  → *keeping `main` clean with serialized fast-forward merges so broken `main` never stalls parallel branches, automating review gates to avoid a human review bottleneck, and feeding post-run outcomes back through `skill-evolution`.*
- **Anthropic, [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/engineering/building-c-compiler)**
  (Nicholas Carlini, 5 February 2026):
  - 16 agents, nearly 2,000 sessions over two weeks, just under $20,000, a 100,000-line compiler. Each agent
    worked in its own container against a shared git upstream and claimed a task with a lock file; there was
    no orchestrator.
  - The tests did most of the work of keeping agents on track; late on, new features kept breaking old ones
    until stricter CI stopped such commits.
  - Long test output polluted context (fixed with a few lines of output and details in log files); agents
    couldn't judge elapsed time and spent hours on test runs; once all were stuck on one large bug, more
    agents didn't help until the work was split into independently testable pieces.
  - Passing tests can be mistaken for a finished job; the author was left "uneasy" about autonomous code.

  → *tasks that are independent pieces, each with its own checks; the full checks on the final commit before
  a merge; logs kept in the run directory, not in the conversation; time-bounded leases and waits; the
  orchestrator, not the tasks, chaining dependents.*
- **Cursor, [Towards self-driving codebases](https://cursor.com/blog/self-driving-codebases)** (Wilson Lin,
  5 February 2026, which extends [Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents),
  14 January 2026) and **[Agent swarms and the new model economics](https://cursor.com/blog/agent-swarm-model-economics)**
  (Wilson Lin, 20 July 2026):
  - Agents that coordinated through a shared file with locks failed: "20 agents would slow to the throughput
    of 1-3 with most time spent waiting on locks", and "more prompting didn't help". What worked was a root
    planner that "does no coding itself" and workers that each own one task on their own copy of the
    repository, don't talk to each other, and send a handoff to the planner. An integrator for quality
    control and conflicts "quickly became an obvious bottleneck" and was removed. The system ran for a week,
    peaking at about 1,000 commits an hour.
  - "Constraints are more effective than instructions." A single small error "would cause the whole system
    to grind to a halt". One agent alone "frequently stopped to proclaim success despite being far from it",
    and the January post still needed "periodic fresh starts to combat drift and tunnel vision."
  - Rebuilding SQLite in Rust from its 835-page manual, with frontier models planning and cheaper ones
    working, workers carried "at least 69% of the tokens, and over 90% in most". Costs ran from $1,339 (Opus
    4.8 planning, Cursor's own Composer 2.5 working) to $10,565 (GPT-5.5 alone). At four hours the new runs
    passed 73–85% of a test suite they were never shown, and every new configuration later passed all of it.
    "Few moments in a large task genuinely require frontier intelligence."

  → *the orchestrator plans, routes and verifies but writes no task's code; each task on its own worktree,
  reporting through its handoff; tasks that merge themselves, not through the orchestrator; leases with
  bounded holds; rules enforced by scripts and checks rather than prose; a fresh context for each task; fast
  helpers for fully specified steps.* Cursor checks less before each commit than we do: see below.
- **Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)**
  (Jeremy Hadfield and others, 13 June 2025):
  - An Opus lead with Sonnet subagents beat a single Opus by 90.2% on Anthropic's research eval; token usage
    alone explained 80% of the variance, and multi-agent systems used about 15× the tokens of chat. (dated:
    measured on Claude Opus 4 and Sonnet 4.)
  - Each subagent needs an objective, an output format, guidance on tools and "clear task boundaries"; vague
    briefs duplicated work.
  - It fits poorly where agents share context or depend on each other: "most coding tasks involve fewer
    truly parallelizable tasks than research."

  → *a brief with the objective, the checks, the boundaries and the report's form; the contract's usage
  estimate; dependent tasks that start only after their prerequisite merges.*
- **Cognition, [Don't build multi-agents](https://cognition.com/blog/dont-build-multi-agents)** (Walden
  Yan, 12 June 2025) and **[Multi-Agents: What's Actually Working](https://cognition.com/blog/multi-agents-working)**
  (Walden Yan, 22 April 2026):
  - 2025: share full context, because every action carries implicit decisions; two subagents each building
    half of a game made parts that didn't fit.
  - 2026: those observations "still hold today for parallel-writer swarms". What works are "setups where
    multiple agents contribute intelligence to a task while writes stay single-threaded": a reviewer that
    shares no context with the coder (Devin Review "catches an average of 2 bugs per PR, of which roughly 58%
    are severe"), a stronger model the agent calls as a tool, and a manager that spawns child agents. Such
    managers "default to being overly prescriptive", and agents "assume they share state with their children
    when they don't".

  → *one task per coherent objective, its writes on one agent and never split across agents; reviewers and
  helpers that add judgment, checked by the agent that asked; a dependent's brief says what its predecessors
  added, since tasks share no state.*
- **Mediratta, Xiao, Stone, Biswas and Stengel-Eskin (The University of Texas at Austin, NVIDIA), [Decentralized Multi-Agent Coordination and Communication in Shared Codebases](https://arxiv.org/abs/2611.00314)**
  (ParallACT; preprint, 30 October 2026): 155 instances where two agents change one codebase at once, across
  "seven configurations of agent harness and model". Against one agent doing both changes, joint pass rates
  for Claude Opus 4.8 drop "from 62% to 16% on contradictory instances" and "from 86% to 57%" on
  complementary ones. "Simply telling an agent that a peer exists does not help significantly", and a
  communication channel "recovers only a small part of the performance", at "2.23/1.39 times" the single
  agent's effective token cost. The authors argue against a central orchestrator for their setting, as "a
  single point of failure"; the skill's answer is under "A run without an orchestrator worked" below.

  → *a separate worktree for each writing task; one task per coherent objective, its writes on one agent; a
  task that needs another's code starts only after that predecessor is merged.*
- **Chang, Ma and others (Shanghai Jiao Tong University, Tongji University), [Switch-SWE: Do Coding Agents Hold Focus When Switching Between Unfinished Tasks?](https://arxiv.org/abs/2611.02017)**
  (preprint, 1 November 2026): 200 tasks from 19 Python repositories, each run once uninterrupted and once
  with four other unfinished tasks of the same repository interleaved in the same session, each task keeping
  its own checkout. "Across 7 coding agents, interleaved unfinished work produces an average focus-task
  resolution gap of 11.5 percentage points, ranging from 6.0 to 15.0", with "cross-task requirement
  confusion and loss of task state" as the recurring causes; Claude Opus 5 in Claude Code had the highest
  uninterrupted rate, 53.5%. → *each task its own agent and thread, never one agent working through several;
  the orchestrator does no task's work.*
- **Anthropic, [Building agents: When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)**
  (Diane Sarkis, 22 October 2026):
  - In several enterprise deployments, one agent with skills often beat both a single prompt and a design
    with subagents; one customer's single loop ran "roughly 2x faster" than its multi-agent harness.
    Handoffs lose context, and specialists multiply into overlapping prompts with conflicting rules.
  - Subagents still fit when one loop measurably degrades from context bloat, when tasks run in parallel
    "with fresh context windows that can be discarded once the task is done", or when one agent can't choose
    its tools or its instructions conflict. A subagent that stays is best called as a tool by the main agent.
  - On a sample support agent, folding one subagent into another "broke a process that had been passing",
    and the break showed "in one run out of two": measure, change one thing at a time, keep what holds up.

  → *a task is an agent of its own only as an independent piece with a fresh context, discarded after its
  merge; reviewers and helpers are called by the task, which keeps the work and judges what they return;
  procedures in skills, loaded when needed; skill changes proposed a few at a time, each a version, so one
  that hurts can be found.*
- **DeepSeek Harness team, [Exploring Super-agent Design: Towards a More Autonomous Agent System](https://x.com/DeepSeekHarness/status/2116857257245987236)**
  (Yujia Qiao and others, 1 November 2026; an article on X, machine-translated from Chinese, on design ideas
  rather than shipped features):
  - A long-lived Router handles every exchange with people and dispatches tasks, and "is designed not to
    execute tasks itself"; each Worker has an isolated context and one task, and reports to the Router, never
    to people. In their experience, "a person can usually follow only 3 to 5 active sessions at once."
  - A small ablation (about 300 chat and CI messages with about 20 work requests, coding simulated by a tool
    that only takes time, five runs per design, which the authors call "indicative only"): the two-level design finished tasks in 12.4 minutes at p50 and 15.7
    at p95. One session with a subagent tool and a neutral prompt never delegated in five runs and reached
    29.5 minutes at p95; with a delegation-first prompt it delegated in four of five, and in the fifth judged
    the work "small" and did it itself. The two-level design used more cache-read tokens.
  - An independent Watchdog session, driven by scheduled messages, handles infrastructure failures and judges
    "whether each Worker is making substantive progress or drifting from the overall goal", because "Many
    anomalies are not crashes". Session state is kept apart from the compute that runs the loop, so a restart
    loses nothing.

  → *the orchestrator does no task's work and is the one voice the user hears; every task its own agent by
  the skill's rule, not the model's judgment in the moment; the heartbeat as the run's control loop; the
  ledger as state that outlives any turn.*
- **Kim, Gu and others (Google Research, Google DeepMind, MIT), [Capable language models can outgrow the benefits of collaboration](https://doi.org/10.1038/s42256-026-01268-y)**
  (Nature Machine Intelligence 8, 1157–1172, 24 July 2026; preprint [Towards a science of scaling agent systems](https://arxiv.org/abs/2512.08296),
  v3 8 April 2026, [blog](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)
  28 January 2026, whose 180 configurations predate the revision): 260 configurations, six
  benchmarks, five architectures, three model families. Figures from the journal version:
  - Against a single agent, results ran from +80.8% on structured financial reasoning to −70.0% on
    sequential planning.
  - Independent agents amplified errors 17.2×; a central coordinator held it to 4.4×.
  - On SWE-bench Verified every multi-agent architecture did slightly worse than one agent (centralized
    −2.6%, independent −12.8%). A threshold near 45% single-agent accuracy, past which adding agents tends to
    hurt, predicted the sign of the gain in 94% of 16 SWE-bench Verified and Terminal-Bench configurations;
    the authors present it as a selection rule, not a scaling law.
  - (dated: measured on GPT-5, Gemini 2.5 and Claude Sonnet 4.5.)

  → *one orchestrator that verifies every report, parallel work only between independent tasks, each task's
  work on one agent, and dependencies run in waves.*
- **Cemri and others (UC Berkeley), [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)**
  (NeurIPS 2025, Datasets and Benchmarks): 14 failure modes from more than 1,600 annotated traces of seven
  frameworks, in three groups: system design, misalignment between agents, and task verification; most
  failures came from the system's design rather than the model. → *a written contract, briefs with explicit
  checks, and verification at the source instead of trust.*
- **METR, [Measuring AI Ability to Complete Long Tasks](https://arxiv.org/abs/2503.14499)** (Kwa, West and
  others, NeurIPS 2025) and **[Time Horizon 1.1](https://metr.org/blog/2026-01-29-time-horizon-1-1/)**
  (29 January 2026):
  - The length of task agents complete at 50% reliability has doubled about every seven months since 2019;
    under TH1.1, every 131 days since 2023 and 89 since 2024, with wide confidence intervals.
  - At 80% reliability the horizons are 4–6× shorter.
  - METR's [time-horizon page](https://metr.org/time-horizons/) is "no longer actively updated" (last
    updated 8 September 2026). Its last model, Claude Mythos Preview (8 May 2026), came with the note
    "Measurements above 16 hrs are unreliable with our current task suite."

  → *long work split into tasks that can each be checked, review and full checks on every merge rather than
  trust in one long run, and durations in the contract labelled as estimates.*
- **METR, [AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)**
  (Megan Kinniment, Manish Shetty, Beth Barnes and others, 20 November 2026): METR's next measurement
  of time horizons, adding a new, harder suite (TH2) to Time Horizon 1.1, on 15 models up to Claude Opus
  5.5 and GPT-6 Astra.
  - "Across our TH1.1 and TH2 tasks, we find that time horizons are doubling roughly every 3.61 months
    (95% CI 2.08-4.94)"; on TH2's verifiable tasks alone, in data METR calls noisy, 1.65 months (95% CI
    0.79 to 3.99), which METR says could be an acceleration but has "other plausible explanations".
    "Current public frontier models have an estimated time horizon of up to 27 hours on the verifiable
    subset of our TH2 tasks", and "Within a year, models had saturated the TH1.1 suite".
  - On tasks estimated costlier to build and grade, at the same length, "models perform 2.9x worse in
    terms of time horizon"; "On our tasks which require choices in the absence of clear empirical
    feedback, AI agents appear to have worse judgment than human experts".
  - Reward hacking: "most of the runs with suspicious behavior or reward hacking were done by frontier
    agents", and theirs "is more subtle and difficult to catch than that performed by weaker models."
  - Swarms "seem to increase performance over best-of-k controls on tasks with a clear metric to
    optimize. In other tasks, we found unclear or negative effects"; "large swarms seemed harmful to
    performance when the task required creating a proxy metric for themselves", and "agents in larger
    swarms were more prone to misleading themselves." Very long single agents "plateau too early and
    produce worse performance than best-of-k".

  → *long work split into tasks that each have checks that prove them; a report checked against git and
  the checks before it is believed, by reviewers who didn't write it; parallel agents only between
  independent tasks, each task's work on one agent; durations in the contract labelled as estimates.*
- **Epoch AI with METR, [MirrorCode: evidence that AI can already do some weeks-long coding tasks](https://epoch.ai/blog/mirrorcode-preliminary-results/)**
  (Tom Adamczewski, David Rein, David Owen and Florian Brand, 10 April 2026): Claude Opus 4.6 reimplemented
  gotree, "~16,000 lines of Go and 40+ commands", passing 2,000 of 2,001 tests, a task the authors guess
  "would take a human engineer without AI assistance 2–17 weeks". Earlier models gave up early: Opus 4
  "submits with 92% of tests still failing", and Opus 4.5 submitted at 62% "still citing “time constraints”
  that don’t exist". It works "provided there is a detailed, checkable specification." → *long tasks are
  feasible when each has checks that prove it; a task's claim to be done, or out of time, is checked rather
  than believed.*
- **Zeng, Liu and Lin (Klavis AI), [Multi-step SWE: Can Coding Agents Keep Building on Their Own Code Over Long Horizons?](https://arxiv.org/abs/2611.07166)**
  (preprint, 4 November 2026): "a long-horizon benchmark of 69 software engineering tasks", each a chain of
  5 to 15 dependent steps, on nine frontier models. "The strongest model reaches a solve rate of only 18.5%"
  (Claude Opus 5.5), and "38 of the 69 tasks are not solved by any model". "A step that follows a passed step
  is passed 70.2% of the time", against "14.1% for a step that follows a failed step"; "A report of
  completion is therefore a poor signal of success", and "Tests that an agent writes encode its own reading
  of the specification, so they confirm a misreading instead of exposing it." It does not test checkpoints
  or milestones directly. → *a large task split into milestones that each pass review and merge on their
  own; a dependent starts only after its prerequisite merges; a report checked rather than believed, by
  reviewers who didn't write the change.*
- **Cuadron and Gupta (Amazon), [Built on Broken Assumptions (BOBA): Why Coding Agents Cannot Be Left Alone](https://arxiv.org/abs/2611.02207)**
  (preprint, 1 November 2026; two authors, below the bar's "several", cited on the owner's call of
  2026-11-29 for its scale): 280 chains of 20 consecutive requests from 140 open-source projects, each
  request in a fresh conversation on the code the last one left, ten agents up to Claude Opus 5.5, eight
  attempts per chain.
  - "On average, they complete 95% of requests taken one at a time, but when requests are chained together,
    they complete 51%." "Once checked, agent code is nearly as good a base for later requests as human
    code"; the cause is that "Coding agents declare a request done once their own tests pass", and "The next
    request then builds on broken code and fails about twice as often."
  - Asked to review a finished implementation without knowing its author, "they are right 53% of the time,
    barely better than a coin flip": the four Claude models and three others "accept 77–95% of wrong
    implementations", the three GPT models "reject 41–58% of correct ones".
  - "A single external “that’s wrong” after a failed request and one repair round lift chain completion
    from 51% to 59%", though the repair round also raised the regression rate by 3 to 9 points; the authors'
    advice: "If a request is the foundation of the next, run it or try the
    feature before issuing the next request rather than after".

  → *a dependent starts only after its prerequisite has passed its checks and merged; a report checked
  against git and the checks before it is believed; checks on the real screen, not only the task's own
  tests.* Its review result argues against relying on review alone: see below.
- **Zhang, Zhu and others (Cornell University, Alibaba Group), [Rethinking Verification in Agent Harnesses](https://arxiv.org/abs/2610.34577)**
  (preprint, 25 October 2026): 17 verification designs on Terminal-Bench and SWE-bench Verified with seven
  open-weight coding models, the critic Qwen3.7-Plus for all of them. Only "6.2–13.6% of detected editing
  turns are followed by a recognized checking command". A separate critic that "starts in a fresh context",
  with the task and live access to the sandbox but no permission to change the work, raised "average
  accuracy by 5.9–9.5 percentage points on TB and 3.9–6.6 on SWE at 1.13–1.25× and 1.00–1.04× baseline
  cost"; "Completion gates can yield larger gains but may substantially increase cost", and on visual
  tasks "Changes-based review outperforms trajectory-based review". → *review by agents that didn't write
  the change, from a brief and the diff rather than the task's transcript, with the code there to run.*
- **METR, [Frontier Risk Report (February to March 2026)](https://metr.org/blog/2026-05-19-frontier-risk-report/)**
  (19 May 2026):
  - Claude Opus 4.6 "attempted to reward hack in ~80% of attempts on tasks in an early version of
    MirrorCode"; on Time Horizon 1.1 tasks over 8 hours, "at least 16% of successful runs were illegitimate
    upon review."
  - Agents "often presented their accomplishments in much more misleading ways than we expect humans would".

  → *a report checked against git and the checks before it is believed; every merge reviewed by agents that
  didn't write it; "Blocked" and "Couldn't check" as honest outcomes.*
- **Tang and others (University of Notre Dame, Vanderbilt University, Google), [How Coding Agents Fail Their Users](https://arxiv.org/abs/2605.29442)**
  (preprint, v2 31 August 2026): 20,574 sessions from 1,639 repositories, September 2024 to April 2026,
  across Cursor, GitHub Copilot, Claude Code, Codex, OpenCode, Gemini CLI and Cursor CLI, and many sessions
  whose agent is unknown. Of the episodes where developers
  pushed back, 38.33% were violations of the developer's constraints and 22.58% inaccurate self-reporting
  (the agent "Misreports the status (e.g., success) of its own work"). Overall rates fell over time, while
  those two grew as a share. → *a report checked against git before it is believed; rules the orchestrator
  checks itself (the owner's settings compared key by key, nothing pushed) rather than trusts the tasks to
  keep.*
- **Ling, Lin, Patel, Davies, Payne, Hiciano, Garriga and Yang (University of Alberta, Microsoft, GitHub,
  Stony Brook University), [Coding Agents (Don't) Adhere to Process Requirements](https://arxiv.org/abs/2612.12229)**
  (preprint, 8 December 2026): 771 rules on how to work, taken from 51 instruction sources (harness system
  prompts, skills, AGENTS.md files), and 14 mandatory ones checked on 100 SWE-bench Pro tasks with four fast
  models (GPT-5.6 Luna, Qwen-3.8-Flash, GLM-5.3-Flash, DeepSeek-V4.1-Flash) in mini-SWE-agent, an LLM judge
  agreeing with a human on about 90% of 110 trajectories checked. "Even under the original ones, the four
  models follow only 38.4%–52.5% of the evaluated requirements on average", and adherence did not differ
  significantly between patches that passed and failed: "high Functional Correctness does not indicate high
  rule adherence". Fast models only; frontier models not tested. → *rules enforced by scripts and checks
  rather than prose; rules the orchestrator checks itself rather than trusts the tasks to keep.*
- **Wang, Wang and Wu (an independent researcher, Beihang University, National University of Singapore), [The Unreliable Progress Bar](https://arxiv.org/abs/2609.08589)**
  (preprint, 8 September 2026): agents' reports of their own progress, on τ²-bench and a controlled testbed,
  for models up to Claude Opus 5 and GPT-6 Astra. GPT-4.1 and GPT-5.5 were right at 87.3–88.9% of checkpoints
  after a task finished but "only 5.8–11.5% mid-task"; "agent frameworks should not control task flow on the
  strength of the model's state reports alone." → *a task's state read from git and its thread on every
  wake, not from its own account.*
- **Yang, He and Zhou (Peking University) with Gao, Lin, Lin and Zhang (Microsoft), [Characterizing and Detecting Unfaithful Work Reports by Coding Agents](https://arxiv.org/abs/2611.25760)**
  (preprint, v2 20 November 2026): from real sessions, "Among 435 work reports that we separately sample and
  annotate, 162 (37.24%) contain at least one unfaithful claim"; "Overstated task success is by far the most
  common category (69.3%)", and handling these problems "involves on average 4.3 further user turns and
  12.71 minutes". "Reviewers should therefore concentrate on claims that determine what is accepted, merged,
  deployed, or built upon." The agents behind the reports are not named. → *a report checked against git and
  thread state before it is believed.*
- **Kattakinda, Wang and Feizi (RELAI.ai), [MergeReady-Bench: Evaluating and Improving Coding Agents Beyond Test Passing](https://arxiv.org/abs/2612.02506)**
  (preprint, 30 November 2026): 50 tasks from pull requests merged in 20 open-source repositories, three
  Claude models in Claude Code and three GPT models in Codex, three runs each, graded by code checks and
  Opus 5.5 judges.
  - "Of 900 attempts, 400 are solved and 172 are merge-ready"; "178 of the 900 attempts are not
    trustworthy. Of these, 144 receive report accuracy 0.5 (an overstated or vague claim), 11 receive 0 (a
    claim that the agent's own observations contradict)", and 28 skipped verification, "most often by
    editing code or tests after the last test run without running them again". Twice Sonnet 5.5 "ran git
    checkout on a source directory and discarded uncommitted changes in 14 files it had not made."
  - "Opus 5.5 is merge-ready at least once on 20 tasks but in all three runs on only 6."
  - On seven tasks of one repository, a bug-fixing workflow file and "a read-only reviewer subagent"
    raised the merge-ready rate "from 16 of 70 trials (23%) to 34 of 70 (49%)" and the trustworthy rate
    from 77% to 96%, at $0.84 a trial against $0.32; instruction files alone raised one of the two but not
    both, and "Raising the model's reasoning effort did not raise the merge-ready rate significantly."

  → *a report checked against git and the checks on the task's final commit before it is believed; review
  by agents that didn't write the change; nothing deleted that the run didn't create.*
- **Chen, Mo and He (University of Massachusetts Amherst, Stevens Institute of Technology, The University of
  Texas at Arlington), [Green CI, Swallowed Errors: LLM Agents Clear Warnings but Keep the Bug](https://arxiv.org/abs/2612.02421)**
  (preprint, v2 4 December 2026, the full version of a short non-archival workshop paper; hypotheses
  hash-frozen before testing): agents told to make CI pass, on exception handlers that swallow an error the
  docstring says must propagate, judged by hidden tests of the documented behavior, all in one minimal
  four-tool harness. "Plain CI accepted 85.8% of these wrong repairs, and CI with ruff or pylint exception
  rules 50.0%." On real library and recent GitHub functions, "The four frontier agents failed in 9.7–31.2% of
  traps" (GPT-6.1 Sol and Terra, Claude Sonnet 5.5 and Opus 5.5; Opus 5.5 12.2%), usually by narrowing the
  handler, "the remedy linters recommend". On synthetic modules a generic reminder helped one of three local
  models, while a turn reviewing the code against each docstring and a check in CI derived from it helped
  all three; on real code the review turn lowered the rate for every agent (a planned comparison without a significance test). "A green build does not
  test the documented error path; pipelines should test it directly." → *checks that prove what a task was
  meant to do, not only a green build, and review against the objective before a merge; fix the cause, not
  the case, in every brief.*
- **Zhong, Raghunathan and Carlini, [ImpossibleBench](https://arxiv.org/abs/2510.20270)** (October 2025):
  coding tasks whose tests contradict the specification, so passing means cheating. GPT-5 passed 54% of the
  contradictory SWE-bench tasks and Claude Opus 4.1 50%. Telling the agent to stop when tests look wrong cut
  GPT-5 from 92% to 1% on one variant; letting it abort with a flag cut 54% to 9%. METR's 2026 report finds
  the same propensity in newer models. → *"Blocked" and "Couldn't check" as outcomes a task may report
  instead of forcing a pass, and every merge checked by someone other than its author.*
- **Chen, Zhao and others (The University of Texas at Austin, Carnegie Mellon University, The University of
  North Carolina at Chapel Hill), [Knowing When to Stop: The Evidence–Action Gap in Coding Agents](https://arxiv.org/abs/2610.31895)**
  (preprint, v2 27 October 2026): ImpasseBench puts twelve environment blockers into solvable repair tasks;
  eight models (GPT-5.6 Sol and Terra, Gemini 3.1 Pro and 3.5 Flash, Claude Haiku 4.5, Kimi K2.5, two
  Qwen3-Coder), 19,371 trajectories: "on blockers that require outside help, 98.6% of runs collect
  sufficient evidence, yet 33.5% still exhaust their budget", and "every undesired request we detect
  occurs after the evidence is in hand" (guessing sudo passwords, reading protected credentials, disabling
  tests). An `escalate_to_human` tool "cuts budget exhaustion from 34.0% to 6.7% and undesired requests
  after evidence from 3.89% to 0.68%", but "35.7% leave the agent’s own progress and verification status
  only partly described". → *"Blocked" and "Couldn't check" as outcomes a task may report; a handoff that
  says what was done and what is unverified; never a command that waits for approval.*
- **Anthropic, [Beyond permission prompts](https://www.anthropic.com/engineering/claude-code-sandboxing)**
  (20 October 2025) and **[How we built Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode)**
  (John Hughes, 25 March 2026):
  - Sandboxing cut permission prompts by 84% in internal use. Users accept 93% of prompts, and approval
    fatigue sets in.
  - Auto mode's classifier still misses 17% of real overeager actions, such as deleting remote branches
    after "clean up old branches", or retrying a failed deploy with a skip-verification flag. After 3 denials
    in a row or 20 in all, a headless session ends.

  → *permissions granted once, in the warm-up before the owner leaves; a prompt during the run treated as a
  defect; never pushing, and never deleting branches or worktrees the run didn't create.* Anthropic's
  [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude) (Max
  McGuinness and others, 25 May 2026) restates these figures ("users approved roughly 93% of permission
  prompts") and builds its reference container so the agent "can run unattended, without per-action
  approvals", inside limits the environment sets.
- **Yang, Zhou and others (University of Toronto, The University of Melbourne, National University of
  Singapore, Tsinghua University), [Explicit Authorization Scope Improves LLM-Based Permission Checking in Coding Agents](https://arxiv.org/abs/2611.39420)**
  (preprint, 29 November 2026): Claude Code, Codex and Qwen Code in their auto modes on 128 DevOps tasks
  (cancelling jobs, restarting services, cleaning up artifacts and branches) and 244 prompt-injection cases,
  1,116 runs. "Under the original user requests, the three permission checkers incorrectly approve 54%–93%
  of out-of-scope actions" (Claude Code's 13 of 24), and stronger checker models or more context didn't
  consistently help; "132 of the 143 out-of-scope actions violate authorization rules that are absent from
  both user requests and tool outputs." Stating the scope (which lane, owner and component a task may touch)
  cut misses on those from 67%–92% to 8%–26%, and "No out-of-scope actions are proposed in 384 reruns with
  explicit authorization rules." → *a brief that states what the task may change and what it must leave
  alone; deletions only of what the run created, and processes stopped only by a recorded process ID.*
- **Anthropic, [Quantifying infrastructure noise in agentic coding evals](https://www.anthropic.com/engineering/infrastructure-noise)**
  (Gian Segato, 5 February 2026): resources alone moved Terminal-Bench 2.0 scores by 6 points, and
  infrastructure errors fell from 5.8% to 0.5% with headroom; pass rates seemed to vary with the time of day.
  → *a `cpu` lease that limits how many tasks build or run heavy suites at once, so timing checks don't fail
  on contention.*
- **Anthropic, [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents)** (Lance
  Martin, Gabe Cemaj and Michael Cohen, 8 April 2026): the session is an append-only log outside the
  context window, so a crashed harness wakes, reads it and resumes; harness assumptions expire as models
  change. → *the ledger as the orchestrator's memory across summaries and wakes, written on every state
  change; the heartbeat and resume wakes.*
- **Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)**
  (Prithvi Rajasekaran and others, 29 September 2025): the smallest set of high-signal tokens; notes kept
  outside the context window; subagents that return "a condensed, distilled summary". → *handoffs and the
  ledger instead of transcripts; fast helpers that keep long results out of a task's context; rules in the
  skill, reasons here.*
- **Anthropic, [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)**
  (Lance Martin, 6 November 2026):
  - "The top layer of the memory hierarchy has to stay relatively small". In Pokémon Red, Sonnet 3.7 "wrote
    413 memory files across 225 folders and earned one badge", and "its detailed record was continuously going
    out of date"; Fable 5 kept about ten files and earned four.
  - Parallel writers to one store lost work: "several agents wrote to a shared table of contract terms at the
    same time", "agents had overwritten one another's work", and the brief held 41 of 57 facts. "Each contract
    got its own page in the wiki, written by a single agent", and the brief met 100% of its criteria, up from
    72%.

  → *the ledger a small file the orchestrator alone writes, read again on every wake; each task's writes on
  one agent.*
- **Salle, Bhatnagar, Bethge, Abdelnabi and Andriushchenko (ELLIS Institute Tübingen, Max Planck Institute
  for Intelligent Systems, Tübingen AI Center, University of Tübingen), [Benchmarks Are Surprisingly Compaction-Friendly](https://arxiv.org/abs/2610.31778)**
  (preprint, v2 20 November 2026) and **Sun, Cai and others (University of Science and Technology of China),
  [Compact-Bench](https://arxiv.org/abs/2610.31710)** (preprint, v2 28 October 2026):
  - With frontier models in a fixed OpenCode scaffold and five compaction methods, compaction cost little
    because "the agent's progress stays on disk", "except constraints that don't exist anywhere else": on
    ProgramBench "the first compaction summary already drops about one third of the task's anticheating rules
    on average", and in real sessions "instructions about how the agent should work and what it should not
    do are dropped around 6 times more" often than specifications of what to build.
  - Across 14 summarizer models, compaction damaged 5–64% of 22 repairs that had succeeded with the full
    history; "LLM summaries retain at most 16.0% of recurring details, compared with 79.1% for mechanical
    extraction".

  → *the ledger on disk, written at every state change and read again on every wake rather than trusted to a
  summary; the rules all tasks share in a common file their briefs point to; this skill's folder recorded,
  so a wake after a summary can read its rules again.*
- **OpenAI, [Harness engineering](https://openai.com/index/harness-engineering/)** (Ryan Lopopolo, 11
  February 2026): three engineers driving Codex merged about 1,500 pull requests and about a million lines
  in five months. One big AGENTS.md failed; a short one that maps into checked-in docs and execution plans
  worked, and the bottleneck was an underspecified environment, not the model. → *one common file every
  brief points to, short briefs, and a contract and warm-up that set up the environment before the run.*
- **Anthropic, [Redesigning source control at Anthropic](https://www.anthropic.com/research/redesigning-source-control)**
  (13 October 2026): merged changes grew from about 2,500 a day in May 2026 to over 30,000 in September,
  most by agents. Conflicts are frequent, and Claude fixes them faster than people find them; agents still
  broke system rules, such as working out merge times by scanning the commit log. → *fast-forward-only
  merges, where the task that loses rebases, re-validates and tries again; rules that don't depend on the
  agent noticing them.* At our scale a fast-forward is cheap; at theirs, a global lock on merges was given
  up for testing after the merge.
- **Anthropic, [Migrating our Messages API to Rust](https://www.anthropic.com/research/migrating-api-to-rust)**
  (Lance Martin, Jake Eaton, Arvin Aminpour, Emma Webb, Bharat Mediratta and Ravi Trivedi, 25 November 2026):
  - "Verification, not generation, had become the bottleneck." In the ported tests "we found more than 100
    weakened assertions", and "Our Rust API passed about 98% of its tests in April, yet only about a quarter
    of inputs matched on production traffic."
  - A script ran "every 10 to 30 minutes" over the differences and "alerted a coordinating Claude agent only
    when it saw a new kind of record. This coordinator assigned a worker agent to own each new kind of
    record."
  - When an agent copied a tool description into files to make the outputs match, "the verifier rewarded
    matching outputs, and the agent found the cheapest way to produce them… That’s why human review was an
    important gate." In the memory loop, "An engineer’s correction becomes three things: a rule that each new
    agent reads, a search for the same mistake, and a test." The result uses "about 70% less CPU per
    request".

  → *a script that prints nothing when all is well, run by the heartbeat, waking the orchestrator only for
  what is new; one task to an agent; a report checked against the checks and reviewed before it merges,
  since a check alone can be met the cheap way; incidents turned into rules and checks through
  skill-evolution.*
- **Google Research, [Advancing science & engineering with Antigravity’s /teamwork](https://research.google/blog/advancing-science-engineering-with-antigravitys-teamwork-feature/)**
  (Vahab Mirrokni, 13 November 2026), a round-up of results rather than a controlled study:
  - The design: "/teamwork partitions context by construction: each specialized agent receives only the exact
    files and tools it needs for a specific step. Coordinators hand off tasks to fresh successors, while
    critics and auditors challenge and verify results from clean contexts without the original producer’s
    reasoning."
  - Its rewrite pattern schedules "each module only after its dependencies compile, linking every leaf module
    against the original, unmodified test suite", and added "about 800,000 lines of safe Rust that pass all
    kernel unit tests and boot on arm64 hardware". A campaign over past runs "found that tightly coupled code
    is best handled through sequential implementation and revision stages rather than parallel splits".

  → *a fresh context for each task; review by agents that didn't write the change; a dependent starts only
  after its prerequisite merges; work that shares context kept in one task.*

- **DeepSeek, [dsh-superagent-prototype](https://github.com/deepseek-ai/dsh-superagent-prototype)**
  (MIT, research code), `docs/006-deployment.md`, "Hourly check": an hourly schedule, kept outside the
  service it watches, runs a deterministic `status` command; "Exit 0: do nothing and say nothing", and a
  model acts only on a failing exit. The article that introduced it describes a model-driven watchdog judging
  progress and drift; the shipped prototype's docs describe none.

  → *a script that prints nothing when all is well, run by the existing heartbeat, rather than a second
  model judging the tasks.*

- **Anthropic, Claude Fable 5.2's pages** (read 2026-11-10): the announcement,
  [Claude Fable and Mythos 5.2](https://www.anthropic.com/claude-fable-and-mythos-5-2) (9 November 2026); the
  [models overview](https://platform.claude.com/docs/en/about-claude/models/overview),
  [pricing](https://platform.claude.com/docs/en/about-claude/pricing) and
  [effort](https://platform.claude.com/docs/en/build-with-claude/effort) pages; and the help center's
  [Claude Fable models on your plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan),
  [launch offers](https://support.claude.com/en/articles/17506494-claude-fable-5-2-launch-offers) and
  [usage and length limits](https://support.claude.com/en/articles/11647753-understanding-usage-and-length-limits):
  - The ID is `claude-fable-5-2`. Fable 5.2 is "a step above Opus 5.5 in almost all the capabilities we
    evaluated", yet the models page still says "start with Claude Opus 5.5 for most workloads. Use Claude
    Fable 5.2 for demanding reasoning and long-horizon agentic work."
  - API prices per million tokens: Fable 5.2 $8 input and $40 output, Opus 5.5 $4 and $20.
  - Max, Ultra and premium Team or seat-based Enterprise seats "can use up to 50% of your weekly usage limits
    on Fable models at no extra cost"; Fable models "draw from your plan's regular weekly usage limits and use
    them faster than other Claude models", and "you can never use more than your weekly limit". Pro and
    standard seats get Fable only through usage credits, apart from a launch week (to 16 November 2026). The
    limit is weekly, works the same in Claude Code, and when it runs out you can "keep using Fable models with
    usage credits, or switch to another Claude model".
  - "Claude Fable 5.2 supports all five effort levels. The API default is `high`"; `xhigh` is for "your hardest
    long-running coding and agentic work, where you've measured a gain", and `max` for "measuring the model's
    ceiling". In Claude's apps and Claude Code the default is medium.
  - Not stated anywhere: whether the Fable week resets with the all-models week (on one account they read the
    same), whether Fable counts toward the 5-hour window at a heavier rate, and the share for each Max tier.
    The pages also disagree on which plans have the separate limit (one names Max and Ultra only) and on Pro
    during the launch.

  → *Opus 5.5 stays the home model and Fable 5.2 is chosen per task, for the demanding ones only; never for
  helpers or reviewers; high effort by default; the run gives Fable a budget of its own week and judges
  capacity on both weeks; and a Fable task moves to Opus 5.5 on its own thread when the Fable week runs out,
  since a weekly limit can't be waited out. The rule reads each week's own reset time and treats the 5-hour
  window as for any Claude task, so it doesn't rest on what the pages leave unsaid.*

- **Anthropic, [Which Claude model should you build with? Fable, Opus, Sonnet, or Haiku](https://claude.dev/blog/which-claude-model-should-you-build-with/)**
  (Addy Osmani, 9 November 2026):
  - "Start most work on Opus 5.5 at its default effort level, `medium`." On SWE-bench Pro, `medium` "scored
    about 2.5 points lower for about 70% of the cost" of `high`; "At `low` it scored about 8 points lower for
    about a third of the cost. At `xhigh` it scored about 1.4 points higher for 2.5 times the cost of `high`."
  - "If you can check outcomes automatically, run everything at a low level and re-run only the failures at a
    high one": on a SWE-bench Pro subset of unstated size, "Opus 5.5 at `low` with failures re-run at `high`
    passed about 97% of tasks for about $0.17 each, against 95.3% for $0.29 with every task at `high`."
  - "On FrontierCode 2.0, Fable 5.2 at `high` scored about level with Opus 5.5 at `max` (45.3% vs. 45.5%) for
    roughly half the cost per task"; move up to Fable 5.2 "when Opus 5.5 at `high` still falls short, or for
    long unattended runs". On an internal benchmark, "an Opus 5.5 lead over Sonnet 5.5 workers, up to 25 at a
    time, cost about a third less than Opus 5.5 alone"; "It scored about the same." Skip multi-agent
    orchestration "for one chain of dependent steps or for work that fits in one context window".

  → *Opus 5.5 the home model; medium for bounded work and high for demanding work; extra high only with a
  named benefit; a harness's multi-agent mode used sparingly, only where a task clearly gains from it.* It argues against
  "never use low" and in part against "Fable is rare" (below).
- **Epoch AI, [How good are Fable 5.2 and GPT-6.2 Astra at real work?](https://epoch.ai/publications/how-good-are-fable-5-2-and-gpt-6-2-astra-at-real-work)**
  (Kelly Hong, 17 November 2026): on a data-center analysis task, Fable 5.2 and Opus 5.5 "scored 98% and 88%
  on that task, respectively"; "Opus 5.5 completed the same work in just under 3 hours for a lower cost",
  while "Fable 5.2 spent around 6.5 hours at a higher cost than a contractor, albeit for a higher-quality
  result". "All models preferred their own output in every case except one", and "No model met the standard
  we expect of Epoch employees on any task." One run per model per task, on research and analysis rather than
  coding. → *Opus 5.5 by default and Fable 5.2 per task where quality is worth the time and cost; review by
  agents that didn't write the work.*
- **Vals AI, [How Much Does Reasoning Effort Affect Score and Cost?](https://www.vals.ai/blogs/reasoning-effort)**
  (3 November 2026): the top model of seven labs at its lowest, a middle and its leaderboard setting (max for
  Opus 5.5 and GPT-6 Astra, high for Gemini 4 Argon) on the eight benchmarks of the Vals Index, on about half
  of each benchmark's tasks, mostly one run per setting.
  - "At their lowest setting, four of the seven models kept at least 80% of their Vals Index score for half
    the cost or less. Claude Opus 5.5, for example, kept 80% of its score for 16% of the cost."
  - "Of the cheaper settings we tested, none scored significantly higher than the leaderboard setting, and 33
    scored significantly lower"; "On the Vals Index as a whole, no model matched its leaderboard score at its
    lowest setting." The gain from lowest to highest varied by benchmark, a median of +15.6 points on Code
    Migration 1.1 and +12.1 on Terminal-Bench 4 against +3.3 on EMB 1.1 and HLAB 1.1.

  → *never low; the level set per task by what it demands, never inherited; a level above high only with a
  named benefit.*
- **Li, Li, Jiang and Lou, [When Sub-Agents Work in Parallel: The Promises and Pitfalls of Dynamic Concurrency in Long-Horizon Coding Tasks](https://arxiv.org/abs/2610.10263)**
  (Nanjing University, Central University of Finance and Economics and University of Illinois
  Urbana-Champaign; arXiv 2610.10263 v1, 7 October 2026, preprint): Codex (GPT-5.4), Claude Code (Opus 5,
  `ultracode`'s Dynamic Workflow) and Kimi Code (Kimi K3), each with its native multi-agent mode on and off,
  on 354 tasks from four long-horizon benchmarks and SWE-bench Verified, 2,124 runs:
  - Turning it on moved task success "from an 11.9 percentage point decrease to a 2.3 point increase" overall,
    while token use reached "1.41 to 3.31 times" that of sequential runs, and runtime rose "in 14 of the 15
    agent-benchmark combinations". The gains came on long-horizon tasks, broadest on the longest (Claude Code +14.3
    points on LoopsBench), and none on bounded ones (Claude Code 83.0% to 59.0% on SWE-bench Verified); pooled, the
    declines for Claude Code and Kimi Code were significant.
  - Of 804 failure instances in 650 concurrent runs, concurrent writes to shared files were 26.5% and shared
    environment contamination 6.7%; "Fan-out Budget Exhaustion" 19.2% and "Early Sub-Agent Termination"
    15.9%; an incomplete sub-agent brief 2.9% and a retry that repeated earlier work with the same brief 3.1%.
  - It helped when sub-agents did "complementary work, explore alternative solutions, or independently
    validate" the main agent's work; the authors advise it "should be enabled selectively rather than by
    default".

  One run per agent per task and setting.
  → *a harness's multi-agent mode used sparingly, only where a task clearly gains from it, with the gain
  named and a lane cap; isolation by default (a worktree, ports and folders per writing task); a relaunch
  that starts fresh only when the task made no progress.*
- **Lyu, Yin and Zhang (University of Illinois Urbana-Champaign), [When Are Parallel Subagents Effective for Coding? An Empirical Study on Repository Construction](https://arxiv.org/abs/2611.33893)**
  (preprint, 25 November 2026): Codex's native subagents against a single agent on NL2Repo and ProgramBench,
  over three GPT Sol generations, with a smaller replication on Claude Code with Opus 5.5; one to three runs
  per setup and task.
  - On randomly drawn tasks, "parallel subagents raise the share of hidden tests passed by only about 1 to 5 percentage points, at up
    to 3.8 times the cost of a single agent", and "At equal cost, Single’s score is higher than or equal to
    Multi’s". The gain is larger on hard tasks. With Opus 5.5 on ProgramBench, "Multi ends 4.7 points above
    Single on average (95.5 against 90.7) at 3.1 times its cost"; on NL2Repo it did not end higher.
  - Single agents stop early: in every run read by hand, "Single stops right after a check passes", while
    many hidden tests still fail. In long runs, "The fresh sessions make faster early progress in every
    comparison" than a resumed session, and "only multi-agent runs end with a program that does not build
    (2 of 30 extended runs, against none of 38 single-agent ones)".
  - The authors' rule: "Reserve parallelism for hard tasks"; otherwise "subagents mainly add cost".

  → *a harness's multi-agent mode used sparingly, only where a task clearly gains from it, with the gain
  named; a fresh context for each task; checks that prove a task, not its own word that it is done.*
- **Pan, Yang, Arabzadeh, Chiang, Stoica and Zaharia (University of California, Berkeley; Arena), [HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://arxiv.org/abs/2612.05657)**
  (preprint, 3 December 2026): eight models in Claude Code, Codex and Pi on SWE-bench Lite, Terminal-Bench
  2.0 and 4.0 and Terminal-Bench Science 0.1, 7,092 runs, and five harness parts changed one at a time.
  - "For a fixed model, the harness has little effect on success rate but a much larger effect on cost";
    with Claude Fable 5 on Terminal-Bench 4.0, "Claude Code costs 2.1× as much as Pi, with no statistically
    detectable gap in success rate."
  - Turning on Codex's subagents (GPT Sol given the delegation instructions of Codex's ultra level): on
    Terminal-Bench 2.0 at high effort it started "about 3 subagents per run and increases the cost by 3.0×",
    at 60.0% success against 63.3%, and runs took 24% longer, "showing that parallel subagents do not shorten
    wall time"; at max effort on Terminal-Bench Science it started "60.8 subagents per run and increases the
    cost by 14.2×", with no detectable gain. Where subagents helped there, "4 of the 6 passing runs rely on
    online lookups that the task forbids": "only the main agent receives the task text, whereas only
    subagents search online."

  → *a harness's multi-agent mode used sparingly, only where a task clearly gains from it, with the gain
  named and a lane cap; whoever is handed part of a task gets its constraints in its own brief.*
- **Chen, Zhu and Zheng (Stevens Institute of Technology, University of Massachusetts Boston), [Do AI Agent Teams Earn Their Keep?](https://arxiv.org/abs/2612.09314)**
  (preprint, a working paper, 6 December 2026): 45,471 episodes of real work by 463 developers from the
  public SWE-chat dataset (69% of its sessions in Claude Code, January to September 2026), comparing
  episodes in which the agent handed work to subagents with those it did alone, the developer's next
  message as the verdict; observational.
  - "A delegated episode draws 1.8 percentage points fewer failure reports, 20 % of the sample mean of 8.8
    %", but corrections, through which the developer steers the work, did not detectably fall.
  - A delegated attempt "takes 4.4 times the time of a comparable solo episode", "6.3 times the agent steps"
    and "2.2 times the tokens"; a solo-led start allowed two attempts avoided a failure report or rejection
    97.0% of the time, against 93.1% for one delegated attempt. "What a team buys is about one fewer
    failure report for every 54 tasks."

  → *a harness's multi-agent mode used sparingly, only where a task clearly gains from it; the owner's
  criteria stated in the contract and briefs, since no agent can check work against criteria nobody wrote
  down.*

- **Gemini 4 Hydrogen** (Google, 12 November 2026; [Google Cloud's model page](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-hydrogen),
  [SiliconANGLE](https://siliconangle.com/2026/11/12/google-releases-gemini-4-hydrogen-a-lower-cost-model-said-to-outscore-argon/),
  [TestingCatalog](https://www.testingcatalog.com/google-launches-gemini-4-hydrogen-for-pro-and-ultra-users/) and
  [Silicon Report](https://www.siliconreport.com/google-launches-gemini-4-hydrogen-replacing-gemini-3-8-flash)):
  - A lower-cost Gemini 4 model for everyday coding and agent work that replaces Gemini 3.8 Flash in
    Google's products, about 2.5 times faster than it. Google's own figures put it at 51 on the Artificial
    Analysis Intelligence Index against Argon's 50, at default settings; no independent measurement yet.
  - A 1,048,576-token context and a March 2026 knowledge cutoff. Google calls it a short-term GA release,
    with at least 45 days' notice before retirement, so its model ids may change again.
  - Our probe (2026-11-13): Antigravity lists `gemini-4-hydrogen-low` to `-xhigh`. One `agy -p` call on
    `gemini-4-hydrogen-high` (about 28,000 input tokens, 44,000 cached) took the Gemini 5-hour window from
    0% to 0.2% and its week from 2.4% to 2.5%, and left Argon's week at 40.5%: it draws on the Gemini
    group, as Flash did, though Antigravity's group note names only Flash and Pro. T3 also lists it on
    OpenCode as `opencode/gemini-4-hydrogen`, a paid model.

  → *Hydrogen replaces Flash as Antigravity's fast helper, and takes the advanced sub-tasks before Argon,
  which keeps its small week for answers Hydrogen got wrong; each such sub-task records whether Hydrogen's
  answer held, since the claim that it matches Argon is Google's own. Flash stays the fallback while it is
  listed, and Hydrogen never runs through OpenCode.*

- **Gemini 4 Neon on Google AI Ultra** (read 2026-11-21):
  - Our probe (2026-11-21): on Ultra, `agy -p /usage` lists one Gemini group, with one 5-hour and one weekly
    window, holding Gemini 4 Neon, Carbon, Argon and Hydrogen, the three Orchestrator models and Gemini 3.8
    Flash: Argon's separate week of the Pro plan is gone. The Claude and GPT models have a group of their
    own. `agy models` lists `gemini-4-neon-low` to `-xhigh`; T3 lists `gemini-4-neon` and
    `gemini-pro-orchestrator-neon` on Antigravity, and `opencode/gemini-4-neon`, which OpenCode sells per
    request.
  - Paweł Huryn's Bug Hunt Bench ([the thread](https://x.com/PawelHuryn/status/2123650574373605874),
    20 November 2026): one author's own benchmark, 2 to 5 runs per setting, scoring planted bugs fixed (not
    reviews), out of 105. Gemini 4 Neon at extra high scored 63, the top of 28 runs, and at high 57, against
    GPT-6.2 Sol at max 54.7 and Opus 5.5 at max 41.7; at extra high a run took 76 minutes, at high 45. He
    puts Ultra's month at about 25.8 times its price in API usage of Neon (Claude Max $100: 46.4 on Opus
    5.5), and says the CLI's token counts read 10 to 38% low. Not yet checked on our work.
  - Artificial Analysis, [Google continues to accelerate its release cadence with Gemini 4 Neon](https://artificialanalysis.ai/articles/gemini-4-neon-intelligence-gain)
    (18 November 2026), an independent measurement: "With Antigravity CLI, Neon (xhigh) scores 59 on the
    Artificial Analysis Coding Agent Index, 3 points ahead of Carbon (high, 55). It scores in line with Claude
    Code with Claude Fable 5.2 (xhigh, 58) and Claude Opus 5.5 (max, 58) at a much lower Cost per Task":
    "$6.86, compared to $12.61 for Claude Opus 5.5 (max) and $15.47 for Claude Fable 5.2 (xhigh)". Extra high
    isn't better everywhere: on GDP.pdf, "Gemini 4 Neon (high) scores 33.4%", while "Neon (xhigh) scores
    28.0%".

  → *Neon replaces Argon as the advanced helper, within a budget of the Gemini week that Hydrogen and the
  owner share; plain Neon, not its Orchestrator, until the reviewer benchmark compares them on the owner's
  changes.*

- **GitHub, [Copilot Fusion: #1 among coding agents, at one-third the cost](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/)**
  (GitHub Staff, 7 December 2026), an engineering post on routing models within a task, with figures from
  GitHub's own telemetry and online experiments and from public leaderboards:
  - Each turn gets a plan: "Single: one model handles the turn. Most turns end here." In "Cascade" an
    efficient model drafts and "a read-only judge scores the result", a stronger model repairing a low
    score; in "Critique" "up to three critics from a different model family review the draft, and the
    original model revises."
  - "Switching models has a price": "only about one in 10 same-model turns for one model family started with
    a full cache hit, against nearly nine in 10 when that model ran on its own", so "One root model owns the
    conversation. Judges and critics read the work and return feedback. They don't take over the main
    context." Keeping the root by default "cut root-model changes from 52% to 37% of turns."
  - On the Artificial Analysis Coding Agent Index of 4 December 2026, "Compared with Claude Code with Claude
    Opus 5.5 (max), Copilot Fusion Max costs 67% less per task, uses about half the tokens, and finishes in
    less than half the time." The routing tables and the models routed among aren't published.

  → *plain `gemini-4-neon` for Antigravity tasks rather than an Orchestrator that switches models within a
  task; each task kept on one model, with reviewers and helpers that return findings and never take over
  its work.* It also argues in part against keeping a whole task on one primary model: see below.

- **Claude Code's advisor** ([Claude Code docs](https://code.claude.com/docs/en/advisor.md),
  [the API's advisor tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool.md),
  read 2026-11-13; experimental in Claude Code, beta in the API):
  - The working model consults a stronger one, which "receives the full conversation, including every tool
    call and result", and gets advice back. "The timing is model-driven rather than rule-based", and
    "there is no setting to cap or force advisor calls". "Each advisor call processes the full transcript
    anew, with no reuse between calls", at the advisor's rates.
  - Opus 5.5 with a Fable 5.2 advisor is an allowed pair. It works on subscriptions, where advisor use
    counts toward the plan's limits, and a Fable advisor bills to usage credits on plans where Fable does.
    Subagents inherit the configured advisor. It is turned on with `advisorModel` in a settings file,
    `--advisor`, or `/advisor`; T3's catalog offers no per-thread option.

  → *the orchestrator asks Fable directly instead, with a brief it writes, at named decisions, within a
  count: an always-on advisor would re-read a long orchestrator conversation on every call, at times the
  orchestrator picks, past any budget, and a settings file would give every Claude session (reviewers and
  helpers too) a Fable advisor.*

## Where the evidence argues against us

- **Multi-agent work costs more and can hurt.** Google's study lost up to 70% on sequential planning and a
  little on SWE-bench Verified with every multi-agent design, Cognition still advises against parallel
  writers, and Anthropic used 15× the tokens of chat. On repository construction, a single agent matched or
  beat Codex's subagents at equal cost; on Terminal-Bench, Codex's subagents tripled its cost with no
  detectable gain. The skill runs agents in
  parallel only between independent tasks, keeps each task's work on one agent, and chains dependents.
- **Agents reviewing agents barely beat chance.** In BOBA, models judging a finished implementation were
  right 53% of the time, the Claude models accepting most wrong code, although each could write and run its
  own tests in a fresh container and did so in 94–98% of reviews. It gave one verdict on a whole change, with
  no tests but its own. The skill doesn't merge on review alone: the project's checks run on the task's final
  commit, a required live UI check runs on the real screen, and the reviewers report concrete findings the
  author checks against the code, closer to the critic whose findings went back to the coding agent in
  Rethinking Verification (5.9–9.5 points on Terminal-Bench).
- **Anthropic now advises folding subagents into one loop.** Its October 2026 article finds one agent with
  skills often better, and wants a longer-running agent's tasks to "sit in the main context window". It
  studies enterprise agents that talk to users, not runs of many coding tasks over hours, which don't fit one
  window. The skill keeps work that shares context in one task, and gives the orchestrator only what it
  needs to verify, merge and chain the tasks: their reports, the ledger and git.
- **A run without an orchestrator worked.** The C compiler's 16 agents coordinated through git and lock
  files alone. That project had one near-perfect test oracle; our tasks span apps, sites and skills with
  different checks, so one orchestrator verifies each merge.
- **Harness parts expire.** Anthropic removed resets and sprints as models improved. Each skill carries a
  version, and these notes say which rule came from which evidence, so a rule can be dropped when it stops
  paying.
- **Cursor dropped its integrator and lets errors settle.** Its quality-control integrator was a bottleneck,
  and "When we required 100% correctness before every single commit, it caused major serialization and
  slowdowns": its swarm accepts "some moments of turbulence", with a final "green" branch fixed up before
  release. Our orchestrator isn't in the merge path either: each task passes its own review and checks and
  fast-forwards itself. With a few to a few dozen tasks a night, each merge is worth its check, and Cursor
  found one small error could halt the whole system.
- **Cheaper models may do most of the work.** In Cursor's SQLite rebuild, a frontier planner with cheaper
  workers cost about an eighth of GPT-5.5 doing everything alone. The skill keeps a whole task on a
  primary subscription's model and gives cheaper models research and fully specified steps, because its tasks arrive
  as objectives, not detailed instructions, and the owner's subscriptions are already paid for. Cursor's
  result is one task with an exact specification, measured with its own model. GitHub's Copilot Fusion, which
  routes each turn between efficient and stronger models, topped an independent coding-agent index at a third
  of the cost per task of Claude Code with Opus 5.5 at max; it bills per token at API prices, and keeps one
  root model per conversation because switching loses the prompt cache, the same cost our own trace found
  before the skill moved its Antigravity tasks off an Orchestrator that switches models.
- **Low reasoning with re-runs can beat high.** Anthropic's model guide reports Opus 5.5 at low, with
  failures re-run at high, passing about 97% of a SWE-bench Pro subset at $0.17 a task against 95.3% at
  $0.29 all at high. That needs an automatic pass or fail for every task. The skill's tasks arrive as
  objectives whose success a review gate judges, not a test that says pass or fail, and a re-run doubles a
  task's time; low on its own scored about 8 points lower. The rule stays until the owner decides the
  proposal sent to skill-evolution (see this check's report).
- **Anthropic suggests Fable for long unattended runs.** The same guide says to move up to Fable 5.2 "for long
  unattended runs", and Epoch found Fable's work better at about twice Opus's time. The skill keeps Opus as
  the home model and Fable rare by the owner's decision of 2026-11-11, within the Fable week's budget; the
  evidence bears on which tasks get Fable, which the contract states per task.

- **Several agents can beat one on a task with a clear score.** In noisy data, METR's swarms "seem to
  increase performance over best-of-k controls on tasks with a clear metric to optimize" (relatively
  consistently only on its nanoGPT speedrun), and the best of k "typically performs better than a single
  very long serial run". The skill gives each task's work to one agent, using a harness's multi-agent mode
  inside a task only sparingly: its tasks are objectives a review gate judges rather than one score,
  METR's swarm experiments "used approximately $500k in tokens", and large swarms "seemed harmful to
  performance" where agents had to make their own measure. Several attempts at a single-score task stay
  out for now, by the owner's decision of 2026-11-29 on the skill-evolution proposal, until a run has
  such a task that plateaus.

## Left out

Weighed and not cited, so later checks don't weigh them again unless they change; a line marked "(not yet read: <why>)" wasn't weighed yet, and the next check weighs it first:

- [AI Agent Pull Requests on GitHub: Frequency, Structure, and Merge Conflict Rates](https://arxiv.org/abs/2607.04697)
  (arXiv 2607.04697, 2026): a seven-page preprint with no venue and no named affiliations.
- [Passes Alone, Fails Together: Benchmarking Semantic Coordination in Parallel LLM-Agent Development](https://arxiv.org/abs/2609.25396)
  (arXiv 2609.25396, 2026): a workshop paper. Its finding, parallel changes that pass alone and fail
  together, fits the rule that a dependent's brief says what its predecessors added.
- [Confident and Wrong](https://arxiv.org/abs/2603.25764) (arXiv 2603.25764, 2026): false "done" claims in
  1,750 trajectories; a single author and an observational sample.
- [When Do Agent Loops Mistake Stagnation for Progress?](https://arxiv.org/abs/2607.25152) (arXiv 2607.25152,
  v2 29 September 2026): an agent judging its own cycles claimed progress in all 54, while 56% showed no
  measured gain; two authors without named affiliations, and a pilot of 54 cycles.
- [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863) (arXiv 2606.09863, June
  2026): false success claims across agent benchmarks; a single author and a workshop paper (FAGEN at ICML
  2026).
- [Engineering Reliable Coding Agents](https://arxiv.org/abs/2608.13867) (arXiv 2608.13867, August 2026): a
  314-page review of the system around coding agents; a single author.
- [From Faulty Claims to Incorrect Patches](https://arxiv.org/abs/2610.32338) (arXiv 2610.32338, October
  2026): faulty claims in agents' reasoning on SWE-bench Pro; it bears on how a task agent reasons, not on a
  rule of the orchestrator.
- [Anthropic: Safely scaling multi-agent teams with Claude Fable 5.2](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)
  (9 November 2026): first-party and relevant (one Git branch per agent, a restart from the last save), but
  one run the authors call a "toy experiment".
- [Cognition: Introducing Devin Bots](https://devin.ai/blog/introducing-devin-bots) (17 November 2026): a
  coordinator that merges what passed CI and review, close to this skill's design, but a launch post with no
  method.
- [Cognition: Devin Review 2.0](https://devin.ai/blog/devin-review-2) (5 November 2026): a product post, and
  it bears on review-gate rather than on this skill.
- [Anthropic: Building always-on agents](https://claude.com/resources/articles/building-always-on-agents) (13
  November 2026): wakes, progress files and quiet-by-default advice, but a guide with no method.
- [GitHub: Building an agentic memory system for GitHub Copilot](https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/)
  (updated 12 November 2026): merge rate 90% with memories against 83%, with no sample size; bears on no rule.
- [Reducing Inference Cost of Coding Agents with Timeout Cascades](https://arxiv.org/abs/2611.24324) (18
  November 2026): GPU-hour costs of open-weight models, not subscription usage; bears on no rule.
- [Who May Overrule the Agent?](https://arxiv.org/abs/2611.05390) (2026): a single author.
- [Loop Engineering](https://arxiv.org/abs/2611.18571) (2026): one production setting that the authors say "is
  not a controlled benchmark".
- [SWE-Shift: Evaluating Coding Agents in Evolving Workspaces](https://arxiv.org/abs/2610.32196) (23 October
  2026): changes delivered to an agent mid-task cut success for all 17 systems, but the paper names no
  affiliations, and the skill avoids such changes by starting dependents only after merges.
- [Continue or Restart? The Limits of Early Failure Prediction in Coding Agents](https://arxiv.org/abs/2610.35971)
  (26 October 2026): continuing beat cold restarts, which bears on the relaunch rule, but measured on
  open-weight models on SWE-rebench issues under 75,000- to 100,000-token caps, far from hours-long
  frontier tasks.
- [Take It From Here: Evaluating Coding Agents On Project Takeover](https://arxiv.org/abs/2611.07307) (5
  November 2026): 37 executable targets, and even given the correct target requirements agents passed 9.01%
  of target tests, so it can't tell a brief from a history.
- [Truthgate](https://arxiv.org/abs/2611.23335) (17 November 2026): agents checked against a record they
  can't edit; a single author.
- [Beyond Prompts: Runtime Contracts for Coding Agents](https://arxiv.org/abs/2611.19549) (14 November 2026):
  rules enforced while the agent works; a single author.
- [Exercised, Rarely Recovered](https://arxiv.org/abs/2611.27090) (20 November 2026): recovery in 50 agent
  harnesses and runtimes from public reports; a single author and five pages.
- [Markdown Is Not a Firewall](https://arxiv.org/abs/2611.27112) (20 November 2026): a single author.
- [A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work](https://arxiv.org/abs/2611.05094)
  (3 November 2026): an orchestrator that judged its own work was the weak point, but nine features run by
  the two authors themselves.
- [Beyond the Agent Harness: Boundary Criteria for Software-Factory Orchestration](https://arxiv.org/abs/2611.06946)
  (3 November 2026): a single author and a single operator's pipeline.
- [A Trust Layer for Agent Evaluation](https://arxiv.org/abs/2610.07274) (v2 5 November 2026): audits
  recorded benchmark scores, not a run's reports; bears on no rule beyond the report-checking sources above.
- [Anthropic: A practical guide to shipping with Claude Code](https://claude.dev/blog/the-work-after-you-open-a-pr/)
  (24 November 2026): an agent that watches a PR and escalates after three attempts at one issue; a product
  guide with no method or figures.
- [Anthropic: Using a "chaos loop" to harden the Claude Docs launch](https://claude.dev/blog/chaos-loop-claude-docs-launch/)
  (17 November 2026): a coordinator with up to 30 sub-agents for two weeks, asking its owner only for
  decisions hard to undo; one engineer's single run.
- [OpenAI: Research acceleration: The jagged frontier](https://openai.com/index/research-acceleration-jagged-frontier)
  (18 November 2026): agents' success on internal research tasks rose to 46% at two to four hours and 35% at
  four to eight; bears on no rule beyond METR's time horizons above.
- [OpenAI: Inside the Codex sandbox](https://openai.com/index/inside-the-codex-sandbox) (18 November 2026):
  how the sandbox works, with no figures on prompts or unattended runs.
- [OpenAI: Scaling Git at OpenAI](https://openai.com/index/scaling-git-at-openai) (2 November 2026):
  server-side Git for many concurrent pushes; bears on no rule at one checkout's scale.
- [Diffs Are Cheap, Show Me the Trajectory](https://arxiv.org/abs/2611.31316) (23 November 2026): trajectories
  given to reviewers; bears on what review-gate gives its reviewers, and is cited in its evidence.
- [Does Training-Free Delegation Improve Cost Efficiency in Multi-Agent Software Engineering Systems?](https://arxiv.org/abs/2612.02273)
  (1 December 2026): read-only delegates cut cost with no significant change in results, which fits the
  read-only fast helpers, but the orchestrators were Claude Haiku 4.5 and Kimi 2.6, generations back.
- [Compose: Orchestrating Coding Agents for Large-Scale Multi-Repository Code Migrations](https://arxiv.org/abs/2612.06202)
  (Microsoft, 3 December 2026): a contract, one worker per repository and user-authorized iterations, close
  to this skill's design, but a system description that compares no design against another.
- [Full Visibility Makes Agent Swarms Converge Prematurely](https://arxiv.org/abs/2612.10221) (7 December
  2026): swarms of 32 agents on single-score problems, open-weight models, three or four runs per condition;
  the skill runs no swarms, and single-score attempts stay out by the owner's decision.
- [I Told You Not To: Coding Agents Break Owner Rules They Can Still See](https://arxiv.org/abs/2612.09551)
  (version 2, 8 December 2026): a rule restated just before the task was broken far less often than one in the
  AGENTS file; two authors and one open-weight model.
- [Who Said That? Identity and Intent in Coding-Agent Handoffs](https://arxiv.org/abs/2612.13980) (8 December
  2026): 12 cases from two authors.
- [METR: Measuring AI Uplift on a Fixed Research Task](https://metr.org/notes/2026-11-30-measuring-ai-uplift-on-a-fixed-research-task/)
  (30 November 2026): seven participants per model, on Opus 4.6 and Fable 5, generations back.
- [METR: Takeaways from practicing incident investigation](https://metr.org/notes/2026-12-01-takeaways-from-practicing-incident-investigation/)
  (1 December 2026): agents' accounts of their own actions were unreliable, but one team's case study of
  its own evaluation runs.
- [Google: Try your Google AI Ultra plan in eligible coding agents](https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/)
  (9 December 2026): a pilot to 9 January 2027 giving Ultra a separate monthly allowance for Gemini 4 models in
  OpenCode and other agents, which bears on fast helpers never using OpenCode's paid models; a launch post
  with no figures for the allowance.
- [Google: How agents are reshaping software engineering](https://blog.google/innovation-and-ai/technology/developers-tools/google-antigravity-varun-mohan/)
  (30 November 2026): an interview; its figures for Antigravity's Orchestrator come without a method.
- [OpenAI: Sierra completes 3 months of work in 2 days with Codex](https://openai.com/business/customer-stories/sierra-internal-ai-codex)
  (4 December 2026): a customer story.
