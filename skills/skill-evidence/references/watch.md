# Watched publishers

Every run reads these publishers' feeds with `scripts/watch`, and screens every post they put out since the oldest new-work date it checks, so a report that bears on a rule is never missed because a search didn't surface it. A feed lists posts with their publication dates. A sitemap lists pages with the date each last changed: a lead, checked against the page's own date. When the script can't read a publisher or use its dates, it names the index page to read by hand.

Add a publisher when an evidence file cites its work twice or more, when it is an evaluation organization that measures models or agents, or when it is the research blog of a lab whose models a skill uses or chooses between; check its feed or sitemap reads with `scripts/watch <date> --table <a copy of this file whose table keeps its header and only the new row>` before adding it, and run `scripts/watch --check` after.

arXiv is watched by one saved search of its API, sorted newest first: abstracts that name coding agents, code review with language models, or agents' context files (`AGENTS.md`, `CLAUDE.md`). It lists about 80 papers a week; screen them by title and open those that could bear on a rule. On 2026-11-29 it found 31 of the 40 arXiv papers the evidence files cited; the rest are about agents in general (long tasks, multi-agent systems, agent loops) and are left to the search below. When an evidence file starts citing a new kind of paper, widen the search, and before saving it count how many of the cited arXiv papers it returns with `max_results=2000`; it keeps the 500 newest, so a run more than about six weeks back is told its oldest paper falls after the date and reads the rest from the index.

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
| arXiv (coding agents, code review, context files) | feed | https://export.arxiv.org/api/query?search_query=abs%3A%22coding%20agent%22%20OR%20abs%3A%22coding%20agents%22%20OR%20abs%3A%22software%20engineering%20agents%22%20OR%20abs%3A%22SWE%20agents%22%20OR%20%28abs%3A%22code%20review%22%20AND%20%28abs%3ALLM%20OR%20abs%3ALLMs%20OR%20abs%3Aagent%20OR%20abs%3Aagents%20OR%20abs%3A%22language%20models%22%29%29%20OR%20%28%28abs%3A%22AGENTS.md%22%20OR%20abs%3A%22CLAUDE.md%22%20OR%20abs%3A%22context%20files%22%20OR%20abs%3A%22instruction%20files%22%29%20AND%20%28abs%3Aagent%20OR%20abs%3Aagents%29%29&sortBy=submittedDate&sortOrder=descending&max_results=500 | - | https://arxiv.org/search/?query=%22coding+agents%22&searchtype=abstract&order=-announced_date_first |
| Anthropic (research and engineering) | sitemap | https://www.anthropic.com/sitemap.xml | /research/ | https://www.anthropic.com/research |
| Claude developer blog | sitemap | https://claude.dev/sitemap.xml | /blog/ | https://claude.dev/ |
| Cognition | sitemap | https://cognition.ai/sitemap.xml | /blog/ | https://cognition.com/blog |
| Cursor | sitemap | https://cursor.com/sitemap.xml | /blog/ | https://cursor.com/blog |
