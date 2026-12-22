import argparse
import csv
import hashlib
import io
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from pathlib import Path


YIELDS_FILE = Path(__file__).with_name("yields.csv")
USDA_FILE = Path(__file__).with_name("usda_yields.csv")
USDA_NOTICE = "USDA average. Test your own product and save it with add."
COLUMNS = ("item", "prep", "yield_percent", "source", "date")
FORMULA_PREFIXES = ("=", "+", "-", "@")


class YieldError(Exception):
    pass


@dataclass(frozen=True)
class FiledYield:
    percent: Decimal
    source: str
    tested_on: date


def match_key(value):
    return " ".join(value.casefold().split())


def spreadsheet_text(value):
    # Escape existing apostrophes too so a literal leading apostrophe survives lookup.
    return "'" + value if value.lstrip("'").startswith(FORMULA_PREFIXES) else value


def filed_text(value):
    if value.startswith("'") and value.lstrip("'").startswith(FORMULA_PREFIXES):
        return value[1:]
    return value


def numbered_records(file):
    row_number = 1
    try:
        for row in csv.reader(file, strict=True):
            yield row_number, row
            row_number += 1
    except csv.Error as error:
        raise YieldError(f"Could not read CSV at row {row_number}: {error}") from None


def read_columns(records, filename="yields.csv", required=COLUMNS):
    header = next((row for _, row in records if any(cell.strip() for cell in row)), [])
    columns = [name.strip() for name in header]
    missing = [name for name in required if name not in columns]
    if missing:
        raise YieldError(f"Missing columns in {filename}: " + ", ".join(missing))
    return columns


def read_decimal(value):
    if "_" in value:
        raise ValueError
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError from None
    if not number.is_finite():
        raise ValueError
    return number


def parse_yield(record, row_number):
    try:
        percent = read_decimal(record["yield_percent"].strip().removesuffix("%").strip())
        if not 0 < percent <= 100:
            raise ValueError
    except ValueError:
        raise YieldError(f"Row {row_number} has an invalid yield percent.") from None

    tested_on = parse_date(record["date"], row_number)
    source = record["source"].strip()
    if not source:
        raise YieldError(f"Row {row_number} has a blank source.")
    return FiledYield(percent, source, tested_on)


def parse_date(value, row_number):
    value = value.strip()
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            return date.fromisoformat(value)
        if re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}", value):
            return datetime.strptime(value, "%m/%d/%Y").date()
    except ValueError:
        pass
    raise YieldError(f"Row {row_number} has an unreadable date.")


def record_key(record):
    return tuple(match_key(filed_text(record.get(field, ""))) for field in ("item", "prep"))


@dataclass
class Entry:
    item: str
    prep: str
    group: str
    is_usda: bool
    rows: list

    @property
    def key(self):
        return match_key(self.item), match_key(self.prep)

    @property
    def id(self):
        digest = hashlib.sha256(repr(self.key).encode("utf-8")).hexdigest()
        return f"u-{digest[:8]}"

    def filed_yield(self):
        matches = []
        for row_number, record, valid_width in self.rows:
            if not valid_width:
                raise YieldError(f"Row {row_number} has the wrong number of columns.")
            matches.append(parse_yield(record, row_number))
        winner = max(matches, key=lambda row: row.tested_on)
        if any(row.tested_on == winner.tested_on and row.percent != winner.percent
               for row in matches):
            raise YieldError("Conflicting yields on the newest date for this item and prep.")
        return winner


def read_entries(path, is_usda):
    entries = {}
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            records = numbered_records(file)
            required = COLUMNS + ("group", "usda_says") if is_usda else COLUMNS
            columns = read_columns(records, path.name, required)
            for row_number, row in records:
                record = dict(zip(columns, row))
                key = record_key(record)
                if not all(key):
                    continue
                entry = entries.setdefault(key, Entry(
                    filed_text(record["item"]).strip(), filed_text(record["prep"]).strip(),
                    record.get("group", "").strip(), is_usda, [],
                ))
                entry.rows.append((row_number, record, len(row) == len(columns)))
    except FileNotFoundError:
        raise YieldError(f"Missing {path.name}. Keep it beside yield_tool.py.") from None
    except (OSError, UnicodeError) as error:
        raise YieldError(f"Could not read {path.name}: {error}") from None
    return entries


def catalog():
    chef = read_entries(YIELDS_FILE, is_usda=False)
    entries = read_entries(USDA_FILE, is_usda=True)
    for key, entry in chef.items():
        if key in entries:
            entry.group = entries[key].group
        entries[key] = entry
    return entries


def words(value):
    return set(re.findall(r"[^\W_]+", value.casefold()))


def word_forms(word):
    forms = {word, word + "s", word + "es"}
    if word.endswith("y"):
        forms.add(word[:-1] + "ies")
    if word.endswith("s"):
        forms.add(word[:-1])
    if word.endswith("es"):
        forms.add(word[:-2])
    if word.endswith("ies"):
        forms.add(word[:-3] + "y")
    return forms


def search(entries, query):
    required = [word_forms(word) for word in words(query)]
    if not required:
        return []
    matches = []
    shown = {}
    for entry in entries:
        available = words(f"{entry.item} {entry.prep} {entry.group}")
        if not all(forms & available for forms in required):
            continue
        try:
            percent = entry.filed_yield().percent
        except YieldError:
            # Keep invalid rows visible to the usual result error handling.
            matches.append(entry)
            continue
        display_key = ("".join(entry.item.split()), "".join(entry.prep.split()), percent)
        if display_key not in shown:
            shown[display_key] = len(matches)
            matches.append(entry)
        elif not entry.is_usda:
            index = shown[display_key]
            if matches[index].is_usda:
                matches[index] = entry
    return matches


def closest(entries, item, prep):
    item_key = match_key(item)
    item_forms = [word_forms(word) for word in words(item)]
    prep_key = match_key(prep or "")
    ranked = []
    for entry in entries:
        name, form = entry.key
        name_words = words(name)
        overlap = sum(bool(forms & name_words) for forms in item_forms)
        similarity = max(SequenceMatcher(None, item_key, candidate).ratio()
                         for candidate in (name, *name_words))
        if name == item_key or overlap or similarity >= 0.65:
            score = (name == item_key, overlap, similarity,
                     SequenceMatcher(None, prep_key, form).ratio())
            ranked.append((score, entry))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [entry for _, entry in ranked[:8]]


def print_entries(entries, *, heading=None, remaining=0, missing=False):
    lines = []
    used_usda = False
    for entry in entries:
        filed = entry.filed_yield()
        item, prep, source = (" ".join(value.split()) for value in
                              (entry.item, entry.prep, filed.source))
        lines.append(f"{entry.id} | {item} | {prep} | {percent_text(filed.percent)}% | Source: {source}")
        used_usda |= entry.is_usda
    if missing or not lines:
        print("not on file")
    if lines and heading:
        print(heading)
    for line in lines:
        print(line)
    if remaining:
        print(f"{remaining} more, add a word to narrow it")
    if used_usda:
        print(USDA_NOTICE)


def percent_text(percent):
    formatted = format(percent, "f")
    return formatted.rstrip("0").rstrip(".") if "." in formatted else formatted


def add_yield(args):
    item = args.item.strip()
    prep = args.prep.strip()
    if not item or not prep:
        raise YieldError("Item and prep must both be non-blank.")
    try:
        percent = read_decimal(args.yield_percent.strip().removesuffix("%").strip())
        if not 0 < percent <= 100:
            raise ValueError
    except ValueError:
        raise YieldError("Yield must be a number greater than 0 and at most 100.") from None

    try:
        if args.date is None:
            tested_on = date.today()
        elif re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", args.date):
            tested_on = date.fromisoformat(args.date)
        else:
            raise ValueError
    except ValueError:
        raise YieldError("Date must be a valid date in YYYY-MM-DD format.") from None

    source = args.source.strip()
    if not source:
        raise YieldError("Source must be non-blank.")
    if not re.match(r"chef(?=[:\s]|$)", source, re.IGNORECASE):
        source = f"chef: {source}"
    record = dict(zip(COLUMNS, (
        spreadsheet_text(item), spreadsheet_text(prep), str(percent),
        source, tested_on.isoformat(),
    )))

    # Stage the save beside the CSV so a failed write leaves the original intact.
    # Exclusive creation also prevents two add commands from staging at once.
    staged_path = YIELDS_FILE.with_name(".yields.csv.pending")
    try:
        staged_file = staged_path.open("xb")
        try:
            with staged_file, YIELDS_FILE.open("r+b") as existing_file:
                existing = existing_file.read()
                decoded = io.StringIO(existing.decode("utf-8-sig"), newline="")
                records = numbered_records(decoded)
                columns = read_columns(records)
                kept = []
                duplicate = False
                saved = Entry(item, prep, "", False, [])
                for row_number, cells in records:
                    current = dict(zip(columns, cells))
                    if record_key(current) == saved.key:
                        if parse_date(current.get("date", ""), row_number) == tested_on:
                            duplicate = True
                            continue
                        saved.rows.append((row_number, current, len(cells) == len(columns)))
                    kept.append(cells)
                if duplicate and not args.replace:
                    raise YieldError("This item, prep and date are on file. Use --replace to correct the yield.")
                # An older correction must also leave this item and prep usable.
                saved.rows.append((len(kept) + 2, record, True))
                saved.filed_yield()
                row = io.StringIO(newline="")
                csv.DictWriter(row, columns).writerow(record)
                if duplicate:
                    rewritten = io.StringIO(newline="")
                    writer = csv.writer(rewritten)
                    writer.writerow(columns)
                    writer.writerows(kept)
                    encoding = "utf-8-sig" if existing.startswith(b"\xef\xbb\xbf") else "utf-8"
                    staged_file.write(rewritten.getvalue().encode(encoding))
                else:
                    staged_file.write(existing)
                    if not existing.endswith((b"\n", b"\r")):
                        staged_file.write(b"\r\n")
                staged_file.write(row.getvalue().encode("utf-8"))
            shutil.copymode(YIELDS_FILE, staged_path)
            staged_path.replace(YIELDS_FILE)
        except BaseException:
            staged_path.unlink(missing_ok=True)
            raise
    except FileExistsError:
        raise YieldError(
            "Yield was not saved. Another save is in progress or .yields.csv.pending remains from an interrupted save."
        ) from None
    except (OSError, UnicodeError, csv.Error, YieldError) as error:
        raise YieldError(f"Yield was not saved. {error}") from None

    print(f"Saved yield: {percent}%")
    print(f"Source: {source}")
    print(f"Date: {tested_on.isoformat()}")
    print("CSV row:")
    print(row.getvalue().removesuffix("\r\n"))


def rounded_result(amount, percent, *, round_up):
    # Compute hundredths exactly before rounding, even near a cent boundary.
    amount_numerator, amount_denominator = amount.as_integer_ratio()
    percent_numerator, percent_denominator = percent.as_integer_ratio()
    denominator = amount_denominator * percent_numerator
    hundredths, remainder = divmod(
        amount_numerator * percent_denominator * 10_000, denominator
    )
    if (round_up and remainder) or (not round_up and remainder * 2 >= denominator):
        hundredths += 1
    whole, cents = divmod(hundredths, 100)
    return f"{whole}.{cents:02d}"


def main():
    parser = argparse.ArgumentParser(description="Look up and save kitchen yields.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("find").add_argument("query")
    for command in ("lookup", "buy", "cost"):
        subparser = commands.add_parser(command)
        selector = subparser.add_mutually_exclusive_group(required=True)
        selector.add_argument("--item")
        selector.add_argument("--id")
        subparser.add_argument("--prep")
        if command == "buy":
            subparser.add_argument("--need", required=True)
        elif command == "cost":
            subparser.add_argument("--price", required=True)

    add = commands.add_parser("add")
    add.add_argument("--item", required=True)
    add.add_argument("--prep", required=True)
    add.add_argument("--yield", dest="yield_percent", required=True)
    add.add_argument("--source", required=True)
    add.add_argument("--date")
    add.add_argument("--replace", action="store_true")

    args = parser.parse_args()
    if getattr(args, "id", None) is not None and args.prep is not None:
        parser.error("--id replaces both --item and --prep")
    try:
        entries = catalog()
        if args.command == "find":
            matches = search(entries.values(), args.query)
            print_entries(matches[:25], remaining=max(0, len(matches) - 25))
            return 0
        if args.command == "add":
            add_yield(args)
            return 0
        if args.command == "buy":
            try:
                amount = read_decimal(args.need)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                raise YieldError("Need must be a number greater than zero.") from None
        elif args.command == "cost":
            try:
                amount = read_decimal(args.price.strip().removeprefix("$").strip())
                if amount < 0:
                    raise ValueError
            except ValueError:
                raise YieldError("Price must be a number of zero or more.") from None

        if args.id is not None:
            matches = [entry for entry in entries.values() if entry.id == args.id.casefold()]
            if len(matches) > 1:
                raise YieldError("This ID matches multiple entries. Select the exact item and prep.")
            if not matches:
                print("not on file")
                return 0
            entry = matches[0]
        else:
            key = match_key(args.item)
            if args.prep is None:
                preps = [entry for entry in entries.values() if entry.key[0] == key]
                if preps:
                    print_entries(preps, heading="Preps on file")
                    return 0
            entry = entries.get((key, match_key(args.prep or "")))
            if entry is None:
                print_entries(closest(entries.values(), args.item, args.prep),
                              heading="Closest on file", missing=True)
                return 0

        filed = entry.filed_yield()
        print(f"Yield: {percent_text(filed.percent)}%")
        print(f"Source: {filed.source}")
        print(f"Date: {filed.tested_on.isoformat()}")
        if args.command == "buy":
            result = rounded_result(amount, filed.percent, round_up=True)
            print(f"Buy: {result} (same weight unit as need)")
        elif args.command == "cost":
            result = rounded_result(amount, filed.percent, round_up=False)
            print(f"Cost: ${result} per usable lb")
        if entry.is_usda:
            print(USDA_NOTICE)
        elif filed.source.upper().startswith("SAMPLE"):
            print("Warning: This number is made up and must not be used for costing or ordering.")
    except YieldError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
