import csv
import io
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "yield_tool.py"
HEADER = "item,prep,yield_percent,source,date\n"
PREP = "whole to skin-off fillet"
REFERENCE = f"Testfish,{PREP},80,Reference card,2025-02-03\n"


class YieldToolTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.directory = Path(workspace.name)
        self.script = self.directory / SCRIPT.name
        self.csv = self.directory / "yields.csv"
        shutil.copyfile(SCRIPT, self.script)
        self.usda = self.directory / "usda_yields.csv"
        self.usda_header = HEADER.rstrip() + ",group,usda_says\n"
        self.usda.write_text(self.usda_header, encoding="utf-8")
        self.write_csv(REFERENCE)

    def write_csv(self, rows):
        self.csv.write_text(HEADER + rows, encoding="utf-8")

    def run_tool(self, command="lookup", item="Testfish", prep=PREP, *options):
        args = [sys.executable, str(self.script), command, "--item", item]
        if prep is not None:
            args.extend(["--prep", prep])
        return subprocess.run(args + list(options), capture_output=True, text=True)

    def test_lookup_reads_spreadsheet_format_and_ignores_case_and_extra_spaces(self):
        self.csv.write_text(
            "\n" + HEADER + "\n"
            f"Testfish,{PREP},80%,Reference card,2/3/2025\n",
            encoding="utf-8-sig",
        )
        result = self.run_tool(item="  TESTFISH  ", prep=" Whole  TO Skin-OFF  Fillet ")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Yield: 80%\nSource: Reference card\nDate: 2025-02-03\n")

    def test_unknown_items_have_no_digits(self):
        for item in ("Unknown 123", "Completely absent"):
            with self.subTest(item=item):
                result = self.run_tool(item=item)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "not on file\n")

    def test_listing_preps_for_an_existing_item(self):
        self.write_csv(REFERENCE + "Testfish,whole to steak,90,Reference card,2025-02-03\n")
        result = self.run_tool(prep=None)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("not on file", result.stdout)
        self.assertTrue(result.stdout.startswith("Preps on file\n"))
        self.assertIn(f"| {PREP} | 80%", result.stdout)
        self.assertIn("| whole to steak | 90%", result.stdout)

    def test_math_uses_filed_yield_and_source(self):
        cases = [
            ("buy", "--need", "10", "Buy: 12.50 (same weight unit as need)"),
            ("buy", "--need", "10.001", "Buy: 12.51 (same weight unit as need)"),
            ("cost", "--price", "4.00", "Cost: $5.00 per usable lb"),
            ("cost", "--price", "4.004", "Cost: $5.01 per usable lb"),
            ("cost", "--price", "0", "Cost: $0.00 per usable lb"),
        ]
        for command, option, amount, expected in cases:
            with self.subTest(command=command, amount=amount):
                result = self.run_tool(command, "Testfish", PREP, option, amount)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout,
                    f"Yield: 80%\nSource: Reference card\nDate: 2025-02-03\n{expected}\n",
                )

    def test_math_gives_no_number_without_matching_prep(self):
        for command, option in (("buy", "--need"), ("cost", "--price")):
            with self.subTest(command=command):
                result = self.run_tool(command, "Testfish", "whole to steak", option, "10")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.startswith("not on file\nClosest on file\n"))
                self.assertIn(f"| {PREP} | 80%", result.stdout)
                self.assertNotIn("Buy:", result.stdout)
                self.assertNotIn("Cost:", result.stdout)

    def test_newest_chef_row_beats_newer_reference(self):
        self.usda.write_text(
            self.usda_header + REFERENCE.rstrip() + ",Seafood,Fixture\n", encoding="utf-8",
        )
        self.write_csv(
            f"Testfish,{PREP},75,chef kitchen trial,1/4/2025\n"
            + f"Testfish,{PREP},70,chef earlier trial,12/31/2024\n"
        )
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Yield: 75%\nSource: chef kitchen trial\nDate: 2025-01-04\n")

    def test_newest_reference_wins_and_equal_yields_on_same_date_agree(self):
        self.write_csv(
            REFERENCE
            + f"Testfish,{PREP},91.0,Latest card,2025-03-01\n"
            + f"Testfish,{PREP},91%,Latest card,3/1/2025\n"
        )
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Yield: 91%\nSource: Latest card\nDate: 2025-03-01\n")

    def test_conflicting_newest_rows_stop_math(self):
        self.write_csv(REFERENCE + f"Testfish,{PREP},90,Another reference,2/3/2025\n")
        result = self.run_tool("buy", "Testfish", PREP, "--need", "10")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("conflicting yields", result.stderr.lower())
        self.assertNotRegex(result.stderr, r"\d")

    def test_invalid_matching_rows_report_csv_record_and_stop(self):
        for percent, date, field in [
            ("", "2025-01-01", "yield percent"),
            ("abc", "2025-01-01", "yield percent"),
            ("NaN", "2025-01-01", "yield percent"),
            ("0", "2025-01-01", "yield percent"),
            ("-1", "2025-01-01", "yield percent"),
            ("101", "2025-01-01", "yield percent"),
            ("80", "2/30/2025", "date"),
        ]:
            with self.subTest(percent=percent, date=date):
                self.write_csv(
                    f'Testfish,{PREP},75,"chef trial\nsecond line",2025-02-03\n'
                    f"\nTestfish,{PREP},{percent},Reference,{date}\n"
                )
                result = self.run_tool()
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("Row 4", result.stderr)
                self.assertIn(field, result.stderr)

    def test_invalid_unrelated_rows_do_not_prevent_lookup(self):
        self.write_csv(REFERENCE + "Testfish,whole to steak,,Reference,unknown\n")
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Yield: 80%", result.stdout)

    def test_invalid_need_and_price(self):
        for command, option, values in (
            ("buy", "--need", ("0", "-1", "abc", "Infinity")),
            ("cost", "--price", ("-1", "abc", "NaN")),
        ):
            for value in values:
                with self.subTest(command=command, value=value):
                    result = self.run_tool(command, "Testfish", PREP, option, value)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(option[2:].capitalize() + " must be a number", result.stderr)

    def test_missing_file_and_columns_are_reported(self):
        self.csv.unlink()
        missing_file = self.run_tool()
        self.assertNotEqual(missing_file.returncode, 0)
        self.assertIn("Missing yields.csv", missing_file.stderr)
        self.csv.write_text("item,prep,yield_percent\n", encoding="utf-8")
        missing_columns = self.run_tool()
        self.assertNotEqual(missing_columns.returncode, 0)
        self.assertIn("Missing columns in yields.csv: source, date", missing_columns.stderr)

    def test_sample_results_always_warn(self):
        self.write_csv(f"Testfish,{PREP},80,SAMPLE fixture,2025-02-03\n")
        for command, options in (
            ("lookup", ()),
            ("buy", ("--need", "10")),
            ("cost", ("--price", "4")),
        ):
            with self.subTest(command=command):
                result = self.run_tool(command, "Testfish", PREP, *options)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("made up and must not be used for costing or ordering", result.stdout)

    def test_add_keeps_reference_and_older_chef_rows(self):
        for percent, source, tested_on in (
            ("77", "Earlier trial", "2025-04-01"),
            ("78", "chef: Latest trial", "2025-04-02"),
        ):
            result = self.run_tool(
                "add", "Testfish", PREP, "--yield", percent, "--source", source,
                "--date", tested_on,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Yield: 78%\nSource: chef: Latest trial\nDate: 2025-04-02\n")
        self.assertEqual(
            self.csv.read_text(encoding="utf-8"),
            HEADER + REFERENCE
            + f"Testfish,{PREP},77,chef: Earlier trial,2025-04-01\n"
            + f"Testfish,{PREP},78,chef: Latest trial,2025-04-02\n",
        )

    def test_add_missing_item_quotes_and_protects_text(self):
        original = ("\ufeff" + HEADER + REFERENCE.rstrip("\n")).encode("utf-8")
        self.csv.write_bytes(original)
        item = "=Testfish, small"
        prep = "+whole\nto fillet"
        result = self.run_tool("add", item, prep, "--yield", "100", "--source", "@Kitchen, trial")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.csv.read_bytes().startswith(original))
        with self.csv.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file))
        self.assertEqual(len(rows), 3)
        self.assertEqual(
            rows[-1], ["'" + item, "'" + prep, "100", "chef: @Kitchen, trial", date.today().isoformat()]
        )
        paste_row = result.stdout.split("CSV row:\n", 1)[1]
        self.assertEqual(list(csv.reader(io.StringIO(paste_row))), [rows[-1]])

        result = self.run_tool(item=item, prep=prep)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Yield: 100%\nSource: chef: @Kitchen, trial\n", result.stdout)

    def test_invalid_add_leaves_file_byte_for_byte_unchanged(self):
        original = self.csv.read_bytes()
        for item, prep, percent, tested_on in (
            (" ", PREP, "78", "2025-03-01"),
            ("Testfish", "\t ", "78", "2025-03-01"),
            ("Testfish", PREP, "78", "2025-02-30"),
            ("Testfish", PREP, "78", "3/1/2025"),
            *(("Testfish", PREP, value, "2025-03-01")
              for value in ("0", "-1", "100.1", "NaN", "Infinity", "abc")),
        ):
            with self.subTest(item=item, prep=prep, percent=percent, date=tested_on):
                result = self.run_tool(
                    "add", item, prep, "--yield", percent, "--source", "Trial", "--date", tested_on,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.csv.read_bytes(), original)

    def test_add_reports_when_file_cannot_be_replaced(self):
        original = self.csv.read_bytes()
        args = [
            str(self.script), "add", "--item", "Testfish", "--prep", PREP,
            "--yield", "78", "--source", "Trial",
        ]
        with patch.object(sys, "argv", args), patch("sys.stderr", new_callable=io.StringIO) as stderr:
            with patch.object(Path, "replace", side_effect=PermissionError("File in use")):
                with self.assertRaises(SystemExit) as exit_status:
                    runpy.run_path(str(self.script), run_name="__main__")
        self.assertEqual(exit_status.exception.code, 1)
        self.assertIn("Yield was not saved", stderr.getvalue())
        self.assertEqual(self.csv.read_bytes(), original)
        self.assertFalse((self.directory / ".yields.csv.pending").exists())

    def test_skill_frontmatter(self):
        skill_dir = SCRIPT.parent
        shutil.copyfile(skill_dir / "yields.csv", self.csv)
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
        self.assertIsNotNone(frontmatter)
        self.assertRegex(frontmatter[1], r"(?m)^name: chef-yield$")
        description = re.search(r"(?m)^description: (.+)$", frontmatter[1])
        self.assertIsNotNone(description)
        for phrase in ("yield", "trim", "how much to buy", "cost per usable pound"):
            self.assertIn(phrase, description[1])
