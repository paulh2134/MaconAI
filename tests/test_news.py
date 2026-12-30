import unittest
from collector import news

FEED = b"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Man in critical condition after shooting in Macon&#8217;s Del Park area</title>
<link>https://example.com/a?utm_source=rss&amp;utm_medium=rss</link>
<pubDate>Wed, 30 Dec 2026 18:28:23 +0000</pubDate><category>Bibb County</category>
<description><![CDATA[<p>Deputies say a man was <b>shot</b> Tuesday.</p>]]></description></item>
<item><title>No link here</title><pubDate>Wed, 30 Dec 2026 18:28:23 +0000</pubDate></item>
<item><title>Script link</title><link>javascript:alert(1)</link></item>
</channel></rss>"""


def story(title, summary="", source="X", published="2026-12-30T12:00:00+00:00", **kw):
    return dict(title=title, summary=summary, source=source, link="https://x/" + title[:9] + source,
                published=published, area="macon", **kw)


class ParseFeed(unittest.TestCase):
    def setUp(self):
        self.items = news.parse_feed(FEED, "41NBC")

    def test_reads_title_and_plain_text_summary(self):
        self.assertEqual(self.items[0]["title"], "Man in critical condition after shooting in Macon’s Del Park area")
        self.assertEqual(self.items[0]["summary"], "Deputies say a man was shot Tuesday.")

    def test_removes_tracking_from_links(self):
        self.assertEqual(self.items[0]["link"], "https://example.com/a")

    def test_publishes_utc_iso_time(self):
        self.assertEqual(self.items[0]["published"], "2026-12-30T18:28:23+00:00")

    def test_skips_items_without_a_safe_web_link(self):
        self.assertEqual(len(self.items), 1)

    def test_long_summaries_are_shortened(self):
        long = FEED.replace(b"shot</b> Tuesday.", b"shot</b> " + b"word " * 100)
        self.assertLessEqual(len(news.parse_feed(long, "X")[0]["summary"]), 221)


class Dateline(unittest.TestCase):
    def test_dateline_does_not_make_a_story_local(self):
        feed = FEED.replace(b"in Macon&#8217;s Del Park area", b"in Houston County").replace(b"<category>Bibb County</category>", b"").replace(
            b"<p>Deputies", b"<p>MACON, Georgia (41NBC/WMGT) &#8212; Deputies")
        s = news.parse_feed(feed, "41NBC")[0]
        self.assertEqual((s["area"], s["summary"]), ("region", "Deputies say a man was shot Tuesday."))

    def test_summary_that_only_repeats_the_headline_is_blank(self):
        feed = FEED.replace(b"<p>Deputies say a man was <b>shot</b> Tuesday.</p>", "Man in critical condition after shooting in Macon’s Del Park area".encode())
        self.assertEqual(news.parse_feed(feed, "WGXA")[0]["summary"], "")


class Area(unittest.TestCase):
    def test_macon_and_bibb_stories_are_local(self):
        self.assertEqual(news.area("Second in-custody death at Macon-Bibb County jail", "", [], "WGXA"), "macon")
        self.assertEqual(news.area("Inmate dies", "", ["Bibb County"], "41NBC"), "macon")

    def test_macon_county_is_a_different_place(self):
        self.assertEqual(news.area("Macon County farmers meet in Oglethorpe", "", [], "WGXA"), "region")

    def test_a_regional_groups_name_does_not_make_a_story_local(self):
        self.assertEqual(news.area("Man wanted in Houston County", "Macon Regional Crimestoppers is spotlighting five people", [], "41NBC"), "region")

    def test_national_stories_are_dropped(self):
        self.assertIsNone(news.area("Nor'easter batters Northeast", "", ["Across the Nation"], "41NBC"))
        self.assertIsNone(news.area("Trump promises a free Cuba", "", [], "GPB"))

    def test_statewide_outlet_kept_when_story_is_about_macon(self):
        self.assertEqual(news.area("Macon museum reopens", "", [], "GPB"), "macon")

    def test_county_bid_notices_are_not_headlines(self):
        self.assertIsNone(news.area("27-024-LH Asphalt Milling", "", ["Bids"], "Macon-Bibb County"))


class Crime(unittest.TestCase):
    def test_crime_stories_are_tagged(self):
        for t in ["Man in critical condition after shooting in Macon", "Two Eastman men face charges in vehicle theft investigation", "Bibb County deputies seek help identifying suspect"]:
            self.assertTrue(news.is_crime(t, []), t)
        self.assertTrue(news.is_crime("Man sentenced", ["crime"]))

    def test_other_stories_are_not(self):
        for t in ["Macon Water Authority flushing lines", "High school hoops take over Tattnall", "MVP Grants for organizations wanting to continue violent crime reduction", "Macon fire displaces 8 people"]:
            self.assertFalse(news.is_crime(t, []), t)


class Group(unittest.TestCase):
    def sizes(self, *s):
        return sorted(len(g["stories"]) for g in news.group(list(s)))

    def test_same_event_from_two_outlets_is_one_story(self):
        self.assertEqual(self.sizes(
            story("Macon Water Authority flushing lines after discolored water reported in Wesleyan Woods", source="13WMAZ"),
            story("Macon Water Authority flushing lines after Wesleyan Woods water discoloration", source="41NBC"),
            story("Macon fire displaces 8 people in Lake Wildwood, fire department says", source="13WMAZ")), [1, 2])

    def test_differently_worded_same_event(self):
        self.assertEqual(self.sizes(
            story("Traffic stop on I-75 leads Crisp deputies to 104 pounds of marijuana, Florida man arrested", source="WGXA"),
            story("Florida man arrested after traffic stop uncovers 104 pounds of marijuana in Crisp County: sheriff", source="13WMAZ")), [2])

    def test_similar_but_separate_events_stay_apart(self):
        self.assertEqual(self.sizes(
            story("Man shot in Macon on Pio Nono Avenue"), story("Man arrested in Macon after chase on I-75"),
            story("Two men die after head-on crash on West Georgia Highway 49, coroner says"),
            story("Sheriff: 1 dead, 1 critical after Juliette Road and Ponder Trammel head-on crash")), [1, 1, 1, 1])

    def test_newest_group_first(self):
        g = news.group([story("Old thing happened downtown", published="2026-12-01T00:00:00+00:00"),
                        story("New library opens Friday", published="2026-12-29T00:00:00+00:00")])
        self.assertEqual(g[0]["stories"][0]["title"], "New library opens Friday")


if __name__ == "__main__":
    unittest.main()
