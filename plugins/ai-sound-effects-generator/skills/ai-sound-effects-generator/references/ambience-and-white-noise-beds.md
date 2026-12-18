# Ambience and white-noise beds

Everything for a bed: generating a loopable base, building a longer file from it
(one continuous file, or a repeat-ready one), finishing it, and what to report. A
bed is one generation of 20 to 30 seconds and an optional longer file of up to 60
minutes.

## 1. Generate the loopable base

Call `beatra.audio.generate_sfx` with `loop: true`, `duration_seconds` 20 to 30 (use
30 when the bed will be made longer, so it repeats less often), `format` `mp3`
unless the user needs `wav`, and a prompt that says the sound is steady.

Prompt patterns (adapt the scene; keep "no music" and "no voices" unless wanted):

- Ambience: "Steady rain on a window pane with a faint distant rumble, continuous,
  no sudden sounds, no music."
- Cafe or city: "Quiet cafe murmur with soft cup clinks and a distant espresso
  machine, continuous room tone, no voices that stand out, no music."
- White noise: "Continuous steady white noise, even hiss, constant level, no tones,
  no music, no voices, no sudden changes."
- Pink noise: "Continuous steady pink noise, softer hiss with more low frequencies,
  constant level, no tones, no music, no sudden changes."
- Brown noise: "Continuous deep brown noise, low steady rumble, constant level, no
  tones, no music, no sudden changes."

A generated noise bed is a close description of the colour, not a measured
spectrum: say so when the user asks for a technical colour, and ask them to
listen. When you write copy for the user, describe the sound and leave out health
or sleep-outcome claims.

The base itself is the loop. When the bed is 30 seconds or shorter and a player or
engine repeats the file, deliver the base and stop: no longer file is needed.

Make the base `mp3` or `wav` (an `opus` base also works; see the format note in
section 2). A raw `pcm` base has no container to read, so do not make one for a
bed.

## 2. Build the longer file: `beatra.audio.process` `operation: "loop"`

Run it after the base is delivered, as its own paid line on the card with its own
`client_request_id`. Read its price with `{"capability": "audio_process"}`:

```bash
python3 scripts/mcp_client.py call beatra.audio.process
```

Choose the build from how the file will be played, and name it on the card. When
the user has not said, build the continuous file and offer the repeat-ready one in
the same sentence.

| Played | Build | Length field | Ending |
|---|---|---|---|
| Once through (a video, a sleep session, a track) | One continuous file of the exact length | `target_duration_ms`, up to 3600000 | Short end fade by default; `fade_in_ms` and `fade_out_ms` for a gentle start and finish |
| Repeated by a player or engine (a sleep app on repeat, a game level) | A repeat-ready file of whole repeats | `loop_count`, 2 to 100 | `end_with_fade: false`, no fades |

Why they differ: `target_duration_ms` cuts the file at the target, in the middle of
a repeat, and the end fade and any fades leave a dip at the point where a player
starts over. With `loop_count` the file ends where the loop window ends, so the
restart joins the same two points as the repeats inside it, only without the
crossfade.

Continuous file (1 hour, with a gentle sleep fade):

```json
{
  "operation": "loop",
  "source": {"type": "artifact", "artifact_id": "<base artifact_id>"},
  "target_duration_ms": 3600000,
  "fade_in_ms": 5000,
  "fade_out_ms": 15000,
  "format": "mp3",
  "client_request_id": "<fresh opaque id>"
}
```

Repeat-ready file (about 10 minutes from a 30 second base):

```json
{
  "operation": "loop",
  "source": {"type": "artifact", "artifact_id": "<base artifact_id>"},
  "loop_count": 20,
  "end_with_fade": false,
  "format": "mp3",
  "client_request_id": "<fresh opaque id>"
}
```

Choosing `loop_count`: take the delivered base's real length `L` in seconds
(`output.audio.duration_seconds`) and the crossfade `c` (0.5 seconds unless you
send `crossfade_ms`). Use `n = round((target - c) / (L - c))`, kept between 2 and
100; the file then runs `n x (L - c) + c` seconds. A 30 second base and a 10
minute target give `n` = 20 and 590.5 seconds. The ceiling is `loop_count` 100, which
is about 49 minutes from a 30 second base and about 32 minutes from a 20 second
one. When a repeat-ready file is wanted for longer, say so and let the user pick
the 49-minute repeat-ready file or a continuous 60-minute file. Always report the
real length.

Other fields for `loop`:

- Send exactly one of `target_duration_ms` or `loop_count`.
- `loop_start_ms` and `loop_end_ms`: the part of the base to repeat, at least 4
  seconds long; the default is the whole file.
- `crossfade_ms`: 50 to 3000, default 500, shorter than half the loop window.
- Finishing in the same call at no separate charge: `fade_in_ms` and `fade_out_ms`
  (0 to 30000), `fade_curve` (`tri`, `exp`, `log`, `qsin`), `loudness_lufs`
  (-30 to -9, default -14) with `true_peak_db` (-9 to 0, default -1), and `format`,
  `sample_rate`, `bitrate_kbps`, `channels`. They apply after the loop, in that
  order: fade, loudness, format. Leave fades out of a repeat-ready file.
- Always send `format`, matched to the base: `mp3` for an mp3 base, `wav` for a
  wav base, `ogg` for an `opus` base (`audio.process` takes `ogg`, not `opus`).
  A WAV base without `format` comes back as FLAC.

Limits: the base and the result up to 60 minutes and 300 MB; 50 calls a day per
account across trim, loop, fade, loudness, and format (failed calls count; the day
resets at 00:00 UTC, which is 08:00 Beijing time); and one running job at a time,
so wait for it with `beatra.tasks.get` before the next. A one-hour 24 kHz mono WAV
is about 170 MB; stereo or a higher sample rate makes it larger, and a result over
300 MB is refused (`output_too_large`), so choose MP3 for long beds.

## 3. Read the result

The finished task has `outputs[0]` with role `main`: `url`, `artifact_id`,
`mime_type`, `duration_seconds`, the measured `loudness_lufs` and `true_peak_db`,
and `metrics` with `loop_count` and `seam_score`. Report:

- the real length and format, and which build it is (continuous, or repeat-ready);
- how smoothly it joins where it repeats, in plain words ("0.91 out of 1, higher
  is smoother"). As a rule of thumb, below about 0.85 the join may be audible: offer
  a longer `crossfade_ms` or a different loop window as a new line, or a fresh
  base. `seam_score` is empty when the result is not longer than the window, so
  nothing repeats;
- the measured loudness, not the target.

You cannot hear the bed. Say what the numbers show and ask the user to listen
for the join and for anything in the base that stands out when it repeats.

## 4. Finishing a file on its own

Offer these only when the user asks or the file clearly needs it. Each is its own
paid `audio_process` call with its own ID and card line, one at a time, and counts
toward the 50 a day. Say how many a batch would use before running more than about
half of the daily limit. Fade, loudness, and format calls refuse a file shorter
than 1 second (`invalid_time_range`): skip those files, or make short sounds at
least 1 second long when the user may want them leveled.

- `fade`: `fade_in_ms`, `fade_out_ms`, or both (at least one), plus `fade_curve`.
- `normalize_loudness`: `loudness_lufs` (default -14) and `true_peak_db` (default
  -1). To level a whole pack, run it once per file that is 1 second or longer, one
  at a time, and report each measured value.
- `convert_format`: `format` is required (`mp3`, `wav`, `ogg`, `flac`, `m4a`, or
  `ulaw_8k_wav` for 8 kHz telephone audio), with optional `sample_rate`,
  `bitrate_kbps` (only for `mp3`, `ogg`, `m4a`; `m4a` up to 256), and `channels`.
  A resample changes the file's rate, not the detail the model made.

## 5. Errors

Errors arrive with `details.reason`. Nothing was created for these limits, so wait
and resend the identical payload with the same `client_request_id`:

- `daily_limit`: wait for 00:00 UTC.
- `one_at_a_time` and `admission_busy`: wait for the running job with
  `beatra.tasks.get` (or a few seconds), then resend.

These name an argument to fix, so change it and use a new ID because the arguments
changed: `audio_too_long` and `audio_too_large` (the source or result is over 60
minutes or 300 MB), `invalid_time_range` (a loop window under 4 seconds, a
crossfade that is too long, a fade longer than the audio, or a file under 1
second), `bitrate_needs_lossy_format`, and `output_too_large`.
