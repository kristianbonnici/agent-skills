# skill-evolution

Skills evolve from what actually happened to them, never on their own. This skill turns incidents (what cost the owner
time, work or an interruption because a skill's rules caused it or didn't prevent it) into proposed
changes, ranked by the cost they prevent, each with its evidence and version bump. The owner decides; nothing changes
until they name a proposal. The long-horizon orchestrator runs it at every finish, from the run's ledger, handoffs and finished metrics; anyone can also ask for it after a skill misbehaved.

Version and history: [CHANGELOG.md](CHANGELOG.md).

## The flow

```mermaid
flowchart TD
  src(["Incidents: a run's ledger, handoffs and metrics,<br/>what the user just saw, or a newer model"]) --> rule["Find the rule in the skill's<br/>current text"]
  rule --> help{Would a change<br/>have prevented it?}
  help -->|no| seen["Record as seen<br/>(a repeat later is evidence)"]
  help -->|yes| past{Already in the lessons?}
  past -->|"declined, nothing new"| seen
  past -->|"new, a repeat, or an applied<br/>change that recurred"| gate{"3-question kill gate<br/>(real cost, cross-project,<br/>complexity pays rent)?"}
  gate -->|no| seen
  gate -->|yes| prop["Pick mechanism first (script, delete<br/>prose, prose last); write it small"]
  prop --> top["Keep at most 3 new proposed per run<br/>(lessons add enforces cap; rest seen);<br/>show top 3 in full, rest one line each"]
  top --> owner{The owner}
  owner -->|"apply L-K7QM"| apply["Change, version, changelog,<br/>checks, review gate, tag;<br/>no push"]
  owner -->|"skip L-M3DX"| declined["Recorded as declined"]
  owner -->|no answer| wait["Stays proposed"]
```

## Where things live

- **The lessons** are private: one file per entry in the owner's state repository
  (`skill-evolution/lessons/<ID>.md`), so run names and project details stay out of this public
  repository. `skills/skill-evolution/scripts/lessons` is the only writer: each entry's own file
  and a random ID that never changes mean two computers never edit the same text, nothing is
  renumbered, and an ID shown to the owner holds for good.
- **The post-run audit script** (`skills/skill-evolution/scripts/audit-run`) is strictly read-only:
  it inspects a finished run directory's structured artifacts (`facts.json`, `watch.json`,
  `report/costs.json`, `report/summary.txt`, `times.log`, `usage/providers.jsonl`, gate-artifact
  `review*/` folders locally and under `computers/`, and merged tasks' leftover `scratch/` folders),
  reuses `review-gate`'s `review-records` for version-aware non-blocker cap diagnostics, and flags
  merged tasks missing a `merged` line in `times.log` (or the one `watch.json` setting behind all of
  them) and merged tasks with no review record (crediting a fix-up task's gate saved under the
  replaced task it continues), before human or agent judgment so concrete
  efficiency and report-sanity regressions never go unnoticed.
- **An applied change** lands here like any other: the skill's version raised, its changelog entry
  with the evidence in aggregate, and longer evidence in `docs/skills/<skill>/evidence.md`.

## Why

Until 2026-10-31 every improvement to the skills came from the owner noticing a problem and asking:
for example, run folders grew to 14.6 GB over three weeks while the incident that showed it sat in
a run's notes. Asking for proposals at every finish catches these while the evidence is fresh, and
the owner's yes per proposal keeps one odd night from drifting a skill.

A rule that is no longer needed never causes an incident, so the newer-model check looks for those
directly. Rules written to patch an older model's weaknesses go stale as models improve: Anthropic
removed over 80% of Claude Code's system prompt for newer models with no measurable loss on its
coding evaluations ([Thariq Shihipar, July 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)),
and in one migration test, six prompts each planted with one of the patterns that "hobble frontier Claude models",
removing them cut cost by a further 9% on average
([Lance Martin, September 2026](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)).
Later unhobbling and prompt-audit guidance ([Lance Martin, December 2026](https://claude.dev/blog/unhobbling-agent-harnesses/),
and linked prompting docs; details in [evidence.md](evidence.md)) sharpened this further: judge rules by
provenance (`git blame`) rather than length alone, flag caution pile-up and visible reasoning-extraction
prompts, and keep frontmatter trigger urgency, domain context, and fragile exact commands.
