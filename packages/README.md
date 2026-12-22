# Pick your platform

Menus change. Checked December 2026.

## Any phone or computer

Open [https://chefopsai.github.io/chef-yield/](<https://chefopsai.github.io/chef-yield/>) in your browser.

For offline use, save [chef-yield.html](../web/chef-yield.html) and follow the [device steps](../web/README.md). Opening the saved file on Android depends on the device.

## Claude

Turn on code execution. In the sidebar, choose **Plugins** → **Add** → **Upload plugin**, then select [chef-yield-skill.zip](dist/chef-yield-skill.zip).

## ChatGPT work plans

On Business, Enterprise, Healthcare or Edu, choose **Plugins** → **Skills** and upload [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip). An admin may have to allow it.

## ChatGPT personal plans

Make a Project, add [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) to its files, and start your chats in that Project.

## Gemini

[Open Gemini](https://gemini.google.com/app) on a computer and choose **Skills** → **Create** → **Upload**, then select [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip). Upload works on the web and in the Mac app.

## Grok

Add [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip) as a skill, or attach [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) to a chat.

## Coding tools

For Codex, Gemini CLI, Cursor or Copilot, copy the [chef-yield folder](../chef-yield/) into `.agents/skills/`.

## Anything else

Attach [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) and ask your yield question.

## Keep your numbers

Keep your tests in `yields.csv`. Keep the header and add each test below it with the item, prep, yield percentage, source and date. If your AI gives you a CSV row, add it there. For a same-date correction to the same item and prep, replace that row. Before replacing a file, copy any rows that exist only in the old file into the new one, below the header.

- **Installed from a ZIP.** Unzip your download and update `yields.csv` beside `SKILL.md`. For Claude, zip the `chef-yield` folder itself. For ChatGPT, Gemini or Grok, zip the files inside the extracted folder so `SKILL.md` appears at the top. Upload the new ZIP using your platform's steps above.
- **Copied the skill folder.** Update `yields.csv` beside `SKILL.md` in the folder you copied.
- **Using the text file.** Paste the CSV rows below the header in **My own yields**, then replace the file in your Project or attach the updated file to your chat.
