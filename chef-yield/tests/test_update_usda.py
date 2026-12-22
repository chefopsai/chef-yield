import csv, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import update_usda as u


def row(item, pct, group='Vegetables', prep='Whole to peeled'):
    return {'item': item, 'prep': prep, 'yield_percent': pct, 'group': group, 'source': 's', 'date': '2026-01-01', 'usda_says': ''}


class Reading(unittest.TestCase):
    def one(self, note, form='Whole'):
        return u.to_yields([('Food', form, note)], 'Vegetables', '2026-01-01')

    def test_plain_line(self):
        good, _ = self.one('1 lb AP = 0.67 lb ready-to-serve raw avocado')
        self.assertEqual((good[0]['prep'], good[0]['yield_percent']), ('Whole to ready-to-serve raw avocado', '67'))

    def test_two_results_in_one_note_stay_apart(self):
        good, _ = self.one('1 lb AP = 0.50 lb cooked asparagus; 1 lb AP = 0.53 lb (about 2 cups) ready-to-cook asparagus')
        self.assertEqual({g['prep']: g['yield_percent'] for g in good}, {'Whole to cooked asparagus': '50', 'Whole to ready-to-cook asparagus': '53'})

    def test_cups_cans_and_gains_are_left_out(self):
        for note in ('1 lb AP = 2-3/4 cups heated, drained beans', '1 No. 10 can = about 72.7 oz drained', '1 lb dry = 2-1/4 cups dry beans', '1 lb AP = 1.15 lb cooked kale', '2.22 lbs of canned = 1 lb drained'):
            self.assertEqual(self.one(note)[0], [], note)

    def test_two_numbers_for_the_same_thing_use_neither(self):
        good, skipped = u.to_yields([('Food', 'Whole', '1 lb AP = 0.60 lb peeled'), ('Food', 'Whole', '1 lb AP = 0.70 lb peeled')], 'Vegetables', 'd')
        self.assertEqual((good, len(skipped)), ([], 2))


class Safety(unittest.TestCase):
    def full(self, n=60):
        return [row(f'{g} {i}', '80', g) for g in u.TABLES for i in range(n)]

    def test_short_or_very_different_table_is_refused(self):
        good = self.full()
        self.assertEqual(u.problems(good, good), [])
        self.assertTrue(u.problems([], self.full(10)))
        self.assertTrue(u.problems(good, self.full(45)))
        self.assertTrue(u.problems(good, [dict(r, yield_percent='8') for r in good]))

    def test_compare(self):
        added, gone, changed = u.compare([row('a', '80'), row('b', '70')], [row('a', '81'), row('c', '60')])
        self.assertEqual((added[0][0], gone[0][0], changed[0][1:]), ('c', 'b', ('80', '81')))

    def test_write_can_be_read_back(self):
        path = os.path.join(tempfile.mkdtemp(), 'x.csv')
        u.write(path, [row('Jalapeño, "fresh"', '80')])
        self.assertEqual(u.load(path)[0]['item'], 'Jalapeño, "fresh"')


class ShippedFile(unittest.TestCase):
    def test_every_row_matches_the_line_usda_printed(self):
        rows = u.load(u.OUT)
        self.assertGreater(len(rows), 500)
        self.assertEqual(len({(r['item'], r['prep']) for r in rows}), len(rows))
        for r in rows:
            said = u.LINE.search(r['usda_says'])
            self.assertEqual(f"{round(float(said['n']) * 100, 1):g}", r['yield_percent'], r)
            self.assertTrue(0 < float(r['yield_percent']) <= 100 and r['item'] and ' to ' in r['prep'], r)


if __name__ == '__main__':
    unittest.main()
