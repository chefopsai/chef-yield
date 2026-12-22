---
name: chef-yield
description: Look up kitchen yields and trim yields, find how much to buy, calculate cost per usable pound, and record a chef's tested yield.
---

# Chef Yield

Open the calculator at [https://chefopsai.github.io/chef-yield/](<https://chefopsai.github.io/chef-yield/>).

If you can run Python, use `yield_tool.py` in this folder. If you can't, follow **Without Python**. In both cases follow **Use only filed yields**.

## With Python

Run `python3 yield_tool.py find "<search words>"` when the item and prep aren't an exact match. Show the choices with their IDs and sources. You can list preps for an exact item with `lookup --item`. Use the chosen `--id` in place of `--item` and `--prep` with `lookup`, `buy` (`--need`), or `cost` (`--price`). Use the script's filed yield and result. Show the calculation with the filed percentage.

For a confirmed tested yield, use `add --item … --prep … --yield … --source …`. Pass the test date as `--date` if supplied. The script uses today's date if omitted. If the same item, prep and date are already on file, ask before using `--replace`.

If the script can't read either CSV, report the error and stop. If a write fails, say the number was not saved. If a write fails or changes won't carry over between chats, give the chef the exact CSV row for their own `yields.csv`. Use the row the script prints when available, or follow **Give the chef a CSV row** below. For a correction, tell them to replace the existing row for that date.

End answers that use a USDA row with this exact sentence.

USDA average. Test your own product and save it with add.

## Without Python

Read `yields.csv` first, then `usda_yields.csv`. Use the CSV headers and respect quoted fields. If you can't open either file, say which file you can't open and stop. The single-file chat edition supplies both tables in the attachment.

Match the full item and prep, ignoring differences in case and whitespace. For item and prep fields, remove one leading apostrophe if the text after all leading apostrophes begins with `=`, `+`, `-` or `@`. A chef's row wins over a USDA row for the same item and prep. Within the winning table, use the newest date for that match. Read dates as YYYY-MM-DD or month/day/year. If matching rows are malformed, have a missing source or invalid date, have a yield that is not a finite number greater than 0 and at most 100, or disagree on the yield for the newest date, report the problem and stop for that prep. Never fall back to USDA to bypass a problem with a matching chef row. If several rows share the newest date and percentage, use the first of those rows.

Read the filed percentage as a number, with or without a trailing percent sign. Calculate using decimal values and round only the final answer.

- Buy = needed ÷ (percent ÷ 100). Round up to two decimals.
- Cost = price ÷ (percent ÷ 100). Round to the nearest cent, with half a cent rounded up.

Show the sum with the actual numbers and the rounded result in pounds to buy or dollars per usable pound. End answers that use a USDA row with “USDA average. Test your own product and save your tested yield.”

To save a confirmed test, give the chef the exact CSV row to paste into `yields.csv` or into the **My own yields** section of the single-file chat edition. If the same item, prep and date are on file, ask before giving a replacement row and tell the chef to replace the old row.

### Give the chef a CSV row

Use the file's header order. The standard order is `item,prep,yield_percent,source,date`. Use the confirmed percentage as a number, the confirmed date in YYYY-MM-DD or today's date if omitted, and the chef's non-blank source. Prefix the source with `chef: ` unless it already starts with “chef” followed by a colon, whitespace or the end of the text, ignoring case. For item and prep text, add a leading apostrophe if the text begins with `=`, `+`, `-` or `@`, including after any existing leading apostrophes. Use standard CSV quoting for commas, quotes and line breaks, and double quotes within quoted fields. Leave any extra columns blank.

## Use only filed yields

Never give a yield from memory, an estimate or a typical range. Show the starting and finished forms and the source for each choice. Ask which prep the chef means when there is more than one match or when the starting and finished forms haven't been confirmed. Even a single search result must match the forms the chef specified. If no match is on file, say so, offer to record the chef's own test, and treat any similar entries as choices to confirm before you calculate.

For a selected yield or calculation, give the filed percentage, source and date, and say whether it is a USDA average or the chef's own test. Repeat any sample warning. Sample yields must not be used for costing or ordering.

Confirm that the needed usable amount is a positive number in pounds and that the price is zero or more per purchased pound of the starting form named in the prep, as applicable. Never guess weights to convert a case price or a price per item.

Save or provide a row only after the chef confirms the item, prep and tested percentage and gives a non-blank source. You may calculate a percentage from the chef's own before and after weights in the same units. Ask the chef to confirm the result before saving it. Never calculate or suggest a yield percentage any other way.
