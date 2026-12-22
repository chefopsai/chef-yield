import csv
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))
import update_usda
NOTICE = "USDA average. Test your own product and save it with add."
AVOCADO = "Avocados, fresh"
WHOLE = "All sizes, Whole to ready-to-serve raw avocado"


class USDAIntegrationTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.folder = Path(workspace.name)
        for name in ("yield_tool.py", "yields.csv", "usda_yields.csv"):
            shutil.copyfile(SKILL / name, self.folder / name)
        self.chef_file = self.folder / "yields.csv"
        self.usda_file = self.folder / "usda_yields.csv"

    def run_tool(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "yield_tool.py", *args], cwd=self.folder,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stdout if success else result.stderr

    def avocado_id(self):
        found = self.run_tool("find", "avocado")
        line = next(line for line in found.splitlines() if f"| {WHOLE} |" in line)
        identifier = line.split()[0]
        self.assertRegex(identifier, r"^u-[0-9a-f]+$")
        return identifier

    def test_readme_examples(self):
        readme = (SKILL / "README.md").read_text(encoding="utf-8")
        examples = [line for line in readme.splitlines() if line.startswith("| “")]
        identifier = self.avocado_id()
        price = re.search(r"\$(\d+\.\d+) per purchased pound", examples[3])[1]
        need = re.search(r"for (\d+) lb usable", examples[2])[1]
        cases = (
            (("find", "avocado"), ["67%", "69%", "59%"]),
            (("lookup", "--id", identifier), ["67%"]),
            (("buy", "--id", identifier, "--need", need), ["14.93"]),
            (("cost", "--id", identifier, "--price", "$" + price), ["$5.97"]),
            (("find", "fresh green onion"), ["37%", "83%"]),
            (("lookup", "--item", "Carrots, fresh",
              "--prep", "Without tops to trimmed, peeled carrots"), ["83%"]),
        )
        self.assertEqual(len(examples), len(cases))
        for example, (args, expected) in zip(examples, cases):
            with self.subTest(command=args):
                answer = example.split("|")[2]
                output = self.run_tool(*args)
                self.assertEqual(re.findall(r"\$?\d+(?:\.\d+)?%?", answer), expected)
                for value in expected:
                    self.assertIn(value, output)
                self.assertIn("Source: USDA Food Buying Guide", output)
                self.assertTrue(output.endswith(NOTICE + "\n"))
        self.assertEqual(self.run_tool("find", "fresh green onion").count("u-"), 2)
        self.assertIn("cooked weights above 100%", readme)
        rows, _ = update_usda.to_yields(
            [("Kale", "Whole", "1 lb AP = 1.01 lb cooked kale"),
             ("Kale", "Whole", "1 lb AP = 1.00 lb cooked kale")],
            "Vegetables", "2026-01-01",
        )
        self.assertEqual([row["yield_percent"] for row in rows], ["100"])

    def test_find_groups_diced_tomato_spacing_variants_only_at_equal_yields(self):
        query = ("find", "fresh diced ready-to-use tomatoes")
        self.assertEqual(self.run_tool(*query).count("| 100% |"), 1)

        original = self.usda_file.read_text(encoding="utf-8")
        self.usda_file.write_text(original.replace(
            "or - cook tomatoes\",100,", "or - cook tomatoes\",99,"
        ), encoding="utf-8")
        results = self.run_tool(*query)
        self.assertEqual(results.count("| 100% |"), 1)
        self.assertEqual(results.count("| 99% |"), 1)

        self.usda_file.write_text(original, encoding="utf-8")
        self.run_tool("add", "--item", "Tomatoes, fresh", "--prep",
                      "Diced, Ready-to-use to ready-to-serve or -cook tomatoes",
                      "--yield", "100", "--source", "Kitchen test")
        results = self.run_tool(*query)
        self.assertEqual(results.count("| 100% |"), 1)
        self.assertIn("Source: chef: Kitchen test", results)

    def test_search_limits_and_suggestions(self):
        capped = self.run_tool("find", "vEGeTables")
        rows = update_usda.load(self.usda_file)
        displayed = {
            ("".join(row["item"].split()), "".join(row["prep"].split()), row["yield_percent"])
            for row in rows
            if row["group"] == "Vegetables" or "vegetables" in row["prep"].lower()
            or "vegetables" in row["item"].lower()
        }
        self.assertEqual(capped.count("\nu-") + capped.startswith("u-"), 25)
        self.assertIn(f"{len(displayed) - 25} more, add a word to narrow it", capped)
        self.assertEqual(self.run_tool("find", "raw GREEN onion"),
                         self.run_tool("find", "onion GREEN raw"))
        self.assertEqual(self.run_tool("find", "zzzzzz"), "not on file\n")
        close = self.run_tool("lookup", "--item", "Carrots, fresh", "--prep", "peeled")
        self.assertEqual(close.count("\nu-"), 8)
        self.assertIn(WHOLE, self.run_tool("lookup", "--item", "avocdo"))
        for args in (("lookup",), ("buy", "--need", "10"), ("cost", "--price", "$4.00")):
            output = self.run_tool(*args, "--item", "avocado", "--prep", "unknown prep")
            self.assertTrue(output.startswith("not on file\nClosest on file\n"))
            self.assertIn(WHOLE, output)
            self.assertLessEqual(output.count("\nu-"), 8)
            self.assertNotIn("Buy:", output)
            self.assertNotIn("Cost:", output)
            self.assertTrue(output.endswith(NOTICE + "\n"))

    def test_chef_override_and_same_day_replacement(self):
        self.assertEqual(self.chef_file.read_text(), "item,prep,yield_percent,source,date\n")
        reference = self.usda_file.read_bytes()
        identifier = self.avocado_id()
        args = ("add", "--item", AVOCADO, "--prep", WHOLE, "--date", "2025-02-03")
        error = self.run_tool(*args, "--yield", "62.5%", "--source", " ", success=False)
        self.assertIn("Source must be non-blank", error)
        self.run_tool(*args, "--yield", "62.5%", "--source", "Trim test")
        original = self.chef_file.read_bytes()
        error = self.run_tool(*args, "--yield", "64", "--source", "Correction", success=False)
        self.assertIn("--replace", error)
        self.assertEqual(self.chef_file.read_bytes(), original)
        self.assertEqual(self.avocado_id(), identifier)
        self.assertIn("Yield: 62.5%", self.run_tool("lookup", "--id", identifier))
        # A date formatted by a spreadsheet must still count as the same day.
        self.chef_file.write_bytes(original.replace(b"2025-02-03", b"2/3/2025"))
        self.run_tool(*args, "--yield", "64", "--source", "Correction", "--replace")
        with self.chef_file.open(newline="", encoding="utf-8") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 1)
        output = self.run_tool("cost", "--id", identifier, "--price", "$4.00")
        self.assertIn("Source: chef: Correction", output)
        self.assertIn("Cost: $6.25 per usable lb", output)
        self.assertNotIn(NOTICE, output)
        self.assertEqual(self.usda_file.read_bytes(), reference)

    def test_update_leaves_chef_file_untouched(self):
        self.run_tool("add", "--item", AVOCADO, "--prep", WHOLE,
                      "--yield", "62.5%", "--source", "Trim test")
        chef_bytes = self.chef_file.read_bytes()
        reference = self.usda_file.read_bytes()
        rows = update_usda.load(self.usda_file)
        row = next(row for row in rows if row["item"] == AVOCADO and row["prep"] == WHOLE)
        row.update(yield_percent="68", usda_says=row["usda_says"].replace("0.67", "0.68"))
        with patch.object(update_usda, "OUT", self.usda_file), \
             patch.object(update_usda, "build", return_value=(rows, [])) as build, \
             patch.object(update_usda, "fetch", side_effect=AssertionError("Network access")), \
             patch.dict(sys.modules, {"pdfplumber": object()}), redirect_stdout(io.StringIO()):
            local = ["--from", str(self.folder)]
            self.assertEqual(update_usda.main(["--check", *local]), 0)
            self.assertEqual(self.usda_file.read_bytes(), reference)
            self.assertEqual(self.chef_file.read_bytes(), chef_bytes)
            self.assertEqual(update_usda.main(local), 0)
            self.assertNotEqual(self.usda_file.read_bytes(), reference)
            self.assertEqual(self.chef_file.read_bytes(), chef_bytes)
            updated = self.usda_file.read_bytes()
            build.return_value = ([], [])
            self.assertEqual(update_usda.main(local), 1)
            self.assertEqual(self.usda_file.read_bytes(), updated)
            self.assertEqual(self.chef_file.read_bytes(), chef_bytes)
