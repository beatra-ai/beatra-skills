# Cue sheets and prompts

How to draft the free cue sheet, write a prompt for each cue, choose default
lengths, name the files, and start a pack from a theme. The cue sheet is the
first thing the user sees, so every later step (price, submit, deliver) reads
from it.

## The cue sheet

One row per sound, in the order the files will be numbered. Show it as a table in
the conversation and, when the host can write files, save it as `cue-sheet.md` (or
`cue-sheet.csv` when the user wants a spreadsheet) in the folder that will hold the
audio.

| # | File | Cue | Prompt | Seconds | Loop | Use |
|---|---|---|---|---|---|---|
| 1 | `01_ui_click.mp3` | Menu button click | Clean soft digital UI button click, short, no reverb, no music | 1 | no | Main menu |
| 2 | `02_coin_pickup.mp3` | Coin pickup | Bright two-note coin pickup chime, retro game style | 1 | no | Level 1 |
| 3 | `03_door_open.mp3` | Wooden door opens | Heavy wooden door creaks open slowly, then thuds against a stone wall, indoor hallway | 3 | no | Castle scene |
| 4 | `04_footsteps_gravel.mp3` | Six steps on gravel | Six slow footsteps on loose gravel, close perspective, outdoor, no music | 4 | no | Courtyard |
| 5 | `05_rain_window.mp3` | Rain on a window | Steady rain on a window pane with a faint distant rumble, continuous, no sudden sounds, no music | 30 | yes | Night scene bed |

The delivered sheet keeps file, cue, real seconds, format, loop, and use. Write the
Cue and Use columns in the user's language; file names stay ASCII. When the user
supplies a list, keep their order and wording for the cue and use columns and add
only the prompt, seconds, and loop values.

CSV header for the delivered sheet: `file,cue,seconds,format,loop,use`.

## Write a prompt

A good prompt names, in one or two sentences:

1. the sound source and what it does ("heavy wooden door creaks open");
2. the material or surface ("stone wall", "loose gravel", "glass");
3. the space and perspective ("indoor hallway", "close", "distant");
4. how it should feel or end ("slow", "abrupt thud", "fades out").

Then add what the sound must not contain, in positive form: "no music", "no
voices", "no reverb". Rules of thumb:

- One event per one-shot cue. For a sequence, give the count and pace ("six slow
  footsteps", "three quick knocks").
- Describe the sound instead of naming a product, a film, or a game it comes from.
- For horror, thriller, or combat cues, write pure physical acoustics (rusted
  iron hinges groaning, damp leather thud, dry twigs snapping, hollow cellar air
  draft, low metallic resonance, "no voices, no screams, no music") instead of
  gore, violence, or human screams, which upstream safety filters reject.
- For a loop or a bed, say it is steady and continuous with no sudden sounds, and
  set `loop` to `true`.
- Keep the prompt within 450 characters; most need one or two sentences.
- Write prompts in English unless the user wants theirs used as written.

## Default lengths

| Cue type | `duration_seconds` | Loop |
|---|---|---|
| UI click, toggle, pop | 0.5 to 2 | no |
| Whoosh, swipe, transition | 1 to 2 | no |
| Hit, impact, stinger | 1 to 3 | no |
| Pickup, reward, confirm or error chime | 1 to 2 | no |
| Door, drawer, cloth, prop foley | 1 to 3 | no |
| Footsteps, a short run | 3 to 5 | no |
| Explosion, crash, or impact with a tail | 3 to 6 | no |
| Ambience bed (rain, cafe, forest, city) | 20 to 30 | yes |
| White, pink, or brown noise bed | 20 to 30 | yes |

Match the length to the sound: a click does not need 5 seconds. When the live card
lists a per-request minimum, every cue short enough to fall under it costs the
same, so do not shave a hit from 3 seconds to 1 to save credits; give it the
length it needs. A sound the user may want to fade, level, or convert later should
be at least 1 second long, because those finishing calls refuse files shorter than
1 second.

## Start a pack from a theme

When the user gives a theme and no list, draft 10 cues from the nearest starter
below, adapt them to the scene, and show the sheet before anything is priced.

- **Short-video pack**: swipe whoosh, transition sweep, pop, notification ding,
  camera shutter, impact hit, glitch zap, sparkle shimmer, record scratch,
  applause burst.
- **Game UI pack**: click, hover, confirm, cancel, error buzz, toggle on, toggle
  off, level-up chime, coin pickup, menu open whoosh.
- **Game action pack**: sword swing, sword hit, bow release, gravel footsteps, door
  open, chest open, potion drink, spell cast, explosion, hurt thud.
- **Horror and suspense pack**: rusted iron hinge creak, slow wooden floorboard
  groan, cold cellar wind draft (loop), distant metallic latch click, wet stone
  water drips, sudden heavy oak door thud, short radio static burst, lantern
  glass rattle, dry twigs snap in dark woods, deep muffled wooden drum pulse.
- **Film and animation foley**: footsteps on wood, gravel, concrete, and grass,
  door open and close, cloth rustle, cup set on a table, keys, keyboard typing,
  paper shuffle.
- **Podcast and audio-drama pack**: door knock, phone buzz, hallway footsteps, room
  tone, applause, chair creak, page turn, a short whoosh stinger.
- **Ambience beds**: rain on a window, cafe murmur, forest in daytime, city street
  at night, ocean waves, fireplace, wind in trees, office hum (all with `loop`).
- **Noise beds**: white, pink, and brown noise (see the beds reference).

A theme with a count ("12 sounds for a farming game") sets the number of rows. A
shot list or a game event list maps one row to one line.

## Name the files

`NN_snake_case.ext`: two digits (three past 99), lower-case ASCII, words from the
cue, no spaces, and the real extension from the returned MIME type. A second take
of a cue keeps its number and adds `_b`, `_c`. The cue sheet goes in the same
folder. Do not overwrite a delivered file: a redo gets a new name and the user
decides which one stays.
