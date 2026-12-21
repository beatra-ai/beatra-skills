# Used-car walkaround workflow

## Build the listing plan

Record only dealer-supplied facts. Separate listing identity, the
condition sheet, language, destination, optional listing photo, and
voice direction. Mileage, accident history, and maintenance records
may only be copied verbatim from the condition sheet. A missing fact
stays a named gap. Do not fill it from a similar car, a remembered
lot, or a model guess. Do not polish those lines.

Default plan: one 16:9 2K listing hero still and one speakable
walkaround script for the first named car. Keep the script short
enough for one 2–15s clip. Remaining stock is a later pack, not the
first submit.

## Upload an optional listing photo

If the dealer supplies a listing photo, inspect it first. Upload with
its exact MIME type. The helper completes the upload grant and HTTP
PUT, then prints the artifact reference:

```text
python3 scripts/mcp_client.py upload ./listing-hero.jpg --mime-type image/jpeg
```

Keep the artifact ID. The generate route does not require this file.
A photo is not a source for missing mileage, accident, or maintenance
facts. Never pass a local path to a remote tool.

## Read the live model cards

Call `beatra.models.list` with `text_to_image`, `text_to_speech`,
`image_to_video`, and `video_compose` (plus `{"capability": "speech_script"}` when Smart
Voice Director is used) before choosing model, canvas, format, duration,
or price:

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "text_to_image"}
```

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "text_to_speech"}
```

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "image_to_video"}
```

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "video_compose"}
```

```bash
python3 scripts/mcp_client.py call beatra.models.list
```

```json
{"capability": "speech_script"}
```

Discover voices with `beatra.voices.list` (bilingual `search` plus
`supports_direction`, `supports_emotion`, `supports_performance_tags`,
`supports_context`, inspecting all 11 `capabilities.*` metadata fields)
and optionally audition candidates free with `beatra.voices.preview`
(`{"voice_id": "voice_selected"}`):

```bash
python3 scripts/mcp_client.py call beatra.voices.list
```

```json
{"language": "zh", "use_case": "narration", "limit": 20}
```

```bash
python3 scripts/mcp_client.py call beatra.voices.preview
```

```json
{"voice_id": "voice_selected"}
```

Never put a display name in `voice`. Use `model: "auto"` for the still
and for speech unless the dealer chose a concrete compatible model.
When pacing beats, pauses, or pronunciation cues help delivery, prepare
the script via `beatra.speech.prepare_script` (Smart Voice Director,
keeping every verbatim mileage, accident, and maintenance line intact;
pass ready `scripts[].synthesis` unchanged, or if `scripts[].synthesis`
is `null`, inspect `warnings`; 48h re-call with identical copy changing only `voice`/`model` charges zero
extra credits; max 2 concurrent; never hand-author braced tags or strip
`/` pauses manually). Before freezing spend on the lead card, always run
free `beatra.speech.validate` to inspect `valid`, `weighted_characters`,
live `price_credits`, and **`estimated_duration_seconds`**: ensure the
estimated walkaround length fits comfortably inside the 2–15s walkaround
clip cut window *before* spending a credit. Use `mp3` when the live speech card supports it and `video_compose` accepts
the expected audio format. Require a current `image_to_video` card that admits
the listing hero still for silent first-frame motion. If `estimated_duration_seconds`
exceeds one 2–15s clip, stop and ask which verbatim lines belong in this clip
before paying. Do not stitch multiple cars.

```bash
python3 scripts/mcp_client.py call beatra.speech.validate
```

```json
{
  "voice": "voice_selected",
  "input": "The speakable walkaround with verbatim mileage, accident, and maintenance lines.",
  "model": "auto",
  "format": "mp3"
}
```

## Freeze and submit the lead still and speech

Show the six-field lead card from the root before the first billable
generate or synthesize. After approval, mint one opaque
`client_request_id` per slot. Submit each slot once:

```text
printf '%s' '{
  "prompt":"Create the listing hero still for this named used car. Print only condition-sheet lines that belong on the still. Do not invent mileage, accident, or maintenance facts.",
  "model":"auto",
  "count":1,
  "canvas":{"type":"preset","tier":"2K","aspect":"16:9"},
  "client_request_id":"opaque-used-car-still-01"
}' | python3 scripts/mcp_client.py call beatra.images.generate
```

```text
printf '%s' '{
  "voice":"voice_selected",
  "input":"The speakable walkaround with verbatim mileage, accident, and maintenance lines.",
  "subtitle_enable":true,
  "client_request_id":"opaque-used-car-speech-01"
}' | python3 scripts/mcp_client.py call beatra.speech.synthesize
```

A changed fact line, language, canvas, voice, format, model, or prompt
is new work: new card, new ID for the changed slot. Keep at most two
concurrent Smart Voice Director (`prepare_script`) tasks in flight and
run only confirmed lead slots.

Poll each lead task with `beatra.tasks.get` until terminal. Read
actual still bytes. Read actual `task.output.audio.mime_type`,
`task.output.audio.duration_seconds`, `task.output.audio.size_bytes`,
`speech_start_seconds`, `speech_end_seconds`, `integrated_loudness_lufs`,
and free aligned `task.output.subtitles` (`JSON`/`SRT`/`VTT`) when
present. Present or play the real audio when accessible. A script
preview is not an audio review. Lead acceptance is not video approval.

## Fit accepted speech to the walkaround clip

Refresh or re-read the current `image_to_video` and `video_compose` cards after
the lead succeeds. Recheck the still's actual MIME, dimensions, aspect ratio,
byte size, and alpha-channel presence, then confirm the accepted audio fits
inside one 2–15s clip and `video_compose` limits (up to 120 seconds, overrun
tolerance 0.75 s).

The accepted audio must be at least the video card's live minimum duration,
currently 2 seconds, and no longer than the longest eligible silent clip
duration that can contain the complete speech. Choose the smallest supported
integer video duration at or above the actual speech length. Do not truncate,
speed up, or add silence merely to force a match.

Keep `model: "auto"` on `image_to_video` unless the dealer chose a concrete
eligible card. Never silently swap the model. Omit `driving_audio` and pass
`generate_audio: false` when the live card advertises it so the hero car still
and printed condition-sheet lines stay locked as frame 1.

Read `beatra.wallet.get` once, show the two-call video card from the root before
creating each call's `client_request_id`, and after approval submit
`beatra.videos.animate` once, poll until succeeded, then submit
`beatra.videos.compose` once (trimming `end` to the actual speech duration,
never past the returned clip length):

```text
printf '%s' '{
  "image": {"type": "artifact", "artifact_id": "art_listing_still"},
  "model": "auto",
  "prompt": "A restrained walkaround push-in on the listing car. Keep the car identity and printed text stable. Do not add unstated mileage or accident claims.",
  "duration": 8,
  "generate_audio": false,
  "client_request_id": "opaque-used-car-video-01"
}' | python3 scripts/mcp_client.py call beatra.videos.animate
```

```text
printf '%s' '{
  "clips": [
    {"source": {"type": "artifact", "artifact_id": "art_listing_clip"}, "start": 0, "end": 7.6, "keep_audio": false}
  ],
  "narration": {"type": "artifact", "artifact_id": "art_walkaround_speech"},
  "canvas": "16:9",
  "client_request_id": "opaque-used-car-compose-01"
}' | python3 scripts/mcp_client.py call beatra.videos.compose
```

A changed still, audio, prompt, duration, or model is new work: new
card, new ID for the affected call.

## Recover and review

Poll `beatra.tasks.get` after a create response. If the response is
lost, search with `beatra.tasks.list` and match the private ledger
before any replay. Reuse an ID only with byte-identical arguments.
Cancel only when the dealer asks, then wait for a terminal state. If a
create returns no `task_id`, do not poll; reconcile before minting a
new ID.

Review visible and spoken mileage, accident, and maintenance lines
against the condition sheet. Report unread small type as unread. Do
not treat the still or clip as a certified vehicle history. Deliver
actual dimensions, duration, and `billing.net_charged_credits`.
