---
name: skill-evolution
description: Evolve agent skills from what runs teach them, with the owner deciding every change. Turn what went wrong with a skill into proposed changes the owner accepts or declines. Collect incidents (from a long-horizon-orchestrator run's ledger and finished metrics, what the user or you just saw, or outside evidence skill-evidence found), check each against the skill's current text and the record of earlier proposals, and propose every concrete rule change worth making, ranked by the cost it prevents, with its evidence and version bump. Never changes a skill without the owner's yes; an accepted proposal is applied with a version bump and the review gate. Use at the finish of an orchestrator run, whenever the user says a skill misbehaved or to "note this for the skill", when the owner moves to a newer model generation or asks whether the skills still fit one, and when they ask to see, apply or decline proposed skill changes.
metadata:
  version: 1.12.1
---

# Skill Evolution

Skills evolve from what actually happened to them, never on their own. You collect incidents, judge whether a change to a skill would have prevented them, and propose the few changes worth making. The owner decides. You never edit a skill on your own, not even a typo: one odd night must not drift a skill.

## 1. Find the files

- **The skills repository:** where the skill you are judging comes from. Installed skills are links: `git -C "$(realpath <skill folder>)" rev-parse --show-toplevel`. It holds `docs/VERSIONING.md` and `docs/skills/<skill>/`. A skill that isn't from a repository with those can still get proposals; say where it lives.
- **The lessons:** every incident and proposal is an entry of its own in the owner's private state repository, kept by this skill's `scripts/lessons`: run the installed copy (the skill folder you read this from), not one in a worktree of the skills repository. `lessons show` lists one line per entry (ID, status, title); `lessons show <ID>...` prints those in full. Write only through `lessons add`, `set` and `note` (section 4), never by editing or committing the files yourself: the script pulls, commits only its own files and pushes. Each entry gets an ID like `L-K7QM` that never changes. What it prints:
  - `not pushed` (exit 3): saved here; say so, the next `lessons` command sends it. When the reason is the owner's own unpushed commits or uncommitted changes in the state repository, say that it waits for them: never push, commit or stash their work.
  - `dropped: ... L-K7QM ...: <lines>`: another computer changed that entry first, and this computer's unsent change, the lines shown, was dropped; record it again if it still holds.
  - `moved: ... L-K7QM is now L-P2WD`: two computers picked one ID; use the new one, and tell the owner if they saw the old.
  - `no private state repository` on its error output: it is using this computer's files only; say so.
  - Exit 64 with lines naming entry files: `add` refused a malformed entry (a field without its `- ` bullet, a field twice, or a status other than `proposed` or `seen`) and wrote none of them; fix each line it names and add them all again.
  - Exit 4 (the state repository is mid-rebase or mid-merge), 75 (another run holds the lock for over a minute) or 64 (a mistake): nothing was written. Try once more; if it still fails, say what it printed and give your proposals without IDs. Never work around it with git. What an entry holds: [references/entries.md](references/entries.md).

## 2. Collect incidents

An incident is something a skill's rules caused, or didn't prevent, that cost the owner:

- time: an hour or more of waiting, or work redone;
- work lost, or files the owner had to clean up;
- an interruption: a prompt, a question, a dialog the owner had to answer;
- a workaround outside the skill's rules, or a rule followed exactly that gave a wrong result;
- a correction from the owner ("don't do that", "why didn't you…");
- systematic overhead on a passing run: any role or phase (reviews, fix-ups, checks, helpers, rebases, waits, or orchestrator wakes) whose cost or time is out of proportion to what it produced or caught.

Sources: the run's ledger ("Incidents", "Decisions log", "Side effects", nudges, relaunches, reviews that didn't converge) and the tasks' handoffs ("Couldn't check", reviews); or, outside a run, what the user just told you and what you saw. Outside evidence counts too: a source the `skill-evidence` skill verified that contradicts a rule or shows a better one, its incident line `<date> evidence: <source>: <what it found>`; judge it as the others, asking whether the changed rule would stand on better evidence. A newer model generation is a source too: when the owner moves to one, or asks whether the skills still fit it, read each skill for rules that patch an older model's weakness, such as a procedure spelled out for what models now do unprompted, a check repeated for reassurance, emphasis in capitals, or examples tuned to old mistakes. Each is an incident `<date> model: <model>: <the rule>`, its change removing or softening the rule. Rules that hold the owner's decisions, permissions, safety (guards against destructive or irreversible actions among them), or facts the model can't know don't age with the model: leave them. Record only the rules you would propose changing, not every rule you read. A task's own bug, a provider outage seen once, or a check that was flaky once is not an incident of a skill, unless the lessons show it before.

**Post-run efficiency audit (orchestrator runs):** passing-but-bloated runs still hold incidents. On every completed orchestrator run, run `<installed skill folder>/scripts/audit-run <run directory>` (passing `--round <current>` on multi-round runs) first (strictly read-only; inspects `facts.json`, `watch.json`, `report/costs.json` — treating `included` subagent threads as complete, scoping to matching round totals, and noting minor skipped malformed records instead of skipping review shares — `report/summary.txt`, `times.log`, `usage/providers.jsonl`, and gate-artifact `review*/` folders locally and under `computers/`). Account explicitly for **every** anomaly it flags in your audit summary — each marked `proposal`, `seen`, or `not an issue: <one-line reason>` — alongside failures, non-convergence, and handoff check sections:

- **Reviewer tail latency and yield:** check every flagged `reviewer-tail` and `zero-yield-slot` (a reviewer stretching a round — an optional or free one, or one paid reviewer ≥3× and >5m slower than the round's next paid one — or minutes spent in `skipped`, against its unique blockers).
- **Gate churn and rule-fit:** for every stopped or ≥3-round gate, read the inline round-by-round blocker titles (and any `R1 follow-ups fixed: N`) against the governing rule before dismissing a loop, plus any non-blocker cap breaches (`review-records` `cap_diagnostics`, including extra zero-blocker rounds, out-of-place follow-ups, and `8.23.0+` `> 3` round-1 follow-ups) or post-gate `review-fixup*` / `review-split*` rework.
- **Cost, time outliers, and finish overhead:** review flagged `cost-or-task-outlier` (≥35% complete review cost share, review > task cost on multiple tasks, >40% single-task cost or wall-clock outliers), `finish-phase-tail` (>5m verification overhead after the last task), and `report-sanity` (suspect `longest wait`, late/missing usage sampling or stray root usage files, leftover >100 MB `scratch/` on merged tasks without `KEEP`, merged tasks missing a `merged` line in `times.log` or, once for all of them, a `watch.json` without `integration_branch`, and missing/malformed `review.json` or `costs.json` coverage gaps — falling back to compact remote summaries or handoff Review sections only with a coverage-gap note).
- **Judgment checks the script can't read:** check review-level inflation (bounded or polish tasks defaulting to `Deep`), risky `Deep` changes bundled with routine work or stalling dependents, review+fix time dwarfing building, and repeated flaky or slow deterministic check reruns (route project-side flakes or slow test infrastructure to "What needs you" in the final report; propose a skill change only for skill-side over-checking).
- **Fresh-eye pass on anomalous runs:** when `audit-run` reports **0 current-round anomalies** (ignoring run-wide-only notices already explained by earlier rounds) and the latest round's ledger had no splits, parked tasks, or ad-hoc workarounds/overrides outside the skills' rules, complete the audit inline (`$0` extra cost). Whenever `audit-run` flags **≥ 1 current-round anomaly**, or the latest round had a split/parked task or an ad-hoc workaround/override outside the skills' rules, delegate one bounded (~2–5 min, strictly read-only) cross-family audit pass to a top-tier model of another family than the orchestrator — for a Gemini or Codex orchestrator `Claude Opus 5.5` (`high`; `claudeAgent`, or Antigravity `claude_and_gpt_models` while under 80% and within budget), `Claude Sonnet 5.5` (`high`) only when Opus is unavailable or short; for a Claude orchestrator `Gemini 4 Neon` (`high`) or `GPT-6.2 Sol` (`medium`/`high`), never another Claude — given `audit-run`'s output, the latest round's ledger entries, `lessons show`, and the governing skill sections, explicitly checking section 3 (steps 1–3) for recurred `applied` lessons, stop rules that missed a loop, ad-hoc workarounds outside the rules, or misbehaving skill scripts; if no other-family subscription has room or the delegate fails or overruns, complete that checklist inline and note why. A run contract may ask for this pass unconditionally at finish, even with 0 anomalies; then run it. The orchestrator still decides what to record in `lessons` and propose to the owner, never dismissing a fresh-eye finding without a verified reason.

## 3. Judge each one

For each incident:

1. **Find the rule.** The skill, file and section that govern what happened. Read the current text, not your memory of it: the skill may have changed since.
2. **Would a change have prevented it?** For outside evidence, which costs nothing yet: would the changed rule stand on better evidence than the current one? For a rule written for an older model: would the skill do as well without it on the new one, and on every other model that still runs it (skills are shared across hosts)? Say what the rule guarded against and which models you couldn't judge, and when unsure, soften it rather than remove it. If the text already covers it and was ignored, propose only a change that makes it hard to ignore: a script check instead of prose, the rule moved to where the agent reads it at that moment, a shorter rule. If nothing in a skill would have helped, record it as `seen` and stop.
3. **Check the lessons** (`lessons show`). A proposal already `declined` comes back only with new evidence (a new incident of the same kind), and says it was declined before and why. One already `applied` that recurred is a lesson about that change: propose a fix to it. A `seen` entry of the same kind makes this a repeat: count it as evidence.
4. **Choose the mechanism first, then write the change small.** Pick every proposal's mechanism in strict priority order: (1) a mechanical script check or guard, (2) deleting or shrinking superseded prose once a script enforces it, (3) prose only when no mechanical check fits (preferring tightening/replacing existing rules or moving rare fallbacks to `references/` over adding lines). Write the rule in one or two sentences and say where it goes. If proposing prose for a skill already at or over its `SKILL.md` size budget (`20 KB` / `3,000 words`, enforced by `tests/skill-versions-test`'s strict baseline ratchet — grandfathered skills cannot grow, and shrinking one requires lowering or removing its row in `tests/skill-size-baselines.tsv` in the same commit), state explicitly why no mechanical check fits and either pair with an equal-or-larger deletion or move to `references/` or justify the budget exception. Every line added to a skill costs every future run some context.

## 4. Record and propose

- **Record every incident:** write each new entry to a file of its own in a temporary folder outside any repository (`mktemp -d`; private details must never land in the skills repository), in the form in [references/entries.md](references/entries.md), its heading `## L?. <skill>: <title>`), a proposal as `proposed`, the rest as `seen` (so a repeat later becomes evidence), and pass them all to one `lessons add <files>`; it prints each one's ID. A repeat of an existing entry is `lessons note <ID> "<run or session>: <what happened>"` instead. The lessons are private: run names, projects and details are fine there. Show the owner only IDs `add` printed.
- **Propose every change worth making,** ranked by the cost it prevents, from this time's and the earlier ones still `proposed` in the file (check each earlier one against the skill's current text first: one the skill now covers becomes `seen`, with why). The top three in full, in this form:

  ```text
  **<ID>. <skill>: <short title>.** <What happened, with when and what it cost, in one or two sentences.> <The change, as the rule would read.> (<file and section>; <major|minor|patch> by docs/VERSIONING.md.)
  **Recommended:** apply, because <one sentence>. <Or: "skip, because <…>".>
  ```

  The rest one line each, so the owner can apply any of them now: `**<ID>. <skill>: <short title>.** Recommended: apply|skip, because <one sentence>.` With nothing worth proposing, say so in one line, or, for an orchestrator's report, return nothing.

## 5. When the owner decides

Only the owner's explicit answer about a proposal counts ("apply L-K7QM", "skip L-M3DX"). A general "sounds good" to a report applies nothing. First read the entry (`lessons show <ID>`): if it is no longer `proposed` (applied or declined meanwhile, maybe on another computer), tell the owner and stop. Record each decision with `lessons set <ID> "<status>"`, so another computer sees it.

- **Declined:** `lessons set <ID> "declined <date>: <their reason, if they gave one>"`.
- **Accepted:** apply it in the skills repository, as a change of its own:
  1. Make the change. Raise the version and add the changelog entry as `docs/VERSIONING.md` says, in plain words, with the evidence in aggregate. The public repository never gets private details: no project names, people or paths from the owner's work. Longer evidence goes in `docs/skills/<skill>/evidence.md`.
  2. Run the repository's checks (its AGENTS.md lists them).
  3. Pass the `review-gate` skill at the level the diff calls for.
  4. Commit, and tag the version. Never push unless the owner asks.
  5. `lessons set <ID> "applied <skill> <version> <date>"`.

  In an orchestrator run, the orchestrator gives this to a small follow-up task in the skills repository instead of doing it itself.

## Never

- Change a skill without the owner's yes for that proposal.
- Show more than three proposals in full at once, or propose a declined change again without new evidence.
- Propose from something you didn't verify: read the ledger, the thread or the file.
- Put private details in the public skills repository, or push it unasked.
