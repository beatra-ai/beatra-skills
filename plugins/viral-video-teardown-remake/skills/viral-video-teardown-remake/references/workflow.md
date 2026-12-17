# Remake workflow

One reference clip becomes a teardown, an approved shot list and rebuild plan, a set of beat frames, a narration track, and — depending on the chosen route — either one finished vertical video or a segmented set of sources with captions and a timecoded edit list for the user's own cut. Two approval stages for the generation work, one review point where the user sees the real materials before the expensive video work runs, and, ahead of all of them, up to two paid calls each confirmed on its own: a lookup, only when the reference is read from a link, and a `beatra.videos.understand` read, only when the reference is a video file whose frames still need reading.

Invoke every remote Beatra tool through the bundled client only. The tool name is the CLI argument; the arguments are JSON on standard input:

```text
printf '%s' '{"capability":"text_to_image"}' | python3 scripts/mcp_client.py call beatra.models.list
```

Do not configure or call a host Beatra Connector. Do not fall back to REST or OpenAPI. Never pass a local path to a remote tool.

## Optional lookup gate — before anything else

Only when the user brings a link and asks for it to be read. Skipping it is the ordinary shape of this route, and a teardown from screenshots is a real teardown.

The lookup is prepaid and confirmed on its own, separately from the frames and the video, because it happens before the user has seen a teardown and therefore before they have committed to anything. Name the post, its comments, or its transcript in plain words together with the `operation_key` each maps to, quote the price `beatra.social.tools.get` just returned, say how many lookups the plan contains — the post, the comments, and the transcript are three separate charges — and say that the teardown can run at no cost on what they already have, and that if the balance is short, the official message and its top-up link are relayed unchanged and the lookup runs only after the user says they have topped up. Then run it per [reading the reference from a link](reference-lookup.md).

```text
printf '%s' '{"query":"video by url","platform":"tiktok","capability_family":"content"}' | python3 scripts/mcp_client.py call beatra.social.tools.search
```

One `beatra.social.execute` is one lookup and one charge; a second page of comments is a second charge and a second decision for the user. Carry every returned figure into the teardown with its read time attached.

## Reading the reference — optional visual and audio transcription gates

Only when the reference is a video or audio file whose visual frames or verbatim speech still need reading. For screenshots, a user-pasted transcript, or the user's own account of it, these costs never arise, and the teardown from those is just as real.

Reading the visual frames is one `beatra.videos.understand` call, billed per admitted input-video second, per [reading the reference](teardown.md). **It admits at most 50 MiB and 360 seconds of input video — a fixed tool limit, not a live-card figure — and rejects anything past either one before any charge is made.** State both limits before the price is quoted, so a long or heavy reference is ruled in or out before the user commits to anything. It is prepaid and confirmed on its own, separately from the frames and the video, the same way the lookup above is: read the live per-second price from `beatra.models.list` with capability `video_to_text`, quote that — never a number from memory — and say plainly that the teardown can still run at no cost from screenshots, a transcript, or the user's own account instead, and what happens if the balance is short: the official message and its top-up link are relayed unchanged, and the read runs only after the user says they have topped up. Only once the user agrees, and the file is confirmed to sit inside both limits, does `beatra.videos.understand` run.

```text
printf '%s' '{"capability":"video_to_text"}' | python3 scripts/mcp_client.py call beatra.models.list
```

When an uploaded video or audio reference lacks both a supplied transcript and YouTube captions and the user wants exact verbatim hooks, speaker diarization, or non-speech audio events transcribed, quote the live per-second price from `beatra.models.list` with `{"capability": "speech_to_text"}`, state its limits (`<= 60 min`, `<= 100 MiB`), note the free alternative (user transcript/screenshots), say what happens if the balance is short (the official message and its top-up link, relayed unchanged; the transcription runs only after the user says they have topped up), and wait for separate explicit confirmation before calling `beatra.audio.transcribe`. Pass `diarize: true` (plus `num_speakers` when known), `tag_audio_events: true`, and `subtitles: true` (free JSON/SRT/VTT subtitle outputs alongside the verbatim text).

```json
{
  "audio": {"type": "artifact", "artifact_id": "art_reference_clip"},
  "model": "<speech_to_text model id from live card>",
  "diarize": true,
  "tag_audio_events": true,
  "subtitles": true,
  "client_request_id": "opaque-transcribe-id"
}
```

Once those confirmed reads finish — or once the user has supplied screenshots, a transcript, or their own account instead — nothing further is charged until approval gate 1: the teardown, the rewrite, the shot list, and the route decision are all free.

## Free stage

Produce the teardown from whatever reference material is now in hand — the confirmed `beatra.videos.understand` / `beatra.audio.transcribe` reads if they ran, or the screenshots, transcript, or account the user gave instead — per [reading the reference](teardown.md). Rewrite it onto the user's subject and produce the shot list per [rewriting onto your subject](remake-plan.md). Browse preset voices with `beatra.voices.list` and audition candidates free with `beatra.voices.preview` (`{"voice_id": "<id>"}`).

Read the live cards with `beatra.models.list` for `text_to_image` and `text_to_speech` — plus `speech_script` if using **Smart Voice Director**, `audio_voice_isolation` if cleaning a noisy clone sample, and `audio_process` if normalizing or trimming final audio: the image card admits the canvas and count, the speech card admits the selected voice, language, and output format. Also read the live card for whichever video capability the shoot call will actually use — `reference_to_video` for `beatra.videos.generate_from_references` on a single continuous audio-led take or on a segmented rebuild's unit built from ordered references, `image_to_video` for `beatra.videos.animate` on a silent segmented unit with one opening frame, `frames_to_video` for `beatra.videos.interpolate` on a silent segmented unit with first and last frames locked, or `video_extend` when a shot must be continued past the unit ceiling — since that is the card whose admitted input combination, audio reference ceiling, and supported duration actually govern this route's video call.

From `beatra.voices.list`, freeze one `status: ready` opaque voice ID together with its current supported languages and compatible models. Use `beatra.speech.validate` (free preflight) and the live text-to-speech card to confirm the requested BCP-47 language, model behaviour, output format, `estimated_duration_seconds`, and current weighted-character price.

Everything in this stage is free and revisable. The shot list is approved here, before any estimate is shown, because revising it later means redoing paid artifacts. A lookup already run cannot be un-run, and neither can a `beatra.videos.understand` read already run — that is why each has its own gate above rather than sitting inside this one.

**Budget the narration before the shot list goes up for approval, while it is still free text.** For a single continuous take, the finished clip has to be at least as long as the spoken track, and the selected live model card sets the ceiling: total the spoken fields at roughly four to five Chinese characters or two to three English words per second, compare that against the card's longest supported duration, and cut until it fits. A segmented rebuild does not carry that same ceiling on the narration as a whole — the unit split is what absorbs a clip longer than any one model card allows, and the single continuous track is one the user aligns in their own editor from the edit list's timecodes rather than one that drives any unit's duration, per [three rebuild routes](rebuild-routes.md). Do this before the shot list goes up for approval regardless of route — after synthesis the same cut costs a second paid call, and after a video call it costs one of the most expensive ones.

## Selecting the video model

For a single continuous take, the clip must carry the supplied narration, so route it to `beatra.videos.generate_from_references` (`{"capability": "reference_to_video"}`) with `model: "auto"` (unless the user explicitly selected a concrete eligible model).

Read the current `reference_to_video` cards and verify `reference_limits` admits ordered `image` and `audio` references (`audio_requires_image_or_video: true`, `audio_total_seconds` currently 15 seconds) plus `generate_audio: true`, an explicit `aspect_ratio` matching the approved canvas (default `"9:16"`), and an integer `duration` (within `source_plus_output_max_seconds` when advertised) that contains the entire narration. Because `reference_to_video` accepts multiple ordered `image` references alongside `audio`, it can carry both opening/closing visual frames and subject/product reference images while `model: "auto"` routes directly to the primary reference-video model.

Under a segmented rebuild, no unit's generation call carries the narration as input at all — the single continuous track is delivered separately, and the user aligns it in their own editor from the edit list's timecodes, per [three rebuild routes](rebuild-routes.md). Keep `model: "auto"` unless the user chose a concrete eligible model, read the card for whichever capability each unit's own call uses (`image_to_video`, `frames_to_video`, `reference_to_video`, or `video_extend`), and read its `duration` and `aspect_ratio` rules before committing to it.

For images and speech, omit `model` unless the user asked for a specific one.

## Approval gate 1 — preparation

Show the selected route in one block, then freeze:

- the approved shot list, which beats become generated frames, and — per the chosen route — either that only the opening frame is animated into the clip while every other marked frame is delivered as a still for the user's own edit, or that each unit in the sequence gets its own reference frame and its own generation call, delivered as segment sources with captions and a timecoded edit list, per [three rebuild routes](rebuild-routes.md);
- the 9:16 canvas, **with the statement that changing the ratio later means producing every paid artifact again**;
- the ready voice ID, language, speech model behaviour, and controls (after free `beatra.voices.preview` auditioning and free `beatra.speech.validate` preflight) — or, when the user chose to clone one instead, the live `voice_clone` price (plus optional `isolate_voice` pre-clean price if needed);
- every paid preparation call, each with its current maximum price — including optional `beatra.speech.prepare_script`, optional `beatra.voices.clone` / `isolate_voice`, and any confirmed `beatra.audio.process` finishing step;
- when the card lists more than three paid calls, how much of them the current balance covers, from one `beatra.wallet.get` read just before the card;
- that the teardown, the shot list, and the rebuild plan stay theirs at no charge if they stop here;
- what happens if the balance is short: the call that meets it returns `insufficient_balance` without producing anything; relay its official message in the user's language with the top-up link unchanged, deliver what already finished, and resubmit the unfinished calls under their original request IDs only after the user says they have topped up;
- that the video itself is confirmed separately.

Mint each paid call's stable `client_request_id` once its payload is final and keep it in your own notes; it never appears on the card.

A clear instruction to proceed counts as approval. Planning, comparing options, or an unresolved voice choice does not.

## Preparation — the paid frame and narration calls

**When the voice lock is satisfied by cloning instead of a ready pick.** The default costs nothing: pick one `status: ready` voice with `beatra.voices.list`, audition with free `beatra.voices.preview`, and reuse that id for the whole clip — offer this first. Only when the user explicitly asks for a voice built from their own sample does `beatra.voices.clone` run, and it is gated like every other paid call here: if the sample (`4.6 s – 5 min`, `<= 100 MiB`) has background noise or music, offer optional paid `beatra.audio.process` (`operation: "isolate_voice"`, `source`, capability `audio_voice_isolation`) first on its own confirmed line; then read the live `voice_clone` card with `beatra.models.list`, quote its current price, and get the user's explicit confirmation before submitting. Set `consent_attested: true` only once the user attests they hold the rights to clone that sample — never set it on their behalf. Give each step its own stable `client_request_id`, submit once, and poll `beatra.tasks.get` to terminal before using the instant-ready returned voice id as `voice` in the narration call below. See [speech and audio](speech-and-audio.md).

```json
{
  "operation": "isolate_voice",
  "source": { "type": "artifact", "artifact_id": "art_noisy_voice_sample" },
  "client_request_id": "opaque-isolate-voice-id"
}
```

```json
{
  "sample": { "type": "artifact", "artifact_id": "art_clean_voice_sample" },
  "display_name": "Cloned voice for this remake",
  "consent_attested": true,
  "client_request_id": "opaque-voice-clone-id"
}
```

When the narration script needs natural pauses, hook emphasis, or polyphonic reading fixes, run confirmed paid **Smart Voice Director** (`beatra.speech.prepare_script`, capability `speech_script`; re-calling within 48 hours with the same `input`, `instructions`, `language`, and `context` changing only `voice` or `model` carries zero extra charge, max 2 concurrent, balance still covers initial estimate). Inspect `directed` and `scripts[]` (follow `warnings` when `synthesis` is `null`), never hand-author braced markup, then run free `beatra.speech.validate` (`subtitle_enable: true`) to get `estimated_duration_seconds`, weighted characters, and live credits before submitting one `beatra.images.generate` call per marked beat and one `beatra.speech.synthesize` call for the whole narration (keeping `subtitle_enable: true` so free aligned JSON/SRT/VTT subtitles and sentence timings return with the audio). Give each its own stable opaque `client_request_id` and submit it exactly once. Optional paid audio finishing (`beatra.audio.process`, `normalize_loudness` default `-14 LUFS`, `trim`, `fade`, up to 60 minutes and `<= 300 MB`, min output `>= 1 s`, always passing `"operation"` and `"source"`) takes its own confirmed card at live `audio_process` price and is never called free or `"mastered"`.

```json
{
  "prompt": "The on-screen field for this beat, written as a scene: subject, framing, setting, lighting, and motion, with no dialogue.",
  "canvas": { "type": "preset", "tier": "2K", "aspect": "9:16" },
  "count": 1,
  "client_request_id": "opaque-frame-1-id"
}
```

```json
{
  "voice": "voice_selected",
  "input": "The approved narration (or synthesis text returned by prepare_script).",
  "language": "the admitted BCP-47 language",
  "format": "mp3",
  "subtitle_enable": true,
  "client_request_id": "opaque-narration-id"
}
```

Use `mp3` when the live speech card supports it and the live video card accepts the resulting `audio/mpeg`. If the user asked for a format the video route will not accept, explain that before synthesizing and settle on a compatible one. Do not substitute silently.

The frame calls and the narration call are independent; any order is fine.

On narration success, read the **actual** returned values: `audio.artifact_id`, `audio.duration_seconds`, `audio.mime_type`, `audio.size_bytes`. A script preview or an expected duration is not a result.

## Review point

Show the frames. Play the narration when the host can access it. Report the real duration and the actual MIME type, size, and artifact facts. When playback or viewing is unavailable, identify that review as unavailable rather than inferring quality from task metadata.

This is the point of the whole shape: the expensive video work — one call or one per unit, depending on the route — happens only after the user has seen and heard what it will be built from.

Re-admit against the current card before continuing. For a single continuous take:

1. narration duration at or above the card minimum, currently 2 seconds;
2. the smallest integer second at or above the real narration duration is within the selected live model card's supported durations;
3. audio size within the card's `max_size_bytes`;
4. audio MIME accepted by the card;
5. the `reference_to_video` card still admits the ordered `image` reference(s) plus the `audio` narration reference within `reference_limits` (including `audio_total_seconds` and any `source_plus_output_max_seconds` ceiling).

Any failure stops here, and check 2 in particular stops here rather than resolving itself later. There is no clamp: a narration that overran the ceiling is fixed by cutting the spoken fields and synthesizing again, never by sending a shorter duration and letting the clip end mid-sentence. Re-synthesizing costs the cheapest call; discovering the same problem after the video call costs the most expensive one, and truncating quietly costs the user a clip they paid for and cannot use.

Under a segmented rebuild, checks 1, 2, and 5 do not apply — no unit's call takes the narration as input, so nothing about the track's length is re-admitted against any single card. Re-admit each unit's own `duration` against the selected card's supported durations instead, using that unit's slice of table 3's timing, not the whole narration; still re-admit the narration track itself on size and MIME before delivering it.

## Approval gate 2 — the shoot

Show an admission card before any video `client_request_id` or generation call runs: the video capability this call actually uses — `reference_to_video` for `beatra.videos.generate_from_references` on a single continuous audio-led take or on a segmented rebuild's unit built from ordered references, `image_to_video` for `beatra.videos.animate`, `frames_to_video` for `beatra.videos.interpolate`, or `video_extend` for `beatra.videos.extend` when a single shot continues past the unit ceiling — the call this route makes, once for a single continuous take, or once per unit for a segmented rebuild, per [three rebuild routes](rebuild-routes.md) — the approved reference frame or frames (or that unit's ordered reference list) and the narration, motion direction, `model` (`"auto"` unless the user selected a concrete eligible model), the duration — audio-led for a single continuous take, or each unit's own table-derived duration for a segmented rebuild — resolution if set, the provisional live estimate for the whole run, that the approved frames and narration stay theirs if they stop here, and what happens if the balance is short: the call that meets it returns `insufficient_balance` with the official message and top-up link, relayed unchanged; finished units are delivered, and the unfinished ones resume under their original request IDs only after the user says they have topped up. For a segmented rebuild of more than three units, read `beatra.wallet.get` once just before the card and say how much of the run the current balance covers. Planning, comparison, or “make the clip” is not approval. Approved frames or narration do not authorize the video. Do not submit until the user approves this card. Then freeze them under a new stable `client_request_id` — one per unit when the route splits into more than one — kept in your own notes and never shown to the user.

## The shoot — one paid call per unit

A single continuous take is one unit and one `beatra.videos.generate_from_references` call (`model: "auto"`, ordered `image` reference(s) followed by `audio` narration, `generate_audio: true`, explicit `aspect_ratio`). A segmented rebuild repeats one silent call per unit in the sequence, each with its own reference frame; continuity across units inside one scene carries the previous unit's last frame into this unit as its own first frame via `beatra.videos.animate`, per [three rebuild routes](rebuild-routes.md).

For a single continuous audio-led take, call `beatra.videos.generate_from_references`:

```json
{
  "references": [
    { "kind": "image", "media": { "type": "artifact", "artifact_id": "art_reference_frame" } },
    { "kind": "audio", "media": { "type": "artifact", "artifact_id": "art_narration" } }
  ],
  "model": "auto",
  "prompt": "The subject in image 1 delivers the narration in audio 1 with natural motion direction carried from the reference's presentation layer.",
  "aspect_ratio": "9:16",
  "resolution": "720p",
  "duration": 13,
  "generate_audio": true,
  "client_request_id": "opaque-video-id"
}
```

On a segmented rebuild (no narration inside the video call), use `beatra.videos.animate` whenever the unit has only a first frame — its own opening reference frame, or the previous unit's last frame carried forward:

```json
{
  "image": { "type": "artifact", "artifact_id": "art_previous_last_frame" },
  "model": "auto",
  "prompt": "The motion direction carried from the reference's presentation layer.",
  "duration": 8,
  "client_request_id": "opaque-video-id"
}
```

On a segmented rebuild, use `beatra.videos.interpolate` only when the unit genuinely has both a first frame and a required last frame locked (`first_frame` optional, `last_frame` required — never `image`):

```json
{
  "first_frame": { "type": "artifact", "artifact_id": "art_first_frame" },
  "last_frame": { "type": "artifact", "artifact_id": "art_last_frame" },
  "model": "auto",
  "prompt": "The motion direction carried from the reference's presentation layer.",
  "duration": 8,
  "client_request_id": "opaque-video-id"
}
```

On a segmented rebuild, use `beatra.videos.generate_from_references` (with `kind: "image"` items only) for a unit that needs several ordered image references to hold a subject or product identity steady:

```json
{
  "references": [
    { "kind": "image", "media": { "type": "artifact", "artifact_id": "art_subject_reference" } },
    { "kind": "image", "media": { "type": "artifact", "artifact_id": "art_reference_frame" } }
  ],
  "model": "auto",
  "prompt": "The motion direction carried from the reference's presentation layer.",
  "aspect_ratio": "9:16",
  "duration": 8,
  "client_request_id": "opaque-video-id"
}
```

For a single continuous take on `reference_to_video`, pass `aspect_ratio` explicitly matching the approved canvas (default `"9:16"`) and keep `generate_audio: true`. Under a segmented rebuild, read each selected unit capability's live card for whether it accepts or requires `aspect_ratio` (passing `"9:16"` on `reference_to_video` and omitting it on source-derived `animate` / `interpolate` cards unless the card requires it).

For a single continuous take, set `duration` to the smallest integer second at or above the real narration length. Anything smaller truncates the last words, so never round down and never lower the value to reach the ceiling — a narration that does not fit was already caught at the review point and sent back for a re-synthesis. Anything larger leaves a silent hold at the end. The value passed must be a duration supported by the selected live model card; the run stops rather than trimming the narration to reach the card's ceiling. A fractional narration always leaves the shortest unavoidable tail — mention it and check the ending after delivery. Under a segmented rebuild, each unit's `duration` instead follows its own slice of table 3's timing, per [three rebuild routes](rebuild-routes.md); the single narration track is delivered separately, not split into the per-unit call, and the user aligns it in their own editor from the edit list's timecodes.

Submit the call for this unit exactly once — `beatra.videos.generate_from_references` (with `image` + `audio` references and `generate_audio: true`) for a single continuous take, or, under a segmented rebuild, `beatra.videos.animate`, `beatra.videos.interpolate`, `beatra.videos.generate_from_references` (image references), or `beatra.videos.extend`, each with its own stable `client_request_id`.

## Delivering and reviewing

Record the task ID immediately and poll that task with `beatra.tasks.get` until terminal. `queued` and `running` mean wait.

Deliver the teardown, the approved shot list, every frame as a delivered still, the narration, and — per the chosen route — either the one returned video artifact, or the segment sources, the single continuous narration track, captions, and the timecoded edit list. Write those captions from the spoken fields the shot list already approved, timed to the edit list's per-unit timecodes — the words and the timings are both in hand by then, so the caption track costs no further paid call. For every generation task, deliver its task ID, the returned artifact links, the resolved model, the returned dimensions and duration, and `billing.net_charged_credits`. A reference lookup is delivered differently — the returned payload, its task ID, the terminal status, and `billing.net_charged_credits`, with no resolved model, dimensions, or duration to report — per [reading the reference from a link](reference-lookup.md). Report only facts the task actually returned.

When the host can view or play the returned media, review the following and say which parts could not be inspected:

- **Beat match.** Each frame against the on-screen field it was written for.
- **Narration.** Audible presence, clarity, and completion to the last word.
- **Ending.** Any audible or visible silent hold or held frame.
- **Canvas.** The ratio the destination needs.
- **Captions.** When the route delivers them: each cue's wording against the spoken field it came from, and its timing against the edit list.
- **Structure.** Whether the finished clip, or the segmented sources taken together, still reads as the pattern the teardown named.

State visible drift honestly rather than describing an uninspected result as verified. If one focused change would help, name the smallest one and wait for a new approval — it is new paid work.

## When something is redone

Each paid artifact stands alone. Redoing one never means regenerating the others.

| What went wrong | Redo | Reuse unchanged |
| --- | --- | --- |
| One frame does not match its beat | That one `images.generate` | Every other frame and the narration |
| The narration is too long or mispronounced | Shorten that beat's spoken field, then `speech.synthesize` | The frames |
| The video is not right | That video call — `videos.animate`, `videos.interpolate`, or `videos.generate_from_references`, whichever that unit actually made; under a segmented rebuild, only the failed unit's call | The frames, the narration, and every other unit |
| The canvas ratio must change | Everything | Nothing — the ratio lives in the frames |
| The teardown read the reference wrong | The shot list, free | Nothing further, if caught before gate 1 — a lookup already run stays spent, and so does a `beatra.videos.understand` read already run |

## Recovery

Keep a private ledger per paid stage — a reference lookup included: what it was for, the complete frozen arguments, its stable `client_request_id`, the approval, the create response, the task ID, and the terminal result. For a lookup, record the `operation_key` and the time it was read alongside them, because the read time travels with every figure it produced.

If a create response is lost, resubmit only the identical frozen payload under the same ID. If a task ID is lost, list tasks for that capability, inspect plausible candidates, and match them against the ledger before considering a retry. A reference lookup has no capability to list by: match its saved `operation_key`, arguments, and `schema_hash` against the candidates instead. A slow task is not a failed task. Never replace a running task with a duplicate.

On `insufficient_balance`, relay the returned message, keep the top-up URL inside the balance error exact, and retry the same frozen `client_request_id` only after the user says they have topped up. It is not a failed generation.

Cancel only when the user asks. Call `beatra.tasks.cancel` once and confirm the terminal state with `beatra.tasks.get`. A 409 means cancellation is unconfirmed: keep polling that same task and create no replacement work.

## The ledger for a multi-unit rebuild

Recovery for a single segment is simple: at most one reference read and one lookup ahead of the gate, then one image call, one speech call, and one video call — one entry each. Once R2 splits the rebuild into several generation units, it stops being simple, and the difference is that you now have to keep a record.

Give every generation unit its own row in that ledger: which unit it is, its own stable `client_request_id`, its task ID, its current status, and the link to its delivered artifact. Keep this ledger yourself — nothing on the platform maintains it for you.

**When one unit fails, redo only the failed unit.** Every other unit's artifact is reused exactly as it already stands; none of it is generated again and none of it is paid for twice.

**Redoing a unit does not call for re-synthesizing the narration.** The narration is one continuous track for the whole clip, frozen once in the preparation stage; how the picture is split into units has nothing to do with it.

**When the balance runs out partway through — say at unit *k* of the sequence — do not scrap the batch.** Deliver the units already finished, through unit *k − 1*, and state the progress plainly: how many units are done, how many remain. Once the user says they have topped up, resume the rest of the sequence under the same frozen `client_request_id`s the ledger already holds for those units.

A variant — a different hook, a different language — is not a fresh rebuild. Record in the ledger which of the original units it reuses, so the reused units are never billed again.

## Stopping before a paid call

Stop, say what is missing, and propose the smallest fix when:

- the reference is too thin to segment even after the one hook-and-ending question, and the user does not want a link looked up;
- the user wants a transcript for a platform other than YouTube, where no link-based transcript operation exists — say so, and fall back to the remaining tiers of the five-tier dialogue ladder: a transcript the user supplies directly, optional paid `beatra.audio.transcribe` (`speech_to_text`) on a provided clip file, hard-burned subtitles read from the frames (mark them approximate), or record the line as missing — never a guess about audio from `beatra.videos.understand`;
- a claim the user wants stated about their own subject has not been supplied;
- a media fact cannot be established, or fails the live card;
- for a single continuous take, the narration came back shorter than the selected card's minimum or longer than its longest supported duration — say so, rewrite the spoken fields to the live budget, and synthesize again rather than shortening the video to the ceiling; for a segmented rebuild, a unit's own slice of table 3 runs longer than the card allows — repack the unit boundaries, or use `beatra.videos.extend` to continue within that one shot, per [three rebuild routes](rebuild-routes.md), rather than truncating it;
- for a single continuous take, no available model on `reference_to_video` (`beatra.videos.generate_from_references`) admits the ordered `image` reference(s) plus the `audio` narration reference within `reference_limits`. Never resolve it by switching to a call or setting that drops the narration.

Do not guess a value, substitute a default silently, or submit to find out.
