"""A local stand-in for the Brave route on api.specstream.ai, so the tests run offline and spend nothing.

It answers Brave's reply shape, with a result that has no description and one that has a null title."""
from __future__ import annotations

import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPLY = {
    "type": "search",
    "query": {"original": "quiet dishwasher", "more_results_available": True},
    "web": {"type": "search", "results": [
        {"type": "search_result", "title": "Quietest dishwashers of 2026", "url": "https://reviews.example/dishwashers",
         "description": "Tested at 38 dBA.", "page_age": "2026-11-20", "meta_url": {"hostname": "reviews.example"}},
        {"type": "search_result", "title": "Bosch 800 Series", "url": "https://maker.example/800"},
        {"type": "search_result", "title": None, "url": "https://forum.example/t/1", "description": ""},
    ]},
    "specstream": {"answer": {"value": "Bosch 800 Series", "page": "https://reviews.example/dishwashers"}, "price_usd": 0.001},
}


class Handler(BaseHTTPRequestHandler):
    seen: list[dict] = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        Handler.seen.append({"path": url.path, "query": dict(urllib.parse.parse_qsl(url.query)),
                             "key": self.headers.get("X-Subscription-Token")})
        if url.path != "/res/v1/web/search":
            return self.send(404, {"detail": "Not Found"})
        if not self.headers.get("X-Subscription-Token"):
            return self.send(401, {"type": "ErrorResponse", "error": {"status": 401, "code": "MISSING_API_KEY",
                                   "detail": "Missing API key."}})
        empty = dict(urllib.parse.parse_qsl(url.query)).get("q") == "nothing at all"
        return self.send(200, {**REPLY, "web": {"type": "search", "results": []}} if empty else REPLY)

    def send(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def start() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"
