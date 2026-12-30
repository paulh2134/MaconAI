"""Headlines: read each outlet's public feed, keep local stories, group shared coverage."""
import html
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SOURCES = [
    ("41NBC", "https://www.41nbc.com/feed/"),
    ("13WMAZ", "https://www.13wmaz.com/feeds/syndication/rss/news/local"),
    ("WGXA", "https://wgxa.tv/news/local.rss"),
    ("GPB", "https://www.gpb.org/rss.xml"),
    ("The Macon Melody", "https://maconmelody.com/feed/"),
    ("Macon-Bibb County", "https://www.maconbibb.us/feed/"),
]
LOCAL_OUTLETS = {"41NBC", "13WMAZ", "WGXA"}  # cover all of Central Georgia
SUMMARY_LENGTH = 220
NOT_NEWS = {"across the nation", "bids", "closed bids", "opinion"}
STOP = set("a an and are as at after be by for from has have how in into is it its of on or over says say said "
           "that the their this to up was were will with who new man woman men county georgia central macon bibb "
           "sheriff sheriffs police deputies officials department here what".split())


def _plain(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    text = re.sub(r"^[A-Z][A-Z .-]+, Ga?[a-z.]*\s*\([^)]*\)\s*[-–—]+\s*", "", text)  # "MACON, Georgia (41NBC/WMGT) —"
    if len(text) > SUMMARY_LENGTH:
        text = text[:SUMMARY_LENGTH].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"
    return text


def _clean_link(link):
    parts = urlsplit((link or "").strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    query = [(k, v) for k, v in parse_qsl(parts.query) if not k.startswith("utm_")]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), ""))


def _when(text):
    try:
        when = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when.astimezone(timezone.utc).isoformat()


def parse_feed(data, source):
    stories = []
    for item in ET.fromstring(data).iter("item"):
        link, title = _clean_link(item.findtext("link")), _plain(item.findtext("title"))
        published = _when(item.findtext("pubDate"))
        if not (link and title and published):
            continue
        categories = [c.text.strip() for c in item.findall("category") if c.text]
        summary = _plain(item.findtext("description"))
        summary = "" if summary == title else summary
        stories.append(dict(title=title, summary=summary, link=link, source=source, published=published,
                            crime=is_crime(title, categories), area=area(title, summary, categories, source)))
    return stories


def area(title, summary, categories, source):
    """'macon', 'region' (elsewhere in Central Georgia), or None for stories that don't belong here."""
    names = {c.lower() for c in categories}
    if names & NOT_NEWS:
        return None
    text = re.sub(r"\bMacon County\b|\bMacon Regional Crimestoppers\b", "", f"{title} {summary}")
    if source == "Macon-Bibb County" or names & {"bibb county", "macon"} or re.search(r"\b(Macon|Bibb)\b", text):
        return "macon"
    return "region" if source in LOCAL_OUTLETS else None


CRIME = re.compile(r"\b(shoot(ing|s)?|shot|stabb\w+|murder\w*|homicide|manslaughter|theft|thefts|stolen|steal\w*|robb\w+|burglar\w*|assault\w*|"
                   r"battery investigation|aggravated battery|arrest\w*|suspects?|charged|charges|gunman|carjack\w*|kidnap\w*|sentenced|crimestoppers|"
                   r"marijuana|meth|trafficking|molest\w+|wanted)\b", re.I)


def is_crime(title, categories):
    return any(c.lower() == "crime" for c in categories) or bool(CRIME.search(title))


def _words(text):
    words = re.findall(r"[a-z0-9]+", text.lower().replace("’s", "").replace("'s", ""))
    return {re.sub(r"(ing|ed|s)$", "", w) if len(w) > 4 else w for w in words if w not in STOP and len(w) > 1}


def group(stories, days=3):
    """Put different outlets' stories about the same event together."""
    words = [_words(s["title"]) for s in stories]
    seen = Counter(w for ws in words for w in ws)
    weight = lambda ws: sum(1 + math.log((len(stories) + 1) / seen[w]) for w in ws)
    parent = list(range(len(stories)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i, a in enumerate(stories):
        for j in range(i):
            b, shared = stories[j], words[i] & words[j]
            gap = abs(datetime.fromisoformat(a["published"]) - datetime.fromisoformat(b["published"]))
            if a["source"] == b["source"] and a["title"] != b["title"] or gap > timedelta(days=days) or len(shared) < 3:
                continue
            if weight(shared) >= 0.5 * min(weight(words[i]), weight(words[j])):
                parent[root(i)] = root(j)
    groups = {}
    for i, s in enumerate(stories):
        groups.setdefault(root(i), []).append(s)
    result = []
    for members in groups.values():
        members.sort(key=lambda s: s["published"], reverse=True)
        result.append(dict(published=members[0]["published"], stories=members,
                           area="macon" if any(s["area"] == "macon" for s in members) else "region"))
    return sorted(result, key=lambda g: g["published"], reverse=True)
