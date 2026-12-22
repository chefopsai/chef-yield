import csv
from html.parser import HTMLParser
import json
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
        allowed_link = "https://foodbuyingguide.fns.usda.gov/"
        links = []
        for tag, attrs in self.page.elements:
            self.assertTrue({"src", "srcset", "action", "ping", "poster", "data", "formaction"}.isdisjoint(attrs))
            self.assertNotIn(tag, {"link", "iframe", "object", "embed", "base"})
            self.assertNotEqual(attrs.get("http-equiv", "").lower(), "refresh")
            if "href" in attrs:
                self.assertEqual(tag, "a")
                links.append(attrs["href"])
        self.assertEqual(links, [allowed_link])
        self.assertNotRegex(self.html, r"(?i)(?:@import\b|\burl\s*\(|\bfetch\s*\(|\bXMLHttpRequest\b)")
        policies = [attrs["content"] for tag, attrs in self.page.elements if tag == "meta"
                    and attrs.get("http-equiv") == "Content-Security-Policy"]
        self.assertEqual(len(policies), 1)
        self.assertIn("default-src 'none'", policies[0].split("; "))
        self.assertIn("form-action 'none'", policies[0].split("; "))

    def test_page_script_does_not_put_input_into_html(self):
        template = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
        self.assertNotRegex(template, r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|srcdoc)\b|\bdocument\.write\s*\(")
