# Requests by route

Every request below goes through the bundled client, after the production card is approved: the tool name after `call`, and the JSON on standard input. Save the JSON in your own working folder as UTF-8 without a byte-order mark, give its full path, and redirect it; in PowerShell, run the line inside `cmd /c "…"`. Do not pipe the JSON through `printf` or `echo`: on Windows a pipe can turn every non-English character into a question mark.

Replace the artifact IDs with the ones `upload` returned and the `client_request_id` with the one you minted for this call. Keep `"model": "gemini-nano-banana-3"` and `"count": 1` in every request.

## Text to image

```json
{
  "prompt":"A smiling banana astronaut sticker, thick white outline, flat cartoon shading, centered, nothing else in the frame.",
  "model":"gemini-nano-banana-3",
  "count":1,
  "canvas":{"type":"preset","tier":"2K","aspect":"1:1"},
  "background":"transparent",
  "output_relationship":"independent",
  "client_request_id":"<minted-id>"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.images.generate < request.json
```

Leave out `background` unless the user asked for a transparent or a solid background.

## Edit

`images[0]` is the photo being changed. Up to three more images guide the change, in order. Say in the prompt what each one is and what must not change.

```json
{
  "prompt":"Image 1 is the photo to edit. Replace only the plain wall behind the woman with a sunlit cafe interior, softly out of focus. Keep her face, hair, pose, clothes, and the framing exactly as they are.",
  "images":[{"type":"artifact","artifact_id":"<photo>"}],
  "model":"gemini-nano-banana-3",
  "count":1,
  "canvas":{"type":"preset","tier":"2K","aspect":"source"},
  "client_request_id":"<minted-id>"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.images.edit < request.json
```

An edit takes no `output_relationship` and no `edit_regions`: describe the area to change in words. To cut the subject out of its background, keep the photo as `images[0]`, say "remove the background, keep the subject exactly", and send `"background":"transparent"`.

## Combine

Every image is a reference for a new picture. Name each by its place in the array.

```json
{
  "prompt":"Image 1 is the bottle of serum; Image 2 is the mood and colour palette. Place the bottle from image 1 on wet black stone with soft morning light in the colours of image 2. Keep the bottle shape and its label text exactly.",
  "images":[
    {"type":"artifact","artifact_id":"<product>"},
    {"type":"artifact","artifact_id":"<mood>"}
  ],
  "model":"gemini-nano-banana-3",
  "count":1,
  "canvas":{"type":"preset","tier":"2K","aspect":"4:5"},
  "output_relationship":"independent",
  "client_request_id":"<minted-id>"
}
```

```text
python3 -X utf8 scripts/mcp_client.py call beatra.images.transform < request.json
```

For a combined picture, send an explicit `aspect` from the list below. `"aspect":"source"` follows the first image in the array (the live card's `source_aspect_anchor`), and the model may still vary the shape, so check the delivered size.

## Images the user sends

- Formats: JPEG, PNG, or WEBP. Convert anything else (HEIC, GIF, TIFF, PDF) before uploading, and say so.
- Up to 20 MiB per image, edges from 16 to 16384 pixels, and a shape between 1:8 and 8:1.
- Up to four images per call. When the user sends more, ask which four matter most.
- Images with transparency are accepted.
- Upload each local file once and reuse its artifact for later calls in the same session. A public `https` image URL can go straight into `images` as `{"type":"url","url":"https://..."}`.

## Sizes and shapes

`tier` is `1K`, `2K`, `4K`, or `8K`. The size in pixels follows the tier and the shape; check the delivered file for its real dimensions.

`aspect` is one of `1:1`, `4:5`, `5:4`, `3:4`, `4:3`, `2:3`, `3:2`, `9:16`, `16:9`, `7:3`, `1:4`, `4:1`, `1:8`, or `8:1`. Edit and combine also take `source`. When the destination names a shape the list lacks, pick the closest and say which.

Not available on this model: `seed`, `negative_prompt`, `enhance_prompt`, `palette`, `reasoning`, and `edit_regions`. Do not send them; write what to avoid into the prompt ("no text other than the headline").

## The price

Read the `gemini-nano-banana-3` entry in `models.json` and take the `pricing.options` entry whose `dimensions.resolution` matches the tier you will send. One call is one picture at that entry's price; a job is the sum of its calls. Prices change, so never reuse a number from memory, an older card, or this file.
