# PPT lecture workflow

## Project workspace

Keep one working folder per deck or course: `<project>/deck.json`, `pages/`,
`course.json`, `tasks/` (terminal MCP task JSONs), `audio/`, `clips/`, `work/`,
and `out/`. Read `course.json` first whenever a conversation resumes so settled
scripts, voice IDs, pronunciations, and recorded pages are reused automatically.
`lesson_kit.py init` defaults `--language` to `zh-CN`; pass `--language en-US`,
`--language ja-JP`, or the deck's actual BCP-47 tag whenever the spoken
language differs.

## 1. Reading the deck and initializing `course.json`

Follow [Deck files](deck-files.md) to extract both the structured `.pptx` text
plus speaker notes and one clean image per slide:

- **One `.pptx` deck plus exported PDF or slide image folder (best visual fidelity, single lecture video by default):**

  ```bash
  python3 scripts/deck_read.py slides "<deck.pptx>" --out "<project>/deck.json"
  python3 scripts/deck_read.py pages "<deck.pdf or exported-images-dir>" --out-dir "<project>/pages"
  python3 scripts/lesson_kit.py init "<project>" --title "<lecture title>" --pages "<project>/pages" --deck "<project>/deck.json" --language "<BCP-47>"
  ```

- **Splitting one large deck into chapter/knowledge-point videos:** settle the
  slide ranges with the user before any narration is submitted (request IDs encode
  lesson and page indices, so grouping locks once page 1 is synthesized):

  ```bash
  python3 scripts/lesson_kit.py init "<project>" --title "<course title>" --pages "<project>/pages" --deck "<project>/deck.json" --lessons "1-8,9-18,19-26" --language "<BCP-47>"
  ```

  Use `--lesson-size <N>` for equal chunks, or pass multiple paired `--pages`
  and `--deck` flags when the user supplies one `.pptx` per lesson.

- **`.pptx` supplied without a PDF or exported image folder:** run
  `python3 scripts/deck_read.py slides "<deck.pptx>" --out "<project>/deck.json"`
  immediately so you can draft and deliver the free Slide-by-Slide Script Table
  right away, and ask the user to export slide images (PNG/JPG) or Save as PDF
  from PowerPoint, WPS, or Keynote (`deck_read.py pages` accepts a `.pdf` or
  exported image folder, not a `.pptx` directly) before running `lesson_kit.py init`
  and assembling video.

- **PDF or slide images without a `.pptx`:** omit `--deck`; each slide starts
  with an empty script slot in `course.json`, which you populate from the
  visible slide images.

- **Lecture text only (audio-only per-paragraph delivery):** pass
  `--scripts "<project>/lecture.txt"` instead of `--pages` and `--deck`.

If `init` reports `slide_count_differs` (commonly caused by hidden slides in
`.pptx` that were omitted from the PDF export), ask the user whether to include
or drop the hidden slides, re-export into a clean `pages/` folder, and re-run
`init --replace` before writing scripts. Never run `init --replace` while a
narration submit is in flight or unrecorded—reconcile with `beatra.tasks.list`
and `beatra.tasks.get` first.

## 2. Writing slide scripts and the free first reply

For every slide in `course.json`:

- **When speaker notes exist:** preserve every factual point and teaching order
  from the notes. Smooth bullet fragments or stage cues (`[click]`, `[pause]`)
  into natural spoken sentences unless the user asked to read the notes word
  for word, in which case keep the notes verbatim.
- **When speaker notes are empty:** draft a clear spoken explanation directly
  from the slide's title, bullets, formulas, and visual diagrams in the chosen
  register:
  1. **Classroom lecture (default):** clear transitions ("Let's look at slide
     3…"), concept definition, worked logic, and takeaway.
  2. **Corporate SOP / onboarding training:** action-oriented rules, steps, and
     checkpoints.
  3. **Concise briefing:** tight executive walkthrough of key numbers and
     decisions.
- **Fact boundary:** never invent numbers, citations, dates, or policies absent
  from the slide or user notes; mark `[Confirm detail with presenter]` in the
  draft table when a slide leaves a blank placeholder.

Present the free **Slide-by-Slide Script Table** (`Slide # | On-Screen Summary | Spoken Script | Chars/Words | Est. Seconds`) with the total estimated duration,
followed by the **Pronunciation Table** (`pronunciations` in `course.json` for
heteronyms, proper names, formulas, and acronyms). Wait for edits or voice
selection before any paid call.

## 3. Live pricing and six-field production cards

Query only tools listed by `python3 scripts/mcp_client.py tools`, passing JSON
on stdin (never `printf` pipes, which can corrupt non-ASCII text on Windows).
Before quoting a paid step, read the exact capability's live card and keep any
top-level `top_up` block from the response (relaying its tiers verbatim in
returned order without ranking or picking one):

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "text_to_speech"}
```

Use the matching capability filter only when that optional branch is in play:

- `{"capability": "speech_script"}` for `beatra.speech.prepare_script`
- `{"capability": "voice_clone"}` for `beatra.voices.clone`
- `{"capability": "audio_voice_isolation"}` for `beatra.audio.process` (`isolate_voice`)
- `{"capability": "audio_process"}` for `beatra.audio.process` (`normalize_loudness`)
- `{"capability": "reference_to_video"}` for `beatra.videos.generate_from_references`

### Production cards

Present all six fields before every paid submission and wait for the user's
approval:

1. **Work:** plain-language summary naming the exact operation (for example,
   "Synthesize narration for pilot slides 1–3 in voice `<display_name>` and
   render a 1920×1080 preview MP4 + SRT", or "Clone lecturer voice from
   `teacher.wav`").
2. **Credits:** live unit rate from `beatra.models.list` and the exact estimate
   from `beatra.speech.validate` / `lesson_kit.py estimate` (for a whole job
   with more than 3 paid calls, read `beatra.wallet.get` once before the card
   so you can state how much of the job the current balance covers). Never quote
   a remembered credit number.
3. **Count:** exact number of paid calls this approval authorizes (1 call per
   narrated slide, 1 per Smart Voice Director batch up to 2 concurrent, 1 for
   clone, 1 for `pending_activation` voice activation, 1 per intro/outro speech
   track, 1 per `videos.generate_from_references` clip, 1 per `audio.process` track).
4. **Identity:** mint one fresh opaque `client_request_id` per paid call (or
   use the page `client_request_id` minted by `lesson_kit.py next`) once the
   payload is final; keep raw IDs in Agent notes and never display them on the
   user-facing card. Any changed text, voice, model, or parameter requires a
   new card and new ID.
5. **If they stop:** the slide-by-slide script table, pronunciation table,
   voice auditions, `course.json`, and all already-rendered slides/videos
   remain usable at zero extra charge.
6. **If balance fails:** relay Beatra's official `insufficient_balance` message
   in the user's language with the exact `topup_url` unchanged; retry only after
   the user confirms they have topped up.

After an `insufficient_balance` refusal, if `details.recovery.alternative` names
another option, relay it beside the top-up URL; choosing it is new work with a
new `client_request_id` (and a new card if paid). Once the user confirms topping
up, call `beatra.wallet.get` once to clear `scripts/mcp_client.py`'s local
balance hold before resuming with the frozen page `client_request_id`.

## 4. Voice selection, preflight, pilot, and full-deck synthesis

1. **Audition voices free:** call `beatra.voices.list` (filtering by `language`,
   `gender`, `age_group`, `use_case`, `supports_direction`,
   `supports_performance_tags`) and share free `preview_url` samples via
   `beatra.voices.preview`. Write the chosen `voice_id` (never a display name)
   into `course.json`.
2. **Optional Smart Voice Director (paid):** if the presenter wants nuanced
   lecture pacing and emphasis without altering a single spoken word, show a
   six-field card for `beatra.speech.prepare_script` (`{"capability": "speech_script"}`,
   max 2 concurrent). Inspect `scripts[]`; if `synthesis` is `null`, resolve
   `warnings` first; otherwise pass `scripts[i].synthesis` unchanged with a
   fresh `client_request_id` to `beatra.speech.synthesize` (keep `page.script`
   in `course.json` as clean plain text so `lesson_kit.py plan` renders clean
   subtitles without speech markup). Calling
   `prepare_script` again within 48 hours with identical text, instructions,
   language, and context while changing only `voice` (and `model`) re-compiles
   for the new voice at zero extra charge (account balance must still cover
   admission).
3. **Free preflight on every slide:** run `beatra.speech.validate` with the
   target `voice`, `input`, `model`, and `language` before paid synthesis to
   confirm `valid == true`, `estimated_duration_seconds`,
   `weighted_characters`, and live `price_credits`.
4. **3-to-5-slide pilot (~2–3 minutes, fits within the initial signup gift):**

   ```bash
   python3 scripts/lesson_kit.py estimate "<project>/course.json" --credits-per-1k <live_rate> --lesson L01 --pages 1-3
   ```

   After card approval, run each pilot page sequentially:

   ```bash
   python3 scripts/lesson_kit.py next "<project>/course.json" --lesson L01
   python3 scripts/mcp_client.py call beatra.speech.synthesize
   ```

   Pass stdin JSON with `subtitle_enable: true` (never send `subtitles`):

   ```json
   {
     "voice": "voice_id_from_list",
     "input": "Welcome to Lecture 1. Today we examine three core mechanisms.",
     "model": "auto",
     "format": "mp3",
     "language": "en-US",
     "subtitle_enable": true,
     "client_request_id": "lk-project-L01-p001-opaque"
   }
   ```

   Poll `beatra.tasks.get` to terminal `succeeded`, save the JSON to
   `<project>/tasks/L01-p001.json`, record it, and assemble the local pilot MP4:

   ```bash
   python3 scripts/lesson_kit.py record "<project>/course.json" --lesson L01 --page 1 --task-result "<project>/tasks/L01-p001.json"
   python3 scripts/lesson_kit.py plan "<project>/course.json" --lesson L01 --pages 1-3 --assets assets
   node scripts/lesson_run.mjs run "<project>/work/L01-p001-003/render-job.json"
   ```

   Deliver `out/L01-p001-003.mp4` and its `.srt` for review.
5. **Revisions and full-deck batch:**
   - Editing one slide's script marks only that slide for re-narration.
   - Updating a global entry in `pronunciations` or changing `voice.voice_id`
     re-opens every already-narrated slide affected: run `lesson_kit.py status`
     and `estimate` first, tell the user how many slides re-open, and put only
     those slides plus remaining pages on the next card.
   - If a task ends `failed` or `canceled`, run
     `python3 scripts/lesson_kit.py retake "<project>/course.json" --lesson L01 --page <N>`
     and obtain a new card approval before resubmitting.
   - Once all pages of a lesson are recorded, render the full 1920×1080 MP4 +
     SRT (`plan --lesson L01 --assets assets`, or add `--subtitles file` when
     the user wants clean unburned slides with external `.srt` only). For
     per-slide MP3 export without video, run `plan --lesson L01 --audio-only`
     and `node scripts/lesson_run.mjs run` to produce metadata-tagged
     `out/L01-audio/p001.mp3`, `p002.mp3`, ….

## 5. Cloning the teacher's voice and optional audio finishing

1. Ask for explicit ownership or speaker-permission attestation in the
   conversation before uploading any audio sample (`consent_attested: true`
   requires real consent, never mere file access).
2. If the recording carries room noise or hum, offer paid `isolate_voice` via
   `beatra.audio.process` (`{"capability": "audio_voice_isolation"}`, `source`
   artifact, 4.6 s–5 min, <= 100 MB) on its own six-field card first.
3. Upload the clean sample (`python3 scripts/mcp_client.py upload <path> --mime-type <exact_mime>`),
   choose the clone model per
   [Speech, Voices, Cloning, and Audio Finishing](speech-and-audio.md) §5, show
   the clone card with live `voice_clone` pricing, and submit
   `beatra.voices.clone` once. If the resulting voice has
   `status: "pending_activation"`, show the activation card with its live
   `activation.price_credits` and call `beatra.voices.activate` once before
   synthesis. Optionally label or pin the voice free with `beatra.voices.update`.
4. If the user asks to match loudness across slides (`-14 LUFS`), inspect
   `{"capability": "audio_process"}`, show its finishing card, and run
   `beatra.audio.process` (`operation: "normalize_loudness"`,
   `loudness_lufs: -14`, `source`, <= 60 min, <= 300 MB, >= 1 s, <= 50
   calls/day) one track at a time. Save each terminal task JSON, probe duration
   via `node scripts/lesson_run.mjs probe` when `duration_seconds` is absent
   from the task output, and update `course.json` via
   `python3 scripts/lesson_kit.py record "<project>/course.json" --lesson <ID> --page <N> --task-result "<norm-task.json>"`
   (adding `--seconds` if needed) before running `lesson_kit.py plan`.

## 6. Corner portrait and on-camera opening/closing

- **Corner portrait (free, local):** confirm right to use the photo, set
  `layout` to `slides+photo` and `photo` to a portrait or square image in
  `course.json` (so bottom subtitles still have horizontal room; otherwise
  offer `--subtitles file`).
- **On-camera 16:9 intro/outro (paid):** require an authorized 16:9 landscape
  photo facing the camera. Read live `{"capability": "reference_to_video"}` cards
  first to check the single-clip audio reference limit (`reference_limits.audio_total_seconds`, currently 15 seconds) and confirm ordered `image` + `audio` `references` and `generate_audio: true` support. Run free
  `beatra.speech.validate` on the short intro/outro script so
  `estimated_duration_seconds` fits inside the live clip cap BEFORE paying for
  speech or video. Synthesize the intro/outro speech on its own card, then show the
  `beatra.videos.generate_from_references` card (`model: "auto"`, ordered `image` + `audio` `references`, `aspect_ratio: "16:9"`, `generate_audio: true`, steady presenter
  `prompt`, smallest valid whole-second `duration >= speech_duration`, fresh
  `client_request_id`), poll to terminal, record with
  `python3 scripts/lesson_kit.py clip "<project>/course.json" --lesson L01 --slot intro|outro --task-result "<project>/tasks/L01-intro.json" --script "<spoken text>"`,
  and render the full lesson. Inspect face, lip-sync, and framing on delivery
  and report any visual drift honestly.

## Pointing to another Skill

Send the exact install line in the user's language and install only if asked:

```text
请安装 AI课件；需要登录授权时告诉我：https://beatra.ai/skills/ai-courseware-maker/install.md
请安装 AI数字人口播与虚拟主播视频；需要登录授权时告诉我：https://beatra.ai/skills/talking-avatar-video/install.md
请安装 文章逐字转音频·文章转音频；需要登录授权时告诉我：https://beatra.ai/skills/article-verbatim-to-audio/install.md
Install AI Courseware Maker and tell me when I need to sign in: https://beatra.ai/skills/ai-courseware-maker/install.md
Install Talking Avatar & AI Presenter Video and tell me when I need to sign in: https://beatra.ai/skills/talking-avatar-video/install.md
Install Verbatim Article to Audio and tell me when I need to sign in: https://beatra.ai/skills/article-verbatim-to-audio/install.md
```
