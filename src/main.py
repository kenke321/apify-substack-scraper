from __future__ import annotations

import asyncio
import html
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from apify import Actor

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
}


def normalize_base_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith("http"):
        raw = f"https://{raw}"
    parsed = urlparse(raw)
    return f"{parsed.scheme}://{parsed.netloc}"


def html_to_markdown(raw_html: str) -> str:
    if not raw_html:
        return ""
    text = raw_html
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.S | re.I)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.S | re.I)
    text = re.sub(r"<h1[^>]*>(.*?)</h1>", r"\n# \1\n", text, flags=re.S | re.I)
    text = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", text, flags=re.S | re.I)
    text = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n### \1\n", text, flags=re.S | re.I)
    text = re.sub(r"<li[^>]*>(.*?)</li>", r"\n- \1", text, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p>", "\n\n", text, flags=re.I)
    text = re.sub(r"<a[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", r"[\2](\1)", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


async def safe_charge(event_name: str, count: int) -> None:
    if count <= 0:
        return
    try:
        if hasattr(Actor, "charge"):
            await Actor.charge(event_name=event_name, count=count)
    except Exception as exc:
        Actor.log.debug(f"PPE charge skipped/local mode ({event_name} x{count}): {exc}")


async def fetch_archive_posts(
    client: httpx.AsyncClient,
    base_url: str,
    sort: str,
    max_posts: int,
    keyword_filter: str,
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    offset = 0
    page_size = 20
    kw = keyword_filter.lower().strip()

    while len(collected) < max_posts and offset < 5000:
        url = f"{base_url}/api/v1/archive"
        params: dict[str, Any] = {"sort": sort, "limit": page_size}
        if offset > 0:
            params["offset"] = offset
        try:
            resp = await client.get(url, params=params, timeout=20.0)
            if resp.status_code != 200:
                Actor.log.warning(f"Archive HTTP {resp.status_code} for {base_url} (offset={offset})")
                break
            data = resp.json()
        except Exception as exc:
            Actor.log.warning(f"Archive fetch error for {base_url}: {exc}")
            break

        posts = data if isinstance(data, list) else (data.get("posts") or [])
        if not posts:
            break

        for p in posts:
            if not isinstance(p, dict):
                continue
            if kw:
                blob = f"{p.get('title', '')} {p.get('subtitle', '')}".lower()
                if kw not in blob:
                    continue
            collected.append(p)
            if len(collected) >= max_posts:
                break

        if len(posts) < page_size:
            break
        offset += page_size
        await asyncio.sleep(0.25)

    return collected[:max_posts]


async def fetch_full_post(
    client: httpx.AsyncClient,
    base_url: str,
    slug: str,
) -> dict[str, Any] | None:
    if not slug:
        return None
    try:
        resp = await client.get(f"{base_url}/api/v1/posts/{slug}", timeout=20.0)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None


def normalize_post(
    summary: dict[str, Any],
    detail: dict[str, Any] | None,
    base_url: str,
) -> dict[str, Any]:
    src = detail or summary
    slug = str(src.get("slug") or summary.get("slug") or "")
    canonical = str(src.get("canonical_url") or f"{base_url}/p/{slug}")
    pub_host = urlparse(base_url).netloc

    bylines = src.get("publishedBylines") or summary.get("publishedBylines") or []
    author = bylines[0].get("name", "") if bylines and isinstance(bylines[0], dict) else ""

    body_html = str(src.get("body_html") or "")
    body_markdown = html_to_markdown(body_html) if body_html else ""
    truncated_body = str(src.get("truncated_body_text") or summary.get("truncated_body_text") or "")

    tags_raw = src.get("postTags") or summary.get("postTags") or []
    tags = [t.get("name") for t in tags_raw if isinstance(t, dict) and t.get("name")]

    reactions = src.get("reactions") or summary.get("reactions") or {}
    likes = int(src.get("reaction_count") or reactions.get("❤", 0) or 0)

    item: dict[str, Any] = {
        "id": src.get("id") or summary.get("id"),
        "publication": pub_host,
        "slug": slug,
        "title": str(src.get("title") or summary.get("title") or "").strip(),
        "subtitle": str(src.get("subtitle") or summary.get("subtitle") or "").strip(),
        "author": author,
        "audience": str(src.get("audience") or summary.get("audience") or "everyone"),
        "postDate": str(src.get("post_date") or summary.get("post_date") or ""),
        "canonicalUrl": canonical,
        "coverImage": src.get("cover_image") or summary.get("cover_image") or None,
        "wordCount": int(src.get("wordcount") or summary.get("wordcount") or 0),
        "likes": likes,
        "commentCount": int(src.get("comment_count") or summary.get("comment_count") or 0),
        "restacks": int(src.get("restacks") or summary.get("restacks") or 0),
        "podcastUrl": src.get("podcast_url") or summary.get("podcast_url") or None,
        "tags": tags,
        "excerpt": truncated_body,
        "bodyMarkdown": body_markdown,
    }
    return item


async def main() -> None:
    async with Actor:
        actor_input = await Actor.get_input() or {}

        publications = [
            str(u).strip()
            for u in (actor_input.get("publications") or ["https://www.oneusefulthing.org"])
            if str(u).strip()
        ]
        sort = str(actor_input.get("sort") or "new")
        max_posts = max(1, min(2000, int(actor_input.get("maxPostsPerPublication") or 15)))
        include_full = bool(actor_input.get("includeFullContent", True))
        keyword_filter = str(actor_input.get("keywordFilter") or "")

        total_pushed = 0
        async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True) as client:
            for pub_raw in publications:
                base_url = normalize_base_url(pub_raw)
                Actor.log.info(f"Scraping Substack publication: {base_url} (max={max_posts})")
                posts = await fetch_archive_posts(client, base_url, sort, max_posts, keyword_filter)
                Actor.log.info(f"Found {len(posts)} archive posts on {base_url}")

                batch: list[dict[str, Any]] = []
                for p in posts:
                    slug = str(p.get("slug") or "")
                    detail = await fetch_full_post(client, base_url, slug) if include_full else None
                    item = normalize_post(p, detail, base_url)
                    batch.append(item)

                    if len(batch) >= 10:
                        await Actor.push_data(batch)
                        await safe_charge("result", len(batch))
                        total_pushed += len(batch)
                        batch = []
                    if include_full:
                        await asyncio.sleep(0.2)

                if batch:
                    await Actor.push_data(batch)
                    await safe_charge("result", len(batch))
                    total_pushed += len(batch)

        Actor.log.info(f"Done! Total Substack posts extracted: {total_pushed}")
