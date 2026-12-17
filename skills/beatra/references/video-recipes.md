# Video recipes

Use current models, constraints, and prices from `beatra.models.list` with the
capability payload for this recipe's tool (see [videos](videos.md)). Admit the
complete payload, write the shortest admitted duration (audio-led and extend
rules unchanged), and show the six-field production card from the main
instructions before creating `client_request_id` or submitting
`beatra.videos.generate`, `beatra.videos.animate`, `beatra.videos.interpolate`,
`beatra.videos.generate_from_references`, `beatra.videos.edit`, or
`beatra.videos.extend`. Carry this route's own facts into it: the tool being
called, and the duration, resolution, and aspect read from the live card beside
the provisional estimate. “Make the clip” is not approval. Example `duration`
and `resolution` values below are placeholders;
replace them with the shortest admitted duration and lowest admitted resolution
unless the user named a higher tier. After confirmation, create one opaque
`client_request_id`, call the selected billable tool exactly once, and poll
with `beatra.tasks.get`.

For local media, use only the dedicated bundled upload command. It validates
the `beatra.assets.upload` grant and completes the upload internally:

```bash
python3 scripts/mcp_client.py upload ./input.png --mime-type image/png
```

The command returns a media reference such as
`{"type":"artifact","artifact_id":"art_..."}`.
Do not replace it with an ordinary raw-tool call, host HTTP, or a hand-written
grant and PUT sequence.

## Generate from text

Call `beatra.videos.generate`:

```json
{
  "prompt": "A slow dolly toward a ceramic cup in warm window light",
  "model": "auto",
  "resolution": "720p",
  "aspect_ratio": "16:9",
  "duration": 6,
  "client_request_id": "vid-text-opaque-1"
}
```

## Animate one opening image

Call `beatra.videos.animate`:

```json
{
  "prompt": "The subject looks toward camera while the camera eases forward",
  "image": { "type": "artifact", "artifact_id": "art_first" },
  "resolution": "720p",
  "client_request_id": "vid-animate-opaque-1"
}
```

Decide `aspect_ratio` from the live `image_to_video` card: when the card advertises an `aspect_ratios` list, pass the frame's ratio explicitly; when it advertises no such list, omit `aspect_ratio` so the source frame governs.

Optional controls narrow the field before they do anything else. `duration:
"auto"` and `return_last_frame` are each admitted by only part of the catalogue,
so adding either changes which models `auto` may select, and therefore which
shape rule applies to the request you just changed. Add them only when the live
card lists them for the model you want, and re-read the shape rule when you do.

When supplied speech or singing audio must drive a portrait or still image, route to `beatra.videos.generate_from_references` below instead of passing audio on `animate`.

## Speak a portrait: presenter and digital-human clips

A talking presenter, spoken delivery, or digital-human clip uses
`beatra.videos.generate_from_references` (`{"capability":"reference_to_video"}`)
with `model: "auto"`, the portrait as `references[0]` (`kind: "image"`), the
narration as `references[1]` (`kind: "audio"`), `generate_audio: true`, explicit
`aspect_ratio` matching the portrait, and an audio-led integer `duration`. Order
matters, because the reference-video route constrains the audio you are about to
pay for.

1. Before any paid speech, call `beatra.models.list` with
   `{"capability":"reference_to_video"}` and confirm a current card admits
   ordered `image` and `audio` `references` (`reference_limits`). Compare the
   portrait's actual MIME type, width and height, aspect ratio, byte size, and
   alpha-channel presence against every advertised image constraint. A
   transparent PNG is a common headshot and a common rejection.
2. Pick an output format both cards accept. A format the speech card offers is
   not automatically one the video card admits, so read both before
   synthesizing. If the user asked for a format the video route rejects, say so
   before any paid call and let them choose; never switch it silently. Check
   length before you pay, not after: read the card's `audio_total_seconds` limit
   (such as `15` seconds per clip) and admitted `duration` range. Estimate the
   spoken length with free `beatra.speech.validate` and confirm a single clip
   can contain it; if the script runs longer, split at full sentence boundaries
   into parts that each fit and join the resulting clips with
   `beatra.videos.compose` (`keep_audio: true`, `<= 12` clips, `<= 120` seconds).
   Both free card reads are done by this point, so put every conflict they found
   — format, spoken length, and portrait fit — to the user in one message rather
   than one at a time.
3. Synthesize with `beatra.speech.synthesize`, then read the returned audio's
   actual duration, MIME type, and size rather than the requested ones. Hand
   the user the audio with those real facts and a chance to reject it before the
   video stage; a script preview is not an audio review. Say plainly when the
   host cannot play the file, and do not block on a review it cannot render.
   The whole-job card shown before this step already covers the video; if the
   user rejects the narration, stop before the video call.
4. Re-read the `reference_to_video` cards against those real audio facts, and
   re-check the portrait facts against the current card at the same time. The audio
   must clear the live minimum and fit within `reference_limits.audio_total_seconds`
   and an admitted output `duration` (including any `source_plus_output_max_seconds`
   rule on the live card). Take the smallest admitted integer `duration` at or
   above `ceil(speech_duration_seconds)` so no words are cut, and do not pad
   with silence. A fractional narration can leave a short held tail, so disclose
   it and trim each clip's `end` to the real speech length when composing.
5. Set `aspect_ratio` explicitly on `reference_to_video` to match the portrait's
   framing (`"9:16"`, `"16:9"`, `"1:1"`, `"3:4"`, or `"4:3"`; stick to `"9:16"`,
   `"16:9"`, `"1:1"`, or `"3:4"` whenever `beatra.videos.compose` will join
   clips), and keep `generate_audio: true` so the spoken track renders in the
   output MP4. When the destination needs a shape the portrait does not have,
   reframe or obtain a portrait composed for that shape first.

Call `beatra.videos.generate_from_references`:

```json
{
  "prompt": "The presenter in image 1 addresses the camera directly and speaks the exact narration in audio 1 with natural lip sync, steady eye line, restrained head motion, and a stable camera and background.",
  "model": "auto",
  "references": [
    { "kind": "image", "media": { "type": "artifact", "artifact_id": "art_portrait" } },
    { "kind": "audio", "media": { "type": "artifact", "artifact_id": "art_speech" } }
  ],
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 8,
  "generate_audio": true,
  "client_request_id": "vid-presenter-opaque-1"
}
```

Approved narration does not authorize the video call, and replacing the
narration is new paid work with fresh audio, a fresh production card, and a new
`client_request_id`. Treat identity, clothing, and background as must-keeps and
review the result for drift instead of promising exact preservation or perfect
lip sync.

## Generate toward a required last frame

Call `beatra.videos.interpolate`:

```json
{
  "prompt": "The product rises and rotates smoothly between the two views",
  "first_frame": { "type": "artifact", "artifact_id": "art_start" },
  "last_frame": { "type": "artifact", "artifact_id": "art_end" },
  "resolution": "720p",
  "duration": 6,
  "client_request_id": "vid-frames-opaque-1"
}
```

`last_frame` is required. Omit `first_frame` when the selected live model card
admits last-frame-only generation.

## Generate from multimodal references

Call `beatra.videos.generate_from_references`:

```json
{
  "prompt": "Video 1 presents Image 1 in a bright studio while preserving the music rhythm",
  "references": [
    {
      "kind": "image",
      "media": { "type": "artifact", "artifact_id": "art_product" }
    },
    {
      "kind": "video",
      "media": { "type": "artifact", "artifact_id": "art_presenter_video" }
    },
    {
      "kind": "audio",
      "media": { "type": "artifact", "artifact_id": "art_music" }
    }
  ],
  "resolution": "720p",
  "aspect_ratio": "adaptive",
  "duration": 6,
  "generate_audio": true,
  "client_request_id": "vid-refs-opaque-1"
}
```

Use `animate` instead if one image must be the exact opening frame.

## Edit an existing clip

Call `beatra.videos.edit`:

```json
{
  "source_video": { "type": "artifact", "artifact_id": "art_source_video" },
  "instruction": "Replace the cup with the blue bottle in Image 1 and keep the camera move",
  "references": [
    {
      "kind": "image",
      "media": { "type": "artifact", "artifact_id": "art_blue_bottle" }
    }
  ],
  "model": "auto",
  "resolution": "1080p",
  "duration": 8,
  "client_request_id": "vid-edit-opaque-1"
}
```

## Extend after one clip

Call `beatra.videos.extend`:

```json
{
  "video": { "type": "artifact", "artifact_id": "art_source_clip" },
  "direction": "after",
  "instruction": "Continue the camera move until the train enters the tunnel",
  "resolution": "720p",
  "duration": 12,
  "client_request_id": "vid-extend-after-opaque-1"
}
```

For footage before one clip, use the same `video` field with `direction: "before"`. Do not use
`last_frame` on extension; strict frame-to-frame generation belongs to `interpolate`.
