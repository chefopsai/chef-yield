import csv
from html.parser import HTMLParser
import json
import re
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.reading_usda = False
        self.usda = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        self.reading_usda = tag == "script" and attrs.get("id") == "usda-data"

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_usda = False

    def handle_data(self, data):
        if self.reading_usda:
            self.usda += data


class TestWebBuild(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "web" / "chef-yield.html").read_text(encoding="utf-8")
        self.page = PageParser()
        self.page.feed(self.html)

    def test_built_page_matches_current_sources_and_every_usda_row(self):
        build = runpy.run_path(str(ROOT / "web" / "build_page.py"))["build"]
        self.assertEqual(self.html, build())
        with (ROOT / "chef-yield" / "usda_yields.csv").open(encoding="utf-8-sig", newline="") as source:
            self.assertEqual(json.loads(self.page.usda), list(csv.DictReader(source)))

    def test_built_page_has_no_external_request_dependencies(self):
        allowed_links = [
            "https://chefopsai.com/",
            "https://chefopsai.com/",
            "https://github.com/chefopsai/chef-yield",
            "https://foodbuyingguide.fns.usda.gov/",
        ]
        links = []
        icons = []
        for tag, attrs in self.page.elements:
            self.assertTrue({"src", "srcset", "action", "ping", "poster", "data", "formaction"}.isdisjoint(attrs))
            self.assertNotIn(tag, {"iframe", "object", "embed", "base"})
            self.assertNotEqual(attrs.get("http-equiv", "").lower(), "refresh")
            if tag == "link":
                self.assertEqual(set(attrs), {"rel", "href"})
                self.assertEqual(attrs["rel"], "icon")
                self.assertRegex(attrs["href"], r"^data:image/svg\+xml,")
                icons.append(attrs["href"])
                continue
            if "href" in attrs:
                self.assertEqual(tag, "a")
                links.append(attrs["href"])
        self.assertEqual(len(icons), 1)
        self.assertEqual(links, allowed_links)
        outside_fonts = re.sub(r"\burl\(data:font/woff2;base64,[A-Za-z0-9+/=]+\)", "", self.html)
        self.assertEqual(self.html.count("url(data:font/woff2;base64,"), 2)
        self.assertNotRegex(outside_fonts, r"(?i)(?:@import\b|\burl\s*\(|\bfetch\s*\(|\bXMLHttpRequest\b)")
        policies = [attrs["content"] for tag, attrs in self.page.elements if tag == "meta"
                    and attrs.get("http-equiv") == "Content-Security-Policy"]
        self.assertEqual(len(policies), 1)
        self.assertIn("default-src 'none'", policies[0].split("; "))
        self.assertIn("img-src data:", policies[0].split("; "))
        self.assertIn("font-src data:", policies[0].split("; "))
        self.assertIn("form-action 'none'", policies[0].split("; "))

    def test_pages_files_match_offline_calculator(self):
        self.assertEqual((ROOT / "docs" / ".nojekyll").read_bytes(), b"")
        self.assertEqual((ROOT / "docs" / "index.html").read_bytes(),
                         (ROOT / "web" / "chef-yield.html").read_bytes())

    def test_page_controls_are_only_for_lookup_and_calculation(self):
        controls = [(tag, attrs.get("id")) for tag, attrs in self.page.elements
                    if tag in {"input", "select", "button", "nav", "form", "textarea"}]
        self.assertEqual(controls, [
            ("input", "query"), ("input", "need"), ("select", "weight-unit"),
            ("input", "price"), ("select", "price-unit"), ("button", "back-results"),
        ])
        self.assertNotRegex(self.html, r"(?i)\b(?:localStorage|sessionStorage|indexedDB|cookieStore)\b")

    def test_page_script_does_not_put_input_into_html(self):
        template = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
        self.assertNotRegex(template, r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|srcdoc)\b|\bdocument\.write\s*\(")
