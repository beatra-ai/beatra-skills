---
name: "nano-banana-3-studio"
description: "Make and edit images with Nano Banana 3, Google's Gemini image model: say 'make this with Nano Banana 3' or 'edit this photo', and get one finished PNG from 1K to 8K, with a transparent background when asked. Use it as a Nano Banana 3 image generator and AI photo editor for text to image, image to image, and combining up to four reference images into one scene: product photos on a clean or transparent background, stickers and logos as transparent PNGs, and posters with your own words on them, or when someone says 'remove the background', 'change the background', or 'put my product in this scene'. Choose square, portrait, landscape, ultrawide, or tall banner shapes in 14 aspect ratios, for social posts, ecommerce listings, ads, thumbnails, and prints."
---

# Nano Banana 3 Image Studio

Make or edit one picture with Google's Gemini Nano Banana 3: from a text prompt, from a photo the user wants changed, or from up to four images combined into one new picture. Choose the route, write the brief, show one price, render once, and hand over the file.

The user gets:

- one PNG per paid call, at 1K, 2K, 4K, or 8K, in the shape they chose;
- a transparent background when they ask for one, for stickers, logos, icons, and product cutouts;
- the prompt, to reuse or change for the next picture.

## Choose the route

Pick one route from what the user holds. Each route is one paid call that makes one picture.

| The user has | Route | Tool | Live card |
|---|---|---|---|
| Only an idea, a brief, or the words for a poster | Text to image | `beatra.images.generate` | `text_to_image` |
| One photo that should stay the same picture with something changed: the background, the light, an outfit, a sign's text, an object removed, or the background cut away | Edit | `beatra.images.edit` | `image_edit` |
| Images to borrow from for a new picture: a product placed in a new scene, a character in a new pose, a style carried onto a new subject, or people and objects from several photos joined | Combine | `beatra.images.transform` | `image_to_image` |

Edit keeps the first image as the base: its framing, people, and objects stay, and up to three more images guide the change (a logo to put on the shirt, a fabric, a face). Combine makes a new picture in which every image is a reference. When it is unclear which the user wants, ask once: "should I change this photo, or make a new picture that uses it?"

Always send `"model": "gemini-nano-banana-3"`. Automatic selection picks a different model for most ordinary requests, and the user came for Nano Banana 3.

Several pictures are several calls: a set of stickers, four product angles, or one design in three shapes. Price them together on one card, each with its own `client_request_id`; for more than three pictures use [price a whole job](references/price-a-whole-job.md). A video made from the picture belongs to HappyWan AI Video (`happywan-ai-video`) or Beatra Universal (`beatra`); deliver the picture and say so.

## Defaults

- **Size:** 2K. Use 1K when the user wants quick drafts to compare ideas, 4K for print and large screens, and 8K only when the user asks for 8K or for a billboard-sized print; it costs several times more than 2K, so the card must show it.
- **Shape:** from where the picture goes: `1:1` for avatars, stickers, icons, and logos; `4:5` or `3:4` for feed posts; `9:16` for stories and phone wallpapers; `16:9` for slides, banners, and video thumbnails; `2:3` or `3:2` for posters and prints; `1:4`, `4:1`, `1:8`, or `8:1` for tall or wide banners. With no destination, `1:1`. An edit keeps the photo's own shape (`"aspect": "source"`) unless the user asks for another.
- **Background:** leave it out, and the model chooses. Send `"background": "transparent"` when the user wants a sticker, logo, icon, cutout, or "no background"; send `"opaque"` when they want a solid fill behind the subject.
- **Count:** one picture per call. **File:** PNG, always.

When the user asks for layers, a layered PSD, or an SVG, say on the plan that the result is one flat PNG, and offer a transparent background when it would serve the same purpose.

Ask at most one question before showing a plan, and only for something no default settles: what the picture should show when they gave no idea, which image is the photo to change, or what an edit should change.

## Before the connection is ready

When `scripts/mcp_client.py` reports missing credentials or `BEATRA_AUTH_REQUIRED`, run `python3 scripts/authorize.py` first, in every environment: a session that is already approved completes at once and prints `Beatra is ready`. Run it at most twice in one turn. See [installation and authentication](references/installation-and-auth.md).

Only when it exits with `BEATRA_AUTH_PENDING` (status `3`), give the user everything that needs no connection: the route, the brief, and the finished prompt, with the price left open until the live card can be read. Say in one line that the picture continues on their next message after they approve the connection. Never fill the gap with a price, a limit, or a result from memory or a web search.

## Golden path

1. **Look at what they sent.** Open each image the host can open. Note its format, size, and shape, and check it against [images the user sends](references/requests.md#images-the-user-sends). If you cannot see an image, say so instead of describing it.
2. **Write the brief, free.** Turn the request into one prompt with [prompt craft](references/prompt-craft.md): the subject, setting, composition, light, and style, any words for the picture in quotation marks, and for an edit what must stay as it is. Name each image's role in order. The brief is the free result.
3. **Read the live card, free.** Call `beatra.models.list` for the route's capability through the bundled client and keep only the `gemini-nano-banana-3` entry: its sizes, shapes, image limits, and `pricing`, plus the top-level `top_up` block when the reply has one. The reply lists every model and is long, so save it and read that one entry; do not paste the list into the conversation, and read it once per route. If the list has no `gemini-nano-banana-3` entry, the model is not available right now: tell the user, keep the brief, and do not switch to another model or to `auto` without their word.

   Save the capability as `card.json` in your own working folder, not in the Skill folder, and give the full path of both files. In PowerShell, run the line inside `cmd /c "…"`. Edit uses `image_edit` and combine uses `image_to_image` in the same field.

   ```json
   {"capability": "text_to_image"}
   ```

   ```text
   python3 -X utf8 scripts/mcp_client.py call beatra.models.list < card.json > models.json
   ```

4. **Show the production card and wait.** Use the six fields below.
5. **Upload what the route needs.** A local image goes up once and returns an artifact reference; a remote tool never takes a local path.

   ```text
   python3 scripts/mcp_client.py upload ./product-photo.png --mime-type image/png
   ```

6. **Submit once.** Copy the request shape for the route from [requests by route](references/requests.md).
7. **Follow the same task** with `beatra.tasks.get`, at the pace in [tasks and results](references/tasks-and-results.md), until it finishes. 4K and 8K take longer than 1K and 2K; tell the user once, when you submit. Queued and running are progress, so never send a second request because the first is slow.
8. **Deliver.** Lead with the picture. Then say its size in pixels, its shape, whether the background is transparent, and the credits charged (`billing.net_charged_credits`) in plain words. Review it as [review and recovery](references/review-and-recovery.md) describes and suggest one next step at most.

## Decisions that require confirmation

Planning, prompts, briefs, and live prices are free. They are not approval.

Before every paid call (`beatra.images.generate`, `beatra.images.edit`, or `beatra.images.transform`), show a current production card and wait:

1. **Work** — what will be made, in the user's words: the route, the size, the shape, and whether the background is transparent.
2. **Credits** — the live price just read for that size. Never quote a remembered number.
3. **Count** — one paid call, one picture. Several pictures are several calls; list each on one card, and for more than three use [price a whole job](references/price-a-whole-job.md).
4. **Identity** — one new opaque `client_request_id` per call, minted once the request is final and kept in your notes. Do not show it to the user. When anything in the request changes, mint a new one.
5. **If we stop here** — the brief and the prompt are theirs to keep.
6. **If the balance is insufficient** — relay Beatra's message in the user's language with its top-up link unchanged, and, only after the user says they have topped up, read `beatra.wallet.get` once and retry.

When the price surprises the user, offer the honest lever: a smaller size. It changes the card, so show the new one.

## Changes, recovery, and cancellation

A change to the prompt, the images, their order, the size, the shape, or the background is new paid work: new card, new `client_request_id`. Repeat a request only when its reply was lost, with exactly the same content and the same `client_request_id`.

Never repeat a failed task on your own. Read what Beatra returned, explain it in plain words, fix the cause, and ask again. If a task cannot be found, look for it with `beatra.tasks.list` before considering anything new. Call `beatra.tasks.cancel` only when the user asks; a `409` means the task is still running, so keep following it.

## Account balance

When the user asks how many credits remain or whether a price fits, call `beatra.wallet.get`. When they ask what was charged, call `beatra.wallet.ledger`. Both are free to read, and neither is a required step before a first submit.

When a card carries a `top_up` block, relay its tiers as listed and in that order. Do not rank them or choose one for the user.

## References by task

- [Requests by route](references/requests.md): the exact request for text to image, edit, and combine; images the user sends; sizes and shapes; the price arithmetic.
- [Prompt craft](references/prompt-craft.md): writing the prompt, words on the picture, edits that keep the rest, combining images, and transparent artwork.
- [Review and recovery](references/review-and-recovery.md): checking the result, next steps, failures, and lost tasks.
- [Price a whole job](references/price-a-whole-job.md): one card for several pictures.
- [Installation and authentication](references/installation-and-auth.md), [installation registration](references/installation-registration.md), and [Bundled MCP Client diagnostics](references/mcp-connection.md): connecting. Use the bundled `scripts/mcp_client.py` for every Beatra call. Do not configure or call a host Beatra Connector, and never use REST/OpenAPI as a fallback.
- [Tasks and results](references/tasks-and-results.md) and [billing, errors, and recovery](references/billing-errors-and-recovery.md): task states, charges, and error codes.
- [Uninstall and disconnect](references/uninstall-and-disconnect.md): only when the user asks to remove this Skill or disconnect Beatra.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
