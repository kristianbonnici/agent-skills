# The reviewer's brief

Send each reviewer this brief with the angle-bracketed parts filled in. Every reviewer of a round gets the same text except its focus (and, for visible UI changes, pictures sent only to reviewers able to open them). Keep it neutral: say what the change is meant to do, never what you suspect is wrong, and never mention the other reviewers.

```text
You are reviewing a code change before it merges. Review only: don't edit, create or delete files or folders, don't commit, and run only commands that read (git diff, git log, git show, reading files). Don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it. If you'd like a test run, name the test and what it should show in your report instead. Start nothing in the background to wait for: nothing resumes you once you stop, so a report you put off for a command still running is never written. Don't ask anyone anything; answer with your report.

The change: <the objective in two to four sentences: what it is meant to do, for whom, and what it must not change>.
Where: <worktree or checkout path>. The diff: git -C <path> diff <base>...<head>. Read the related code and tests as well, not only the diff.
The project's rules, as they are on the change's base commit (the same commit in every round): <each rules file the base commit has that covers the diff (AGENTS.md, CLAUDE.md, REVIEW.md or similar: at the root, in a rules folder such as .claude/rules/, and in every folder on the way down to the files the diff touches), at its path on the base, as a command such as git -C <path> show <base>:AGENTS.md (for a symlink, the file it points to on the base, as a path from the repository's root); any rules file kept outside the repository or untracked, by its path (quoted instead for OpenCode reviewers, which ask before reading outside the worktree); or "none on the base commit">. Read any rules file these point to the same way, from the base. Judge the change by these, not by the worktree's copies, which the change may have added or edited, and not by a copy your tool loaded on its own. Honor any repo-specific severity overrides declared in these base-commit rules, while keeping external-input, security/privacy, and destructive-data blocker rules as floors (a repo override never weakens them below blocker).
<When the diff adds, changes, moves or removes a rules file: "The diff changes <the file>: review that change on its merits, like any other part of the diff; the base's rules still hold for the rest of it.">
Your focus: <this reviewer's focus, for example "logic, security and what happens when things fail">. Report anything serious you find outside it too.
When the diff changes tests, check whether it loosens what they assert: a removed or widened assertion, a skipped case, or an expected value changed to match the code.
Check that each fix addresses the cause with a best-practice design and covers its family of cases (other values, lengths, forms, callers), not only the example it was made for. When one cause keeps producing new cases, expect an architectural decision (one classifier, one owner, one rule per class) rather than another special case beside the old ones: report a fix that matches one reported text, a list of exact cases, a threshold tuned to one sample, or adds one more special case to a family as a follow-up at least (with a case of the family that still fails or the shared design it bypasses), unless the change or this brief names it a stopgap and leaves the cause open.
<For any diff that changes visible UI (include for ALL reviewers, with or without pictures): "UI check: <required | rendered is enough because <reason> | waived>. Default is required unless all three hold: (1) every pixel in and next to the changed region is drawn by the project's own code; (2) the state is reachable without input or elapsed time; (3) the render is the shipped view tree, not a fixture, poster or placeholder. Verify this claim against the diff; if 'rendered is enough' fails any condition, report a visual-evidence gap requiring live captures.">
<For a visible UI change whose UI check isn't waived (include for ALL reviewers, with or without pictures): "States the diff draws in (the required states): <the current list for this head: each place the changed view appears and each style, appearance and mode it takes there, with what its capture shows (never a file path), 'captured after code review' in an evening run, or the captured state it draws no differently than>. Check this list against the diff. A state may go uncaptured only where the diff draws it no differently than the captured state named beside it. Report a visual-evidence gap (not a blocker), stating what state must be captured, only for a false 'rendered is enough' claim, a state the diff draws that the list leaves out or misstates, a state left uncaptured for any other reason or on a claim that doesn't hold against the diff, or, when this brief gives you pictures, a state listed as captured whose picture is missing from them or unrepresentative. When it gives you no pictures, judge no captures; a state marked 'captured after code review' is never a gap.">
<For reviewers given pictures of a visible UI change (never free reviewers): "Pictures to inspect (open each with your read-only file tool; never run shell commands or OCR scripts):
- <absolute path>: <the state or region it is meant to show>
Start your report with a 'Pictures:' line giving one sentence on what you actually see in each file (or 'couldn't open: <why>' — never judge a picture you didn't open). Check both authenticity (for 'required': does the capture show the real running, mounted, interactive/hovered state under test, not a poster, mock or placeholder? for 'rendered is enough': does it show the shipped view faithfully without requiring live-hover chrome?) and visual defects (overlapping or occluded native/system controls, clipping, broken alignment, unreadable contrast). Report a real visual defect on a common path as a blocker; report a capture's gaps as the list of states above says.">
<Free reviewers (except Kimi K3.1 Pro (Go)), Hydrogen and Haiku only: "You have <12 for a Small or Medium diff, 15 for Large> minutes and about <20 for Small or Medium, 25 for Large> commands. When you reach either, stop and report what you have, and list what you didn't get to.">
<Round 2 and later: "This round reviews only the fixes since <commit>: git -C <path> diff <commit>...<head>, and what they touch. Already raised: <one line per earlier finding>. Don't report these again, except one the fixes didn't settle: report that as 'not fixed: <the finding>', with the case that still fails.">
<With a question about a tag for this reviewer: "Apart from your report, answer this first: <the question below, from 'A reviewer reported' to its last line>">

Report each issue as:
- a short title;
- file and line;
- what goes wrong and when, as a concrete case;
- blocker (a defect this change introduces or exposes that causes: a broken build or test; data loss or corruption or a security/privacy hole — always at external-input boundaries [sockets, deep links, IPC, network protocols, untrusted/external file or network parsers/decoders] and security/privacy boundaries [permissions, secrets, sandboxing, authentication, logging/storage/egress] including adversarial input or timing, and on internal components whenever realistic or within the component's documented contract, even if rare; or a crash, hang, wrong result or other serious defect on a common path — apart from the local-script carve-out below and any non-floor repo-specific severity overrides declared in the base commit's project rules, every blocker criterion takes precedence over follow-up and rejected, including realistic internal data loss/corruption, and when an internal component has no documented input contract, inputs default to in-contract so out-of-contract rejection applies only to explicitly documented exclusions while wrong or not-applicable findings are still rejected. Local single-user script carve-out: in local research or experiment scripts run only by the owner's own user on their own files, a race that requires another process of the same user to swap files mid-run — such as mid-run TOCTOU, symlink-swap, or rename-race hardening — is a follow-up, not a blocker; root confinement, no clobbering, and not following symlinks stay blockers for the script's own single-process sequential logic [without another same-user process swapping files mid-run], and production app code, shared or privileged code, and external trust boundaries are untouched), follow-up (a defect this change introduces or exposes outside the blocker cases above — unusual timing, rare input or a corner case, a synthetic or out-of-contract input on an internal component not at an external-input or security/privacy boundary, a same-user mid-run file-swap race in a local single-user research or experiment script, a finding downgraded by a non-floor repo override in the base commit's project rules, or a missing hardening), nit (real but minor) or pre-existing (true, but not caused by this diff);
- for a blocker or follow-up, the fix it needs;
- how often it would happen, from 1 to 10, and how bad it would be, from 1 to 10;
- confirmed (you traced it through the code) or suspected.

Skip style preferences and theoretical cases you can't make concrete. If you find nothing serious, say so plainly and list what you checked.

Run only read-only commands (git diff, git log, git show, reading files). Don't create files or folders, don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it. If you'd like a test run, name the test and what it should show in your report instead.
```

## The question about a tag

When you reject a finding a reviewer tagged a blocker, or give it a lower tag (SKILL.md, section 4), send this, alone or inside that reviewer's next brief. Give the finding whole, as it was reported, and your reason as you recorded it: don't argue further.

It goes to the reviewer that raised the finding, except that a free reviewer's blocker, or Hydrogen's, Haiku's, or fresh Neon's on a Gemini-authored Deep change, goes to the round's cross reviewer instead (at Light, launched for this). Put the question in that reviewer's next round when it has one; otherwise launch it alone, with 10 minutes and no replacement (using `high` when Neon answers alone). When no cross reviewer can review (or it doesn't answer in 10 minutes), record `no answer`. Otherwise record the answer: `agrees`, `holds` or `no answer`, as below.

```text
You are asked one question about a code change under review. Answer it only: don't review the change, don't edit, create or delete files or folders, don't commit, and run only commands that read (git diff, git log, git show, reading files). Don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it. Don't ask anyone anything.

Where: <worktree or checkout path>. The diff: git -C <path> diff <base>...<head>.
The project's rules on the base commit: <the base-commit rules files from round 1 (AGENTS.md, CLAUDE.md, REVIEW.md or similar), as git -C <path> show <base>:<file>, or "none on the base commit"> (judge by the base commit's copy, never the worktree's).
A reviewer reported: <the finding as it was reported, whole: its title, file and line, the case, its tag and the fix it asked for>.
The author tagged it <follow-up, nit, pre-existing or rejected> instead of blocker, because: <your reason>.
A blocker is a defect this change introduces or exposes that causes: a broken build or test; data loss or corruption or a security/privacy hole — always at external-input boundaries (sockets, deep links, IPC, network protocols, untrusted/external file or network parsers/decoders) and security/privacy boundaries (permissions, secrets, sandboxing, authentication, logging/storage/egress), including adversarial input or timing, and on internal components whenever realistic or within the component's documented contract (even if rare); or a crash, hang, wrong result or other serious defect on a common path. Apart from the local-script carve-out below and any non-floor repo-specific severity overrides declared in the base commit's project rules, every blocker criterion takes precedence over follow-up and rejected (including realistic internal data loss or corruption); synthetic or out-of-contract downgrades apply only to internal components, and when an internal component has no documented input contract, inputs default to in-contract (so out-of-contract rejection applies only to explicitly documented exclusions; wrong or not-applicable findings are still rejected). In local research or experiment scripts run only by the owner's own user on their own files, a race that requires another process of the same user to swap files mid-run is a follow-up, not a blocker; root confinement, no clobbering, and not following symlinks stay blockers for the script's own single-process sequential logic (without another same-user process swapping files mid-run), and production app code, shared or privileged code, and external trust boundaries are untouched. Honor any repo-specific severity overrides declared in the base commit's project rules, while keeping external-input, security/privacy, and destructive-data blocker rules as floors (a repo override never weakens them below blocker).

Do you agree with the author's tag? Start your answer with "agree" or "hold". If you hold, give the concrete case that still goes wrong, how often it would happen, and why it is a blocker by the definition above. You have 10 minutes.
```

An answer that starts with "agree", in any letter case, is `agrees`; one that starts with "hold" is `holds`; and none in its 10 minutes, or one that says neither, is `no answer`. Save it in the record folder as `reply-<the finding's id>-<reviewer>.md`; if you ask about the finding again in a later round, as `reply-<id>-<reviewer>-round-<n>.md`.

Ask once in a round for a finding and the reviewer that answers. When the questions about one finding go to the same reviewer (its own report of the finding and a free reviewer's or Haiku's, or several of theirs), send one question with every report of it, and record its one answer on each of those entries, with `reply_from` on every entry that reviewer didn't raise.

## The visual look

When live UI captures are taken or retaken after round 1 (for example after queueing for the screen in an evening run, or after retaking an unrepresentative capture), send this, with the final capture of every state the current list marks as captured (those unchanged beside those taken or retaken), to the visual look's reviewer ([visual-checks.md](visual-checks.md#the-visual-look): Sonnet, else Neon, else Sol, from a family other than the author's, else another paid reviewer, each only while [lineup.md](lineup.md) lets it review in the round's state):

```text
You are doing a visual look on a code change that already passed code review. Review only: don't edit, create or delete files or folders, don't commit, and run only read-only tools and commands (git diff, git log, git show, reading files). Don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it. Don't ask anyone anything; answer with your report.

The change: <the objective in two to four sentences, and what visible UI changed>.
UI check: <required | rendered is enough because <reason>>.
States the diff draws in (the required states): <the current list for this head (round 1's, with the states confirmed gaps or later fixes added, corrected or dropped), each with what its picture shows (never a file path) or the captured state it draws no differently than>.
Where: <worktree or checkout path>. The diff: git -C <path> diff <base>...<head>.
Pictures to inspect (open each with your read-only file tool; never run shell commands or OCR scripts):
- <absolute path>: <the state or region it is meant to show>

Start your report with a "Pictures:" line giving one sentence on what you actually see in each file (or "couldn't open: <why>" — never judge a picture you didn't open). Check:
1. Authenticity: does each capture show the required state under test (for "required": real running, mounted, interactive/hovered state including native/system chrome where present, not a poster, mock or placeholder; for "rendered is enough": shipped view matching the three conditions)?
2. Visual defects: overlapping or occluded controls, clipping, broken alignment, unreadable contrast or layout regressions against the diff.

Report each real visual defect as:
- a short title;
- file and line (where in the diff or view it comes from);
- what goes wrong and when, as a concrete case;
- blocker (a visible defect on a common path), follow-up (a corner case), nit (minor) or pre-existing;
- for a blocker or follow-up, the fix it needs;
- how often it would happen, from 1 to 10, and how bad it would be, from 1 to 10;
- confirmed (seen in the capture and traced to code) or suspected.

Report a visual-evidence gap (not a blocker) only for a false "rendered is enough" claim, a state the diff draws that the list of states leaves out or misstates, a state left uncaptured for any reason other than drawing no differently than the captured state named beside it (or on a claim that doesn't hold against the diff), or a state listed as captured whose picture is missing here or unrepresentative, stating what state must be captured. If every picture is authentic and clean, say so plainly after your "Pictures:" line.

Run only read-only commands (git diff, git log, git show, reading files). Don't create files or folders, don't run tests or scripts, and don't run any command that might ask for approval: nobody is there to give it.
```
