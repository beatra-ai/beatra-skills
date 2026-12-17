---
name: "ppt-to-lecture-video"
description: "Turn a PowerPoint or PDF slide deck into a 1080p MP4 lecture video with PPT to lecture video automation, page-by-page AI voiceover, on-screen subtitles, and a matching SRT subtitle file. Use it when teachers, corporate trainers, or presenters ask to convert PPT to video, PowerPoint to video, slides to lecture video, slides to video, or presentation to video, narrate a presentation from speaker notes, record an online class without a camera, or turn training slides into an MP4. Choose a subject-matched narrator or clone your own voice, review and edit every slide's spoken script before audio is made, add a corner portrait or an on-camera opening and closing, or export per-slide MP3 audio for PowerPoint and WPS."
---

# PPT to Lecture Video

Turn an existing PowerPoint (`.pptx`), PDF presentation, or exported slide
folder into a finished 1920×1080 lecture video: every slide stays crisp on
screen while a clear voice explains it in order, with synchronized subtitles
burned in (or delivered cleanly as an external track) and an `.srt` file beside
every MP4.

## What you get

- One 1920×1080 MP4 lecture video for the deck by default (or one MP4 per
  chapter/lesson when you split a multi-part deck), carrying the AI-generated
  badge and metadata, plus one `.srt` subtitle file beside each MP4.
- A free slide-by-slide spoken script table (page number, slide summary,
  spoken explanation, character or word count, estimated seconds, and total
  runtime) plus a pronunciation table for terms, names, formulas, and acronyms,
  delivered before any paid call.
- Free aligned `output.subtitles` (`JSON`, `SRT`, `VTT`) and
  `speech_start_seconds` / `speech_end_seconds` returned by
  `beatra.speech.synthesize` when `subtitle_enable` is `true` (default).
- On request, per-slide audio only (`out/L01-audio/p001.mp3`, `p002.mp3`, …) in
  slide order, tagged as AI-generated narration for PowerPoint or WPS.
- Real durations, output paths, and `billing.net_charged_credits` reported on
  delivery.

## Ways to run it

- **Single deck to one lecture video (default).** The whole deck becomes one
  1920×1080 MP4 with slides on screen, narration, burned-in captions, and an
  `.srt` file; a corner presenter portrait can sit on the slides at zero extra
  cost.
- **Long deck split into lessons.** A multi-chapter deck or a folder of decks
  is grouped into ordered 5-to-15-minute lesson MP4s (`--lessons` or
  `--lesson-size`) before narration starts.
- **Your own cloned voice.** One clean 10-to-300-second voice sample creates a
  reusable voice clone so every slide sounds like you.
- **With an on-camera opening and closing.** One authorized 16:9 presenter
  photo speaks a short intro before slide 1 and a wrap-up after the final slide.
- **Per-slide audio only.** Numbered MP3 files per slide (`plan --audio-only`)
  with no video render, ready to place on slides in PowerPoint or WPS.

## Scope and adjacent routes

Use this route whenever the user already has slides (`.pptx`, `.pdf`, or slide
images) and wants a narrated lecture, training, or presentation video—or has
final lecture text and wants ordered per-paragraph lecture audio. When the user
only has a topic or outline and wants a `.pptx` deck designed and illustrated
first, point to **AI Courseware Maker** (`ai-courseware-maker`). For a
full-screen talking presenter clip with no slides, point to **Talking Avatar &
AI Presenter Video** (`talking-avatar-video`). For a pure verbatim article or
essay audio read with no slide deck, point to **Verbatim Article to Audio**
(`article-verbatim-to-audio`). Use the exact install lines in
[PPT lecture workflow](references/workflow.md#pointing-to-another-skill) and
install another Skill only after the user asks.

## Inputs and defaults

Hard inputs:

- the slide deck (`.pptx`, `.pdf`, or a folder of exported slide images; or
  final lecture text when audio-only output is wanted);
- the spoken language when it is not obvious from the slides.

Ask only when needed for an opted-in branch:

- how to group slides if the deck spans multiple chapters (otherwise default to
  one video for the whole deck);
- a clean voice sample plus explicit speaker ownership or permission consent
  before uploading for voice cloning;
- a presenter photo plus explicit right-to-use confirmation for a corner photo
  or an on-camera opening/closing;
- readings for ambiguous proper names, polyphonic characters, formulas, or
  acronyms spotted in the deck.

Defaults: one 1920×1080 MP4 for the supplied deck; speaker notes as each
slide's script base when notes exist (cleaned into natural spoken sentences
while keeping every fact intact, or read verbatim when the user asks), and a
clear script drafted from the slide's visible headings/diagrams when notes are
empty; classroom teaching register (switchable to corporate SOP training or
concise briefing); a subject-matched catalog voice from `beatra.voices.list`;
on-screen subtitles plus `.srt`; Chinese AI badge for Chinese decks and English
badge otherwise. Never invent facts that are not supported by the slides,
notes, or user instructions—flag any gap in the free script table instead.

## Golden path

Use the bundled `scripts/mcp_client.py` for every Beatra call (passing JSON
arguments on stdin, never `printf` shell pipes). Do not configure a host Beatra
Connector. Do not use REST/OpenAPI as a fallback. Read slides and assemble
videos locally with the bundled helpers documented in
[Deck files](references/deck-files.md) and
[Lesson video assembly](references/lesson-video.md).

1. **Inspect the deck locally.** Run `scripts/deck_read.py` to extract slide
   text/notes (`.pptx` → `deck.json`) and slide page images (`.pdf` or exported
   PNG/JPG folder → `pages/`; if only a `.pptx` was supplied, extract
   `deck.json` immediately to deliver the free script table in Step 2 and ask
   the user to export a PDF or slide images from PowerPoint, WPS, or Keynote per
   [Deck files](references/deck-files.md) before video assembly). Initialize
   `course.json` via `scripts/lesson_kit.py init` (defaulting to one lesson for
   the deck, or `--lessons` / `--lesson-size` when splitting chapters; settle
   grouping before any narration because request IDs bind lesson and page
   numbers). If `slide_count_differs` appears (for example from hidden slides),
   pause and reconcile which slides are current before scripting.
2. **Deliver the free script and reading table.** Populate every slide's spoken
   script in `course.json` and show the user the complete free table (page,
   slide focus, script, character/word count, estimated seconds, total runtime)
   plus the pronunciation check list. Nothing paid has run yet, and if Beatra
   authorization is not yet completed, deliver this free table first.
3. **Select voice and run a 3-to-5-slide pilot.** Browse ready voices with
   `beatra.voices.list` and offer free auditions via `beatra.voices.preview`
   (`{"voice_id": "..."}`). Check live pricing with `beatra.models.list`:

   ```bash
   python3 scripts/mcp_client.py call beatra.models.list
   ```

   ```json
   {"capability": "text_to_speech"}
   ```

   Keep any returned top-level `top_up` block intact. Optionally offer **Smart
   Voice Director** (`beatra.speech.prepare_script`, paid under
   `{"capability": "speech_script"}`, max 2 concurrent, preserving exact spoken
   wording) on its own six-field card. Always preflight each pilot slide for
   free with `beatra.speech.validate` (`valid`, `estimated_duration_seconds`,
   `weighted_characters`, `price_credits`), estimate the pilot pages
   (`lesson_kit.py estimate --lesson L01 --pages 1-3`), show the six-field production card,
   and wait for explicit approval. After approval, synthesize only the pilot
   pages one by one (`subtitle_enable: true`, never `subtitles`), record each
   task result (`lesson_kit.py record`), render the local pilot MP4 + SRT
   (`lesson_kit.py plan --lesson L01 --pages 1-3 --assets assets` then `node scripts/lesson_run.mjs run`),
   and ask the user to verify pacing, voice, readings, and subtitle layout.
4. **Optional voice clone, presenter clips, or loudness prep.** Before
   uploading any voice sample, obtain explicit confirmation in this
   conversation that the voice is the user's own or authorized by the speaker
   (having a file is never consent). If a sample is noisy, offer paid
   `beatra.audio.process` (`operation: "isolate_voice"`, under
   `{"capability": "audio_voice_isolation"}`, 4.6 s–5 min, <= 100 MB) on its
   own card. Clone via `beatra.voices.clone` (`{"capability": "voice_clone"}`)
   on its own card, and if the voice is `pending_activation`, activate via
   `beatra.voices.activate` on its own card per
   [Speech, Voices, Cloning, and Audio Finishing](references/speech-and-audio.md)
   §5 Step E; optionally update profile metadata free via
   `beatra.voices.update`. For an on-camera 16:9 opening or closing
   (`beatra.videos.generate_from_references`, `{"capability": "reference_to_video"}`), check the
   live `reference_to_video` card's audio reference limit (`reference_limits.audio_total_seconds`) and audio output support and run
   free `beatra.speech.validate` on the intro/outro script BEFORE paying to
   synthesize or render video. A static corner portrait (`slides+photo`) is local
   and free.
5. **Synthesize the remaining slides and assemble the lecture video.** Once the
   pilot is accepted, review any script or pronunciation edits, preflight
   remaining pages free with `beatra.speech.validate`, read `beatra.wallet.get`
   once when the remaining batch exceeds 3 paid calls so the whole-job card
   notes what current balance covers, show the six-field card for the remaining
   pages (or per chapter for multi-lesson courses), and wait for approval.
   Loop `next` → `beatra.speech.synthesize` → `tasks.get` → `record` in page
   order. On `insufficient_balance`, stop immediately, relay Beatra's official
   message and exact `topup_url` verbatim (plus any
   `details.recovery.alternative` in plain words), and resume at the next
   unnarrated page only after the user confirms topping up (calling
   `beatra.wallet.get` once after top-up to clear the bundled client's local
   balance hold). Optionally run paid `beatra.audio.process`
   (`operation: "normalize_loudness"`, `loudness_lufs: -14`, `source`,
   `{"capability": "audio_process"}`, one track at a time, <= 50/day) on its
   own card when requested, record each normalized task result back into
   `course.json` via `lesson_kit.py record` (probing duration with
   `node scripts/lesson_run.mjs probe` if needed), and then run full
   `lesson_kit.py plan` and `node scripts/lesson_run.mjs run`.
6. **Deliver and review.** Report each output MP4 (1920×1080) and `.srt` path,
   real duration, slide count, summed `billing.net_charged_credits` in plain
   language, and that the video carries the AI-generated badge and metadata
   (remind teachers entering formal teaching contests to check contest rules on
   AI narration/presenters). Note any subtitle glyph warning or visual drift
   honestly.

## Decisions that require confirmation

Every paid MCP call (`beatra.speech.prepare_script`,
`beatra.speech.synthesize`, `beatra.voices.clone`, `beatra.voices.activate`,
`beatra.audio.process`, `beatra.videos.generate_from_references`) requires a current six-field
production card (Work, live Credits, Count, opaque `client_request_id` kept in
Agent notes and never shown raw, If they stop, If balance fails) and an
explicit yes before submission—see
[PPT lecture workflow](references/workflow.md#production-cards). Free slide
scripts, `speech.validate`, `voices.list`, `voices.preview`, `voices.update`,
and estimates never authorize paid work, and one approval never covers
open-ended retries. Editing one slide's script re-opens only that slide on a
new card with a new ID; changing a course-wide pronunciation or switching
voices re-opens every already-narrated slide affected—quote the exact count
before re-narrating.

## Recovery and account balance

Each slide page holds one deterministic `client_request_id` from `course.json`
while its script, voice, reading, and take remain byte-identical. If a network
drop or timeout obscures a submit, reconcile across paginated
`beatra.tasks.list` (`next_cursor`) and `beatra.tasks.get` before replaying
the identical payload; if a task ends `failed` or `canceled`, run
`lesson_kit.py retake` for that page and present a fresh card with a new ID.
Failed local `ffmpeg` / Node renders cost zero credits—fix the local issue and
re-render without re-synthesizing audio.

Call read-only `beatra.wallet.get` when the user asks how many credits remain
(or once before a multi-call whole-job card) and `beatra.wallet.ledger` when
they ask what was deducted. Never ask users to confirm their balance before
submitting, never warn upfront that a starting balance will fall short, and
when relaying a `top_up` block from `beatra.models.list`, list its tiers
verbatim in returned order without picking one.

## References by task

- Read [PPT lecture workflow](references/workflow.md) for six-field production
  cards, stdin JSON payloads, pilot and full-deck loops, voice cloning,
  on-camera clips, per-slide MP3 export, and sibling-Skill install lines.
- Read [Deck files](references/deck-files.md) when extracting `.pptx` text and
  notes, reading PDFs or exported slide images, or checking optional local deck
  helpers.
- Read [Lesson video assembly](references/lesson-video.md) strictly for local `course.json`,
  pronunciation rules, subtitle rendering, corner-photo layout, AI badges, and
  `lesson_run.mjs` commands (create any on-camera teacher clip itself via `beatra.videos.generate_from_references` per this Skill's workflow, ignoring any legacy image-animation note in that shared pipeline reference).
- Read [Speech, Voices, Cloning, and Audio Finishing](references/speech-and-audio.md)
  for `voices.list` filters, Smart Voice Director, `speech.validate`, clone
  activation, and `audio.process` limits.
- Read [Installation and authentication](references/installation-and-auth.md)
  when device login is needed, and
  [Installation registration](references/installation-registration.md) on first
  run.
- Read [Tasks and results](references/tasks-and-results.md) and
  [Billing, errors, and recovery](references/billing-errors-and-recovery.md)
  for async polling, `insufficient_balance`, and task reconciliation.
- Read [Bundled MCP Client diagnostics](references/mcp-connection.md) if
  `scripts/mcp_client.py` reports a connection issue.
- Updates and security: [updates and security](references/updates-and-security.md)
- Read [Uninstall and disconnect](references/uninstall-and-disconnect.md) when
  the user wants to stop using it and remove shared credentials.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
