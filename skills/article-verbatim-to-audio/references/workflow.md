# Verbatim reading workflow

## 1. The Verbatim Contract and Formatting Strip Rules

Users pick this Skill specifically because they do **not** want their article
summarized, paraphrased, or wrapped in podcast banter. Enforce two rules
together:

1. **100% immutable body prose:**
   - Keep every heading, paragraph, quotation, term, number, simplified or
     traditional character choice, and dialect phrasing **byte-for-byte faithful
     to the user's words**.
   - Never add "Welcome to today's audio article", "Thanks for listening",
     summaries, or transitions.
   - Never fix or rewrite the author's grammar unless the user explicitly asks
     (for example during ear-proofreading, where keeping exact draft sentences
     is the whole point).

2. **Transparent non-spoken formatting cleanup (shown before synthesis):**
   Propose stripping **only** visual/markup tokens that are not spoken prose,
   and list every stripped category in the free **Verbatim Reading Sheet** so
   the user can override any item:
   - Markdown syntax markers: `#` heading hashes (keep the heading words
     themselves with a clean period/line break pause), `**` / `*` / `__`, `>`
     blockquote markers, `---` horizontal rules, and `[anchor text](https://...)`
     target URLs (keep `anchor text` verbatim).
   - Bare URLs (`https://...`, `www....`) and raw HTML tags.
   - Pure layout boilerplate when present: standalone `Figure 1:` image
     placeholders with no prose meaning, `[1]` numeric reference superscripts,
     and social footer prompts ("Scan QR code to follow", "Click Read More",
     "Subscribe here"). Always list any proposed footer or caption strip
     explicitly so the user can keep it if wanted.

## 2. Segmenting long articles cleanly

Build an ordered segment ledger (`S01`, `S02`, …) before any paid call:

- **Short articles** that pass free `beatra.speech.validate` in a single call
  stay as **1 segment (`S01`)** → delivered directly as one `.mp3` + `.srt` +
  `.vtt`.
- **Long articles** (several thousand to tens of thousands of characters/words)
  are split strictly at:
  1. section headings (`##`), then
  2. paragraph breaks, then
  3. full-stop sentence boundaries (`.`, `!`, `?`, or locale full-stop
     punctuation) if a single
     paragraph exceeds the live model's single-call character limit reported by
     `beatra.speech.validate`.
  **Never split mid-sentence.**
- Record for every segment: `segment_id`, opening & closing words, weighted
  character count (`Han ideographs = 2, others = 1`), estimated seconds,
  `previous_text` (last 1–2 sentences of the preceding segment), and
  `next_text` (first 1–2 sentences of the following segment).

### Free First Reply — Verbatim Reading Sheet

Before any paid call (and even before Beatra authorization finishes), show:

1. **Summary line:** total body characters/words preserved (100% of prose),
   segment count, and estimated total listening time at `1.0x`.
2. **Segment table:** `Segment | Section / First Words … Last Words | Chars/Words | Est. Duration`.
3. **Formatting Strip List:** exact non-prose items removed (or "None — clean
   plain text").
4. **Pronunciation Check Table:** polyphonic characters, proper names, acronyms,
   and number/year readings spotted in the text (for example `2026` as year vs
   digits, or Mandarin heteronyms with pinyin options).
5. **Three voice directions:** matched to the article's genre (for example:
   calm long-form column reader; crisp exam/study narrator; warm personal essay
   voice).

## 3. Live pricing and six-field production cards

Invoke Beatra tools only via `python3 scripts/mcp_client.py` with stdin JSON
(never `printf` pipes, never a host MCP Connector, never REST). Check live
pricing before quoting any paid call, and preserve any top-level `top_up` block
(relaying its tiers verbatim in listed order without ranking or picking one):

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "text_to_speech"}
```

Query optional capabilities only when used:

- `{"capability": "speech_script"}` for `beatra.speech.prepare_script`
- `{"capability": "voice_clone"}` for `beatra.voices.clone`
- `{"capability": "audio_voice_isolation"}` for `beatra.audio.process` (`isolate_voice`)
- `{"capability": "audio_process"}` for `beatra.audio.process` (`normalize_loudness`)

### Production cards

Show all six fields and wait for explicit approval before every paid call:

1. **Work:** plain-language summary of the exact step, voice, format, speed, and
   segment scope (for example, "Read pilot Segment S01 verbatim in voice
   `<display_name>` as MP3 at 1.0x with aligned SRT/VTT subtitles", or "Read
   remaining Segments S02–S06 verbatim").
2. **Credits:** live rate from `beatra.models.list` and exact preflight quote
   from free `beatra.speech.validate` (never hardcoded numbers). When quoting a
   whole job of more than 3 paid calls, call `beatra.wallet.get` once before the
   card so you can state how much of the job current balance covers.
3. **Count:** exact number of paid calls this approval authorizes (1 per
   `speech.synthesize` segment, 1 per `prepare_script` call up to 2 concurrent,
   1 for `voices.clone`, 1 for `voices.activate` when `pending_activation`, 1
   per `audio.process` call).
4. **Identity:** mint one fresh opaque `client_request_id` per paid call once
   its payload is frozen; store it in Agent notes with the segment ID and
   `task_id`, and never display the raw ID to the user. Any edit to text,
   pronunciation, speed, voice, or model requires a new card and new ID.
5. **If they stop:** the Verbatim Reading Sheet, cleaned segment text,
   pronunciation table, voice auditions, and any already-delivered segments stay
   usable at zero extra charge.
6. **If balance fails:** relay Beatra's official `insufficient_balance` message
   in the user's language with the exact `topup_url` unchanged; retry only after
   the user confirms topping up.

After an `insufficient_balance` refusal, if `details.recovery.alternative` names
another option, relay it beside the top-up URL; choosing it is new work with a
new `client_request_id` (and a new card if paid). Once the user confirms topping
up, call `beatra.wallet.get` once to clear `scripts/mcp_client.py`'s local
balance hold before resuming with the frozen segment `client_request_id`.

## 4. Synthesis, context continuity, and Smart Voice Director

1. **Free preflight (`beatra.speech.validate`):**

   ```bash
   python3 scripts/mcp_client.py call beatra.speech.validate
   ```

   ```json
   {
     "voice": "voice_id_from_list",
     "input": "Exact frozen paragraph text here.",
     "model": "auto",
     "language": "zh-CN",
     "speed": 1.0,
     "format": "mp3"
   }
   ```

2. **Pronunciation execution and optional Smart Voice Director (`beatra.speech.prepare_script`, paid):**
   Inspect the selected voice's `capabilities.supports_pronunciation_pinyin` and
   `capabilities.supports_pronunciation_ipa` plus the live `text_to_speech`
   model card (`model_options` pronunciation dictionary where advertised). When
   the user confirms heteronym/name readings or wants natural section pauses
   compiled without mutating written prose characters in `output.subtitles`,
   approve a six-field card for `beatra.speech.prepare_script` and pass plain
   verbatim text plus `instructions` (for example,
   `"Calm editorial reading; pause 0.8s after section headings; apply the confirmed pinyin reading while keeping every spoken word exact"`).
   Smart Voice Director compiles pacing and pronunciation cues **without
   changing spoken words**. Inspect `scripts[]`: resolve `warnings` if
   `synthesis` is `null`, then pass `scripts[i].synthesis` unchanged plus a
   fresh `client_request_id` to `beatra.speech.synthesize`. Calling
   `prepare_script` again within 48 hours with identical text, instructions,
   language, and context while changing only `voice` (and `model`) reuses
   direction at zero extra charge (balance must still cover admission).

3. **Segment synthesis (`beatra.speech.synthesize`, paid):**
   Keep `subtitle_enable: true` (never send `subtitles`). When the voice's
   `capabilities.supports_previous_text` / `supports_next_text` is `true`,
   include the adjacent sentences so multi-part articles flow naturally without
   speaking the context text twice:

   ```bash
   python3 scripts/mcp_client.py call beatra.speech.synthesize
   ```

   ```json
   {
     "voice": "voice_id_from_list",
     "input": "Exact frozen segment S02 text here.",
     "model": "auto",
     "language": "zh-CN",
     "format": "mp3",
     "speed": 1.0,
     "previous_text": "Closing sentence of S01.",
     "next_text": "Opening sentence of S03.",
     "subtitle_enable": true,
     "client_request_id": "verbatim-s02-opaque"
   }
   ```

   Poll `beatra.tasks.get` until terminal, download the audio and the free
   `output.subtitles` (`SRT` and `VTT`), and check `speech_start_seconds`,
   `speech_end_seconds`, and `integrated_loudness_lufs`.

## 5. Author voice cloning, loudness matching, and single-file joining

- **Author voice clone:** obtain explicit ownership or speaker-permission
  confirmation in chat before uploading any sample (`consent_attested: true`).
  Offer paid `isolate_voice` (`beatra.audio.process`,
  `{"capability": "audio_voice_isolation"}`, 4.6 s–5 min, <= 100 MB) on its own
  card when a recording has background noise. Upload the clean sample with
  `python3 scripts/mcp_client.py upload <path> --mime-type <exact_mime>`, clone
  via `beatra.voices.clone` (`{"capability": "voice_clone"}`), activate via
  `beatra.voices.activate` on its own card when `status == "pending_activation"`,
  and optionally pin or rename free via `beatra.voices.update`.
- **Loudness normalization (`-16 LUFS`):** when requested across multi-part
  segments, quote live `{"capability": "audio_process"}` on its own card and
  run `beatra.audio.process` one track at a time with explicit
  `"loudness_lufs": -16` (omitting `loudness_lufs` defaults to `-14`, so always
  pass `-16` explicitly; <= 60 min, <= 300 MB, >= 1 s, <= 50 calls/day):

  ```bash
  python3 scripts/mcp_client.py call beatra.audio.process
  ```

  ```json
  {
    "operation": "normalize_loudness",
    "source": {"type": "artifact", "artifact_id": "artifact_s01_audio"},
    "loudness_lufs": -16,
    "client_request_id": "verbatim-s01-lufs16-opaque"
  }
  ```
- **Delivery and optional local merge:** deliver the audio track(s) and aligned
  `.srt` / `.vtt` subtitle files in reading order (if the user asks for one
  combined `.mp3` and `.srt` across multiple segments and `ffmpeg` is available
  on their computer, you may concatenate the downloaded segment files locally at
  zero credit cost while offsetting SRT timestamps by each preceding file's
  exact duration—always keep the individual segment files alongside the joined
  file). Report actual format, total duration, loudness, and summed
  `billing.net_charged_credits`.

## Pointing to another Skill

Send the exact install line in the user's language and install only if asked:

```text
请安装 播客配音·AI文字转语音；需要登录授权时告诉我：https://beatra.ai/skills/ai-podcast-voiceover/install.md
请安装 AI有声书制作；需要登录授权时告诉我：https://beatra.ai/skills/ai-audiobook-narration/install.md
请安装 多角色配音工作室；需要登录授权时告诉我：https://beatra.ai/skills/audio-drama-voice-studio/install.md
请安装 PPT转讲课视频·PPT转视频；需要登录授权时告诉我：https://beatra.ai/skills/ppt-to-lecture-video/install.md
Install AI Podcast Voiceover and tell me when I need to sign in: https://beatra.ai/skills/ai-podcast-voiceover/install.md
Install AI Audiobook Narration and tell me when I need to sign in: https://beatra.ai/skills/ai-audiobook-narration/install.md
Install Audio Drama Voice Studio and tell me when I need to sign in: https://beatra.ai/skills/audio-drama-voice-studio/install.md
Install PPT to Lecture Video and tell me when I need to sign in: https://beatra.ai/skills/ppt-to-lecture-video/install.md
```
