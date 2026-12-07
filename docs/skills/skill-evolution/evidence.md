# Why skill-evolution works this way

The skill states its rules without their reasons, to keep the model's context for the work. The reasons and aggregate evidence are here.

Last checked: new work 2026-12-07; sources 2026-11-14.

## Our own runs

- **From ad-hoc noticing to end-of-run incident collection (2026-10-31):** prior to systematic end-of-run checks, operational overhead accumulated silently in run artifacts (for example, run directories growing to 14.6 GB over three weeks while the evidence sat in run notes). Running `skill-evolution` at every finish surfaces concrete incidents while the ledger and handoffs are fresh, while requiring explicit per-proposal owner approval prevents a single anomalous run from drifting a skill.
- **Aggregate-only prose checks missed single-task outliers and rework loops (2026-12-05 to 2026-12-06):** in a 9-task passing run, reviews took ~40% of total cost, review+fix took ~2× longer than implementation, two-thirds of tasks ran 1–4 zero-blocker follow-up rounds, and all 9 tasks defaulted to `Deep`, yet a failure-only audit returned zero proposals. In a later passing multi-task run, a single outlier task took over 70% of run wall clock across six review looks on one component, bundled a risky `Deep` change with routine fixes, and spent roughly an hour rerunning a passing-but-slow monolithic test suite, slipping past aggregate-only thresholds.
- **Prose-only efficiency checklists still missed concrete disk metrics (`L-X8BV`, 2026-12-07):** even after Section 2 listed specific efficiency checks in prose, post-run self-audits repeatedly missed measurable anomalies already recorded in `review.json`, `costs.json`, `facts.json`, `summary.txt`, and `times.log`:
  - optional 4th-slot free reviewers or fallback chains stretching a `>= 3`-paid Deep round by 10+ minutes while contributing `0` unique blockers;
  - stopped or `>= 3`-round gates where inspecting only round counts hid rule-induced blocker loops visible immediately in the actual blocker titles;
  - orchestrator finish-phase verification tails lasting 8+ minutes between the last task's end and run end;
  - report sanity errors such as `longest wait` exceeding any single round's span because it counted an inter-round pause.
  → *mechanical read-only `scripts/audit-run` run before judgment, with explicit accounting for every flagged anomaly.*
- **Budgeting `SKILL.md` size (`L-ZXPE`, 2026-12-05):** incremental rule additions grew long-lived skills past 20 KB and 3,000 words without a visible signal, adding context overhead on every invocation. Replacing prose checklists with mechanical scripts and tightening existing sections keeps `SKILL.md` lean.
- **Self-grading bias and multi-round signal dilution in post-run audits (`L-NQ6U`, 2026-12-07):** even with deterministic `audit-run` anomalies on disk, an orchestrator auditing its own run inline still rationalized away a recurred `applied` lesson and missed its own ad-hoc workaround outside the skills' rules, returning zero proposals until asked; meanwhile, multi-round runs drowned current-round regressions in historical anomalies, digit-suffixed rework folders (`review-fixup1`, `review-fixup2`) escaped rework detection, and same-finding blocker mutation spirals across 3+ consecutive rounds blended into flat round lists. → *triggered bounded cross-family fresh-eye audit pass only on anomalous runs (`$0` on clean runs), `--round` scoping and Latest-vs-Earlier multi-round grouping in `scripts/audit-run`, and explicit `>= 3`-round same-finding blocker recurrence highlights.*

## Outside sources

- **Thariq Shihipar, [The New Rules of Context Engineering for Claude 5-Generation Models](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/) (July 2026) (not rechecked 2026-12-07: carried from docs/skills/skill-evolution/README.md):** Anthropic removed over 80% of Claude Code's system prompt for newer models with no measurable loss on coding evaluations. → *newer-model generation audit to soften or remove rules that only patched older models' weaknesses.*
- **Lance Martin, [Reducing Cost and Improving Performance with the Claude Platform](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform) (September 2026) (not rechecked 2026-12-07: carried from docs/skills/skill-evolution/README.md):** in a migration test across six prompts planted with patterns that hobble frontier Claude models, removing them reduced cost by a further 9% on average. → *periodic pruning and lean edits.*

## Left out

- Automatic skill self-modification without owner approval: rejected because single-run overfitting and silent rule drift are costlier than waiting for explicit per-proposal owner sign-off.
- Heuristic LLM-based anomaly detection without deterministic extraction: left out as the primary detector because prose-only self-audits repeatedly skipped or glossed over concrete numbers already present in structured run artifacts; deterministic extraction in `scripts/audit-run` runs first and feeds human/agent judgment.
