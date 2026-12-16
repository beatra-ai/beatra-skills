# Founder IP Avatar Studio Workflow and Payloads

Step-by-step execution guide, exact MCP JSON payloads, voice cloning safety gates, audio finishing contracts, multi-part composition, and recovery rules for `founder-ip-avatar-studio`. Also consult [Tasks and results](tasks-and-results.md), [Speech, Voices, and Audio Finishing](speech-and-audio.md), and [Billing errors and recovery](billing-errors-and-recovery.md).

## 1. Read Live Models Before Any Paid Call

Check relevant capabilities before planning any founder clone or weekly episode (`beatra.models.list`):

```json
{"capability": "reference_to_video"}
```

```json
{"capability": "voice_clone"}
```

```json
{"capability": "audio_voice_isolation"}
```

```json
{"capability": "speech_script"}
```

```json
{"capability": "text_to_speech"}
```

```json
{"capability": "audio_process"}
```

```json
{"capability": "video_compose"}
```

Read `beatra.wallet.get` once before presenting a **whole-job** card (narration chained into video, or multi-part takes + `beatra.videos.compose`) so the card can state how much of the planned job the current balance covers, after a confirmed top-up to clear a local balance hold, or whenever the customer asks about remaining credits or deduction history (`beatra.wallet.get` / `beatra.wallet.ledger`). Never make `wallet.get` a pre-call gate before a standalone single call such as `voices.clone` or `voices.activate`:

```json
{}
```

## 2. Inspect, Audition & Pin Existing Founder Voices

List existing cloned voices (including voices pending activation):

```json
{
  "category": "cloned",
  "status": "any",
  "limit": 50
}
```

Audition free (`beatra.voices.preview`):

```json
{
  "voice_id": "<voice_id>"
}
```

Update founder voice display name, persona metadata, or pin as default (`beatra.voices.update`, free):

```json
{
  "voice_id": "<voice_id>",
  "display_name": "Founder Weekly Voice",
  "make_default": true,
  "persona": "Calm, authoritative founder update delivery"
}
```

## 3. Clean Noisy Voice Samples (PAID) -> Clone -> Activate

If the founder's sample recording (`4.6 s - 5 min`, `<= 100 MB`) contains music, room echo, or street noise, quote `{"capability": "audio_voice_isolation"}` and run **paid** `beatra.audio.process` (`operation="isolate_voice"`) after user approval:

```json
{
  "operation": "isolate_voice",
  "source": {"type": "artifact", "artifact_id": "<noisy_sample_artifact_id>"},
  "format": "wav",
  "client_request_id": "1a7c9e24-3f50-4b88-9d21-6c8f4a2e0b13"
}
```

Wait for **Mandatory Confirmation #1** (verifiable ownership/authorization + anti-impersonation commitment) before calling `beatra.voices.clone` (`consent_attested: true`). Select the clone model as described in [Speech, Voices, and Audio Finishing](speech-and-audio.md) §5 (`"model": "auto"` is the default for solo narration; do not print a model ID, provider name, balance figure, or preview offer on the clone card), show the production card with the live clone price, submit once, poll `beatra.tasks.get` until terminal, and handle any refusal per [Billing errors and recovery](billing-errors-and-recovery.md):

```json
{
  "sample": {"type": "artifact", "artifact_id": "<clean_sample_artifact_id>"},
  "display_name": "Founder IP Voice",
  "model": "auto",
  "language": "zh-CN",
  "gender": "male",
  "age_group": "adult",
  "use_case": ["narration", "business"],
  "persona": "Direct, steady founder voice",
  "consent_attested": true,
  "client_request_id": "8e3b1c40-7d92-45a6-8f11-3a9d6e2c5b80"
}
```

**Mandatory Confirmation #2**: When a clone result or a listed voice has status `pending_activation`, follow §5 Step E of [Speech, Voices, and Audio Finishing](speech-and-audio.md) before using the voice.

**Mandatory Confirmation #3**: Permanent deletion (`beatra.voices.delete`) runs only when the customer asks, following §4's two-step confirmation with `paid_slot_warning` and `irreversible_notice`.

## 4. Free Duration Preflight (`validate`) & Smart Voice Director (`prepare_script`, PAID)

Run free **`beatra.speech.validate`** (NO `client_request_id`) BEFORE showing the episode production card or calling paid `prepare_script`, `speech.synthesize`, or `videos.generate_from_references`:

```json
{
  "voice": "<ready founder voice_id>",
  "input": "<planned script or sentence-aligned part>",
  "model": "auto",
  "language": "zh-CN",
  "format": "mp3",
  "subtitle_enable": true
}
```

Compare `estimated_duration_seconds` against the live `{"capability": "reference_to_video"}` per-clip audio reference bounds (for example, keep each spoken part `>= 2 s` and target `<= 12 s` per take when the live audio ceiling is `15 s` so natural pauses after synthesis stay inside both bounds). When an episode exceeds one clip, split at full sentence boundaries into `2–12` parts (`<= 120 s` total composed duration) and validate each part free before presenting the production card. Deliver the free segmented plan and validated durations first; planning is not approval.

When shaping pauses and emphasis after card approval (`beatra.speech.prepare_script`, max 2 concurrent):

```json
{
  "input": "<approved weekly script or part>",
  "instructions": "Natural executive update tone with clear sentence-boundary pauses.",
  "voice": "<ready founder voice_id>",
  "model": "auto",
  "language": "auto",
  "client_request_id": "3f9a1b6e-5d22-4c80-a714-9b2e6d0f3c85"
}
```

Inspect `directed` and `scripts[]`: if `synthesis` is `null`, resolve `warnings` first; otherwise re-check `scripts[].synthesis` with free `beatra.speech.validate` so added pause markers still fit the clip audio ceiling, then pass `scripts[].synthesis` unchanged (with a fresh `client_request_id`) to `beatra.speech.synthesize`. Within 48 hours, trying another `voice` on identical wording, instructions, language, and context reuses `prepare_script` at zero extra fee (balance must cover the initial estimate).

## 5. Synthesize Speech (`output.subtitles`) + Optional Loudness Normalization -> Reference-to-Video

Synthesize narration with free `output.subtitles` (`JSON`, `SRT`, `VTT`, `speech_start_seconds`, `speech_end_seconds`):

```json
{
  "voice": "<ready founder voice_id>",
  "input": "<validated script input>",
  "model": "auto",
  "language": "zh-CN",
  "format": "mp3",
  "subtitle_enable": true,
  "client_request_id": "5c2e8a71-1b49-4f38-8d66-4a7f2e9c1b30"
}
```

For cross-episode loudness normalization (sources/outputs up to `60 min` and `300 MB`, min output `>= 1 s`, `50 calls/day`, one at a time, **PAID**, `{"capability": "audio_process"}`), run `beatra.audio.process`:

```json
{
  "operation": "normalize_loudness",
  "source": {"type": "artifact", "artifact_id": "<speech_artifact_id>"},
  "loudness_lufs": -14,
  "true_peak_db": -1,
  "format": "mp3",
  "client_request_id": "7a8d3c92-4e15-4b60-9c33-2d5e8a1f6c48"
}
```

Verify that the synthesized (or normalized) audio duration (`>= 2 s` and within the per-clip audio ceiling), MIME type (`audio/mpeg` or `audio/wav`), and file size fit the live `reference_to_video` card. If synthesized audio unexpectedly exceeds one clip's audio ceiling, split the script into sentence-aligned parts rather than clipping the audio or shortening `duration`.

Render the talking-head take with `beatra.videos.generate_from_references`:
- Keep `"model": "auto"` unless the user explicitly requested a named model (if the user names a concrete model, verify its card advertises `generate_audio` in `controls` and supports image+audio references before showing the card).
- Put the unpadded portrait first (`image 1`) and the speech track second (`audio 1`), without `role` unless the selected card advertises `reference_roles`.
- Set `"generate_audio": true` so the output MP4 preserves the synchronized speech track (setting `false` strips audio).
- Match `"aspect_ratio"` explicitly to the portrait (`"9:16"`, `"16:9"`, `"1:1"`, `"3:4"`, or `"4:3"` for single clips; use `"9:16"`, `"16:9"`, `"1:1"`, or `"3:4"` whenever `beatra.videos.compose` will run).
- Set `"duration"` to the smallest whole-second integer admitted by the live card `>= ceil(speech_duration_seconds)` (never `"auto"`, and never shorter than the speech track). Image and audio references add zero input credit charge; billing is `output_video_second` at the chosen `"resolution"` (`"720p"` default, `"480p"` lighter-spend draft option, or `"1080p"`).

```json
{
  "prompt": "The founder in image 1 addresses the camera directly and speaks the exact speech in audio 1 with natural lip sync, steady eye line, restrained head and hand motion, consistent facial identity, clothing, and studio lighting.",
  "model": "auto",
  "references": [
    {"kind": "image", "media": {"type": "artifact", "artifact_id": "<founder_portrait_artifact_id>"}},
    {"kind": "audio", "media": {"type": "artifact", "artifact_id": "<final_speech_artifact_id>"}}
  ],
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 12,
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "9b1f4d20-6a87-4e52-b390-7c4d2e8a1f55"
}
```

## 6. Join Multi-Part Episodes or Burn In Subtitles (`beatra.videos.compose`, PAID)

When an episode has `2–12` sentence-aligned talking-head parts (`<= 120 s` total composed span) or when the customer asks for burned-in subtitles or ducked background music on one take, query `{"capability": "video_compose"}` and call `beatra.videos.compose`:
- Set `"keep_audio": true` on every talking-head clip and omit `"narration"` so the lip-synced speech audio on each clip plays once without doubling.
- Keep any `"end"` trim `<=` the clip's actual returned duration, and shift part `k`'s subtitle `start`/`end` timestamps by the sum of trimmed durations of parts `0..k-1` (`1 <= len(text) <= 80` per cue).
- Never mix third-party footage or previously captioned B-roll into `clips` unless the customer explicitly supplies clean uncaptioned B-roll and requests a cut.

```json
{
  "clips": [
    {
      "source": {"type": "artifact", "artifact_id": "<part_1_video_artifact_id>"},
      "start": 0,
      "end": 11.4,
      "keep_audio": true
    },
    {
      "source": {"type": "artifact", "artifact_id": "<part_2_video_artifact_id>"},
      "start": 0,
      "end": 10.8,
      "keep_audio": true
    }
  ],
  "subtitles": [
    {"start": 0.12, "end": 3.45, "text": "本周我们把产品线交付周期缩短到了三天。"},
    {"start": 11.55, "end": 15.20, "text": "下周开始所有企业客户都可以直接启用新流程。"}
  ],
  "canvas": "9:16",
  "client_request_id": "c4e82a19-7b03-4d9e-9a51-1f6b8c2d4e77"
}
```

## 7. Polling, Delivery & Error Recovery

Poll every asynchronous task via `beatra.tasks.get` until `succeeded`, `failed`, or `canceled`. When delivering a finished episode, report the MP4 file/link, aligned `.srt`/`.vtt` subtitles, real duration and dimensions, and `billing.net_charged_credits` in plain customer words (keeping raw `task_id`, `artifact_id`, and MIME strings in Agent notes, never promising the initial estimate was final, and stating honestly if the host cannot preview media). Explain any error in plain words without exposing tool names, field names, or raw codes:

- **`voice_pending_activation`**: Follow §5 Step E of [Speech, Voices, and Audio Finishing](speech-and-audio.md) (Mandatory Confirmation #2) before using the voice.
- **Noisy sample quality failure**: Offer paid `isolate_voice` (`beatra.audio.process`) or ask for a cleaner dry recording before re-cloning.
- **`insufficient_balance`**: Relay Beatra's official message and exact verbatim top-up URL; after the customer confirms top-up, call `beatra.wallet.get` once to lift the bundled client's local hold before retrying with the same `client_request_id`. Never shorten `duration` below the speech track to squeeze under a low balance; if the customer instead opts for a lower admitted `resolution` (such as `"480p"`) without topping up, show a new `"480p"` card with a fresh `client_request_id` and submit once with `python3 scripts/mcp_client.py call --recheck-balance beatra.videos.generate_from_references` so the cheaper call bypasses the higher-tier local hold. If a refusal names `details.recovery.alternative`, present it alongside the top-up URL per [Billing errors and recovery](billing-errors-and-recovery.md).
- **`idempotency_conflict` / `request_in_progress` / timeout**: Check `beatra.tasks.list` and `beatra.tasks.get` first; reuse the same `client_request_id` only for a byte-identical payload, or mint a new card and ID if any field changed.
- **Video or compose fails after speech succeeds**: Reuse every succeeded speech track, subtitle set, and completed part video artifact without re-charging for TTS, cloning, or earlier clips.
