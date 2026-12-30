"""Make Every Word Capitalized agenda text easier to read."""
import re

SMALL = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with", "that", "is", "are", "if"}
FIX = {"ii": "II", "iii": "III", "iv": "IV", "llc": "LLC", "lp": "LP", "splost": "SPLOST", "hvac": "HVAC", "usa": "USA",
       "erp": "ERP", "fifa": "FIFA", "gema": "GEMA", "gdot": "GDOT", "arcgis": "ArcGIS", "mcleroy": "McLeroy", "kw": "KW", "mes": "MES", "drc": "DRC"}


def readable(text):
    def one(match):
        word = match.group(0)
        low = word.lower()
        if low in FIX and not word.isupper():
            return FIX[low]
        if re.fullmatch(r"fy\d*", low):
            return low.upper()
        return low if low in SMALL and word.istitle() else word
    text = re.sub(r"(?<=[a-z])- (?=[A-Z])", "-", text)  # words split at a line end
    text = re.sub(r"(?<![\w.’'&/-])[A-Za-z]+\d*(?![\w’'&-]|\.[A-Z])", one, text)
    return text[:1].upper() + text[1:]
