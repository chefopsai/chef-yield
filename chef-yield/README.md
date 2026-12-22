# Chef Yield

Chef Yield looks up how much usable food you get from what you buy and shows where the number came from. It tells you how much to buy and what a usable pound costs, and it saves yields you test in your kitchen.

Open the calculator at [https://chefopsai.github.io/chef-yield/](<https://chefopsai.github.io/chef-yield/>).

## Install

See [Pick your platform](https://github.com/chefopsai/chef-yield/tree/HEAD/packages) for installation steps. If you already installed a ZIP, use the steps below to upload your changes.

## Ask it things

| What you type | What comes back |
| --- | --- |
| “Find avocado yields.” | Fresh avocado choices with preps and yields. Whole, all sizes gives 67%, California gives 69%, and Florida gives 59%. |
| “What's the yield for the all-sizes whole avocado prep for serving raw?” | 67% for fresh whole avocados prepared to serve raw. |
| “Using that all-sizes avocado prep, how much should I buy for 10 lb usable?” | Buy 14.93 lb. |
| “Using that same prep, if whole avocados cost $4.00 per purchased pound, what does a usable pound cost?” | $5.97 per usable lb. |
| “Find fresh green onion yields.” | Two choices. Raw without tops gives 37%, and raw with tops gives 83%. |
| “What's the yield for fresh carrots bought without tops, then trimmed and peeled?” | 83% for that carrot prep. |

These answers cite the [USDA Food Buying Guide](https://foodbuyingguide.fns.usda.gov/). The AI asks you to choose when more than one prep fits.

## Add your own numbers

- Weigh the food as purchased. Trim or prep it, then weigh the usable food in the same unit. Divide usable weight by purchased weight and write the result as a percentage.
- Tell your AI “Save my tested yield” and give the item, starting and finished forms, percentage, where you tested it, and the test date. If you're fixing a test from the same date, tell your AI to replace that entry.
- In a spreadsheet, open `yields.csv` and keep the header. Fill in `item`, `prep` (starting form to finished form), `yield_percent` (type the percentage with its percent sign), `source` and `date` (YYYY-MM-DD). Export as CSV UTF-8 and save the file as `yields.csv`. Use the same item and prep as the USDA row to give your test priority.

## Keep your numbers

On the Chef Yield web page, open **My yields** and choose **Export** to download `yields.csv`. Keep your own copy. If your AI gives you a CSV row, paste it under the header in that file. For a same-date correction, replace the old row.

Before replacing a file, copy any rows that exist only in the old file into the new one, below the header.

If you installed from a ZIP, unzip the download, replace `yields.csv` beside `SKILL.md` with your copy, then follow **Repack and upload your skill** below. If you copied the skill folder into a coding tool, replace `yields.csv` beside `SKILL.md` in that copy. For the single-file edition, paste the CSV rows below the header in **My own yields**, then replace the file in your Project or attach the updated file to your chat.

## Update the USDA numbers

If you installed from a ZIP, unzip it first. On a computer with internet access, open a terminal in the folder containing `SKILL.md` and run these in order.

```sh
python3 -m pip install pdfplumber
python3 update_usda.py --check
python3 update_usda.py
```

The check previews changes. The updater keeps the old USDA file if the new table looks wrong and never touches `yields.csv`. If you installed from a ZIP, follow **Repack and upload your skill** below after the update.

## Repack and upload your skill

- **Claude.** Zip the `chef-yield` folder itself. Open the new ZIP to check that `SKILL.md` is inside `chef-yield/`. In Claude, use **Plugins** → **Add** → **Upload plugin** to upload the new ZIP.
- **ChatGPT, Gemini or Grok.** Open the extracted folder that contains `SKILL.md`. Select its files and zip them together so `SKILL.md` appears at the top when you open the new ZIP. Upload it again from **Plugins** → **Skills** in ChatGPT or **Skills** → **Create** → **Upload** in Gemini. In Grok, add the new ZIP as a skill.

## What it doesn't know

The USDA figures are averages made for school kitchens. Coverage is strong on produce, meat and poultry, and thin on whole fish and fine-dining cuts. The file leaves out cooked weights above 100% and yields given only in cups or cans.

**Not affiliated with or endorsed by USDA.**
