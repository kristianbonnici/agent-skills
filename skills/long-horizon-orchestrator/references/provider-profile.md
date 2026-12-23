# The owner's provider profile

Personal facts live outside the skill, at:

```
${XDG_STATE_HOME:-$HOME/.local/state}/agent-skills/long-horizon-orchestrator/providers.md
```

- **At the start:** read it if it exists. If it doesn't, create it from what `provider-usage` detects.
- **After the warm-up:** update this computer's "Machine" section with what was granted.
- **At the finish:** update its calibration.

**It may live in the owner's private repository.** `scripts/bootstrap` links the file into a private git repository of the owner's state, so it follows them between computers. When it is a link:
- **Edit the file it points to** (`realpath` of the path above), never the link. Some editing tools write a new file and rename it over the old one, which would replace the link with a local copy.
- **At the start,** bring it up to date before reading it: `git -C <its repository> pull --ff-only`.
- **At the finish,** after the last update, commit only this file and push it: `git -C <its repository> commit -m "<run>: provider profile" -- <file>`, then `git -C <its repository> push`. If the push is rejected because another computer pushed first, pull with `--rebase` and push again. In a run whose run branch in that repository holds commits its `main` on the remote lacks, commit it in a throwaway clone of the run branch and push it there instead, never to `main` ([computers.md](computers.md#6-commits-travel-through-the-remote), step 5).
- **Never force-push, and never commit anything else** in that repository, apart from a run's briefs branch when tasks run on another computer ([computers.md](computers.md#5-briefs-and-rules-reach-it-through-git)). If the pull or push fails (no network, a conflict), go on with the local file and say so in the report.

**Several computers share it.** Plans, preferences and calibration hold for every computer, because they share the subscriptions. Each computer has its own section, `## Machine: <computer>`, named by `scutil --get LocalHostName` on macOS (`hostname -s` elsewhere). Read and update only your own computer's section, and add it if it is missing. Routing reads every computer's section when a task may run on another one ([computers.md](computers.md#1-when-a-task-goes-elsewhere)): its role, what is installed and signed in there, and what can't run there, so a preference that names a tool applies only where the tool exists. Its `SSH:` line, which only the owner writes, says how the orchestrator reaches it for the run's shell chores ([computers.md](computers.md#10-reaching-it-ssh-first-one-machine-thread-second)).

The owner may edit it at any time, and their statements win over this reference. Keep it short:

```markdown
# Providers

## Plans
- Claude: <plan, e.g. Max 20x — primary, the only one> (detected <date>); Fable <included, up to <n>% of the week, in its own week `weekly_fable` | not included: usage credits only> (Anthropic's help pages, <date>)
- Antigravity: <plan, e.g. Google AI Pro ($20) — non-primary> (owner, <date>); usage read live by `agy -p /usage`, with `gemini_models` (`five_hour` + `weekly`: <the models the group's note lists>) and `claude_and_gpt_models` (`five_hour` + `weekly`: Opus 5.5 / Sonnet 5.5 up to `high`, never `xhigh`; never `GPT-OSS 120B`)
- Codex: <plan, e.g. ChatGPT Plus — non-primary> (detected <date>)
- OpenCode: free models (owner, <date>), rate-limited model by model; OpenCode Go <plan and price — non-primary>, Extra Usage off, as their backup (owner, <date>); the free tier's usage not readable
- Copilot: <plan, e.g. student (free_educational_quota) — non-primary>, Auto routing only (<model it routes to>), <n> units a month (detected <date>); usage read by `gh api /copilot_internal/user`

## Preferences
- Primary subscription: Claude Max 20x runs all primary task agents (`claude-opus-5-6` by default, `claude-sonnet-5-6` for bounded tasks, `claude-fable-5-2` sparingly); Antigravity Pro ($20), ChatGPT Plus, OpenCode Go and Copilot are non-primary and give reviewers, bounded helpers and strength fallbacks only (owner, <date>)
- Computer use: <e.g. Cua Driver from the task's own harness (Claude); Codex on GPT-6.1 Terra only as a fallback for a step that failed, while it has room> (owner, <date>)
- Fast helpers inside tasks, for research, retrieval and simple steps: Antigravity's Gemini Helium at `high` first while both `gemini_models_five_hour` (under ~85%) and the Gemini weekly budget have spare room beyond expected reviews, then OpenCode's <models good enough> at `high` (free tier then Go), then Copilot, never task agents unless the user asks (owner, <date>)
- Advanced helpers inside tasks, for bounded harder sub-tasks: plain Gemini 4 Neon at `high`, by counted calls, only while both `gemini_models_five_hour` (under ~85%) and the run's `gemini_models_weekly` budget have spare room beyond outstanding expected reviews (owner, <date>)
- Antigravity `claude_and_gpt_models` bucket: use for Claude code reviews (`review-gate` while under ~80%, sparing Claude Max, especially for Gemini-authored changes or when Claude Max's week is tight; `high`, never `xhigh`), never for tasks; never `GPT-OSS 120B` (owner, <date>)
- Quotas: short 5-hour resets pause and resume on the same thread; once Claude's week or the run's Claude budget is spent far from its reset, remaining tasks are parked, or go to the Claude API credits where the contract allows (small plans never absorb primary tasks; the orchestrator never switches its own thread) (owner, <date>)
- Follow-ups a run finds: <the run may add relevant ones itself, with a brief, checks and the review gate | only listed in the report> (owner, <date>)
- On Claude, Opus 5.6 handles complex tasks too; Fable 5.2 only where Opus would probably fall short, never the default, never for helpers or reviewers, and stays the sole orchestrator second-opinion model (owner, <date>)

## Machine: <computer>
- Role: <daily | always-on>; <chip, e.g. Apple silicon | Intel>, <memory>; T3 environment label "<label>" (owner, <date>)
- Installed and signed in: <harnesses and helpers, e.g. Claude Code, Codex, Antigravity, OpenCode> (detected <date>)
- Can't run here: <e.g. Codex desktop computer use; package installs compile from source> (owner, <date>)
- SSH: <alias in ~/.ssh/config that the owner's other computers reach this one by, e.g. den-mac> (SSH over Tailscale, set up by the owner, <date>)
- Automatic screen lock: <off/on> (owner, <date>); Stage Manager off for computer-use runs (owner, <date>)
- Granted (warm-up, <date>): <harness app>: Accessibility, Screen Recording, Developer Tools, Automation of <apps>; Developer mode on; <toolchain license accepted>
- Asks for a password, so never in a run: <commands found to prompt on this computer>

## Calibration (newest first)
- codex/<plan> five_hour: ~<n>% per task-hour, <kind of task> (run <ledger name>)
- claude/<plan> five_hour: ~<n>% per task-hour (run <ledger name>)
- claude/<plan> weekly: ~<n> points per Opus task-hour with its reviews, <m> tasks at once (run <ledger name>)
- claude/<plan> weekly_fable: ~<n> points per Fable task-hour at <effort>, and ~<m> points of the all-models week (run <ledger name>)
- antigravity/gemini_models_weekly: ~<n> points per Helium `xhigh` review round; ~<m> points per plain Neon `xhigh` review round (on <plan>: a figure from Ultra $200 doesn't hold on Pro $20; run <ledger name>)
- antigravity/gemini_models: <n> Helium hand-offs took the 5-hour window from <a>% to <b>%; <k> Neon advanced helper hand-offs took the week from <c>% to <d>% (run <ledger name>)
- antigravity/claude_and_gpt_models: ~<n> pt weekly (~<m> pt 5h) per Sonnet 5.5 `high` review round; ~<p> pt weekly (~<q> pt 5h) per Opus 5.5 `high` review round (on <plan>, as above; run <ledger name>)
- copilot/<plan> monthly: <n> hand-offs of <kind>, <tokens> input tokens, took <a> units (run <ledger name>)
- opencode/<model>: rate-limited after <n> requests in <m> minutes; switched to <model or provider> (run <ledger name>)
- medium trial <n> of 5: <common feature | known-cause bug>, <Light | Standard | Deep>, <r> gate rounds, <settled | stopped>, <f> fix-ups, <cost with reviews>; the same kind at high: <rounds, settled or stopped, cost> (run <ledger name>)
- review-gate round time: Light ~<m>m, Standard ~<m>m, Deep ~<m>m per round (defaults when uncalibrated: Light ~10–15m, Standard ~20–30m, Deep ~30–60m; run <ledger name>)
```

At the start of a run, read the "Granted" line in this computer's "Machine" section, so the contract asks only for what's new. Update it after the warm-up.

