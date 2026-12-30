"""Live headlines. Vercel runs this when someone visits, then reuses the answer for ten minutes."""
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import update  # noqa: E402  (needs the line above)
from collector import web  # noqa: E402

SOURCES = update.news_rules.SOURCES
SAVED = ROOT / "site" / "data" / "news.json"


def fetch(url):
    return web.get(url, timeout=6)  # a visitor is waiting, so give up on a slow outlet


def answer(saved, sources, get, now=None):
    try:
        found = update.collect(saved, sources, get, now)
    except RuntimeError as problem:
        return 503, {"Cache-Control": "no-store"}, {"error": str(problem)}
    keep = 600 if all(s["ok"] for s in found["sources"]) else 120
    return 200, {"Cache-Control": f"public, max-age=0, s-maxage={keep}, stale-while-revalidate=300"}, found


class handler(BaseHTTPRequestHandler):  # Vercel looks for this name
    def do_GET(self):
        status, headers, body = answer(update._load(SAVED, {"groups": []}), SOURCES, fetch)
        content = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        for name, value in {**headers, "Content-Type": "application/json; charset=utf-8", "Content-Length": str(len(content))}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *args):
        pass
