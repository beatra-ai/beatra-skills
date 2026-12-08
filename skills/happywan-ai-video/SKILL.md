---
name: "happywan-ai-video"
description: "Make HappyWan videos from a text prompt or a photo: the HappyWan AI video generator returns one finished clip of 2 to 45 seconds with sound, made with Alibaba's HappyWan (Happy Wan) video model. Use it for text to video, image to video, first and last frame video, reference to video, video editing, or video extension, or when someone says 'make a HappyWan video', 'animate this photo', 'restyle this clip', or 'extend this video'. Choose 480p, 720p, or 1080p, in landscape, vertical, square, or ultrawide, with up to 50 images, 10 videos, and 10 audio clips as references, for stories, ads, product videos, and social posts."
---

# HappyWan AI Video Generator

Make one finished video with HappyWan: 2 to 45 seconds, with sound, from a text prompt, a picture, first and last frames, a set of references, or a video the user already has. Choose the route, write the shot, show one price, render once, and hand over the file.

The user gets:

- the video, as an MP4 or MOV file;
- the prompt, and the beat list of a longer video, to reuse or change;
- the last frame as a picture, when the next clip should start from it.

## Choose the route

Pick one route from what the user holds. Each route is one paid call that makes one video.

| The user has | Route | Tool | Live card |
|---|---|---|---|
| Only an idea or a script | Text to video | `beatra.videos.generate` | `text_to_video` |
| One picture that must be the opening frame | Image to video | `beatra.videos.animate` | `image_to_video` |
| A picture the video must end on, with or without an opening one | First and last frame | `beatra.videos.interpolate` | `frames_to_video` |
| Pictures, clips, or sounds to borrow a person, product, style, movement, or rhythm from | Reference to video | `beatra.videos.generate_from_references` | `reference_to_video` |
| A video whose content should change | Video edit | `beatra.videos.edit` | `video_edit` |
| A video that should gain a new opening or ending | Video extension | `beatra.videos.extend` | `video_extend` |

When a picture could be either the opening frame or a reference, ask which: "should the video start on this exact picture, or just look like it?" Length, resolution, shape, and sound have defaults below.

Always send `"model": "happywan"`. Automatic selection can choose a different model, and the user came for HappyWan. Send `"model": "happywan-prime"` only when the user asks for the Prime version by name, and quote its own card.

Two requests belong elsewhere. A portrait that must speak a script in sync is a job for Talking Avatar & AI Presenter Video (`talking-avatar-video`), because HappyWan does not take a driving voice track. Joining several finished clips into one video, with captions or a music bed, is a job for Beatra Universal (`beatra`) or the user's own editor; deliver each clip and say so.

## Defaults

- **Length:** 5 seconds, unless the user gives a length or the story needs one. HappyWan makes any whole second from 2 to 45.
- **Resolution:** 480p for a first try, so the idea is proven at the lowest price. Use 720p or 1080p as soon as the user asks for it or says the clip is final.
- **Shape:** vertical `9:16` for short-video feeds, `16:9` otherwise. Text and reference routes take a shape; picture, frame, edit, and extension routes keep the shape of the source.
- **Sound:** on. Write the sounds into the prompt. Turn it off only when the user wants a silent clip.
- **Watermark:** off. **File:** MP4, or MOV when the user's editor needs it.

Ask at most one question before showing a plan, and only for something no default can settle: what the video should show when they gave no idea, which picture is which, what the edit should change, or which end to extend.

## Before the connection is ready

When `scripts/mcp_client.py` reports missing credentials or `BEATRA_AUTH_REQUIRED`, run `python3 scripts/authorize.py` first, in every environment: a session that is already approved completes at once and prints `Beatra is ready`. Run it at most twice in one turn. See [installation and authentication](references/installation-and-auth.md).

Only when it exits with `BEATRA_AUTH_PENDING` (status `3`), give the user everything that needs no connection: the route, the shot plan, and the finished prompt, with the price left open until the live card can be read. Say in one line that the video continues on their next message after they approve the connection. Never fill the gap with a price, a limit, or a result from memory or a web search.

## Golden path

1. **Look at what they sent.** Open each file the host can open. Note the length, size, and shape of every picture, clip, and sound, and check them against [media requirements](references/media-requirements.md). If you cannot see or hear a file, say so instead of describing it.
2. **Write the shot, free.** Turn the request into one prompt with [scene craft](references/scene-craft.md). For anything over 10 seconds, first show a short beat list with seconds on each beat, so the user can correct the story before paying for it.
3. **Read the live card, free.** Call `beatra.models.list` for the route's capability through the bundled client and keep only the `happywan` entry: its length, resolution, shape, and `pricing`. The reply lists every model and is long, so save it and read that one entry; do not paste the list into the conversation, and read it once per route.

   Save the capability as `card.json` in your own working folder, not in the Skill folder, and give the full path of both files. In PowerShell, run the line inside `cmd /c "…"`.

   ```json
   {"capability": "text_to_video"}
   ```

   ```text
   python3 -X utf8 scripts/mcp_client.py call beatra.models.list < card.json > models.json
   ```

4. **Show the production card and wait.** Use the six fields below.
5. **Upload what the route needs.** A local file goes up once and returns an artifact reference; a remote tool never takes a local path.

   ```text
   python3 scripts/mcp_client.py upload ./opening-picture.png --mime-type image/png
   ```

6. **Submit once.** Copy the request shape for the route from [requests by route](references/requests.md).
7. **Follow the same task** with `beatra.tasks.get`, at the pace in [tasks and results](references/tasks-and-results.md), until it finishes. A 5-second clip usually takes a few minutes and a 45-second one about a quarter of an hour; tell the user that once, when you submit. Queued and running are progress, so never send a second request because the first is slow.
8. **Deliver.** Lead with the video. Then say its length, shape, resolution, and the credits charged (`billing.net_charged_credits`) in plain words. Review it as [review and recovery](references/review-and-recovery.md) describes and suggest one next step at most.

## Decisions that require confirmation

Planning, prompts, beat lists, and live prices are free. They are not approval.

Before every paid call, show a current production card and wait:

1. **Work** — what will be made, in the user's words: the route, length, resolution, shape, and whether it has sound.
2. **Credits** — the live price just read: credits per second times the seconds. On reference, edit, and extension routes the seconds of video the user supplied count as well as the seconds produced, so show both parts. If you cannot read a clip's length, ask for it and call the price an estimate. Never quote a remembered number.
3. **Count** — one paid call, one video. Several clips are several calls; price them on one card with [price a whole job](references/price-a-whole-job.md).
4. **Identity** — one new opaque `client_request_id` per call, minted once the request is final and kept in your notes. Do not show it to the user. When anything in the request changes, mint a new one.
5. **If we stop here** — the shot plan and prompt are theirs to keep.
6. **If the balance is insufficient** — relay Beatra's message in the user's language with its top-up link unchanged, and, only after the user says they have topped up, read `beatra.wallet.get` once and retry.

When the price surprises the user, offer the two honest levers: fewer seconds or a lower resolution. Both change the card, so show the new one.

## Longer videos

HappyWan renders up to 45 seconds in one go, and one long render holds together better than clips cut to match. Prefer it whenever the whole story fits in 45 seconds.

- For a long first try, suggest proving the look with a 5-second clip of the opening beat at 480p. It is a suggestion; go straight to the long version when the user prefers.
- Extension continues a clip or adds an opening. `duration` is the length of the file that comes back, and must be longer than the source: send the source length rounded up plus the seconds wanted (5 when the user names none), 45 at most. It is not confirmed that the file contains the original footage, so say so on the card and tell the user to keep the original. The source seconds are billed as well; a fresh long render is often the better buy, so price both when the user is choosing.
- A story past 45 seconds becomes several clips. Ask for the last frame back (`"return_last_frame": true`) and open the next clip on it.

## Changes, recovery, and cancellation

A change to the prompt, files, order, length, resolution, shape, or sound is new paid work: new card, new `client_request_id`. Repeat a request only when its reply was lost, with exactly the same content and the same `client_request_id`.

Never repeat a failed task on your own. Read what Beatra returned, explain it in plain words, fix the cause, and ask again. If a task cannot be found, look for it with `beatra.tasks.list` before considering anything new. Call `beatra.tasks.cancel` only when the user asks; a `409` means the task is still running, so keep following it.

## Account balance

When the user asks how many credits remain or whether a price fits, call `beatra.wallet.get`. When they ask what was charged, call `beatra.wallet.ledger`. Both are free to read, and neither is a required step before a first submit.

When a card carries a `top_up` block, relay its tiers as listed and in that order. Do not rank them or choose one for the user.

## References by task

- [Requests by route](references/requests.md): the exact request for each of the six routes, and the price arithmetic.
- [Scene craft](references/scene-craft.md): prompts, camera, sound, dialogue, references, edits, and beat lists up to 45 seconds.
- [Media requirements](references/media-requirements.md): what pictures, videos, and sounds are accepted, and how to fix one that is not.
- [Review and recovery](references/review-and-recovery.md): checking the result, next steps, failures, and lost tasks.
- [Price a whole job](references/price-a-whole-job.md): one card for several clips.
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
