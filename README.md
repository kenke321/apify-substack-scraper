# Substack Newsletter & Posts Scraper

Extract newsletter posts, full public article content, **clean AI/RAG-ready Markdown**, likes, comments, tags, and podcast audio URLs from **any Substack publication** (both `*.substack.com` and custom domains like `lennysnewsletter.com` or `oneusefulthing.org`).

## Why use this Substack Scraper?

- **AI / RAG Knowledge Bases**: Turn top industry newsletters into clean Markdown ready for LLMs, vector databases, or MCP AI agents.
- **Content & Competitor Research**: Track publishing cadence, viral topics, likes, restacks, and comment engagement across any Substack publication.
- **Fast & Zero-Proxy Architecture**: Pure lightweight HTTP JSON API extraction — no slow headless browser, minimal compute cost.

## Sample Output (JSON)

```json
{
  "id": 222701104,
  "publication": "www.oneusefulthing.org",
  "slug": "example-post",
  "title": "Example Substack Newsletter Title",
  "subtitle": "Subtitle summary of the post",
  "author": "Ethan Mollick",
  "audience": "everyone",
  "postDate": "2026-11-28T15:00:00.000Z",
  "canonicalUrl": "https://www.oneusefulthing.org/p/example-post",
  "wordCount": 1840,
  "likes": 620,
  "commentCount": 85,
  "tags": ["AI", "Strategy"],
  "bodyMarkdown": "# Example Substack Newsletter Title\n\nClean markdown body..."
}
```

## Pricing

Simple **Pay-Per-Event** pricing — you only pay for each Substack post extracted.
