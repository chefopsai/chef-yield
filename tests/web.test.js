"use strict";

const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { catalog, search, buyAmount, usableCost } = require("../web/app");

const html = fs.readFileSync(require("node:path").join(__dirname, "../web/chef-yield.html"), "utf8");
const usda = JSON.parse(html.match(/<script id="usda-data" type="application\/json">(.*?)<\/script>/s)[1]);
const entries = catalog(usda);
const avocado = search(entries.values(), "whole avocado all sizes")[0];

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
  assert.equal(search(catalog(different).values(), "dic tomat").length, 2);
});
