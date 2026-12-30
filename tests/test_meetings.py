import unittest
from collector import meetings

PACKET = """Regular Meeting
6.  Approval of Minutes
     a.    December 1, 2026 Commission Minutes (Sponsored by: )
7.  Consent Agenda
     a.    Neighborhood Food Mart located at 4719 Northside Drive, Macon, GA
           Legal recommends approval (Sponsored by: Lester M. Miller, Mayor)

                                                                               Page 1 of 512

b.    A Resolution Of The Macon-Bibb County Commission Authorizing The Mayor To
      Execute An Agreement With Acme, LLC, In The


                                                                          Page 2 of 512

      Amount Of $256,260.00, To Pave; (Sponsored by: Lester M. Miller, Mayor)
8.  Public Comments on Non Agenda Items
                                                 Page 5 of 512                              MINUTES OF THE
             MACON-BIBB BOARD OF COMMISSIONERS MEETING
                         December 1, 2026 - 6:00 PM
7.   Consent Agenda
    On motion of Mayor Pro Tem Wynn, seconded by Commissioner Bronson and
    carried unanimously, the Consent Agenda was approved.
     a.    A Resolution Appointing Jo
December 1, 2026                             Page 2 of 5
                                                                            Page 7 of 512           Anderson To Serve
Respectfully Submitted
Docusign attachment text
"""


class Split(unittest.TestCase):
    def setUp(self):
        self.p = meetings.split_packet(PACKET)

    def test_agenda_stops_where_old_minutes_begin(self):
        self.assertIn("Acme", self.p["agenda"])
        self.assertNotIn("carried unanimously", self.p["agenda"])

    def test_minutes_are_keyed_by_their_own_meeting_date(self):
        self.assertEqual(list(self.p["minutes"]), ["2026-12-01"])

    def test_minutes_stop_before_attachments(self):
        self.assertNotIn("Docusign", self.p["minutes"]["2026-12-01"])

    def test_page_markers_do_not_break_sentences(self):
        self.assertIn("Appointing Jo Anderson To Serve", " ".join(self.p["minutes"]["2026-12-01"].split()))

    def test_scanned_minutes_give_no_minutes(self):
        p = meetings.split_packet("7.  Consent Agenda\n     a.    Something here\n" + "x\n" * 10)
        self.assertEqual(p["minutes"], {})


class Items(unittest.TestCase):
    def setUp(self):
        self.items = meetings.items(meetings.split_packet(PACKET)["agenda"])

    def test_skips_approval_of_minutes(self):
        self.assertEqual([i["letter"] for i in self.items], ["a", "b"])

    def test_joins_an_item_split_across_pages(self):
        self.assertEqual(self.items[1]["text"], "A Resolution Of The Macon-Bibb County Commission Authorizing The Mayor To Execute An Agreement With Acme, LLC, In The Amount Of $256,260.00, To Pave;")

    def test_labels_kinds(self):
        self.assertEqual([i["kind"] for i in self.items], ["license", "contract"])

    def test_plain_text_drops_legal_opening(self):
        self.assertEqual(self.items[1]["plain"], "Authorizing the Mayor to Execute an Agreement with Acme, LLC, in the Amount of $256,260.00, to Pave")

    def test_plain_text_fixes_shouting_and_broken_acronyms(self):
        self.assertEqual(meetings.plain("An Ordinance Of The Macon-Bibb County Commission To Fund An On-Site Phase Ii From Splost In Fy27 On An As- Needed Basis"), "To Fund an On-Site Phase II from SPLOST in FY27 on an As-Needed Basis")


class Events(unittest.TestCase):
    def test_keeps_held_commission_meetings_with_packets(self):
        f = [{"type": "Agenda Packet", "fileId": 9}]
        ev = [dict(id=1, eventName="Board of Commissioners Meeting", startDateTime="2026-12-15T18:00:00Z", publishedFiles=f),
              dict(id=2, eventName="Board of Commissioners Meeting - CANCELLED", startDateTime="2026-11-17T18:00:00Z", publishedFiles=f),
              dict(id=3, eventName="Macon-Bibb County Pension Board Meeting", startDateTime="2026-12-01T18:00:00Z", publishedFiles=f),
              dict(id=4, eventName="Special Called Commission Meeting", startDateTime="2026-09-09T09:05:00Z", publishedFiles=f),
              dict(id=5, eventName="Special Called Pre-Commission Meeting", startDateTime="2026-03-18T16:00:00Z", publishedFiles=f),
              dict(id=6, eventName="Board of Commissioners Meeting", startDateTime="2027-01-05T18:00:00Z", publishedFiles=[])]
        self.assertEqual([e["id"] for e in meetings.commission_events(ev)], [1, 4])


if __name__ == "__main__":
    unittest.main()
