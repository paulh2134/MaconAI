"""The Elections page is written by hand, so check its dates against the calendar and the state's rules."""
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
TIME = re.compile(r'<time datetime="(\d{4}-\d\d-\d\d)"(?: data-key="([\w-]+)")?>([^<]+)</time>')


def before(day, count, weekday):
    """The count-th given weekday (Monday is 0) before a day."""
    back = (day.weekday() - weekday) % 7 or 7
    return day - timedelta(days=back + 7 * (count - 1))


class Elections(unittest.TestCase):
    def setUp(self):
        self.page = (SITE / "elections.html").read_text(encoding="utf-8")
        self.times = TIME.findall(self.page)
        self.keys = {key: date.fromisoformat(day) for day, key, _ in self.times if key}

    def test_written_dates_match_the_calendar(self):
        self.assertGreater(len(self.times), 6)
        for iso, _, words in self.times:
            day = date.fromisoformat(iso)
            self.assertTrue(words.startswith(f"{day:%A}, {day:%B} {day.day}"), (iso, words))

    def test_deadlines_follow_the_state_rules(self):
        vote = self.keys["election"]
        self.assertEqual(vote, date(2027, 3, 16))
        # Fifth Monday before, which is Presidents' Day, so the next day.
        self.assertEqual(self.keys["register"], before(vote, 5, 0) + timedelta(days=1))
        self.assertEqual(self.keys["early-start"], before(vote, 4, 0))
        self.assertEqual(self.keys["early-end"], before(vote, 1, 4))
        self.assertEqual(self.keys["absentee"], vote - timedelta(days=11))

    def test_the_2028_primary_is_24_weeks_before_the_general_election(self):
        self.assertEqual(self.keys["may-2028"], self.keys["november-2028"] - timedelta(weeks=24))

    def test_the_home_page_stops_announcing_the_election_after_it_happens(self):
        home = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn(f'data-until="{self.keys["election"]}"', home)

    def test_every_page_links_to_it(self):
        for page in SITE.glob("*.html"):
            self.assertIn('href="elections.html"', page.read_text(encoding="utf-8"), page.name)


if __name__ == "__main__":
    unittest.main()
