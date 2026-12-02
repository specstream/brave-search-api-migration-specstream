"""Brave Search API calls, answered by SpecStream. Standard library only, Python 3.9+.

The one line that moves: BASE. Brave's path, parameters, header and reply stay as they are.

    export SPECSTREAM_API_KEY=your_key
    python python/brave_search.py "who makes the quietest dishwasher"
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("BRAVE_BASE_URL", "https://api.specstream.ai")  # was https://api.search.brave.com


class BraveError(RuntimeError):
    def __init__(self, status: int, code: str, detail: str):
        super().__init__(f"HTTP {status} {code}: {detail}")
        self.status, self.code, self.detail = status, code, detail


def web_search(q: str, count: int = 10, offset: int = 0, freshness: str = "", key: str | None = None, **more) -> dict:
    """GET /res/v1/web/search with Brave's parameters (count 1 to 20, offset 0 to 9, freshness pd, pw, pm, py)."""
    key = key if key is not None else os.environ.get("SPECSTREAM_API_KEY", "")
    params = {"q": q, "count": count, "offset": offset, "freshness": freshness, **more}
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    request = urllib.request.Request(
        f"{BASE}/res/v1/web/search?{query}",
        headers={"Accept": "application/json", "X-Subscription-Token": key, "User-Agent": "brave-migration-example/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        try:
            body = json.load(error)
        except ValueError:
            body = {}
        finally:
            error.close()
        err = body.get("error") if isinstance(body.get("error"), dict) else {}
        raise BraveError(error.code, str(err.get("code") or ""), str(err.get("detail") or error.reason)) from None


def results(reply: dict) -> list[dict]:
    """web.results as (title, url, description, age), with a missing field read as empty."""
    web = reply.get("web") or {}
    return [
        {
            "title": r.get("title") or "",
            "url": r.get("url") or "",
            "description": r.get("description") or "",
            "age": r.get("page_age") or r.get("age") or "",
        }
        for r in web.get("results") or []
    ]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    try:
        reply = web_search(" ".join(argv))
    except BraveError as error:
        print(error, file=sys.stderr)
        return 1
    for n, r in enumerate(results(reply), 1):
        print(f"{n:>2}. {r['title']}\n    {r['url']}\n    {r['description'][:200]}")
    answer = (reply.get("specstream") or {}).get("answer") or {}
    if answer.get("value"):
        print(f"\nAnswer: {answer['value']}  ({answer.get('page', '')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
