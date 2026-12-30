"""Contracts: read who, how much and what for out of agenda wording, and check the minutes for the vote."""
import re

from .words import readable

SKIP = re.compile(r"Acceptance Of|Accepting, If Awarded|Application For|Budget Transfer|To Dedicate|Officially Name|Revenue Bond", re.I)
END = (r"(?=,?\s+(?:In (?:The|An|A)\b|For\b|To\b|As\b|Granting\b|At (?:A|An|The|Specified)\b|Extending\b|Payable\b"
       r"|Authorizing\b|Subject\b|Not To\b|Through\b)|\s*;|\s+\(|,?\s*$)")
WHO = r"(\S.*?)" + END
PAPER = r"\b(?:Agreements?|Contracts?|Change Orders?|Memorandum Of (?:Agreement|Understanding))\b"
PATTERNS = [re.compile(p, re.I) for p in (
    r"Agreement Between .+? And " + WHO,
    r"Designating (?=.*Professional Services Agreement)" + WHO,
    r"Purchase Order\b(?:,? In The Amount Of \$[\d,.]*\d,?)? To " + WHO,
    r"Purchase Order\b.*? From " + WHO,
    r"Purchase Order For " + WHO,
    PAPER + r".*?\bWith " + WHO,
)]
GOVERNMENT = re.compile(r"Department Of|Transit Authority|Industrial Authority|Development Authority|Sheriff|Chatham County|Emergency Management Agency", re.I)
NONPROFIT = re.compile(r"Red Cross|Habitat For Humanity|United Way|Salvation Army|Community Development Center|Innovation Authority|Economic Opportunity Council", re.I)
SPELLING = [(r"\bLlc\.", "LLC"), (r",? At And ", ", and "), (r"\bD/?b/?a\b", "D/B/A")]
BOILERPLATE = re.compile(r"(An? )?(Term|Period|Total|Minimum)\b|Up To|(One|Two|Three|Four|Five|Six|Ten) Years?\b|Other Lawful|Such Agreement|Purposes? Of Future|All |Fiscal|The (First|Next)|Exceed|Be Paid|The (Purchase Order|Professional|Agreement|Construction Manager|Independent)", re.I)


def parse(text):
    if SKIP.search(text):
        return None
    text = re.sub(r"Habitat For Humanity", "Habitat~For~Humanity", re.sub(r"\s+", " ", text), flags=re.I)
    limit = re.search(r"Not To Exceed[^$;]*\$[\d,.]*\d", text, re.I)
    body = re.sub(r",?\s*\b(?:To Be Paid|Payable)\b.*?(?=;|$)", "", text, flags=re.I)
    if limit and limit.group(0) not in body:
        body += " " + limit.group(0)
    who = next((m.group(1) for m in (p.search(body) for p in PATTERNS) if m), None)
    if not who or re.match(r"an? ", who, re.I):  # "an Architectural Firm" names nobody
        return None
    vendor = _tidy(who)
    amount, label = _amount(body)
    kind = ("nonprofit" if re.search(r"\bGranting\b", body) or NONPROFIT.search(vendor)
            else "government" if GOVERNMENT.search(vendor) else "company")
    return dict(vendor=vendor, key=key(vendor), amount=amount, amount_label=label, type=kind,
                purpose=_purpose(body, who))


def _tidy(name):
    name = name.replace("~", " ").strip(" ,")
    for pattern, new in SPELLING:
        name = re.sub(pattern, new, name, flags=re.I)
    if re.search(r"Various Vendors", name, re.I):
        return "Various vendors"
    return readable(re.sub(r"^The (?=Rebuilding)", "", name))


def _amount(text):
    money = r"\$\s?([\d,]+(?:\.\d+)?)"
    percent = re.search(r"Amount Of (\d+)% Of The Cost Of Construction", text, re.I)
    found = re.search(r"Total Contract Price Of " + money, text, re.I) or re.search(money, text)
    if percent:
        extra = f", plus ${float(found.group(1).replace(',', '')):,.0f}" if found else ""
        return None, f"{percent.group(1)}% of construction cost{extra}"
    if not found:
        return None, "not stated in agenda"
    amount = float(found.group(1).replace(",", ""))
    before, after = text[max(0, found.start() - 45):found.start()], text[found.end():found.end() + 12]
    label = f"${amount:,.0f}"
    if re.search(r"Up To\s*$|Not To Exceed", before, re.I):
        label = "up to " + label
    period = re.match(r"\s*Per (Month|Year|Week)", after, re.I)
    if period and "Total Contract" not in found.group(0):
        label += " per " + period.group(1).lower()
    elif re.search(r"\bAnnual (Amount|Rate)", before, re.I):
        label += " per year"
    if re.search(r"Pre-\s?Construction Cost Of\s*$", before, re.I):
        label += " for pre-construction"
    return amount, label


def _purpose(text, who):
    money = r"[^;]*?\$[\d,.]*\d(?:\s*Per \w+)?\)?,?"
    text = re.sub(r",?\s*(?:Not To Exceed|In (?:The|An) (?:Total |Annual )?Amount|At A Cost Of)" + money, " ", text, flags=re.I)
    before, _, after = text.partition(who)
    role = re.match(r",?\s*As (The .+?)(?:;|$)", after)
    choices = [role.group(1)] if role else []
    choices += [m.group(1) for m in re.finditer(r"\b(?:For|To)\s+(?=(.+?)(?:;|$))", after, re.I)]
    choices += [m.group(1) for m in re.finditer(r"\b(?:Agreements?|Order) For (.+?) (?:With|From)\b", before, re.I)]
    for choice in choices:
        choice = re.sub(r"^(?:The )?(?:Provision|Purchase|Purpose) Of (?!And )", "", choice, flags=re.I)
        if BOILERPLATE.match(choice):
            continue
        choice = re.sub(r",? For (?:An? )?(?:Term|Period|The First Year)\b.*| Through \w+ \d+, \d{4}.*", "", choice, flags=re.I)
        return readable(re.sub(r"^The ", "", re.sub(r"\s+", " ", choice)).replace("~", " ").strip(" ,."))
    return ""


def key(vendor):
    name = re.sub(r"[^a-z0-9 ]", "", vendor.lower().replace("&", "and"))
    return re.sub(r"\s+(inc|llc|lp|corp|co|ltd|incorporated|corporation)$", "", name.strip())


def vote(contract, minutes):
    """'approved' only when readable minutes show this company and amount in a motion that passed."""
    if not minutes:
        return "unconfirmed"
    text = re.sub(r"\s+", " ", minutes)
    for motion in re.finditer(r"On motion .*?\b(?:was|were) (approved|denied|tabled)|On motion .*?Consent Agenda.*?\bapproved", text, re.I):
        words = motion.group(0)
        passed = re.search(r"\bcarried\b|\bpassed by a vote", words, re.I) and not re.search(r"(denied|tabled)$", words, re.I)
        if not passed:
            continue
        if re.search(r"Consent Agenda", words, re.I):
            if _in_consent(contract, text, motion.end()):
                return "approved"
        elif _mentions(words, contract):
            return "approved"
    return "unconfirmed"


def _in_consent(contract, text, start):
    """The consent agenda is one vote on a lettered list; items pulled from it don't count."""
    intro = text[max(0, start - 100):start + 160]
    pulled = {x.lower() for x in re.findall(r"except\w*(?: of| for)? items? ([A-Z]{1,2})\b", intro, re.I)}
    section = re.split(r"\s\d{1,2}\. ?(?=[A-Z][a-z]+ )", text[start:], maxsplit=1)[0]
    parts = re.split(r"(?:(?<=\s)|^)([a-z]{1,2})\. (?=[A-Z0-9])", section)
    return any(_mentions(body, contract) and letter not in pulled and not re.search(r"removed from the|\btabled\b|\bdenied\b", body, re.I)
               for letter, body in zip(parts[1::2], parts[2::2]))


def _mentions(text, contract):
    squash = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("&", "and"))
    if squash(key(contract["vendor"])) not in squash(text):
        return False
    amounts = {float(a.replace(",", "")) for a in re.findall(r"\$\s?(\d[\d,]*(?:\.\d+)?)", text)}
    return contract["amount"] is None or contract["amount"] in amounts
