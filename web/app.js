"use strict";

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

function catalog(usda) {
  const entries = new Map();
  for (const row of usda) {
    const key = entryKey(row);
    const previous = entries.get(key);
    if (!previous || row.date > previous.date) {
      entries.set(key, { ...row, key, group: row.group || previous?.group || "", conflict: false });
    } else if (row.date === previous.date && decimalText(row.yield_percent) !== decimalText(previous.yield_percent)) {
      entries.set(key, { ...previous, conflict: true });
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
    if (!shown.has(key)) shown.set(key, row);
  }
  return Array.from(shown.values());
}

function decimal(value) {
  const match = /^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:e([+-]?\d+))?$/i.exec(String(value).trim());
  if (!match) return null;
  const [, sign, whole = "", fraction = match[4] || "", , exponent = "0"] = match;
  const scale = fraction.length - Number(exponent);
  // Bound the expansion of scientific notation in calculator inputs.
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

if (typeof module !== "undefined") {
  module.exports = { catalog, search, buyAmount, usableCost, percentText, displayPercent };
}
