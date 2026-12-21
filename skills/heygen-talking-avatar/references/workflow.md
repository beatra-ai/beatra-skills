# HeyGen Talking Avatar — Workflow and Payloads

Copyable JSON templates and operational checks for `heygen-talking-avatar`. Always invoke remote tools exclusively through the bundled `scripts/mcp_client.py` with the tool name as the CLI argument and one UTF-8 JSON file redirected on standard input (so non-English scripts never garble on Windows; in PowerShell, wrap the redirection inside `cmd /c "…"`). Save temporary JSON files in your own working folder, not inside the Skill folder. Never configure a host Beatra Connector and never fall back to REST/OpenAPI.

## 1. Check live model cards and saved avatars (free)

Save each request body as its own UTF-8 JSON file, then call:

```json
{"capability": "talking_avatar"}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.models.list < talking_avatar_card.json
python3 -X utf8 scripts/mcp_client.py call beatra.models.list < tts_card.json
python3 -X utf8 scripts/mcp_client.py call beatra.models.list < speech_script_card.json
python3 -X utf8 scripts/mcp_client.py call beatra.avatars.list < empty.json
```

(Where `tts_card.json` is `{"capability":"text_to_speech"}`, `speech_script_card.json` is `{"capability":"speech_script"}`, and `empty.json` is `{}`.)

Read from the live `talking_avatar` cards (`schema_version: "talking-avatar-interface.v1"`):
- `model`: `"heygen-avatar-6-turbo"` (what `"auto"` resolves to today) or `"heygen-avatar-6"`.
- `resolutions`: `supported` (currently `["1080p"]`) and `default`.
- `aspect`: `{"mode": "source_derived", "source": "image"}` — portrait photo yields portrait video, landscape yields landscape.
- `duration`: `{"mode": "source_derived", "source": "driving_audio", "min_seconds": 1, "max_seconds": 300}`.
- `prompt_max_units`: `1200` (`characters`).
- `controls`: `["prompt", "resolution", "model_options.heygen.motion_expressiveness"]`.
- `pricing`: per-second credit rate (`meter: "output_video_second"`) for each supported resolution.

Check the live `text_to_speech` card for per-call character limits before synthesizing long scripts.

## 2. Discover, audition, and preflight speech (free)

Save each payload to a UTF-8 JSON file and invoke:

`voices_list.json`:
```json
{"language": "zh", "limit": 20}
```

`voices_preview.json`:
```json
{"voice_id": "voice_selected"}
```

`speech_validate.json`:
```json
{
  "voice": "voice_selected",
  "input": "Your full script text here.",
  "model": "auto",
  "format": "mp3"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.voices.list < voices_list.json
python3 -X utf8 scripts/mcp_client.py call beatra.voices.preview < voices_preview.json
python3 -X utf8 scripts/mcp_client.py call beatra.speech.validate < speech_validate.json
```

- When the user picks a saved avatar from `beatra.avatars.list`, keep that avatar's paired `voice_id` unless the user asks for a different voice.
- `beatra.speech.validate` is free and takes **no** `client_request_id`.
- Stop **before** any paid synthesis if:
  1. `estimated_duration_seconds` exceeds the live `talking_avatar` `duration.max_seconds` (`300` seconds on current cards); leave headroom for pacing drift (~25%), or warn clearly if the estimate is above ~240–270 seconds;
  2. the script exceeds the selected voice model's single-call text ceiling from the live `text_to_speech` card.
- Offer to tighten the script or split it into episodes (one standalone MP4 per episode). Never cut words on your own.

## 3. Optional: Smart Voice Director pacing (paid)

Run only after the whole-job card is confirmed. Save `prepare_script.json`:

```json
{
  "voice": "voice_selected",
  "input": "Your full script text here.",
  "model": "auto",
  "client_request_id": "opaque-director-01"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.speech.prepare_script < prepare_script.json
```

- Preserves the customer's exact wording while adding pacing, pauses, and pronunciation cues.
- If `scripts[].synthesis` is `null`, resolve `warnings` before proceeding.
- Otherwise validate the prepared text free with `beatra.speech.validate`, then pass `scripts[].synthesis` unchanged to `beatra.speech.synthesize`.
- 48-hour reuse: calling `prepare_script` again with identical text, instructions, language, and context changing only `voice` (and `model` if needed) carries zero extra charge.

## 4. Synthesize speech with free aligned subtitles (paid)

Save `speech_synthesize.json`:

```json
{
  "voice": "voice_selected",
  "input": "Your full script text here.",
  "model": "auto",
  "format": "mp3",
  "subtitle_enable": true,
  "client_request_id": "opaque-tts-01"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.speech.synthesize < speech_synthesize.json
```

- Keep `subtitle_enable: true` (default) to receive free `output.subtitles` (`files.json`, `files.srt`, `files.vtt`) plus actual `duration_seconds`, `speech_start_seconds`, `speech_end_seconds`, and `integrated_loudness_lufs`.
- After synthesis finishes, verify actual `duration_seconds <= 300` (or the live card's `duration.max_seconds`) before submitting the talking-avatar video. If the real audio ran over the ceiling, stop and ask before generating video.

## 5. Upload local portrait or recording (free)

```text
python3 -X utf8 scripts/mcp_client.py upload ./portrait.jpg --mime-type image/jpeg
python3 -X utf8 scripts/mcp_client.py upload ./speech.mp3 --mime-type audio/mpeg
```

Accepted formats (from platform upload rules):
- **Portrait image**: `image/jpeg`, `image/png`, `image/webp`, `image/bmp`, `image/gif`, `image/tiff` (fitted to JPEG ≤ 2560 px long side, ≤ 5 MB during admission; EXIF orientation normalized automatically).
- **Speech audio**: `audio/mpeg`, `audio/mp3`, `audio/wav`, `audio/x-wav`, `audio/mp4`, `audio/x-m4a`, `audio/aac`, `audio/flac`, `audio/ogg`, `audio/webm`. Raw headerless PCM (`audio/L16`, `audio/pcm`) is rejected.

## 6. Whole-job confirmation card & wallet check

For a whole-job card (TTS + video, or Smart Voice Director + TTS + video), read `beatra.wallet.get` once just before showing the card (for a single supplied-audio call, read `beatra.wallet.get` only when asked about remaining balance):

```text
python3 -X utf8 scripts/mcp_client.py call beatra.wallet.get < empty.json
```

Show one concise six-field card covering every planned paid call (`prepare_script` if used, `synthesize` if scripted, and `generate_talking_avatar`):
1. **Work** — capability chain, chosen model (`auto` / `heygen-avatar-6-turbo` or `heygen-avatar-6`), `1080p`, orientation follows the portrait, expected duration, and explicit note that **any later wording/voice/photo change requires a full retake of the entire video**.
2. **Credits** — live unit price × quantity for each call, plus the estimated total (computed from the live cards just read).
3. **Count** — exact number of paid calls planned.
4. **Identity** — mint one opaque `client_request_id` per paid call once its payload is final and keep it in your notes; never show raw IDs to the customer.
5. **If we stop here** — what the user keeps at zero extra charge (drafts, voice audition, or already-completed audio; or nothing charged yet before the first call).
6. **If the balance is insufficient** — relay Beatra's official `insufficient_balance` message in the user's language with its exact top-up URL unchanged, wait until the user confirms they topped up, read `beatra.wallet.get` once, and retry with the same `client_request_id`.

## 7. Generate the talking-avatar video (paid)

Standard default (`auto` → `heygen-avatar-6-turbo`). Save `avatar_turbo.json`:

```json
{
  "image": {"type": "artifact", "artifact_id": "art_portrait_01"},
  "driving_audio": {"type": "artifact", "artifact_id": "art_speech_01"},
  "model": "auto",
  "resolution": "1080p",
  "prompt": "Calm presenter speaking clearly to camera with subtle natural head movement and relaxed posture.",
  "model_options": {"heygen": {"motion_expressiveness": "less"}},
  "client_request_id": "opaque-avatar-01"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.videos.generate_talking_avatar < avatar_turbo.json
```

Higher visual fidelity tier (only when the user asks for `heygen-avatar-6`). Save `avatar_hq.json`:

```json
{
  "image": {"type": "artifact", "artifact_id": "art_portrait_01"},
  "driving_audio": {"type": "artifact", "artifact_id": "art_speech_01"},
  "model": "heygen-avatar-6",
  "resolution": "1080p",
  "prompt": "Natural presenter delivery with gentle hand gestures and steady eye contact.",
  "model_options": {"heygen": {"motion_expressiveness": "default"}},
  "client_request_id": "opaque-avatar-02"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.videos.generate_talking_avatar < avatar_hq.json
```

Notes:
- Do **not** pass `duration` or `aspect_ratio` — the backend derives both from the inputs (`driving_audio` length and `image` shape) and ignores unknown fields on MCP.
- `model_options.heygen.motion_expressiveness` accepts `"default"` or `"less"` (calmer expressions, fewer/smaller gestures).
- `prompt` is optional (max 1,200 characters on HeyGen cards).
- Poll `beatra.tasks.get` until terminal; do not call `beatra.videos.compose` on long HeyGen outputs (videos > 120s exceed compose's limit). Deliver the MP4 and sidecar `SRT`/`VTT`/`JSON` subtitle files separately.

## 8. Poll, reconcile, and recover

`task_get.json`:
```json
{"task_id": "task_01"}
```

`tasks_list.json`:
```json
{"capability": "talking_avatar", "limit": 10}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.tasks.get < task_get.json
python3 -X utf8 scripts/mcp_client.py call beatra.tasks.list < tasks_list.json
```

- **`queued` / `running`**: wait and keep polling the same `task_id`. Never submit a duplicate because a multi-minute render feels slow.
- **`talking_avatar_busy` (`RATE_LIMITED` 429)**: HeyGen concurrency pool is full (no credits deducted). Wait about 60 seconds (`retry_after_seconds`), then resubmit the exact same frozen payload with a **new** `client_request_id` (as directed by `details.recovery.client_request_id: "new"`).
- **`invalid_media` / `provider_audio_decode_failed`**: Check that the audio is a supported encoded format (not headerless PCM) and that its real decoded duration matches what was submitted and stays within 1–300 seconds. Failed tasks refund automatically; confirm fix before starting a new paid call.
- **`safety_rejected`**: Upstream content review declined the portrait, audio, or prompt (refunded). Explain plainly and ask the user to adjust the flagged input.
- **`insufficient_balance`**: Relay the official message and exact top-up URL unchanged; retry the same frozen `client_request_id` only after the user confirms they topped up and you refreshed `beatra.wallet.get` once.
- **Lost create response**: Always inspect `beatra.tasks.list` for `{"capability":"talking_avatar"}` before retrying.
- **Cancel (`beatra.tasks.cancel`)**: Call only if the user asks. HeyGen does not support mid-run cancellation; a `409` means the task is still running, so keep polling.

## 9. Optionally save the portrait as a reusable avatar (free)

After delivering a video the user likes from a new portrait, offer once to save it. Call `beatra.avatars.save` **only** after the user agrees **and** confirms the portrait consent sentence (`self` or `authorized_other`). Save `avatar_save.json`:

```json
{
  "display_name": "Main presenter",
  "artifact_id": "art_portrait_01",
  "voice_id": "voice_selected",
  "consent_attested": true,
  "consent_subject": "self"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.avatars.save < avatar_save.json
```

Only set `"make_default": true` when the user asks or has no existing saved avatar.

## 10. Adjacent-skill routing

- **Multiple portraits or speaker cuts in one video** → `talking-avatar-video`.
- **Short clip (≤ 15s) where phone/desktop parity matters** → `talking-avatar-video` (`reference_to_video`).
- **Audio-only narration / podcast / article read-aloud** → `article-verbatim-to-audio` or `voiceover-narration-studio`.
- **Slide deck lecture (`.pptx` / PDF + optional teacher intro/outro)** → `ppt-to-lecture-video` or `lecture-video-maker`.
- **Need to revise one sentence of a finished HeyGen video** → Explain that a full retake is required at the live per-second rate; reuse the portrait artifact and re-synthesize only the changed audio before submitting a fresh `generate_talking_avatar` card.
