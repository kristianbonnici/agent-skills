# The user's computer: permissions, staying awake, shared resources

A long run happens on the computer the user uses every day, while they are away or, in an evening run, sometimes still at it. Whatever needs them (a password, a click on Allow, a setting) is done before they leave. Whatever the run touches outside the repository is left as it was found.

A task on another of the owner's computers changes this: its keep-awake, pre-flight and cleanup run in threads there, and most of the watching below doesn't reach it ([computers.md](computers.md)).

The commands below are for macOS, where these runs happen. On another system, apply the same steps with its own tools.

## 1. What can't happen unattended

Anything that asks for a password or Touch ID. Agents never type one, and helpers never do either. On macOS that includes:
- `sudo` and anything run through it, `sfltool`, `DevToolsSecurity`, `tccutil reset`, `systemsetup`, `pmset` changes, `softwareupdate`, `.pkg` installers, and user changes with `dscl` or `sysadminctl`;
- creating or reading keychain items (`security add-…`, `security find-… -w`), and tools that store credentials there;
- System Settings panes behind the lock.

Each of these is either done in the warm-up while the user is there, or the task skips it and lists it under "Couldn't check". Never give agents standing `sudo` (a `NOPASSWD` rule in sudoers): doing the admin steps once in the warm-up gets the same result with far less risk.

## 2. Build the permissions list

Work out what the tasks need, then add what the kind of project usually needs. Be generous: the user prefers granting too much to finding a prompt in the morning. List only what's missing, after reading the current state.

| Kind | How it's granted | Typical items |
|---|---|---|
| **Admin commands** | The user pastes one block into Terminal | Developer mode (`sudo DevToolsSecurity -enable`), so profilers and debuggers run without prompts; toolchain licenses and first-launch steps (`sudo xcodebuild -license accept`, `xcodebuild -runFirstLaunch`); toolchain components and tools the tasks will install |
| **Privacy permissions for the harness app** | Prompts in the warm-up, or System Settings → Privacy & Security | Accessibility, Screen Recording, Developer Tools, Automation of System Events, Finder and each app the tasks script; Full Disk Access if tasks read protected folders |
| **The computer-use helper** (Codex) | The same, if it is listed separately | Accessibility, Screen Recording |
| **The app the tasks build or test** | Prompts in the warm-up | Whatever it asks for: Accessibility, Microphone, Camera, Speech Recognition, Automation… Test builds must keep one signing identity, or every build asks again. |
| **Credentials** | Resolve dependencies once, before launch | Run the project's install or resolve step in the integration checkout (`npm ci`, `uv sync`, `swift package resolve`…), so worktrees find packages cached. A keychain prompt then gets "Always Allow". Tasks never create keychain items: test keys and secrets live in files in the run directory. |
| **Settings for the run** | The user changes them, or you, with their approval | Automatic screen lock off and Stage Manager off when any task or helper uses the real screen (Stage Manager hides windows from Codex's screen capture), and in an evening run the screen saver's password too, or both set well after the time the screen waits for the user to be away ([section 6](#6-shared-resources-and-disk)); Do Not Disturb on, so banners don't cover windows under test |

Under T3, every command a task runs is a child of T3 Code. macOS asks on T3 Code's behalf ("T3 Code wants to control Finder"), and the permission belongs to T3 Code. Under plain Claude Code or Codex, it belongs to the terminal or app they run in.

Read the current state first. These commands only read:

```sh
DevToolsSecurity -status                                     # want "Developer mode is currently enabled."
sysadminctl -screenLock status 2>&1 | tail -1                # want "screenLock is off"
defaults read com.apple.WindowManager GloballyEnabled 2>&1   # Stage Manager: want 0, or "does not exist"
pmset -g | grep -E '^ *(sleep|displaysleep) '                # system and display sleep, in minutes (0 = never)
```

The owner's profile ([routing.md](routing.md#6-the-owners-profile)) lists what earlier runs granted on this computer, so ask only for what's new.

## 3. The warm-up

Right after approval, while the user is still at the computer (about five minutes):

1. Give the user the admin block to paste into Terminal, if there is one.
2. Make each remaining prompt appear on purpose, from the harness the tasks run under (in T3, from your own thread), so they all come at once and the user clicks Allow on each. Each command waits until its prompt is answered, so never run one in the foreground: start each in the background with its output in a file in the run directory (`… > <run directory>/warmup/<name>.txt 2>&1 &`, recording its process ID), then read the files after a minute. One still running is a prompt nobody has answered: stop it by its process ID and count that permission as missing.

   ```sh
   osascript -e 'tell application "System Events" to get name of first process'   # Automation: System Events
   osascript -e 'tell application "Finder" to get name of startup disk'            # Automation: Finder
   osascript -e 'tell application "<app>" to get name'                             # Automation: each app the tasks script
   echo 'import ApplicationServices; print(AXIsProcessTrustedWithOptions(["AXTrustedCheckOptionPrompt": true] as CFDictionary))' | swift -   # Accessibility
   echo 'import CoreGraphics; print(CGRequestScreenCaptureAccess())' | swift -     # Screen Recording
   ```

   Some permissions can't be added from a prompt: Developer Tools, a permission that needs the app restarted, or one denied before (Automation then fails with error -1743). For those, the user switches it on in System Settings → Privacy & Security.
3. Run each check again and show the result, for example "7 of 7 granted". Record it in the ledger, and in the owner's profile under this computer's "Machine" section with the date.
4. Start keeping the computer awake (section 4), or keep the one already running from before discovery.

If the user doesn't wait for the warm-up, launch anyway: the one-off wake you scheduled before posting the admin block ([prepare.md](prepare.md)) brings you back about 10 minutes later if nobody answers. Tasks then skip what isn't granted and list it under "Couldn't check" — except a `Live UI check: required` task missing a permission needed to capture its live window (such as Screen Recording), which stops at `ready` with `"live UI check pending"` rather than merging unverified UI.

## 4. Keeping the computer awake

A sleeping computer stops every task. So, from the warm-up to the finish (from before discovery when approval came in advance, below), keep it awake. On macOS:

```sh
<skill folder>/scripts/detach caffeinate -i -d -t <seconds>   # -i: no idle sleep; -d: keep the display on (needed when anything uses the screen)
```

- **With approval in advance, start it first.** When the owner approves before the contract is written ("launch everything now") or may step away before it is finished, and any task may use the screen, run `<skill folder>/scripts/detach caffeinate -i -d -t <seconds>` as the very first step, before discovery, the contract or its second opinion, with a generous `-t` (12 hours is plenty until the estimate exists). Keep its process ID in your notes until the ledger exists. In Prepare, confirm it still runs (`ps -p <pid>`, starting a new one if not), and record it in the ledger and as `keep_awake_pid` in `watch.json` (the snapshot of the owner's processes will list it: it is the run's, not theirs). To replace it (a longer `-t`, or `-i` alone when no task will use the screen), start and confirm the new one first, then stop the old one by its process ID. If the run is called off or the contract declined before Prepare, stop it by that process ID. A short `displaysleep` can run out while the contract is prepared, and `caffeinate -d` can't wake a display that is already off: the session then reads locked even with screen lock off, and every live UI check of the run waits for the owner.
- **Check the session isn't locked before launching UI tasks:** before each launch of a task that may use the screen (later waves, dependents, reserve tasks and relaunches too), on the computer it runs on (over SSH or its machine thread for another computer, [computers.md](computers.md)), `ioreg -n Root -d1 -a | grep -A1 CGSSessionScreenIsLocked` must not show `<true/>`. If it does, nobody can unlock it until the owner is back: record it in the ledger and the report, and expect every `Live UI check: required` task to stop at `ready` with `"live UI check pending"` once its code, checks and code review are done.
- `scripts/detach` starts it in a session of its own and prints its process ID. Never `nohup … &`: that only ignores the hang-up signal, and a host app that restarts (T3 updating itself overnight) ends its shells' process groups, the keep-awake with them, leaving the computer free to sleep while no heartbeat can notice.
- Confirm it runs (`ps -p <pid>`) and record its process ID.
- Use `-i -d` from the warm-up (or from before discovery) for as long as any task still to run may use the real screen, and `-i` alone once none will, counting reserve tasks and relaunches as tasks still to run: a display kept awake while no screen work is left keeps the window server drawing for nothing. Never let the display sleep while screen work remains, and don't hand that to the tasks: when the display sleeps, macOS may lock the session even when the screen-lock setting reads off, and a task that wants the screen later finds it locked, with nobody to type the password.
- Set `-t` to the run's estimate plus a few hours, record the process ID in the ledger, and start a new one if the run outlasts it.
- Stop it at the finish, or if the user stops the run.
- It keeps the computer awake, but a screen lock the user set still locks it, which is why "automatic screen lock off" is in the permissions list.
- **It stops only idle sleep.** A sleep something asks for (the Sleep menu, the power button, an app or an automation telling System Events to sleep) passes `caffeinate`, and the Mac then runs the tasks only in dark wakes of a few minutes, in which a check takes far longer and a heartbeat can still say all is well. So in Prepare, list scheduled wakes and sleeps (`pmset -g sched`) and ask the owner about automations that sleep the Mac; for a run they leave unattended, the warm-up's admin block offers `sudo pmset -a disablesleep 1`, which no request can pass, and the report's "Side effects" gives `sudo pmset -a disablesleep 0` to undo it. `run-watch` reads `pmset -g log` and prints a `slept` line for each sleep since the run began.
- In a run that starts while the user is at the computer, `-d` matters most once they leave: a screen that waits for them to be away ([section 6](#6-shared-resources-and-disk)) is wanted exactly when nobody touches the computer, which is when the display would otherwise sleep and lock.
- Say in the contract that you will do this.

## 5. The user's own things

In the contract, list what belongs to the user and must be left as found: their running copy of the app, its settings and data, services it depends on, its link scheme and app identity, their other apps' windows, and their dev-server ports.

- **Snapshot at the start**, into the run directory, before the warm-up changes any setting. Adapt it to the project, for example:
  - the app's settings (on macOS, `defaults export <domain> <file>` for restoring with `defaults import`, and `defaults export <domain> - > <file>.xml` for comparing: a file export is binary);
  - the list of files in `~/Library/Preferences`;
  - background services (`launchctl list`);
  - the settings the run itself turns off or on: automatic screen lock (`sysadminctl -screenLock status`), Stage Manager (`defaults read com.apple.WindowManager GloballyEnabled`), and a Focus the user set for the run;
  - app copies registered with the system (on macOS, `"$LSREGISTER" -dump | grep '^path:'`, with `LSREGISTER=/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister`, which isn't on the PATH);
  - virtual machines and containers, which run under a daemon (`lume ls`, `cua sb ls`, `docker ps`, `tart list`, whichever exist);
  - free disk space.
- **Rules for the briefs:**
  - launch your own build by its path (on macOS, `open -a <path>`), because a link or app identifier can open another copy;
  - give your build its own settings, sockets and data folders;
  - prefer launch arguments to writing the user's settings; when a step writes one anyway (a settings window that remembers its last page, a first-run window), read the value first and put it back right after;
  - close only windows you opened;
  - stop only processes you started, by the process ID you recorded, never with `pkill`, `killall` or a name or pattern, which can match another task's build or the user's own app;
  - never press global keyboard shortcuts, and never operate the user's own running copy of the app: use only builds and windows you launched;
  - never send work to the user's live services.
- **System registries** (on macOS, LaunchServices, login items, launchd): when unregistering builds or removing entries, match exact paths or bundle identifiers, never a substring, and look at every match before changing anything. If a wrong entry was changed, restore it at once (`"$LSREGISTER" -f <app>` re-registers an app) and note it for the report.
- **Sandbox containers** (`~/Library/Containers/<test build's identifier>`): don't delete them during the run. macOS asks for the user's password before removing an app's container, and nobody is there to answer. Leave them, and list them under "Side effects" as safe to delete.
- **At the finish, compare with the snapshot:**
  - restore changed settings;
  - delete leftover test files;
  - unregister builds whose worktrees were removed (on macOS, `"$LSREGISTER" -u <app>`);
  - turn back on what the run turned off, where no password is needed (Stage Manager, with `defaults write`); a setting only the user can restore (automatic screen lock needs their password) goes in the report's "Side effects" with how to turn it back on;
  - list anything you couldn't restore under "Side effects" in the report.

## 6. Shared resources and disk

- **Leases.** Some resources only one or two tasks can use at a time: the real screen, the GPU, a hardware device, a single test account, and the processor's capacity for builds and heavy test suites (a `cpu` lease, with about one slot for every two performance cores, so timing checks aren't failed by contention). Declare them in the contract, and let tasks take turns with `scripts/lease`. Copy it into `<run directory>/bin/` at the start and write `<run directory>/leases.json` (when another run shares the computer, use one lease folder for both instead, below), for example:

  ```json
  {"screen": {"slots": 1, "max_minutes": 15, "wait_minutes": 45}, "gpu": {"slots": 2, "max_minutes": 30, "wait_minutes": 60}, "cpu": {"slots": 5, "max_minutes": 45, "wait_minutes": 150}}
  ```

  Briefs give tasks the command (`<run directory>/bin/lease acquire screen --owner <task ID>`). Turns are first come, first served, and a lease expires after its limit.
  - Tasks hold a lease only while using it.
  - **A cpu slot is a share of the cores, not a whole computer:** `lease run cpu` starts the command at low priority (nice 10) and caps its parallel jobs at cores ÷ slots (`MAKEFLAGS`, `CARGO_BUILD_JOBS`, `CMAKE_BUILD_PARALLEL_LEVEL`, and a `swift` wrapper that adds `--jobs`, on the command's PATH; `"jobs"` in `leases.json` sets the cap). So briefs run builds and test suites through `lease run cpu`, calling tools by name. In an evening run with the owner present, give cpu `"slots_while_owner_here"`, one less than its `slots`: while they are at the computer, a new acquire gets only that many. A lease folder shared with another run needs the current `scripts/lease` in its `bin/` for this (copy it over; the lease state in `locks/` stays): an older copy runs commands at full speed and ignores the key.
  - **One command, one cpu slot.** A timing run takes one slot like any build: `lease` refuses `--all` on the cpu (exit 2), since every slot held by one task is a build another task can't start. Only a run that names a reason in the contract sets `"all_ok": true` for cpu in `leases.json`. `--all` on other resources, such as the whole GPU for a timing run, works as before. A lease folder shared with another run needs the current `scripts/lease` in its `bin/` for the refusal.
  - **A turn is bounded.** Renewing (acquiring again with the same owner) is only for finishing the same check. While others wait, a holder's turn lasts at most `turn_minutes` (by default the resource's `max_minutes`), counted from when the first of them began waiting. A renewal after that, or one that would leave less than a minute, releases the lease and exits 76, and the task queues again behind the others. A holder that doesn't renew keeps its lease until it expires, at most `max_minutes` after its last acquire, so a waiter waits at most about `turn_minutes` plus `max_minutes` for each holder ahead of it. Set `turn_minutes` above the longest single check.
  - **A wait is bounded too.** A task waits at most `wait_minutes` for a turn (exit 75), then stops or goes on as its brief says (for an effective `Live UI check: required` task, stopping at `ready` with `"live UI check pending"` rather than merging; for advisory checks, listing under "Couldn't check" unless that check is the task's main deliverable). Size `wait_minutes` for the queue you expect: for `screen`, base it on the count of live-UI-required tasks times `turn_minutes` (a flat 45 minutes starves several UI tasks in a row). Too short, and everyone behind the first waiter skips or stalls their check.
  - **When the user may be at the computer** (an evening run, or one they don't leave at once), the contract says so, and the screen waits until they are away: give it `"needs_owner_away_seconds": 300` in `leases.json`. The first waiter in line then gets the screen only once it is unlocked and nobody has touched the keyboard, mouse or trackpad for that long (on macOS, `HIDIdleTime` read with `ioreg`; a state that can't be read counts as not away; on other systems the script refuses a resource with the key, so leave it out and keep screen work for when the user is gone). The queue keeps its order, and the wait counts toward `wait_minutes`. The requirement lives in `leases.json`, not in each command, so a task that takes the lease can't skip the wait, and a run sharing the lease folder gets it too. Copy the current `scripts/lease` into a shared folder's `bin/` before adding the key: an older copy ignores it and has no `check`.
    - Everything that touches the real screen or the speakers waits for that lease: moving the pointer, posting events, recording or capturing the screen, opening windows on it, and sound out loud (a real voice, a recording's audio). Until then, tasks use what needs no lease, and silent test engines.
    - Only the first acquire waits for the user: a renewal, and a `lease run` command once started, don't look again. So during its turn the holder runs `lease check screen --owner <task ID>` between steps, at a point where it has posted no events of its own for `owner_back_seconds` (default 30), since any input counts. Exit 0 means go on. Anything else means stop at the next safe point, quit what is showing, release, and acquire again later: 1 the user is back, 2 the screen is locked (or its state can't be read), 3 the lease is no longer the task's, 64 a mistake in the command. Use `lease run` on such a screen only for a command of a minute or two.
    - The user's automatic screen lock, and a screen saver that asks for the password, must be off or start well after `needs_owner_away_seconds`; otherwise the screen locks before the user counts as away, and every wait ends "the screen is locked". The contract asks for it with the other settings for the run (section 2).
    - Tasks finish everything that doesn't need the screen before they queue for it: the code, tests, offscreen checks, the full validation, a commit and the code review gate (round 1+), so a screen turn only captures and verifies (followed by `review-gate`'s `"visual look"` on the live captures).
    - Size the screen's `wait_minutes` for when the user is likely to leave plus the number of live-UI-required tasks waiting. If no turn comes within it, a task with an effective `Live UI check: required` stops at `ready` with `"live UI check pending"` and the exact scene rather than merging unverified UI; only non-required or contract-waived tasks merge on their other checks with the scene under "Couldn't check" (unless that check is the task's main deliverable).
  - For non-UI checks and tasks classified `rendered is enough`, prefer checks that need no lease (rendering a view to an image needs none). Live-UI-required desktop tasks always take the `screen` lease rather than substituting an offscreen render.
  - A merged task never waits for a lease. Its own leases are released only once its processes have stopped ([integration.md](integration.md#cleanup-after-a-merge)).
  - When another orchestrator runs on the same computer, both use one lease folder ([routing.md](routing.md#running-beside-another-orchestrator)).
- **Disk.** Check free space on every wake.
  - Tasks keep large files (profiler traces, recordings, downloads) in the run directory, never in the temporary folder: what can be made again in their `scratch/` folder, evidence beside it. They list downloads with sizes in the handoff.
  - **A merged task's scratch** is deleted in its cleanup ([integration.md](integration.md#cleanup-after-a-merge)), with `scripts/prune-runs --scratch`.
  - **Harness temp folders aren't scratch.** Claude Code keeps a temporary folder for each working folder its sessions ran in, `${CLAUDE_CODE_TMPDIR:-/tmp}/claude-<uid>/<the folder's path, every character but letters and digits as "-">/<session>/` (`scratchpad/`, `tasks/`), which outlives the worktree and is never cleaned. A merged task's cleanup removes those of its worktree and its run folder with `scripts/prune-runs --harness-temp <worktree> <run directory>/<task ID> --apply` (without `--apply` it lists them with sizes), the finish checks every task's, and `run-watch`'s disk line names one that grows. Codex, OpenCode and Antigravity keep their sessions' logs and state in their own folders, not a folder per worktree: history the run leaves alone.
  - **Older runs** are shrunk to their write-ups with `scripts/prune-runs`, when the contract's approval covers it: only runs whose ledger says `finished` and hasn't changed for a week (`--older-than` days). On a computer that only ran a run's tasks, with no ledger there, the run folder's `run.json` ([computers.md](computers.md#3-pre-flight-on-the-other-computer)) stands in for it: the folder is pruned once the finish time `prune-runs --mark-finished` wrote there and the file's own times are that old and nothing in the folder changed or was put there since, all under the run's lock, which the pre-flight's `--mark-running` and `--mark-finished` take too, so no round starts or finishes there mid-prune; one without that time is never pruned. A folder holding a file named `KEEP` is never pruned either: a run's (the user's way to keep a run whole) or a task's (put in each unmerged task's folder at the finish). Without `--apply` it only lists what it would remove; with it, it removes that and adds a line to the run's `pruned.txt`. It keeps `report/`, `stopped/` and every `evidence/` folder whole, text files up to 10 MB (notes, handoffs, measurements, logs, data, the tasks' small scripts), pictures in `pictures/`, links (never followed) and any git worktree, and removes the rest: `scratch/` folders, copies of other projects (unless a worktree was made from one), builds, downloads, recordings, renders, archives and binaries.
- **Downloads into shared caches** (model hubs, package caches): record each one in the ledger. At the finish, remove only what the run added and nothing else still uses.

## 7. During the run

On every wake:

- **`scripts/run-watch` first** (on a heartbeat, through `scripts/heartbeat`). It reports a password dialog, free disk falling 10 GB in 5 minutes or below 20 GB, swap above 20 GB, a stopped keep-awake or sampler, a process not the run's above 80% of a core for 10 minutes, a virtual machine started since the run began, and a sleep of the Mac ([run-watch.md](run-watch.md) says what to do about each), here and on each other computer it reaches over SSH, where it also names leftover processes ([computers.md](computers.md#8-watching-it)).
- **The user's settings:** act on `run-watch`'s `settings` line ([run-watch.md](run-watch.md)): restore what a test build changed, key by key, and tell its task.
- **Processes:** stop a stray process only by its process ID, after checking with `ps -p <pid> -o command=` that it is the run's.
- **A password dialog on the screen** means a task ran something that asks for one, and nobody will answer it. On macOS, `ps -axo pid=,comm= | grep " /System/Library/Frameworks/Security.framework/Versions/A/MachServices/SecurityAgent.bundle/Contents/MacOS/SecurityAgent$"` finds it: the system's own SecurityAgent, not a test's stand-in by that name elsewhere. Find the command and stop it, tell the task, and note it for the report.
- **A permission dialog for something approved** may be answered Allow, by the task or a helper. Any other dialog is cancelled, and the task mentions it in its report-back.
- **Don't plan on a helper answering prompts mid-run.** The task usually doesn't know a dialog is there. The warm-up is the way to grant permissions.

## 8. Leftover processes

Much of what tasks start outlives the task: computer-use services, test builds, the kit's browsers and app copies, log watchers, monitors. Each keeps using the processor, the screen or memory long after its work ended, and the user finds a warm, busy Mac.

So:
- **At the start,** snapshot the processes into the run directory (`ps -axo pid,lstart,command > <run directory>/owner/processes.txt`), so leftovers can be told from the user's own.
- **After each merge and on every wake,** look for processes started since the run began that belong to it (`run-watch`'s `hog` lines name busy ones that aren't the run's, which you leave running): command lines naming the run directory or a task's worktree, test builds, the kit's browsers and apps, log watchers, and the computer-use helpers of the providers the run used (Codex: `~/.codex/computer-use/Codex Computer Use.app`'s `SkyComputerUseService` and the ChatGPT app's `cua_node` processes, whose working folder is a task's worktree). Stop each by its process ID once no running task uses it; a computer-use service starts again when the next step needs it. One already running before the run started is the user's: leave it, and name it in the report if it runs hot.
- **Virtual machines and sandboxes** (Lume and `cua sb`, Tart, UTM, Docker and Podman containers) run under a daemon, so their processes name neither the run nor a worktree, and the checks above miss them. `run-watch` prints a `vm` line for each one started since the run began, with its memory, and a "still running" reminder on later wakes. At the finish, stop every one the run created, started or restarted, by its name (`lume stop <name>`, `cua sb stop <name>`, `docker stop <name>`); one that was running at the start but used by a task goes in the report's "Side effects", with its memory and the command that stops it.
- **A task that pauses** (a usage window, a long lease wait) quits its test builds and helpers first; stop a paused task's leftovers yourself, by process ID, when it didn't.
- **At the finish,** compare with the start snapshot, stop every leftover of the run by process ID, and list in the report's "Side effects" what you stopped, and anything of the user's that used the processor heavily for hours, so they can decide.

## 9. The usage sampler

The final report shows how the run used its resources: the percent left of each subscription's weekly window (Copilot's monthly one, and a model's own limit such as Claude's Fable week), the estimated dollars left of the owner's Claude API credits when the run spent some of them, a grant expired during it or an estimate was incomplete, and the Mac's processor, graphics, memory and free disk, over the run's own time axis. `scripts/usage-sampler` collects the numbers while the run goes on, and costs no model tokens: the Mac every 30 seconds from `ps`, `vm_stat`, `ioreg` and the disk; the subscriptions every 5 minutes from what the harnesses wrote to their own logs and OpenCode Go's usage endpoint, one web request and no tokens (`provider-usage --cached --go-live`), and every hour a live reading (`provider-usage`, which spends no quota). It takes about 30 s of processor time an hour in all (under 1% of one core), three quarters of it the hourly live reading, which takes about 22 s (it starts `claude`, `codex` and `agy`).

- **Start it in Prepare, once, before the warm-up,** in a session of its own as the keep-awake is ([section 4](#4-keeping-the-computer-awake)): `<skill folder>/scripts/detach <skill folder>/scripts/usage-sampler <run directory>/usage` prints its process ID; record it in the ledger and in `<run directory>/usage/sampler.pid`. It finds `provider-usage` beside itself. A second sampler on the same folder exits at once (code 3), so a restart that forgot to stop the first one does no harm.
- **End it at the finish, in two steps.** The final usage snapshot is `usage-sampler --final <run directory>/usage`, in the foreground (seconds as a rule, at most 5 minutes): one live reading and one Mac sample added to the folder, so every subscription has an end point however short the run; the reading is printed as JSON, and it works while the sampler runs. Then, just before drawing the charts, `kill <pid>` (SIGTERM), by the recorded process ID like everything else you started. It ends within a moment, stopping any reading in progress, and writes its CPU time to `usage/sampler.log`. If a turn dies before the `kill`, the sampler goes on at its usual cost until the heartbeat resumes the finish, which stops it.
- **If it dies,** start it again on the same folder, the same way: the files are appended to, and the graphs show a gap.
- **On a run's other computers** a sampler of their own runs all run with `--machine-only`: the computer's samples alone, no subscription readings, since those are shared and yours reads them. Each starts in that computer's pre-flight and ends in its finish steps, and its `machine.jsonl` comes to you over SSH or the briefs branch ([computers.md](computers.md#9-the-ledger-the-finish-and-the-report)); `run-charts` then draws each computer's processor, graphics, memory and free disk, with a picker for whose. A Mac that doesn't report its graphics load (an Intel Mac) has no GPU line, never a zero, and the Mermaid chart leaves the GPU line out when a sampled stretch has no GPU reading, since a line chart can't leave a point out; a stretch with no sample at all is left out of it, and each computer's Mermaid chart starts at its first sample.
- **The Claude API credits** are an estimate, since no API reports an individual account's balance: `provider-usage` takes the API-billed T3 instance's logged spend since the balance the owner last noted in `${XDG_STATE_HOME:-~/.local/state}/agent-skills/long-horizon-orchestrator/api-credits.json` off the grants (every grant read from one Console page at one time, the file's top-level `balance_at`; grants read at different times are an error, "update every grant from one Console reading"; each charge after that time goes to the soonest-expiring grant that hasn't expired by then and overflows to the next), and reports `claude_api` with `left_usd` (both live and `--cached`, from local files only). The figures are T3's list-price `costUSD`, so use that is discounted or priced differently makes the estimate drift; update the file's balance when the Console is looked at. The sampler records it in `providers.jsonl` like the subscriptions, as dollars left with each grant's expiry, and keeps `incomplete` when the log scan was cut short or met a log it couldn't read (the balance may then be too high). A missing T3 log folder gives an error and no balance, which the sampler doesn't record. Without the credits file there is nothing to record, and the run is not affected. The sampler passes `provider-usage --api-since <run-start>` (the time it began, kept in `usage/run-start` so a restart goes on from the same one), so every reading carries `api_spend_since_usd`: all the API cost T3 logged since then, a running total that never restarts when the owner replaces the Console reading. The charts take the run's spend from its rise, what expired from each expiring grant's own last dollars less the spend charged to that grant (each credit's `spent_usd` from the same time-ordered allocation, so spend logged just after an expiry counts for the next grant; each expiry keeps its own time), leave out a sample whose log scan was cut short (its total dips and its balance is too high; it only raises the incomplete warning), and treat anything else that moved the figure (a corrected balance, a new grant, up or down) as a correction, so no change of reading cancels spend and none hides an expiry. The panel and the usage line show the credits when the run spent some, a grant expired during it, or an estimate was incomplete at any reading, with what isn't plain spending named in the label, the summary line and `usage.mmd`'s title (the expired dollars, the spend beside them, "balance corrected +$45" or "−$20") and the figure marked as an estimate (and as incomplete when it is).
- **Known limits of the credits' report:** when the owner changes the Console reading in the same sampling interval as a grant expires, spend logged just after the expiry may be counted against the expired grant (the figures still add up; the split is off by that spend); and spend logged in a T3 log file that is rotated away during the run is missed. Both need a rare coincidence; the label still says it is an estimate.
- **The folder holds only numbers and times** (`machine.jsonl`, `providers.jsonl`, `run-start`, `sampler.log`). `scripts/run-charts` reads it when the facts file names it, and a run without the folder draws what it always drew.
- When another run uses the same subscriptions, the windows' numbers are shared totals, not this run's: say so under the graph ([final-report.md](final-report.md#usage-graphs)).
