# 9Pic AI for Claude

Run your 9Pic AI event photo galleries from Claude. Ask in plain words and Claude
uses your 9Pic AI account to do it.

## What it does

- See your organisations and roles, list and create events, rename them and change
  gallery settings.
- Add shared photo folders, import photos and follow processing.
- Preview photo processing with the photo count and credits it will use, then start
  it only after you confirm.
- Choose which products go live, such as photos or certificates, and open or close
  the event page.
- Import race results from Excel (.xlsx) or CSV into Certify certificates and Flow
  participant reels.
- Connect a race from your built-in timing connection, where your organisation has one,
  so results come in without a file.
- Set certificate designs from ready-made templates or your own artwork, and publish
  certificates.
- Set up the finisher frame, where participants put their official result on their own
  race photo and share it as an image or a short video.
- Choose not to store processed photos (Business and Enterprise), after a preview of
  what that changes.
- Check your plan, credits and estimated gallery engagement.

The plugin adds the hosted 9Pic AI connector and a skill that tells Claude how to use
it safely: choose the organisation first, never guess IDs, preview before spending
credits, and ask before changes participants can see.

## Set up

1. Install the plugin. In Claude Code, run:

   ```
   /plugin install 9pic-ai --marketplace theargofactory/9pic-ai-plugin
   ```

2. Connect 9Pic AI from the plugin's Connectors tab (in Claude Code, run `/mcp`).
3. Sign in with the account you use for the 9Pic AI dashboard.
4. Try: "List my 9Pic AI organisations."

You need a 9Pic AI account in at least one organisation. Any member can manage its events,
the same as in the dashboard. Photo processing uses credits
your account already has. The plugin never buys credits or plans.

## What it runs and sends

- The plugin connects to one server, `https://mcp.9pic.ai/mcp`, which 9Pic AI operates. It
  has no hooks or local servers.
- It contains one script, `skills/9pic-ai/scripts/prepare_results.py`. Claude runs it only
  when you ask to import a results file, in Claude's code environment or on your
  computer, not on the 9Pic AI server. It reads the file you chose and writes the
  prepared rows to a `.batches.json` file. It makes no network calls and runs nothing
  from your file. It needs Python 3.10 or later and, for .xlsx files, the openpyxl
  package; Claude asks before installing that.
- Processing photos with selfie search turned on creates face data for the people in
  them. The preview comes first, and nothing runs until you confirm.
- Claude sends that server only the requests needed for what you ask, signed in as
  you. Your conversations, chat history and other files are not sent.
- For results import, the bundled script reads your file where it is. Claude agrees the
  column mapping with you and sends only the result rows you approve (names, bib numbers,
  categories and times), not the file. Staged rows are kept for 24 hours unless you
  confirm the import.
- To use your own certificate artwork, the image goes to a one-time 9Pic AI upload link
  that expires after 15 minutes. Claude uploads the file you chose, or you open the
  link and pick it yourself.

Privacy policy: https://9pic.ai/privacy/ (section 2.6 covers AI assistants).
Terms: https://9pic.ai/terms-and-conditions/

## What Claude receives

- Your account email, your organisations and your role in each.
- Event names, settings, photo sources, progress and links, plus your plan, credits and
  estimated gallery engagement.
- For a results import, a review report of the rows that need checking. It can include
  participants' names, bib numbers and categories.

## Support

Docs: https://docs.9pic.ai/integrations/ai-assistants/claude
Help: https://9pic.ai/support/

## Licence

The files in this plugin are MIT licensed, except the 9Pic AI name, logo and icon. Those
belong to Argo Solutions Infotech Private Limited and are not licensed for reuse. The
9Pic AI service is covered by the terms above.
