# Music video clip workflow

## Establish the music video clip

Use one accessible short music excerpt and one visual direction. Record the audio's actual MIME type, byte size, and real duration. Record every image's actual MIME type, width, height, aspect ratio, and byte size. Also record the hook or energy, dominant mood, pulse, visual motif, subject, movement, palette, camera, opening image, landing image, and any user-named must-keeps such as a specific scene, color, or visual effect.

Build a compact audio-visual map from these facts: hook or energy, dominant mood, pulse, visual motif, subject, movement, palette, camera, opening image, and landing image. Then write one positive prompt that encodes the visual response to the music for this single clip. One clear audio-visual concept keeps the result legible and reviewable; stacking unrelated visual directions in one prompt degrades mood and motion coherence.

## Upload only local media

The bundled upload helper is only for a local file the host Agent has already inspected:

```text
python3 scripts/mcp_client.py upload ./song-excerpt.mp3 --mime-type audio/mpeg
python3 scripts/mcp_client.py upload ./cover-art.png --mime-type image/png
```

Keep an existing HTTPS URL or Beatra artifact reference as its typed media input instead. Preserve every returned artifact reference. Never send a local path to a remote tool, and never describe upload as creative review.

For every other Beatra tool, invoke only the bundled `scripts/mcp_client.py`. Put the MCP tool name after `call` as the CLI argument and pass its JSON arguments on standard input:

```text
printf '%s' '{"capability":"text_to_video"}' | python3 scripts/mcp_client.py call beatra.models.list
```

Do not configure or use a host Beatra Connector and do not use a REST/OpenAPI fallback.

## Cut the song to the clip's section

The clip uses the chorus or strongest 20–30 seconds, not the whole song. When this
account has the music tools (run the client's `tools` command once per
conversation; they are there when it lists `beatra.music.edit` and
`beatra.audio.process`; see [music editing and audio](music-editing-and-audio.md)),
make that cut with one `beatra.audio.process` call: `operation: "trim"`,
`start_ms` where the section starts, and `end_ms` or `target_duration_ms`. Take
the section's start and end from the song's lyric timing when one was made;
otherwise ask the user where it starts and ends in minutes and seconds as their
player shows it ("chorus 1:05 to 1:35"), and convert that to `start_ms`/`end_ms`.
It is a paid call at the live `audio_process` price (`beatra.models.list` with `{"capability": "audio_process"}`), on its own card with its own `client_request_id`; name the part kept on that card. Use the returned
audio as the excerpt and read its real MIME type, size, and duration before the
video card. Without the tools, work from the excerpt the user supplies.

## Song video (MP4) for a Beatra song

For a song Beatra generated, when this account has the music tools (run the
client's `tools` command once per conversation; they are there when it lists
`beatra.music.edit` and `beatra.audio.process`), another option beside a
generated clip, with the two live prices compared, is a song video over its
cover art, made from the song as
generated, not from the cut excerpt: one `beatra.music.edit` call with
`operation: "deliverable"` and `kind: "video_mp4"`. If `beatra.music.edit` is not
listed, skip this option, and only when the user asked for it, say in one
sentence that it is not available yet. `video_options.author` and
`video_options.brand_text` (up to 50 characters each) appear in the video; use
only words the user gave. Read the live price from `beatra.models.list` with the
`music_video` capability, show its own card, and give it its own
`client_request_id`. That card shows the work, the live price, one call, its
own ID, that the song stays usable if the user stops, and that a short balance
is relayed with the returned message and its top-up URL exactly, with a retry
of the same ID only after the user says they have topped up; the
600-credit line and the top-up confirmation belong only to the video clip's
admission card. The song's `editable` field must be `{"native": true}`; a
trimmed or uploaded song cannot take it.

## Gift one cover when no still exists

A cover or opening still is not a hard input. When the visual direction exists and no usable cover or opening still is present, generate exactly one cover or keyframe with `beatra.images.generate`. Call `beatra.models.list` with `{"capability":"text_to_image"}` first. Show that image stage's own confirmation card. Freeze one opaque image-stage `client_request_id` and submit once:

```text
printf '%s' '{"prompt":"Album-cover keyframe of a neon-soaked night drive through rain, cinematic teal-and-magenta palette.","count":1,"client_request_id":"opaque-mv-cover-id"}' | python3 scripts/mcp_client.py call beatra.images.generate
```

Poll that image task to terminal, deliver the still, and inspect it. This gift-sized stage does not authorize any video tool. After the still is approved, prefer `beatra.videos.generate_from_references` (`references: [image, audio]`, `generate_audio: true`, explicit `aspect_ratio`) when the song excerpt should drive and play inside the clip (or `beatra.videos.animate` for a visual-only opening-frame clip).

## Preflight the live video card

Before any paid clip, call `beatra.models.list` with the capability matching the chosen route and inspect the current typed model cards:

- text plus compatible song audio → `{"capability":"text_to_video"}`;
- cover art, portrait, or visual reference images paired with the song audio → `{"capability":"reference_to_video"}`;
- visual-only strict opening frame → `{"capability":"image_to_video"}`;
- visual-only strict opening and ending art → `{"capability":"frames_to_video"}`.

Require a current card that admits the audio's actual MIME type, byte size, and real duration (including `reference_limits.audio_total_seconds` on `reference_to_video`), and every source image's actual MIME type, dimensions, and byte size. Inspect the real audio duration and write the smallest admitted whole-second video `duration` at or above that length. Do not shorten the track to cheapen the clip. Do not omit `duration` on `model=auto` or hard-code 8 / 10 / 15 when a shorter admitted integer still contains the excerpt. Confirm the live duration behavior, aspect-ratio handling, audio support, and price basis. Current cards may advertise particular accepted audio codecs, image codecs, reference counts, or duration maximums; these are live facts to read, not permanent constants or a reason to hard-code a model. If any actual fact is unavailable or no card admits a duration that contains the excerpt in full, stop before the paid call and request the smallest compatible source change, or, when this account has the music tools, offer a `trim` to that length and name the part kept.

Keep `model: "auto"` unless the user chose a concrete eligible model. Numeric cost estimates are provisional, require the current model card and stated assumptions, and never replace terminal billing.

## Build and submit the clip

On `reference_to_video` and `text_to_video`, pass `aspect_ratio` matching the cover art or target canvas (`"1:1"`, `"9:16"`, `"16:9"`, `"3:4"`, `"4:3"`, or `"adaptive"` when advertised on the live card); on visual-only `animate` or `interpolate`, omit `aspect_ratio` so the source frame governs unless the user asked for another ratio and the live card supports it. The prompt should encode the visual response to the music for this single clip, and reference the audio-visual map implicitly through the frozen mood, motif, and palette.

Before creating a video `client_request_id` or submitting `beatra.videos.generate`, `beatra.videos.animate`, `beatra.videos.interpolate`, or `beatra.videos.generate_from_references`, show the admission card with every field: route, tool, duration, resolution if set, aspect if set, provisional estimate, what the user keeps if they stop here, and what happens if the balance is short. Wait for explicit user approval of this card before minting the request ID or submitting (never ask the user to pre-confirm their balance before submitting).

### Text plus song audio — generate

The normal generate payload is:

```json
{
  "prompt": "A neon-soaked night drive through a rain-streaked city, reflections shimmering on the windshield, the beat syncing with passing streetlights, cinematic teal-and-magenta palette.",
  "model": "auto",
  "audio": {
    "type": "artifact",
    "artifact_id": "art_song"
  },
  "duration": 10,
  "client_request_id": "opaque-mv-generate-id"
}
```

### Cover art, portrait, or visual references paired with song audio — generate from references

Include at least one `kind: "image"` reference alongside the `kind: "audio"` song excerpt, set `generate_audio: true` and an explicit `aspect_ratio` matching the visual frame, and refer to the ordered references in the prompt:

```json
{
  "references": [
    {
      "kind": "image",
      "media": {
        "type": "artifact",
        "artifact_id": "art_cover"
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
  "prompt": "The cover art in image 1 comes alive in time with audio 1: light blooms across the frame, particles drift upward, and the subject moves rhythmically with the music.",
  "aspect_ratio": "1:1",
  "generate_audio": true,
  "duration": 8,
  "client_request_id": "opaque-mv-references-id"
}
```

### Visual-only strict opening frame (or strict opening and ending art) — animate / interpolate

When generating silent or model-audio visuals without embedding the song track inside the video call itself:

```json
{
  "image": {
    "type": "artifact",
    "artifact_id": "art_cover"
  },
  "model": "auto",
  "prompt": "The cover art comes alive: light blooms across the frame, particles drift upward, and the subject slowly turns toward the light.",
  "duration": 8,
  "client_request_id": "opaque-mv-animate-id"
}
```

```json
{
  "first_frame": {
    "type": "artifact",
    "artifact_id": "art_open"
  },
  "last_frame": {
    "type": "artifact",
    "artifact_id": "art_end"
  },
  "model": "auto",
  "prompt": "A surreal transition from a desolate moonlit shore to a vibrant sunrise festival, the energy building across the cut.",
  "duration": 10,
  "client_request_id": "opaque-mv-interpolate-id"
}
```

For every route, show the exact audio, source images, reference media when used, prompt, selected duration, model behavior, explicit controls, output count, and the prepaid admission card. Freeze all arguments and one opaque stable request ID. Submit the chosen video tool exactly once.

## Poll, recover, and cancel

Keep a private ledger entry for each stage: logical label, full frozen arguments, stable request ID, approval, creation time, create response, task ID, and terminal result. Record the returned task ID immediately and call `beatra.tasks.get` until `succeeded`, `failed`, or `canceled`. `queued` and `running` mean wait, not retry.

If the create response is lost, retry only the identical frozen payload with the same ID. If the task ID is lost, call `beatra.tasks.list` with the relevant capability, call `beatra.tasks.get` for plausible candidates, and match returned facts against that stage's private ledger. Recover the original before planning changed work. Never reuse an ID after any argument changes or replace a slow task with a duplicate.

On `insufficient_balance`, relay the returned message, keep the top-up URL inside the balance error exact, and retry the same frozen `client_request_id` only after the user says they have topped up.

Any change to music excerpt, visual direction, cover, prompt, model, duration, aspect ratio, or another control creates new logical paid work. Assign a new request ID and show that stage's new card; for the video clip, that is a new admission card (including what happens if the balance is short) and fresh user approval.

Cancel only at the user's request. Call `beatra.tasks.cancel` once for the known task and confirm a terminal state with `beatra.tasks.get`. If cancellation returns 409, continue polling the same task; cancellation remains unconfirmed and does not authorize another cancel or replacement work.

## Deliver and review real results

For a successful clip, deliver every returned video artifact or link and report only actual task status, resolved model, dimensions, duration, usage, and `billing.net_charged_credits`.

Review only media the host Agent can actually access. Check the clip for visual response to the music, motion, mood, subject stability, presence and handling of the track, ratio, and actual duration. Generative music-video creation does not guarantee deterministic beat synchronization or exact audio presence in the returned file. State visible drift and inspection limits honestly. If one focused revision would help, name the smallest change and wait for a new paid approval.
