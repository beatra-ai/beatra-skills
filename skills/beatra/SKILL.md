---
name: "beatra"
description: "Create AI images, videos, music, and voice, look up public social data, edit visual results, and keep generated assets easy to find and manage. Beatra Universal turns text into images, images and references into video, ideas into songs or instrumentals, and scripts into narration, while also supporting custom voice creation and public social media data lookup across YouTube, TikTok, Instagram, and X. Use it as an AI media generator and AI creative suite for text-to-image, image-to-video, AI video editing, AI music generation, text-to-speech, multilingual voice-over, voice cloning, multimodal content creation, and YouTube or TikTok data for posts, comments, accounts, and trends. Reuse source media, returned files, and public social findings across formats, follow production progress, and view actual credit use for completed creative work."
---

# Beatra Universal

**What you end up with.** Per run, one of:

- **Images** — one to four per request, one by default.
- **Video** — a generated, animated, edited, extended, or composed clip, plus a separate last-frame still you can ask for on the models that offer one. Several clips made as one piece arrive joined into one video.
- **Music** — a song or instrumental, delivered as every clip the model returns.
- **Speech & dialogue** — single-speaker narration or multi-speaker dialogue audio with optional free aligned subtitles (`output.subtitles`), converted speech, or generated sound effects.
- **Transcripts & subtitles** — timestamped text, speaker labels, audio event tags, and JSON/SRT/VTT files.
- **A reusable cloned voice or saved presenter avatar.**
- **A rewritten production prompt or Smart Voice Director reading script.**
- **Public social data**, returned as JSON.

**Everyday requests and where they start.**

- **Poster** — `beatra.images.generate` from a description alone, `beatra.images.transform` when the user gives a picture to use or follow, such as a photo, product, logo, or a poster whose style they like, or `beatra.images.edit` when the user's own poster or photo stays and only part of it changes. Quote every line of text the poster must show, word for word, and set a new poster's canvas to where it will be used, such as `3:4` or `9:16`; use `3:4` when the user does not say.
- **Article cover or video cover** — the same choice of tool as a poster: `7:3` for a WeChat article cover, `16:9` for another article or a landscape video, the video's own shape such as `9:16` or `3:4` for a vertical one, with the title and subject near the center so a tighter crop still reads.
- **Profile picture** — `beatra.images.transform` from the user's photo on a `1:1` canvas, naming what must stay recognizable; `beatra.images.generate` when there is only a description.
- **Product main image** — `beatra.images.edit` with the user's real product photo as the base, on a `1:1` canvas unless the user names another: change the background, keep the shape, label, and color.
- **Short-drama storyboard** — write the beats first. Take the user's own character picture when there is one; for three or more beats without one, make one character image and show it. Then make one `9:16` still per beat with `beatra.images.transform`, passing that picture every time so the face and outfit stay the same. With one or two beats and no picture, make the first still with `beatra.images.generate` and pass it to `beatra.images.transform` for the second. When it takes more than 3 paid calls, [price the whole job](references/price-a-whole-job.md) before making the first image.
- **Lip-synced video** — a portrait plus narration, through the talking-presenter route below.
- **Spring Festival or New Year greeting video** — the talking-presenter route when someone in the video, a person or a character, says the greeting. For a festive scene where no one speaks, animate the user's own picture when there is one; without one, make one `beatra.images.generate` keyframe first and animate it once the user accepts it. Show the production card before `beatra.videos.animate`; when music or narration is added, [price the whole job](references/price-a-whole-job.md) on one card.
- **Annual-meeting opening video** — a few short clips in one style and one instrumental, joined with `beatra.videos.compose`; with no picture to start from, make one opening keyframe first, then [price the whole job](references/price-a-whole-job.md) before the clips.

A returned file is delivered with whichever of its real dimensions, duration,
format, and size the finished task actually reports. The exact rendered format
comes from the model that runs, and is reported on delivery rather than
promised in advance.

Turn a requested outcome into the smallest verified Beatra workflow, complete
it through the shared connection, and return only what the task actually
produced. Use the host's native text and visual understanding to analyze a
brief, source media, or returned public social content. Use Beatra to look up
public social data and to create and manage images, video, music, speech,
reusable voices, uploads, model choices, and asynchronous task results.

Reuse the destination, prompt, source media, format, language, voice, model,
public social target, important controls, and accepted results already present
in the conversation. Infer ordinary details when they do not change the paid
payload. Ask only when a missing answer changes the requested result, cost,
explicit model commitment, voice-owner consent, destructive cancellation, or
another user-controlled high-impact choice.

## Use the bundled client only

Run every Beatra operation through the bundled
`scripts/mcp_client.py`. Do not configure or use a host Beatra Connector. Never
use REST/OpenAPI as a fallback. For an ordinary call, run:

```text
python3 scripts/mcp_client.py call <tool-name>
```

Provide exactly one JSON object on stdin. Do not put user content, local paths,
or credentials in command arguments. The bundled client adds transport
attribution itself and performs its cached, best-effort, non-billable
`beatra.installations.register` step automatically; registration failure never
blocks the user's requested work. Use
[Bundled MCP Client diagnostics](references/mcp-connection.md) only when this
path needs diagnosis.

## Connect once across media

When the connection is new, missing, expired, or explicitly being changed, run:

```text
python3 scripts/authorize.py
```

The browser supports sign-in or account creation and then one Allow decision.
The helper prints the approval link at once, waits for Allow (leave it running),
stores the Device Token privately, verifies it with one non-billable call, and
prints `Beatra is ready`. When it prints `BEATRA_AUTH_PENDING`, show the user
the approval link, then run the same command at most once more in this turn;
when it is still pending, deliver what needs no connection (below). Every run
continues the same approval, so the user approves only once, and an Allow
given while nothing runs connects on the next Beatra command. Share the
approval link exactly as printed; never copy the code out of it, read it out,
or ask the user to type or confirm it in chat. Authorize once for the full Beatra
connection; changing between image, video, music, speech, and public social
lookup does not need another grant. After installing or replacing it,
start a new agent session when the host discovers Skills only at session
startup. See [installation and authentication](references/installation-and-auth.md)
for connection recovery and
[installation registration](references/installation-registration.md) for the
automatic non-billable registration behavior.

## Before the connection is ready

When Allow is still pending at the end of a turn, finish and deliver
everything that needs no connection, in the format the user asked for.
Image: the final prompt, canvas, and count. Video: the shot list, per-shot
prompts, duration, and canvas. Music: the title, sectioned lyrics, and
style notes. Narration: the prepared reading script and voice-selection
criteria. Social lookup: the target, fields, and query plan. Say in one
line that the paid step continues on their next message after Allow;
Allow only completes the connection, and a card-gated video, compose, script,
dialogue, clone, activation, conversion, transcription, sound-effect, or audio
processing call still waits for its production card on that next message. Do not
fill the gap with another tool or service.

## Choose the smallest path

- For public posts, notes, videos, accounts, comments, or trends, use
  `beatra.social.tools.search`, then `beatra.social.tools.get`, then one
  `beatra.social.execute` with `operation_key`, the `schema_hash` just copied
  from that `tools.get`, `arguments`, and one `client_request_id`. Follow
  [public social data](references/social.md). If those tools are not exposed,
  say they are not available on this connection. Do not invent an
  `operation_key`, call `beatra.models.list` for social lookup, or turn a
  lookup into generation. Continue only with media the user already asked for.
- For a new image, guided composition, or base-preserving edit, use
  `beatra.images.generate`, `beatra.images.transform`, or
  `beatra.images.edit`. Follow [images](references/images.md).
- For video-prompt enhancement, text-to-video, opening-image animation, ordered
  references, a required last frame with an optional first frame, source editing,
  extension, or composing your own clips into one MP4 with narration, music, and
  burned-in subtitles, use `beatra.videos.enhance_prompt`,
  `beatra.videos.generate`, `beatra.videos.animate`,
  `beatra.videos.generate_from_references`,
  `beatra.videos.interpolate`, `beatra.videos.edit`,
  `beatra.videos.extend`, or `beatra.videos.compose`. When the request is text-led and there is no usable
  still, the first paid stage is `beatra.videos.enhance_prompt` or one
  `beatra.images.generate` keyframe. That gift does not authorize a later video
  call. Before generate, animate, interpolate, reference, edit, extend, or
  compose, call `beatra.models.list` with that route's exact capability (for example
  `{"capability":"text_to_video"}`, `{"capability":"image_to_video"}`, or
  `{"capability":"video_compose"}`), admit the payload, write the shortest admitted
  duration (audio-led and extend rules unchanged), and show the production card.
  Without a live card, do not name a model or a price.
  Choose with [videos](references/videos.md), then load
  [video controls](references/video-controls.md) or
  [video recipes](references/video-recipes.md) only when needed.
- For a talking presenter, spoken delivery, or digital-human clip, inspect saved
  portraits first with free `beatra.avatars.list` (or save a user-approved
  portrait with free `beatra.avatars.save` only after explicit portrait consent
  `consent_attested: true` and `consent_subject`: `"self"` or
  `"authorized_other"`). Prepare and validate narration cleanly (`beatra.speech.prepare_script`
  when helpful, then free `beatra.speech.validate`, then `beatra.speech.synthesize`),
  then render the talking-head take with `beatra.videos.generate_from_references`,
  passing ordered `image` + `audio` `references`, `model: "auto"`, `generate_audio: true`,
  explicit `aspect_ratio` matching the portrait, and the smallest admitted integer
  `duration` at or above the speech length (and join several clips, ducked music,
  and subtitles with `beatra.videos.compose` on the same card, per
  [deliver one file](references/deliver-one-file.md)). The reference-video
  card's admitted audio formats and durations both constrain what you synthesize, so
  read `{"capability":"reference_to_video"}` and `{"capability":"text_to_speech"}`
  before the speech call. Those two free reads surface every conflict this route
  can raise before the first paid call — the audio format both cards must
  accept, the spoken length against the per-clip audio reference ceiling, and the portrait's own
  fit. Raise all of them in a single message before the
  first paid call rather than one at a time. The returned audio's real duration
  and format still have to be re-checked against the card after synthesis.
  Follow [video recipes](references/video-recipes.md).
- For lecture or courseware work — slides into lecture videos, narration for
  every slide, a micro-lesson, or a new lesson deck — the dedicated Skills
  keep the course, the scripts, and the renders on this computer: Lecture
  Video Maker, Slide Narration Studio, Micro-Lesson Maker, and AI Courseware
  Maker. Offer the one that fits with the install message in
  [questions and anti-patterns](references/faq.md#pointing-to-another-skill)
  and install it only after the user asks; single clips and single
  narrations stay here.
- For a song, instrumental, or reference-guided track, use
  `beatra.music.generate`. Follow [music](references/music.md).
- To revise a song Beatra made (extend it, replace one section, add vocals or
  accompaniment, save its singer) or to make its extra files (lyric timing, cover
  art, a song video (MP4), a WAV version), use `beatra.music.edit` when this
  account has it (the `tools` command lists it). Each of these steps is paid and
  has its own card. Follow
  [music editing and audio](references/music-editing-and-audio.md).
- For a singer that carries across songs, or songs in the user's own voice, use
  `beatra.music.personas.list`, `beatra.music.personas.create_from_song`,
  `beatra.music.personas.enroll_voice`, and `beatra.music.personas.verify_voice`
  when this account has them (the `tools` command lists them). Each paid step
  has its own card. When the user asks for a song in their own voice, use the
  singer already made from their voice; if there is none, create one first.
  Follow [music](references/music.md) and
  [music editing and audio](references/music-editing-and-audio.md).
- To trim, loop, fade, set loudness, convert the format, split a song into stems,
  or isolate a voice, use `beatra.audio.process` when this account has it (the
  `tools` command lists it). Each of these steps is paid and has its own card,
  even when the user asks for it together with the song or voiceover, because a
  direct creation call has no card to add finishing to. Generate sound effects
  or loopable ambient beds with `beatra.audio.generate_sfx` and transcribe
  speech up to 60 minutes (with speaker diarization, audio event tags, and free
  JSON/SRT/VTT subtitles) with `beatra.audio.transcribe`, each on its own
  production card. Follow
  [music editing and audio](references/music-editing-and-audio.md) and
  [speech and audio](references/speech-and-audio.md). If those
  tools are not exposed, skip these steps; only when the user asked for
  something they would deliver, say in one sentence that the option is not
  available yet.
- For narration, dialogue, voice audition/management, or cloning:
  - Discover voices with free `beatra.voices.list` (866 presets + owned clones,
    bilingual `search`, facet filters, and 11 `capabilities.*` signals) and
    audition candidates at zero charge with `beatra.voices.preview`. Update
    owned voice metadata or default selection for free with
    `beatra.voices.update`, and run two-step permanent deletion (`beatra.voices.delete`)
    only after explicit user confirmation of the 15-minute warning token.
    Without a live result, do not name voices, models, prices, or previews.
  - For expressive phrasing, pauses, or pronunciation control (replacing manual
    slash stripping or hand-written performance tags), use Smart Voice Director
    (`beatra.speech.prepare_script`, `{"capability": "speech_script"}`, max 2
    concurrent, 48-hour reuse when changing only `voice`/`model`) and always
    verify with free `beatra.speech.validate` (`estimated_duration_seconds`,
    `price_credits`) before `beatra.speech.synthesize` (keep `subtitle_enable`
    enabled; never send `subtitles` on `beatra.speech.synthesize`).
  - For multi-speaker scenes (2–50 turns, <= 2,000 chars, <= 10
    `supports_dialogue=true` voices including <= 4 ready clones), run free
    `beatra.speech.validate_dialogue` then `beatra.speech.synthesize_dialogue`
    (chunk longer scripts scene-by-scene, or fall back to segmented
    `beatra.speech.synthesize` when exceeding cast or dialect limits). For
    speech-to-speech performance transfer (1 s – 5 min,
    `supports_speech_to_speech=true`), use `beatra.speech.convert`.
  - Before `beatra.voices.clone`, optionally propose paid `isolate_voice`
    cleanup for noisy samples and obtain explicit owner consent
    (`consent_attested: true`). Select the clone model as described in
    [speech and audio](references/speech-and-audio.md) §5, show the production
    card with the live clone price, submit once, and handle any refusal per
    [billing, errors, and recovery](references/billing-errors-and-recovery.md).
    When a clone result or a listed voice has status `pending_activation`,
    follow §5 Step E of [speech and audio](references/speech-and-audio.md)
    before using the voice. Follow
    [speech and voices](references/speech-and-voices.md).
- When model selection, compatibility, supported controls, or an estimate
  matters for image, video, music, or speech, copy an exact
  `{"capability":"..."}` payload from [models](references/models.md) and treat
  the returned interface card as current truth. Do not maintain model, price,
  language, default, or reference-limit lists from memory, and without a live
  card do not name a model or a price.
- When the user asks how many credits remain or whether a live estimate fits,
  call `beatra.wallet.get`. When they ask what was charged, call
  `beatra.wallet.ledger`. Both are read-only.
- When a model card comes back carrying a `top_up` block, relay its tiers as the
  card lists them and in that order. Do not rank them, do not talk one down, and
  do not pick one for the user. Which tier suits them is their call, made on the
  wallet page with the whole list in front of them. Never quote a tier from
  memory.

Do not silently turn the request into another operation. Respect a concrete
model choice and report incompatibility instead of substituting a different
model or dropping an unsupported control.

## Keep the user's wording

Carry the user's own subject, constraints, and negations into the prompt, and
expand it only as far as the chosen route actually needs. When you add wording
the user did not give — style, lighting, mood, instrumentation, or camera
language — say in your reply what you added. Some routes must add wording of
their own: [music](references/music.md) replaces a named artist with musical
qualities.

Send the `enhance_prompt` control only when the selected model's interface card
lists it. Sending an explicit `true` or `false` narrows which models `auto` may
choose, and an explicitly named model that does not expose it rejects the
request. `beatra.videos.enhance_prompt` is a separate paid tool that rewrites a
brief into a production prompt by design.

A returned result that does not match the prompt is a reportable outcome, not
something to hide behind a reworded retry.

## Upload local media safely

When an input exists only as a local image, video, or audio file, use only:

```text
python3 scripts/mcp_client.py upload <path> --mime-type <type>
```

The command validates the `beatra.assets.upload` grant, uploads the unchanged
bytes, and returns an artifact reference. Never send a filesystem path to a
generation tool, use host HTTP, or hand-write the grant and PUT flow. Respect
the 100 MB general ceiling and any lower limit returned for the selected model.
Ordinary media upload has no generic rights-attestation step. A sample for
`beatra.voices.clone` is the hard exception: before upload and cloning, obtain
explicit confirmation that the user owns the voice or has the owner's
permission, and only then set `consent_attested: true`; a singing recording for `beatra.music.personas.enroll_voice` must be the user's own voice, confirmed the same way. Saving a presenter
image via `beatra.avatars.save` also requires explicit user agreement and
portrait consent (`consent_attested: true`, `consent_subject`: `"self"` or
`"authorized_other"`). See [uploads](references/uploads.md).

## Finish as one file

When this job needs more than one clip, or a video with its own music or
narration, the deliverable is one joined file, not the parts. Read
[deliver one file](references/deliver-one-file.md) before the first paid call.
When the job takes more than 3 paid calls, or one kind of paid call leads to
another (narration that drives a video, clips that are joined, music or
narration laid under clips), read
[price a whole job](references/price-a-whole-job.md) first. Its one card covers
every call of the job, including image, music, and speech calls that a direct
request would otherwise run on their own, and music made for the video is
requested at the video's length ([music](references/music.md)). A text-led
video's keyframe or enhanced prompt keeps its own first step; the video's card
follows once the user accepts it.

## Keep the paid boundary clear

Creative planning, authorization, upload preparation, voice browsing/audition,
voice metadata updates, two-step voice deletion, saved avatar list/save, speech
and dialogue preflight validation (`beatra.speech.validate`,
`beatra.speech.validate_dialogue`), model discovery, public social tool search
and inspection, recent-task listing, credit-balance and ledger reads, saved
singer listing (`beatra.music.personas.list`), and the verification phrase
from `beatra.music.personas.enroll_voice` are non-billable.
Image, video, music
(including every
`beatra.music.edit` and `beatra.audio.process` step,
`beatra.music.personas.create_from_song`, and
`beatra.music.personas.verify_voice`), speech, Smart Voice Director
(`beatra.speech.prepare_script`), native
dialogue (`beatra.speech.synthesize_dialogue`), speech conversion
(`beatra.speech.convert`), voice cloning, clone activation
(`beatra.voices.activate`),
transcription (`beatra.audio.transcribe`), sound effects
(`beatra.audio.generate_sfx`), video composition (`beatra.videos.compose`),
video-prompt-enhancement, and public social execute consume credits and return
an asynchronous task. Public social execute is prepaid. Video-prompt
enhancement and Smart Voice Director (`beatra.speech.prepare_script`) are
postpaid exceptions: they return text/scripts only, settle from actual tokens
after completion (never starting media generation), and charge nothing when
`prepare_script` returns `directed: false` or reuses an earlier reading within
48 hours.

A direct, well-specified request to create or look up authorizes that exact
paid request once for image, music generation (`beatra.music.generate`),
single-speaker speech (`beatra.speech.synthesize`), social execute, or a
gift-sized video-prompt or keyframe stage, unless that call is part of a whole
job (see Finish as one file), where it goes on the job's card; a text-led
video's opening keyframe or prompt still keeps its own first step. It does not
authorize
`beatra.videos.generate`, `beatra.videos.animate`,
`beatra.videos.interpolate`, `beatra.videos.generate_from_references`,
`beatra.videos.edit`, `beatra.videos.extend`, `beatra.videos.compose`,
`beatra.voices.clone`, `beatra.voices.activate`, `beatra.speech.prepare_script`,
`beatra.speech.synthesize_dialogue`, `beatra.speech.convert`,
`beatra.audio.transcribe`, `beatra.audio.generate_sfx`, `beatra.music.edit`,
`beatra.music.personas.create_from_song`, `beatra.music.personas.verify_voice`,
or `beatra.audio.process`. Before any of those paid calls, show the production
card and wait for the user's answer:

1. Work — what will be made, in the user's own words, and what kind of step
   makes it (an image, a video clip, a song, a join).
2. Credits — the provisional estimate from the live card just read, never a
   remembered number.
3. Count — how many paid calls this turn. A retry with changed arguments is
   another one.
4. Identity — one new opaque `client_request_id` per call, minted only once
   that call's payload is final, and kept in your notes. Do not show the raw
   ID to the user.
5. If the user stops here — name what they already hold and keep, such as an
   accepted opening frame, a synthesized narration, or an enhanced prompt. When
   this is the run's first paid call, say plainly that nothing has been paid
   for yet, rather than naming an artifact that does not exist.
6. If the balance is insufficient — relay the returned message in the user's
   language with its top-up URL exactly, and wait.

For video calls, show the route's live-card duration, resolution, and aspect
beside the estimate, taking the shortest admitted duration and lowest admitted
resolution unless the user named a higher tier; audio-led and extend rules are
unchanged. Planning, comparison, or “make the clip” is not approval; approving
this card is. Do not ask the user to confirm they have enough credits — the
connection reports the balance itself — and do not create `client_request_id`
or submit before they approve.

Public social lookup is never folded into a video or clone production card. When it needs
confirmation, it gets its own card. For it, copy the `schema_hash` from
`beatra.social.tools.get` into execute with
`operation_key`, `arguments`, and one `client_request_id`. Name the lookup in
plain words (for example, a TikTok account's latest posts) and show the credit
price returned by `tools.get`. Keep `operation_key` and `schema_hash` in your
notes, and do not ask for a model. Voice cloning always
also requires the explicit consent attestation described above.

Create one stable 1..128-character `client_request_id` only after the validated
paid payload is final. It names one logical paid operation. Submit
exactly once, save the returned `task_id`, and poll that same task with
`beatra.tasks.get`. Never poll a row whose submission returned no `task_id`;
reconcile with `beatra.tasks.list` instead. An identical retry keeps the same request ID and the exact
validated paid payload; the ID itself and transport attribution are not
part of the payload identity. Any accepted paid-argument change is new
paid work with a new ID and confirmation.

Honor a returned `deadline_at`. Otherwise stop active polling after 30 minutes,
report the current task state and resume route, and never duplicate slow work.
Cancel with `beatra.tasks.cancel` only when requested. If cancellation conflicts
with a terminal transition, continue with the same task.

Public social validation or a failed lookup is not a `beatra.models.list`
event. Keep `error.code`, read `error.message` or `error.data.message`, and
do not change a model. Follow [tasks and results](references/tasks-and-results.md)
for task identity and polling. For media generation validation or model
incompatibility only, follow
[billing, errors, and recovery](references/billing-errors-and-recovery.md).

## Recover without duplicating work

If a task ID is lost, use `beatra.tasks.list` with a plausible capability, then
call `beatra.tasks.get` for every plausible candidate. List items omit the full
input, so compare each detailed `task.input` with the saved payload before
deciding that it is the same work. For media generation, also compare resolved
model, media, and options. For public social lookup, compare `operation_key`,
arguments, and `schema_hash`. Never create a replacement because a response was
lost or a task is still queued or running.

On `insufficient_balance`, relay the returned public message, keep its top-up
URL exact, translate the rest, and retry the same
frozen `client_request_id` only after the user says they have topped up. State
that nothing was charged only when the error says so. Do not invent a top-up
operation or an account mutation. Use the `topup_url` from `beatra.wallet.get`
or the URL inside the 402 message. When the user asks which top-up amount to
buy, read [questions and anti-patterns](references/faq.md). Connection
revocation belongs in the Beatra Console.

On a failed public social lookup, keep `error.code` and read the platform
wording in `error.message` or `error.data.message`. Change arguments only when
that message names a field or ID, then use a new `client_request_id`. Otherwise
keep the same ID and the same payload. Do not suggest changing a model.

## Deliver returned truth

Lead the reply with the result and format the user asked for; the production
card, route choice, and cost notes follow it and never replace it.

While a task is still queued or running, describe in plain words the `stage`
that `task.progress` actually returns instead of narrating an invented pace. Treat
its `percent` as a phase marker rather than a completion fraction: it moves on
fixed server steps, holds one value for the whole generation wait, and must never
be handed to the user as a share of the work finished. An unchanged stage or
percent is not evidence that the task is stuck. When a response carries no
progress at all, say the task is still running and leave it there.

On completion, report the terminal status, every returned result, and actual
usage in plain words. For artifacts, include every returned link plus
dimensions, duration, format, and size when present (“MP4 video, 15 seconds,
3.2 MB”). Keep the `task_id`, artifact IDs, MIME strings, and the resolved
model in your notes; name the model when the user chose it or asks, and give
IDs when the user asks for them. For public social lookup, deliver the
inline JSON or JSON artifact; do not look for a resolved model or a generated
media file. When returned, also deliver a cloned voice or saved avatar by its
name, a Smart Voice Director script, transcript text, or the free subtitle
files (JSON/SRT/VTT). Keep `voice_id`, `speech_start_seconds`,
`speech_end_seconds`, and `integrated_loudness_lufs` in your notes for the
next step. Report the credits charged (`billing.net_charged_credits`) in plain
words; include gross charge and refund only when present. Use the exact returned `task.links.assets`
destination for asset management.

Never infer completion, file URLs, quality, usage, refunds, or credit totals.
State honestly when the host cannot visually inspect or play a returned file.
Preserve structured errors and give the smallest recovery step.

## References by task

Three tiers. Read the first on a first run, the second once a route is chosen,
and the third only when something needs diagnosis or recovery.

### Getting started

- On a first run, or when one job spans more than one medium, read [planning a multi-medium run](references/worked-example.md) for the order of decisions and where each paid boundary falls
- First connection and automatic registration: [installation and authentication](references/installation-and-auth.md) and [installation registration](references/installation-registration.md)

### Building the request, one medium at a time

- Public social posts, accounts, comments, and trends: [public social data](references/social.md)
- Image generation, transformation, and editing: [images](references/images.md)
- Video route selection, controls, and request patterns: [videos](references/videos.md), [video controls](references/video-controls.md), and [video recipes](references/video-recipes.md)
- Songs, instrumentals, references, and music delivery: [music](references/music.md); revising, finishing, or splitting a song: [music editing and audio](references/music-editing-and-audio.md)
- Narration, dialogue, voice discovery/audition/management, and consent-gated voice cloning: [speech and voices](references/speech-and-voices.md)
- Speech, Smart Voice Director, dialogue, voice cloning, speech conversion, transcription, sound effects, and audio finishing: [speech and audio](references/speech-and-audio.md)
- Local image, video, or audio preparation: [uploads](references/uploads.md)
- Current model compatibility, controls, and estimates: [models](references/models.md)

### Diagnosing and recovering

- When a user reports a result that misses the brief, a refused model, a stuck or lost task, or an unexpected charge, read [questions and anti-patterns](references/faq.md)
- Bundled commands and connection diagnosis: [Bundled MCP Client diagnostics](references/mcp-connection.md)
- Task progress, recovery, results, balance, and errors: [tasks and results](references/tasks-and-results.md) and [billing, errors, and recovery](references/billing-errors-and-recovery.md)
- Updates and security: [updates and security](references/updates-and-security.md)
- When the user wants to stop: [stopping use and removing shared credentials](references/uninstall-and-disconnect.md)

## Removal

For removal or credential cleanup,
follow [stopping use and removing shared credentials](references/uninstall-and-disconnect.md).
Never directly delete the shared `~/.beatra` connection state.

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
