"""Crashes: turn the state's crash file into something small enough for a phone to load."""
import csv
import io
import re
from datetime import date

START = date(2021, 1, 1)
SEVERITY = {"(O)": 0, "(C)": 1, "(B)": 2, "(A)": 3, "(K)": 4}  # none, possible, minor, serious, fatal; -1 unknown


def _corner(name):
    """'B St and A St' and 'A St and B St' are the same corner; 'I 75 and None' isn't a corner."""
    streets = [re.sub(r"^I (?=\d)", "I-", s.strip()) for s in (name or "").split(" and ")]
    return " and ".join(sorted(s for s in streets if s and s != "None"))


def latest_year(packed):
    year = int(packed["last"][:4])
    begin = (date(year, 1, 1) - START).days
    rows = [r for r in packed["rows"] if r[0] >= begin]
    return dict(year=year, crashes=len(rows), killed=sum(r[8] for r in rows))


def pack(text):
    roads, crosses, manners, rows, unmapped = {}, {}, {}, [], 0
    number = lambda table, name: table.setdefault((name or "").strip(), len(table))
    for r in csv.DictReader(io.StringIO(text)):
        r = {k.strip(): v for k, v in r.items()}
        day = date.fromisoformat(r["Date"][:10])
        lat, lng = r["Latitude"], r["Longitude"]
        if not (lat and lng):
            unmapped += 1
        rows.append([
            (day - START).days, int(r["Time"][:2]) if r["Time"] else -1,
            round(float(lat) * 1e5) if lat else None, round(float(lng) * 1e5) if lng else None,
            SEVERITY.get(r["KABCO Severity"][:3], -1),
            number(manners, r["Manner of Collision (Crash Level)"]),
            number(roads, _corner(r["Roadway (From Crash Report)"])),
            number(crosses, _corner(r["Intersection Name (from Crash Report)"])),
            int(float(r["# of Fatalities per Crash"] or 0)),
        ])
    rows.sort(key=lambda r: (r[0], r[1]))
    iso = lambda days: date.fromordinal(START.toordinal() + days).isoformat()
    return dict(start=START.isoformat(), first=iso(rows[0][0]), last=iso(rows[-1][0]), total=len(rows), unmapped=unmapped,
                roads=list(roads), crosses=list(crosses), manners=list(manners), rows=rows)
