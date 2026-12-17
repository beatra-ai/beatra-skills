# Singing-photo workflow

## Establish the singing shot

Use one accessible portrait that the host Agent can inspect and one approved singing-audio excerpt. This workflow does not synthesize singing; speech synthesis creates speech, not singing, so do not represent voice cloning or ordinary TTS as a singing-audio generator.

Record the portrait's actual MIME type, width, height, aspect ratio, byte size, and alpha-channel presence. For supplied singing audio, record actual MIME type, duration, and byte size. Also record the occasion, face visibility, identity, framing, desired crop, background, performance direction, and user-named must-keeps. Prefer one clear front-facing portrait. Treat identity, clothing, framing, and background as review priorities rather than guarantees.

## Upload only local media

The bundled upload helper is only for a local file the host Agent has already inspected or listened to:

```text
python3 scripts/mcp_client.py upload ./singing-portrait.png --mime-type image/png
python3 scripts/mcp_client.py upload ./song-excerpt.mp3 --mime-type audio/mpeg
```

Keep an existing HTTPS URL or Beatra artifact reference as its typed media input instead. Preserve every returned artifact reference. Never send a local path to a remote tool, and never describe upload as visual or audio review.

For every other Beatra tool, invoke only the bundled `scripts/mcp_client.py`. Put the MCP tool name after `call` as the CLI argument and pass its JSON arguments on standard input:

```text
printf '%s' '{"capability":"reference_to_video"}' | python3 scripts/mcp_client.py call beatra.models.list
```

Do not configure or use a host Beatra Connector and do not use a REST/OpenAPI fallback.

## Prepare a new song or clean/trim the singing excerpt first

When the user does not have a singing excerpt yet, route the new-song stage to personalized-song-maker or ai-song-cover-studio. Before paying for that upstream music, prove the singing-photo video is reachable: call `beatra.models.list` with `{"capability":"reference_to_video"}` and confirm a current card admits the portrait plus the planned audio format and a duration envelope the route can contain (or trim to after generation). An audio-accepting model card proves only that submission is allowed, not that the full audio will be present in the returned video, so verify duration bounds now.

When the user supplies a full song or a singing track mixed with heavy backing instrumentation, prepare the driving vocal excerpt first using `beatra.audio.process` (see [music editing and audio](music-editing-and-audio.md)):

- **Trim to the chorus window (`operation: "trim"`):** query `{"capability": "audio_process"}` on `beatra.models.list` right before the card. Pass `operation: "trim"`, `source`, `start_ms` and `end_ms` (or `target_duration_ms`, plus optional `fade_in_ms` / `fade_out_ms` in the same call at no extra charge) so the excerpt matches a supported video duration.
- **Isolate singing vocals (`operation: "isolate_voice"` or `operation: "separate_stems"`):**
  - For single-track noise/backing cleanup (`4.6 s – 5 min` input, default WAV output), query `{"capability": "audio_voice_isolation"}` and run `operation: "isolate_voice"`.
  - For two-stem `[vocals, accompaniment]` separation (or six-stem `"multi_stem"`), query `{"capability": "audio_stem_separation"}`, pick the pricing entry whose `pricing[].dimensions.stem_mode` equals the requested `mode` (`"two_stem"` or `"multi_stem"`), or fall back to the option without `dimensions` when no option names that mode, and submit ONLY `operation: "separate_stems"`, `source`, `mode`, and `client_request_id` (never pass `format` to `separate_stems`).
- **Format check & conversion:** stem separation and voice isolation return in their own output format, and faint backing bleed may remain audible. Always inspect the resulting excerpt's real MIME type, duration, and byte size against `reference_to_video` audio constraints before video generation, running `operation: "convert_format"` (`{"capability": "audio_process"}`) on its own paid card if format adaptation is needed.

Every audio-preparation call is paid on its own six-field card (`Work`, live `Credits`, `Count`, new opaque `client_request_id`, `If we stop here`, `If balance fails`) — never free and never silently bundled onto the video card. Example trim payload:

```json
{
  "operation": "trim",
  "source": {"type": "artifact", "artifact_id": "art_full_song"},
  "start_ms": 48000,
  "target_duration_ms": 10000,
  "fade_out_ms": 500,
  "client_request_id": "opaque-chorus-trim-01"
}
```

Example stem-separation payload:

```json
{
  "operation": "separate_stems",
  "source": {"type": "artifact", "artifact_id": "art_chorus_excerpt"},
  "mode": "two_stem",
  "client_request_id": "opaque-vocal-stems-01"
}
```

Pass the JSON on standard input to `python3 scripts/mcp_client.py call beatra.audio.process`, poll `beatra.tasks.get` until terminal, and resume the singing-photo video preflight with the prepared vocal excerpt.

## Preflight the complete media chain

For the singing-photo video, call `beatra.models.list` with `{"capability":"reference_to_video"}` and inspect current typed model cards. Require a current card whose `reference_limits` admits ordered `image` and `audio` references (`audio_requires_image_or_video: true`, `audio_total_seconds`, currently 15 seconds). Compare the portrait's actual MIME type, width and height, aspect ratio, byte size, and alpha-channel presence against every image constraint currently advertised by that card. Compare the singing audio's actual MIME type, duration, and byte size against every audio reference constraint. Current cards may, for example, advertise no PNG alpha support, an image maximum of 20 MiB, and an audio maximum of 15 MiB and 15 seconds; these are examples of live facts to read, not permanent constants or a reason to hard-code a model.

The audio duration must be at least the card's live minimum duration, currently 2 seconds, and no longer than either `reference_limits.audio_total_seconds` or an eligible video duration (within `source_plus_output_max_seconds`) that can contain the complete excerpt. If terminal audio size is absent, obtain it from trusted artifact metadata; if it remains unavailable, stop before video submission. If any actual fact is unavailable or incompatible, stop before the paid call and request the smallest compatible source change.

## Fit the singing audio to the video

Choose the smallest supported integer video duration at or above the actual audio length so the singing is not clipped, using the selected live model card's duration range as the authority. Audio longer than `duration` would be truncated and audio shorter than `duration` leaves a brief held tail. Do not truncate or speed up approved audio or add silence merely to force a match. A fractional excerpt can leave the shortest unavoidable tail pause or held frame in an integral-duration video; disclose that possibility and inspect the ending after delivery.

Keep `model: "auto"` unless the user chose a concrete eligible model. Pass `aspect_ratio` matching the portrait's measured framing (`"9:16"`, `"16:9"`, `"1:1"`, `"3:4"`, or `"4:3"`), and keep `generate_audio: true` so the singing audio renders in the clip. If a destination needs another framing, ask for a portrait image already composed for that target or route through a suitable preprocessing workflow before returning with the new image; never silently stretch or crop the portrait. Omit optional controls unless the destination or an explicit user decision needs them and the live model card supports them.

Build a concise performance prompt referring to `image 1` and `audio 1` from engaged facial energy, natural mouth movement, a stable background, and named must-keeps. The normal video payload is:

```json
{
  "references": [
    {
      "kind": "image",
      "media": {
        "type": "artifact",
        "artifact_id": "art_portrait"
      }
    },
    {
      "kind": "audio",
      "media": {
        "type": "artifact",
        "artifact_id": "art_song"
      }
    }
  ],
  "model": "auto",
  "prompt": "The person in image 1 performs audio 1 with expressive singing mouth movement and engaged facial energy, keeping the portrait identity and background stable.",
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 10,
  "generate_audio": true,
  "client_request_id": "opaque-singing-video-id"
}
```

Before creating `client_request_id` or submitting `beatra.videos.generate_from_references`, show the admission card with every field: route, tool, portrait, prepared singing audio, `aspect_ratio`, audio-led duration, resolution if set, output count, provisional live estimate, what the user keeps if they stop here, and what happens if the balance is short (`insufficient_balance` top-up link). A request to make the clip is not approval. Wait for explicit user approval of this card (never ask the user to pre-confirm their balance before submitting), then freeze all arguments and mint one opaque stable request ID in your notes. Submit `beatra.videos.generate_from_references` exactly once.

## Poll, recover, and cancel each stage

Keep a private ledger entry for each music and video stage: logical label, full frozen arguments, stable request ID, approval, creation time, create response, task ID, and terminal result. Record each returned task ID immediately and call `beatra.tasks.get` until `succeeded`, `failed`, or `canceled`. `queued` and `running` mean wait, not retry.

If a stage's create response is lost, retry only its identical frozen payload with its same ID. If the task ID is lost, call `beatra.tasks.list` with the relevant capability, call `beatra.tasks.get` for plausible candidates, and match returned facts against that stage's private ledger. Recover the original before planning changed work. Never reuse a music ID for video, reuse an ID after any argument changes, or replace a slow task with a duplicate. On `insufficient_balance`, relay the returned message, keep the top-up URL inside the balance error exact, and retry the same frozen `client_request_id` only after the user says they have topped up. A changed video payload needs a new ID, a new admission card, and fresh user approval.

Cancel only at the user's request. Call `beatra.tasks.cancel` once for the known task and confirm a terminal state with `beatra.tasks.get`. If cancellation returns 409, continue polling the same task; cancellation remains unconfirmed and does not authorize another cancel or replacement work.

## Deliver and review real results

For a successful song stage, deliver the returned audio artifact or link and report only actual model, duration, format, usage, and net charge facts. For a successful singing-photo video, deliver every returned video artifact or link and report only actual task status, resolved model, dimensions, duration, usage, and `billing.net_charged_credits`.

Review only media the host Agent can actually access. Check the final video for recognizable identity and must-keeps, mouth and facial movement, singing performance energy, audio presence and synchronization, stable framing, background and wardrobe, a clean ending, ratio, and actual duration. Audio-driven generation does not guarantee phoneme-perfect lip sync or exact identity across every frame. State visible drift and inspection limits honestly. If one focused revision would help, name the smallest change and wait for a new paid approval.
