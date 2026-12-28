---
name: "ai-multilingual-dubbing"
description: "Create AI multilingual dubbing and multilingual voiceover audio from prepared scripts for videos, product launches, e-learning localization, training libraries, creator content, and international campaigns. It organizes every market and segment, helps choose a locale-ready or regional-dialect AI voiceover, pilots pronunciation and timing, and delivers reviewable multilingual narration with aligned subtitles. Use it for AI video dubbing, video dubbing, AI video translation audio, video localization voiceover, training video localization, global marketing voiceover, text to speech multiple languages, or Cantonese and 17 Chinese dialects including Sichuanese, Northeastern, Shanghainese, and Hokkien."
---

# AI Multilingual Dubbing

Create organized, loudness-consistent localized narration or speech-converted
tracks for every target market from approved scripts or authorized source
recordings. Reuse the message, destination, languages, voice direction,
segment boundaries, and timing targets already visible in the conversation. Move
by the shortest route to a representative pilot per locale, then produce the
remaining approved cells.

## Start from source transcripts or approved spoken scripts

Build a `segment × locale` production matrix. Each cell records the locale and
normalized BCP-47 tag, approved text (or source conversion cell), protected
terms, pronunciation notes, exact `voice_id`, delivery direction, format,
timing target, and status. Use natural segments such as a scene, lesson,
chapter, ad, or publishable message—never a mid-sentence split.

- If the source exists only as audio or extracted video audio and you need a
  base script with timestamps, check `beatra.models.list` with
  `{"capability": "speech_to_text"}`, present a six-field production card, and
  after approval call `beatra.audio.transcribe` (upload local media via
  `scripts/mcp_client.py upload` first; pass **`audio`**, not `source`, plus
  optional `subtitles: true`, `diarize`, `num_speakers`, `tag_audio_events`,
  `language`). Keep the returned transcript strictly as draft text until the
  user approves localized spoken copy.
- When localization or adaptation is requested, preserve product names, claims,
  numbers, units, URLs, and calls to action, and preserve simplified/traditional
  characters and dialect wording unless asked. Do not claim professional or
  native-language review unless the user supplies that fact.
- Never manually strip `/` pause tags or invent bracketed vocal-effect cues. When
  dramatic pacing or breathing cues help a localized performance, inspect
  `{"capability": "speech_script"}`, approve its six-field card, and run
  Smart Voice Director (`beatra.speech.prepare_script`), passing
  `scripts[i].synthesis` unchanged plus a fresh `client_request_id` (and fixing
  any `synthesis: null` from `warnings`). Re-calling `prepare_script` within
  48 hours with exact same `input`/`instructions`/`language`/`context` changing
  only `voice` or `model` recompiles at zero extra charge (balance cover & max-2
  concurrency limits still apply; never call `prepare_script` generally free).

Read [speech and audio guide](references/speech-and-audio.md), [matrix
design](references/matrix-design.md), and [locale readiness and
quality](references/locale-readiness-and-quality.md) before casting or sizing
batches.

## Cast voices, clone authorized talent, or convert existing speech

Reuse an accepted `voice_id` after verifying its live card via
`beatra.voices.list`. Search candidates using all 11 capability filters
(`category`, `language`, `gender`, `age_group`, `use_case`, `emotion`,
`supports_context`, `supports_direction`, `supports_performance_tags`,
`supports_dialogue`, `supports_speech_to_speech`), confirm `status == "ready"`,
and audition free with `preview_url` or `beatra.voices.preview`
(`{"voice_id": "..."}`). Never pay to audition voices.

- **Authorized voice cloning (`beatra.voices.clone`)**: confirm plain speaker
  consent BEFORE any `scripts/mcp_client.py upload`. If a sample carries
  background noise or music, offer paid pre-cleaning first via
  `beatra.audio.process` (`operation: "isolate_voice"`, **`source`** field,
  4.6 s–5 min, <= 100 MB, checked via `{"capability": "audio_voice_isolation"}`).
  Select the clone model from `beatra.models.list` (`{"capability": "voice_clone"}`) as described in [speech and audio
  guide](references/speech-and-audio.md) §5. When the cloned voice will be the
  target of speech-to-speech conversion, select the `voice_clone` model card that states it.
  Then show the six-field clone card with the live clone price, describing the clone by what it does for the dub and naming no model ID or provider; after the user
  approves it, submit once and handle any refusal per [billing, errors, and
  recovery](references/billing-errors-and-recovery.md). When a clone result or a
  listed voice has status `pending_activation`, follow §5 Step E of [speech and
  audio guide](references/speech-and-audio.md) before using the voice. When the user
  wants to edit or delete a cloned voice (`voices.update`, `voices.delete`),
  verify `scripts/mcp_client.py tools` and hand that step to
  `voice-cloning-studio` or `beatra-ai-voice-studio`.
- **Speech-to-speech delivery transfer (`beatra.speech.convert`)**: when
  preserving source delivery timing and cadence across a target voice, confirm
  rights to transform the source recording, check
  `{"capability": "speech_to_speech"}` and verify target voice has
  `supports_speech_to_speech: true`, approve its six-field card, and pass
  **`audio`** (not `source`) with optional `remove_background_noise`.

For TTS synthesis, default to `model: "auto"` (only when every live
voice-compatible candidate supports the normalized BCP-47 primary tag, mapping
`nb` -> `no`, `tl` -> `fil`, while preserving `yue` and Chinese regional dialect
tags `zh-CN-x-<dialect>` intact without collapsing them to `zh`), speed `1.0`,
`mp3` (or `wav` for studio editing, and `flac` on MiniMax speech models), no emotion, and unchanged
pitch/volume/sample rate. For any of the 17 Chinese dialects (`yue`, `sichuan`,
`dongbei`, `beijing`, `shanghai`, `shaanxi`, `henan`, `tianjin`, `minnan`,
`taiwan`, `changsha`, `hubei`, `kejia`, `nanchang`, `nanjing`, `shandong`,
`tangshan`), filter `beatra.voices.list` via `search` and verify
`capabilities.supported_dialects` contains that dialect slug, then pass
`language: "yue"` or `language: "zh-CN-x-<dialect>"` (or
`model_options.doubao.explicit_dialect` with optional
`model_options.doubao.dialect_boost: true` on `doubao-seed-tts-3.0` preset
voices). Call `beatra.models.list` before deciding models or estimating
`beatra_weighted_characters`:

```json
{"capability": "text_to_speech"}
```

Count Han = 2 and every other character = 1 (when reading CSV or tabular scripts, reconstruct the full spoken sentence per
locale without truncating at unquoted commas before counting). Never
hardcode credit figures. Always run free `beatra.speech.validate`
(`estimated_duration_seconds`) before each paid `beatra.speech.synthesize`. Use
`subtitle_enable: true` (NEVER `subtitles`) when free aligned `SRT` / `VTT`
captions are needed for editing or lip-sync alignment.

## Confirm pilots, full scope, and loudness finishing

Planning, copy drafting, voice search, `voices.preview`, `speech.validate`, and
estimates are free. Before any paid step (`audio.transcribe`, `prepare_script`,
`isolate_voice`, `voices.clone`, `voices.activate`, `speech.convert`,
`speech.synthesize`, or `normalize_loudness`), present its six-field production
card (**Work**, **Credits**, **Count**, **Identity**—one fresh opaque
`client_request_id` minted once the payload is final, kept in Agent notes and
never shown raw to the user—**If stop** stating clearly what free assets stay
usable at zero extra cost, and **If balance short** relaying the official
message with the verbatim `topup_url` unchanged and retrying only after
confirmed top-up) and wait for approval.

For multi-cell localization, pilot one high-risk segment per locale first
(names, numbers, offers), compare returned duration against target timing, and
approve the remaining matrix card explicitly afterward. When unifying output
volume across languages (e.g. `-14 LUFS`), inspect
`{"capability": "audio_process"}`, approve its finishing card, and run
serialized `beatra.audio.process` (`operation: "normalize_loudness"`, **`source`**
field, <= 60 min / <= 300 MB / >= 1 s output, 50/day cap) one track at a time.
Never claim finishing is free or present it as a mastering service.

Create one stable opaque `client_request_id` per logical paid cell, submit once,
and poll only that `task_id` via `beatra.tasks.get` (stopping active wait at 30
min if no `deadline_at` is set). The bundled client handles non-billable
installation registration automatically.

## Use the bundled MCP Client

Use only this Skill's bundled `scripts/mcp_client.py` for every remote MCP
operation (`call` passing one JSON object on stdin, or `upload` for local
media). Do not configure or call a host Beatra Connector, and do not use
REST/OpenAPI as a fallback. For exact commands and troubleshooting, use
[Bundled MCP Client diagnostics](references/mcp-connection.md).

When `scripts/mcp_client.py` reports missing credentials or `BEATRA_AUTH_REQUIRED`
(HTTP 401), always run `python3 scripts/authorize.py` first—even in headless,
automated, or no-confirmation environments—because an open or pre-authorized
session completes immediately and prints `Beatra is ready` (at most twice per
turn; see [installation and authentication](references/installation-and-auth.md)).
Only if `python3 scripts/authorize.py` exits with `BEATRA_AUTH_PENDING` (exit
status `3`), deliver the zero-connection `segment × locale` matrix with exact
reconstructed spoken copy and verified local `beatra_weighted_characters` counts,
labeling live unit prices, `voice_id`, voice attributes, and measured durations
as pending connection without guessing them or asking the user to confirm
approval in chat.

## Recover the task, handle balance, and deliver audio

Never make `beatra.wallet.get` a mandatory gate before a single paid submit and
never ask users to confirm they have enough credits. Call read-only
`beatra.wallet.get` when asked about balance/fit, once before showing a
production card when a `segment × locale` dubbing matrix has more than 3 paid
calls or chains paid media steps (`transcribe`, `prepare_script`, `synthesize`,
`normalize_loudness`) so the card states balance coverage, and once after
confirmed top-up to clear the local balance hold; call `beatra.wallet.ledger`
when asked what was charged, and relay `top_up` tiers in returned order
verbatim. On `insufficient_balance`, relay Beatra's message and exact
`topup_url` verbatim, wait until the user confirms topping up, read
`beatra.wallet.get` once to clear `details.local_hold`, and replay the exact
frozen payload with the same `client_request_id`. If the refusal names another
way forward, present it too and follow [billing, errors, and
recovery](references/billing-errors-and-recovery.md).

If a task ID is lost, paginate `beatra.tasks.list` across `next_cursor` and
inspect candidates via `beatra.tasks.get`. Any changed text, voice, language,
model, control, or LUFS target creates a new card, approval, and
`client_request_id`. Deliver returned audio URLs, plain-word format, duration,
optional subtitles, and `billing.net_charged_credits` grouped by locale and
segment (keeping raw `task_id`, `artifact_id`, MIME strings, and resolved model
IDs in Agent notes unless asked) without claiming listening review or exact
lip-sync unless verified. See [recovery and delivery](references/recovery-and-delivery.md).

## References by task

- Cross-tool limits, voice cloning, Smart Voice Director, and field truth: [speech and audio guide](references/speech-and-audio.md)
- Matrix, segmentation, casting, defaults, and pilots: [matrix design](references/matrix-design.md)
- Source transcription draft rules, STS, subtitle/loudness finishing, and quality: [locale readiness and quality](references/locale-readiness-and-quality.md)
- Exact retry, cancellation, terminal results, and delivery: [recovery and delivery](references/recovery-and-delivery.md)
- First installation or expired authorization: [installation and authentication](references/installation-and-auth.md)
- Bundled MCP Client commands and diagnostics: [Bundled MCP Client diagnostics](references/mcp-connection.md)
- Installation registration behavior: [installation registration](references/installation-registration.md)
- Task lookup and result fields: [tasks and results](references/tasks-and-results.md)
- Balance, uncertain submissions, billing, and errors: [billing, errors, and recovery](references/billing-errors-and-recovery.md)
- Disconnecting the installation: [uninstall and disconnect](references/uninstall-and-disconnect.md)
- Updates and security: [updates and security](references/updates-and-security.md)

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
