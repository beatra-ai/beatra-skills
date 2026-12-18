---
name: "ai-sound-effects-generator"
description: "Generate a named set of sound effects from a plain-language cue list. This AI sound effects generator makes UI clicks, whooshes and transitions, impacts, footsteps, doors, cloth and other foley, game sound effects, and loopable ambience beds such as rain, cafe, forest, and city. Use it for short-video SFX, game audio and UI sounds, film and animation foley, podcast and audio-drama spot effects, and white, pink, or brown noise for sleep and focus. Give a shot list or a list of game events and every line becomes its own named file, with a cue sheet of file, cue, length, and use. Each effect runs 0.5 to 30 seconds in MP3, WAV, or Opus, and ambience or white-noise beds extend to 10 minutes, 1 hour, or any length up to 60 minutes."
---

# AI Sound Effects Generator

Turn a sound description, a shot list, or a list of game events into finished
sound effects: one effect, a named pack with a cue sheet, or a loopable ambience
or white-noise bed that runs up to an hour. The sound files are the
deliverable, so every one is named, timed, and listed.

## What you get

- **One effect**: a single audio file of 0.5 to 30 seconds. Extra takes (such as
  `_a`, `_b`, `_c` for repeated game actions) only when the user asks for
  variations.
- **A sound effects pack**: one named file per cue (`01_door_open.mp3`,
  `02_ui_click.mp3`, and so on), 10 cues when the user gives only a theme, plus a
  cue sheet that lists file, cue, length, and use.
- **An ambience or noise bed**: a 20 to 30 second loopable base, plus a longer
  file at the length the user picks, up to 60 minutes: one continuous file, or a
  repeat-ready file (about 49 minutes at most) for a player or engine that
  repeats it.
- For every file: its real length, format, size, and net charge.

MP3 (44.1 kHz) is the default and imports directly into video editors, Unity,
and Godot; WAV (24 kHz mono) or Opus (48 kHz in an Ogg container, not Ogg
Vorbis) on request. When an engine needs Ogg Vorbis (`.ogg`), a studio sample
rate, or loudness leveling, add a `beatra.audio.process` finishing line per file
of 1 second or longer. Report the format from the returned MIME type, not from
the request.

## Ways to run it

- **Single effect**: one description, one generation. The cue sheet is one row.
- **Sound effects pack**: a cue list the user gives, or one you draft from a
  shot list, a game event list, or a theme. One generation per cue, all on one
  production card, saved under the cue sheet's file names.
- **Ambience or white-noise bed**: a loopable base, optionally extended to a
  requested length (10 minutes, 1 hour) as a second paid line on the same card,
  built as a continuous file or, when something will repeat it, a repeat-ready one.

The cue sheet comes first in every mode and is free. Each generation, bed
extension, and finishing call is paid. A request can mix modes (a game pack plus
two ambience beds): keep one cue sheet and one production card.

## Scope and adjacent routes

Use this route when sounds are the product: short-video SFX, game and UI
sounds, film and animation foley, podcast and audio-drama spot effects, ambience
beds, and white, pink, or brown noise for sleep and focus.

Send songs, BGM, soundtracks, and tonal musical soundscapes or stingers to
`music-generation-studio`, `short-video-bgm-studio`, or `indie-game-ost-pack`,
and narration to `short-form-voiceover-audio`, `ai-podcast-voiceover`, or
`beatra-ai-voice-studio`. A production where effects are one step among many (a
short drama, an audiobook, a podcast episode) stays in its own route; this one
makes the sound library itself.

## Inputs and defaults

The model takes text only. When the user has a reference sound, turn what it
sounds like into the prompt. Reuse the scene, genre, platform, and style already
in the conversation.

Ask only for what changes the paid slots:

- single effect: what makes the sound, what it does, and where it happens;
- pack: the cue list, or a theme and a count to draft one from;
- bed: the sound, the final length when it is longer than 30 seconds, and
  whether a player or engine will repeat the file (assume it plays once and offer
  the repeat-ready build on the card).

Defaults that avoid questions:

- `model` omitted (auto). Leave `prompt_influence` out (0.3) unless a redo needs
  a more literal take.
- Always send `duration_seconds`: UI sounds 0.5 to 2, hits, whooshes, and
  stingers 1 to 3, foley actions 1 to 4, beds 20 to 30 (30 when the bed will be
  extended). Without it the model picks the length and the price follows a
  default, so neither is predictable.
- `format` mp3. `loop: true` only for beds and for sounds an engine will repeat.
- Prompts in English unless the user wants theirs used as written; the cue sheet
  and your replies follow the user's language. File names stay ASCII:
  `NN_snake_case.ext`, with the extension from the real MIME type.

## Golden path

1. **Draft the cue sheet** (free): file name, cue, prompt, seconds, loop, and
   use for each sound. Show it and let the user add, cut, or reword cues. Details
   and starter lists: [cue sheets and prompts](references/cue-sheets-and-prompts.md).
2. **Read the live price** with the bundled client. Prices come from the model
   card, never from memory or from ledger rows:

   ```bash
   python3 scripts/mcp_client.py call beatra.models.list
   ```

   ```json
   {"capability": "sound_effects"}
   ```

   When a bed will be extended or a finishing step is asked for, read that price
   the same way, with the same command and this payload:

   ```json
   {"capability": "audio_process"}
   ```
3. **Show the production card** below and wait for the user's reply. Planning is
   not approval. A list longer than about 30 cues is shown with its total first
   so the user can trim it or run it in batches.
4. **Submit each cue once** through the bundled client, with its own
   `client_request_id`, at most two unfinished calls at a time (start at two; a
   `concurrency_limited` refusal states the real number and a wait):

   ```bash
   python3 scripts/mcp_client.py call beatra.audio.generate_sfx
   ```

   ```json
   {
     "prompt": "Heavy wooden door creaks open slowly, then thuds against a stone wall, indoor hallway, no music",
     "duration_seconds": 3,
     "format": "mp3",
     "client_request_id": "<fresh opaque id>"
   }
   ```

   Keep a slot ledger of file, `client_request_id`, `task_id`, and status. Payload
   details, waves, and delivery: [sound effects workflow](references/workflow.md).
5. **Poll** each task with `beatra.tasks.get` until it is terminal, then deliver.
6. **Extend a bed** only after its base is delivered: `beatra.audio.process`
   with `operation: "loop"`, its own ID, and its own line on the card. A file that
   plays once gets `target_duration_ms` (the exact length, with optional fades). A
   file that a player or engine will repeat gets `loop_count` (the whole number of
   repeats nearest the length) with `end_with_fade: false` and no fades, so the
   restart joins the same points as the repeats inside it; `loop_count` tops out
   near 49 minutes from a 30 second base. Loudness and format changes ride in the
   same call. Report the real length. Everything about beds: [ambience and white-noise beds](references/ambience-and-white-noise-beds.md).
7. **Deliver**: save each file under its cue-sheet name when the host can write
   files, and write the cue sheet beside them; otherwise list the names with
   their URLs. Result URLs are CDN addresses, so tell the user to keep their
   copies. Update the cue sheet with real seconds and format, and give the total
   `billing.net_charged_credits`. You cannot hear the files: say what you checked
   (length, format, loop flag, seam score) and ask the user to listen. Offer a
   redo for any cue; a redo is a new slot with a new ID.

## Decisions that require confirmation

Planning, the cue sheet, and live price quotes are free. Before the first paid
call, show one current production card and wait:

1. **Work**: each cue as a sound effect generation (`beatra.audio.generate_sfx`),
   plus any bed extension or finishing call (`beatra.audio.process`), one line
   each, in the user's words.
2. **Credits**: the live price for every line from the card just read: the
   card's rate over the whole seconds of `duration_seconds` (rounded up), never
   below its per-request minimum when it lists one. When a minimum applies, short
   cues cost the same, so give each cue the length it needs. A bed extension or
   finishing line is a flat price per call (meter `task`), with no seconds and no
   minimum. Then the total.
3. **Count**: one charge per line. An extra take or a redo is another line.
4. **Identity**: one new opaque `client_request_id` per line. A changed prompt,
   length, loop flag, format, source, or control mints a new ID.
5. **If we stop here**: the cue sheet and every file already delivered stay
   usable.
6. **If the balance is insufficient**: relay the official message and its
   top-up URL exactly (translate the words around it). Stop the whole pack at
   the first refusal, report what finished, and resume only the unfinished lines,
   with their original IDs and arguments, after the user says they have topped
   up.

One approval covers exactly the lines on the card, never retries or later redos.

## Account balance

When the user asks how many credits remain, call `beatra.wallet.get`; when they
ask what was charged, call `beatra.wallet.ledger`. Both are read-only. Do not
invent another account tool, and do not make `beatra.wallet.get` a step before
submitting.

## Run every call through the bundled client

Use the bundled `scripts/mcp_client.py` for every Beatra operation: the tool name
follows `call`, and one JSON object goes on standard input. Never configure,
call, or use a host Beatra Connector, and do not use REST/OpenAPI as a fallback.
First-use registration is handled by the client.

## Recovery

If a create response is lost, resend only the identical payload with the same
`client_request_id`; it returns the first task and charges nothing more. If a
`task_id` is lost, call `beatra.tasks.list` with `{"capability": "sound_effects"}`
(or `{"capability": "audio_process"}`) and follow every `next_cursor`, check
candidates with `beatra.tasks.get` against the slot ledger, and reconcile before
any replay; stop and ask when the match is ambiguous. `queued` and `running` mean
wait. Call `beatra.tasks.cancel` only when the user asks, and on a `409` keep
polling the same task. A failed cue is refunded as the task shows; offer to run it
again as a new line on a short card.

## References by task

- Payload fields, pricing a pack, waves, delivery, redo, and recovery details:
  [sound effects workflow](references/workflow.md).
- Writing prompts, naming files, default lengths, and starter cue lists:
  [cue sheets and prompts](references/cue-sheets-and-prompts.md).
- Ambience, white noise, long loops, fades, and loudness:
  [ambience and white-noise beds](references/ambience-and-white-noise-beds.md).
- First use or expired authorization: [installation and authentication](references/installation-and-auth.md)
  and [installation registration](references/installation-registration.md).
- Task states and result fields: [tasks and results](references/tasks-and-results.md).
  Balance refusals, retries, and errors: [billing, errors, and recovery](references/billing-errors-and-recovery.md).
- The bundled client cannot connect: [Bundled MCP Client diagnostics](references/mcp-connection.md).
- Stopping use and removing shared credentials: [uninstall and disconnect](references/uninstall-and-disconnect.md).

## Updates and security

This Skill runs only the files installed with it and leaves them unchanged while
it runs; it never downloads or executes other code. It talks to Beatra's official
services over HTTPS, and a file you choose to upload goes only to the one-time
upload address Beatra issues for it.

Once a day at most, the bundled client reads Beatra's public version list. When
the store or tool you installed from has a newer version, it prints one line with
the command that updates it there. Updating stays your choice, through that store
or tool. See [updates and security](references/updates-and-security.md).
