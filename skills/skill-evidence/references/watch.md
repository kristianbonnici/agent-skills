# Watched publishers

Every run reads these publishers' feeds with `scripts/watch`, and screens every post they put out since the oldest new-work date it checks, so a report that bears on a rule is never missed because a search didn't surface it. A feed lists posts with their publication dates. A sitemap lists pages with the date each last changed: a lead, checked against the page's own date. When the script can't read a publisher or use its dates, it names the index page to read by hand.

Add a publisher when an evidence file cites its work twice or more, or the bar names it; check its feed or sitemap reads with `scripts/watch <date> --table <a copy of this file whose table keeps its header and only the new row>` before adding it, and run `scripts/watch --check` after.

Anthropic's engineering posts moved under `/research/` (its old `/engineering/` addresses redirect there), so one row covers both. Not watched: Anthropic's articles at `claude.com/resources/articles/`, whose sitemap gives no dates; a run that needs them reads that index by hand.

| Publisher | Kind | URL | Filter | Index |
|---|---|---|---|---|
| METR | feed | https://metr.org/feed.xml | - | https://metr.org/blog/ |
| Epoch AI | feed | https://epoch.ai/atom.xml | - | https://epoch.ai/latest |
| OpenAI | feed | https://openai.com/news/rss.xml | - | https://openai.com/news/ |
| Google DeepMind | feed | https://blog.google/technology/google-deepmind/rss/ | - | https://deepmind.google/blog/ |
| GitHub (AI and ML) | feed | https://github.blog/ai-and-ml/feed/ | - | https://github.blog/ai-and-ml/ |
| Anthropic (research and engineering) | sitemap | https://www.anthropic.com/sitemap.xml | /research/ | https://www.anthropic.com/research |
| Claude developer blog | sitemap | https://claude.dev/sitemap.xml | /blog/ | https://claude.dev/ |
| Cognition | sitemap | https://cognition.ai/sitemap.xml | /blog/ | https://cognition.com/blog |
| Cursor | sitemap | https://cursor.com/sitemap.xml | /blog/ | https://cursor.com/blog |
