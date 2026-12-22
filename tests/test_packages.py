import csv
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from packages import build_packages


SKILL = build_packages.SKILL
DIST = build_packages.PACKAGES / "dist"
ZIP_LAYOUTS = {
    "chef-yield-skill.zip": "chef-yield/",
    "chef-yield-skill-flat.zip": "",
}
CHAT = "chef-yield-any-chat.md"


class TestPackages(unittest.TestCase):
    def test_zip_layout_frontmatter_and_files(self):
        license_path = SKILL.parent / "LICENSE"
        self.assertIn("Copyright (c) 2026 ChefOps AI", license_path.read_text(encoding="utf-8"))
        expected = ["LICENSE", "README.md", "SKILL.md", "update_usda.py", "usda_yields.csv",
                    "yield_tool.py", "yields.csv"]
        for name, prefix in ZIP_LAYOUTS.items():
            with self.subTest(package=name), ZipFile(DIST / name) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.namelist(), [prefix + name for name in expected])
                for filename in expected:
                    source = license_path if filename == "LICENSE" else SKILL / filename
                    self.assertEqual(archive.read(prefix + filename),
                                     source.read_bytes())
                opening, frontmatter, _ = archive.read(prefix + "SKILL.md").decode().split(
                    "---\n", 2
                )
                self.assertEqual(opening, "")
                title, description = frontmatter.splitlines()
                self.assertEqual(title, "name: chef-yield")
                self.assertTrue(description.startswith("description: "))
                self.assertTrue(0 < len(description.removeprefix("description: ")) < 1024)

    def test_shipped_readme_local_links_resolve_inside_each_zip(self):
        for name, prefix in ZIP_LAYOUTS.items():
            with self.subTest(package=name), TemporaryDirectory() as temp:
                extracted = Path(temp)
                with ZipFile(DIST / name) as archive:
                    archive.extractall(extracted)
                folder = extracted / prefix
                readme = (folder / "README.md").read_text(encoding="utf-8")
                for link in re.findall(r"\]\(([^)]+)\)", readme):
                    target = urlsplit(link.strip("<>"))
                    if target.scheme or target.netloc or not target.path:
                        continue
                    path = (folder / unquote(target.path)).resolve()
                    self.assertTrue(path.is_relative_to(folder.resolve()) and path.exists(), link)

    def test_file_filter(self):
        with TemporaryDirectory() as temp:
            skill = Path(temp) / "chef-yield"
            shutil.copytree(SKILL, skill)
            excluded = ("nested/tests/sample.csv", "__pycache__/sample.py", "sample.zip",
                        "sample.html", "nested/sample.json", "NOTICE", "nested/LICENSE")
            for name in excluded:
                path = skill / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            (skill / "nested" / "notes.md").touch()
            with patch.object(build_packages, "SKILL", skill):
                files = build_packages.skill_files()
            self.assertIn("nested/notes.md", files)
            self.assertTrue(set(excluded).isdisjoint(files))

    def test_any_chat_contains_shared_instructions_and_every_usda_row(self):
        chat = (DIST / CHAT).read_bytes()
        self.assertLess(len(chat), 100_000)
        instructions, tables = chat.decode("utf-8").split("\n## My own yields\n", 1)
        personal, reference = tables.split("\n## USDA yields\n", 1)
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(skill.split("\n## Without Python\n", 1)[1].strip(), instructions)
        self.assertIn("```csv\nitem,prep,yield_percent,source,date\n```", personal)
        actual = []
        for block in reference.split("\n```text\n")[1:]:
            table, _ = block.split("\n```", 1)
            header, *rows = table.splitlines()
            self.assertEqual(header, "item | prep | percent")
            actual.extend(tuple(row.split(" | ")) for row in rows)
        with (SKILL / "usda_yields.csv").open(encoding="utf-8-sig", newline="") as file:
            expected = [(row["item"], row["prep"], row["yield_percent"])
                        for row in csv.DictReader(file)]
        self.assertEqual(actual, expected)

    def test_two_builds_match_shipped_files(self):
        with TemporaryDirectory() as temp:
            first = Path(temp) / "first"
            second = Path(temp) / "second"
            build_packages.build(first)
            build_packages.build(second)
            expected = set(ZIP_LAYOUTS) | {CHAT}
            for folder in (first, second, DIST):
                self.assertEqual({path.name for path in folder.iterdir()}, expected)
            for name in expected:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
                self.assertEqual((first / name).read_bytes(), (DIST / name).read_bytes())

    def test_documented_no_python_math_matches_cli_for_five_usda_rows(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        fallback = skill.split("\n## Without Python\n", 1)[1]
        self.assertIn("Buy = needed ÷ (percent ÷ 100). Round up to two decimals.", fallback)
        self.assertIn("Cost = price ÷ (percent ÷ 100). Round to the nearest cent, "
                      "with half a cent rounded up.", fallback)
        cases = [
            ("Avocados, fresh", "All sizes, Whole to ready-to-serve raw avocado", "10", "4"),
            ("Onions, green, fresh", "Whole to ready-to-serve raw onions without tops",
             "1", "1.29"),
            ("Carrots, fresh", "Without tops to trimmed, peeled carrots", "2.5", "0"),
            ("Bananas, fresh", "100-120 count, Regular, Whole to peeled, 1/2-inch slices of bananas",
             "1", "2"),
            ("Bananas, dried", "Slices, 100% dried fruit only to ready-to-serve dried bananas",
             "1.01", "2.99"),
        ]
        with (SKILL / "usda_yields.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = {(row["item"], row["prep"]): row for row in csv.DictReader(file)}
        cent = Decimal("0.01")
        for item, prep, need, price in cases:
            with self.subTest(item=item, prep=prep):
                ratio = Decimal(rows[item, prep]["yield_percent"]) / 100
                buy = (Decimal(need) / ratio).quantize(cent, rounding=ROUND_CEILING)
                cost = (Decimal(price) / ratio).quantize(cent, rounding=ROUND_HALF_UP)
                for command, flag, value, label, result in (
                    ("buy", "--need", need, "Buy", f"{buy:.2f} (same weight unit as need)"),
                    ("cost", "--price", price, "Cost", f"${cost:.2f} per usable lb"),
                ):
                    output = subprocess.check_output(
                        [sys.executable, str(SKILL / "yield_tool.py"), command,
                         "--item", item, "--prep", prep, flag, value], text=True
                    )
                    self.assertIn(f"{label}: {result}", output.splitlines())
