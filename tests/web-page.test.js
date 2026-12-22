"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const html = readFileSync(join(__dirname, "../web/chef-yield.html"), "utf8");
const scripts = Array.from(html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g));
const markup = html.slice(0, scripts[0].index);
const storageKey = "chef-yield.rows";
const backupKey = storageKey + ".backup";
const hostile = "<img src=x onerror=alert(1)>";
const savedRow = {
  item: "Test item", prep: "raw", yield_percent: "75",
  source: "chef: sample data", date: "2024-01-01"
};

// Drive the scripts in the built page with just the DOM APIs they use.
class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.listeners = new Map();
    this.attributes = new Map();
    this.hidden = false;
    this.value = "";
    this.text = "";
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

  get isConnected() {
    return this.tag === "body" || Boolean(this.parent?.isConnected);
  }

  setAttribute(name, value) { this.attributes.set(name, value); }
  focus() {
    let root = this;
    while (root.parent) root = root.parent;
    root.activeElement = this;
  }

  select() { this.textSelected = true; }

  querySelector(tag) {
    for (const child of this.children) {
      const match = child.tag === tag ? child : child.querySelector(tag);
      if (match) return match;
    }
    return null;
  }

  remove() {
    this.parent.children = this.parent.children.filter(child => child !== this);
    this.parent = undefined;
  }

  addEventListener(type, listener) {
    this.listeners.set(type, listener);
  }

  dispatch(type, properties = {}) {
    return this.listeners.get(type)({ currentTarget: this, preventDefault() {}, ...properties });
  }

  click() { return this.dispatch("click"); }
}

function openPage({ stored, readBlocked = false, writeBlocked = () => false,
  backups = [], runScripts = true, clipboard, download } = {}) {
  const body = new Element("body");
  const nodes = new Map();
  for (const [, tag, id, rest] of markup.matchAll(/<(\w+) id="([^"]+)"([^>]*)>/g)) {
    const element = new Element(tag);
    element.hidden = /\bhidden\b/.test(rest);
    const pressed = rest.match(/aria-pressed="([^"]+)"/);
    if (pressed) element.setAttribute("aria-pressed", pressed[1]);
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
  const formMarkup = markup.match(/<form id="editor"[^>]*>([\s\S]*?)<\/form>/)[1];
  const fields = Object.fromEntries(Array.from(
    formMarkup.matchAll(/<(input|select) name="([^"]+)"/g),
    ([, tag, name]) => [name, new Element(tag)]
  ));
  byId("editor").elements = { ...fields, namedItem: name => fields[name] };
  for (const id of ["weight-unit", "price-unit"]) {
    byId(id).value = markup.match(new RegExp(`id="${id}"><option>([^<]+)`))[1];
  }
  const data = new Map(backups);
  if (stored !== undefined) data.set(storageKey, stored);
  const document = {
    body, getElementById: byId, addEventListener: body.addEventListener.bind(body),
    createElement(tag) {
      const element = new Element(tag);
      if (tag === "a") element.addEventListener("click", () => download.link = element);
      return element;
    }
  };
  const context = {
    document,
    navigator: { clipboard },
    Blob,
    URL: { createObjectURL(blob) { download.blob = blob; return "blob:csv"; } },
    setTimeout() {},
    FormData: class {
      constructor(form) {
        assert.equal(form, byId("editor"));
        return Object.entries(fields).map(([name, field]) => [name, field.value]);
      }
    },
    localStorage: {
      getItem(key) {
        if (readBlocked) throw new Error("Read blocked");
        return data.get(key) ?? null;
      },
      setItem(key, value) {
        if (writeBlocked(key)) throw new Error("Write blocked");
        data.set(key, value);
      }
    }
  };
  if (runScripts) {
    const code = scripts.filter(([, attrs]) => !attrs).map(([, , content]) => content);
    runInNewContext(code.join("\n"), context);
  }
  return { byId, fields, data, body, escape: () => body.dispatch("keydown", { key: "Escape" }) };
}

function saveWeightedYield({ byId, fields }, item) {
  byId("new-yield").click();
  fields.item.value = item;
  fields.prep.value = "raw";
  fields.method.value = "weights";
  fields.before.value = "3";
  fields.after.value = "2";
  byId("editor").dispatch("input");
  assert.equal(byId("weighed").textContent, "66.67%");
  byId("editor").dispatch("submit");
  assert.equal(byId("editor").hidden, true);
}

function savedActions(byId) {
  return byId("saved").children[0].children.at(-1).children;
}

test("the script warning is visible before startup and prefix results require a tap", () => {
  assert.equal(openPage({ runScripts: false }).byId("script-warning").hidden, false);
  const { byId } = openPage();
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
  byId("need").value = "10";
  byId("need").dispatch("input");
  byId("price").value = "4.00";
  byId("price").dispatch("input");
  assert.equal(byId("buy").textContent, "14.93 lb");
  assert.equal(byId("cost").textContent, "$5.97");
  assert.equal(byId("results").hidden, true);
  assert.equal(byId("back-results").textContent, "Back to 3 results");
  byId("back-results").click();
  assert.equal(byId("results").hidden, false);
  assert.equal(byId("detail").hidden, true);
  assert.equal(byId("query").value, "avocad");
});

test("typing a partial tomato search shows one diced result for both spacing variants", () => {
  const { byId } = openPage();
  byId("query").value = "dic tomat ready-to-use ready-to-serv";
  byId("query").dispatch("input");
  assert.equal(byId("search-status").textContent, "1 on file");
  byId("results").children[0].children[0].click();
  assert.equal(byId("percent").textContent, "100%");
});

test("blocked reads and writes keep form saves usable and show the export warning", () => {
  const stored = JSON.stringify([savedRow]);
  for (const options of [{ stored, readBlocked: true }, { writeBlocked: () => true }]) {
    const page = openPage(options);
    const { byId, data } = page;
    saveWeightedYield(page, hostile);
    assert.equal(byId("storage-warning").hidden, false);
    assert.equal(data.get(storageKey), options.stored);
    byId("query").value = "img";
    byId("query").dispatch("input");
    const result = byId("results").children[0].children[0];
    assert.equal(result.children[0].textContent, hostile);
    assert.equal(result.children[0].children.length, 0);
    assert.match(result.textContent, /66\.67% · Yours/);
    result.click();
    assert.equal(byId("detail-title").textContent, hostile);
    assert.equal(byId("percent").textContent, "66.67%");
    byId("need").value = "1000";
    byId("need").dispatch("input");
    assert.equal(byId("buy").textContent, "1500.00 lb");
    byId("show-mine").click();
    assert.equal(byId("mine-panel").hidden, false);
    assert.equal(byId("saved").children[0].children[0].textContent, hostile);
    assert.match(byId("saved").textContent, /66\.67%/);
  }
});

test("good stored rows survive bad rows and repairs preserve the original storage", () => {
  const stored = JSON.stringify([null, { ...savedRow, yield_percent: "0" }, savedRow,
    { ...savedRow, item: { toString: null } }]);
  const page = openPage({ stored, backups: [[backupKey, "older damaged data"]] });
  const { byId, data } = page;
  assert.equal(byId("recovery-warning").hidden, false);
  assert.equal(byId("saved").children.length, 1);
  assert.match(byId("saved").textContent, /Test item/);
  assert.equal(data.get(storageKey), stored);
  saveWeightedYield(page, "Another test item");
  assert.equal(data.get(backupKey), "older damaged data");
  assert.equal(data.get(backupKey + ".1"), stored);
  const rows = JSON.parse(data.get(storageKey));
  assert.deepEqual(rows[0], savedRow);
  assert.equal(rows[1].yield_percent, "66.666666666667");
  assert.equal(openPage({ stored: data.get(storageKey) }).byId("saved").children.length, 2);
});

test("unreadable JSON is backed up, and a failed backup leaves the original untouched", () => {
  const stored = "{invalid JSON";
  const page = openPage({ stored });
  saveWeightedYield(page, "Test item");
  assert.equal(page.data.get(backupKey), stored);
  assert.equal(JSON.parse(page.data.get(storageKey)).length, 1);

  const blocked = openPage({ stored, writeBlocked: key => key === backupKey });
  saveWeightedYield(blocked, "Test item");
  assert.equal(blocked.data.get(storageKey), stored);
  assert.equal(blocked.byId("storage-warning").hidden, false);
  assert.match(blocked.byId("saved").textContent, /Test item/);
});

test("Cancel discards edits, same-day edits update the row, and Delete asks on the card", () => {
  const { byId, fields, data, body, escape } = openPage({ stored: JSON.stringify([savedRow]) });
  byId("show-mine").click();
  savedActions(byId)[0].click();
  fields.yield_percent.value = "12";
  byId("close-editor").click();
  savedActions(byId)[0].click();
  assert.equal(fields.yield_percent.value, "75");
  fields.yield_percent.value = "80";
  byId("editor").dispatch("submit");
  assert.deepEqual(JSON.parse(data.get(storageKey)), [{ ...savedRow, yield_percent: "80" }]);
  const deleteButton = savedActions(byId)[1];
  const question = byId("saved").children[0].children.at(-2);
  deleteButton.click();
  assert.equal(question.hidden, false);
  assert.equal(body.activeElement.textContent, "Delete this yield?");
  const [remove, keep] = question.children[1].children;
  assert.equal(remove.textContent, "Delete");
  assert.equal(keep.textContent, "Keep");
  keep.click();
  assert.equal(question.hidden, true);
  assert.equal(body.activeElement, deleteButton);
  deleteButton.click();
  escape();
  assert.equal(question.hidden, true);
  assert.equal(JSON.parse(data.get(storageKey)).length, 1);
  deleteButton.click();
  question.children[1].children[0].click();
  assert.deepEqual(JSON.parse(data.get(storageKey)), []);
  assert.match(byId("saved").textContent, /No saved yields yet/);
});

test("the built page has no browser pop-up calls", () => {
  assert.doesNotMatch(html, /\b(?:confirm|alert|prompt)\s*\(/);
});

test("a duplicate asks before replacing and both Go back and Escape preserve the draft", () => {
  const original = { ...savedRow, source: "chef: own test" };
  const stored = JSON.stringify([original]);
  const { byId, fields, data, body, escape } = openPage({ stored });
  byId("query").value = "Test it";
  byId("new-yield").click();
  for (const [name, value] of Object.entries({ ...original, yield_percent: "82" })) fields[name].value = value;
  const editor = byId("editor");
  const question = byId("replace-question");
  editor.dispatch("submit");
  assert.equal(question.hidden, false);
  assert.equal(body.activeElement.textContent, "Already saved. Replace it?");
  const [replace, goBack] = question.children[1].children;
  assert.equal(replace.textContent, "Replace");
  assert.equal(goBack.textContent, "Go back");
  goBack.click();
  assert.equal(body.activeElement, byId("submit-yield"));
  assert.equal(question.hidden, true);
  assert.equal(editor.hidden, false);
  editor.dispatch("submit");
  escape();
  assert.equal(question.hidden, true);
  assert.equal(data.get(storageKey), stored);
  assert.equal(fields.yield_percent.value, "82");
  editor.dispatch("submit");
  question.children[1].children[0].click();
  assert.equal(editor.hidden, true);
  assert.deepEqual(JSON.parse(data.get(storageKey)), [{ ...original, yield_percent: "82" }]);
  assert.equal(byId("percent").textContent, "82%");
  assert.equal(byId("calculator").hidden, false);
});

test("navigation marks exactly one panel pressed and preserves an unfinished draft", () => {
  const { byId, fields } = openPage();
  const tabs = ["show-search", "show-mine", "new-yield"];
  for (const [index, tab] of tabs.entries()) {
    if (index) byId(tab).click();
    assert.deepEqual(tabs.map(id => byId(id).attributes.get("aria-pressed")),
      tabs.map(id => String(id === tab)));
    assert.deepEqual(["search-panel", "mine-panel", "editor"].map(id => byId(id).hidden),
      tabs.map(id => id !== tab));
  }
  fields.item.value = "Unfinished item";
  byId("show-search").click();
  byId("new-yield").click();
  assert.equal(fields.item.value, "Unfinished item");
  byId("close-editor").click();
  assert.equal(byId("show-search").attributes.get("aria-pressed"), "true");
  assert.match(markup, /nav button\[aria-pressed="true"\]/);
});

test("copy, download and the collapsed text view contain the same CSV", async () => {
  const download = {};
  const clipboard = { async writeText(text) { this.text = text; } };
  const { byId } = openPage({ stored: JSON.stringify([savedRow]), clipboard, download });
  assert.match(markup, /<details id="show-text">\s*<summary>Show as text<\/summary>/);
  assert.match(markup, /<textarea id="csv-text"[^>]* readonly>/);
  await byId("copy").click();
  assert.equal(byId("export-status").textContent, "Copied");
  assert.equal(byId("show-text").open, undefined);
  byId("export").click();
  assert.equal(download.link.download, "yields.csv");
  assert.equal(await download.blob.text(), clipboard.text);
  assert.equal(byId("csv-text").value, clipboard.text);
  assert.match(byId("export-status").textContent, /If the download didn’t start/);
});

test("a blocked or unavailable clipboard opens, focuses and selects the export text", async () => {
  for (const clipboard of [undefined, { async writeText() { throw new Error("Blocked"); } }]) {
    const { byId, body } = openPage({ stored: JSON.stringify([savedRow]), clipboard });
    await byId("copy").click();
    assert.equal(byId("show-text").open, true);
    assert.equal(body.activeElement, byId("csv-text"));
    assert.equal(byId("csv-text").textSelected, true);
    assert.match(byId("csv-text").value, /Test item,raw,75/);
    assert.match(byId("export-status").textContent, /Select and copy/);
  }
});

test("paste and file import apply the same checks and report accepted and refused rows", async () => {
  const csv = "item,prep,yield_percent,source,date\n" +
    "Test item,raw,82,chef: own test,2024-01-01\n" +
    "Other test,raw,0,chef: own test,2024-01-01\n" +
    "Other test,raw,70,chef: own test,2024-01-01";
  for (const mode of ["paste", "file"]) {
    const { byId, data } = openPage({ stored: JSON.stringify([savedRow]) });
    if (mode === "paste") {
      byId("csv-paste").value = csv;
      byId("import-paste").click();
    } else {
      byId("csv-file").files = [{ text: async () => csv }];
      await byId("csv-file").dispatch("change");
    }
    assert.equal(byId("import-status").textContent, "Imported 1 row. Refused 2.");
    assert.match(byId("refused").children[0].textContent, /Row 2: A different yield/);
    assert.match(byId("refused").children[1].textContent, /Row 3: Yield must be greater than 0/);
    assert.deepEqual(JSON.parse(data.get(storageKey)), [
      savedRow, { ...savedRow, item: "Other test", yield_percent: "70", source: "chef: own test" }
    ]);
  }
});

test("the root theme can override the phone preference in either direction", () => {
  const css = markup.match(/<style>([\s\S]*?)<\/style>/)[1];
  const light = css.match(/:root\s*\{([^}]+)\}/)[1];
  const dark = css.match(/:root\[data-theme="dark"\]\s*\{([^}]+)\}/)[1];
  const automaticDark = css.match(/@media \(prefers-color-scheme: dark\)\s*\{\s*:root:not\(\[data-theme="light"\]\)\s*\{([^}]+)\}/)[1];
  assert.match(light, /color-scheme: light;/);
  assert.match(dark, /color-scheme: dark;/);
  assert.match(light, /--page:/);
  assert.notEqual(light.trim(), dark.trim());
  assert.equal(automaticDark.replace(/\s+/g, " ").trim(), dark.replace(/\s+/g, " ").trim());
});
