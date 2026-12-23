# Final report

The reader is returning after hours away, and probably after several tasks' worth of activity. They want to know whether it worked, what is new, and what they need to decide. Write for that person, not for a reviewer.

## Rules

- Post the report in the chat as your final message, every time the run ends: all tasks merged, some blocked or parked, or stopped early. Post it again, whole and updated, when the outcome changes later, for example after the user's own check lets a blocked task merge. Save a copy in the run directory, but a saved file is not a report the user has received.
- Use plain English. Write "What was built" as what the user can now do or what got better, and where to find it, and each "What needs you" item as a two-sentence decision block (the context, then the question or step) with its recommendation. Never put function or symbol names, commit hashes, internal finding IDs (`#11–#13`) or file paths the user doesn't need to act into either section; leave out test counts and review mechanics too. Technical references stay in the task handoffs, or in one compact footnote line at the end.
- **Latest round first.** On a run with more than one round, lead with this round: the opening sentences, "What was built" and "How it ran" (run time, usage, cost and efficiency) cover this round, from `run-costs --round latest` and `run-charts --round latest`, whose `summary.txt` lines are the round's. The whole run gets one brief footnote line, the last line of `summary.txt` ("All 3 rounds: …"); earlier rounds' work appears only there or where this round built on it.
- Gather every open or actionable item into one zero-duplication list, "What needs you", grouped into three explicit tiers — `### Must handle`, `### Worth doing`, and `### Nice to have`, exactly these headings in this order and no others, every item under one of them (omit empty tiers; omit the whole section when all tiers are empty and no defaults were taken). Write the report from this template even late in a long run or after a context compaction, and check the saved copy with `scripts/report-offer --check-report <run directory>/report/final-report.md` before posting: it names any other heading (`### Worth checking yourself`, `### Decisions waiting on you`), an item under no tier, and a `Must handle` or `Worth doing` item without its `Recommended:` line:
  - **Must handle:** blockers, blocked/parked/failed/stopped/unmerged tasks (with kept worktree/branch/`KEEP`/Fable view or split's kept branch where relevant), pending live UI checks, open decisions from task handoffs and your decisions log that block continuing, and external posts requiring attention (below).
  - **Worth doing:** each merged Deep change that only Claude reviewed (any of its task's `review*/review.json` records says `"claude_only": true`, with no later whole-diff read by another family), as owed a look by another family before release; meaningful post-merge review follow-ups not carried by a follow-up task, checks the user should verify themselves (from tasks' "unchecked" lines), narrow-miss follow-ups, reviewer-held edge cases a task tagged lower only when they are practical (a real case a user could hit, worth a follow-up or the user's own check), and repeated project-side test flakes or confirmed slow checks/test suites.
  - **Nice to have:** optional polish, small nits, and low-urgency cleanups (summarized as a count in the spoken reading).
  - **Not listed:** a reviewer-held case that is theoretical or negligible (a timestamp in year 9999, an input no caller can produce), where the recommendation would be to leave it undone, goes in no tier, neither `Worth doing` nor `Nice to have`. Count such cases in one quiet clause on the closing line ("2 narrow reviewer-held edge cases were left undone in task handoffs; ask if you want the list"); the handoffs keep them.
  Each item appears **once** across the whole report (never duplicated across tiers): a step that carries out a decision is that decision's `Recommended:` answer ("yes, as one small task after a few days of use"), never a second item. Phrase a decision as a question with one sentence of context and a step as what to do, in the order to take them within each tier.
- External posts from the run: put into "What needs you" (`### Must handle`) every open or unverified post (including a comment whose parent is open or unverified), every unresolved `pending` external-post attempt (so the user can confirm whether it published), every unreachable receipt source (task, computer and path), and any closed, merged or resolved post whose maintainer reply asks for action. For each listed post, give its canonical URL (or target/topic for an unresolved attempt), its finish-check state and any maintainer replies or lookup failure, and — for open posts — recommend handing off follow-up to a dedicated daily watcher thread in T3 (or give a short follow-up prompt on hosts without persistent scheduling). Closed, merged or resolved posts that need no action get a one-line outcome under what was built or side effects instead.
- Recommend an answer to each item where there is a real choice (whether to do it, when, or how). Base it on what the run learned, such as the tasks' findings, their recommendations and the checks, and give the reason in one sentence. When you have no good basis, say so and name what would settle it. Label it as a recommendation: the decision stays the user's, and nothing was built on it. Never present something a task chose on its own as settled.
- Be honest about anything that didn't finish, was blocked or wasn't verified, such as untested operating systems or a skipped check. One line each is enough.
- Offer the technical detail rather than including it. Each task's full handoff is in its thread and the run directory, and the ledger holds the rest. Never link to `/tmp`.
- A report posted while tasks still run begins with "Interim report:" and names what is still running. The final report is the run's last act: nothing new starts after it without the user's go-ahead.
- Show what changed: the tasks' pictures under their items ("Pictures" below), and in T3 the run map right above the report ("Run map").
- With OrbOS's tools, offer the report to listen to, with its tour, once, just before posting it ("Offer it to listen to, with its tour" below). The tour waits with the reading for the user to play, so no live tour is needed. When the offer couldn't keep it, give one only when the user asks for it after the report. Neither changes the report, and neither holds up the finish.

## Template

```markdown
<One or two sentences: is everything merged into <integration branch>, was anything pushed, and the one thing to do to see it (for example "restart the API server").>

## What was built

**1. <Plain name> (Task A)**
<Two or three sentences in everyday language: what you can now do, and where to find it.>
<If it changed something you can see: its pictures, each on its own line. In T3, `![<caption>](<absolute path>)`; elsewhere, `<caption>: <absolute path>`. If it made options for you to choose between, its one overview image of them, numbered as the task numbered them, with its recommendation as one line under it.>

**2. ...**

## How it ran

<The run-time line from `summary.txt` (see "The run's facts" below), for example: "Run time: 6h 45m (00:50–07:35), including 1h 38m paused for quota (a pause that stopped only some tasks names them instead: 'with C and E paused for quota at times'). The orchestrator worked 25m over 18 wakes; the tasks worked 5h 06m together, with at most 4 running at once.">

<With usage samples: the usage line from `summary.txt`, its second line (see "Usage graphs" below), for example: "Usage: Claude weekly 62% → 59% left, Fable weekly 90% → 71% left; Codex weekly 100% → 96% left; Antigravity Gemini weekly 100% → 94.6% left, Claude and GPT weekly 100% → 92% left; Copilot monthly 88% → 85% left; Claude API credits $314 → $200 left (estimate; $114 expired at 02:00). The Mac peaked at 72% CPU, 61% GPU and 49.8 of 64 GB memory, and free disk went from 168.6 to 151.2 GB.">

<In T3, the cost line from `summary.txt` (see "Cost at API prices" below), for example: "Cost at API prices (estimate): $631 — what the run's tokens would have cost at the providers' API list prices, not what the subscriptions cost. By role: orchestrator $50.19, tasks $544, reviewers $36.02, helpers $0.33. By model: claude-opus-5-6 $423, claude-fable-5-2 $175, … Incomplete: its harness keeps no token counts that can be read (copilot): 1 thread. Prices: …">

<When `costs.json`, finished `review*/review.json` records, or `times.log` are present: the deterministic efficiency line from `summary.txt` (its last line, or with `--round` the one before the all-rounds line), for example: "Efficiency: reviews 24% of cost | gates 1 Deep, 3 Standard, 0 Light | avg 1.8 rounds/gate | 0 zero-blocker extra rounds | longest wait 14m".>

<Outside T3 only: the dependency graph and the timeline; see "Run charts" below, and the usage charts when there are any ("Usage graphs"). In T3 the run map above the report shows all of them.>

<With reserve tasks left that weren't run: which, how much of the budgets was left, and why the run ended anyway.>

<One or two lines the map or charts can't say on their own, such as why the pauses happened, why effort levels changed, a helper that hit a rate limit and what its work switched to, or what you changed because the user asked during the run.>

## Side effects on your computer

<With tasks on another computer: one such list per computer, and the report's other parts as [computers.md](computers.md#9-the-ledger-the-finish-and-the-report) says.>
<Only if any side effects occurred or any lasting disk artifacts remain. One line each, with the time: dialogs that appeared and how they were answered, permissions or settings changed and restored, services reinstalled, files left or removed (test builds' sandbox containers, which need your password to delete, are safe to remove), disk space used and freed (with what pruning older runs freed at the start, when the contract asked for it), the **lasting disk total** remaining on disk after cleanup (listing the actual path and measured size of every lasting artifact over ~5 GB, such as standing VMs, base images, downloaded models or persistent caches), and anything the run couldn't restore.>

## What needs you
<Omit any empty tier; omit the whole section when every tier is empty and no defaults were taken. Every item appears once — never duplicated across tiers.>

### Must handle
<Blockers, blocked/parked/failed/stopped/unmerged tasks (with kept worktree/branch/`KEEP`, saved patch, Fable view, or split's kept branch where relevant), pending live UI checks (why capture couldn't run and the one-step scene to check), open decisions needed before continuing, and external posts requiring attention.>
1. **<Short label>.** <One sentence of context — what's missing, why, and what it needs from you.> <The question?, or the step to take.>
   **Recommended:** <the option you would pick, or whether and when to take the step>, because <one sentence, from what the run found>. <Or: "No recommendation: <what would settle it>.">

### Worth doing
<Merged Deep changes only Claude reviewed, each owed a look by another family before release; meaningful post-merge review follow-ups not carried by a follow-up task, checks to verify yourself from tasks' "unchecked" lines, narrow-miss follow-ups, practical reviewer-held edge cases a task tagged lower (reviewer's case, task's reason, where to look; a theoretical or negligible one you'd recommend leaving undone goes only in the closing line's count), and repeated project-side test flakes or confirmed slow checks/test suites.>
1. **<Short label>.** <One sentence of context — what goes wrong or what to try, and the fix or check it needs.>
   **Recommended:** <whether and when to take the step>, because <one sentence, from what the run found>.

### Nice to have
<Optional polish, small nits, and low-urgency cleanups. Summarized as a count in the spoken reading.>
1. **<Short label>.** <One line on what to polish or clean up.>

<Optional: **Defaults I took. Say if you disagree:** then numbered items in the same form.>

## Skill changes proposed
<Only when the skill-evolution step proposed any, in its form: the top three in full, "**<ID>. <skill>: <short title>.** <what happened and what it cost> <the change> (<where>; <bump>)." with "**Recommended:**" on the next line, then the rest one line each. End with: "Say which to apply ("apply L-K7QM") or skip; nothing changes until you do.">

<One closing line: checks passed on <OS>, <other OSes> untested; when tasks left theoretical or negligible reviewer-held cases undone, "<N> narrow reviewer-held edge cases were left undone in task handoffs; ask if you want the list"; branches, worktrees and merged tasks' scratch and harness temp folders cleaned up (or what was kept, and how to restore; an unmerged task's folder holds `KEEP` until the user deletes it); ledger at <path>, run directory <size> (`prune-runs --size`, with what its second line counts of harness temp folders still left); run map at <path>/run-map.html, to open in a browser; detailed technical notes available on request. By how the offer went: offered with its tour, add "The report waits in the notch to listen to, with a tour of the run: press Tour."; offered without it, add "The report waits in the notch to listen to."; and either way without its tour, with OrbOS's walkthrough tool, add "Ask me to walk you through the run for a tour in the notch (its steps are in <run directory>/report/tour.json)." Not offered: nothing. Add this clause after report-offer has offered the saved copy, so the card's Full Text lacks only it.>

<One usage line, for example: "Usage: Claude Max 20x went from 9% to 31% of the week, its Fable week from 10% to 29% (budget 40%); Codex Plus from 16% to 22%; Antigravity's Gemini week from 1% to 9% (budget 30), its Claude & GPT week from 5% to 13% (budget 25); Claude API credits $314 → $200 left (an estimate; $114 of it expired), when the run spent some, they expired or an estimate was incomplete." Add any pause for a reset (which tasks, from when to when), any Fable task that moved to Opus 5.6 when the Fable week ran out or passed its budget (which task, when, and the Fable week then), any task parked or moved to the Claude API credits after a weekly limit or weekly budget (which task, when, and why), and any other run that used the same subscriptions meanwhile.>
```

## Pictures

A task that changes something you can see leaves one to three pictures of it with captions, listed under "Pictures" in its handoff ([task-brief.md](task-brief.md)).

- Show them under the task's item in "What was built", and list them in the task's `pictures` in the facts file, so the run map shows them on its card too.
- Use them as they are. Don't open them by default: the task agent and multimodal `review-gate` reviewers already inspected them, and opening every picture costs your context. Open a picture only when its caption is missing or unclear, or as the fallback eye when no other-family reviewer could open it or a UI task merged under a waiver.
- They stay in the run directory. Never copy them into a repository, and never link to `/tmp`.
- A task with nothing visible to show leaves none.
- A task that made options for the user to choose between (icons, designs, names, layouts) shows every one, numbered, in one overview image. The report shows that one image per set of options (plus one picture per different subject), never a gallery of the same options in other sizes or layouts. A recommendation is a line of text, never a filter on what is shown: never a shortlist. Twice the owner's pick was on no shortlist. A task on an older brief that left several sheets of the same options: show the one sheet that holds every option, or, if none does, the fewest that together hold them all.

## The run's facts

The run map, the charts and the run-time line are all drawn from one facts file of the run as it actually happened, not as planned.

### Where the facts come from

- **Harness, model and reasoning level:** the host's record you saved at launch, never an agent's description of itself. Note every level change you made during the run. A task's `agent` is only that label (`"Claude Code (T3) · Opus 5.6"`): the map reads the card's maker icon from its model, so a label without one gets a letter instead. A trailing `(...)` in an agent or helper label is parsed as reasoning effort only when it names a recognized level (`above`, `above extra high`, `max`, `ultra`, `ultracode`, `ultrathink`, `xhigh`, `extra high`, `high`, `medium`, `low`) or a transition (`→` / `->`) between them; model codenames and tags such as `(Neon)`, `(Orchestrator)` or `(free)` stay in the model name.
- **Computer:** in a run on several computers, each task's `computer` (`"den-mac"`), from the ledger's tasks table; the map shows it after the model.
- **Launch time:** the host's creation time for the task's thread or agent. Convert UTC to the run's clock (`watch.json`'s `"timezone"`, else the user's local time); every time in the facts is on that clock.
- **Merge time:** the integration branch's reflog, which shows when each task's merge moved it (`TZ=<watch.json's "timezone"> git reflog show <branch> --date=format-local:'%H:%M:%S'`, on the run's clock; without a timezone, plain `git reflog`'s local time). A commit's own date is not its merge time: rebases rewrite it.
- **Worked time:** the sum of the task's turns, each from its start to its completion, from the host's per-turn records (in T3, see [host-t3.md](host-t3.md)). It counts only the task's own agent, not helpers it waited on. Cap it at the total when a task kept talking after its merge. Keep the turns themselves too (a task's `turns`, and the run's for your own): the map's timeline draws them. If the host has no per-turn times, show only the total and say so once under the chart.
- **The whole run:** from the user's approval of the contract (its time is in the ledger) to the final report. Your own worked time is the sum of your turns in that span, from the host's per-turn records of your own thread, and the number of those turns is your wake count. If the host has no per-turn times, give the run's span only.
- **Quota pauses:** from when the first task failed on the limit until you resumed the tasks, from the threads' failed and resumed turns, not from your forecast.
- **Helpers and waits:** the tasks' `helpers` report lines, and your ledger's events. For the map, add each helper's outcome (`status`) and whether it reviewed or researched (`role`). In T3 the costs file is their source: it holds the reviewer and helper threads run-costs finds under the task threads `watch.json` names (those started in the run), so run-charts draws a task's from it when the facts give that task none, and warns when the facts list fewer. Still list in the facts the helpers it can't hold (a relaunched or handed-off task's earlier thread's — keeping `"<task>-prev"` in `watch.json` includes its dollars in the run total, but `run-charts` matches `owner == task["id"]` and does not merge `"<task>-prev"` onto `"<task>"`, so give `"<task>"` the combined helpers list from both threads in `facts.json` and note the predecessor's cost beside `"<task>"` — those of a task whose computer's costs didn't arrive, one started before the run) and the orchestrator's own (`run.helpers`), which run-charts doesn't take from it. A task's list in the facts replaces what the costs file would give, so when you add one it can't hold, give that task's whole list.
- **Summaries and pictures:** a task's one-line `summary` is the plainest form of its "What was built" sentence; its `pictures` come from its handoff (each `src` absolute, or relative to the facts file), and the run's tour shows those in the run directory ([below](#pictures-in-the-tour)).
- **Commits:** a merged task's `commits` are the ones the ledger lists for it. With them, `scripts/report-offer` finds the task's key change for the tour, and `scripts/run-charts --repo <integration checkout>` (including with `--check-facts --repo <integration checkout>`) verifies that every non-`elsewhere` `"merged"` task lists non-empty commits present in that repository (use `"done"` for completed read-only/no-merge tasks). To choose the key change yourself, give the task a `key_change` instead ([below](#offer-it-to-listen-to-with-its-tour)).
- **Rounds:** when the run went on after its report, the ledger's rounds as `"rounds": [{"n", "title", "cause", "start", "end", "base", "head"}]`; a task belongs to the round it launched in (or give its `"round"`), and with `--repo <integration checkout>` run-charts finds each task's `built_on` (the earlier rounds' tasks whose lines its merged commits changed most, from git blame) from the tasks' `commits`. With `--round latest` (or `--round <n>`), run-charts writes that round's run-time, usage, cost and efficiency lines and then the all-rounds line in `summary.txt`, leads the map's header and efficiency strip with the round, and folds earlier rounds' tasks under their round cards; `run-costs --round` reads the same rounds from `facts.json` and adds the round's own costs to `costs.json`. A run with one round is unchanged.
- **The Mac asleep:** `run-watch`'s `slept` lines (also in `times.log`) as `"asleep": [{"start", "end", "reason"}]`, your computer's only: a line `slept <from> on <computer> …` is another computer's sleep, which the charts don't shade; name it in the report under that computer's tasks instead. A round or a sleep still open leaves out its `end` (an interim report): the sleep is drawn to the run's end, or the latest time the facts give.
- **Costs:** the file `scripts/run-costs --json` wrote, as `"costs": {"file": "<run directory>/report/costs.json"}`; leave it out when the run had none.
- **Usage:** the folder `scripts/usage-sampler` wrote ([machine.md](machine.md#9-the-usage-sampler)), as `"usage": {"folder": "<run directory>/usage"}`. Leave it out when the run had no sampler. With tasks on another computer, add `"computers"`: every computer of the run, yours first, as `{"name": "<LocalHostName>", "role": "<its role and tasks, from the ledger>"}` (`"role": "orchestrator · daily Mac"`, `"tasks C, D · Intel"`); each other computer's samples are read from `<run directory>/computers/<name>/usage/`, where `share-usage fetch` put them (or its own `"folder"`). A computer listed with no samples there is named in the usage line and greyed out in the picker. With one computer, leave `"computers"` out.
- **Makers:** each card's mark comes from explicit `"maker"` first (preserving same-company sub-brands such as Gemini/Gemma under `"google"`), then Antigravity's Gemini Orchestrator aliases (`Orchestrator (<codename>)` / `orchestrator-<codename>`), then the model's base name without parenthetical display tags or named `Orchestrator (<codename>)` aliases (`assets/marks/marks.json` knows about 40 makers and harnesses). When the name doesn't say who made the model, add the maker as the host's model ID names it (`"maker": "moonshotai"` for `openrouter/moonshotai/…`); a maker without a mark gets a letter.

Put these facts into `<run directory>/facts.json`, in the run directory itself and never in its `report` folder (relative pictures, `run-costs` and `audit-run` read it there), and run `scripts/run-charts <facts.json> <run directory>/report`. It checks the facts first and draws nothing when a key isn't one its `--help` documents (the orchestrator's label is top-level `orchestrator`, never `run.agent`; the branch and head go in `integration`), the run lacks `orchestrator`, a task's or helper's `status` isn't a known one (`merged`, `done` for completed read-only/no-merge tasks, `ready`, `blocked`, `failed`, `stopped`, `parked`, `replaced`, `running`), `--repo` is given and a non-`elsewhere` `merged` task is missing commits in that repository, or the file sits in a `report` folder; `--check-facts` (with optional `--repo`) runs the same check alone. It writes the run map, both charts in the style below, and `summary.txt` with its totals added up. When `costs.json` (from `facts["costs"]["file"]` or `<output folder>/costs.json`), finished `review*/review.json` records (under `<run directory>/*/review*/review.json` and collected `<run directory>/computers/*/*/review*/review.json` — including named folders such as `review-fixup*` and `review-split*`, skipping `"result": "in progress"`), or `<run directory>/times.log` are present, `run-charts` also computes one deterministic efficiency breakdown — review share % (only when `costs.json` has a complete, positive denominator, else `n/a`), Deep/Standard/Light gate counts (annotated `(partial)` whenever unreadable, malformed, or schema-invalid `review.json` files are skipped or `costs.totals.computers_missing` is non-empty), mean distinct numbered rounds per gate (excluding named looks), zero-blocker extra rounds (consistent with `review-gate`'s `cap_diagnostics`), and longest pause/wait (computed on one offset-aware timeline across `times.log` sleeps, `facts.json` pauses/asleep, and `>= 45m` quiet gaps merged across `<= 15m` islands) — and emits it as the last line of `summary.txt` (with `--round`, the round's, before the all-rounds line) and as a compact efficiency strip under the run map's header. Its `--help` lists the fields. With `--render`, it also draws the charts on a white and on a black background when the Mermaid command line (`mmdc`) is available, so you can look at them before posting. Use it rather than writing the map or the charts by hand: the map is tens of thousands of characters, and `linkStyle` indexes are easy to miscount.

## Run map

In T3, the report's picture of the run is the run map, drawn with `html_render` right above the report. It replaces the two Mermaid charts there. When `costs.json`, finished `review*/review.json` records, or `times.log` exist in the run directory, a compact efficiency strip sits right below the header showing review cost share, gate level split, average numbered rounds per gate, zero-blocker extra rounds, and longest wait. The orchestrator and its tasks are a tree of cards on a canvas the user can pan, zoom and rearrange. Each card shows the model's maker, the model and its level, the status, the one-line summary and the times. Each task's sub-agents fold out under it, and lines show what launched and what waited for what. Under the canvas, the timeline gives each agent a lane, marked with its model's maker: its turns as solid pieces and the gaps between them dimmed, the orchestrator's waits hatched, coloured lines from the orchestrator's lane where it launched each task and where the task reported back, crosses where a task stopped, a relaunch in the lane of the attempt it replaced, and a quota pause hatched in red over the lanes it stopped, never across the whole plot, since other tasks may have worked on. Hovering any piece says what it was and lights up that task in the tree. With usage samples, a panel under the timeline shows the subscriptions' windows and the Mac's load on the same time axis ([Usage graphs](#usage-graphs)). A run that went on in rounds draws each round as a band under the one before: a card with what started it, when and the commit it started from, its tasks, and a pill with the commit it ended on, from which the next round hangs; a task's chip names the earlier tasks it built on (their lines show on hover) and a later round it merged in. Both time axes draw every stretch of 45 minutes or more with no turn as a narrow cut, with its length under "//" on the axis and the times on hover, and round names under the axis. A stretch the Mac slept is shaded "Mac asleep" on both, and its dark-wake samples are left out of the panel.

1. `run-charts` writes three files beside the charts: `run-map.html` (the map on its own, for a browser), `run-map.svg` (the same page, carried as an image) and `run-map-t3.html`, a short page of a few thousand characters that loads the other two, the marks and the pictures by path. It prints the height to give `html_render`.
2. Read `run-map-t3.html` and pass it unchanged to `html_preview` once. Its console should say `run map ready` and nothing should have failed.
3. Pass the same page to `html_render`, titled `Run map · <run name>`, with that height, and then post the report. Don't describe the map in the report: it sits right above it. In the saved copy of the report, put `Run map: <path>/run-map.html` where the map was shown.
4. Never paste `run-map.html` or `run-map.svg` into a tool, and never write the map's HTML yourself: either costs tens of thousands of tokens and invites typos. If the short page fails to draw, post the Mermaid charts instead and say so in one line.
5. When `html_preview` or `html_render` is missing from your tool list, load it with your tool search (`tool_search`, or your harness's own, through T3's `tool_search` and `tool_call` when it doesn't give the tool itself, [host-t3.md](host-t3.md)) and run it, through `tool_call` when you have it, preview first. Only when no search gives it, run `acp-mcp-call` for each missing tool by name (`html_preview`, then `html_render`) with `{"path": "<run directory>/report/run-map-t3.html", …}` as the whole shell command on its own, never inside `python3`, a subshell or a pipeline: wrapped, T3 never turns its result into a drawn page ([host-t3.md](host-t3.md)).

Outside T3, or on a host that can't show HTML, use the Mermaid charts below.

## Cost at API prices

What the run's tokens would have cost on the providers' APIs, at list prices: an estimate for comparing runs, models and roles, never the subscriptions' bill (most of a run is on flat-rate plans and free tiers). `scripts/run-costs` works it out at the finish from T3 Code's own records, as T3's Usage page does:

- **Who:** each thread from T3's state database, by its lineage: the orchestrator's thread (`watch.json`'s `orchestrator_thread`, counted only between the run's start and its `finished`, since one thread may serve several runs), each task's thread, and the threads each task started with `delegate_task`, a reviewer when its title says review, critique or re-look, a helper otherwise.
- **Tokens:** Claude's from the result lines T3 logs per turn (subagents included, 1-hour cache writes apart); Codex's from T3's logged token counts, the rise inside the run, each rise under the model its thread ran then; OpenCode's from OpenCode's own per-message records inside the run; Antigravity's from its local SQLite conversation databases under `T3_USERDATA/providers/antigravity/...` (read only, deduplicated across tables and threads, capturing both orchestrator and worker models, and flagging lines placed by fallback times or inferred from the thread's selected model). Copilot keeps no token counts it can read (and an Antigravity thread whose database is missing or unreadable, whose records are counted under another thread, or whose untimestamped records fall outside the run by fallback time is listed as not counted too). A Claude Code subagent T3 shows as a thread is already in its parent's figures.
- **Gaps are named, never hidden:** the paragraph ends with "Incomplete: …" for every thread it couldn't count or counted only in part (a harness without readable counts, a model with no price, history T3's logs rotated away, an OpenCode session known only by its totals), or says every thread was counted, and that the orchestrator wasn't counted when no thread was given. On the map, a figure that misses something ends in "+", with the gaps on hover.
- **Prices:** LiteLLM's model price list as T3 caches it (with its date), for every provider; a free or Go model gets its list-price equivalent and says it cost $0 or the flat rate. Claude Code also writes its own cost figure; it is kept as a cross-check only, since it disagreed with Anthropic's list prices for some models.

In the report, the "How it ran" section gets the paragraph `run-costs` writes (from `summary.txt`; with `--round`, the round's, with the all-rounds total in `summary.txt`'s last line), and the run map shows each task's cost (its own work with its reviewers and helpers, listed on hover) and the orchestrator's on their cards, and the run's in its header. `report/costs.md` holds the table by role and model, for when the owner asks.

With tasks on another computer, each such computer's finish steps work out its own tasks' costs from its own T3 records and bring them over (over SSH, or sent on the briefs branch); `run-costs` on yours adds them (`<run directory>/computers/<name>/costs.json`), so the total counts every task. Then each table row names the computer it ran on ("Task D (den-mac)"), each card's hover begins "Ran on den-mac", the header lists the total per computer, and the paragraph adds "By computer: studio-mac $412, den-mac $219." A computer whose costs didn't arrive is named: "attic-mac's costs didn't arrive, so task E and its reviewers and helpers aren't counted."

## Usage graphs

With a usage folder in the facts, the run map gains a usage panel right under the timeline, and `run-charts` writes `usage.mmd` and `usage-mac.mmd`, two Mermaid line charts for hosts that can't show HTML, and a second line in `summary.txt`. Nothing is drawn, and nothing is written, for a run without the folder. The panel is part of `run-map.html`, so `run-map-t3.html` shows it with no extra step, and the height `run-charts` prints already makes room for it.

- **How to read it:** it shares the timeline's time axis to the minute. The top band has a line for each subscription the run used, in its maker's colour, flat when it moved less than a whole percent (one it didn't use is left out unless its window moved): the percent left of its weekly window (Copilot's monthly one), with no fill so the lines don't dim each other, falling from 100% as the run uses it, with each reset dotted, where the line jumps back up. A separate limit of one model that the run used, such as Claude's Fable week (or Gemini 4 Argon's on Antigravity's Pro plan), is a dashed line in the same colour; the Fable week also stays, flat, when a task or helper label in the facts names Fable. It is sampled from the hourly live readings only, since the harness logs the 5-minute readings come from don't carry it. The 5-hour windows aren't drawn: they reset several times a night and say little about what the run cost. When the run spent some of the owner's Claude API credits, a grant of them expired during it, or an estimate was incomplete, they get a band of their own below the subscriptions: dollars left from the run's first reading, a dashed line in Claude's colour with no fill, each grant's expiry that falls in the run dotted, labelled "Claude API credits $314→$200 left (estimate; $114 expired at 02:00)" in whole dollars, so an expiry never reads as spending (the spend is the rise of the API cost T3 logged since the sampler began, so a balance the owner corrected, or a new grant, is named in the label as "balance corrected +$45" or "−$20", beside "$43 spent", instead of cancelling the spend, and it can't hide an expiry; spend logged after a grant expired is the next grant's, not the expired one's, and two expiries in one stretch each get their time: "$40 expired at 01:10, $30 at 01:40"). It is an estimate (the balance the owner last noted less the API spend T3 Code logged since, at T3's list prices, so discounted or differently priced use makes it drift), marked "incomplete" when the log scan was cut short, and a run that never touched the credits shows nothing new. Below it the Mac's processor and graphics busy, its memory against the Mac's total, and its free disk: the line is the average of each minute and the faint shade behind it its peak. In a run on several computers, a picker under the panel's title (a row of buttons, one per computer, with its role; Tab reaches it and the arrow keys move along it) chooses whose machine charts these bands show, yours first, under that computer's name; the subscriptions and credits above don't change, since they are shared. Another computer's samples are drawn on your clock, a measure it doesn't report (graphics on an Intel Mac) has no line rather than a zero, a computer that stopped sampling earlier gets its own dotted end, and a computer whose samples never arrived is greyed out with "no samples". `#computer=<name>` in the page's address opens it on that computer, for a picture (with `#cross=HH:MM` as ever). Quota pauses aren't marked in the panel; the timeline shows them on the lanes they stopped. Hovering in `run-map.html` shows a crosshair with the values at that minute and the tasks working then. When sampling ended before the axis does, a dotted line says so, the hover past it says "Not sampled", `usage.mmd` stops there and the usage line ends by saying so.
- **Shared numbers:** a window's percentage counts every use of that subscription, the owner's own and any other run's, not only this run's. When another run used the same subscriptions, say so in one line under the graph, as in the report's usage line.
- **Outside T3,** post `usage.mmd` (the subscriptions' weekly or monthly windows, and the API credits as a share of their highest reading, with their label's notes) and `usage-mac.mmd` (processor, graphics, memory) after the timeline, each in a `mermaid` block, and give the second line of `summary.txt` as the caption. The free disk is in the second chart's title. A run on several computers also gets a `usage-mac-<name>.mmd` per other computer, each starting at that computer's first sample. A chart leaves the GPU line out when a sampled stretch has no GPU reading, and its title says so ("GPU left out: some stretches have no reading"), since a line chart can't leave a point out and a stretch with no reading isn't an idle GPU. A stretch with no sample at all (the computer slept, or its sampler stopped) is left out of the chart for every line, and the title names its times ("no samples 01:10–03:50, left out"), since the axis then jumps there; no line draws a 0 there; the run map shows such a gap as a gap.
- **Several computers in the usage line:** one sentence per computer instead of "The Mac peaked…": "studio-mac (orchestrator · daily Mac) peaked at 72% CPU, 61% GPU and 49.8 of 64 GB memory, and free disk went from 168.6 to 151.2 GB. den-mac (tasks C, D · Intel) peaked at 88% CPU and 13.1 of 16 GB memory, and free disk went from 61 to 48.5 GB.", then "No machine samples arrived from <name>." for one that sent none, and "<name>'s sampling ended at 03:19." when it stopped at another time than yours, before the run ended; yours, when it stopped before the run ended, is "Sampling on <your computer> ended at 03:59; the subscriptions' figures and its own stop there."
- A provider with no reading during the run isn't drawn. A reading from a harness log older than one already taken is left out, since an idle harness's log goes stale.

## Run charts

Outside T3, the report has two Mermaid charts instead of the map. The **dependency graph** shows who launched what, what waited for what, and how the work reached the integration branch. The **timeline** shows when each task ran, for how long, and how much of that time it was working. Draw both, in this order.

### Shared style

Both charts must read well on a white and on a black background, because the user's chat view may use either.

- Use `theme: base` and set `fontFamily` at the top level of the init block. Inside `themeVariables` it is ignored and the text falls back to a serif font.
- Use mid-grey `#71717a` for every text that sits on the background: titles, section names, labels beside bars, helper and parked nodes. Put white text only on filled shapes.
- Colour each task by its reasoning level **at launch**, in three bands, and the orchestrator and integration branch in grey:

  | Band | Fill | Border |
  |---|---|---|
  | Above Extra High (Max, Ultracode, Ultrathink) | violet `#7c3aed` | `#6d28d9` |
  | Extra High | blue `#2563eb` | `#1d4ed8` |
  | High or lower | teal `#0d9488` | `#0f766e` |
  | Orchestrator, integration branch | grey `#52525b` | `#3f3f46` |

- Neither chart type has a legend, so explain the colours and line styles in the chart's title.
- **No text on arrows.** Some chat views draw arrow labels dark on dark. Let line styles carry the meaning, and put any detail into a node.
- **Render both charts before posting**, if a Mermaid renderer is available (for example `mmdc` with a Puppeteer config that points at an installed Chrome), once on white and once on black, and look at the images. Check that no label is clipped or unreadable, and that no arrow crosses a label.

### Dependency graph

A top-down `flowchart TB`, built like this:

- **Orchestrator:** one node at the top, with its harness, model and reasoning level, and the whole run's time (`whole run 6h 45m, worked 25m`). Add any pause as a line, such as `paused 04:17–05:55 · Claude limit`.
- **Tasks:** one node per agent that worked on a task, labelled with the task ID and a plain name. Add a second line only for something the reader must notice, such as `blocked: needs API key`, `crashed twice` or `1 screen check left for you`.
- **Harness and model:** if every task ran on the same harness and model, say it once at the start of the title (`All tasks: Claude Code · Opus 5.6`). Otherwise give each task node a line such as `Codex · GPT-6.1 Sol (High)`, because the same model at a different level is a different worker. The colour shows the level band either way.
- **Launch arrows:** a thin arrow from the orchestrator to every task that started without waiting for another task, whenever it was launched. A task launched hours later because of a quota pause still gets one. Tasks that waited hang below what they waited for instead.
- **Waits:**
  - **Needed its code:** a thick amber arrow (`==>`) from the prerequisite to the task that needed it.
  - **Waited for a free place:** a grey dotted arrow (`-.->`) from the task whose finish made room to the task launched in its place.
- **Helpers:** a rounded node with a grey outline for each helper harness, model and level a task used. It says what was handed over and how many times (`screen check ×1`), and is joined to the task by a dotted line without an arrowhead (`-.-`).
- **Relaunches:** a node for each attempt, the replaced one with a dashed border, joined by a plain arrow. Say why in the replaced node (`crashed twice`).
- **Done, blocked, failed and parked:** a completed read-only/no-merge task (`done`) keeps its colour with no arrow to the integration branch. A blocked task keeps its colour, with a thick red border (failed: amber), and no arrow to the integration branch. A parked task that never started has a dashed grey outline and no fill.
- **Integration branch:** a cylinder labelled with the branch and its final commit. Every merged task gets a faint arrow into it. From tasks on the top row, use the longer arrow `--->`, which keeps them on the top row instead of letting them sink to the row of the tasks that waited.
- **Integration QA:** if a last task tested the integration branch and merged its own fixes, join the two with one two-way amber arrow (`<==>`). Don't add a second branch node after QA; on a long run it only makes the graph longer.

```mermaid
---
title: "All tasks: Claude Code · Opus 5.6 · grey dashed = waited for a free place · amber = needed its code · grey pill = helper · faint = merged into main · two-way = QA tested main, then merged its fixes · colour = effort at launch"
---
%%{init: {"theme": "base", "fontFamily": "Helvetica Neue, Helvetica, Arial, sans-serif", "themeVariables": {"titleColor": "#71717a", "textColor": "#71717a", "lineColor": "#8a8a93"}, "flowchart": {"curve": "basis", "nodeSpacing": 16, "rankSpacing": 46}}}%%
flowchart TB
  O(["Orchestrator<br/>Claude Code · Opus 5.6 (Extra High)<br/>whole run 6h 45m, worked 25m<br/>paused 04:17–05:55 · Claude limit"]):::orch
  A["A · Settings screen<br/>1 screen check left for you"]:::high
  B1["B · Word counts<br/>crashed twice"]:::xhigh
  D["D · Spell check<br/>blocked: needs API key"]:::ultra
  HA(["Codex · GPT-6.1 Terra (High)<br/>screen check ×1"]):::helper
  HB(["Antigravity · Gemini Helium (High)<br/>renames ×2"]):::helper
  B2["B · Word counts, second try"]:::xhigh
  C["C · Command line"]:::high
  F["F · Export"]:::high
  E["E · Docs for D<br/>parked, never started"]:::parked
  MAIN[("main<br/>4e1c2a7")]:::orch
  QA["QA · Integration QA"]:::high
  O --> A & B1 & D
  A -.- HA
  A -.- HB
  B1 --> B2
  A ==> C
  A -.-> F
  D ==> E
  A ---> MAIN
  B2 & C & F --> MAIN
  MAIN <==> QA
  classDef orch fill:#52525b,stroke:#3f3f46,color:#ffffff
  classDef ultra fill:#7c3aed,stroke:#6d28d9,color:#ffffff
  classDef xhigh fill:#2563eb,stroke:#1d4ed8,color:#ffffff
  classDef high fill:#0d9488,stroke:#0f766e,color:#ffffff
  classDef helper fill:transparent,stroke:#8a8a93,color:#71717a
  classDef parked fill:transparent,stroke:#8a8a93,stroke-dasharray:4 3,color:#71717a
  classDef blocked stroke:#dc2626,stroke-width:3px
  classDef replaced stroke-dasharray:5 4
  class D blocked
  class B1 replaced
  linkStyle 0,1,2,5 stroke:#8a8a93,stroke-width:1px,stroke-opacity:0.6
  linkStyle 3,4 stroke:#8a8a93,stroke-width:1px,stroke-dasharray:2 3
  linkStyle 7 stroke:#8a8a93,stroke-width:1.5px
  linkStyle 6,8,13 stroke:#f59e0b,stroke-width:2.5px
  linkStyle 9,10,11,12 stroke:#8a8a93,stroke-width:1px,stroke-opacity:0.35
```

`linkStyle` counts arrows in the order they are written, and `A & B --> C` writes one arrow per source. Recount after every change.

### Timeline

A Mermaid `gantt` chart, built like this:

- **Sections:** `Quota pauses` first, then `First wave`, then `Launched later`, and `Whole run` last. Section bands are drawn faintly, so tinted section colours separate them in both themes.
- **Pauses:** one red bar per pause, labelled with its length (`Paused 1h 38m`). If only some tasks paused, say which in the label.
- **Tasks:** one bar per agent that worked on a task, from its launch to its merge, or to when it stopped if it never merged. Tasks that never started get no bar.
- **Whole run:** one last bar for the orchestrator, from the user's approval to the final report, with its total and worked time (`Orchestrator · 6h 45m, worked 25m`), coloured by your own reasoning level.
- **Labels:** the task ID and plain name; why it started late, if it waited (`needed A`, `took A's place`); the outcome, if it didn't merge (`blocked`, `crashed twice`); the total time and the worked time (`4h 25m, worked 50m`).
- **Reasoning level in the label:** name the level when the colour doesn't pin it down: when it changed during the run (`Ultracode → Extra High`), for any level above Extra High, and for any level below High.
- **Colours come from tags,** because Gantt bars have only four styles: no tag is blue (Extra High), `active` is violet (above Extra High), `done` is teal (High or lower), and `crit` is red (pauses). Here the tags carry no other meaning.

```mermaid
%%{init: {"theme": "base", "themeCSS": ".grid .tick line { stroke-opacity: 0.25; }", "fontFamily": "Helvetica Neue, Helvetica, Arial, sans-serif", "themeVariables": {
  "titleColor": "#71717a", "textColor": "#71717a",
  "sectionBkgColor": "#ef4444", "altSectionBkgColor": "#71717a", "sectionBkgColor2": "#f59e0b",
  "gridColor": "#808080",
  "taskBkgColor": "#2563eb", "taskBorderColor": "#1d4ed8", "taskTextColor": "#ffffff", "taskTextLightColor": "#ffffff", "taskTextDarkColor": "#ffffff", "taskTextOutsideColor": "#71717a",
  "activeTaskBkgColor": "#7c3aed", "activeTaskBorderColor": "#6d28d9",
  "doneTaskBkgColor": "#0d9488", "doneTaskBorderColor": "#0f766e",
  "critBkgColor": "#991b1b", "critBorderColor": "#dc2626"
}, "gantt": {"barHeight": 22, "barGap": 6, "topPadding": 56, "leftPadding": 120, "fontSize": 13, "sectionFontSize": 13, "numberSectionStyles": 3}}}%%
gantt
  todayMarker off
  title Bar = launch to merge or stop · last bar = whole run, approval to report · violet above Extra High · blue Extra High · teal High or lower (effort at launch) · red = quota pause
  dateFormat HH:mm
  axisFormat %H:%M
  section Quota pauses
    Paused 1h 38m                                  :crit, p1, 04:17, 05:55
  section First wave
    A · Settings screen · 35m, worked 30m          :done, a, 01:00, 01:35
    B · Word counts · crashed twice · 1h 10m, worked 1h 02m :b1, 01:00, 02:10
    D · Spell check · Max · blocked · 2h 00m, worked 1h 05m :active, d, 01:00, 03:00
  section Launched later
    B · Word counts, second try · 4h 25m, worked 50m :b2, 02:15, 06:40
    C · Command line (needed A) · 15m, worked 14m  :done, c, 01:36, 01:51
    F · Export (took A's place) · 54m, worked 41m  :done, f, 01:36, 02:30
    QA · Integration QA (after all merged) · 45m, worked 44m :done, qa, 06:45, 07:30
  section Whole run
    Orchestrator · 6h 45m, worked 25m              :whole_run, 00:50, 07:35
```

Copy the init lines of both examples as they are, so the charts look alike from one run to the next. If the user's chat view doesn't render Mermaid, the blocks still read as lists of tasks, times and links, so include them either way.

## Offer it to listen to, with its tour

When the user has OrbOS, its MCP server (`read-aloud --mcp`) gives you `offer_reading` and `walkthrough`, perhaps with a prefix such as `mcp__read-aloud__`. With them, the report waits in the notch to be heard later, and its tour waits with it: the card shows **Tour** beside **Play**, and the user plays the tour card by card whenever they like, without you. Without the tools, skip this section silently. Never `speak` about either: nobody asked to be woken.

### Offer it, just before you post the report

1. Save the report as `<run directory>/report/final-report.md`, the copy the rules ask for.
2. Run `scripts/report-offer <facts.json> <run directory>/report/final-report.md --repo <integration checkout> --pictures <run directory> --ask-for-tour`.
   - **`--repo`** adds the file and picture steps. OrbOS's server reads their paths relative to the folder it was started in, so use it only when that is the integration checkout. In T3 it is, because your thread runs at the project's root. Otherwise use `--no-files`.
   - **`--pictures`** shows the tasks' own pictures from the run directory in the tour.
   - **`--ask-for-tour`** only when you have `walkthrough`. A reading offered without its tour then ends by saying how to ask for it.
   - **`--harness codex`** when you are Codex (the default is `claude-code`).
   - Give the command at least 2 minutes: the offer itself stops after 90 seconds (`--timeout`), and reading the pictures takes a moment.

It writes the arguments beside the report, prints what they hold, and then offers the reading with its tour itself, once. Every field is already within the tools' limits, and words OrbOS would refuse, such as a sentence asking for a code, are left out.

- **The reading** (kind `report`): the outcome first, then what was built, then what needs the user — speaking `Must handle` and `Worth doing` items aloud in order and summarizing `Nice to have` items as a short count (while keeping backwards compatibility for older reports with flat `What needs you` or legacy `Not finished` / `Worth checking yourself` headings). It is plain speech of about two minutes, with no code, paths or IDs, and it ends by naming **Tour**. The whole report is its original, under **Full Text**.
- **The tour:**
  - an opening note;
  - per task, a note of what it built, in two sentences, and how many pictures it left;
  - per task, its key change as a file step, its own pictures, and a picture its commits put in the repository;
  - a closing note with what needs the user.

  At most 50 steps and about 8 pictures (one from each task in turn), never the same file twice. The key change is the largest block one of the task's own commits added, in the file the task changed most: source first, then docs, then examples and experiments, then tests. Only a merged task's commits on the integration branch count, and the lines are found where they are at its head. A task's `key_change` (`{"path": …, "lines": [first, last], "say": "<what the change does, never the code>"}`) overrides it. Without a `say`, the step only says the marked lines are the largest block the task added, so give one for the tasks that matter most.

Act on its last line (also in `offered.json`):

- **`offered r1, with its tour of N steps`**: done. The reading and its tour wait in the notch until the user plays or dismisses them: 8 hours unless they chose otherwise, so a report that comes at night is still there in the morning. No live tour is needed. A step OrbOS refused, such as a picture it couldn't read, was left out and the rest offered again; it names each one.
- **`offered r1 without a tour`**: this OrbOS can't keep a tour, so it got `reading-alone.json`. The live tour below stays the way to see the run.
- **`may have offered` (exit 4)**: the offer went to OrbOS, but its answer didn't come in time. It may already wait in the notch, so don't offer it again; treat it as offered without a tour.
- **`not offered` (exit 3)**: OrbOS's command isn't installed, `offer_reading` is switched off for you, OrbOS refused (for example `busy`, or three offers waiting already), or it didn't answer the handshake. If you have `offer_reading`, call it once with `reading.json`'s fields, or with `reading-alone.json`'s when your `offer_reading` has no `tour` field (an older OrbOS) or answers `refused: this OrbOS can't keep a tour`. When it refuses one of the tour's steps (`refused: The tour's Step n: …`), drop that step from `tour` and call again. Its answer says `with its tour of N steps` when the tour waits; otherwise treat it as offered without one. An error that remains goes into the ledger, and the finish goes on.

Note the outcome in the ledger. An offer's id only works in the session that made it, and report-offer's session ends with it, so a report posted again can't withdraw the old card: it waits until the user dismisses it or it expires, beside the new one. Offer a new reading only when the outcome changed, and run report-offer with `--no-offer` when you only need the files again, as for a tour the user asks for.

### Pictures in the tour

report-offer's own client starts OrbOS's command with the run directory as its pictures folder (`--pictures`), so a tour it offers shows the tasks' own pictures (PNG or JPEG, listed in the facts' `pictures`) with their captions. That folder serves pictures alone: OrbOS reads nothing else in the run directory, and never a name that holds secrets or a link out of it. Your own OrbOS server has no such folder, so `reading.json` and `tour.json` show only pictures in the repository, such as a guide's screenshots that a task updated, and each task's note says how many it left under its item in the report. Never copy the run's pictures into the repository to show them.

### The live tour: only when the tour didn't wait

When the reading's tour waits in the notch, skip this. When it doesn't (an OrbOS that can't keep one, or no offer at all), the tour from `tour.json` can still be given as a live walkthrough. A walkthrough's offer waits only as long as the user's question wait (3 minutes unless they chose otherwise), and a tour runs only while you make its calls. So:

- **Not at the finish.** The report is the run's final message, so a live tour never follows it in the same turn. The report's closing line tells the user to ask for it ("walk me through the run").
- **When they ask,** give it from the same `tour.json`, or a new session can, from the path the report names.

To give it:

1. Call `walkthrough` with `tour.json`'s `offer`. Its first notes are queued with it.
2. Act on the first word of each answer:
   - `started` or `next`: send the next of its `calls`, unchanged, and after the last one its `end`.
   - `waiting` or `paused`: call `walkthrough` with `{"action": "wait"}`, and act on that answer.
   - `back` ("the user wants Step N again"): send step N of `steps` alone (`{"action": "step", "step": …}`), then the steps after it one call each, and then the `end`.
   - `refused` (an error): skip that call and go on with the next. If the offer itself is refused, there is no tour.
   - `declined`, `expired`, `busy` or `stopped`: stop there, and don't offer it again unless the user asks. `busy` means another walkthrough is on the Mac.
3. If the user leaves it, stop: after 10 minutes of `waiting` answers with no `next`, send the `end`.
4. Say nothing in the chat while it runs: the card speaks each step.

## Example of the right level

> **4. Approvals (Task C)**
> You can mark tools as "ask first". When the model calls one, the run pauses and shows a card where you Approve or Deny. Experiments never approve on their own; they deny unless the experiment file lists the tools to approve.

Not:

> **Approvals:** added `ApprovalRequested`/`ApprovalDecided` events, a `POST /api/runs/{id}/approvals/{op}` endpoint, 268 tests passing, and a fix for a focus regression found in review round 2.
