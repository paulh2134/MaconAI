"""The Taxes page is written by hand, so check that its figures agree with each other."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"


class Figures(HTMLParser):
    """Collect the text of every element that has a data-figure attribute."""
    def __init__(self):
        super().__init__()
        self.found, self.name = {}, None

    def handle_starttag(self, tag, attrs):
        self.name = dict(attrs).get("data-figure", self.name)

    def handle_endtag(self, tag):
        self.name = None

    def handle_data(self, data):
        if self.name:
            self.found.setdefault(self.name, []).append(float(re.sub(r"[^0-9.]", "", data)))


class Taxes(unittest.TestCase):
    def setUp(self):
        parser = Figures()
        parser.feed((SITE / "taxes.html").read_text(encoding="utf-8"))
        self.figures = parser.found

    def one(self, name):
        self.assertEqual(len(self.figures.get(name, [])), 1, name)
        return self.figures[name][0]

    def test_the_sales_tax_parts_add_up_to_the_total(self):
        self.assertEqual(sum(self.figures["sales-part"]), self.one("sales-total"))

    def test_groceries_are_charged_only_the_local_part(self):
        self.assertEqual(self.one("groceries"), sum(self.figures["sales-part"][1:]))

    def test_the_property_rates_add_up_to_the_total(self):
        self.assertAlmostEqual(sum(self.figures["mills-part"]), self.one("mills-total"))

    def test_the_example_bill_is_worked_out_correctly(self):
        taxable = self.one("home-value") * 0.4 - self.one("exemption")
        self.assertEqual(taxable, self.one("taxable"))
        self.assertEqual(round(taxable * self.one("mills-total") / 1000), self.one("bill"))

    def test_every_page_links_to_it(self):
        for page in SITE.glob("*.html"):
            self.assertIn('href="taxes.html"', page.read_text(encoding="utf-8"), page.name)


if __name__ == "__main__":
    unittest.main()
