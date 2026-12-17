---
name: "lecture-video-maker"
description: "Turn a teacher's slide deck and lecture notes into a whole course of lecture videos. Each slide gets the teacher's own voice or a chosen narrator and subtitles, a digital-human teacher can open and close lessons, and every knowledge point becomes one course video. From PowerPoint to video or slides to video, it suits online courses, MOOCs, training video series, and recorded classes."
---

# Lecture Video Maker

Turn a teacher's slide deck or lecture notes into a whole course of lecture
videos: the slides on screen, the teacher's own voice or a chosen voice,
subtitles, and a digital-human teacher only where the teacher wants one.

## What you get

- One MP4 per lesson, 1920×1080, in teaching order; by default one lesson
  per knowledge point, 5–15 minutes each.
- Optional **Smart Voice Director** (`beatra.speech.prepare_script`)
  prosody shaping that keeps spoken wording exact, free
  `beatra.speech.validate` preflight checks, voice auditions (`voices.preview`),
  voice metadata/default updates (`voices.update`), and clean-sample prep or
  loudness normalization (`beatra.audio.process`).
- Subtitles on screen in every video, one SRT subtitle file per lesson beside
  its MP4 (or the SRT alone), plus free `SRT`/`VTT` subtitle tracks and
  `speech_start_seconds` / `speech_end_seconds` returned by
  `beatra.speech.synthesize` (`output.subtitles` when `subtitle_enable` is `true`,
  the default).
- The spoken script for every slide, approved by the teacher before any
  voice is made.
- A course list: each lesson's title, length, and status.
- On request, audio only: each lesson's narration as one file per slide
  (`out/L01-audio/p001.mp3`, …) in slide order, labelled as AI-generated in
  its metadata.

## Ways to run it

- **Slides and voice (default).** Each slide stays on screen while the voice
  explains it, with the subtitles shown on screen. The teacher's photo can sit
  in a corner.
- **With an on-camera opening.** A digital-human teacher made from one
  authorized photo opens and closes each lesson, or only each chapter.
- **Audio only.** Each lesson's narration as one file per slide
  (`out/L01-audio/p001.mp3`, …) in slide order, with no video render.
- **The teacher's own voice.** Cloned once from a clean sample, then used for
  the whole course.

## Scope and adjacent routes

Use it for a course, a training program, or a knowledge-product series: many
lessons in one consistent voice. For one single micro-lesson, Micro-Lesson
Maker is the lighter route. When the teacher has no slides yet and wants them
made, AI Courseware Maker builds the deck first. For one presenter clip with
no slides, Talking Avatar & AI Presenter Video is the route. Point to another
Skill with the install message in
[Course video workflow](references/workflow.md#pointing-to-another-skill)
and install it only after the user asks.

## Inputs and defaults

Hard inputs:

- the deck: a `.pptx`, a PDF, or a folder of slide images exported from
  PowerPoint or WPS; or final lecture text when there are no slides, which
  gives audio only here (for video, AI Courseware Maker builds a deck first);
- the lesson order (one lesson per chapter or per knowledge point);
- the spoken language.

Ask for these only when they change the result: the teacher's photo and the
right to use that likeness (corner photo or on-camera opening), a voice sample
and the speaker's consent (the teacher's own voice), and readings for
recurring names, terms, formulas, and acronyms.

Defaults: slides and voice; a catalog voice that suits the subject until the
teacher chooses their own; the slide's speaker notes as its script when they
exist, otherwise a script written from what the slide shows, in the teacher's
register; 1920×1080 output; the Chinese AI badge for Chinese courses and the
English one otherwise. Never add facts the slides and notes do not support;
mark the gap for the teacher instead.

## Golden path

Use the bundled `scripts/mcp_client.py` for every Beatra call. Do not
configure a host Beatra Connector. Do not use REST/OpenAPI as a fallback.
Slides are read and videos are assembled on this computer with the bundled
scripts in [Deck files](references/deck-files.md) and
[Lesson video assembly](references/lesson-video.md).

1. **Read the deck.** Extract each slide's text and notes and one image per
   slide, then create the course project, split into lessons in the order the
   teacher gave: one lesson per knowledge point (uneven slide ranges), one
   lesson per deck when the teacher has a deck for each lesson, or fixed
   chunks. Show the lesson outline and settle it before anything is
   narrated; the grouping is fixed once narration starts. From lecture text
   alone, each paragraph becomes one page.
2. **Write the scripts.** Fill every page's script in the teacher's register
   and the chosen style: rigorous lecture, warm explanation, or concise. Show
   the first lesson's scripts and the reading list. Nothing is submitted.
3. **Pilot about three minutes.** Read live capabilities with `beatra.models.list` (`{"capability": "text_to_speech"}`, `{"capability": "speech_script"}`, and for on-camera clips `{"capability": "reference_to_video"}`), then pick the voice (audition candidates for free
   with `beatra.voices.preview` before committing), optionally shape prosody
   with Smart Voice Director (`beatra.speech.prepare_script`, **paid** under
   `{"capability": "speech_script"}`, max 2 concurrent; keeps exact wording;
   for a fresh audio-only or page check pass `scripts[].synthesis` unchanged and
   preflight duration via free `beatra.speech.validate`), estimate only the
   pilot pages (`--pages`), and show the production card for those pages. After
   the user agrees, narrate those pages one at a time, record each, render only
   those pages locally (`plan --pages`), and deliver the pilot. From lecture text
   alone, the pilot is those pages' audio files.
4. **Settle the voice and the presence.** Before any sample upload or
   `consent_attested: true`, confirm explicit ownership or rightsholder
   authorization and attestation against impersonation or fraud (a file in hand,
   a public recording, or a public figure's footage is not consent). Offer, each
   as its own paid card: cleaning noisy teacher samples (`isolate_voice` via
   `beatra.audio.process`, **paid** under `{"capability": "audio_voice_isolation"}`,
   4.6 s – 5 min, <= 100 MB), loudness normalization across tracks
   (`normalize_loudness` via `beatra.audio.process`, **paid** under
   `{"capability": "audio_process"}`, up to 60 min / 300 MB, min >= 1 s, 50/day,
   one at a time), cloning the teacher's voice (`beatra.voices.clone`; tune
   saved profile later with free `beatra.voices.update`), and on-camera openings
   and closings from one authorized photo. Select the clone model as described
   in [Speech, Voices, and Audio Processing](references/speech-and-audio.md) §5,
   show the clone card with the live clone price, submit once, and handle any
   refusal per [Billing, errors, and recovery](references/billing-errors-and-recovery.md).
   When a clone result or a listed voice has status `pending_activation`, follow
   §5 Step E of [Speech, Voices, and Audio Processing](references/speech-and-audio.md)
   before using the voice. Before
   paying to synthesize or render any on-camera opening/closing clip, run free
   `beatra.speech.validate` so `estimated_duration_seconds` fits the live
   `reference_to_video` audio reference limit first! The corner photo needs no card. Pages
   already narrated in another voice are narrated again in the new one.
5. **Batch the course.** Show the whole-course estimate once. Then, chapter
   by chapter, show that chapter's scripts (free) with its card (each lesson a
   line, with its pages and estimate) and wait for the teacher's changes
   before narrating it. Narrate page by page in lesson order, record each
   page, render each finished lesson, and report progress per lesson. On
   `insufficient_balance`, stop the whole batch, relay that error's official
   message and verbatim `topup_url` without changing the URL, and resume at the
   next page without narration only after the user says they topped up. If the
   refusal names another way forward, present it too and follow [Billing,
   errors, and recovery](references/billing-errors-and-recovery.md).
6. **Deliver.** One MP4 per lesson in teaching order, its subtitles on screen
   and its SRT beside it, plus the course list,
   the actual durations, and the summed `billing.net_charged_credits`. Every
   video carries the AI badge and metadata. For audio only, deliver the tagged
   copies from `plan --audio-only` and say they are AI-generated narration.

## Decisions that require confirmation

- Every paid call (`beatra.speech.prepare_script`, `beatra.speech.synthesize`,
  `beatra.voices.clone`, `beatra.audio.process`, `beatra.videos.generate_from_references`) follows
  its current production card in
  [Course video workflow](references/workflow.md#production-cards): Smart Voice
  Director direction, pilot narration, audio cleanup or loudness normalization,
  voice cloning, on-camera clips, and each chapter of the batch. Scripts,
  `beatra.speech.validate` preflights, `beatra.voices.preview`,
  `beatra.voices.update`, estimates, and the pilot plan are free and are not
  approval.
- Only invoke Beatra tools listed by the bundled `scripts/mcp_client.py tools`
  command (`beatra.wallet.get` / `beatra.wallet.ledger` only when answering
  balance or charge questions, never as a mandatory pre-submit gate).
- Likeness and voice: the teacher's own, or with the speaker's permission.
  Access to a file is not consent. Never use voice cloning for impersonation or
  fraud.
- A changed script is new narration for that page only, on its own card; a
  changed reading applies to the whole course and is new narration for every
  narrated page that contains the term, so run `estimate` first and quote how
  many pages it re-opens; a new voice is new narration for every page already
  narrated. Re-render the lesson without narrating unchanged pages again.

## Recovery

Each page's narration has one `client_request_id` from the course project; it
stays the same while the script, reading, voice, and take are unchanged.
Recover a lost response with `beatra.tasks.list` and `beatra.tasks.get`; never
submit a page again while its task may exist. A failed render is local: fix the reported
step and run it again with no paid call. A narration task that ends `failed`
or `canceled` gets `retake` for that page and a new card; its ID is never sent
again.

## Account balance

When the user asks how many credits remain or whether a live estimate fits,
call `beatra.wallet.get`. When they ask what was charged, call
`beatra.wallet.ledger`. Both are read-only. Do not invent an account-balance or
top-up tool. Do not make `wallet.get` a required step before every paid submit.

When a model card comes back carrying a `top_up` block, relay its tiers as the
card lists them and in that order. Do not rank them, do not talk one down, and
do not pick one for the user. Which tier suits them is their call, made on
the wallet page with the whole list in front of them. Never quote a tier from
memory.

## References by task

- Read [Course video workflow](references/workflow.md) for production cards,
  payloads, the pilot, batching, cloning, on-camera clips, and delivery.
- Read [Deck files](references/deck-files.md) when reading slides, exporting
  slide images, or installing the reader's optional helpers.
- Read [Lesson video assembly](references/lesson-video.md) strictly for the local course
  project, readings, subtitles, layouts, AI badge, and rendering commands (create any on-camera teacher clip itself via `beatra.videos.generate_from_references` per this Skill's workflow, ignoring any legacy image-animation note in that shared pipeline reference).
- Read [Installation and authentication](references/installation-and-auth.md)
  only when authorization needs attention.
- Read [Installation registration](references/installation-registration.md)
  for first-use registration.
- Read [Speech, Voices, and Audio Processing](references/speech-and-audio.md)
  for Smart Voice Director, `speech.validate`, `voices.preview` / `update` /
  clone safety confirmations, `audio.process` bounds, and free `SRT`/`VTT`
  subtitle fields.
- Read [Tasks and results](references/tasks-and-results.md) and
  [Billing, errors, and recovery](references/billing-errors-and-recovery.md)
  for task and billing facts.
- Read [Bundled MCP Client diagnostics](references/mcp-connection.md) when
  the bundled client cannot connect.
- Updates and security: [updates and security](references/updates-and-security.md)
- Read [Uninstall and disconnect](references/uninstall-and-disconnect.md)
  only when the user asks to stop using it and remove its credentials.

Use or invoke the bundled `scripts/mcp_client.py` for every Beatra operation.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
