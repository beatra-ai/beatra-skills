# Sound effects workflow

Payloads, pricing a pack, submission waves, delivery, redo, and recovery for the
three ways to run this route (single effect, pack, bed). The root has the golden
path and the production card; this file has the details behind each step.

When the user asks how many credits remain or whether a live estimate fits the
current balance, call `beatra.wallet.get`. When they ask what was charged, call
`beatra.wallet.ledger`. Do not invent an account-balance tool, a top-up tool, or
an account mutation. Use the `topup_url` returned by `beatra.wallet.get` or the
URL inside an `insufficient_balance` error. Live prices still come from
`beatra.models.list`, never from ledger rows.

## Request fields: `beatra.audio.generate_sfx`

| Field | Use |
|---|---|
| `prompt` | Required, 1 to 450 characters: the sound source, the action, the surface or space, and how it should feel. |
| `duration_seconds` | 0.5 to 30. Always send it, so the length and the price are known before the call. |
| `loop` | `true` for a bed or a sound an engine repeats; default `false`. |
| `prompt_influence` | 0.0 to 1.0, default 0.3. Higher follows the wording more literally, lower gives the model more room. Send it only on a redo. |
| `format` | `mp3` (44.1 kHz, default), `wav` (24 kHz, 16-bit, mono PCM), `opus` (48 kHz, Ogg container), or `pcm` (raw 24 kHz, headerless; only when the user names it). |
| `model` | Omit it. Keep the automatic choice unless the user names a model the live card lists. |
| `client_request_id` | Required: one fresh opaque string per paid line, for example a UUID. |

Do not send callback, metadata, or model-option fields: this route does not use
them. There is no input for a reference sound; describe it in the prompt.

When a user needs studio sample rates or game-engine formats, say what each
format actually is before the card: `mp3` is 44.1 kHz (imports directly into
Premiere, CapCut, Final Cut, Unity, and Godot), `wav` is a 24 kHz mono file, and
`opus` is 48 kHz Opus inside an Ogg container (great for web and chat playback,
not Ogg Vorbis, so Unity and Godot will not import it as `.ogg`). Converting to
Ogg Vorbis (`convert_format` with `format: "ogg"`) or resampling WAV to 48 kHz is
a separate paid `beatra.audio.process` call on a file at least 1 second long (one
job at a time, 50 calls a day; see the beds reference), and resampling changes
the sample rate, not what the model made.

## Price a pack from the live card

Read the card once per pack with `{"capability": "sound_effects"}` (and
`{"capability": "audio_process"}` when an extension or finishing line is on the
card). On the card's pricing option:

- one line costs the option's rate over the whole seconds of `duration_seconds`,
  rounded up, divided by its `scale` (the option's `estimate_formula`), and never
  less than `minimum_request_credits` when the option lists one;
- the basis names requested seconds when you send `duration_seconds`; leaving it
  out prices a default length instead, which is why the root always sends it;
- a bed extension or finishing call is one more line, priced from the
  `audio_process` card: a flat price per call (meter `task`), with no seconds and
  no minimum, whatever length it makes.

Show each line and the total on the card. Do not paste remembered numbers into
the card. After delivery, report `billing.net_charged_credits` per file and in
total, because the settled charge is what counts.

## Submit in waves

1. Submit at most two unfinished generation calls at a time. Poll each task with
   `beatra.tasks.get` (first poll after 2 seconds, then 5, 10, and at most 15
   seconds apart) and start the next cue as one finishes.
2. A refusal with `details.reason` `concurrency_limited` created nothing. It
   carries `limit` and `retry_after_seconds`. Wait that long and send the same
   payload with the same `client_request_id`, and use `limit` as the wave size
   from then on. Do not poll anything for it.
3. The first `insufficient_balance` stops the whole pack. Report which cues
   finished and which did not, relay the official message, and resume only the
   unfinished cues after the user says they have topped up. A refused cue keeps
   its ID and arguments. Never put `--recheck-balance` in a loop.
4. Bed extensions and finishing calls run one at a time (the service allows one
   running `audio_process` job per account). Start each only after the file it
   works on is delivered.

## Keep a slot ledger

One row per paid line: file name, cue, `client_request_id`, `task_id`, status,
real seconds, and net credits. Keep it in a working file beside the cue sheet
when the host can write files, otherwise in your working notes. The IDs are
bookkeeping and are never shown to the user: the cue sheet you hand to the user
shows file, cue, real seconds, format, loop, and use only.

## Read a finished task

On `succeeded`, `output.audio` carries `url`, `artifact_id`, `duration_seconds`,
`mime_type`, and `size_bytes`, and `output.loop` echoes the loop flag. Prefer the
direct `usage` and `billing` objects when the host exposes them. Map the MIME
type to the file extension: `audio/mpeg` is `.mp3`, `audio/wav` is `.wav`,
`audio/ogg` is `.ogg`, `audio/pcm` is `.pcm`. Name the saved file from the cue
sheet and use the real extension.

The real length can differ from the request by a little. Write the real number in
the cue sheet and say so when it differs by more than about a second. Never infer
a URL, a length, or a charge from elapsed time.

## Redo and variations

- Another take of the same cue is a new slot: same prompt, new
  `client_request_id`, its own line and price. Name it `03_footsteps_gravel_b.mp3`
  and keep the first take. When a game developer asks for Round-Robin variations
  on repeated actions (footsteps, swings, hits, UI clicks), list `_a`, `_b`, `_c`
  rows on the free cue sheet up front so each take is priced and approved on the
  card.
- Change one thing per redo, in this order: the wording of the prompt, then
  `prompt_influence` (up for a more literal take), then the length. A changed
  prompt, length, loop flag, format, or control is new paid work with a new ID and
  its own card line.
- A failed task is terminal: running the cue again needs a new ID and a short
  card, even with the same prompt.

## Errors

Explain every failure in plain words in the user's language, without field names.

| What arrives | What to do |
|---|---|
| Validation error before billing (blank prompt, more than 450 characters, `duration_seconds` outside 0.5 to 30) | Fix the argument and submit with a new ID. Nothing was charged. |
| `insufficient_balance` | Stop the pack and relay the message and URL as the root says. |
| `rate_limited` with `concurrency_limited` | Wait and resend the identical payload with the same ID (above). |
| `daily_limit`, `one_at_a_time`, `admission_busy` on `audio_process` | Nothing was created. Wait (for 00:00 UTC, for the running job, or a few seconds) and resend the identical payload with the same ID; see the beds reference. |
| Task `failed` (including `safety_rejected`) | Report the structured error and the refund the task shows. If `safety_rejected` hit a horror or combat cue, rewrite the prompt into pure physical acoustic mechanics (materials, friction, air, resonance; no gore, injury, or screams) and offer the rerun as a new line with a new ID on a short card. |
| Timeout or lost response | Resend the identical payload with the same ID once connectivity returns. |

Authentication failures, transport errors, and idempotency conflicts follow
[billing, errors, and recovery](billing-errors-and-recovery.md).
