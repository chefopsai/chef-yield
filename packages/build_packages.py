"""Build the downloadable Chef Yield packages with the standard library."""

import csv
from itertools import groupby
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PACKAGES = Path(__file__).resolve().parent
SKILL = PACKAGES.parent / "chef-yield"
LICENSE = PACKAGES.parent / "LICENSE"
ALLOWED_SUFFIXES = {".md", ".csv", ".py"}
EXCLUDED_DIRECTORIES = {"tests", "__pycache__"}
ANY_CHAT_LIMIT = 100_000


def skill_files():
    return sorted(
        path.relative_to(SKILL).as_posix()
        for path in SKILL.rglob("*")
        if path.suffix in ALLOWED_SUFFIXES
        and EXCLUDED_DIRECTORIES.isdisjoint(path.relative_to(SKILL).parts)
        and path.is_file()
        and not path.is_symlink()
    )


def write_zip(output, files, prefix):
    with ZipFile(output, "w") as archive:
        for name in files:
            entry = ZipInfo(prefix + name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            source = LICENSE if name == LICENSE.name else SKILL / name
            archive.writestr(entry, source.read_bytes(), compress_type=ZIP_DEFLATED)


def provenance(row):
    return row["source"], row["date"]


def any_chat():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    instructions = skill.split("\n## Without Python\n", 1)[1].strip()
    lines = [
        "# Chef Yield",
        "",
        "Use these instructions with the two tables in this file. Treat **My own yields**",
        "as `yields.csv` and **USDA yields** as `usda_yields.csv`. If you can't read",
        "either table, say so and stop.",
        "",
        "## Without Python",
        "",
        instructions,
        "",
        "## My own yields",
        "",
        "Paste your own CSV rows under the header inside this block.",
        "",
        "```csv",
        "item,prep,yield_percent,source,date",
        "```",
        "",
        "## USDA yields",
        "",
        "Each block uses the source and date immediately above it.",
    ]
    with (SKILL / "usda_yields.csv").open(encoding="utf-8-sig", newline="") as file:
        for (source, date), rows in groupby(csv.DictReader(file), key=provenance):
            lines.extend(("", f"Source: {source}. Date: {date}.", "", "```text",
                          "item | prep | percent"))
            for row in rows:
                fields = [row["item"], row["prep"], row["yield_percent"]]
                if any(set(field) & {"|", "\r", "\n"} for field in fields):
                    raise ValueError("USDA fields must fit on one pipe-delimited line.")
                lines.append(" | ".join(fields))
            lines.append("```")
    content = ("\n".join(lines) + "\n").encode("utf-8")
    if len(content) >= ANY_CHAT_LIMIT:
        raise ValueError("The single-file chat edition must be under 100 KB.")
    return content


def build(output=PACKAGES / "dist"):
    files = [LICENSE.name, *skill_files()]
    chat = any_chat()
    output.mkdir(parents=True, exist_ok=True)
    write_zip(output / "chef-yield-skill.zip", files, "chef-yield/")
    write_zip(output / "chef-yield-skill-flat.zip", files, "")
    (output / "chef-yield-any-chat.md").write_bytes(chat)


if __name__ == "__main__":
    build()
