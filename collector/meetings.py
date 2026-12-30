"""Commission meetings: find packets on the county portal and split them into agenda items and minutes."""
import json
import re
from datetime import datetime, timezone
from urllib.parse import quote

from . import web
from .words import readable

API = "https://maconbibbcoga.api.civicclerk.com/v1/"
PORTAL = "https://maconbibbcoga.portal.civicclerk.com/event/{event}/files/agenda/{file}"
HEADING = re.compile(r"^\s{0,3}\d{1,2}\.\s+[A-Z]")
ITEM = re.compile(r"^\s{0,8}([a-z]{1,2})\.\s{1,8}(\S.*)")
KINDS = [
    ("license", r"located at \d|alcohol|food mart|license"),
    ("grant", r"acceptance of|accepting, if awarded|application for \$|to accept federal"),
    ("appointment", r"\b(re)?appoint|nominees"),
    ("budget", r"budget|appropriat|millage|sales tax|bond"),
]


def commission_events(events):
    """Commission meetings that were held (or are coming up) and have a packet to read."""
    return [e for e in events
            if re.search(r"^Board of Commissioners Meeting|Special Called (Commission )?Meeting$", e["eventName"].strip())
            and not re.search(r"cancel|pension|pre-commission|fire", e["eventName"], re.I)
            and packet_id(e)]


def packet_id(event):
    return next((f["fileId"] for f in event.get("publishedFiles") or [] if f["type"] == "Agenda Packet"), None)


def fetch_events(since="2025-08-01"):
    events, skip = [], 0
    until = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    until = f"{int(until[:4]) + 1}{until[4:]}" if until[4:10] != "-02-29" else until
    while True:
        query = (f"$filter=startDateTime ge {since}T00:00:00Z and startDateTime lt {until}"
                 f"&$orderby=startDateTime desc&$skip={skip}")
        page = json.loads(web.get(API + "Events?" + quote(query, safe="$=&:")))["value"]
        events += page
        skip += len(page)
        if not page or skip > 2000:
            return events


def fetch_packet(file_id):
    url = f"{API}Meetings/GetMeetingFileStream(fileId={int(file_id)},plainText=true)"
    return web.get(url, timeout=60).decode("utf-8", "replace")


def _without_page_marks(text):
    totals = re.findall(r"Page \d+ of (\d+)[ \t]*$", text, re.M)
    total = max(totals, key=int) if totals else "0"
    mark = re.compile(r"^\s*(?:[A-Z][a-z]+ \d{1,2}, \d{4}\s+)?Page \d+ of (?:%s|\d{1,2}(?!\d))(.*)$" % total)
    lines = []
    for line in text.split("\n"):
        found = mark.match(line)
        line = found.group(1) if found else line
        if not found or line.strip():
            lines.append(line)
    return "\n".join(lines)


def split_packet(text):
    text = _without_page_marks(text)
    starts = [m.start() for m in re.finditer(r"MINUTES OF THE", text)]
    agenda = text[:starts[0]] if starts else text[:25000]
    minutes = {}
    for begin, following in zip(starts, starts[1:] + [len(text)]):
        end = text.find("Respectfully", begin)
        body = text[begin:min(following, end if end > 0 else begin + 40000)]
        when = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", body[:400])
        if not when:
            continue
        date = datetime.strptime(when.group(1), "%B %d, %Y").date().isoformat()
        minutes[date] = minutes.get(date, "") + body
    return dict(agenda=agenda, minutes=minutes)


CONTACT = re.compile(r"[\w.+-]+@[\w-]+(?:\.\w+)+|\(?\b\d{3}\)?[-. ]\s?\d{3}[-. ]\d{4}\b|\b\d{3}-\d{2}-\d{4}\b")


def essentials(text):
    """What the site needs from a packet. The rest (applications, letters, invoices) can hold private details."""
    parts = split_packet(text)
    clean = lambda t: CONTACT.sub("[removed]", t)
    return dict(items=[dict(i, text=clean(i["text"]), plain=clean(i["plain"])) for i in items(parts["agenda"])],
                minutes={date: clean(t) for date, t in parts["minutes"].items()})


def plain(text):
    text = re.sub(r"^(An?\s+)?(Resolution|Ordinance)\s+(Of\s+(The\s+)?)?Macon[- ]+Bibb\s+County\s+Commission\s+", "", text, flags=re.I)
    text = re.sub(r";?\s*And For Other Lawful Purposes\.?", "", text, flags=re.I)
    return readable(text.strip(" ;,."))


def items(agenda):
    found, section = [], ""
    for line in agenda.split("\n"):
        start = ITEM.match(line)
        if HEADING.match(line):
            section = line
            current = None
        elif start:
            current = [start.group(1), start.group(2)]
            if not re.search("Approval of Minutes|Presentations", section, re.I):
                found.append(current)
        elif found and line.strip() and current is not None:
            current.append(line.strip())
    result = []
    for letter, *words in found:
        text = re.sub(r"\s+", " ", " ".join(words))
        text = re.sub(r"\s*\(Sponsored by:.*?\)", "", text, flags=re.I).strip()
        result.append(dict(letter=letter, text=text, plain=plain(text), kind=_kind(text)))
    return result


def _kind(text):
    from . import contracts
    if contracts.parse(text):
        return "contract"
    return next((name for name, pattern in KINDS if re.search(pattern, text, re.I)), "other")
