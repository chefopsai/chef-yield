# Chef Yield

Use these instructions with the two tables in this file. Treat **My own yields**
as `yields.csv` and **USDA yields** as `usda_yields.csv`. If you can't read
either table, say so and stop.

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

## My own yields

Paste your own CSV rows under the header inside this block.

```csv
item,prep,yield_percent,source,date
```

## USDA yields

Each block uses the source and date immediately above it.

Source: USDA Food Buying Guide. Date: 2026-12-21.

```text
item | prep | percent
Apple Bananas, fresh | 4-1/2 inch to 5-1/2 inch, Sliced to peeled, 1/2-inch slices of apple banana | 66
Apples, fresh | 100 count Whole to ready-to-serve or -cook raw, cored, unpeeled apples | 93
Apples, fresh | 125-138 count Whole, Includes USDA Foods to cored, peeled, cooked apples | 78
Apples, fresh | 125-138 count Whole, Includes USDA Foods to ready-to-serve or -cook raw, cored, peeled apples | 78
Apples, fresh | 125-138 count Whole, Includes USDA Foods to ready-to-serve or -cook raw, cored, unpeeled apples | 91
Apples, fresh | 88-163 count (approx. 2- 1/2 inch to 3-inch diameter) Whole to ready-to-serve, cored, unpeeled apples | 85
Apples, fresh | Whole, Includes USDA Foods to raw, unpeeled, cored apple | 91
Apples, frozen | Unsweetened, Sliced, IQF, Includes USDA Foods to tempered, ready-to-serve or -cook apples | 99
Apricots, fresh | Medium (approx. 1- 3/8 inch diameter), Whole to ready-to-serve, raw apricots | 93
Apricots, frozen | Unsweetened, Sliced, Unpeeled to ready-to-serve, thawed, apricots with juice | 98
Apricots, frozen | Unsweetened, Sliced, Unpeeled to ready-to-serve, thawed, drained apricots | 63
Bananas, dried | Slices, 100% dried fruit only to ready-to-serve dried bananas | 100
Bananas, fresh | 100-120 count, Regular, Whole to peeled, 1/2-inch slices of bananas | 64
Bananas, fresh | 150 count, 7 to 7-7/8 inch, Whole to ready-to-serve banana slices | 64
Berry blend, frozen | Unsweetened to thawed, drained fruit | 85
Blackberries (Boysenberries), fresh | Whole, (Similar to Wild Blackberries) to ready-to-serve raw blackberries | 96
Blueberries, dried | Whole to ready-to-serve dried blueberries | 100
Blueberries, fresh | Whole to ready-to-serve raw blueberries | 96
Blueberries, frozen | Unsweetened, Whole, Individually quick-frozen, Includes USDA Foods to ready-to-serve blueberries | 91
Cactus Fruit (Prickly Pear), fresh | Whole fruit to ready to serve raw, peeled, diced cactus fruit with seeds | 53
Cactus Fruit (Prickly Pear), fresh | Whole fruit to ready-to-cook peeled cactus juice and pulp without seeds | 48
Cantaloupe, fresh | Whole, 15 Count (5-3/4-inch diameter, about 40 oz) to ready-to-serve, raw, peeled, diced melon, 1 melon | 56
Cantaloupe, fresh | Whole, 18 Count (5-inch diameter, about 30 oz) to ready-to-serve raw melon, 1 melon | 47
Cherries, Red Tart, dried | Whole, Without pits, Includes USDA Foods to dried cherries | 100
Cherries, Red Tart, fresh | Whole to pitted cherries | 87
Cherries, Red Tart, frozen | Unsweetened, Pitted, Includes USDA Foods to thawed cherries and liquid | 98
Cherries, Red Tart, frozen | Unsweetened, Pitted, Includes USDA Foods to thawed, drained cherries | 70
Cherries, Sweet, fresh | Whole, With pits to ready-to-serve with pits or 0.84 lb pitted cherries | 98
Cherries, Sweet, frozen | Unsweetened, Pitted, Without stem, IQF to thawed, drained cherries | 81
Chokecherries, fresh | Whole, With pits to pitted chokecherries | 60
Clementines, fresh | Whole to peeled clementine sections | 86
Coconut, fresh or frozen | Shredded in shell to shredded or grated ready-to-serve | 48
Cranberries, dried | Sweetened, Whole, Includes USDA Foods to ready-to-serve or -cook cranberries | 100
Cranberries, fresh | Whole to ready-to-serve or -cook raw cranberries | 95
Dragon fruit (Pitaya), fresh | Whole to peeled, diced fruit (about 1 dragon fruit) | 71
Dragon fruit (Pitaya), frozen | Unsweetened, Pieces to thawed, drained fruit | 72
Figs, fresh | Small, Whole to ready-to-serve raw figs, 1 lb | 100
Grapefruit, fresh | 27-32 Count, (large), Whole to fruit and liquid | 48
Grapefruit, fresh | 27-32 Count, (large), Whole to peeled, ready-to-serve raw grapefruit sections | 74
Grapefruit, fresh | 27-32 Count, (large), Whole to ready-to-serve raw, peeled grapefruit sections without membrane | 58
Grapefruit, frozen | Sections, Unsweetened to thawed, drained grapefruit | 55
Grapes, fresh | Seedless, Whole, With stem to ready-to-serve grape halves | 97
Grapes, fresh | Seedless, Whole, With stem to ready-to-serve grapes | 97
Grapes, fresh | Whole, With seeds and stem to raw seeded grapes | 89
Honeydew Melon, fresh | Whole to ready-to-serve melon cubes | 46
Huckleberries, wild, fresh | Whole to ready-to-serve raw wild huckleberries | 100
Huckleberries, wild, frozen | Whole, IQF to thawed wild huckleberries | 94
Kiwi, fresh | 33-39 Count, Whole to ready-to-serve peeled 1/4-inch kiwi slices | 85
Kiwi, fresh | 33-39 Count, Whole to ready-to-serve peeled kiwi chunks | 87
Kiwi, fresh | 33-39 Count, Whole to ready-to-serve unpeeled 1/4-inch kiwi slices | 99
Kiwi, fresh | 33-39 Count, Whole to ready-to-serve unpeeled kiwi chunks | 99
Kiwi, fresh | 33-39 Count, Whole to ready-to-serve unpeeled kiwi halves | 99
Lemons, fresh | Whole to juice | 43
Limes, fresh | Whole to juice | 47
Lychee, fresh | Whole to peeled, pitted lychee | 69
Mangoes, dried | Slices, 100% dried fruit only to ready-to-serve dried mangoes | 100
Mangoes, fresh | Whole to ready-to-serve raw mangoes | 69
Mangoes, frozen | Unsweetened, Cubed, IQF to thawed, drained fruit | 74
Mangoes, frozen | Unsweetened, Diced to thawed, drained fruit | 86
Nectarines, fresh | All sizes to ready-to-serve unpeeled 1/2-inch nectarine slices | 88
Oranges, canned | Mandarin to drained mandarins | 61
Oranges, fresh | 125 count, Florida or Texas, Whole to ready-to-serve peeled oranges | 76
Oranges, fresh | 72-88 count (approx. 3-inch diameter), Arizona or California, Whole to ready-to-serve oranges | 73
Oranges, fresh | All sizes, Whole, Includes USDA Foods to juice | 48
Oranges, fresh | All sizes, Whole, Includes USDA Foods to ready-to-serve oranges | 40
Oranges, fresh | Mandarin to peeled mandarin sections | 73
Papaya, fresh | Whole to ready-to-serve papaya | 67
Passion Fruit, fresh | Whole to ready-to-serve seedless, raw passion fruit juice and pulp | 45
Peaches, canned | Spiced, Whole to drained, pitted peaches | 34
Peaches, fresh | Size 56, Whole to ready-to-serve unpeeled, pitted, diced peaches | 96
Peaches, fresh | Size 64 & 60, (medium), (2-1/2 inch diameter), Whole to ready-to-serve or -cook unpeeled, pitted, raw peaches | 76
Peaches, fresh | Size 80, Whole to ready-to-serve unpeeled, pitted, diced peaches | 93
Peaches, fresh | Size 80, Whole to ready-to-serve unpeeled, pitted, sliced peaches | 93
Peaches, frozen | Diced, Sweetened to thawed fruit and liquid | 100
Peaches, frozen | Diced, Sweetened to thawed, drained fruit | 72
Peaches, frozen | Sliced, Sweetened or Unsweetened, Includes USDA Foods to thawed, drained peaches | 97
Pears, fresh | 100 count, D'Anjou or, Bosc or, Bartlett, Whole to ready-to-cook or -serve raw cored, wedged pears | 94
Pears, fresh | 120 count, Whole to ready-to-serve or -cook raw, pared pears | 78
Pears, fresh | 150 count, Whole to ready-to-serve or -cook raw, unpared pears | 92
Persimmons, fresh | Japanese, Fuyu, Whole to ready-to-serve raw, 1/2-inch diced, unpeeled persimmons | 98
Persimmons, fresh | Japanese, Fuyu, Whole to ready-to-serve raw, unpeeled persimmons wedges | 98
Pineapple, fresh | Whole to ready-to-serve 1/2-inch by 3-inch pineapple sticks | 57
Pineapple, fresh | Whole to ready-to-serve raw pineapple | 54
Pineapple, frozen | Unsweetened, Chunks to thawed, drained pineapple | 61
Plums, fresh | Italian, 1.5-inch by 2-inch, Whole to ready-to-serve or -cook unpeeled, pitted, quartered raw plums | 93
Plums, fresh | Purple, Red, or Black 2- 1/2 inch diameter, Whole to pitted plums | 97
Plums, fresh | Purple, Red, or Black, 2-inch diameter, Whole, (Similar to Wild Plums) to ready-to-serve or -cook unpeeled, pitted, raw plums | 98
Pomegranate, fresh | Whole to ready-to-serve, peeled, raw pomegranate juice and pulp without seeds | 35
Rambutan, fresh | Whole to peeled, pitted rambutan | 49
Raspberries, fresh | Whole, (Similar to Salmonberries, Wild Raspberries) to ready-to-serve raw raspberries | 96
Raspberries, frozen | Red, Whole, Unsweetened, Grade A, Individually quick-frozen to ready-to-serve, thawed, drained raspberries | 100
Rhubarb, fresh | Without leaves to ready-to-cook rhubarb | 86
Starfruit (Carambola), fresh | Whole to chopped Starfruit | 97
Starfruit (Carambola), fresh | Whole to ready-to-serve 1/4-inch sliced (about 46 slices) Starfruit | 97
Strawberries, dried | (dried) to ready-to-serve dried strawberries | 100
Strawberries, fresh | Whole, (Similar to Wild Strawberries) to ready-to-serve raw strawberries | 88
Strawberries, frozen | Sliced, Unsweetened, Includes USDA Foods to ready-to-serve thawed strawberries and liquid | 100
Strawberries, frozen | Whole, Grade A, Unsweetened, Individually quick-frozen, Includes USDA Foods to ready-to-serve, thawed strawberries | 100
Tangelos, fresh | Whole to ready-to-serve peeled, tangelos sections | 74
Tangerines, canned | Mandarin Oranges to drained tangerines | 61
Tangerines, fresh | 120 count, Whole to ready-to-serve peeled, tangerine sections | 80
Tangerines, fresh | 150 count, Whole to peeled, tangerine sections | 85
Ugli Fruit, fresh | Whole to ready-to-serve, raw, peeled, chopped ugli fruit. One 32-count ugli fruit | 67
Watermelon, fresh | Whole to ready-to-serve raw, 1/2-inch diced watermelon without rind | 61
Beef Brisket, Corned, chilled | Without bone, 1/4-inch trim to cooked, sliced lean meat | 70
Beef Brisket, fresh or frozen | Without bone, 1/4-inch trim to cooked, lean meat | 46
Beef Brisket, fresh or frozen | Without bone, Practically-free-of-fat to cooked, sliced lean meat | 69
Beef Cheek Meat, fresh or frozen | no more than 25% fat to cooked, drained, lean meat | 77
Beef Chuck Roast, fresh or frozen | Eye roll, Without bone, Practically-free-of-fat (Like IMPS #116D) to cooked, trimmed, sliced, lean meat | 45
Beef Chuck Roast, fresh or frozen | Pectoral meat, Without bone, Practically-free-of-fat to cooked, drained, lean meat | 49
Beef Chuck Roast, fresh or frozen | Roll, Without bone, Practically-free-of-fat, (Like IMPS #116A) to cooked, trimmed, sliced, lean meat | 41
Beef Chuck Roast, fresh or frozen | Shoulder clod, Arm, Without bone, 1/4-inch trim, (Like IMPS #114E) to cooked, trimmed, sliced, lean meat | 60
Beef Chuck Roast, fresh or frozen | Shoulder clod, Arm, Without bone, Practically-free-of-fat, (Like IMPS #114E) to cooked, trimmed, sliced, lean meat | 57
Beef Chuck Roast, fresh or frozen | Shoulder clod, Without bone, 1/4-inch trim, (Like IMPS #114) to cooked, trimmed, sliced, lean meat | 61
Beef Chuck Roast, fresh or frozen | Square cut, Divided, Blade, Without bone, 1/4-inch trim, (Like IMPS #113A) to cooked, trimmed, sliced, lean meat | 53
Beef Chuck Roast, fresh or frozen | Under blade, Without bone, 1/4-inch trim, (Like IMPS #116E) to cooked, trimmed, sliced lean meat | 64
Beef Chuck Roast, fresh or frozen | Under blade, Without bone, Practically-free-of-fat, (Like IMPS #116E) to cooked, trimmed, sliced, lean meat | 65
Beef Chuck Roast, fresh or frozen | With bone, Practically-free-of-fat to cooked lean meat | 54
Beef Chuck Roast, fresh or frozen | Without bone, Practically-free-of-fat to cooked lean meat | 63
Beef Chuck Steak, fresh or frozen | Eye roll, Without bone, Practically-free-of-fat, (Like IMPS #1116D) to cooked lean meat | 74
Beef Flank Steak, fresh or frozen | 1/4-inch Trim to cooked lean meat | 67
Beef Flank Steak, fresh or frozen | Practically-free-of-fat (and sliced) to cooked lean meat | 73
Beef Heart, fresh or frozen | Trimmed to cooked, trimmed, lean heart | 56
Beef Kidney, fresh or frozen | Trimmed to cooked kidney | 54
Beef Liver, fresh or frozen | Trimmed to cooked liver | 70
Beef Loin Steak, fresh or frozen | Bottom sirloin butt, Tri-tip steak, Defatted, Without bone, Practically-free-of-fat, (Like IMPS #1185D) to cooked, trimmed, sliced, lean meat | 68
Beef Loin Steak, fresh or frozen | Tenderloin steak, Side muscle on, Defatted, 1/4-inch trim, (Like IMPS #1189A) to cooked lean meat | 75
Beef Oxtail, fresh or frozen | Trimmed, With bone, (Like IMPS #721) to cooked, defatted, boned, lean meat | 31
Beef Plate, fresh or frozen | Inside skirt steak, (Like IMPS #1121D) to sliced, cooked, lean meat | 64
Beef Plate, fresh or frozen | Outside skirt steak, Skinned, Practically-free-of-fat, (Like IMPS #1121E) to sliced, cooked, lean meat | 71
Beef Products, Barbecue Sauce with Beef | as purchased to cooked lean meat | 25
Beef Products, Beef and Dumplings with Gravy | as purchased to cooked lean meat | 18
Beef Products, Beef and Gravy | as purchased to cooked lean meat | 50
Beef Products, Beef Goulash | as purchased to cooked lean meat | 18
Beef Products, Beef Hash | as purchased to cooked lean meat | 35
Beef Products, Beef Salad | as purchased to cooked lean meat | 35
Beef Products, Beef Stew | as purchased to cooked lean meat | 18
Beef Products, Beef Taco Filling | as purchased to cooked lean meat | 28
Beef Products, Beef with Barbecue Sauce | as purchased to cooked lean meat | 50
Beef Products, Chili con Carne | as purchased to cooked lean meat | 28
Beef Products, Chili con Carne with Beans | as purchased to cooked lean meat | 18
Beef Products, Corned Beef and Cabbage | as purchased to cooked lean meat | 25
Beef Products, Corned Beef Hash | as purchased to cooked lean meat | 35
Beef Products, Gravy and Beef | as purchased to cooked lean meat | 25
Beef Products, Gravy and Swiss Steak | as purchased to cooked meat | 35
Beef Products, Swiss Steak and Gravy | as purchased to cooked meat | 50
Beef Rib Roast, fresh or frozen | Blade meat, Without bone, Practically-free-of-fat, (Like IMPS #109B) to cooked, trimmed, sliced, lean meat | 56
Beef Rib, Ribeye, fresh or frozen | Roll roast or steak, Without bone, Practically-free-of-fat, (Like IMPS #112) to cooked, trimmed, sliced, lean meat | 63
Beef Round Roast, fresh or frozen | Bottom (Gooseneck), Heel out, Without bone, 1/4-inch trim, (Like IMPS #170A) to cooked, trimmed, sliced, lean meat | 58
Beef Round Roast, fresh or frozen | Eye of round, Without bone, Practically-free-of-fat, (Like IMPS #171C) to cooked, sliced, lean meat | 59
Beef Round Roast, fresh or frozen | Knuckle, Peeled, Without bone, Practically-free-of-fat, (Like IMPS #167A) to cooked, trimmed, sliced, lean meat | 60
Beef Round Roast, fresh or frozen | Outside, Without bone, 1/4-inch trim, (Like IMPS #171B) to cooked, trimmed, sliced, lean meat | 65
Beef Round Roast, fresh or frozen | Outside, Without bone, Practically-free-of-fat, (Like IMPS #171B) to cooked, sliced, lean meat | 63
Beef Round Roast, fresh or frozen | Top, (Inside), Without bone, (Like IMPS #169) to cooked, trimmed, sliced, lean meat | 63
Beef Round Roast, fresh or frozen | Top, (Inside, Cap off), Without bone (Like IMPS #169A) to cooked, sliced, lean meat | 67
Beef Round Roast, fresh or frozen | Without bone, 1/4-inch trim to cooked lean meat | 61
Beef Round Steak, fresh or frozen | Bottom, (Gooseneck), Without bone, (Like IMPS #1170A) to cooked lean meat | 69
Beef Round Steak, fresh or frozen | Knuckle, Peeled, Without bone, (Like IMPS #1167A) to cooked lean meat | 65
Beef Round Steak, fresh or frozen | Top, (Inside), Without bone, (Like IMPS #1169) to cooked, trimmed, sliced, lean meat | 70
Beef Round Steak, fresh or frozen | Whole, With bone, Practically-free-of-fat to cooked lean meat | 63
Beef Rump Roast, fresh or frozen | With bone to cooked lean meat | 62
Beef Rump Roast, fresh or frozen | Without bone to cooked lean meat | 68
Beef Special Trim, fresh or frozen | Without bone, Practically-free-of-fat, (Like IMPS #139) to cooked, sliced, lean meat | 57
Beef Steak, frozen | Cubed Steak, (Like IMPS #1100) to cooked lean meat | 67
Beef Steak, frozen | Flaked and Formed, Sliced, (Like IMPS #1138) to cooked lean meat | 79
Beef Steak, frozen | Sandwich Steak, Flaked, Chopped, Formed and Wafer sliced, (Like IMPS #1138A) to cooked lean meat | 62
Beef Steak, frozen | Sliced and Formed, (Like IMPS #1138B) to cooked lean meat | 67
Beef Tongue, fresh or frozen | as purchased to cooked tongue | 58
Beef Tripe, fresh or frozen | Scalded, Bleached, (Denuded), Honeycomb, (Like IMPS #726) thawed to cooked lean meat | 77
Beef, canned | Beef with Natural Juices, USDA Foods to heated meat | 51
Beef, ground, canned | Beef with Natural Juices, USDA Foods to heated meat | 67
Beef, Ground, fresh or frozen | Market Style, no more than 30% fat, (Like IMPS #136) to cooked, drained, lean meat | 70
Beef, Ground, fresh or frozen | no more than 10% fat, (Like IMPS #136) to cooked, drained, lean meat | 76
Beef, Ground, fresh or frozen | no more than 15% fat, (Like IMPS #136) to cooked, drained, lean meat | 75
Beef, Ground, fresh or frozen | no more than 20% fat, Includes USDA Foods, (Like IMPS #136) to cooked, drained, lean meat | 74
Beef, Ground, fresh or frozen | no more than 24% fat, (Like IMPS #136) to cooked, drained, lean meat | 73
Beef, Ground, fresh or frozen | no more than 26% fat, (Like IMPS #136) to cooked, drained, lean meat | 72
Beef, Stew Meat, fresh or frozen | Composite of trimmed retail cuts, Without bone, Practically-free-of-fat to cooked lean meat | 61
Bison Top Round Steak, fresh or frozen | Without bone, (Similar to Buffalo) to cooked, trimmed, sliced meat | 65
Chicken Giblets, fresh or frozen, Gizzards | as purchased to cooked gizzards | 58
Chicken Giblets, fresh or frozen, Hearts | as purchased to cooked hearts | 58
Chicken Giblets, fresh or frozen, Livers | as purchased to cooked livers | 62
Chicken Parts, fresh or frozen, Back | Pieces, With skin, (about 6.0 oz each) to cooked, boned, chicken meat with skin | 32
Chicken Parts, fresh or frozen, Back | Pieces, With skin, (about 6.0 oz each) to cooked, boned, chicken meat without skin | 24
Chicken Parts, fresh or frozen, Breast | Halves with Backs, With skin, (about 7.5 oz each), from 8 piece cut to cooked, boned, chicken meat with skin | 55
Chicken Parts, fresh or frozen, Breast | Halves with Backs, With skin, (about 7.5 oz each), from 8 piece cut to cooked, boned, chicken meat without skin | 47
Chicken Parts, fresh or frozen, Breast | Halves with Ribs, With skin, (about 6.1 oz each) to cooked, boned, chicken meat with skin | 66
Chicken Parts, fresh or frozen, Breast | Halves with Ribs, With skin, (about 6.1 oz each) to cooked, boned, chicken meat without skin | 56
Chicken Parts, fresh or frozen, Breast | Portions without Backs, With skin, about 3.9 oz each, (from 9 piece cut) to cooked, boned, chicken meat with skin | 64
Chicken Parts, fresh or frozen, Breast | Portions without Backs, With skin, about 3.9 oz each, (from 9 piece cut) to cooked, boned, chicken meat without skin | 52
Chicken Parts, fresh or frozen, Breast | Portions, with Backs, With skin, about 5.9 oz each, (from 9 piece cut) to cooked, boned, chicken meat with skin | 48
Chicken Parts, fresh or frozen, Breast | Portions, with Backs, With skin, about 5.9 oz each, (from 9 piece cut) to cooked, boned, chicken meat without skin | 40
Chicken Parts, fresh or frozen, Drumsticks | With bone, With skin, (about 3.7 oz each) to cooked, boned, chicken meat with skin | 49
Chicken Parts, fresh or frozen, Drumsticks | With bone, With skin, (about 3.7 oz each) to cooked, boned, chicken meat without skin | 41
Chicken Parts, fresh or frozen, Drumsticks | With bone, Without skin, (about 2.5 oz each) to cooked, boned, chicken meat | 47
Chicken Parts, fresh or frozen, Leg Quarters | With bone, With Skin, (10.2 oz each) to cooked, boned, chicken meat with skin | 42
Chicken Parts, fresh or frozen, Leg Quarters | With bone, With Skin, (9.5 oz each) to cooked, boned, chicken meat with skin | 42
Chicken Parts, fresh or frozen, Leg Quarters | With bone, Without skin, (about 7.0 oz each) to cooked, boned, chicken meat | 45
Chicken Parts, fresh or frozen, Thighs | Thighs (boneless, without skin) to trimmed, cooked chicken thigh meat | 63
Chicken Parts, fresh or frozen, Thighs | Thighs (boneless, without skin) to trimmed, raw, ready to cook chicken thigh meat | 88
Chicken Parts, fresh or frozen, Thighs | With backs, With bone, With skin, (about 8.7 oz each) to cooked, boned, chicken with skin | 42
Chicken Parts, fresh or frozen, Thighs | With backs, With bone, With skin, (about 8.7 oz each) to cooked, boned, chicken without skin | 33
Chicken Parts, fresh or frozen, Thighs | With bone, With skin, (about 4.0 oz each) to cooked, boned, chicken meat with skin | 52
Chicken Parts, fresh or frozen, Thighs | With bone, With skin, (about 4.0 oz each) to cooked, boned, chicken meat without skin | 43
Chicken Parts, fresh or frozen, Thighs | With bone, Without skin, (about 2.8 oz each) thawed to cooked, boned, chicken meat | 53
Chicken Parts, fresh or frozen, Wing Drumettes | (First section of wing), With bone, With skin to cooked, boned, chicken meat with skin | 36
Chicken Parts, fresh or frozen, Wing Portions | (Two sections of wing without tip), With bone, With skin to cooked, boned, chicken meat without skin | 24
Chicken Parts, fresh or frozen, Wings | Whole, With bone, With skin, (about 3.1 oz each) to cooked, boned, chicken meat with skin | 34
Chicken Parts, fresh or frozen, Wings | Whole, With bone, With skin, (about 3.1 oz each) to cooked, boned, chicken meat without skin | 26
Chicken Products, Chicken a La King | as purchased to cooked chicken meat with skin | 20
Chicken Products, Chicken Barbeque, Minced | as purchased to cooked chicken meat with skin | 40
Chicken Products, Chicken Chili | as purchased to cooked chicken meat with skin | 28
Chicken Products, Chicken Chili with Beans | as purchased to cooked chicken meat with skin | 17
Chicken Products, Chicken Hash | as purchased to cooked chicken meat with skin | 30
Chicken Products, Chicken Salad | as purchased to cooked chicken meat with skin | 25
Chicken Products, Chicken with Gravy | as purchased to cooked chicken meat with skin | 35
Chicken Products, Chicken with Noodles or Dumplings | as purchased to cooked chicken meat with skin | 15
Chicken Products, Creamed Chicken | as purchased to cooked chicken meat with skin | 20
Chicken, Boneless, fresh or frozen | With skin in natural proportions to cooked chicken meat with skin | 70
Chicken, Boneless, fresh or frozen, Tenders | Tenderloins, (boneless chicken breast pieces without skin) to cooked chicken meat | 73
Chicken, canned | Boned to heated, drained chicken meat with skin | 92
Chicken, canned | Boned, Solid pack to cooked chicken meat with skin | 93
Chicken, cooked, frozen, Diced or Pulled | no skin, wing meat, neck meat, giblet, or kidneys, Includes USDA Foods to cooked chicken meat | 100
Chicken, Ground, frozen | With skin in natural proportions to cooked chicken meat with skin | 70
Chicken, Whole, fresh or frozen | With Neck and Giblets to cooked, boned, chicken meat without skin, excluding neck meat and giblets | 36
Chicken, Whole, fresh or frozen | With Neck and Giblets to cooked, boned, chicken meat without skin, with neck meat and giblets | 41
Chicken, Whole, fresh or frozen | Without neck and giblets to cooked, boned, chicken meat with skin | 44
Chicken, Whole, fresh or frozen | Without neck and giblets to cooked, boned, chicken meat without skin | 36
Game, Buffalo | Ground, (Similar to Bison) to cooked, drained lean buffalo | 72
Game, Goat | Roast to cooked, trimmed, sliced lean goat | 50
Game, Ostrich | Medallions to cooked lean ostrich | 70
Game, Venison (Deer) | Ground, (Like IMPS #996), (Similar to Sitka, Elk) to cooked, drained lean venison | 72
Game, Venison (Elk) | Ground to cooked, drained lean elk | 67
Lamb, Chops, fresh or frozen | Shoulder chops, With bone, (Similar to Sheep) to cooked, lean lamb | 46
Lamb, Ground, frozen | as purchased to cooked, drained lean lamb | 64
Lamb, Leg Roast, fresh or frozen | Without bone, (Similar to Sheep) to cooked lean lamb | 61
Lamb, Shoulder Roast, fresh or frozen | Without bone, (Similar to Sheep) to cooked lean lamb | 54
Lamb, Stew Meat, fresh or frozen | Without bone, (Similar to Sheep) to cooked lean lamb | 65
Mutton, Chops, fresh or frozen | Shoulder chops, With bone to cooked, lean mutton | 58
Mutton, Ground, fresh or frozen | as purchased to cooked, drained lean mutton | 61
Mutton, Stew Meat, fresh or frozen | Without bone to cooked lean mutton | 74
Pork Leg (Fresh Ham), fresh or frozen | Inside roast, Without bone, Practically-free-of-fat, (Like IMPS #402F), Includes USDA Foods to cooked, trimmed, sliced lean meat | 54
Pork Leg (Fresh Ham), fresh or frozen | Outside, Roast, Without bone, Practically-free-of-fat, (Like IMPS #402E), Includes USDA Foods to cooked, trimmed, sliced lean meat | 58
Pork Leg (Fresh Ham), fresh or frozen | Pork leg tip, Without bone, Practically-free-of-fat, (Like IMPS #402H) to cooked lean meat | 62
Pork Leg (Fresh Ham), fresh or frozen | Short shank, With bone, (Like IMPS #401A) to cooked, trimmed, boned, sliced lean meat | 45
Pork Liver, fresh or frozen | Whole, Untrimmed, (Like IMPS #710) to cooked, trimmed, sliced pork liver | 78
Pork Loin Chops, fresh or frozen | With bone, 1/4-inch trim to cooked lean meat | 45
Pork Loin Chops, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #1413) to cooked, trimmed, sliced lean meat | 59
Pork Loin Chops, fresh or frozen | Without bone, Practically-free-of-fat, (Like IMPS #1413) to cooked lean meat | 70
Pork Loin End Chops, fresh or frozen | With bone, 1/4-inch trim, (Like IMPS #1410B) to cooked, trimmed, boned sliced lean meat | 35
Pork Loin End Chops, fresh or frozen | With bone, Practically-free-of-fat, (Like IMPS #1410B) to cooked, boned, trimmed, sliced lean meat | 41
Pork Loin End Chops, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #1413B) to cooked, trimmed, sliced lean meat | 53
Pork Loin End Chops, fresh or frozen | Without bone, Practically-free-of-fat, (Like IMPS #1413B) to cooked lean meat | 67
Pork Loin Roast, fresh or frozen | Center cut, 11 Ribs, With bone, 1/4-inch trim, (Like IMPS #412C) to cooked, boned, trimmed, sliced lean meat | 33
Pork Loin Roast, fresh or frozen | Center cut, 11 Ribs, With bone, Practically-free-of-fat, (Like IMPS #412C) to cooked, boned, trimmed, sliced lean meat | 51
Pork Loin Roast, fresh or frozen | Center cut, 11 Ribs, Without bone, 1/4-inch trim, (Like IMPS #412E) to cooked, trimmed, sliced lean meat | 62
Pork Loin Roast, fresh or frozen | With bone, 1/4-inch trim, (Like IMPS #410) to cooked, trimmed, boned, sliced lean meat | 48
Pork Loin Roast, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #413) to cooked, trimmed, sliced lean meat | 58
Pork Loin Roast, fresh or frozen | Without bone, Practically-free-of-fat, (Like IMPS #413) to cooked, trimmed, sliced lean meat | 64
Pork Sausage, fresh or frozen | Bulk, Link, or Patty, Market Style, Raw to cooked lean meat | 47
Pork Sausage, fresh or frozen | Italian style, no more than 35% fat, (3% water maximum), Raw, (Like IMPS #818) to cooked, drained Italian sausage | 62
Pork Shoulder, Boston Butt, fresh or frozen | With bone, 1/4-inch trim, (Like IMPS #406) to cooked, boned, trimmed, sliced lean meat | 52
Pork Shoulder, Boston Butt, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #406A) to cooked lean meat | 60
Pork Shoulder, Picnic, fresh or frozen | Cushion, Without bone, Practically-free-of-fat, (Like IMPS #405B) to cooked, sliced lean meat | 65
Pork Shoulder, Picnic, fresh or frozen | With Bone, 1/4-inch trim, (Like IMPS #405) to cooked, boned, trimmed, sliced lean meat | 43
Pork Shoulder, Picnic, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #405A), Includes USDA Foods to cooked, trimmed, sliced, lean meat | 57
Pork Sirloin Roast, fresh or frozen | Without bone, 1/4-inch trim, (Like IMPS #414A) to cooked, sliced lean meat | 62
Pork Sirloin Roast, fresh or frozen | Without bone, Practically-free-of-fat, (Like IMPS #414A) to cooked, sliced, lean meat | 57
Pork Spareribs, fresh or frozen | as purchased to cooked lean meat | 39
Pork Steak, fresh or frozen | Cubed, (Like IMPS #1400) to cooked lean meat | 65
Pork Steak, fresh or frozen | Flaked and Formed, 4 oz raw steaks, (Like IMPS #1438) to cooked lean meat | 68
Pork Stew Meat, fresh or frozen | Composite of trimmed retail cuts, Without bone, 1/4-inch trim, (Like IMPS #435A) to cooked, trimmed, drained lean meat | 58
Pork Stomach (Maws), fresh or frozen | Scalded, (Like IMPS #729) to cooked, drained pork stomach | 71
Pork, canned | Pork with Natural Juices, Includes USDA Foods to heated, drained pork | 51
Pork, ground, canned | Pork with Natural juices, Includes USDA Foods to heated meat | 73
Pork, Ground, fresh or frozen | no more than 10% fat, (Like IMPS #496) to cooked lean meat | 76
Pork, Ground, fresh or frozen | no more than 15% fat, (Like IMPS #496) to cooked lean meat | 75
Pork, Ground, fresh or frozen | no more than 20% fat, (Like IMPS #496) to cooked lean meat | 74
Pork, Ground, fresh or frozen | no more than 24% fat, (Like IMPS #496) to cooked lean meat | 73
Pork, Ground, fresh or frozen | no more than 26% fat, (Like IMPS #496) to cooked lean meat | 72
Pork, Ground, fresh or frozen | no more than 30% fat, Market Style, (Like IMPS #496) to cooked lean meat | 70
Pork, Heart, fresh or frozen | Trimmed to cooked pork heart | 57
Pork, Heart, fresh or frozen | Untrimmed to cooked, trimmed pork heart | 51
Pork, Mild Cured, canned, Ham | as purchased to cooked lean meat | 64
Pork, Mild Cured, Fully Cooked, chilled or frozen, Ham, Water added | Boiled, Without bone, (Like IMPS #508 Style C) to cooked lean meat (Protein Fat Free value of 17.0) | 82
Pork, Mild Cured, Fully Cooked, chilled or frozen, Ham, Water added | Smoked, Rolled Fully cooked, (Like IMPS #505 Style C), Includes USDA Foods to cooked lean meat (Protein Fat Free value of 17.0) | 82
Pork, Mild Cured, Fully Cooked, chilled or frozen, Ham, With natural juices | Boiled, Without bone, (Like IMPS #508 Style B) to cooked lean meat (Protein Fat Free value of 18.5) | 90
Pork, Mild Cured, Fully Cooked, chilled or frozen, Ham, With natural juices | Smoked, Without bone, (Like IMPS #509 Style B) to cooked lean meat (Protein Fat Free value of 18.5) | 90
Pork, Mild Cured, Fully Cooked, chilled or frozen, Pork Shoulder Boston butt, Water added | Without bone, Smoked, Special, (Like IMPS #531 Style C) to cooked pork shoulder water added (Protein Fat Free Value of 16.5) | 72
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Canadian bacon | as purchased to cooked lean meat | 69
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Ham | Without bone to cooked lean meat | 63
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Pork shoulder, Boston butt | With bone to cooked lean meat | 54
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Pork shoulder, Boston butt | Without bone to cooked lean meat | 60
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Pork shoulder, Picnic | With bone to cooked lean meat | 42
Pork, Mild Cured, Ready-to-cook, chilled or frozen, Pork shoulder, Picnic | Without bone to cooked lean meat | 53
Seafood, chilled or frozen, Mackerel | Smoked, Cooked, Whole, Split, With Bone, With Skin to deheaded, skinned, boned, mackerel | 61
Seafood, cooked, frozen, Shrimp | Peeled, Deveined, All sizes except for salad size thawed to ready-to-eat shrimp | 100
Seafood, cooked, frozen, Shrimp | Peeled, Deveined, All sizes except for salad size to thawed, ready-to-eat shrimp | 83
Seafood, cooked, frozen, Shrimp | Peeled, Deveined, or Undeveined, Salad size, (150-200 count/lb) to thawed shrimp | 80
Seafood, fresh or frozen, Clams | Minced to cooked clams | 66
Seafood, fresh or frozen, Clams | Shucked, Drained, (Similar to Mussels) to cooked clams | 50
Seafood, fresh or frozen, Crab | Meat, Cooked to heated crab meat | 97
Seafood, fresh or frozen, Crawfish | Tail meat, Peeled and Deveined, Cooked to heated crawfish tail meat | 90
Seafood, fresh or frozen, Fish Fillets | as purchased to cooked fish | 70
Seafood, fresh or frozen, Fish Steaks | Cross cut, With bone to cooked fish | 66
Seafood, fresh or frozen, Halibut | With skin to baked fish | 80
Seafood, fresh or frozen, Halibut | With skin to steamed fish | 77
Seafood, fresh or frozen, Oysters | Shucked, Drained to cooked oysters | 50
Seafood, fresh or frozen, Shrimp | In shell, Deheaded, Undeveined to cooked shrimp | 54
Seafood, fresh or frozen, Shrimp | Peeled, Deveined to cooked shrimp | 62
Seafood, fresh or frozen, Shrimp | Peeled, Undeveined, 60/70 count/lb, (medium) to cooked shrimp | 72
Seafood, fresh or frozen, Walleye | With skin to baked fish | 72
Seafood, fresh or frozen, Walleye | With skin to steamed fish | 76
Seafood, fresh or frozen, White Perch | With skin to baked fish | 70
Seafood, fresh or frozen, White Perch | With skin to steamed fish | 72
Seafood, fresh or frozen, Whitefish | With skin to baked fish | 78
Seafood, fresh or frozen, Whitefish | With skin to steamed fish | 80
Seafood, fresh, Crawfish | Tail meat, Peeled and Deveined, Cooked to heated crawfish tail meat | 90
Seafood, fresh, Crawfish | Whole, In shell, Live to cooked, shelled crawfish tail meat | 8
Seafood, fresh, Mussels | In shell, Live to cooked mussels, beard and shell removed | 29
Seafood, frozen, Catfish Fillet | as purchased to cooked catfish | 84
Seafood, frozen, Fish Portions | Fried, battered, (45 percent fish), (Not from minced fish), 2 oz portion to cooked fish | 37
Seafood, frozen, Fish Portions | Fried, battered, (45 percent fish), (Not from minced fish), 3 oz portion to cooked fish | 37
Seafood, frozen, Fish Portions | Fried, breaded, (65 percent fish), (Not from minced fish), 2 oz portion to cooked fish | 54
Seafood, frozen, Fish Portions | Fried, breaded, (65 percent fish), (Not from minced fish), 3 oz portion to cooked fish | 54
Seafood, frozen, Fish Portions | Fried, breaded, (65 percent fish), (Not from minced fish), 4 oz portion to cooked fish | 54
Seafood, frozen, Fish Portions | Raw, breaded, (75 percent fish), (Not from minced fish), 2 oz portion to cooked fish | 58
Seafood, frozen, Fish Portions | Raw, breaded, (75 percent fish), (Not from minced fish), 3 oz portion to cooked fish | 58
Seafood, frozen, Fish Portions | Raw, breaded, (75 percent fish), (Not from minced fish), 4 oz portion to cooked fish | 58
Seafood, frozen, Fish Portions | Raw, unbreaded, (not from minced fish), 2 oz portion to cooked fish | 78
Seafood, frozen, Fish Portions | Raw, unbreaded, (not from minced fish), 3 oz portion to cooked fish | 78
Seafood, frozen, Fish Portions | Raw, unbreaded, (not from minced fish), 4 oz portion to cooked fish | 78
Seafood, frozen, Fish Sticks | Fried, breaded, (60 percent fish), (Not from minced fish), 1 oz stick to cooked fish | 49
Seafood, frozen, Fish Sticks | Raw, breaded, (72 percent fish), (Not from minced fish), 1 oz stick to cooked fish | 56
Seafood, frozen, Scallops | as purchased to cooked scallops | 53
Seafood, frozen, Squid, Calamari | Rings only to cooked squid | 67
Seafood, pouch pack, Salmon | Without bone, Without skin, Water-packed, (Similar to Red, Sockeye Salmon) to drained salmon | 86
Seafood, smoked, Salmon | With skin, vacuum sealed with brine, Ready-to-serve to heated smoked salmon without skin | 66
Seafood, smoked, Salmon | With skin, vacuum sealed with brine, Ready-to-serve to ready-to-eat salmon without skin | 71
Turkey giblets, fresh or frozen, Gizzards | as purchased to cooked whole gizzards | 57
Turkey giblets, fresh or frozen, Hearts | as purchased to cooked hearts | 57
Turkey giblets, fresh or frozen, Livers | as purchased to cooked livers | 72
Turkey Ham, fully cooked, chilled or frozen | 15% added ingredients to cooked turkey | 59
Turkey Ham, fully cooked, chilled or frozen | as purchased to cooked turkey | 70
Turkey parts, fresh or frozen, Turkey Backs | With bone, Ready-to-cook to cooked turkey with skin | 43
Turkey parts, fresh or frozen, Turkey Backs | With bone, Ready-to-cook to cooked turkey without skin | 34
Turkey parts, fresh or frozen, Turkey Breasts | Whole or Halves, With bone to cooked turkey with skin | 64
Turkey parts, fresh or frozen, Turkey Breasts | Whole or Halves, With bone to cooked turkey without skin | 57
Turkey parts, fresh or frozen, Turkey Drumsticks | With bone to cooked turkey with skin | 48
Turkey parts, fresh or frozen, Turkey Drumsticks | With bone to cooked turkey without skin | 44
Turkey parts, fresh or frozen, Turkey Halves | With bone to cooked turkey with skin | 53
Turkey parts, fresh or frozen, Turkey Halves | With bone to cooked turkey without skin | 46
Turkey parts, fresh or frozen, Turkey Leg Quarters | With bone to cooked turkey with skin | 53
Turkey parts, fresh or frozen, Turkey Leg Quarters | With bone to cooked turkey without skin | 48
Turkey parts, fresh or frozen, Turkey Necks | With bone to cooked turkey | 48
Turkey parts, fresh or frozen, Turkey Thighs | With bone to cooked turkey with skin | 54
Turkey parts, fresh or frozen, Turkey Thighs | With bone to cooked turkey without skin | 50
Turkey parts, fresh or frozen, Turkey Wings | With bone, Whole to cooked turkey without skin | 33
Turkey Products, Barbecue, minced | as purchased to cooked turkey | 40
Turkey Products, Creamed Turkey | as purchased to cooked turkey | 20
Turkey Products, Turkey A La King | as purchased to cooked turkey | 20
Turkey Products, Turkey Chili | as purchased to cooked turkey | 28
Turkey Products, Turkey Chili with Beans | as purchased to cooked turkey | 17
Turkey Products, Turkey Hash | as purchased to cooked turkey | 30
Turkey Products, Turkey Salad | as purchased to cooked turkey | 25
Turkey Products, Turkey with Gravy | as purchased to cooked turkey | 35
Turkey Products, Turkey with Noodles or Dumplings | as purchased to cooked turkey | 15
Turkey Roast, fresh or frozen | Without bone, USDA Foods only to cooked turkey with skin | 66
Turkey, Boneless, fresh or frozen | With skin in natural proportions to cooked turkey with skin | 70
Turkey, Canned, Boned Turkey | as purchased to cooked turkey with skin | 88
Turkey, Canned, Boned Turkey | Solid Pack to cooked turkey with skin | 93
Turkey, Canned, Boned Turkey | With Broth to cooked turkey with skin | 78
Turkey, cooked, frozen, Diced or Pulled | Light and dark meat in natural proportions, (no skin, wing meat, neck meat, giblets or kidney) to cooked turkey | 100
Turkey, Ground, fresh or frozen | With skin in natural proportions to cooked, drained turkey | 70
Turkey, Whole, fresh or frozen | With Neck and Giblets, (Similar to Wild Turkey, Grouse and Pheasant) to cooked turkey with skin without meat from neck and giblets | 48
Turkey, Whole, fresh or frozen | With Neck and Giblets, (Similar to Wild Turkey, Grouse and Pheasant) to cooked turkey without skin, giblets and meat from neck | 42
Turkey, Whole, fresh or frozen | Without Neck and Giblets, (Similar to Wild Turkey, Grouse, and Pheasant) to cooked turkey with skin | 53
Turkey, Whole, fresh or frozen | Without Neck and Giblets, (Similar to Wild Turkey, Grouse, and Pheasant) to cooked turkey without skin | 47
Veal, Cutlets, fresh or frozen | Cutlets from leg, Without bone to cooked lean meat | 54
Veal, Ground, fresh or frozen | No more than 16% fat to cooked lean meat | 79
Veal, Heart, fresh or frozen | Trimmed to cooked heart | 59
Veal, Liver, fresh or frozen | Trimmed to cooked liver | 68
Veal, Roast, fresh or frozen, Chuck Roast | Without bone to cooked lean meat | 59
Veal, Roast, fresh or frozen, Leg Roast | Without bone to cooked lean meat | 61
Veal, Steak, fresh or frozen, Flaked and formed | 4 oz raw weight, (Like IMPS #1338) to cooked lean meat | 69
Veal, Stew Meat, fresh or frozen | Without bone to cooked lean meat | 65
Artichokes, fresh | 36 count (large), Untrimmed, Whole to cooked, drained artichoke | 23
Artichokes, frozen | Hearts to cooked, drained artichoke | 99
Asparagus, fresh | Whole to cooked asparagus | 50
Asparagus, fresh | Whole to ready-to-cook trimmed, raw asparagus | 53
Avocados, fresh | All sizes, Whole to ready-to-serve raw avocado | 67
Avocados, fresh | California, 48 count (approx. 2.5-inch width by 3.5-inch length), Whole to ready-to-serve, raw, peeled avocado | 69
Avocados, fresh | Florida, (approx. 3.5-inch width by 4.75-inch length), Whole to ready-to-serve, raw, peeled, sliced | 59
Bean Sprouts, Fresh | Mung to parboiled bean sprouts | 89
Bean Sprouts, Fresh | Soybean to parboiled | 95
Beans, Black-eyed (or Peas), fresh | Shelled in pod to ready-to-cook beans | 51
Beans, Green, Flat Italian, frozen | Whole to cooked, drained beans | 91
Beans, Green, fresh | Trimmed, Whole Ready-to-use to cooked, drained beans | 86
Beans, Green, fresh | Trimmed, Whole Ready-to-use to cooked, drained, cut beans | 89
Beans, Green, fresh | Trimmed, Whole Ready-to-use to ready-to-cook beans | 100
Beans, Green, fresh | Untrimmed, Whole to ready-to-cook beans | 88
Beans, Green, frozen | Whole to cooked vegetable | 88
Beans, Lima, fresh | Shelled, Whole in pod to ready-to-cook beans | 44
Beans, Soy, fresh (Edamame) | Whole, In shell in pod to blanched, shelled beans | 65
Beans, Wax, fresh | Whole, untrimmed to ready-to-cook cut beans | 95
Beet Greens, fresh | Untrimmed to ready-to-cook beet greens | 48
Beets, fresh | without tops to cooked sliced beets | 73
Beets, fresh | without tops to pared beets | 77
Bok Choy, Fresh | Whole to ready-to-serve bok choy | 77
Breadfruit, fresh | Guatemalan to cooked, mashed vegetable | 60
Broccoli, fresh | Florets to trimmed cooked, broccoli florets | 63
Broccoli, fresh | Florets, Trimmed, Ready-to-use to ready-to-cook broccoli | 100
Broccoli, fresh | Slaw, Ready-to-use to ready-to-serve or -cook broccoli slaw | 100
Broccoli, fresh | Spears, Trimmed, Ready-to-use to cooked broccoli | 100
Broccoli, fresh | Spears, Trimmed, Ready-to-use to ready-to-cook broccoli | 100
Broccoli, fresh | Untrimmed to ready-to-cook broccoli | 81
Broccoli, frozen | Florets, Trimmed Includes USDA Foods, No salt added to trimmed, cooked broccoli florets | 99
Broccoli, frozen | Spears to cooked broccoli | 90
Broccolini | Fresh to trimmed, cooked broccolini | 88
Brussels Sprouts, Fresh | Trimmed ready-to-use to ready-to-serve Brussels sprouts | 100
Brussels Sprouts, Fresh | Trimmed ready-to-use to steamed Brussels sprouts | 100
Brussels Sprouts, Fresh | Whole to ready-to-cook | 76
Cabbage, Celery, or Napa fresh | Untrimmed to ready-to-serve, raw cabbage | 93
Cabbage, fresh | Green, Shredded, Ready-to-use to ready-to-serve raw, shredded cabbage | 100
Cabbage, fresh | Green, Untrimmed, Whole to cooked cabbage wedges | 82
Cabbage, fresh | Green, Untrimmed, Whole to ready-to-cook or -serve raw cabbage | 87
Cabbage, red, fresh | Shredded Ready-to-use to ready-to-serve raw, shredded cabbage | 100
Cabbage, red, fresh | Whole Untrimmed to ready-to-cook or serve raw chopped cabbage | 64
Cabbage, red, fresh | Whole Untrimmed to ready-to-cook or serve raw, shredded cabbage | 83
Cactus (Nopales), fresh | Leaves (or petals), Unpeeled, With thorns to unpeeled, thorns removed, diced, cooked, drained cactus | 96
Cactus (Nopales), fresh | Leaves (or petals), Unpeeled, Without thorns to ready-to-cook diced cactus | 99
Carrots, fresh | Baby, Ready-to-use to cooked carrots | 97
Carrots, fresh | Baby, Ready-to-use to ready-to-serve raw carrots | 100
Carrots, fresh | Shredded, Ready-to-use to cooked carrots | 92
Carrots, fresh | Shredded, Ready-to-use to shredded carrots ready-to-use (about 4-7/8 cups) | 100
Carrots, fresh | Sliced, Peeled, Ready-to-use to ready-to-serve or-cook carrot | 100
Carrots, fresh | Sticks, Ready-to-use (1/2-inch by 4-inch) to carrot sticks | 100
Carrots, fresh | Without tops to cooked, sliced carrots | 76
Carrots, fresh | Without tops to ready-to-cook, or serve raw carrot sticks | 70
Carrots, fresh | Without tops to trimmed, peeled carrots | 83
Carrots, fresh | Without tops to trimmed, peeled, shredded carrot | 83
Carrots, fresh | Without tops to trimmed, peeled, shredded, cooked carrot | 79
Carrots, fresh | Without tops to trimmed, peeled, sliced carrots | 83
Carrots, frozen | Diced to cooked, drained, diced carrots | 90
Carrots, frozen | Sliced, Includes USDA Foods (No salt added) to cooked, sliced, drained carrots | 95
Carrots, puree | as purchased to carrot puree | 100
Cassava (Yuca), fresh | Whole to peeled, cooked, 4 to 5-inch chunks | 76
Cauliflower, fresh | Florets, Ready-to-Use to ready-to-cook or -serve cauliflower | 100
Cauliflower, fresh | Whole, Trimmed to cooked cauliflower | 61
Cauliflower, fresh | Whole, Trimmed to ready-to-cook or -serve raw cauliflower | 62
Celery, fresh | Diced, Ready-to-use to ready-to-cook or -serve raw celery | 100
Celery, fresh | Sticks, Ready-to-use (1/2-inch by 4-inch) to ready-to-serve raw celery | 100
Celery, fresh | Trimmed to cooked celery | 74
Celery, fresh | Trimmed to ready-to-cook or -serve raw celery | 83
Chayote, Mirliton, fresh | Whole, Unpeeled to ready-to-serve, raw pitted, sliced chayote | 96
Chayote, Mirliton, fresh | Whole, Unpeeled to ready-to-serve, raw, pitted, sliced chayote | 96
Chayote, Mirliton, fresh | Whole, Unpeeled to unpeeled, pitted, sliced, cooked chayote | 88
Chicory, fresh | (Similar to Dandelion Greens) to ready-to-serve raw chicory | 89
Cilantro, fresh | Coriander to trimmed, chopped, ready-to-serve cilantro | 84
Collard Greens, fresh | Untrimmed to ready-to-cook collard leaves | 57
Collard Greens, fresh | Untrimmed to ready-to-cook collard leaves and stems | 74
Corn, fresh | With husks (5 to 6-inch length), Medium, (Similar to Native White Corn and Native Whole Blue Corn) to raw cut corn | 34
Corn, fresh | Without husks (5 to 6-inch length), Medium, (Similar to Native White Corn and Native Whole Blue Corn) to raw cut corn | 54
Corn, frozen | Corn on the cob, 3-inch ear (cobbette) to edible portion cooked corn | 53
Corn, frozen | Corn on the cob, 5-1/4-inch ear (medium) to edible portion cooked corn | 52
Corn, frozen | Whole Kernel, Includes USDA Foods (No salt added) to ready-to-serve raw tempered corn | 99
Cucumbers, fresh | Whole, Unpared to ready-to-serve raw, pared cucumber sticks | 81
Cucumbers, fresh | Whole, Unpared to ready-to-serve raw, pared, sliced cucumber | 84
Cucumbers, fresh | Whole, Unpared to ready-to-serve raw, unpared cucumber sticks | 98
Cucumbers, fresh | Whole, Unpared to ready-to-serve raw, unpared, diced cucumber | 98
Eggplant, fresh | Whole to ready-to-cook eggplant | 81
Endive or Escarole, fresh | Whole to ready-to-serve raw endive (escarole) | 78
Grape Leaves, fresh | Whole with stem to cooked, steamed grape leaves without stem | 80
Jicama (Yam Bean), fresh | Whole to cooked jicama strips | 87
Jicama (Yam Bean), fresh | Whole to de jicama cortada en juliana, cruda, pelada, lista para servir | 89
Jicama (Yam Bean), fresh | Whole to ready-to- serve or -cook raw peeled, julienned jicama strips | 89
Kale, fresh | Trimmed, With stem, Ready-to-use to ready-to-cook, stemmed kale leaves | 73
Kale, fresh | Trimmed, With stem, Ready-to-use to stemmed, chopped, cooked kale | 77
Kale, fresh | Trimmed, Without stem to ready-to-cook | 100
Kale, fresh | Untrimmed to ready-to-cook | 67
Kohlrabi, fresh | Untrimmed to ready-to-cook, pared kohlrabi | 45
Kohlrabi, fresh | Whole, With leaves and stems to ready-to-serve or -cook, pared kohlrabi chunks | 82
Kohlrabi, fresh | Whole, With leaves and stems to ready-to-serve or cook, pared kohlrabi | 73
Lettuce, fresh | Dark Green Leafy (loose lettuce), Untrimmed to ready-to-serve raw lettuce | 66
Lettuce, fresh | Iceberg, Head, Cleaned and Cored, Ready-to-Use to ready-to-serve lettuce | 100
Lettuce, fresh | Iceberg, Head, Untrimmed to ready-to-serve shredded lettuce | 76
Lettuce, fresh | Mixed greens (equal amounts of iceberg and romaine with shredded carrots and red cabbage) to ready-to-serve lettuce | 100
Lettuce, fresh | Romaine, Untrimmed to ready-to-serve raw lettuce | 64
Lettuce, fresh | Salad mix (mostly iceberg, some romaine with shredded carrot and red cabbage) to ready-to-serve lettuce | 100
Malanga (Taro), fresh | Whole to ready-to-cook, peeled diced taro | 89
Mushrooms, fresh | Slices, Ready-to-use to ready-to-serve mushrooms | 100
Mushrooms, fresh | Whole to cooked, sliced mushrooms | 43
Mushrooms, fresh | Whole to ready-to-cook mushrooms | 98
Mushrooms, fresh | Whole to trimmed, chopped, cooked mushrooms | 93
Mushrooms, fresh | Whole to trimmed, chopped, ready-to-cook mushrooms | 97
Mushrooms, frozen | Slices to ready-to-serve, tempered mushrooms | 90
Mushrooms, IQF | as purchased to IQF mushrooms, cooked | 57
Mustard Greens, fresh | Trimmed, Without Stems to ready-to-serve or -cook greens | 99
Mustard Greens, fresh | Untrimmed to ready-to-cook greens | 93
Okra, fresh | Whole to ready-to-cook okra | 87
Olives, frozen | Ripe, 1/4-inch slices to ready-to-serve tempered olives | 99
Onions, green, fresh | Whole to ready-to-serve raw onions without tops | 37
Onions, green, fresh | Whole to ready-to-serve, raw onions with tops | 83
Onions, Mature, fresh | All sizes, Whole to cooked onion | 78
Onions, Mature, fresh | All sizes, Whole to ready-to-serve or -cook raw onion | 88
Onions, Mature, fresh | Diced (1/4-inch), Ready-to-use, Prepackaged to ready-to-serve or - cook, raw, diced onion | 100
Onions, Mature, fresh | Diced (approx. ¼-inch), Ready-to-use to cooked, diced onion | 69
Onions, Mature, fresh | Diced, Ready-to-use to ready-to-serve or -cook, raw | 100
Onions, Mature, fresh | Sliced (approx. 3/8-inch), Ready-to-use to cooked, sliced onion | 64
Onions, Mature, fresh | Sliced (approx. 3/8-inch, Ready-to-use to ready-to-serve or -cook, sliced, raw onion | 100
Onions, Mature, fresh | Sliced, Ready-to-use to ready-to-serve or -cook onion | 100
Onions, Mature, fresh | Yellow, Jumbo, Whole to peeled, sliced, cooked onion | 65
Onions, Mature, frozen | Chopped to cooked onion | 67
Onions, Mature, frozen | Chopped to ready-to-cook, thawed onion | 80
Parsley, fresh | Curly to ready-to-serve raw parsley | 92
Parsnips, fresh | Whole to ready-to-cook parsnips | 83
Peas, Green, fresh | Shelled in pod to ready-to-cook peas | 38
Peas, Green, frozen | Includes USDA Foods (No salt added) to cooked, drained peas | 98
Peas, Pigeon, Green, frozen | Immature to cooked, drained peas | 96
Peas, Sugar Snap, frozen | Whole to cooked, drained peas | 100
Peppers, Bell, fresh | Green or Yellow, Medium or Large, Whole to cooked peppers | 73
Peppers, Bell, fresh | Green or Yellow, Medium or Large, Whole to ready-to-serve or -cook raw peppers | 80
Peppers, Bell, fresh | Orange or Red, Medium or Large, Whole to cooked peppers | 73
Peppers, Bell, fresh | Orange or Red, Medium or Large, Whole to ready-to-serve or -cook raw peppers | 80
Peppers, Bell, frozen | Green or Yellow, Diced to thawed peppers | 100
Peppers, Bell, frozen | Orange or Red, Diced to thawed peppers | 100
Peppers, fresh | Cherry, Whole with stem to ready-to-serve or -cook raw pepper | 95
Peppers, Green Chilies, fresh | Anaheim Whole with stem to ready-to-serve, raw, stemmed, seeded, chopped chili peppers | 80
Peppers, Green Chilies, fresh | Jalapeno, Whole with stem to ready-to-serve raw whole peppers | 98
Peppers, Sweet, Fresh | Yellow, Orange, or Red, Mini, Whole to ready-to-serve or -cook raw mini peppers | 85
Plantain, fresh | Green to ready-to-cook peeled, sliced plantains | 62
Plantain, fresh | Ripe to ready-to-cook peeled, sliced plantains | 65
Potato Products, fresh | Raw, Shredded, Pre-portioned, 3.0 oz to cooked vegetable | 94
Potato Products, frozen | Circles (about 1-1/4-inch diameter by 9/16-inch height) to cooked | 75
Potato Products, frozen | Mashed to mashed potatoes | 100
Potato Products, frozen | Rounds, Mini Size to baked potato rounds (about 4.0 grams per piece) | 85
Potatoes, French Fries, frozen | Crinkle cut, Low moisture, Ovenable to baked French fries | 92
Potatoes, French Fries, frozen | Crinkle cut, Regular moisture, Includes USDA Foods to baked French fries | 81
Potatoes, French Fries, frozen | Curly (1/3-inch width) to baked French fries | 66
Potatoes, French Fries, frozen | Shoestring, Straight cut, Low moisture to baked French fries | 59
Potatoes, French Fries, frozen | Straight cut, Regular moisture, Ovenable, Includes USDA Foods to baked French fries | 63
Potatoes, fresh | Red, Whole to cooked potatoes | 97
Potatoes, fresh | White or Russet, 100 Count (approx. 8 oz each), Whole to baked potato with skin | 82
Potatoes, fresh | White or Russet, 120 Count (approx. 6 oz each), Whole to baked potato with skin | 82
Potatoes, fresh | White or Russet, 80 Count (approx. 10 oz each), Whole to baked potato with skin | 82
Potatoes, fresh | White or Russet, All sizes, Whole, Includes USDA Foods to baked potato without skin | 74
Potatoes, fresh | White or Russet, All sizes, Whole, Includes USDA Foods to cooked, unpeeled, diced potatoes | 99
Potatoes, fresh | White or Russet, All sizes, Whole, Includes USDA Foods to ready-to-cook pared potatoes | 81
Potatoes, frozen | Diced, Precooked to cooked potatoes | 83
Potatoes, frozen | Diced, Precooked to tempered potatoes | 100
Potatoes, frozen | Shells to baked potato shell | 90
Potatoes, frozen | Wedges, USDA Foods to baked potato | 71
Pumpkin, fresh | Whole to ready-to-cook pumpkin | 70
Radishes, Fresh | Without Tops to ready-to-serve raw radishes | 94
Rutabagas, fresh | Whole, (Similar to Bitterroot) to ready-to-cook rutabaga | 85
Spinach, fresh | Leaves (4-inch by 9-inch), Ready-to-use to ready-to-cook or -serve raw spinach | 100
Spinach, fresh | Partly trimmed, (Similar to Lambsquarters (White Goosefoot Leaves)) to ready-to-cook or -serve raw spinach | 88
Spinach, puree | as purchased to spinach puree | 100
Squash, summer, fresh | Yellow to cooked, sliced squash | 83
Squash, summer, fresh | Yellow to ready-to-cook squash | 95
Squash, summer, fresh | Yellow to ready-to-serve or -cook squash | 98
Squash, summer, fresh | Zucchini, Whole to cooked, 3/4 inch zucchini cubes | 86
Squash, summer, fresh | Zucchini, Whole to ready-to-serve or -cook raw (1/2 inch by 3 inch) squash sticks | 95
Squash, summer, fresh | Zucchini, Whole to ready-to-serve or -cook raw 1/4 inch zucchini slices | 96
Squash, summer, fresh | Zucchini, Whole to ready-to-serve or -cook raw 3/4 inch cubed zucchini | 95
Squash, Winter, fresh | Acorn, Whole to baked acorn squash flesh | 54
Squash, Winter, fresh | Acorn, Whole to ready-to-cook pared squash | 70
Squash, Winter, fresh | Acorn, Whole to ready-to-cook squash in skin | 87
Squash, Winter, fresh | Acorn, Whole to without seed, ready-to-cook squash | 90
Squash, Winter, fresh | Acorn, Whole to without seeds, ready-to-cook squash in skin | 90
Squash, Winter, fresh | Butternut, Whole to ready-to-cook pared squash | 84
Squash, Winter, fresh | Hubbard, Whole, (Similar to Hopi, Indian) to ready-to-cook pared squash | 64
Squash, Winter, fresh | Spaghetti, Whole to baked squash flesh | 51
Squash, Winter, fresh | Spaghetti, Whole to without seeds, ready-to-cook squash | 89
Squash, Winter, puree | Butternut to butternut squash puree | 100
Succotash, frozen | Corn and Green Beans to cooked, drained succotash or about 2-7/8 cups thawed | 95
Succotash, frozen | Corn and Lima Beans to cooked, drained succotash | 95
Succotash, frozen | Corn and Lima Beans to ready-to-serve thawed, unheated succotash | 100
Sweet Potatoes, fresh | Whole, Includes USDA Foods to baked sweet potato without skin | 61
Sweet Potatoes, fresh | Whole, Includes USDA Foods to peeled ready-to-cook sweet potatoes | 80
Sweet Potatoes, Fries, frozen | Crinkle Cut, Includes USDA Foods to baked sweet potato crinkle cut fries | 70
Sweet Potatoes, Fries, frozen | Straight Cut to baked sweet potato straight cut fries | 70
Sweet Potatoes, Fries, frozen | Waffle Cut to baked sweet potato waffle cut fries | 67
Sweet Potatoes, Fries, frozen | Wedge Cut to baked sweet potato wedge cut fries | 67
Sweet Potatoes, Fries, frozen, Puff | Puff to baked sweet potato puff fries | 76
Sweet Potatoes, frozen | Center cuts (approx. 1-inch thick by 1-3/4 to 2-inch diameter) to cooked sweet potatoes | 93
Sweet Potatoes, frozen | Center cuts (approx. 7/8 to 1-3/8-inch thick by 1- 1/4 to 1-3/4 inch diameter) to cooked sweet potatoes | 98
Sweet Potatoes, frozen | Cubes (approx. 3/4-inch x 3/4-inch x 1-inch), IQF, Includes USDA Foods (No salt added) to steamed sweet potatoes | 100
Sweet Potatoes, frozen | Mashed to cooked sweet potatoes | 99
Sweet Potatoes, frozen | Random cut chunks to cooked sweet potatoes | 95
Swiss Chard, fresh | Trimmed to ready-to-serve raw, chopped Swiss chard | 96
Swiss Chard, fresh | Untrimmed to ready-to-cook trimmed Swiss chard | 92
Tomatillos, fresh | Whole with stem to diced, cooked tomatillos | 82
Tomatillos, fresh | Whole with stem to ready-to-serve, stemmed, 1/2 inch diced tomatillos | 98
Tomatoes, fresh | Cherry, Whole with stem to stemmed, halved, ready-to-serve cherry tomatoes | 99
Tomatoes, fresh | Cherry, Whole with stem to stemmed, whole, ready-to-serve cherry tomatoes | 99
Tomatoes, fresh | Cherry, Whole without stem to halved, cooked cherry tomatoes | 94
Tomatoes, fresh | Cherry, Whole without stem to halved, ready-to-serve cherry tomatoes | 95
Tomatoes, fresh | Cherry, Whole without stem to halved, ready-to-serve or -cook cherry tomatoes | 95
Tomatoes, fresh | Cherry, Whole without stem to whole, ready- to serve cherry tomatoes) | 100
Tomatoes, fresh | Diced, Ready-to-use to cooked tomatoes | 85
Tomatoes, fresh | Diced, Ready-to-use to ready-to-serve or - cook tomatoes | 100
Tomatoes, fresh | Diced, Ready-to-use to ready-to-serve or -cook tomatoes | 100
Tomatoes, fresh | Grape, Whole without stem to halved, ready-to-serve grape tomatoes | 100
Tomatoes, fresh | Grape, Whole without stem to whole, ready-to-serve grape tomatoes | 100
Tomatoes, fresh | Large or Extra large (approx. 2-1/2-inch to 2- 3/4-inch diameter), Whole to sliced tomatoes (1/8 inch thick slices) | 86
Tomatoes, fresh | Small or Medium (approx. 2-1/8-inch to 2- 1/4-inch diameter), Whole to 1/8 inch sliced tomatoes | 87
Tomatoes, fresh | Whole, All sizes to ready-to-serve 1/2 inch tomato wedges | 98
Tomatoes, fresh | Whole, All sizes to ready-to-serve raw diced tomatoes | 87
Turnip Greens, fresh | Untrimmed to ready-to-cook turnip greens | 70
Turnips, fresh | Whole to ready-to-serve raw, pared turnip sticks | 83
Turnips, fresh | Without tops to ready-to-serve or -cook raw, pared turnip | 79
Turnips, fresh | Without tops, (Similar to Prairie Turnips, Wapato, Camas) to pared, cubed, cooked turnip | 78
Turnips, fresh | Without tops, (Similar to Prairie Turnips, Wapato, Camas) to ready-to-serve or -cook raw, pared turnip | 79
Vegetables, Mixed, frozen | Broccoli and cauliflower blend to cooked, drained mixed vegetables | 95
Vegetables, Mixed, frozen | Broccoli and cauliflower blend to ready-to-serve thawed mixed vegetables | 98
Vegetables, Mixed, frozen | California blend (broccoli, carrots, cauliflower) to cooked, drained mixed vegetables | 94
Vegetables, Mixed, frozen | California blend (broccoli, carrots, cauliflower) to ready-to-serve thawed mixed vegetables | 98
Vegetables, Mixed, frozen | Country/Midwest blend (carrots, corn, green beans) to cooked, drained mixed vegetables | 96
Vegetables, Mixed, frozen | Country/Midwest blend (carrots, corn, green beans) to ready-to-serve thawed, mixed vegetables | 99
Vegetables, Mixed, frozen | Four way (corn, green beans, peas, and carrots), Includes USDA Foods (No salt added) to cooked, drained mixed vegetables | 93
Vegetables, Mixed, frozen | Peppers and Onions, Includes USDA Foods (No salt added) to cooked, drained mixed vegetables | 86
Watercress, fresh | as purchased to ready-to-serve raw watercress | 92
Yautia (Tannier), fresh | Whole to peeled, diced, cooked yautia (tannier) (absorbs water during cooking) | 80
Yautia (Tannier), fresh | Whole to ready-to-serve, peeled, 1 inch, diced yautia (tannier) | 74
```
