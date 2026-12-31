# AI Cost Hub

Automated daily LLM API pricing tracker and interactive token cost calculator built with pure Python standard library (zero external dependencies).

- `fetch_models.py`: Fetches live pricing data into `data/models.json`.
- `build_site.py`: Builds static HTML pages, JSON-LD metadata, `sitemap.xml`, and `robots.txt` into `dist/`.
- `.github/workflows/daily_update.yml`: Runs daily at 18:00 UTC (03:00 KST).