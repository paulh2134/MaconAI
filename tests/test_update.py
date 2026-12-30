import json
import tempfile
import unittest
from pathlib import Path

import update
from tests.test_news import FEED

MINUTES = """MINUTES OF THE
BOARD MEETING
December 1, 2026
On motion of X, seconded by Y and carried unanimously, the Consent Agenda was approved.
a. An Agreement With Acme, LLC For Paving, In The Amount Of $10,000.00
Respectfully"""


def event(id, day, file):
    return dict(id=id, eventName="Board of Commissioners Meeting", startDateTime=day + "T18:00:00Z",
                publishedFiles=[dict(type="Agenda Packet", fileId=file)])


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.out = Path(self.dir.name)

    def read(self, name):
        return json.loads((self.out / name).read_text())


class News(UpdateTest):
    def test_a_broken_feed_keeps_its_earlier_stories(self):
        both = [("41NBC", "works"), ("GPB", "empty")]
        update.news(self.out, sources=both, get=lambda url: FEED if url == "works" else b"<rss/>", now="2026-12-30T20:00:00+00:00")

        def one_down(url):
            if url == "works":
                raise OSError("down")
            return b"<rss/>"
        update.news(self.out, sources=both, get=one_down, now="2026-12-30T21:00:00+00:00")
        d = self.read("news.json")
        self.assertEqual(len(d["groups"]), 1)
        self.assertEqual([(s["name"], s["ok"]) for s in d["sources"]], [("41NBC", False), ("GPB", True)])

    def test_when_every_feed_fails_nothing_is_marked_as_updated(self):
        update.news(self.out, sources=[("41NBC", "u")], get=lambda url: FEED, now="2026-12-30T20:00:00+00:00")

        def broken(url):
            raise OSError("down")
        with self.assertRaises(RuntimeError):
            update.news(self.out, sources=[("41NBC", "u")], get=broken, now="2026-12-30T21:00:00+00:00")
        self.assertEqual(self.read("news.json")["updated"], "2026-12-30T20:00:00+00:00")

    def test_stories_older_than_two_weeks_are_dropped(self):
        update.news(self.out, sources=[("41NBC", "u")], get=lambda url: FEED, now="2027-02-01T00:00:00+00:00")
        self.assertEqual(self.read("news.json")["groups"], [])


class Meetings(UpdateTest):
    def run_it(self, summaries=None):
        packets = {1: "7. Consent Agenda\n a.  An Agreement With Acme, LLC For Paving, In The Amount Of $10,000.00\n",
                   2: "7. Consent Agenda\n a.  An Agreement With Beta, Inc. For Roofs, In The Amount Of $20,000.00\n" + MINUTES}
        update.meetings(self.out, self.out / "cache", summaries or {}, now=getattr(self, "now", "2026-12-30T00:00:00+00:00"),
                        events=lambda: [event(20, "2026-12-15", 2), event(10, "2026-12-01", 1)], packet=packets.__getitem__)

    def test_approval_comes_from_the_next_packets_minutes(self):
        self.run_it()
        got = {c["vendor"]: (c["status"], c["date"]) for c in self.read("contracts.json")["contracts"]}
        self.assertEqual(got, {"Acme, LLC": ("approved", "2026-12-01"), "Beta, Inc.": ("unconfirmed", "2026-12-15")})

    def test_a_meeting_that_has_not_happened_is_upcoming(self):
        self.now = "2026-12-10T00:00:00+00:00"
        self.run_it()
        self.assertEqual([c["status"] for c in self.read("contracts.json")["contracts"]], ["upcoming", "approved"])
        self.assertEqual([m["upcoming"] for m in self.read("meetings.json")["meetings"]], [True, False])

    def test_a_meeting_is_upcoming_until_its_day_ends_in_macon(self):
        self.now = "2026-12-16T03:00:00+00:00"  # 10 PM on December 15 in Macon
        self.run_it()
        self.assertTrue(self.read("meetings.json")["meetings"][0]["upcoming"])
        self.now = "2026-12-16T06:00:00+00:00"
        self.run_it()
        self.assertFalse(self.read("meetings.json")["meetings"][0]["upcoming"])

    def test_an_empty_answer_from_the_county_does_not_erase_meetings(self):
        self.run_it()
        with self.assertRaises(RuntimeError):
            update.meetings(self.out, self.out / "cache", {}, events=lambda: [], packet=None)
        self.assertEqual(len(self.read("meetings.json")["meetings"]), 2)

    def test_saved_packets_leave_out_attachments_and_contact_details(self):
        packets = {1: "7. Consent Agenda\n a.  An Agreement With Acme, LLC For Paving, In The Amount Of $10,000.00\n",
                   2: "7. Consent Agenda\n a.  A Resolution\n" + MINUTES.replace("Respectfully", "Call Jo at jo@example.com or (478) 555-0100, 123-45-6789\nRespectfully submitted")
                      + "\nATTACHMENT Applicant Pat Doe"}
        for _ in range(2):  # the second time reads the saved copy
            update.meetings(self.out, self.out / "cache", {}, now="2026-12-30T00:00:00+00:00",
                            events=lambda: [event(20, "2026-12-15", 2), event(10, "2026-12-01", 1)], packet=packets.pop)
        saved = "".join(f.read_text() for f in (self.out / "cache").iterdir())
        for private in ["jo@example.com", "555-0100", "123-45-6789", "Pat Doe"]:
            self.assertNotIn(private, saved)
        self.assertEqual(self.read("contracts.json")["contracts"][0]["status"], "approved")

    def test_contracts_link_to_the_agenda_and_the_minutes(self):
        self.run_it()
        acme = [c for c in self.read("contracts.json")["contracts"] if c["vendor"] == "Acme, LLC"][0]
        self.assertIn("/event/10/files/agenda/1", acme["agenda_url"])
        self.assertIn("/event/20/files/agenda/2", acme["minutes_url"])

    def test_summary_is_attached_to_its_meeting(self):
        self.run_it({"2026-12-01": {"headline": "Paving approved", "points": []}})
        m = {m["date"]: m for m in self.read("meetings.json")["meetings"]}
        self.assertEqual(m["2026-12-01"]["summary"]["headline"], "Paving approved")
        self.assertTrue(m["2026-12-01"]["has_minutes"])
        self.assertFalse(m["2026-12-15"]["has_minutes"])


if __name__ == "__main__":
    unittest.main()
