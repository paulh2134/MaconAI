#!/usr/bin/env python3
"""Refresh the website's data.

  python3 update.py                    headlines, meetings and contracts
  python3 update.py news               headlines only
  python3 update.py crashes FILE.csv   crash map, from the state's crash dashboard download
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from collector import contracts as contract_rules
from collector import crashes as crash_rules
from collector import meetings as meeting_rules
from collector import news as news_rules
from collector import web

HERE = Path(__file__).resolve().parent
DATA, CACHE, SUMMARIES = HERE / "site" / "data", HERE / "cache", HERE / "content" / "summaries.json"
KEEP_DAYS = 14


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _save(folder, name, value):
    folder.mkdir(parents=True, exist_ok=True)
    temporary = folder / (name + ".new")
    temporary.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    temporary.replace(folder / name)  # readers never see a half-written file


def _load(path, otherwise):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else otherwise


def collect(saved, sources=news_rules.SOURCES, get=web.get, now=None):
    """The saved stories plus whatever the outlets have now."""
    now = now or _now()
    stories = {s["link"]: s for g in saved["groups"] for s in g["stories"]}

    def read(source):
        name, url = source
        try:
            return name, news_rules.parse_feed(get(url), name), True
        except Exception as problem:  # one broken feed must not stop the others
            print(f"  {name}: could not be read ({problem})")
            return name, [], False

    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(read, sources))
    if not any(ok for *_, ok in results):
        raise RuntimeError("No outlet could be read, so the earlier headlines were kept")
    for _, found, _ in results:
        stories.update({s["link"]: s for s in found})
    oldest = (datetime.fromisoformat(now) - timedelta(days=KEEP_DAYS)).isoformat()
    current = [s for s in stories.values() if s["area"] and s["published"] >= oldest]
    status = [dict(name=name, ok=ok, stories=sum(s["source"] == name for s in current)) for name, _, ok in results]
    return dict(updated=now, sources=status, groups=news_rules.group(current))


def news(out=DATA, sources=news_rules.SOURCES, get=web.get, now=None):
    found = collect(_load(out / "news.json", {"groups": []}), sources, get, now)
    _save(out, "news.json", found)
    print(f"Headlines: {sum(s['stories'] for s in found['sources'])} stories from {sum(s['ok'] for s in found['sources'])} of {len(sources)} outlets")


def meetings(out=DATA, cache=CACHE, summaries=None, now=None, events=meeting_rules.fetch_events, packet=meeting_rules.fetch_packet):
    summaries = _load(SUMMARIES, {}) if summaries is None else summaries
    cache.mkdir(parents=True, exist_ok=True)

    def read(event):
        number = meeting_rules.packet_id(event)
        saved = cache / f"{number}.json"
        if not saved.exists():
            _save(cache, saved.name, meeting_rules.essentials(packet(number)))
        return event, number, _load(saved, None)

    with ThreadPoolExecutor(3) as pool:
        packets = list(pool.map(read, meeting_rules.commission_events(events())))
    if not packets:
        raise RuntimeError("The county listed no meetings, so the earlier ones were kept")
    now = now or _now()
    today = datetime.fromisoformat(now).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    minutes = {}
    for event, number, parts in packets:
        link = meeting_rules.PORTAL.format(event=event["id"], file=number)
        for date, text in parts["minutes"].items():
            before = minutes.get(date, ("", link))
            minutes[date] = (before[0] + "\n" + text, link)

    held, awarded = [], []
    for event, number, parts in packets:
        date = event["startDateTime"][:10]
        link = meeting_rules.PORTAL.format(event=event["id"], file=number)
        text, minutes_link = minutes.get(date, (None, None))
        found = parts["items"]
        upcoming = date >= today
        for item in found:
            contract = contract_rules.parse(item["text"])
            if contract:
                status = "upcoming" if upcoming else contract_rules.vote(contract, text)
                awarded.append(dict(contract, date=date, status=status, wording=item["plain"], agenda_url=link,
                                    minutes_url=minutes_link if status == "approved" else None))
        held.append(dict(date=date, time=event["startDateTime"][11:16], name=event["eventName"].strip(), agenda_url=link, upcoming=upcoming,
                         has_minutes=bool(text), minutes_url=minutes_link, summary=summaries.get(date) if "Special" not in event["eventName"] else None,
                         items=[dict(kind=i["kind"], text=i["plain"]) for i in found]))
    order = lambda x: (x["date"], x.get("time", ""))
    _save(out, "meetings.json", dict(updated=now, meetings=sorted(held, key=order, reverse=True)))
    _save(out, "contracts.json", dict(updated=now, contracts=sorted(awarded, key=order, reverse=True)))
    print(f"Meetings: {len(held)}. Contracts: {len(awarded)}, {sum(c['status'] == 'approved' for c in awarded)} with approval confirmed in minutes")


def crashes(path, out=DATA):
    packed = crash_rules.pack(Path(path).read_text(encoding="utf-8-sig"))
    _save(out, "crashes.json", packed)
    _save(out, "crashes-latest.json", crash_rules.latest_year(packed))
    print(f"Crashes: {packed['total']} from {packed['first']} to {packed['last']}")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "crashes" and len(sys.argv) == 3:
        crashes(sys.argv[2])
    elif what in ("all", "news", "meetings"):
        if what != "meetings":
            news()
        if what != "news":
            meetings()
    else:
        sys.exit(__doc__)
