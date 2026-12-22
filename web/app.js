"use strict";

const COLUMNS = ["item", "prep", "yield_percent", "source", "date"];
const FORMULA_PREFIX = /^'*[=+@-]/;

function matchKey(value) {
  return value.toLowerCase().replace(/ß/g, "ss").replace(/ς/g, "σ").trim().replace(/\s+/g, " ");
}

function entryKey(row) {
  return JSON.stringify([matchKey(row.item), matchKey(row.prep)]);
}

function words(value) {
  return new Set(matchKey(value).match(/[\p{L}\p{N}]+/gu) || []);
}

function wordForms(word) {
  const forms = [word, word + "s", word + "es"];
  if (word.endsWith("y")) forms.push(word.slice(0, -1) + "ies");
  if (word.endsWith("s")) forms.push(word.slice(0, -1));
  if (word.endsWith("es")) forms.push(word.slice(0, -2));
  if (word.endsWith("ies")) forms.push(word.slice(0, -3) + "y");
  return forms;
}

function catalog(usda, own) {
  const entries = new Map();
  for (const [rows, isUsda] of [[usda, true], [own, false]]) {
    for (const row of rows) {
      const key = entryKey(row);
      const previous = entries.get(key);
      if (!previous || previous.isUsda !== isUsda || row.date > previous.date) {
        entries.set(key, { ...row, key, isUsda, group: row.group || previous?.group || "", conflict: false });
      } else if (row.date === previous.date && decimalText(row.yield_percent) !== decimalText(previous.yield_percent)) {
        entries.set(key, { ...previous, conflict: true });
      }
    }
  }
  return entries;
}

function search(entries, query) {
  const required = Array.from(words(query), word => ({ word, forms: wordForms(word) }));
  if (!required.length) return [];
  const shown = new Map();
  for (const row of entries) {
    const available = Array.from(words(`${row.item} ${row.prep} ${row.group || ""}`));
    const matches = required.every(({ word, forms }) => available.some(candidate =>
      candidate.startsWith(word) || forms.includes(candidate)));
    if (!matches) continue;
    const percent = percentText(row.yield_percent);
    if (row.conflict || percent === null) {
      shown.set(row, row);
      continue;
    }
    const key = JSON.stringify([row.item.replace(/\s+/g, ""), row.prep.replace(/\s+/g, ""), percent]);
    const previous = shown.get(key);
    if (!previous || (previous.isUsda && !row.isUsda)) shown.set(key, row);
  }
  return Array.from(shown.values());
}

function decimal(value) {
  const match = /^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:e([+-]?\d+))?$/i.exec(String(value).trim());
  if (!match) return null;
  const [, sign, whole = "", fraction = match[4] || "", , exponent = "0"] = match;
  const scale = fraction.length - Number(exponent);
  // Bound the expansion of scientific notation from untrusted CSV cells.
  if (!Number.isSafeInteger(scale) || Math.abs(scale) > 10000) return null;
  const digits = BigInt(whole + fraction);
  const signed = sign === "-" ? -digits : digits;
  return scale < 0 ? [signed * 10n ** BigInt(-scale), 0] : [signed, scale];
}

function fixed(digits, scale) {
  const value = String(digits).padStart(scale + 1, "0");
  return scale ? value.slice(0, -scale) + "." + value.slice(-scale) : value;
}

function decimalText(value) {
  const parsed = decimal(value);
  if (!parsed) return null;
  const [digits, scale] = parsed;
  const text = fixed(digits < 0n ? -digits : digits, scale);
  return (digits < 0n ? "-" : "") + (scale ? text.replace(/0+$/, "").replace(/\.$/, "") : text);
}

function percentText(value) {
  const text = decimalText(String(value).trim().replace(/%$/, "").trim());
  if (text === null) return null;
  const [digits, scale] = decimal(text);
  return digits > 0n && digits <= 100n * 10n ** BigInt(scale) ? text : null;
}

function displayPercent(value) {
  const [digits, scale] = decimal(value);
  const divisor = 10n ** BigInt(scale);
  const hundredths = digits * 100n;
  if (hundredths < divisor) return "<0.01%";
  return decimalText(fixed((hundredths + divisor / 2n) / divisor, 2)) + "%";
}

function roundedResult(amount, percent, roundUp) {
  const input = decimal(amount);
  const yieldValue = percentText(percent);
  if (!input || !yieldValue || input[0] < 0n || (roundUp && input[0] === 0n)) return null;
  const [amountDigits, amountScale] = input;
  const [yieldDigits, yieldScale] = decimal(yieldValue);
  const numerator = amountDigits * 10n ** BigInt(yieldScale + 4);
  const denominator = yieldDigits * 10n ** BigInt(amountScale);
  const remainder = numerator % denominator;
  const round = roundUp ? remainder > 0n : remainder * 2n >= denominator;
  return fixed(numerator / denominator + (round ? 1n : 0n), 2);
}

function buyAmount(need, percent) {
  return roundedResult(need, percent, true);
}

function usableCost(price, percent) {
  return roundedResult(String(price).trim().replace(/^\$/, "").trim(), percent, false);
}

function weighedPercent(before, after) {
  const purchased = decimal(before);
  const usable = decimal(after);
  if (!purchased || !usable || purchased[0] <= 0n || usable[0] <= 0n) return null;
  const numerator = usable[0] * 10n ** BigInt(purchased[1]);
  const denominator = purchased[0] * 10n ** BigInt(usable[1]);
  if (numerator > denominator) return null;
  let scale = 12;
  let scaled = numerator * 10n ** BigInt(scale + 2);
  while (scaled * 2n < denominator && scale < 10000) {
    scaled *= 10n;
    scale += 1;
  }
  return percentText(fixed((scaled + denominator / 2n) / denominator, scale));
}

function filedDate(value) {
  let match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) {
    const alternate = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(value);
    if (!alternate) return null;
    match = [value, alternate[3], alternate[1].padStart(2, "0"), alternate[2].padStart(2, "0")];
  }
  const [, year, month, day] = match;
  const iso = `${year}-${month}-${day}`;
  const date = new Date(iso + "T00:00:00Z");
  return Number(year) && Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === iso ? iso : null;
}

function validateRow(row) {
  const clean = Object.fromEntries(COLUMNS.map(field => [field, String(row[field] ?? "").trim()]));
  if (!clean.item || !clean.prep) return { error: "Item and prep are required." };
  clean.yield_percent = percentText(clean.yield_percent);
  if (!clean.yield_percent) return { error: "Yield must be greater than 0 and at most 100." };
  if (!clean.source) return { error: "Source is required." };
  clean.date = filedDate(clean.date);
  if (!clean.date) return { error: "Date is invalid. Use YYYY-MM-DD." };
  return { row: clean };
}

function sameTest(a, b) {
  return entryKey(a) === entryKey(b) && a.date === b.date;
}

function saveYield(rows, row, editing, replace = false) {
  const duplicate = rows.some(candidate => candidate !== editing && sameTest(candidate, row));
  if (duplicate && !replace) return null;
  return [...rows.filter(candidate => candidate !== editing && !sameTest(candidate, row)), row];
}

function* csvRecords(input) {
  const text = input.replace(/^\uFEFF/, "");
  let fields = [];
  let field = "";
  let quoted = false;
  let closed = false;
  let error;
  let number = 1;
  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    if (quoted) {
      if (char !== '"') field += char;
      else if (text[index + 1] === '"') {
        field += '"';
        index += 1;
      } else {
        quoted = false;
        closed = true;
      }
    } else if (char === "\n" || char === "\r") {
      yield { number, fields: [...fields, field], error };
      if (char === "\r" && text[index + 1] === "\n") index += 1;
      number += 1;
      fields = [];
      field = "";
      closed = false;
      error = undefined;
    } else if (char === ",") {
      fields.push(field);
      field = "";
      closed = false;
    } else if (char === '"' && !field && !closed) {
      quoted = true;
    } else {
      if (char === '"' || closed) error = "Invalid CSV quoting.";
      field += char;
    }
  }
  if (field || fields.length || closed || quoted || error) {
    yield { number, fields: [...fields, field], error: quoted ? "Unclosed CSV quote." : error };
  }
}

function importYields(text, existing = []) {
  const rows = [...existing];
  const refused = [];
  let columns;
  let added = 0;
  for (const { number, fields, error: csvError } of csvRecords(text)) {
    if (!csvError && fields.length === 1 && !fields[0].trim()) continue;
    if (!columns) {
      columns = fields.map(field => field.trim());
      if (csvError || columns.length !== COLUMNS.length || !COLUMNS.every(name => columns.includes(name))) {
        return { rows, added, refused: [{ number, reason: csvError || "Expected item, prep, yield_percent, source and date columns." }] };
      }
      continue;
    }
    let reason = csvError;
    if (!reason && fields.length !== columns.length) reason = "Wrong number of columns.";
    if (!reason) {
      const raw = Object.fromEntries(columns.map((column, index) => {
        const cell = fields[index].trim();
        return [column, cell.startsWith("'") && FORMULA_PREFIX.test(cell) ? cell.slice(1) : cell];
      }));
      const result = validateRow(raw);
      reason = result.error;
      if (result.row) {
        const previous = rows.find(row => sameTest(row, result.row));
        if (previous) {
          reason = previous.yield_percent === result.row.yield_percent
            ? "A test for this item, prep and date is already saved."
            : "A different yield for this item, prep and date is already saved. Edit it in My yields.";
        } else {
          rows.push(result.row);
          added += 1;
        }
      }
    }
    if (reason) refused.push({ number, reason });
  }
  if (!columns) refused.push({ number: 1, reason: "Missing CSV header." });
  return { rows, added, refused };
}

function exportYields(rows) {
  const cell = value => {
    const text = String(value);
    const escaped = FORMULA_PREFIX.test(text) ? "'" + text : text;
    return /[",\r\n]/.test(escaped) ? '"' + escaped.replace(/"/g, '""') + '"' : escaped;
  };
  return [COLUMNS.join(","), ...rows.map(row => COLUMNS.map(field => cell(row[field])).join(","))].join("\r\n") + "\r\n";
}

if (typeof module !== "undefined") {
  module.exports = { catalog, search, buyAmount, usableCost, percentText, displayPercent, weighedPercent,
    validateRow, saveYield, importYields, exportYields };
}
