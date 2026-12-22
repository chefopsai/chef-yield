"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const html = readFileSync(join(__dirname, "../web/chef-yield.html"), "utf8");
const scripts = Array.from(html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g));
const markup = html.slice(0, scripts[0].index);
// Drive the scripts in the built page with just the DOM APIs they use.
class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.listeners = new Map();
    this.hidden = false;
    this.value = "";
    this.text = "";
    this.style = {};
  }

  get textContent() {
    return this.text + this.children.map(child => child.textContent).join("");
  }

  set textContent(value) {
    this.text = String(value);
    this.replaceChildren();
  }

  set innerHTML(value) { throw new Error("Unexpected HTML insertion"); }
  set outerHTML(value) { throw new Error("Unexpected HTML insertion"); }

  append(...children) {
    for (const child of children) child.parent = this;
    this.children.push(...children);
  }

  replaceChildren(...children) {
    for (const child of this.children) child.parent = undefined;
    this.children = [];
    this.append(...children);
  }

  focus() {
    let root = this;
    while (root.parent) root = root.parent;
    root.activeElement = this;
  }

  querySelector(tag) {
    for (const child of this.children) {
      const match = child.tag === tag ? child : child.querySelector(tag);
      if (match) return match;
    }
    return null;
  }

  addEventListener(type, listener) {
    this.listeners.set(type, listener);
  }

  dispatch(type) { this.listeners.get(type)(); }

  click() { return this.dispatch("click"); }
}

function openPage({ runScripts = true } = {}) {
  const body = new Element("body");
  const nodes = new Map();
  for (const [, tag, id, rest] of markup.matchAll(/<(\w+) id="([^"]+)"([^>]*)>/g)) {
    const element = new Element(tag);
    element.hidden = /\bhidden\b/.test(rest);
    nodes.set(id, element);
    body.append(element);
  }
  for (const [, attributes, content] of scripts) {
    const id = attributes.match(/id="([^"]+)"/)?.[1];
    if (id) {
      const element = new Element("script");
      element.textContent = content;
      nodes.set(id, element);
    }
  }
  const byId = id => {
    assert.ok(nodes.has(id), `Missing page element ${id}`);
    return nodes.get(id);
  };
  for (const id of ["weight-unit", "price-unit"]) {
    byId(id).value = markup.match(new RegExp(`id="${id}"><option>([^<]+)`))[1];
  }
  const document = { getElementById: byId, createElement: tag => new Element(tag) };
  const context = { document };
  const storageAccess = [];
  for (const name of ["localStorage", "sessionStorage", "indexedDB", "caches", "cookieStore"]) {
    Object.defineProperty(context, name, {
      get() { storageAccess.push(name); throw new Error("Unexpected storage access"); }
    });
  }
  Object.defineProperty(document, "cookie", {
    get() { storageAccess.push("cookie read"); throw new Error("Unexpected cookie read"); },
    set() { storageAccess.push("cookie write"); throw new Error("Unexpected cookie write"); }
  });
  if (runScripts) {
    const code = scripts.filter(([, attrs]) => !attrs).map(([, , content]) => content);
    runInNewContext(code.join("\n"), context);
  }
  return { byId, storageAccess };
}

test("the script warning is visible before startup and prefix results require a tap", () => {
  assert.equal(openPage({ runScripts: false }).byId("script-warning").hidden, false);
  const { byId, storageAccess } = openPage();
  assert.equal(byId("script-warning").hidden, true);
  for (const prefix of ["avoc", "avocad"]) {
    byId("query").value = prefix;
    byId("query").dispatch("input");
    assert.equal(byId("results").children.length, 3);
    assert.equal(byId("detail").hidden, true);
  }
  const result = byId("results").children.find(row => /67%/.test(row.textContent));
  result.children[0].click();
  assert.equal(byId("detail").hidden, false);
  const usda = JSON.parse(byId("usda-data").textContent);
  const avocado = usda.find(row => row.item === "Avocados, fresh" && row.prep.startsWith("All sizes, Whole"));
  assert.equal(byId("percent").textContent, "67%");
  assert.equal(byId("source").textContent, "Source " + avocado.source);
  assert.equal(byId("date").textContent, "Date " + avocado.date);
  byId("need").value = "10";
  byId("need").dispatch("input");
  byId("price").value = "4.00";
  byId("price").dispatch("input");
  assert.equal(byId("buy").textContent, "14.93 lb");
  assert.equal(byId("cost").textContent, "$5.97");
  byId("weight-unit").value = "kg";
  byId("weight-unit").dispatch("input");
  assert.equal(byId("buy").textContent, "14.93 kg");
  byId("price-unit").value = "kg";
  byId("price-unit").dispatch("input");
  assert.equal(byId("cost").textContent, "$5.97");
  assert.equal(byId("cost-unit").textContent, "kg");
  assert.equal(byId("results").hidden, true);
  assert.equal(byId("back-results").textContent, "Back to 3 results");
  byId("back-results").click();
  assert.equal(byId("results").hidden, false);
  assert.equal(byId("detail").hidden, true);
  assert.equal(byId("query").value, "avocad");
  byId("query").value = "avocdo";
  byId("query").dispatch("input");
  assert.equal(byId("search-status").textContent, "Not on file.");
  assert.equal(byId("results").children.length, 0);
  assert.equal(byId("detail").hidden, true);
  assert.equal(byId("back-actions").hidden, true);
  assert.deepEqual(storageAccess, []);
});

test("typing a partial tomato search shows one diced result for both spacing variants", () => {
  const { byId } = openPage();
  byId("query").value = "dic tomat ready-to-use ready-to-serv";
  byId("query").dispatch("input");
  assert.equal(byId("search-status").textContent, "1 on file");
  byId("results").children[0].children[0].click();
  assert.equal(byId("percent").textContent, "100%");
});

test("a tapped starter food searches for it, and starters hide while searching", () => {
  const { byId } = openPage();
  const starters = byId("starters");
  assert.equal(starters.hidden, false);
  assert.ok(starters.children.length >= 4);
  for (const starter of starters.children) {
    starter.click();
    assert.equal(byId("query").value, starter.textContent);
    assert.ok(byId("results").children.length > 0, `${starter.textContent} finds nothing`);
    assert.equal(starters.hidden, true);
    assert.equal(byId("detail").hidden, true);
  }
  byId("query").value = "";
  byId("query").dispatch("input");
  assert.equal(starters.hidden, false);
});

test("the bar shows the same yield as the number", () => {
  const { byId } = openPage();
  byId("query").value = "avocado";
  byId("query").dispatch("input");
  byId("results").children[0].children[0].click();
  assert.equal(byId("bar").style.width, byId("percent").textContent);
});

test("text colors stay readable on the page background", () => {
  const css = markup.match(/<style>([\s\S]*?)<\/style>/)[1];
  const color = name => css.match(new RegExp(`--${name}: (#[0-9a-f]{6});`))[1];
  const light = hex => [1, 3, 5].map(at => parseInt(hex.slice(at, at + 2), 16) / 255)
    .map(part => part <= 0.03928 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4)
    .reduce((sum, part, index) => sum + part * [0.2126, 0.7152, 0.0722][index], 0);
  for (const name of ["text", "muted", "lilac", "teal"]) {
    assert.ok((light(color(name)) + 0.05) / (light(color("page")) + 0.05) >= 4.5, name);
  }
});
