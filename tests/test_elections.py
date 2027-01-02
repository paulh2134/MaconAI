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

    def test_every_local_office_has_its_election_day(self):
        may28, nov28, may30 = "2028-05-23", "2028-11-07", "2030-05-21"
        expected = {
            "Mayor": [may28],
            "Commission, districts 1 through 9": [may28],
            "Coroner": [may28],
            "Sheriff": [may28, nov28],
            "Tax commissioner": [may28, nov28],
            "District attorney": [may28, nov28],
            "Solicitor-general": [may28, nov28],
            "Clerk of Superior Court": [may28, nov28],
            "Probate Court judge": [may28],
            "Superior Court, Monroe seat": [may28],
            "Superior Court, Marsh, Mincey, Raymond and Smith seats": [may30],
            "State Court, both judges": [may30],
            "Civil and Magistrate Court judge": [may30],
            "School board, districts 1 through 6": [may28],
            "School board, at-large posts 7 and 8": [may30],
            "Water authority, districts 2 and 3": [may28],
            "Water authority, chair and districts 1 and 4": [may30],
        }
        rows = re.findall(r'<tr data-office[^>]*><th scope="row">([^<]+)</th><td>(.*?)</td></tr>', self.page)
        found = {name: re.findall(r'datetime="([\d-]+)"', cell) for name, cell in rows}
        for name, dates in expected.items():
            self.assertEqual(found.get(name), dates, name)

    def test_primaries_and_runoffs_follow_the_november_date(self):
        for year in ("2028", "2030"):
            november = next(d for d in (date(int(year), 11, n) for n in range(2, 9)) if d.weekday() == 1)
            self.assertEqual(self.keys.get(f"november-{year}", november), november)
            self.assertEqual(self.keys[f"may-{year}"], november - timedelta(weeks=24))
            self.assertEqual(self.keys[f"may-runoff-{year}"], self.keys[f"may-{year}"] + timedelta(weeks=4))

    def test_the_home_page_stops_announcing_the_election_after_it_happens(self):
        home = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn(f'data-until="{self.keys["election"]}"', home)

    def test_every_page_links_to_it(self):
        for page in SITE.glob("*.html"):
            self.assertIn('href="elections.html"', page.read_text(encoding="utf-8"), page.name)


if __name__ == "__main__":
    unittest.main()
