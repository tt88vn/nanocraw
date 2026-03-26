# nanocraw 🕷️

Lightweight async web crawler — runs in Docker, outputs JSON.

## Quick start

```bash
# Clone
git clone https://github.com/tt88vn/nanocraw
cd nanocraw

# Configure (optional)
cp .env.example .env
# Edit .env: set CRAWL_URL, MAX_DEPTH, MAX_PAGES

# Run
docker-compose up --build
```

Results saved to `./output/results.json`.

## Config

| Variable    | Default               | Description              |
|-------------|----------------------|--------------------------|
| `CRAWL_URL` | `https://example.com` | Starting URL to crawl    |
| `MAX_DEPTH` | `2`                   | Max link depth           |
| `MAX_PAGES` | `50`                  | Max pages to visit       |

## Output format

```json
[
  {
    "url": "https://example.com/page",
    "title": "Page Title",
    "snippet": "First 500 chars of text...",
    "depth": 1
  }
]
```

## Stack

- Python 3.12
- aiohttp (async HTTP)
- BeautifulSoup4 + lxml (parsing)
- Docker / docker-compose
