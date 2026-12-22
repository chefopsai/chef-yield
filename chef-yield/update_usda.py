#!/usr/bin/env python3
"""Refresh usda_yields.csv from the USDA Food Buying Guide.

    python3 update_usda.py            download the current tables from USDA, check them, replace usda_yields.csv
    python3 update_usda.py --check    show what would change, change nothing
    python3 update_usda.py --from DIR read tables you already downloaded into DIR

Your own numbers are in yields.csv. This script never opens that file.
Needs the internet and one free add-on:  python3 -m pip install pdfplumber

Every number comes from a line USDA prints, such as "1 lb AP = 0.67 lb ready-to-serve raw avocado" (AP = as purchased).
Lines given in cups or cans, and cooked weights above 100%, are left out. Nothing is estimated.
"""
import argparse, csv, datetime, os, re, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'usda_yields.csv')
SITE = 'https://foodbuyingguide.fns.usda.gov/files/Reports/'
TABLES = {'Vegetables': 'USDA_FBG_Section2_VegetablesYieldTable.pdf', 'Fruits': 'USDA_FBG_Section3_FruitsYieldTable.pdf',
          'Meats and alternates': 'USDA_FBG_Section1_MeatsAndMeatAlternatesYieldTable.pdf'}
FIELDS = ['item', 'prep', 'yield_percent', 'source', 'date', 'group', 'usda_says']
MAX_BYTES = 30_000_000
LINE = re.compile(r'(?<![\d/.-])1 lb\.?(?: (?P<start>AP|as purchased|in pod|in shell|in husk|without tops))?(?P<state>(?: thawed| \([a-z ]+\))?)\s*=\s*(?:about )?'
                  r'(?P<n>\d*\.\d+|\d+) lb\b\.?(?P<cups>\s*\((?:about )?[^()]*\))?\)?\s*(?P<result>[^;\[=]*)')


def tidy(text):
    text = re.sub(r'[\u00b9\u00b2\u00b3\u2070-\u209f\u02d2]+(?:[,\u02d2]?[\u00b9\u00b2\u00b3\u2070-\u209f]+)*', '', text or '')   # footnote marks
    text = text.replace('\u2013', '-').replace('\u2019', "'").replace('\u201d', '"').replace('\u201c', '"').replace('\u00a0', ' ')
    text = re.sub(r'(\w)-\s*\n\s*(?=[A-Za-z])', r'\1-', text)      # "ready-to-\nserve"
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def cell(page, box, bold=None):
    """Text inside a box. bold=True or False keeps only that weight."""
    area = page.crop(box)
    if bold is not None:
        area = area.filter(lambda o: o.get('object_type') != 'char' or ('Bold' in o.get('fontname', '')) == bold)
    return tidy(area.extract_text() or '')


def read_table(path):
    """[(item, form, note)] for every row that has a note. Reads by column position, because USDA leaves some cell borders out."""
    import pdfplumber
    rows, item, form = [], '', ''
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for table in page.find_tables():
                head = next((r for r in table.rows if len(r.cells) == 6 and all(r.cells)), None)
                if not head or not cell(page, head.cells[0]).startswith('1. Food'):
                    raise ValueError(f'page {page.page_number} is not laid out as expected')
                edges = [c[0] for c in head.cells] + [head.cells[5][2]]
                for row in table.rows:
                    top, bottom = row.bbox[1], row.bbox[3]
                    box = lambda n: (edges[n], top, edges[n + 1], bottom)
                    if row is head or not cell(page, box(2)):       # a heading such as "Dark Green Vegetables - BROCCOLI" has no servings
                        continue
                    if cell(page, box(0)):
                        # USDA prints the food in bold and its form under it in regular type
                        item, form = cell(page, box(0), True), cell(page, box(0), False)
                        if not item:
                            item, form = form, ''
                    note = cell(page, box(5))
                    if item and note:
                        rows.append((item, form, note))
    return rows


def to_yields(rows, group, date):
    """(good rows, skipped lines). Two different numbers for the same food, form and result are both skipped: we can't know which applies."""
    found, skipped = {}, []
    for item, form, note in rows:
        for m in LINE.finditer(note):
            n, result = float(m['n']), tidy(m['result'])
            start = tidy(form + (' ' + m['start'] if (m['start'] or '').startswith('in ') else '') + m['state']) or 'as purchased'
            said = tidy(m[0])
            if not result or not 0 < n <= 1:
                skipped.append((item, form, said, 'over 100%' if n > 1 else 'no result named'))
                continue
            found.setdefault((item, f'{start} to {result}'), {}).setdefault(round(n * 100, 1), said)
    good = []
    for (item, prep), numbers in found.items():
        if len(numbers) > 1:
            skipped += [(item, prep, said, 'USDA gives two numbers') for said in numbers.values()]
            continue
        (pct, said), = numbers.items()
        good.append({'item': item, 'prep': prep, 'yield_percent': f'{pct:g}', 'source': 'USDA Food Buying Guide', 'date': date, 'group': group, 'usda_says': said})
    return good, skipped


def fetch(folder):
    for name in TABLES.values():
        request = urllib.request.Request(SITE + name, headers={'User-Agent': 'chef-yield-updater'})
        with urllib.request.urlopen(request, timeout=90) as r:
            data = r.read(MAX_BYTES + 1)
        if not data.startswith(b'%PDF') or len(data) > MAX_BYTES:
            raise ValueError(f'{name} is not the table we expected')
        with open(os.path.join(folder, name), 'wb') as fh:
            fh.write(data)


def load(path):
    try:
        with open(path, newline='', encoding='utf-8-sig') as fh:
            return list(csv.DictReader(fh))
    except FileNotFoundError:
        return []


def compare(old, new):
    key = lambda r: (r['item'], r['prep'])
    a, b = {key(r): r['yield_percent'] for r in old}, {key(r): r['yield_percent'] for r in new}
    return [k for k in b if k not in a], [k for k in a if k not in b], [(k, a[k], b[k]) for k in b if k in a and a[k] != b[k]]


def problems(old, new):
    """Reasons to keep the file we have. USDA could change its layout, and a half-read table must never replace a good one."""
    bad = []
    for group in TABLES:
        if sum(r['group'] == group for r in new) < 40:
            bad.append(f'only {sum(r["group"] == group for r in new)} yields found under {group}')
    if old:
        added, gone, changed = compare(old, new)
        if len(gone) > len(old) * 0.15:
            bad.append(f'{len(gone)} of {len(old)} yields would disappear')
        if len(changed) > len(old) * 0.15:
            bad.append(f'{len(changed)} of {len(old)} yields would change')
    return bad


def write(path, rows):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix='.tmp')
    with os.fdopen(fd, 'w', newline='', encoding='utf-8') as fh:
        out = csv.DictWriter(fh, FIELDS, lineterminator='\n')
        out.writeheader()
        out.writerows(sorted(rows, key=lambda r: (r['group'], r['item'].lower(), r['prep'].lower())))
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def build(folder, date):
    rows, skipped = [], []
    for group, name in TABLES.items():
        good, bad = to_yields(read_table(os.path.join(folder, name)), group, date)
        rows += good
        skipped += bad
    seen, twice = {}, set()
    for r in rows:                                    # some foods, such as beans, are printed in two tables
        first = seen.setdefault((r['item'], r['prep']), r)
        if first['yield_percent'] != r['yield_percent']:
            twice.add((r['item'], r['prep']))
    skipped += [(i, p, '', 'USDA gives two numbers') for i, p in twice]
    return [r for k, r in seen.items() if k not in twice], skipped


def main(argv=None):
    ap = argparse.ArgumentParser(description='Refresh usda_yields.csv from the USDA Food Buying Guide.')
    ap.add_argument('--check', action='store_true', help='show what would change, change nothing')
    ap.add_argument('--from', dest='folder', metavar='DIR', help='read tables already downloaded into DIR')
    ap.add_argument('--skipped', action='store_true', help='also list the lines that were left out and why')
    args = ap.parse_args(argv)
    try:
        import pdfplumber  # noqa: F401
    except ImportError:
        print('This needs one free add-on. Run:  python3 -m pip install pdfplumber')
        return 2
    try:
        with tempfile.TemporaryDirectory() as tmp:
            if not args.folder:
                print('Downloading three tables from USDA...')
                fetch(tmp)
            rows, skipped = build(args.folder or tmp, datetime.date.today().isoformat())
    except (OSError, ValueError) as e:
        print(f'Could not read the USDA tables: {e}\nYour current file is unchanged.')
        return 1
    old = load(OUT)
    bad = problems(old, rows)
    if bad:
        print('Something looks wrong, so your current file is unchanged:\n' + '\n'.join('- ' + b for b in bad))
        return 1
    added, gone, changed = compare(old, rows)
    kept = {(r['item'], r['prep']): r for r in old}
    for r in rows:                                    # the date says when the number was last different, not when we last looked
        k = kept.get((r['item'], r['prep']))
        if k and k['yield_percent'] == r['yield_percent']:
            r['date'] = k['date']
    print(f'{len(rows)} USDA yields. {len(added)} new, {len(changed)} changed, {len(gone)} gone. {len(skipped)} lines left out.')
    for (item, prep), a, b in changed:
        print(f'  {item} | {prep}: {a}% -> {b}%')
    if args.skipped:
        for s in skipped:
            print('  left out: ' + ' | '.join(s))
    if args.check:
        print('Checked only. Nothing was changed.')
    elif added or gone or changed:
        write(OUT, rows)
        print('usda_yields.csv is up to date.')
    else:
        print('Already up to date.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
