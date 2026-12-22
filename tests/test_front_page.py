import csv
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
import os
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT / "docs" / "chef-yield.svg"
NS = "{http://www.w3.org/2000/svg}"


class FrontPageTests(unittest.TestCase):
    def test_public_calculator_address_matches_in_all_guides(self):
        url = "https://chefopsai.github.io/chef-yield/"
        for filename in ("README.md", "web/README.md", "packages/README.md",
                         "chef-yield/README.md", "chef-yield/SKILL.md"):
            with self.subTest(file=filename):
                guide = (ROOT / filename).read_text(encoding="utf-8")
                links = re.findall(r"\]\(<?(https://[^>\s)]+)>?\)", guide)
                pages_links = [link for link in links if ".github.io" in link]
                self.assertEqual(pages_links, [url] * (2 if filename == "README.md" else 1))
                self.assertEqual(guide.count(url), 2 * len(pages_links))

    def test_local_markdown_links_point_to_existing_paths(self):
        for directory, folders, names in os.walk(ROOT):
            folders[:] = [name for name in folders if not name.startswith(".")]
            for name in names:
                if not name.endswith(".md"):
                    continue
                path = Path(directory) / name
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    target = urlsplit(link.strip("<>"))
                    if target.scheme or target.netloc:
                        continue
                    with self.subTest(file=path.relative_to(ROOT), link=link):
                        destination = (path.parent / unquote(target.path)).resolve() if target.path else path
                        self.assertTrue(destination.is_relative_to(ROOT) and destination.exists())

    def test_markdown_has_no_web_yield_management_instructions(self):
        for directory, folders, names in os.walk(ROOT):
            folders[:] = [name for name in folders if not name.startswith(".")]
            for name in names:
                if not name.endswith(".md"):
                    continue
                path = Path(directory) / name
                with self.subTest(file=path.relative_to(ROOT)):
                    guide = path.read_text(encoding="utf-8")
                    self.assertNotRegex(guide, r"(?i)\*\*(?:My yields|Save my own yield|Add an item)\*\*")
                    self.assertNotRegex(
                        guide,
                        r"(?i)\b(?:save|export|import)\b[^.\n]*\b(?:on|from|into) the "
                        r"(?:Chef Yield )?(?:web page|web calculator)\b",
                    )

    def test_readme_and_svg_numbers(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        with (ROOT / "chef-yield/usda_yields.csv").open(newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        yields = {(row["item"], row["prep"]): Decimal(row["yield_percent"]) for row in rows}
        avocado = yields["Avocados, fresh", "All sizes, Whole to ready-to-serve raw avocado"]
        carrot = yields["Carrots, fresh", "Without tops to trimmed, peeled carrots"]
        broccoli = yields["Broccoli, fresh", "Untrimmed to ready-to-cook broccoli"]
        green_onions = yields["Onions, green, fresh", "Whole to ready-to-serve raw onions without tops"]
        self.assertIn(f"- {len(rows)} yields from the USDA Food Buying Guide.", readme)
        self.assertIn(f"without tops, then trimmed and peeled? **{carrot}%.**", readme)

        need, price = Decimal("10"), Decimal("4.00")
        fraction = avocado / 100
        buy = (need / fraction).quantize(Decimal(".01"), rounding=ROUND_CEILING)
        cost = (price / fraction).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        broccoli_buy = (need / (broccoli / 100)).quantize(Decimal(".01"), rounding=ROUND_CEILING)
        onion_cost = (price / (green_onions / 100)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        self.assertIn(f"fresh, untrimmed broccoli do I buy for {need} lb ready to cook? "
                      f"**Buy {broccoli_buy} lb.**", readme)
        self.assertIn(f"fresh whole green onions cost ${price} per lb, what does a usable pound cost "
                      f"when served raw without tops? **${onion_cost} per usable lb.**", readme)
        self.assertIn(f"all sizes, yield {avocado}% ready to serve raw. For {need} lb usable, buy {buy} lb. "
                      f"At ${price} per lb, a usable pound costs ${cost}.", readme)

        svg = ET.parse(SVG).getroot()
        self.assertEqual([node.text for node in svg.iter(NS + "text")], [
            "Avocados, fresh.",
            "All sizes, whole to ready-to-serve raw",
            f"{avocado}%",
            f"Need {need} lb usable → Buy {buy} lb",
            f"${price} per lb → ${cost} per usable lb",
            "USDA average. Test your own product.",
        ])

        sample = re.search(r"Sample test\. Start with (\d+) lb and finish with (\d+) lb usable\. "
                           r"\*\*(\d+) ÷ (\d+) = (\d+)%\.\*\*", readme)
        self.assertIsNotNone(sample)
        purchased, usable, numerator, denominator, percent = map(Decimal, sample.groups())
        self.assertEqual((numerator, denominator), (usable, purchased))
        self.assertEqual(usable / purchased * 100, percent)
        self.assertEqual(
            re.findall(r"\$?\d+(?:\.\d+)?%?", readme),
            [f"{avocado}%", str(need), str(buy), f"${price}", f"${cost}", str(len(rows)),
             f"{carrot}%", str(need), str(broccoli_buy), f"${price}", f"${onion_cost}",
             *sample.groups()[:4], f"{percent}%"],
        )

    def test_svg_contains_only_local_shapes_and_text(self):
        source = SVG.read_text(encoding="utf-8")
        self.assertNotIn("<!", source)
        self.assertNotIn("<?", source)
        svg = ET.fromstring(source)
        self.assertEqual(svg.tag, NS + "svg")
        self.assertEqual((svg.get("width"), svg.get("height"), svg.get("viewBox")),
                         ("800", "420", "0 0 800 420"))
        attributes = {
            "svg": {"width", "height", "viewBox", "role", "aria-labelledby"},
            "title": {"id"},
            "rect": {"x", "y", "width", "height", "rx", "fill"},
            "g": {"font-family", "font-size", "font-weight", "fill"},
            "text": {"x", "y", "font-size", "font-weight", "fill"},
            "path": {"d", "stroke"},
        }
        for node in svg.iter():
            self.assertTrue(node.tag.startswith(NS))
            self.assertLessEqual(set(node.attrib), attributes[node.tag.removeprefix(NS)])
            for value in node.attrib.values():
                self.assertNotRegex(value, r"(?i)url\s*\(|://")
            if "font-family" in node.attrib:
                self.assertEqual(node.get("font-family"), "sans-serif")
