import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer
from unittest import mock

from api import news as live
from tests.test_news import FEED

SAVED = {"updated": "2026-12-30T10:00:00+00:00", "sources": [], "groups": [{"stories": [
    dict(title="Saved Macon story", summary="", link="https://example.com/saved", source="WGXA", published="2026-12-29T10:00:00+00:00",
         categories=[], crime=False, area="macon")]}]}
NOW = "2026-12-30T21:00:00+00:00"
BOTH = [("41NBC", "works"), ("WGXA", "down")]


def fetch(url):
    if url == "down":
        raise OSError("blocked")
    return FEED


class Answer(unittest.TestCase):
    def test_live_stories_are_combined_with_saved_ones(self):
        status, headers, body = live.answer(SAVED, [("41NBC", "works")], fetch, NOW)
        self.assertEqual((status, body["updated"]), (200, NOW))
        self.assertIn("https://example.com/saved", [s["link"] for g in body["groups"] for s in g["stories"]])
        self.assertGreater(len(body["groups"]), 1)

    def test_a_good_answer_is_shared_with_visitors_for_ten_minutes(self):
        _, headers, _ = live.answer(SAVED, [("41NBC", "works")], fetch, NOW)
        self.assertIn("s-maxage=600", headers["Cache-Control"])

    def test_a_blocked_outlet_is_reported_and_tried_again_sooner(self):
        status, headers, body = live.answer(SAVED, BOTH, fetch, NOW)
        self.assertEqual((status, [(s["name"], s["ok"]) for s in body["sources"]]), (200, [("41NBC", True), ("WGXA", False)]))
        self.assertIn("s-maxage=120", headers["Cache-Control"])

    def test_when_no_outlet_answers_the_failure_is_not_stored(self):
        status, headers, _ = live.answer(SAVED, [("WGXA", "down")], fetch, NOW)
        self.assertEqual((status, headers["Cache-Control"]), (503, "no-store"))


class Web(unittest.TestCase):
    def ask(self, sources):
        server = HTTPServer(("127.0.0.1", 0), live.handler)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.handle_request, daemon=True).start()
        with mock.patch.object(live, "SOURCES", sources), mock.patch.object(live, "fetch", fetch):
            return urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/api/news", timeout=5)

    def test_it_answers_web_requests_with_json(self):
        with self.ask([("41NBC", "works")]) as response:
            self.assertEqual(response.headers["Content-Type"], "application/json; charset=utf-8")
            self.assertTrue(json.load(response)["groups"])

    def test_it_says_so_when_unavailable(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.ask([("WGXA", "down")])
        self.assertEqual(caught.exception.code, 503)
        caught.exception.close()


if __name__ == "__main__":
    unittest.main()
