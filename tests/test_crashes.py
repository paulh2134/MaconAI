import unittest
from collector import crashes

CSV = '''"Date","Time","Latitude","Longitude","KABCO Severity","Roadway (From Crash Report)","Intersection Name (from Crash Report)","Manner of Collision (Crash Level) ","# of Fatalities per Crash","# Serious Injuries"
"2021-01-02","20:02:00",32.821482,-83.686481,"(O) No Injury","Mercer University Dr","Bethlea Ave and Mercer University Dr","Angle Crash",0,0
"2025-12-31","08:17:00",32.789745,-83.714539,"(K) Fatal Injury","I 75","","Rear End",2,1
"2024-02-29","08:17:00",,,"Unknown","Nisbet Dr","Nisbet Dr and None","",,
'''


class Pack(unittest.TestCase):
    def setUp(self):
        self.d = crashes.pack(CSV)

    def test_counts_every_crash_even_without_a_location(self):
        self.assertEqual((self.d["total"], len(self.d["rows"]), self.d["unmapped"]), (3, 3, 1))

    def test_rows_sorted_and_compact(self):
        day, hour, lat, lng, sev, manner, road, cross, killed = self.d["rows"][0]
        self.assertEqual((day, hour, lat, lng, sev), (1, 20, 3282148, -8368648, 0))
        self.assertEqual(self.d["roads"][road], "Mercer University Dr")
        self.assertEqual(self.d["manners"][manner], "Angle Crash")

    def test_fatal_crash(self):
        r = self.d["rows"][-1]
        self.assertEqual((r[4], r[8]), (4, 2))

    def test_corner_names_are_tidied(self):
        self.assertIn("Bethlea Ave and Mercer University Dr", self.d["crosses"])
        self.assertNotIn("Nisbet Dr and None", self.d["crosses"])
        self.assertIn("I-75", self.d["roads"])

    def test_latest_year_summary(self):
        self.assertEqual(crashes.latest_year(self.d), {"year": 2025, "crashes": 1, "killed": 2})

    def test_date_range(self):
        self.assertEqual((self.d["start"], self.d["first"], self.d["last"]), ("2021-01-01", "2021-01-02", "2025-12-31"))


if __name__ == "__main__":
    unittest.main()
