# Task brief

A task agent starts with no memory of your conversation. Its brief, with the run's common file it points to, is everything it knows, so the two must be self-contained. They have to cover where to work, what is settled, what done looks like, how to merge, when to stop, and how to tell you.

## One message: the brief, no goal

Send the brief as the task's only message, on every host. Don't queue a `/goal` after it. The brief's stop conditions and its report-back define the end, and the heartbeat ([host-t3.md](host-t3.md#heartbeat-a-backup-for-silent-tasks)) catches a task that goes quiet without reporting. A subagent's final message is its report.

A queued goal never made a task finish required work: it started only when the brief's first turn ended, and after the report it kept tasks working and pushed them into breaking their rules.

A planner packet's prompt may begin with `/goal`: drop that line, put its checks into the brief's Validation, and its blockers into "Blocked".

## One common file for every brief

Much of a brief is the same for every task: the rules about the owner's things, the permissions the warm-up granted, the leases, the ports already taken, the help sections, and the rules the run learns as it goes. Put all of that into one file, `<run directory>/briefs/common.md` (template below), and keep in each brief only what is the task's own. Each brief tells its agent to read the common file first. Save the briefs next to it, as `<run directory>/briefs/<task ID>.md`.

When a rule changes during the run, add it to the common file with the time, so that tasks launched later get it. A running task read the file at its start: send it the new rule too. A queued follow-up reaches it only when its current turn ends, so send a rule that matters now, such as a safety rule, as a steer (in T3, `t3_thread_send` in mode `steer`), which reaches the running turn.

## Brief template

Fill in every angle-bracketed item with project-specific content, and drop any section that does not apply. Keep it under about 15,000 characters. A tight brief beats an exhaustive one.

```text
Brief for <task ID>: <one-line objective>.
Read <run directory>/briefs/common.md first. It holds the rules for every task in this run, and they are part of this brief. Check it again before the merge gate: the orchestrator adds rules there during the run.
The project owner has authorized in advance: commits on <task branch>, and the fast-forward of <integration branch> described under "Finish and merge". Nothing may be pushed or published.

Read first: <instruction files such as AGENTS.md and CLAUDE.md, plus the docs and source paths that matter, each with a few words on why>.

Objective: <one coherent outcome, in two to four sentences>.

Boundaries:
- Settled: <decisions this task relies on and must not reopen>.
- Not yours to decide: <choices left to the owner>. Recommend in the handoff; don't implement.
- Deferred: <adjacent work to leave alone>.

Required work:
<For a task that will change more than about 800 lines: "Milestones: 1. <a thin working version of the feature> 2. <the next slice> ... Each passes the review gate and merges on its own. Do milestone 1 now: its items below, then all of 'Finish and merge', and report with milestone=1/<m> after task=. The orchestrator sends the next milestone to this thread once it merges.">
1. <intrinsically necessary item with an observable result>
2. ...

Constraints, besides those in the common file:
- Work only in this task's workspace: <worktree path, or "the active task workspace">. Do not edit other checkouts.
- Use ports <ports> for servers you start by hand. Tests you commit bind port 0 and read the port back.
- Keep this task's files that must outlive it (handoff, evidence logs) in <run directory>/<task ID>/.
- <For a task in a multi-agent mode (Ultracode, Ultra): "At most <n> sub-agents at once, <m> in all", from the contract.>
- <Rules for this task only, such as a resource it alone may use.>

<Optional "Help available" sections from routing.md that only this task gets. Include one only when the orchestrator has checked that the provider has room.>

Validation (show the output in the conversation):
- <exact commands>
<If the task changes visible UI: "Live UI check: <required | rendered is enough because <all three conditions hold> | waived (contract)>. (You may upgrade 'rendered is enough' to 'required', never downgrade 'required'.) Live means the running build, the state reached by real input, and a capture as the window server or browser composited it (web tasks may use a throwaway headless browser profile with no screen lease; desktop tasks take the screen lease as the common file says). Capture each state the diff changes plus the state where native/system chrome is showing (such as hovered or active controls), as both a full window and a native-resolution crop of the changed region (add light/dark or narrow/wide only when the diff depends on appearance or size). Open and inspect every capture yourself, verifying every system-drawn control is still visible, uncovered and reachable. Captures count for the commit they were taken on; retake only if a later commit or rebase touched files that draw that window. Before taking the real screen, confirm it is unlocked (ioreg -n Root -d1 -a | grep -A1 -E 'IOConsoleUsers|CGSSessionScreenIsLocked' must print IOConsoleUsers and no CGSSessionScreenIsLocked followed by <true/>; a check that prints nothing counts as locked). If a required live check cannot run (locked screen, capture failed, or the screen lease timed out), do not retry a locked screen and do not merge: report status=ready with 'live UI check pending' and the exact scene to run. Only non-required or contract-waived checks go under 'Couldn't check' and merge (unless a real-screen check is this task's main deliverable).">
<If a non-UI task has an advisory real-screen check: "Real-screen checks (advisory): <list>. Take the screen lease as the common file says and confirm the screen is unlocked first. If it is locked or the window can't be captured, don't retry: list each under 'Couldn't check' and continue to the merge gate on the other checks (unless that check is this task's main deliverable).">

Finish and merge:
1. Commit on <task branch> following the project's commit rules. Review the staged diff, stage explicit files, and never commit credentials, local traces or scratch output.
2. Pass the review gate: follow the `review-gate` skill (the common file says where it is) at level <light, standard or deep>, or higher if your diff touches a deep area. It chooses your reviewers, and you check every finding and fix the real ones with tests, as additional commits. Only blockers hold back the merge; list each open follow-up with the fix it needs in the handoff. A review that stops converging (the gate says when, five rounds at most) means stop: report status=ready with the open findings.
3. Rebase onto the latest <integration branch>. Resolve conflicts by meaning. Regenerate generated files rather than hand-merging them. Re-run the full validation<, or only what the common file's rule for many tasks merging at once names>. If resolving a conflict changed logic (not only generated files, docs or imports), send the resolution's diff to your cross reviewer, as the review gate says for a conflict resolution. For an effective `Live UI check: required` task, if the rebased commits touched files that draw the captured window (even on a clean rebase), release any held `merge` lease first, retake the live captures on the rebased head, and run `review-gate`'s `"visual look"` before merging (or stop at `ready` with `"live UI check pending"` if capture cannot run).
4. Merge gate: only if every check passes, no blocker remains open, every prerequisite whose commits would enter `<integration branch>` has already merged (never fast-forward a branch stacked on an unmerged `ready` prerequisite — report `status=ready` with `"waiting on pending prerequisite"` instead), and — for an effective `Live UI check: required` task (from the contract or upgraded by you or a reviewer) — either the orchestrator sent explicit clearance citing a recorded owner verification of the final window-drawing commit (which stands in for both captures and a reviewer verdict), or live captures for the final window-drawing commit exist and at least one eligible reviewer returned an affirmative, non-voided visual review verdict (or the orchestrator sent explicit clearance after a recorded fallback visual inspection), confirm that <integration checkout path> is on <integration branch> with no tracked modifications, then run:
   git -C <integration checkout path> merge --ff-only <task branch>
   If the fast-forward fails because the branch moved, go back to step 3. Never force-update, never push.
   If one check misses narrowly while the main goal is met, don't merge, and don't loosen, skip or re-baseline the check: report status=ready with "narrow miss", the check's threshold and its results before and after your change, then stop. The orchestrator decides, and may tell you to merge.
<For the "leave on branch" policy, replace steps 3–4 with: "Rebase onto <integration branch, or for a task stacked on another, that task's branch>, re-run validation, and stop. Do not merge.">

Blocked. Stop without merging, report the evidence, then do the report-back:
- <conditions that genuinely need the owner: missing prerequisite, a product decision, a blocker you can't fix safely, checks that cannot pass>
- <A dirty integration checkout at the gate is not one of these either: report status=ready, and the orchestrator retries once it is clean.>
- <For an effective Live UI check: required task, a live UI check that could not run (locked screen, capture failure, or screen-lease timeout) is not a merge pass: report status=ready with "live UI check pending" and the exact scene instead of merging. Advisory real-screen checks on non-required or waived tasks go under "Couldn't check" and do not block the merge unless that check is the task's main deliverable.>

Estimate: <the contract's range for this task>. It is a sizing guess, not a timer. Don't wait, and don't add scope to fill it.

Handoff (in your final message, and saved as <run directory>/<task ID>/handoff.md): what changed; evidence for each required item; any work handed to a helper (which harness, model and reasoning level, for what, and any switch after a limit); validation output, with the commit each check ran on (a check that ran before your final commit counts only for that commit: say so, rather than claiming it for the final head); "Live UI check" (when the task changed visible UI: classification, result, captured commit SHA, capture paths, and visual review summary); the Review section the review gate defines, its first lines in its exact format; in T3, any reviewer or helper thread IDs you could not settle; the commits merged (git log); "Couldn't check": checks that couldn't run and why, with what the owner should look at; untested platforms; "Pictures": if you changed something the owner can see, one to three pictures of it, each with its absolute path and a one-line caption (see the common rules); "Open decisions": questions for the owner, each with a sentence of context and your recommended answer with its reason (a recommendation only; don't build on it); elapsed time and token usage if available.

Report back (your very last action, whether you finished or are blocked):
<host-specific report-back instruction from the host reference, with the orchestrator's ID filled in>
After the report, your work is over: start no new checks or changes unless the orchestrator sends a follow-up.
If your head or the merge changes after a report (review fixes, a rebase, a follow-up, a merge you were told to do), report again, with the next report number.
```

## Common file template

```text
Rules for every task in run <run ID>. Your brief points here, and these rules are part of it. The orchestrator adds rules at the end during the run, each with its time.

The owner is away for the whole run. <Or, in an evening run: The owner may be at the computer this evening and asleep later.> Never ask them anything, and never wait for them: no question tools (AskUserQuestion, request_user_input, an "ask" tool), no approval prompts. Decide yourself what is reversible and within your brief; put every other question under "Open decisions" in your handoff.

- Fix the cause, not the case: before fixing anything, state the cause and what else it breaks, fix its siblings together, and test the family of cases (other values, lengths, forms, callers), not only the example reported. A fix that matches the reported text, a list of exact cases, or a threshold tuned to one sample is not a fix; a narrower stopgap ships only when your handoff names it one, with the cause left open.
- Install dependencies only from existing lockfiles; never change the lockfiles.
- No pushing, publishing, deploying, or contacting outside services. <project-specific rules, such as live API calls or secrets>.
- Reviews: before your merge gate, follow the review gate, <absolute path of the review-gate skill's SKILL.md>, at the level your brief names. <Prefer Antigravity's claude_and_gpt_models bucket for Claude reviews while every reported claude_and_gpt_models_* window is under about 80%, failing over to claudeAgent if limited.> <Antigravity's claude_and_gpt_models bucket is spent for this run: exclude Antigravity Claude reviewers and use claudeAgent for Claude reviews.> <claudeAgent is short: prefer Antigravity's claude_and_gpt_models bucket for Claude reviews while under about 80% and within budget, else use Claude fallbacks.> <Neon can't review for this run (Antigravity's gemini_models budget is spent): treat Neon and Hydrogen as unavailable for every review role and use review-gate's Neon-can't-review fallbacks (or report ready with no reviewer available).> <Codex is reserved for Deep: the review gate drops Sol on Claude-authored Standard reviews and keeps Sol for Deep and Gemini-authored changes.> <Codex is short: the review gate uses its stand-ins for Codex.> <Claude is short: the review gate uses its non-Claude fallbacks.> Reviewers and helpers you start run no builds, tests or scripts and no command that may ask for approval: end every reviewer's and helper's brief with "Run only read-only commands (git diff, git log, git show, reading files). Don't create files or folders, don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it. If you'd like a test run, name the test and what it should show in your report instead." (for a helper's step that edits files, add after the first sentence "Apart from that, edit only the files this step names."), and run a test they name yourself. While you wait on one, check its thread for a pending approval (`t3_thread_read`: `pendingRequestCount` above 0, or "Subagent needs approval"): stop it with `task_cancel` at once and relaunch it once with that line, and record the relaunch; one that asks again is limited. In T3, settle every idle reviewer thread you started once the review gate ends (per `review-gate`, or directly if your copy of `review-gate` didn't settle them) and settle any non-review helper thread you delegated once finished or stopped (never while still running): call `t3_thread_organize({action: "settle", threadId: "<id>"})` one thread per call, always passing `threadId` explicitly (never omit `threadId`, which would settle your own thread), and list any thread you could not settle in your handoff.
- Do all the work on your own thread. Hand work to another provider only as a "Help available" section or the review gate allows, never the rest of the task. If your usage limit runs out, simply stop: the orchestrator resumes you on your thread after a short 5-hour reset, or hands off the task on a weekly limit or budget when a peer primary subscription has room.
- Keep files that must outlive your task in <run directory>/<your task ID>/, not in /tmp, which a restart clears. Put everything that can be made again in <run directory>/<your task ID>/scratch/: builds and app copies, downloads, other projects' source code, intermediate renders and screenshots, traces and recordings you don't cite. Your harness's own temporary or scratchpad folder is not a scratch folder: keep nothing large there. Before you report, list anything over 100 MB you left outside your scratch folder. The orchestrator deletes that folder once your work merges, and older runs keep only their text files, report and pictures/, so keep evidence outside it: notes, measurements, logs you cite, and the pictures in pictures/. Evidence that isn't a text file up to 10 MB or a picture (a large log, a recording or trace you cite) goes in <run directory>/<your task ID>/evidence/, which is kept whole; anything else outside these is removed later. List downloads with their sizes in the handoff, and what you put in evidence/ with its size and why.
- Options for the owner: when your task makes options for the owner to choose between (icons, designs, names, layouts, wordings), number every option you made and show all of them in ONE overview image where they can be compared side by side, never a shortlist. Never further sheets that show the same options again in other sizes, appearances or layouts. A property the overview can't show (such as legibility at 16 px) goes into the same image as a small row. A recommendation is one line of text under the image, never a filter on what is shown. The overview goes in pictures/ and counts as one of the pictures below; it may be taller than 1600 px when the options need the room.
- If you change something the owner can see (a screen, a window, a page, a chart), keep one to three pictures of the result in <run directory>/<your task ID>/pictures/ for the final report: before and after where that helps. Take them from your own build with sample content only, never the owner's own content. For a task with `Live UI check: required`, choose those pictures from your live captures (full window + native-resolution crop of the changed region, showing real mounted/interactive/hovered chrome — never a poster, placeholder or mock) and pass them to `review-gate` (in round 1 when already taken, or in a `"visual look"` after taking them); only static `rendered is enough` tasks prefer offscreen renders or pictures unit checks already made. Save report picks as PNG or JPEG at most 1600 px wide (`sips -Z 1600` on macOS; keep native-resolution crops unscaled when needed for review), and list each under "Pictures" in your handoff with a one-line caption.
- Never run a command your harness stops to approve, since nobody is there to approve it: in Claude Code, `rm -rf` on a path built from a variable (`rm -rf "$DIR/$name"`) asks even with permissions bypassed, and so does any deletion inside a `sh -c`/`bash -c` script, `eval`, a subshell, `$(…)`, a loop, a function, a heredoc or an `&&`/`;` chain (`rm`, `find … -delete`, `xargs rm`, `git clean`): "This shell -c script runs rm and could not be checked". Delete only with a Bash call of its own that is nothing but `rm` and literal absolute paths, or leave the deletion to the orchestrator and list the paths in your handoff.
- Never run anything that asks for a password, Touch ID or keychain access: sudo, sfltool, DevToolsSecurity, tccutil, installers, creating keychain items<, project-specific ones>. Granted for this run: <permissions from the warm-up>. If a step needs more, skip it and list it under "Couldn't check" — except an effective `Live UI check: required` task missing a permission needed to capture its live window (such as Screen Recording), which stops at `ready` with `"live UI check pending"` rather than merging. If a dialog asks for one of the granted permissions, Allow is fine; cancel any other, and mention it in the report-back.
- Stop only processes you started, by the process ID you recorded. Never use pkill, killall, or a process name or pattern: one can match another task's build or the owner's own app. Close the windows and app copies you opened by their window or process ID. Before you stop or pause for long (a usage limit, a long lease wait) and before you report, quit what you started that would keep running: test builds, browsers, log watchers, monitors.
- <If any task uses the real screen:> Computer use: do every step yourself with Cua Driver from your own harness (its cua-driver tools; a click on a drawn canvas that doesn't register goes again with delivery_mode "foreground"). Hand a step to another provider only as a "Help available" section allows, after your own attempt at it failed.
- Never press global keyboard shortcuts, and never operate the owner's own running app or their windows. Use only the builds and windows you launched.
- The owner's things: <from the contract: their running app, its settings and data, services, their ports>. Launch your own build by its path, with its own <settings, sockets, data folders>. Prefer launch arguments to writing the owner's settings; if a step writes one anyway, read it first and put it back right after. <Don't delete test builds' sandbox containers: macOS asks for a password.>
- Ports and folders of other tasks<, and of the other run>: <list>. Don't stop or reuse them.
- Tests you commit bind port 0 and read the port back. Your task's ports are only for servers you start by hand, because every task runs the tests that land on <integration branch>.
- <If the run has leases:> Shared resources: take <resource> with `<lease folder>/bin/lease acquire <resource> --owner <owner prefix><your task ID>` only while you use it, and release it right after (`release`, or `lease run <resource> --owner ... -- <command>` for one command). Renewing is only for finishing the same check: once your turn is over and others wait, a renewal releases the lease (exit 76), so stop using the resource and queue again. Two things of yours that hold one resource at once (such as a soak and a measurement) each take an owner name of their own (`<owner prefix><your task ID>-<use>`), since a second acquire under the same name counts as the same turn and can release the first. If no turn comes within the wait (exit 75), a task with an effective `Live UI check: required` stops at `ready` with `"live UI check pending"` (include `lease`'s timeout reason — contention vs. owner present — and the exact scene) instead of merging; only advisory or waived checks go under "Couldn't check" and merge (unless that check is the task's main deliverable). For non-UI checks and tasks classified `rendered is enough`, prefer checks that need no lease (rendering a view to an image needs none); `Live UI check: required` desktop tasks never substitute an offscreen render for the `screen` lease. Once merged, don't wait for a lease. <If the run has a cpu lease:> Run every build, test suite and heavy script through `lease run cpu`, which starts it at low priority with its parallel jobs capped, and call the tools by name (`swift`, not its path) so the cap applies. One command takes one cpu slot, a timing run too: `--all` on the cpu is refused (exit 2).
- <If the owner may be at the computer:> The screen only while the owner is away. Anything that moves the pointer, posts events, records or captures the real screen, opens windows on it, or plays sound out loud needs the screen lease, and its acquire waits until the owner has been away <the screen's needs_owner_away_seconds, as minutes>. Before you queue for the screen, finish everything that doesn't need it: the code, tests, offscreen checks, the full validation, a commit and the code review gate (round 1+). The screen turn then takes the live captures and verifies them; for an effective `Live UI check: required` task, send those captures to `review-gate`'s `"visual look"` (fixing any visual blocker with refreshed captures and re-review). Only that first acquire looks at the owner: during your turn, run `<lease folder>/bin/lease check screen --owner <owner prefix><your task ID>` between steps, at a point where you have posted no events yourself for <its owner_back_seconds, default 30> seconds, and use `lease run` on the screen only for a command of a minute or two. On any exit but 0 (1 the owner is back, 2 the screen locked, 3 the lease is gone, 64 a mistake in the command), stop at the next safe point, quit what you showed, release the lease, and acquire again later. If no turn comes (or the screen is locked), a task with an effective `Live UI check: required` stops at `ready` with `"live UI check pending"` and the exact scene rather than merging unverified UI; only non-required or contract-waived tasks merge on their other checks with the scene under "Couldn't check" (unless that check is the task's main deliverable).
- <If more than about four tasks build at once:> Timing limits under load: if timing limits are the only failures in a full check, run the failing tests once more alone through the cpu lease. If they pass alone, or the failures differ from run to run and your change doesn't touch what they measure, put both outputs under "Couldn't check" and merge. A timing test that fails alone, twice, is a real failure.
- <If more than about four tasks merge into one branch:> Merging beside other tasks: once the full check has passed on a head of yours, a later rebase that applies cleanly needs only a build, your focused tests and the tests of any file both sides changed, through the cpu lease; then merge at once — except for an effective `Live UI check: required` task whose rebased commits touched files that draw the captured window, which must release any held `merge` lease, retake the live captures, and get a `"visual look"` before merging. A rebase with conflicts, or one that changes code your work calls, needs the full check again. The orchestrator runs the full check on <integration branch> at the finish.
- <If another orchestrator runs:> Another run works on <its code areas>. Don't edit them; its merges into <integration branch> are normal, so rebase onto them as onto any other.

<"Help available" sections from routing.md that every task gets.>

Rules added during the run:
- <time>: <rule>
```

## Report-back message

Keep it short and machine-friendly. The facts you need sit on the first lines; a few plain sentences follow:

```text
[long-horizon-orchestrator] run=<run ID> task=<task ID>< milestone=<n/m>> status=<merged|ready|blocked|failed>
branch=<task branch> head=<commit> integrated=<yes|no>
agent=<harness/model/reasoning level that did the work> helpers=<harness/model/reasoning level × count for each hand-off, or none>
unchecked=<checks that couldn't run, such as real-screen checks on a locked screen, or none>
prompts=<password, keychain or permission dialogs you saw and what you did, or none>
summary: <two to five plain sentences: what was built, what is left, and the decision needed if blocked>
```

A task split into milestones adds `milestone=<n/m>` after its ID, so the orchestrator knows which one merged. The `prompts` line tells the orchestrator about dialogs on the user's screen. The `helpers` line tells the orchestrator about hand-offs it can't see otherwise. The `agent` line is only a cross-check: an agent doesn't always know its own reasoning level, so the report's charts take each agent's harness, model and reasoning level from the orchestrator's own launch record. The `unchecked` line feeds the report's list of things the user should look at.

A task whose usage limit runs out can't send a report at all. The orchestrator notices from the thread's state and resumes it after the reset.

A task reports again whenever its head or its merge changes after a report: review fixes, a rebase, a follow-up, a merge it was told to do. Each report carries the next number in its request ID (`report-2`, …), and the orchestrator acts on the latest.

Use `ready` when the work is reviewed and validated on its branch but not merged: the policy is "leave on branch", the merge gate failed for a reason outside the task (a dirty integration checkout, no reviewer available, a review that didn't converge, `"live UI check pending"` when a required live UI capture or visual review couldn't complete, or `"waiting on pending prerequisite"` for a branch stacked on an unmerged `ready` prerequisite), or one check missed narrowly and the orchestrator decides ([integration.md](integration.md#a-narrow-measured-miss)). Use `failed` for a crash or an environment problem, not for a decision.

## Continuation brief

Use this when a new agent has to pick up a task in its existing worktree and branch (or on a fresh handoff branch/worktree based on it when the host cannot reuse the worktree): for example after its thread became unusable, when a weekly limit or weekly budget moves a running task to a peer primary subscription, or when the user approves moving it. A task paused by a 5-hour quota window doesn't need one; it resumes on its own thread. The new agent must build on the earlier work rather than start over, preserve any completed rounds under `<run directory>/<task ID>/review*/`, rewrite harness-specific helper sections for the new provider/model, and pass both authoring families to the review gate when a handoff crosses between Claude and Gemini.

```text
Continuation of <task ID>. The previous agent (<harness/model>) stopped at <time> because <reason, for example "its thread crashed and could not be resumed">. <With existing_worktree: You continue in the same workspace and branch. | With a fresh handoff worktree: You continue on handoff branch <task branch>-handoff (branched from <task branch>) with the previous agent's uncommitted changes already applied here.> Keep its work, including any uncommitted changes, unless it is clearly wrong.

First: run git status, git diff and git log <integration branch>..HEAD to see what exists. Check <run directory>/<task ID>/review*/ if present and continue from any existing review rounds rather than repeating already-completed unchanged rounds. <If this handoff moved between Claude and Gemini: this task's combined diff now has both Claude and Gemini authors — tell review-gate both authoring families and satisfy every cross-review requirement across both.> The previous agent's last progress: <two to five sentences from its last messages>.

Then finish the original brief below, from "Required work" through "Report back". Report agent=<your harness/model/reasoning level>, and mention the earlier agent in the summary.

<the original brief, with any harness-specific helper sections updated for the new provider/model, and (when launched on a fresh handoff worktree) the new worktree path and handoff branch replacing the old ones>
```

## A run with a task on another computer

Every task of such a run, on your computer too, merges by pushing to the run branch ([computers.md](computers.md#6-commits-travel-through-the-remote)). In each brief, the authorization line names that push instead of the fast-forward ("commits on <task branch>, and the non-force push to the run branch `lho/<run>` described under 'Finish and merge'. Nothing else may be pushed or published."). In "Finish and merge", step 3 rebases onto `origin/lho/<run>` after a `git fetch origin`, with its rules on conflicts, their review and the validation unchanged, and step 4 ends with `git push <remote> HEAD:refs/heads/lho/<run>` in place of the fast-forward (a rejected push sends it back to step 3; never force), with its narrow-miss rule unchanged. The common file's rule on pushing names that push as the one allowed.

Under "leave on branch", the authorization line names the push of <task branch> instead, step 3 rebases onto `origin/lho/<run>` (or the predecessor's pushed branch) and step 4 becomes: push it once, `git push <remote> HEAD:refs/heads/<task branch>`, and stop. If it must change after that push, push the new head as `<task branch>-r<n>` rather than forcing, and report that name.

A task elsewhere also gets its brief and the common file through git (the line that points to the common file names the `git show` that reads it), a report-back that carries your `environmentId`, and that computer's targets and paths ([computers.md](computers.md), sections 5 to 8). Add to its brief: end with the report as your final message, name any dialog you saw, and check free disk before a heavy build.

## Before sending

- Every placeholder is filled in, and the brief and the common file make sense to someone with no other context.
- The brief points to the common file, and the common file holds every rule added so far.
- The ports and paths don't collide with the user's dev servers or with other running tasks.
- The integration branch name, its checkout path and the task branch match the ledger.
- The run directory path is filled in and exists, and no path in the brief points into `/tmp` for anything that must survive a restart.
- The orchestrator ID in the report-back instruction is your own ID, copied exactly.
- The permissions, lease and owner's-things lines in the common file match the contract and what the warm-up granted.
