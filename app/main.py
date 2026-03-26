import asyncio
import os
import json
import time
from urllib.parse import urljoin, urlparse
from collections import deque

import aiohttp
import aiofiles
from bs4 import BeautifulSoup

CRAWL_URL = os.getenv("CRAWL_URL", "https://example.com")
MAX_DEPTH = int(os.getenv("MAX_DEPTH", 2))
MAX_PAGES = int(os.getenv("MAX_PAGES", 50))
OUTPUT_DIR = "/app/output"


def same_domain(base: str, url: str) -> bool:
    return urlparse(base).netloc == urlparse(url).netloc


async def fetch(session: aiohttp.ClientSession, url: str) -> str | None:
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status == 200 and "text/html" in resp.headers.get("Content-Type", ""):
                return await resp.text()
    except Exception as e:
        print(f"[SKIP] {url} — {e}")
    return None


async def crawl():
    visited = set()
    results = []
    queue = deque([(CRAWL_URL, 0)])

    headers = {"User-Agent": "nanocraw/1.0 (+https://github.com/tt88vn/nanocraw)"}

    async with aiohttp.ClientSession(headers=headers) as session:
        while queue and len(visited) < MAX_PAGES:
            url, depth = queue.popleft()
            if url in visited:
                continue
            visited.add(url)

            print(f"[{len(visited)}/{MAX_PAGES}] depth={depth} {url}")
            html = await fetch(session, url)
            if not html:
                continue

            soup = BeautifulSoup(html, "lxml")
            title = soup.title.string.strip() if soup.title else ""
            text = " ".join(soup.get_text(separator=" ").split())[:500]

            results.append({"url": url, "title": title, "snippet": text, "depth": depth})

            if depth < MAX_DEPTH:
                for tag in soup.find_all("a", href=True):
                    link = urljoin(url, tag["href"]).split("#")[0]
                    if link not in visited and same_domain(CRAWL_URL, link):
                        queue.append((link, depth + 1))

            await asyncio.sleep(0.3)  # polite delay

    return results


async def main():
    print(f"nanocraw starting — target: {CRAWL_URL}, depth: {MAX_DEPTH}, max: {MAX_PAGES}")
    start = time.time()
    results = await crawl()
    elapsed = time.time() - start

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, "results.json")
    async with aiofiles.open(out_path, "w", encoding="utf-8") as f:
        await f.write(json.dumps(results, ensure_ascii=False, indent=2))

    print(f"\nDone! {len(results)} pages in {elapsed:.1f}s → {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
