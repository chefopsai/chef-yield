# Pick your platform

Menus change. Checked December 2026.

## Any phone or computer, no AI

Open [chef-yield.html](../web/chef-yield.html) in a browser. See the [device steps](../README.md) for opening a saved copy. Opening it from Files is unsupported on iPhone and iPad. Opening it locally on Android depends on the device.

## Claude

Turn on code execution. In the sidebar, choose **Plugins** → **Add** → **Upload plugin**, then select [chef-yield-skill.zip](dist/chef-yield-skill.zip).

## ChatGPT work plans

On Business, Enterprise, Healthcare or Edu, choose **Plugins** → **Skills** and upload [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip). An admin may have to allow it.

## ChatGPT personal plans

Make a Project, add [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) to its files, and start your chats in that Project.

## Gemini

On a computer, choose **Skills** → **Create** → **Upload** and select [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip). Upload works on the web and in the Mac app. [Open Gemini](https://gemini.google.com)

## Grok

Add [chef-yield-skill-flat.zip](dist/chef-yield-skill-flat.zip) as a skill, or attach [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) to a chat.

## Coding tools

For Codex, Gemini CLI, Cursor or Copilot, copy the [chef-yield folder](../chef-yield/) into `.agents/skills/`.

## Anything else

Attach [chef-yield-any-chat.md](dist/chef-yield-any-chat.md) and ask your yield question.

## Keep your numbers

On the web page, open **My yields** and choose **Export** to download `yields.csv`.

- **Installed from a ZIP.** Unzip your download and replace `yields.csv` beside `SKILL.md`. For Claude, zip the `chef-yield` folder itself. For ChatGPT, Gemini or Grok, zip the files inside the extracted folder so `SKILL.md` appears at the top. Upload the new ZIP using your platform's steps above.
- **Copied the skill folder.** Replace `yields.csv` beside `SKILL.md` in the folder you copied.
- **Using the text file.** Paste the CSV rows below the header in **My own yields**, then replace the file in your Project or attach the updated file to your chat.
