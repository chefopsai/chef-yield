# Chef Yield

Find out how much to buy and what a usable pound costs.

![Fresh whole avocados, all sizes, yield 67% ready to serve raw. For 10 lb usable, buy 14.93 lb. At $4.00 per lb, a usable pound costs $5.97. USDA average. Test your own product.](docs/chef-yield.svg)

**Open the calculator: [https://chefopsai.github.io/chef-yield/](<https://chefopsai.github.io/chef-yield/>)**

The web calculator looks up USDA yields. Free. No sign-in, no app. Nothing you type leaves your device.

## What you get

- 625 yields from the USDA Food Buying Guide.
- In the AI versions, add your own tests by editing `yields.csv` or asking the AI. Your tests take priority for the same food and prep.
- If a yield is missing, it says “not on file.”
- Use it in your browser or with your AI.

## Get it

| Platform | Where to get it |
| --- | --- |
| Any phone or computer | [https://chefopsai.github.io/chef-yield/](<https://chefopsai.github.io/chef-yield/>) |
| Claude | [chef-yield-skill.zip](packages/dist/chef-yield-skill.zip) |
| ChatGPT work plans, Gemini, or Grok | [chef-yield-skill-flat.zip](packages/dist/chef-yield-skill-flat.zip) |
| ChatGPT personal plans or any chat that takes attachments | [chef-yield-any-chat.md](packages/dist/chef-yield-any-chat.md) |

See the [browser setup steps](web/README.md) or the [AI setup steps](packages/README.md).

- **iPhone.** Open the calculator in Safari, tap **Share**, then **Add to Home Screen**.
- **Android.** Open the calculator in your browser, open the browser menu, then tap **Add to Home screen**.

To save a file from GitHub, open its link and choose **Download raw file** near the top of the file page. Look for the down-arrow button.

## Try these

These answers use USDA Food Buying Guide averages.

- What’s the yield for fresh carrots bought without tops, then trimmed and peeled? **83%.**
- How much fresh, untrimmed broccoli do I buy for 10 lb ready to cook? **Buy 12.35 lb.**
- If fresh whole green onions cost $4.00 per lb, what does a usable pound cost when served raw without tops? **$10.81 per usable lb.**

## Test your own yield

Weigh the food as purchased. Trim it, then weigh what’s usable in the same unit. Divide the usable weight by the purchased weight and turn that into a percentage.

Sample test. Start with 5 lb and finish with 4 lb usable. **4 ÷ 5 = 80%.**

Put your tested percentage in the AI version you use. Edit `yields.csv` or ask the AI to record the test. See the [steps for keeping your numbers](packages/README.md#keep-your-numbers).

## Good to know

These USDA averages were made for school kitchens. There are few entries for whole fish and fine-dining cuts. Chef Yield is not affiliated with or endorsed by USDA.

Free under the [MIT License](LICENSE). USDA yield figures come from the USDA Food Buying Guide.
