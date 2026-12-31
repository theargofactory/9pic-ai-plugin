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
- Connect a race from your built-in timing connection, where your organisation has one,
  so results come in without a file. Results files are uploaded in the 9Pic AI
  dashboard as CSV; Claude gives you the page.
- Set certificate designs from ready-made templates or your own artwork, and publish
  certificates.
- Upload event images and set the photo watermark, event page banner, event card,
  landing page and Buzz frames, each with a preview before it is saved.
- Set up the finisher frame, where participants put their official result on their own
  race photo and share it as an image or a short video.
- Choose not to store processed photos (Business and Enterprise), after a preview of
  what that changes.
- Check your plan, credits and estimated gallery engagement.

The plugin adds the hosted 9Pic AI connector and a skill that tells Claude how to use
it safely: choose the organisation first, never guess IDs, preview before spending
credits, and ask before changes participants can see.

## Set up

1. Add the plugin from the Claude directory.
2. Connect 9Pic AI from the plugin's Connectors tab.
3. Sign in with the account you use for the 9Pic AI dashboard.
4. Try: "List my 9Pic AI organisations."

You need a 9Pic AI account in at least one organisation. Any member can manage its events,
the same as in the dashboard. Photo processing uses credits your account already has. The plugin never buys credits or plans.

## What it runs and sends

- The plugin contains no code, hooks or local servers, and doesn't ask Claude to run any.
  It connects to one server, the hosted 9Pic AI connector, which 9Pic AI operates.
- Processing photos with selfie search turned on creates face data for the people in
  them, used only to search that event. 9Pic AI doesn't tell those people; the organiser
  must. Before processing starts, Claude asks you to confirm that they have been told, for
  example in the registration form or on signs at the event, and offers notice wording. If
  they haven't been told, Claude doesn't process photos with selfie search on.
- Before a selfie search on the event page, the person searching sees a notice about how
  their selfie is used.
- Claude sends that server only the requests needed for what you ask, signed in as
  you. Your conversations, chat history and other files are not sent.
- To use your own image, such as certificate artwork, a watermark or a banner, it goes to
  a one-time 9Pic AI upload link that expires after 15 minutes. You open the link and pick
  the file yourself.

The privacy policy and terms are linked from the plugin's directory listing. Section 2.6 of
the privacy policy covers AI assistants.

## What Claude receives

- Your account email, your organisations and your role in each.
- Event names, settings, photo sources, progress and links, plus your plan, credits and
  estimated gallery engagement.

## Support

The documentation and support pages are linked from the plugin's directory listing.

## Licence

The files in this plugin are MIT licensed, except the 9Pic AI name, logo and icon. Those
belong to Argo Solutions Infotech Private Limited and are not licensed for reuse. The
9Pic AI service is covered by the 9Pic AI terms and conditions.
