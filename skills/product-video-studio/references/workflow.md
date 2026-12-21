# Commerce video workflow

One product photo and the merchant's own product details become one vertical video that speaks. The selected route has route-dependent paid calls, two approval stages, and one review point where the merchant sees the real materials before the expensive video call runs.

Invoke every remote Beatra tool through the bundled client only. The tool name is the CLI argument; the arguments are JSON on standard input:

```text
printf '%s' '{"capability":"image_to_video"}' | python3 scripts/mcp_client.py call beatra.models.list
printf '%s' '{"capability":"video_compose"}' | python3 scripts/mcp_client.py call beatra.models.list
```

Upload a local file with the bundled helper, and keep the returned reference:

```text
python3 scripts/mcp_client.py upload ./product.jpg --mime-type image/jpeg
```

Do not configure or call a host Beatra Connector. Do not fall back to REST or OpenAPI. Never pass a local path to a remote tool.

## Free stage

Inspect the photo and prepare the frame plan per [the first frame](first-frame.md). Once it is admitted, upload it with the detected MIME type through `scripts/mcp_client.py upload`, complete the returned upload flow, and retain the resulting artifact ID. The direct-frame route and every transform request use that one artifact; do not substitute a local path in a remote payload. Collect claims and write the script per [writing the narration](copy-craft.md). Discover voices with `beatra.voices.list` (bilingual `search` and `supports_*` capability filters, checking the 11 `capabilities.*` fields), optionally audition free via `beatra.voices.preview`, and run free `beatra.speech.validate` to verify `estimated_duration_seconds` fits inside the clip budget before asking the merchant to confirm spend.

Read the live cards with `beatra.models.list` for `image_to_image`,
`speech_script` (when Smart Voice Director is used), `text_to_speech`,
`sound_effects` (when product foley/SFX hits are planned), `image_to_video`
(or `frames_to_video` for the two-frame route), and `video_compose`.
The image-to-image card admits the opening-frame transform; the speech card
admits the selected voice and language; the sound-effects card admits any SFX
duration (`0.5–30.0 s`) and format; the video card admits the strict opening
frame (and optional last frame) for silent motion; and `video_compose` lays the
narration (and optional aligned subtitles) over the finished clip. Everything
in voice discovery, audition, and `speech.validate` is free and revisable;
`speech.prepare_script`, `speech.synthesize`, `audio.generate_sfx`, the video
call, and `videos.compose` are paid steps confirmed before launch.

From `beatra.voices.list`, freeze one `status: ready` opaque voice ID together
with its current supported languages and compatible models. Use the live
text-to-speech card to confirm the requested BCP-47 language, chosen or auto
model behavior, output format, and current weighted-character price. Include
that voice ID, language, model choice, controls, and estimate in the
preparation confirmation.

## Selecting the video model

Keep the product's shape, label text, and logo locked on frame 1 by animating the frame silently (`beatra.videos.animate` on `image_to_video`, or `beatra.videos.interpolate` on `frames_to_video` for two frames) with `model: "auto"` (unless the merchant explicitly picked a concrete eligible model), no driving audio, and `generate_audio: false` when the card advertises it. Set integer `duration` to the smallest admitted whole second at or above the real narration length so `beatra.videos.compose` can lay the full narration cleanly (within its 120-second limit and 0.75-second narration overrun tolerance).

## Approval gate 1 — preparation

Show the selected route in one block, then freeze:

- the full narration script;
- the 9:16 canvas, **with the statement that changing the ratio later means producing every paid artifact again**;
- the ready voice ID, language, selected speech model behavior, and controls;
- every paid preparation call on the selected route, each with its current
  model and maximum price (minting each call's stable request ID in your notes after approval, never printing raw IDs on the card);
- that the video itself is confirmed separately.

A clear instruction to proceed counts as approval. Planning, comparing options, or an unresolved voice choice does not.

## Preparation — two paid calls

The direct-photo route prepares narration only. The standard vertical route
prepares one transformed opening frame and narration. A confirmed two-frame
route also prepares a related last frame after the opening frame is accepted.
Give each selected paid request its own stable opaque `client_request_id` and
submit it exactly once.

For an opening-frame transform, use the admitted image-to-image model and the
explicit vertical canvas selected from its live card:

```json
{
  "images": [{ "type": "artifact", "artifact_id": "art_product" }],
  "prompt": "A clean vertical product opening frame that preserves the product's shape, label, colour, logo, and material appearance.",
  "canvas": { "type": "preset", "tier": "2K", "aspect": "9:16" },
  "count": 1,
  "model": "the admitted image-to-image model",
  "client_request_id": "opaque-first-frame-id"
}
```

```json
{
  "voice": "voice_selected",
  "input": "The approved commerce script.",
  "language": "the admitted BCP-47 language",
  "format": "mp3",
  "model": "the admitted speech model or auto after live-card verification",
  "subtitle_enable": true,
  "client_request_id": "opaque-narration-id"
}
```

Use `mp3` when the live speech card supports it and the live `video_compose` card accepts the resulting `audio/mpeg`. If the merchant asked for a format the video route will not accept, explain that before synthesizing and settle on a compatible one. Do not substitute silently. Keep `subtitle_enable: true` (never send `subtitles`) to obtain free aligned `output.subtitles` (`JSON`/`SRT`/`VTT`) alongside `speech_start_seconds`, `speech_end_seconds`, and `integrated_loudness_lufs`.

When optional product foley or reveal sound effects strengthen the clip (for example a lid click, bottle pour, box open, or tactile UI chime), read `beatra.models.list` with `{"capability": "sound_effects"}`, list `beatra.audio.generate_sfx` as its own **paid** line on the confirmation card (never free) with its own `client_request_id`, and submit once (`0.5–30.0 s`, `loop: false` for hits or `true` for ambient beds):

```json
{
  "prompt": "Crisp ceramic lid snap and gentle tabletop placement, close dry studio foley, no music.",
  "model": "auto",
  "duration_seconds": 1.5,
  "loop": false,
  "format": "mp3",
  "client_request_id": "opaque-sfx-id"
}
```

Note that `beatra.videos.compose` lays the narration artifact cleanly over the silent product clip; deliver generated SFX hits as standalone cut-ready product audio assets alongside the finished clip (never pass them instead of narration).

The transform call and the synthesis call are independent; either order is fine.
For a two-frame route, the paid last-frame `images.edit` call is prepared only
from the accepted opening-frame artifact, with its focused edit prompt and
current price already covered by the selected preparation route.

On narration success, read the **actual** returned values: `audio.artifact_id`, `audio.duration_seconds`, `audio.mime_type`, `audio.size_bytes`, `audio.speech_start_seconds`, `audio.speech_end_seconds`, `audio.integrated_loudness_lufs`, and `subtitles` (`JSON`/`SRT`/`VTT`). A script preview or an expected duration is not a result.

## Review point

Show the first frame. Play the narration when the host can access it. Report
the real duration and actual MIME type, size, and artifact facts. When media
playback or viewing is unavailable, identify that review as unavailable rather
than inferring clarity, completeness, or visual quality from task metadata.

This is the point of the whole shape: the expensive call happens only after the merchant has seen and heard what it will be built from.

Re-admit against the current card before continuing:

1. narration duration at or above the card minimum, currently 2 seconds;
2. the smallest integer second at or above the real duration is within the model's supported durations;
3. audio size within the card's `max_size_bytes`;
4. audio MIME accepted by the card;
5. the `image_to_video` (or `frames_to_video`) card admits the approved frame(s) and planned silent duration, and `video_compose` accepts the `9:16` canvas (or `16:9`, `1:1`, `3:4`) and narration length (up to 120 seconds, overrun tolerance 0.75 s).

Any failure stops here. Shortening an over-long script and synthesizing again costs the cheapest call; discovering the same problem after the video call costs the most expensive one.

## Approval gate 2 — the shoot and compose

Read `beatra.wallet.get` once just before showing this multi-call card, and list both calls together with their live prices and estimated total:
- **Call 1 (silent product motion):** `beatra.videos.animate` (`image_to_video`, or `beatra.videos.interpolate` on `frames_to_video` for two frames), approved frame(s), motion direction, `model: "auto"` (unless explicitly requested), no driving audio (`generate_audio: false` when supported), integer duration `>= ceil(speech_duration_seconds)`, resolution if set, and live credit estimate.
- **Call 2 (narration overlay):** `beatra.videos.compose` (`video_compose`), muting the clip (`keep_audio: false`), `narration` artifact, optional aligned `subtitles`, `canvas: "9:16"`, and live credit estimate (each account may run `video_compose` up to 50 times per UTC day).

Also state what the user keeps if they stop here (the approved frame and narration) and what happens if the balance is short (`insufficient_balance` message and exact top-up URL). Planning, comparison, or “make the clip” is not approval. Approved preparation does not authorize the video. Wait for explicit user approval of this card (never ask the user to pre-confirm their balance before submitting), then freeze each call under its own new stable `client_request_id` kept in your notes.

## The shoot — silent clip, then compose

```json
{
  "image": { "type": "artifact", "artifact_id": "art_first_frame" },
  "model": "auto",
  "prompt": "A slow push-in on the product with steady lighting and a stable background; preserve shape, label text, and logo.",
  "duration": 13,
  "generate_audio": false,
  "client_request_id": "opaque-video-id"
}
```

Set `duration` to the smallest integer second at or above the real narration length so the full narration fits inside the clip (omit `generate_audio` if the live card does not advertise it). Submit `beatra.videos.animate` exactly once, poll until succeeded, then submit `beatra.videos.compose` once to lay the narration (and optional aligned subtitle cues) onto the video:

```json
{
  "clips": [
    { "source": { "type": "artifact", "artifact_id": "art_silent_product_clip" }, "start": 0, "end": 12.6, "keep_audio": false }
  ],
  "narration": { "type": "artifact", "artifact_id": "art_narration" },
  "canvas": "9:16",
  "client_request_id": "opaque-compose-id"
}
```

Trim `end` to the real narration length (never past the clip's returned duration).

## Two-frame route

When the merchant wants a camera move or a second face of the product, produce the second frame with `images.edit` on the accepted first frame — never as an independent generation — animate the transition silently with `beatra.videos.interpolate`, and then lay the narration in `beatra.videos.compose`:

```json
{
  "first_frame": { "type": "artifact", "artifact_id": "art_first_frame" },
  "last_frame": { "type": "artifact", "artifact_id": "art_last_frame" },
  "model": "auto",
  "prompt": "A measured move from the close product detail to the wider setting; preserve label text and logo.",
  "duration": 13,
  "generate_audio": false,
  "client_request_id": "opaque-video-id"
}
```

Submit `beatra.videos.interpolate` once, poll until succeeded, then run `beatra.videos.compose` with the same `narration` payload shown above. This route costs one paid image-edit call more than the default, so disclose it at gate 1 rather than after approval.

## Delivering and reviewing

Record the task ID immediately and poll that task with `beatra.tasks.get` until terminal. `queued` and `running` mean wait.

Deliver the returned video artifact, the resolved model, the returned dimensions and duration, and `billing.net_charged_credits`. Report only actual returned facts.

When the host can view or play the returned media, review the following and say
which parts could not be inspected:

- **Any face or mouth in frame.** The product is the subject; a human face, mouth, or figure appearing anywhere is a defect worth reporting and, if the merchant wants, regenerating.
- **Product fidelity.** Compare against the source photo. Shape, colour, finish, label text, logo placement.
- **Narration.** Audible presence, clarity, and completion to the last word.
- **Ending.** Any audible or visible silent hold or held frame.
- **Canvas.** The ratio the destination needs.

First-frame animation does not guarantee stable geometry or a clean subject in every frame. State visible drift honestly rather than describing the result as verified when it was not inspected. If one focused change would help, name the smallest one and wait for a new approval — it is new paid work.

## When something is redone

Each paid artifact stands alone. Redoing one never means regenerating the others.

| What went wrong | Redo | Reuse unchanged |
| --- | --- | --- |
| The first frame is not right | `images.transform` | The narration |
| The narration is too long or mispronounced | Shorten or polish (`prepare_script`), re-verify free via `speech.validate`, then `speech.synthesize` | The first frame |
| The video is not right | `videos.animate` (or `videos.interpolate`), then a new `videos.compose` | The first frame and the narration |
| The canvas ratio must change | Everything | Nothing — the ratio lives in the frame |

## Recovery

Keep a private ledger per paid stage: what it was for, the complete frozen arguments, its stable `client_request_id`, the approval, the create response, the task ID, and the terminal result.

If a create response is lost, resubmit only the identical frozen payload under the same ID. If a task ID is lost, list tasks for that capability, inspect plausible candidates, and match them against the ledger before considering a retry. A slow task is not a failed task. Never replace a running task with a duplicate.

On `insufficient_balance`, relay the returned message, keep the top-up URL inside the balance error exact, and retry the same frozen `client_request_id` only after the user says they have topped up. It is not a failed generation.

Cancel only when the merchant asks. Call `beatra.tasks.cancel` once and confirm the terminal state with `beatra.tasks.get`. A 409 means cancellation is unconfirmed: keep polling that same task and create no replacement work.

## Stopping before a paid call

Stop, say what is missing, and propose the smallest fix when:

- a media fact cannot be established, or fails the live card;
- a claim the merchant wants stated has not been supplied;
- the narration is shorter than the card minimum, or longer than the longest video that can contain it;
- no available `image_to_video` (or `frames_to_video`) model admits the frame(s) and silent duration, or the narration exceeds `video_compose` limits (120 seconds).

Do not guess a value, substitute a default silently, or submit to find out.
