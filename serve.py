#!/usr/bin/env python3
"""Run the website on this computer, with live headlines.  Then open http://localhost:8000"""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from api import news


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] == "/api/news":
            news.handler.do_GET(self)
        else:
            super().do_GET()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Open http://localhost:{port}  (press Control-C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(news.ROOT / "site"))).serve_forever()
