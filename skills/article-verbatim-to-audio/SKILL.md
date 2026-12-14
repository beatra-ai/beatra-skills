---
name: "article-verbatim-to-audio"
description: "Convert any finished article to audio word for word with verbatim text to speech, turning a blog post to audio, newsletter to MP3, essay, report, or study text into natural MP3 narration with aligned SRT and VTT subtitles while keeping every sentence of the original prose intact. Use it when authors, editors, students, or commuters ask to read article aloud, read this article aloud verbatim, run word for word narration or long text to speech MP3 without rewriting a word, create an exact script text to speech version of a column, record exam reading passages, or proofread a draft by ear. Strip non-spoken Markdown symbols, raw URLs, and figure labels cleanly, check names and numbers before recording, pick a calm long-listen voice or clone the author's own voice, and match loudness at -16 LUFS across multi-part long reads."
---

# Verbatim Article to Audio

Read any finished article, newsletter, column, report, or study passage into
natural audio **word for word**—zero summarizing, zero podcast banter, and zero
unrequested rewriting—while transparently stripping non-spoken formatting noise
and delivering aligned subtitles alongside the audio.

## What you get

- One finished audio file (`.mp3` by default, or `.wav` / `.opus` / `.pcm`) when
  the article fits a single synthesis call, or numbered section audio files
  (`01-opening.mp3`, `02-section.mp3`, …) in exact reading order for long
  articles, all read by one consistent voice.
- Free aligned `output.subtitles` (`JSON`, `SRT`, and `VTT` timestamps) plus
  `speech_start_seconds`, `speech_end_seconds`, and `integrated_loudness_lufs`
  returned by `beatra.speech.synthesize` (`subtitle_enable: true`, default).
- A free **Verbatim Reading Sheet** before any paid call: exact body
  character/word count, estimated listening time, natural paragraph/section
  split plan, a transparent **Formatting Strip List** (every raw URL, Markdown
  token, citation bracket, figure caption, or footer boilerplate proposed for
  removal), a **Pronunciation Check Table** (heteronyms, proper names, numbers,
  dates, acronyms), and three matched voice directions.
- Real audio formats, durations, loudness metrics, and summed
  `billing.net_charged_credits` reported on delivery.

## Ways to run it

- **Verbatim single-voice read (default).** Strip only non-spoken formatting
  tokens, lock every sentence of body prose verbatim, test the opening passage
  (or densest paragraph) first, then synthesize the rest in order with aligned
  SRT/VTT subtitles.
- **With Smart Voice Director pacing.** Run paid `beatra.speech.prepare_script`
  to shape natural breathing pauses, heading transitions, and emphasis while
  keeping every spoken word 100% unchanged.
- **In the author's own cloned voice.** Clone the author's voice once from a
  clean 10-to-300-second sample and reuse it across every published article.
- **Broadcast loudness finishing.** Normalize multi-part long-article tracks to
  `-16 LUFS` via paid `beatra.audio.process` (`operation: "normalize_loudness"`,
  `loudness_lufs: -16`).

## Scope and adjacent routes

Use this route whenever the user supplies finished text (pasted prose, `.md`,
or `.txt`) and wants the **exact text** spoken aloud into downloadable audio and
subtitles. When the user wants an article adapted or rewritten into a
conversational solo or two-host podcast episode, point to **AI Podcast
Voiceover** (`ai-podcast-voiceover`). When the manuscript is a multi-chapter
book needing book cover art, multi-character dialogue scenes, or chapter SFX,
point to **AI Audiobook Narration** (`ai-audiobook-narration`). For a script
with multiple character voices speaking lines in a scene, point to **Audio
Drama Voice Studio** (`audio-drama-voice-studio`). When the input is a
PowerPoint or PDF slide deck for a narrated video, point to **PPT to Lecture
Video** (`ppt-to-lecture-video`). Use the exact install lines in
[Verbatim reading workflow](references/workflow.md#pointing-to-another-skill)
and install another Skill only after the user asks.

## Inputs and defaults

Hard inputs:

- the finished article text (at least the pilot paragraph or section), pasted
  in chat or read from a local text/Markdown file;
- the spoken BCP-47 language or regional dialect when it is not clear from the
  text itself.

Ask only when an opted-in choice requires it:

- whether any flagged items in the **Formatting Strip List** (for example
  numbered footnotes, blockquotes, or image captions) should be spoken aloud
  instead of stripped;
- preferred reading for genuinely ambiguous heteronyms, proper names, or
  year/number formats (`2026` as year vs digits);
- a clean voice sample plus explicit speaker ownership or permission consent
  before uploading for voice cloning.

Defaults: **100% word-for-word fidelity** on all body prose, headings, and
quotes (never convert simplified/traditional Chinese characters, never alter
regional dialect phrasing, never paraphrase, and never add intros or outros);
strip raw URLs (`https://...`), Markdown syntax (`#`, `**`, `---`, link targets
while keeping anchor prose), and standalone decorative dividers; `model: "auto"`,
`format: "mp3"`, `speed: 1.0`, `volume: 1.0`, `pitch: 0`,
`subtitle_enable: true` (never send `subtitles`); a calm, low-fatigue editorial
catalog voice matched to the article's language; pilot on Segment 1 (or the
hardest passage) before synthesizing multi-segment long articles.

## Golden path

Use the bundled `scripts/mcp_client.py` for every Beatra call (passing JSON
on stdin, never `printf` shell pipes). Do not configure a host Beatra
Connector. Do not use REST/OpenAPI as a fallback.

1. **Prepare the Verbatim Reading Sheet (free).** Parse the supplied article
   without altering a single body word. Separate non-spoken formatting noise
   into a **Formatting Strip List**, split long text cleanly at section
   headings or paragraph breaks (never mid-sentence) into an ordered segment
   ledger, extract a **Pronunciation Check Table** for heteronyms, names,
   acronyms, and numbers, and propose three listener-matched voice directions.
   Deliver this sheet immediately at zero charge (even if Beatra device
   authorization is still pending).
2. **Match and audition voices (free).** Query `beatra.voices.list` across
   `language`, `gender`, `age_group`, `use_case`, and `capabilities.*`
   (`supports_previous_text`, `supports_next_text`, `supports_direction`,
   `supports_performance_tags`) and share free `preview_url` auditions via
   `beatra.voices.preview` (`{"voice_id": "..."}`). Never guess or pass a
   display name as `voice`. Check live pricing via `beatra.models.list`:

   ```bash
   python3 scripts/mcp_client.py call beatra.models.list
   ```

   ```json
   {"capability": "text_to_speech"}
   ```

   Keep any top-level `top_up` block intact (relaying its tiers verbatim in
   returned order without ranking or picking one). When `model: "auto"` is planned,
   verify that live voice-compatible candidate models support the target BCP-47
   language; otherwise pick an explicit compatible live model card.
3. **Optional author voice clone or Smart Voice Director (paid, separate cards).**
   - *Voice clone:* require explicit confirmation in this conversation of voice
     ownership or speaker permission before uploading any sample. If the sample
     has background noise, offer paid `isolate_voice` via `beatra.audio.process`
     (`{"capability": "audio_voice_isolation"}`, 4.6 s–5 min, <= 100 MB) on its
     own six-field card. Clone via `beatra.voices.clone`
     (`{"capability": "voice_clone"}`) on its own card, activate via
     `beatra.voices.activate` on its own card if `status == "pending_activation"`,
     and optionally save profile defaults free with `beatra.voices.update`.
   - *Pronunciation execution & Smart Voice Director:* check the chosen voice's
     `capabilities.supports_pronunciation_pinyin` / `supports_pronunciation_ipa`
     and the live `text_to_speech` card's `model_options` pronunciation controls
     where advertised, or—when the user wants heteronym readings, breathing
     pauses, and section cadence compiled without changing a single written
     word—quote and run paid `beatra.speech.prepare_script`
     (`{"capability": "speech_script"}`, max 2 concurrent) with the readings in
     `instructions` on its own six-field card; verify `scripts[].synthesis` is
     non-null and pass `scripts[i].synthesis` unchanged with a fresh
     `client_request_id` to `beatra.speech.synthesize` (keeping written prose
     characters unchanged in `output.subtitles`). Never hand-write braced
     performance tags.
4. **Free preflight and pilot synthesis.** Always run free
   `beatra.speech.validate` on the exact frozen text of the pilot segment (or
   the whole article when short enough for one call) to verify `valid == true`,
   `weighted_characters`, `estimated_duration_seconds`, and live
   `price_credits`. If `validate` reports the text exceeds the single-call
   limit, split cleanly at paragraph or sentence boundaries per the refusal
   message. For a short single-segment article, show one six-field card for the
   complete read; for a multi-segment long article, show a six-field card for
   Segment 1 first, wait for approval, submit `beatra.speech.synthesize` once
   (`subtitle_enable: true`), poll `beatra.tasks.get` to terminal, and let the
   user confirm voice, speed, and readings.
5. **Complete remaining segments and optional loudness finishing.** Once the
   pilot is approved, run free `beatra.speech.validate` across the remaining
   segments. When the remaining run exceeds 3 paid calls, read
   `beatra.wallet.get` once before showing the whole-job six-field card so the
   card states how much of the article current balance covers. Wait for
   approval, then synthesize segments in order, passing `previous_text` and
   `next_text` where the selected voice's `capabilities` support them so
   cross-paragraph prosody stays seamless. On `insufficient_balance`, stop at
   once, relay Beatra's official message and exact `topup_url` verbatim (plus
   any `details.recovery.alternative`), preserve completed segments, and resume
   at the first unsynthesized segment only after the user confirms topping up
   (calling `beatra.wallet.get` once after top-up to clear the bundled client's
   local balance hold). When `-16 LUFS` loudness matching is requested across
   segments, quote and run paid `beatra.audio.process`
   (`operation: "normalize_loudness"`, `loudness_lufs: -16`, `source`,
   `{"capability": "audio_process"}`, one track at a time, <= 50/day) on its
   own card.
6. **Verify verbatim integrity and deliver.** Check every delivered segment's
   returned `output.subtitles` against the frozen segment ledger so no
   paragraph was dropped or reordered, and report the final audio file(s),
   aligned SRT/VTT subtitle files, real durations, loudness metrics, and summed
   `billing.net_charged_credits` in plain words.

## Decisions that require confirmation

Every paid MCP call (`beatra.speech.prepare_script`,
`beatra.speech.synthesize`, `beatra.voices.clone`, `beatra.voices.activate`,
`beatra.audio.process`) requires a current six-field production card (Work,
live Credits, Count, fresh opaque `client_request_id` kept in Agent notes and
never shown raw, If they stop, If balance fails) and an explicit yes before
submission—see
[Verbatim reading workflow](references/workflow.md#production-cards). The
Verbatim Reading Sheet, `voices.list`, `voices.preview`, `voices.update`,
and `speech.validate` are free and never authorize paid synthesis. One approval
never authorizes open-ended retries; changing a word, pronunciation, speed, or
voice mints a new card and new `client_request_id` for only the affected
segment(s).

## Recovery and account balance

Bind one `client_request_id` to each numbered segment's exact frozen payload.
If a submit times out or loses its connection, paginate `beatra.tasks.list`
(`next_cursor`) and inspect `beatra.tasks.get` before replaying; reuse the same
`client_request_id` only when replaying byte-identical arguments after
confirming no task failed or was canceled, and mint a new card + new ID after a
terminal `failed` or `canceled` task or any parameter edit.

Call read-only `beatra.wallet.get` when the user asks how many credits remain
(or once before a >3-call whole-job card) and `beatra.wallet.ledger` when they
ask what was deducted. Never ask the user to confirm their balance before
submitting, never warn ahead of payment that a starting gift will fall short,
and relay any `top_up` block from `beatra.models.list` verbatim in listed order
without ranking or picking a tier.

## References by task

- Read [Verbatim reading workflow](references/workflow.md) for non-spoken
  formatting strip rules, long-article segmentation, six-field production
  cards, stdin JSON payloads, loudness finishing, optional local concatenation,
  and sibling-Skill install lines.
- Read [Speech, Voices, Cloning, and Audio Finishing](references/speech-and-audio.md)
  for all 11 `capabilities.*` voice flags, Smart Voice Director 48-hour reuse,
  clone consent and `pending_activation`, and `audio.process` bounds.
- Read [Installation and authentication](references/installation-and-auth.md)
  when device sign-in is needed, and
  [Installation registration](references/installation-registration.md) on first
  use.
- Read [Tasks and results](references/tasks-and-results.md) and
  [Billing, errors, and recovery](references/billing-errors-and-recovery.md)
  for async task polling, `insufficient_balance`, and lost-response recovery.
- Read [Bundled MCP Client diagnostics](references/mcp-connection.md) if
  `scripts/mcp_client.py` cannot connect.
- Updates and security: [updates and security](references/updates-and-security.md)
- Read [Uninstall and disconnect](references/uninstall-and-disconnect.md) when
  the user asks to stop using it and remove shared credentials.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
