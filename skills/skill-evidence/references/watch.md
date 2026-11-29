# Watched publishers

Every run reads these publishers' feeds with `scripts/watch`, and screens every post they put out since the oldest new-work date it checks, so a report that bears on a rule is never missed because a search didn't surface it. A feed lists posts with their publication dates. A sitemap lists pages with the date each last changed: a lead, checked against the page's own date. When the script can't read a publisher or use its dates, it names the index page to read by hand.

A publisher belongs here when an evidence file cites its work twice or more, when it is an evaluation organization that measures models or agents, when it is the research blog of a lab whose models a skill uses or chooses between, or when the owner asks for it. A run never edits this file: it names a publisher that qualifies, or a kind of paper the arXiv search misses, in its report as a skill-evolution proposal. Whoever adds a publisher with the owner's yes checks its feed or sitemap reads with `scripts/watch <date> --table <a copy of this file whose table keeps its header and only the new row>` before adding it, and runs `scripts/watch --check` after.

arXiv is watched by one saved search of its API, sorted by first submission, newest first: abstracts that name coding agents, code review with language models, or agents' context files (`AGENTS.md`, `CLAUDE.md`). Papers on agents in general (long tasks, multi-agent systems, agent loops) are left to the rule-by-rule search in SKILL.md, section 3. Its notes:

- **Dates are submission dates,** and arXiv announces a paper one to three working days after it was submitted, so a paper sent in just before a run is not listed yet and is dated before the next run's date. Screen arXiv from a week before the date the run passes `scripts/watch`: run it once more on the arXiv row alone, `scripts/watch <that date minus 7 days> --table <a copy of this file whose table keeps its header and only the arXiv row>`, and screen that list in place of the arXiv lines of the first call, skipping what the file already cites or lists under "Left out".
- **Screening:** it lists about 80 papers a week. Drop by title what can bear on none of the file's rules; open the abstract page (`/abs/<id>`) of the rest and drop what fails the bar on its face there (one author, no named affiliations, a workshop paper); the rest are candidates, read in full as section 3 says.
- **Revisions:** it keeps the 500 newest papers by first submission, about six weeks, so a new version of an older paper isn't listed. Section 4's recheck catches new versions of the papers a file cites.
- **When the script names arXiv** (its API failed, or a run more than about six weeks back reached past the 500), read the same search by hand from its index link, which is the same query: put the whole query in parentheses and add a date range after it, `search_query=(<the query>) AND submittedDate:[<date>0000 TO <today>2359]` (dates as `YYYYMMDD`, URL-encoded as the query is), and page through with `start=0`, `start=500` and so on until a page comes back short.
- **Changing the search,** with the owner's yes: before saving it, count how many of the arXiv papers the evidence files cite it returns, paging with `start=` back to the oldest of them.

Anthropic's engineering posts moved under `/research/` (its old `/engineering/` addresses redirect there), so one row covers both. Not watched: Anthropic's articles at `claude.com/resources/articles/`, whose sitemap gives no dates; a run that needs them reads that index by hand.

| Publisher | Kind | URL | Filter | Index |
|---|---|---|---|---|
| METR | feed | https://metr.org/feed.xml | - | https://metr.org/blog/ |
| Epoch AI | feed | https://epoch.ai/atom.xml | - | https://epoch.ai/latest |
| OpenAI | feed | https://openai.com/news/rss.xml | - | https://openai.com/news/ |
| Google DeepMind | feed | https://blog.google/technology/google-deepmind/rss/ | - | https://deepmind.google/blog/ |
| GitHub (AI and ML) | feed | https://github.blog/ai-and-ml/feed/ | - | https://github.blog/ai-and-ml/ |
| Artificial Analysis | sitemap | https://artificialanalysis.ai/sitemap.xml | /articles/ | https://artificialanalysis.ai/articles |
| Vals AI | sitemap | https://www.vals.ai/sitemap.xml | /blogs/ | https://www.vals.ai/blogs |
| Scale AI (papers) | sitemap | https://labs.scale.com/sitemap.xml | /papers/ | https://labs.scale.com/papers |
| Scale AI (blog) | sitemap | https://labs.scale.com/sitemap.xml | /blog/ | https://labs.scale.com/blog |
| Google Research | feed | https://research.google/blog/rss/ | - | https://research.google/blog/ |
| Qodo | feed | https://www.qodo.ai/feed/ | - | https://www.qodo.ai/blog/ |
| arXiv (coding agents, code review, context files) | feed | https://export.arxiv.org/api/query?search_query=abs%3A%22coding%20agent%22%20OR%20abs%3A%22coding%20agents%22%20OR%20abs%3A%22software%20engineering%20agents%22%20OR%20abs%3A%22SWE%20agents%22%20OR%20%28abs%3A%22code%20review%22%20AND%20%28abs%3ALLM%20OR%20abs%3ALLMs%20OR%20abs%3Aagent%20OR%20abs%3Aagents%20OR%20abs%3A%22language%20models%22%29%29%20OR%20%28%28abs%3A%22AGENTS.md%22%20OR%20abs%3A%22CLAUDE.md%22%20OR%20abs%3A%22context%20files%22%20OR%20abs%3A%22instruction%20files%22%29%20AND%20%28abs%3Aagent%20OR%20abs%3Aagents%29%29&sortBy=submittedDate&sortOrder=descending&max_results=500 | - | https://export.arxiv.org/api/query?search_query=abs%3A%22coding%20agent%22%20OR%20abs%3A%22coding%20agents%22%20OR%20abs%3A%22software%20engineering%20agents%22%20OR%20abs%3A%22SWE%20agents%22%20OR%20%28abs%3A%22code%20review%22%20AND%20%28abs%3ALLM%20OR%20abs%3ALLMs%20OR%20abs%3Aagent%20OR%20abs%3Aagents%20OR%20abs%3A%22language%20models%22%29%29%20OR%20%28%28abs%3A%22AGENTS.md%22%20OR%20abs%3A%22CLAUDE.md%22%20OR%20abs%3A%22context%20files%22%20OR%20abs%3A%22instruction%20files%22%29%20AND%20%28abs%3Aagent%20OR%20abs%3Aagents%29%29&sortBy=submittedDate&sortOrder=descending&max_results=500 |
| Anthropic (research and engineering) | sitemap | https://www.anthropic.com/sitemap.xml | /research/ | https://www.anthropic.com/research |
| Claude developer blog | sitemap | https://claude.dev/sitemap.xml | /blog/ | https://claude.dev/ |
| Cognition | sitemap | https://cognition.ai/sitemap.xml | /blog/ | https://cognition.com/blog |
| Cursor | sitemap | https://cursor.com/sitemap.xml | /blog/ | https://cursor.com/blog |
