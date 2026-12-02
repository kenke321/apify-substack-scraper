# Substack Newsletter & Posts Scraper

[![Run on Apify](https://img.shields.io/badge/Run%20on-Apify%20Cloud-FF6719?style=for-the-badge)](https://apify.com/extensive_rubble/apify-substack-scraper)

Scrape **any Substack newsletter** — including both `*.substack.com` and **custom domains** (e.g., `lennysnewsletter.com`, `oneusefulthing.org`) — into structured JSON and **clean AI/RAG-ready Markdown**. No login or cookies required.

## Key Business Use Cases

- **AI & RAG Knowledge Bases**: Convert top industry Substack newsletters into clean, noise-free Markdown for vector databases, NotebookLM, LangChain, or MCP AI agents.
- **Newsletter & Competitor Intelligence**: Track publishing cadence, viral headlines, likes, restacks, comments, tags, and paywall status (`everyone` vs `only_paid`).
- **Audio & Podcast Extraction**: Automatically capture embedded Substack `podcastUrl` audio links for transcription pipelines.

## How to Scrape Substack Articles to Markdown

1. Add one or more publication URLs in **Substack Publication URLs** (e.g., `https://www.oneusefulthing.org`).
2. Choose **Sort Order** (`new` or `top`) and **Max Posts per Publication**.
3. Keep **Fetch Full Article Content & Markdown** enabled for complete public article bodies.
4. Click **Start** to export JSON, CSV, or connect via API / n8n / Make.

## Sample Output (JSON)

```json
{
  "id": 221365745,
  "publication": "www.oneusefulthing.org",
  "slug": "the-organizational-ai-gap",
  "title": "The Organizational AI Gap",
  "subtitle": "Single-player AIs in a multiplayer world",
  "author": "Ethan Mollick",
  "audience": "everyone",
  "postDate": "2026-11-30T22:03:20.402Z",
  "canonicalUrl": "https://www.oneusefulthing.org/p/the-organizational-ai-gap",
  "wordCount": 1840,
  "likes": 620,
  "commentCount": 85,
  "tags": ["AI", "Strategy"],
  "bodyMarkdown": "# The Organizational AI Gap\n\nClean markdown article body..."
}
```

## API Usage (Python)

```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("extensive_rubble/apify-substack-scraper").call(run_input={
    "publications": ["https://www.oneusefulthing.org"],
    "maxPostsPerPublication": 20,
    "includeFullContent": True,
})
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["title"], item["wordCount"], item["canonicalUrl"])
```

## Pricing

Simple **Pay-Per-Event** pricing at **$3.00 per 1,000 Substack posts** (`$0.003 / post`). Lightweight HTTP architecture means ultra-fast runs (seconds per publication).

## FAQ

**Does it work with custom Substack domains?**
Yes! It automatically resolves both `username.substack.com` and custom domains hosted on Substack.

**Can it extract paywalled content?**
It extracts all publicly available metadata, excerpts, and full public article bodies (respecting Substack paywalls).
