# skill-evidence changelog

## 1.3.1 (2026-11-30)

- A post the watch script names with a date it can't read (undated, or an update date it can't read) is dated from its own page, and one that can't be dated that way keeps the files' new-work dates where they were, as a post that couldn't be screened does (the open follow-up from 1.3.0's review: an older post with an unreadable update date could let `Last checked:` move past an unresolved revision).

## 1.3.0 (2026-11-29)

- **More watched publishers, and arXiv by a saved search** (owner, 2026-11-29: Artificial Analysis's index is used in the review gate's evidence when choosing reviewers, yet nothing watched it, and arXiv holds 21 of the papers the evidence files cite, and 20 more they left out, while no watched source covered it). `references/watch.md` adds Artificial Analysis's articles, Vals AI's blog and Scale AI's papers and blog (evaluation organizations), Google Research's blog (a lab's research arm, apart from DeepMind's), Qodo's blog (a code-review vendor whose comparison the review gate's evidence cites, added on the owner's word), and one arXiv API search for abstracts on coding agents, code review with language models, and agents' context files. On 2026-11-29 that search returned 15 of the 21 cited arXiv papers and 17 of the 20 left out; the cited ones it missed are about agents in general, left to the rule-by-rule search. It lists about 80 papers a week. A publisher now also qualifies when it is an evaluation organization that measures models or agents, the research blog of a lab whose models a skill uses or chooses between, or the owner asks for it. Each new row was read by `scripts/watch` before it was added; the script itself is unchanged.
- From this release's review: arXiv dates a paper by its submission, one to three working days before it is announced, so each run screens arXiv from a week before its date in a second `scripts/watch` call on the arXiv row alone. An arXiv title that could bear on a rule is checked on its abstract page against the bar before it is read in full. The arXiv row's index is the same query, which a run reads by hand with a submission-date range and paging when the script names it. A new version of an older paper isn't listed (section 4's recheck covers cited ones). A run never edits `references/watch.md`: a publisher that qualifies, or papers the search misses, become a skill-evolution proposal. SKILL.md now points to `references/watch.md`'s notes before the script runs. The arXiv abstract page is screened only on what it shows (a single author on a preprint, a workshop named in its comments; affiliations are checked in the paper), and a paper dropped there that bears on a rule goes under "Left out"; the arXiv pass weighs changed and not-yet-read papers again as section 3 says; the hand-read search starts a week back too, reads oldest first, waits 3 seconds between calls, pages up to `opensearch:totalResults` and retries a page that comes back short of 500, or of what is left on the last; a publisher whose posts since the date, or older posts it marks as revised, can't all be screened either way leaves the files' new-work dates where they were, so the next run screens that window again, and a run that then changed no file commits nothing and removes the branch it made; a publisher or a missed kind of paper goes to `skill-evolution` through `lessons`; and scratch table copies go in a temporary folder outside the repository.

## 1.2.0 (2026-11-29)

- **Every run reads the watched publishers' feeds and screens every post since the file's date** (owner, 2026-11-29: METR's report of 20 November 2026, METR's next measurement of the time horizons whose Time Horizon 1.1 work the orchestrator's evidence cites, was neither cited nor left out by the run of 27 November; its title names none of the orchestrator's rules, so the rule-by-rule search missed it, while METR's own feed listed it with its date). The new `scripts/watch <date>` lists each post since that date, with its date and link, from the publishers in `references/watch.md`: METR, Epoch AI, OpenAI, Google DeepMind and GitHub's AI blog by their feeds, and Anthropic's research and engineering posts, the Claude developer blog, Cognition and Cursor by their sitemaps, whose change dates are only leads. It also lists an older post a feed marks as updated since the date, as revised, since the skill weighs substantial revisions too. It names a publisher it couldn't read, that took over 90 seconds (headers included) or 20 MB, or whose download stopped short of its declared length, a feed that isn't well-formed XML (read item by item, so a post may be missing), a feed whose oldest post is on or after the date (older ones, or others from that day, may have fallen off it), a feed whose newest post or real update is over 90 days old (it may have stopped or moved; an update a rebuild stamped on most posts doesn't count), a feed that keeps only one post from before the date (a pinned post, with the window's posts maybe fallen off), undated posts and update dates it can't read (each listed), sitemap entries without an address, and a feed or sitemap rebuilt in a day (most of its dates on one day), each with the index page to read by hand, and exits 2 so none goes unnoticed. It lists posts from a day before the date asked for, so a publisher's time zone can't push one out, keeps titles as written and links' query strings intact, and reads a broken feed's dates and links field by field (from this release's review). The search forward from a cited source now covers the publishing organization's newer reports on the same measure, and the report says how many posts of each publisher were screened. `tests/evidence-watch-test` checks the script on made-up feeds and sitemaps.

## 1.1.1 (2026-11-21)

- No longer says `skill-evolution` records at most three proposals at once: from `skill-evolution` 1.3.0 it proposes every change worth making, and how many it shows is its own rule.

## 1.1.0 (2026-11-20)

- **Every candidate is read in full, and one that can't be is carried to the next run** (the 2026-11-20 run: one paper was weighed only from its abstract and another never opened, and neither was recorded, so the next run had no way to know of them). Papers are read from arXiv's HTML or PDF; a candidate not read in full goes under "Left out" marked "(not yet read: <why>)", and the next run weighs it first, whatever its date, keeping the mark if it still can't be read. A cited source whose claims couldn't be confirmed from what could be read is marked "(not rechecked <date>: <why>)", and every run that checks its file rechecks it whatever the sources date, until the mark comes off (from this release's review).
- **A page that refuses automated reading is read from its archived copy** (same run: two OpenAI pages answered 403, and one entry rested on search excerpts, while the Wayback Machine held the whole article). The latest snapshot is found with the archive's availability API and fetched as archived (`id_`, `--compressed`); the entry names the snapshot. Search excerpts or coverage only when there is no snapshot, or it doesn't replay, or is older than the page's last update.
- **An index without dates is dated from its feed or sitemap** (same run: OpenAI's blog index shows no dates; its news feed dates every post). A sitemap's `lastmod` is only a lead, checked against the post's own date; a candidate with no date found is carried as not yet read. A file holding either mark is due on a scheduled run whatever its dates, the mark overrides the "Left out" section's opening line, the review brief accepts an archived copy's words with its snapshot named, the archive lookup encodes the URL, the sources date moves only when every source was rechecked, and a not-yet-read line's brief gives what could be confirmed of it (from this release's review). The how-to is in the new `references/reading.md`.

## 1.0.0 (2026-10-31)

- First version (owner, 2026-10-31): keeps each skill's `evidence.md` current. It searches for new
  work since a file was last checked, by the rules the file supports, and rechecks the cited sources
  every two months or so: revised, published, withdrawn, superseded, dated or gone. A source must be
  top tier (first-party lab and tool-maker reports, peer-reviewed main-track papers, evaluation
  organizations, preprints from established groups), from the last 24 months, and tie to a named
  rule; what it weighs and rejects goes under each file's "Left out". The edits go on one branch,
  `evidence/<date>`, checked by the review gate at Light and never pushed or merged; a finding that
  undercuts a rule becomes a skill-evolution proposal. A T3 scheduled task runs it every Friday,
  and it skips files checked under 10 days ago.
- **Review (standard), round 1:** Codex GPT-6.1 Terra found 5 must-fixes, all fixed:
  - a merged evidence worktree is removed only when it holds no ignored files, since
    `git worktree remove` deletes them without `--force` (checked);
  - a pending worktree with uncommitted changes is left alone and the run stops;
  - a pending branch that won't rebase is left as it is and its changes carried to a new branch, so
    the owner's merge stays a fast-forward;
  - the report says how to merge after `main` moved, and quotes what `lessons` printed as dropped,
    moved or not pushed;
  - the no-push rule names the skills repository, since the lessons script's pushes to the private
    state are how proposals reach the owner.

  Claude Haiku 5.5 (trial) found 3 more must-fixes, all fixed:
  - reviewers may have no web access, so the Light review's brief quotes each figure's supporting
    passage from its source;
  - an owner's reason for dropping an item goes into the public file only in public terms;
  - skill-evolution judges outside evidence by whether the changed rule would stand on better
    evidence, since it costs nothing yet.

  Haiku's nits, all fixed:
  - the due check comes before any branch or worktree is touched, so a quiet run leaves nothing
    behind;
  - "Left out" takes only candidates that came close;
  - attention is called for new or changed entries and proposals, never for dates alone;
  - the "never cite unopened" rule names the exception for pages that refuse reading;
  - `lessons note` takes the evidence line without its date;
  - the new `tests/evidence-test` checks every evidence file's "Last checked" line and "Left out"
    section.
- **Round 2** (Terra, the fixes only, 2 must-fix, fewer than round 1):
  - a branch carried over by hand lists what it didn't carry, so the owner never deletes an old
    branch that still held undecided work;
  - the Light review's brief quotes coverage, named as such, for a source read through coverage, and
    the record says whether the reviewer opened the sources or checked against the quoted passages.

  Its pre-existing finding is fixed too: a pending worktree holding ignored files isn't rebased, which
  could overwrite them; its changes are carried to a new branch instead.
- **Round 3** (Terra, 1 must-fix, fewer again): the Light review's brief also gives each entry's link
  with the title, authors and date as the source shows them, so a reviewer without web access can
  check dates and titles, not only figures.
- **Round 4** (Terra, 1 must-fix, no fewer than round 3, so the review stopped there, as the gate
  says): a reviewer without web access still can't check a link or a date against its source,
  whatever the brief quotes. That is a limit of offline review, not a fault of the steps. The skill now
  says so: such a review checks only against the quotes, and the record and the report say the
  sources weren't checked independently, so the owner knows before merging (a wording fix,
  unreviewed).
