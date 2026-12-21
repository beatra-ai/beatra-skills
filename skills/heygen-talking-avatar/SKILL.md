---
name: "heygen-talking-avatar"
description: "Generate a single-pass HeyGen Avatar 6 talking-avatar video up to 5 minutes (300 seconds) at 1080p from one portrait photo and a script or speech recording. Built as a dedicated HeyGen talking avatar and long talking avatar video workflow, it delivers a single-pass avatar video with no cuts, no stitched seams, and no posture jumps between lines — a 5 minute AI presenter and 1080p talking photo for lip sync video up to 5 minutes. Ideal as an AI course presenter and corporate explainer avatar for long knowledge lectures, course lessons, corporate updates, training explainers, and personal introductions, with preset voices, a talking photo with cloned voice option, saved avatars, calm gesture control, and aligned SRT/VTT subtitle files."
---

# HeyGen Talking Avatar

Produce one continuous 1080p talking-avatar MP4 of up to 5 minutes (300 seconds) from one real portrait photo (or saved avatar) and one script or speech recording using **HeyGen Avatar 6** (`beatra.videos.generate_talking_avatar`). The whole track renders in a single pass — no cuts, no stitched seams, and no posture resets between sentences — keeping the portrait's original aspect ratio.

Ideal for **long single-pass explainers**: knowledge courses, corporate training and announcements, onboarding walkthroughs, and personal introductions.

## What you get

- One continuous **1080p MP4** matching the portrait's orientation (portrait photo → portrait video; landscape photo → landscape video) and the exact length of the spoken audio (1 to 300 seconds).
- When speech is synthesized through Beatra, **free aligned subtitle files** (`JSON`, `SRT`, and `VTT`) delivered separately alongside the video. (Videos over 120 seconds cannot pass through video composition, so subtitles are delivered as sidecar files rather than burned into the image.)
- A pre-production plan with live whole-job pricing, duration preflight, and voice selection before any credits are spent.
- The option after delivery to save a new portrait as a reusable avatar (`beatra.avatars.save`, free) so future videos skip re-uploading.

## Scope and adjacent routes

- **One portrait per video.** If the user wants multiple portraits or camera cuts between different speakers/scenes in one video, route to `talking-avatar-video`.
- **Short scripts (15 seconds or less).** To stay consistent with Beatra's phone and desktop apps, recommend `talking-avatar-video` (`reference_to_video`) for clips of 15 seconds or less unless the user specifically asks for HeyGen Avatar 6.
- **Scripts over 5 minutes (300 seconds).** Stop before any paid call; offer to trim the script or split it into episodes (one continuous video per episode).
- **Real human portraits only.** Cartoon characters, pets, and singing videos are unverified on HeyGen Avatar 6 and out of scope here.
- **Ambiguous "talking / voiceover" request.** If it is unclear whether the user wants audio-only narration or an on-camera talking-avatar video, ask before planning or quoting.

## Ways to run it

- **Portrait + script**: Audition voices free with `beatra.voices.list` / `beatra.voices.preview` (or use a cloned voice or saved avatar's paired voice), optionally plan pacing with **Smart Voice Director** (`beatra.speech.prepare_script`, paid), preflight duration and per-call text limits free with `beatra.speech.validate`, synthesize speech with free `SRT`/`VTT`/`JSON` subtitles (`beatra.speech.synthesize`), and render one continuous video (`beatra.videos.generate_talking_avatar`).
- **Portrait + supplied recording**: Upload the user's audio (`beatra.assets.upload`, accepted formats: MP3, WAV, M4A, AAC, FLAC, OGG, WebM; raw headerless PCM is rejected), verify it is within the live model card's 1–300 second range, and render one continuous video (`beatra.videos.generate_talking_avatar`).
- **Saved avatar**: Call free `beatra.avatars.list` first. When an account has saved avatars, offer them and keep the avatar's paired default voice unless the user picks another.

## Before the connection is ready

Use the bundled `scripts/mcp_client.py` for every Beatra call (using only tools listed by `scripts/mcp_client.py tools`). Do not configure or use a host Beatra Connector, and never use REST/OpenAPI as a fallback. Keep connection troubleshooting in [Bundled MCP Client diagnostics](references/mcp-connection.md), shared speech guidance in [Speech, Voices, and Audio Finishing](references/speech-and-audio.md), billing recovery in [Billing errors and recovery](references/billing-errors-and-recovery.md), and lifecycle controls in [uninstall and disconnect](references/uninstall-and-disconnect.md).

If authorization is still pending on first run, invoke `scripts/authorize.py` at most twice per turn. Deliver what needs no Beatra connection first (script draft, pacing notes, episode breakdown, framing advice) and wait for the customer to reply after approving access.

## Hard inputs

Collect only what is missing in one short message:

1. **Portrait asset**: Call `beatra.avatars.list` (free) first when authorized to offer saved avatars; otherwise ask for one clear front-facing or slightly angled real human portrait photo (uploaded with `beatra.assets.upload` once authorized).
2. **Spoken source**: Either a script (or ask to draft one from the user's topic/notes) or a clean single-speaker recording.

Do **not** ask the customer for a portrait-rights declaration before making a video. Explicit likeness consent (`consent_attested: true`, `consent_subject`: `"self"` or `"authorized_other"`) is required **only** when saving a new portrait to the account with `beatra.avatars.save`.

## Model selection and options

Always read the live `talking_avatar` cards before quoting or submitting. Save the JSON input as `card.json` in your own working folder (not in the Skill folder) and pass UTF-8 stdin; in PowerShell, wrap the line inside `cmd /c "…"`:

```json
{"capability": "talking_avatar"}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.models.list < card.json
```

- **Default (`model: "auto"`)**: Resolves to `heygen-avatar-6-turbo` (fast, economical 1080p tier). Keep `model: "auto"` unless the user explicitly asks for `heygen-avatar-6` (higher visual fidelity tier) or `heygen-avatar-6-turbo` by name. Never silently substitute an explicitly requested model.
- **No `duration` or `aspect_ratio` fields**: Output length equals the spoken audio length (billed per second, rounded up after a small padding tolerance); output shape follows the portrait photo automatically.
- **Optional controls**:
  - `resolution`: `"1080p"` (default and only tier exposed today; read the live card if new tiers appear).
  - `prompt`: Optional direction for posture, camera feel, expression, and gestures (max 1,200 characters on HeyGen cards).
  - `model_options`: `{"heygen": {"motion_expressiveness": "less"}}` for calmer expressions and fewer, smaller hand gestures (ideal for formal lectures and corporate updates), or `"default"`.

## Golden path

1. **Clarify ambiguity and check inputs (free).** If the request does not make clear whether the user wants audio-only narration or an on-camera video, ask first. If authorized, run `beatra.avatars.list` to check for saved avatars.
2. **Read live model cards (free).** Call `beatra.models.list` for `{"capability": "talking_avatar"}`, plus `{"capability": "text_to_speech"}` (and `{"capability": "speech_script"}` if using Smart Voice Director). Never assume or hardcode credit numbers, resolution tiers, or single-call TTS character ceilings.
3. **Select voice and preflight duration (free).**
   - When using a saved avatar, default to its paired voice unless the user requests another.
   - Otherwise discover voices via `beatra.voices.list` and audition candidates free via `beatra.voices.preview` (or use an existing cloned voice).
   - For a script, always call free `beatra.speech.validate` (no `client_request_id`) with the planned `voice`, `input`, `model`, and `format` (e.g., `mp3`) **before** any paid step. Check **both**:
     - `estimated_duration_seconds` against the live `talking_avatar` maximum (`300` seconds on current cards — note estimates can drift ~25%, so aim to keep scripts safely under ~270–280 seconds or confirm headroom);
     - script length against the chosen voice model's single-call text limit from the live `text_to_speech` card.
   - If the script exceeds either limit, **stop before charging for TTS** and offer to trim or split into episodes. Do not shorten the user's words without permission.
4. **Show one whole-job confirmation card and wait.** Follow [Price a whole job](references/price-a-whole-job.md) whenever narration and video run together (or Smart Voice Director is included). Read `beatra.wallet.get` once just before the card. Present all six fields concisely using live figures:
   - **Work**: Capability chain (optional Smart Voice Director + speech synthesis + single-pass HeyGen Avatar 6 talking-avatar video), chosen model (`auto` / Turbo vs `heygen-avatar-6`), `1080p`, expected duration, and orientation following the photo. Note that **revising any single sentence later requires regenerating the entire video** at full price.
   - **Credits**: Live unit price × estimated duration/units for each call and the estimated total (never guess or hardcode prices).
   - **Count**: Exact number of paid calls planned (e.g., 1 call for supplied audio, 2 calls for TTS + video, or 3 with Smart Voice Director).
   - **Identity**: Mint a fresh opaque `client_request_id` per paid call only once that call's payload is final and keep it in your notes; never show raw IDs to the customer.
   - **If stop**: Stopping here leaves completed free drafts/auditions (or any already-generated audio) usable at zero extra charge; if this is the first paid step, state plainly nothing has been charged yet.
   - **If balance short**: Relay Beatra's official `insufficient_balance` message in the customer's language with the exact top-up URL unchanged, wait until the customer confirms they topped up, then read `beatra.wallet.get` once and retry with the same `client_request_id`.
5. **Synthesize speech (when scripted).** If Smart Voice Director was approved, run `beatra.speech.prepare_script` first, re-validate the prepared script free, and pass `scripts[].synthesis` unchanged to `beatra.speech.synthesize` with `subtitle_enable: true` (default) for free `output.subtitles` (`JSON`/`SRT`/`VTT`).
   - Verify the returned actual `duration_seconds` fits inside the live `talking_avatar` maximum (`<= 300` seconds) before calling `generate_talking_avatar`. If it overflows, stop and ask whether to trim or split before charging for the video.
6. **Upload supplied assets & submit once (`beatra.videos.generate_talking_avatar`).** Upload local files via `scripts/mcp_client.py upload`. Submit `beatra.videos.generate_talking_avatar` once with `image`, `driving_audio`, `model` (`"auto"` unless explicitly requested), optional `prompt`, optional `resolution`, optional `model_options`, and its opaque `client_request_id`. See [Workflow and Payloads](references/workflow.md) for copyable JSON examples.
7. **Poll and deliver.** Tell the user once that HeyGen Avatar 6 single-pass rendering typically takes a couple of minutes (longer for multi-minute scripts). Poll `beatra.tasks.get` until terminal (reconcile with `beatra.tasks.list` if a transport response dropped). Lead with the **1080p MP4**; deliver the free **`SRT`/`VTT`/`JSON` subtitle files** separately when speech was synthesized; report actual duration, dimensions, resolved model, and `billing.net_charged_credits` honestly. Note that any future wording change requires a full retake of the video.
8. **Optional: save the portrait (`beatra.avatars.save`, free).** After a result the user likes from a new portrait, offer once to save it for reuse. Call `beatra.avatars.save` only after the user agrees and confirms the portrait consent sentence (`consent_attested: true`, `consent_subject`: `"self"` or `"authorized_other"`), pairing the approved `voice_id` if present.

## Revisions, recovery, and account balance

- **Any edit is a full retake.** Because HeyGen Avatar 6 renders the entire spoken track in one continuous pass, changing one sentence, word, voice, photo, prompt, or `motion_expressiveness` setting means generating the whole video again. Always disclose the live full-retake cost on a fresh confirmation card and mint a new `client_request_id` for each changed call. If only the visual render needs a redo (same approved audio), reuse the existing `driving_audio` artifact without re-paying for TTS.
- **Busy queue (`talking_avatar_busy` / `429`).** No credits are deducted. Wait about 60 seconds (`retry_after_seconds`) and resubmit the exact same frozen payload with a **new** `client_request_id` (matching `details.recovery.client_request_id: "new"`).
- **Lost response / errors.** Never resubmit blindly on timeout: search `beatra.tasks.list` (capability `talking_avatar`) first. On `provider_audio_decode_failed`, `safety_rejected`, or failed tasks, explain the returned reason plainly and fix the cause before asking for a fresh paid call.
- **Cancellation.** Call `beatra.tasks.cancel` only when the user asks. HeyGen does not support cancelling an in-progress render, so a `409` means the task is still running — keep polling it.
- **Balance & ledger.** Call `beatra.wallet.get` once before the whole-job card, once after the user says they topped up, or when asked about remaining balance. Call `beatra.wallet.ledger` only when asked about charges. Relay any `top_up` tiers in the card's exact order without ranking or picking one.

See [Workflow and Payloads](references/workflow.md) for copyable JSON payloads, preflight checks, and error-recovery paths.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
