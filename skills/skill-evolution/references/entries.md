# An entry

Each incident and proposal is one entry, in a file of its own that `scripts/lessons` keeps. The owner may edit an entry; their words win.

Write a new entry to a file of your own, in this form, and pass it to `lessons add`:

```markdown
## L?. <skill>: <short title>
- Status: proposed | seen
- Incidents: <date> <run or session>: <what happened and what it cost>
- Change: <the rule as it would read>; where: <file and section>
- Bump: <major|minor|patch>
- Recommended: <apply|skip>, because <one sentence>
```

- **The form is checked:** `add` refuses the whole batch, writing nothing, when an entry's heading isn't `## L?. <skill>: <title>`, a field lacks its `- ` bullet (`Status: seen`), a field appears twice, the status isn't `proposed` or `seen`, or it carries a `Recorded:` line.
- **Batch proposal cap:** `add` refuses a batch containing more than 3 `proposed` entries (exit 64, writing nothing; `seen` entries are unlimited). For single-run incident reports, rank candidates by real prevented cost, keep at most the top 3 as `proposed`, and downgrade the rest to `seen`. Pass `--allow-more` (before or after file paths; valid on `add` only) only outside single-run reports: deliberate sweeps across skills or sources (such as newer-model generation or `skill-evidence` sweeps), multi-run or council reviews, or owner-requested session reviews.
- **The ID:** `add` replaces `L?` with the entry's ID (`L-K7QM`) and adds a `Recorded:` date. The ID never changes, so the owner can answer "apply L-K7QM" days later, from any computer.
- **Outside evidence** is an incident line of its own: `<date> evidence: <title, linked, date>: <what it found>` (in `lessons note`, without the date, which the script adds).
- **A newer model** is an incident line of its own too: `<date> model: <model>: <the rule, and why it looks written for an older model>` (in `lessons note`, without the date).
- **A `seen` entry** needs only Status and Incidents. When another incident of the same kind comes, `lessons note <ID> "<run or session>: <what happened>"` adds it, and you judge the entry again.
- **The owner's decision** replaces the status, with `lessons set <ID> "<status>"`: `applied <skill> <version> <date>`, or `declined <date>: <reason>`. For automatic retirements (marking an earlier proposal `seen` once covered by the skill or by a new `proposed` family entry), use `lessons set --if-status proposed <ID> "<status>"`: it checks the entry's trimmed `- Status:` inside the lock after pulling and exits `2` (writing nothing) if the status no longer matches, so a decision already pushed from another computer is never overwritten (if pulling fails, it checks this computer's copy consistently with the rest of `lessons`, and rebase conflict resolution preserves any already-pushed remote decision).
- **Keep entries short:** a line per incident. The run's ledger and report hold the detail.
