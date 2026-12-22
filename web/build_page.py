"""Build the offline Chef Yield page using the checked-in USDA CSV."""

import csv
import json
from datetime import date
from pathlib import Path
import re


WEB = Path(__file__).resolve().parent
USDA = WEB.parent / "chef-yield" / "usda_yields.csv"
COLUMNS = {"item", "prep", "yield_percent", "source", "date", "group", "usda_says"}


def build():
    with USDA.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if not reader.fieldnames or set(reader.fieldnames) != COLUMNS:
            raise ValueError("Unexpected USDA CSV columns.")
        rows = list(reader)
    for number, row in enumerate(rows, start=2):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"USDA CSV row {number} has the wrong number of columns.")
    file_date = max(date.fromisoformat(row["date"]) for row in rows).isoformat()
    data = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    replacements = {
        "USDA_ROWS": data,
        "USDA_DATE": file_date,
        "USDA_COUNT": str(len(rows)),
        "FONTS": (WEB / "fonts.css").read_text(encoding="utf-8").rstrip(),
        "APP_JS": (WEB / "app.js").read_text(encoding="utf-8").rstrip(),
    }
    template = (WEB / "template.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda match: replacements[match[1]], template)


if __name__ == "__main__":
    page = build().encode("utf-8")
    (WEB / "chef-yield.html").write_bytes(page)
    (WEB.parent / "docs" / "index.html").write_bytes(page)
