#!/usr/bin/env python3
"""Run the website on this computer and keep its data fresh.  Then open http://localhost:8000"""
import os
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import update

JOBS = [(update.news, 15 * 60), (update.meetings, 6 * 60 * 60)]  # what to refresh, and how often in seconds


def keep_fresh(job, every):
    while True:
        try:
            job()
        except Exception as problem:  # keep serving the last good data
            print(f"Update failed, will try again later: {problem}")
        time.sleep(every)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    for job, every in JOBS:
        threading.Thread(target=keep_fresh, args=(job, every), daemon=True).start()
    print(f"Open http://localhost:{port}  (press Control-C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(update.HERE / "site"))).serve_forever()
