# Requests by route

Every request goes through the bundled client: the tool name after `call`, and
the JSON on standard input. Save the JSON in your own working folder as UTF-8
without a byte-order mark, give its full path, and redirect it; in PowerShell,
run the line inside `cmd /c "…"`:

```text
python3 -X utf8 scripts/mcp_client.py call beatra.videos.generate < request.json
```

## What HappyWan takes

| Field | Value |
|---|---|
| `model` | `"happywan"` |
| `duration` | a whole number from 2 to 45 |
| `resolution` | `"480p"`, `"720p"`, or `"1080p"` |
| `aspect_ratio` | text and reference routes only: `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`, or `adaptive` |
| `generate_audio` | `true` or `false` |
| `watermark` | `true` or `false` |
| `return_last_frame` | `true` also returns the final frame as a picture |
| `output_format` | `"mp4"` or `"mov"` |

Leave out everything else. HappyWan refuses `seed`, `negative_prompt`,
`enhance_prompt`, `web_search`, `audio`, `driving_audio`, `audio_setting`, and
`reference_voice`, even when the value is `false` or empty. Write what the user
wants to avoid into the prompt as what should be there instead.

Always send a fixed number for `duration`. Never send `"auto"`: Beatra charges
the 45-second price first and returns the rest afterwards.

A file is `{"type":"artifact","artifact_id":"…"}` after an upload, or
`{"type":"url","url":"https://…"}` for a public link.

## Text to video — `beatra.videos.generate`

```json
{
  "prompt": "Early morning at a small bakery. The camera glides from the street through the open door to a tray of croissants coming out of the oven. Steam curls up, crust catches warm light. Sound: oven door, a soft crackle of pastry, quiet street outside.",
  "model": "happywan",
  "duration": 5,
  "resolution": "480p",
  "aspect_ratio": "9:16",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## Image to video — `beatra.videos.animate`

`image` is the exact first frame. `prompt` is optional; describe what moves.
Leave out `aspect_ratio`: the video keeps the picture's shape.

```json
{
  "prompt": "The dog lifts its head, blinks, and runs toward the camera through the tall grass. The camera stays low. Sound: wind, panting, paws on grass.",
  "model": "happywan",
  "image": {"type": "artifact", "artifact_id": "art_opening"},
  "duration": 5,
  "resolution": "480p",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## First and last frame — `beatra.videos.interpolate`

`last_frame` is required and `first_frame` is optional. Use two pictures of the
same shape. Leave out `aspect_ratio`.

```json
{
  "prompt": "The empty room fills with furniture piece by piece as daylight turns to evening. The camera holds still.",
  "model": "happywan",
  "first_frame": {"type": "artifact", "artifact_id": "art_first"},
  "last_frame": {"type": "artifact", "artifact_id": "art_last"},
  "duration": 6,
  "resolution": "480p",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## Reference to video — `beatra.videos.generate_from_references`

Up to 50 pictures, 10 videos, and 10 sounds, 70 files in all. Number them in the
order sent and give each a job in the prompt. Send only `kind` and `media` for
each one. Do not add first or last frames on this route.

```json
{
  "prompt": "The woman in image 1 unpacks the blue kettle in image 2 in a sunny kitchen and pours tea. Move the camera the way video 1 does. Follow the rhythm of audio 1.",
  "model": "happywan",
  "references": [
    {"kind": "image", "media": {"type": "artifact", "artifact_id": "art_woman"}},
    {"kind": "image", "media": {"type": "artifact", "artifact_id": "art_kettle"}},
    {"kind": "video", "media": {"type": "artifact", "artifact_id": "art_move"}},
    {"kind": "audio", "media": {"type": "artifact", "artifact_id": "art_rhythm"}}
  ],
  "duration": 8,
  "resolution": "480p",
  "aspect_ratio": "16:9",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## Video edit — `beatra.videos.edit`

`instruction` says what changes and what stays. The result is as long as the
source, so leave out `duration` and `aspect_ratio`. `references` is optional: up
to 50 pictures, 9 more videos, and 10 sounds, 69 files in all.

```json
{
  "model": "happywan",
  "source_video": {"type": "artifact", "artifact_id": "art_source"},
  "instruction": "Change the jacket to the red one in image 1. Keep the person, the movement, the background, and the camera as they are.",
  "references": [
    {"kind": "image", "media": {"type": "artifact", "artifact_id": "art_jacket"}}
  ],
  "resolution": "480p",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## Video extension — `beatra.videos.extend`

`direction` is `"after"` to continue the ending or `"before"` to add a new
opening. `duration` is the length of the file that comes back and must be longer
than the source: for a 5-second source and 10 more seconds, send `15`. Do not
promise that the file contains the original. No references or extra frames on
this route.

```json
{
  "model": "happywan",
  "video": {"type": "artifact", "artifact_id": "art_clip"},
  "direction": "after",
  "instruction": "The boat reaches the island. The passengers step onto the sand and look up at the lighthouse as it switches on.",
  "duration": 15,
  "resolution": "480p",
  "generate_audio": true,
  "watermark": false,
  "client_request_id": "<new opaque id>"
}
```

## Work out the price

Read `pricing` on the `happywan` entry for the route and resolution. Each line
gives `unit_price_credits` per second of `output_video_second` or
`input_video_second`:

```text
credits = unit_price_credits × seconds ÷ scale, added up over the lines that apply
```

- Text, image, and frame routes: the seconds produced.
- Reference route: the seconds produced, plus the seconds of any reference
  videos. Pictures and sounds add nothing.
- Edit route: the seconds produced, which equal the source, plus the seconds of
  the source and any reference videos.
- Extension route: the `duration` sent, plus the seconds of the source.

This is the estimate for the card. The finished task's
`billing.net_charged_credits` is the charge.
