"use strict";

const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {
  catalog, search, buyAmount, usableCost, weighedPercent,
  saveYield, importYields, exportYields
} = require("../web/app");

const html = fs.readFileSync(require("node:path").join(__dirname, "../web/chef-yield.html"), "utf8");
const usda = JSON.parse(html.match(/<script id="usda-data" type="application\/json">(.*?)<\/script>/s)[1]);
const entries = catalog(usda, []);
const avocado = search(entries.values(), "whole avocado all sizes")[0];
const header = "item,prep,yield_percent,source,date\r\n";

test("buy and cost use the same avocado numbers as the skill", () => {
  assert.equal(avocado.yield_percent, "67");
  assert.equal(buyAmount("10", avocado.yield_percent), "14.93");
  assert.equal(usableCost("$4.00", avocado.yield_percent), "5.97");
  assert.equal(buyAmount("1.000000000000000001", "100"), "1.01");
  assert.equal(buyAmount("4", "80"), "5.00");
  assert.equal(usableCost("0.005", "100"), "0.01");
  assert.equal(usableCost("0", "100"), "0.00");
  assert.equal(buyAmount("0", "67"), null);
  assert.equal(usableCost("-1", "67"), null);
  assert.equal(buyAmount("10", undefined), null);
  assert.equal(weighedPercent("12", "9"), "75");
  assert.equal(weighedPercent("3", "2"), "66.666666666667");
  assert.equal(weighedPercent("12", "13"), null);
});

test("search handles case, order and plurals without using a typo as a match", () => {
  assert.deepEqual(search(entries.values(), "sIZES All AvOcAdOs WHOLE"), [avocado]);
  assert.deepEqual(search(entries.values(), "avocdo"), []);
  assert.equal(search(entries.values(), "avocado").length, 3);
  assert.deepEqual(search(entries.values(), "avoc"), search(entries.values(), "avocado"));
  assert.deepEqual(search(entries.values(), "whol avocad all siz"), [avocado]);
  assert.deepEqual(search(entries.values(), " "), []);
});

test("spacing variants with different yields stay visible", () => {
  const diced = usda.filter(row =>
    row.item === "Tomatoes, fresh" && row.prep.startsWith("Diced, Ready-to-use to ready-to-serve"));
  assert.equal(diced.length, 2);
  const different = [{ ...diced[0], yield_percent: "99" }, diced[1]];
  assert.equal(search(catalog(different, []).values(), "dic tomat").length, 2);
  const own = { ...diced[1], source: "chef: Kitchen test" };
  const matches = search(catalog(diced, [own]).values(), "dic tomat");
  assert.equal(matches.length, 1);
  assert.equal(matches[0].source, own.source);
});

test("a chef's exact item and prep win and a same-day correction stays usable", () => {
  const row = {
    item: "  AVOCADOS,   FRESH ", prep: avocado.prep, yield_percent: "75",
    source: "chef: own test", date: "2024-01-01"
  };
  const correction = { ...row, yield_percent: "80" };
  const nextDay = { ...row, yield_percent: "77", date: "2024-01-02" };
  const all = catalog(usda, [row]);
  assert.equal(all.get(avocado.key).isUsda, false);
  assert.equal(all.get(avocado.key).yield_percent, "75");
  assert.equal(search(all.values(), "avocado vegetables").length, 3);
  assert.equal(catalog(usda, [{ ...row, prep: "similar prep" }]).get(avocado.key).isUsda, true);
  assert.equal(catalog(usda, [row, correction]).get(avocado.key).conflict, true);
  assert.equal(catalog(usda, [row, nextDay]).get(avocado.key).yield_percent, "77");
  assert.equal(saveYield([row], correction), null);
  for (const saved of [saveYield([row], correction, row), saveYield([row], correction, undefined, true)]) {
    const winner = catalog(usda, saved).get(avocado.key);
    assert.equal(winner.conflict, false);
    assert.equal(buyAmount("10", winner.yield_percent), "12.50");
  }
});

test("CSV export and import preserve text, including formulas, apostrophes and hostile names", () => {
  const hostile = "<img src=x onerror=alert(1)>";
  const rows = [
    { item: hostile, prep: 'Cut, then say "done"', yield_percent: "71", source: "Test\non Tuesday", date: "2024-02-29" },
    { item: "=formula", prep: "+raw", yield_percent: "50", source: "@kitchen", date: "2025-01-02" },
    { item: "'-literal", prep: "-raw", yield_percent: "60", source: "chef: test", date: "2025-01-02" }
  ];
  const csv = exportYields(rows);
  assert.ok(csv.startsWith(header));
  assert.ok(csv.includes("'=formula,'+raw,50,'@kitchen"));
  assert.ok(csv.includes("''-literal,'-raw"));
  assert.deepEqual(importYields("\uFEFF" + csv), { rows, added: 3, refused: [] });
  assert.equal(search(catalog([], rows).values(), "img")[0].item, hostile);
});

test("import adds good rows and reports bad rows by CSV record number", () => {
  const first = importYields(header + 'Apple,raw,70%,"chef: first\nweighing",2/29/2024\r\n').rows[0];
  const csv = header + 'Pear,raw,80,"chef: another\ntest",2024-03-01\r\n' +
    "Pear,cooked,0,chef,2024-03-01\r\n" +
    "Pear,sliced,80,chef,2024-02-30\r\n" +
    "Apple,raw,75,chef,2024-02-29\r\n" +
    "Pear,boiled,80,,2024-03-01\r\n" +
    "Pear,roasted,80,chef\r\n" +
    '"Pear,roasted,80,chef,2024-03-01';
  const result = importYields(csv, [first]);
  assert.equal(result.added, 1);
  assert.equal(result.rows[0], first);
  assert.equal(result.rows[1].item, "Pear");
  assert.deepEqual(result.refused.map(row => row.number), [3, 4, 5, 6, 7, 8]);
  assert.deepEqual(result.refused.map(row => row.reason), [
    "Yield must be greater than 0 and at most 100.", "Date is invalid. Use YYYY-MM-DD.",
    "A different yield for this item, prep and date is already saved. Edit it in My yields.",
    "Source is required.", "Wrong number of columns.", "Unclosed CSV quote."
  ]);
  assert.equal(importYields("item,date\nApple,2024-03-01").added, 0);
});
