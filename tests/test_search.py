"""The Contracts search runs in the browser, so run the same file here with Node or macOS's own JavaScript."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "site" / "js" / "search.js"
NODE, MAC = shutil.which("node"), shutil.which("osascript")

WASTE = "Max Compacx, LLC On-Site Solid Waste Compaction Services, up to $165,672 per year, December 2026"
ROADS = "C.W. Matthews Resurfacing Various Roads, $663,042.00, June 2026"
LIGHTS = "Middle Georgia Outdoor Lighting, Installation of Lights at Carolyn Crayton Park"
RADIO = "Motorola Radio Equipment for the Sheriff’s Office"


def run(expression):
    code = SCRIPT.read_text(encoding="utf-8").replace("export ", "")
    answer = f"JSON.stringify({expression})"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "search.js"
        if NODE:
            path.write_text(f"{code}\nconsole.log({answer});", encoding="utf-8")
            command = [NODE, str(path)]
        else:
            path.write_text(f"{code}\n{answer};", encoding="utf-8")
            command = [MAC, "-l", "JavaScript", str(path)]
        done = subprocess.run(command, capture_output=True, text=True, timeout=30, check=True)
    return json.loads(done.stdout)


@unittest.skipUnless(NODE or MAC, "needs Node or macOS")
class Search(unittest.TestCase):
    def check(self, cases):
        found = run("[" + ",".join(f"finds({json.dumps(t)}, {json.dumps(q)})" for t, q, _ in cases) + "]")
        for (text, query, expected), actual in zip(cases, found):
            self.assertEqual(actual, expected, (query, text))

    def test_everyday_words_find_the_county_wording(self):
        self.check([(WASTE, "trash", True), (WASTE, "garbage", True), (RADIO, "police", True),
                    (ROADS, "paving", True), (ROADS, "streets", True), (LIGHTS, "trash", False)])

    def test_plurals_punctuation_and_word_order_do_not_matter(self):
        self.check([(ROADS, "road", True), (LIGHTS, "parks", True), (LIGHTS, "lighting middle ga", True),
                    (RADIO, "sheriffs", True), (RADIO, "sheriff's radio", True), (WASTE, "max compacx llc.", True)])

    def test_every_word_has_to_match_from_its_start(self):
        self.check([(LIGHTS, "outdoor radio", False), (LIGHTS, "ark", False), (LIGHTS, "", True)])

    def test_amounts_match_with_or_without_commas(self):
        self.check([(ROADS, "663042", True), (ROADS, "$663,042", True), (ROADS, "663,043", False)])

    def test_a_misspelling_gets_a_suggestion_that_finds_something(self):
        texts = json.dumps([WASTE, ROADS, LIGHTS, RADIO])
        self.assertEqual(run(f"[suggest('outdor lighting', {texts}), suggest('motorla', {texts}), suggest('zebra', {texts})]"),
                         ["outdoor lighting", "motorola", None])

    def test_highlighting_keeps_the_text_and_marks_the_match(self):
        parts = run(f"highlight({json.dumps(ROADS)}, 'paving 663042')")
        self.assertEqual("".join(text for text, _ in parts), ROADS)
        self.assertEqual([text for text, hit in parts if hit], ["Resurfacing", "663,042"])


if __name__ == "__main__":
    unittest.main()
