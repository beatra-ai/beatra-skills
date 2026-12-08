# Review and recovery

## Check the video before praising it

Look at it, or at several frames, and listen when the host can. If you cannot,
say the video has not been watched.

- Is the main subject right, and the same from start to end?
- Does the action happen, and finish?
- Is it the length, shape, and resolution on the card?
- Does the sound fit? Is any spoken line the one asked for?
- Picture, frame, and edit routes: is the source kept where it should be?
- Extension: is the original part still in the file, and is the join smooth? Say
  what the file holds before describing it as a longer version.

Report one or two things that matter, in plain words.

## Suggest one next step

| What you saw | Suggest |
|---|---|
| Good at 480p | The same video at 720p or 1080p. It is a new render, so it will not be identical. |
| One thing wrong | One edit of that thing |
| Ends too soon | An extension, or a longer render; price both |
| The idea did not land | A rewritten prompt, at the short low-price setting |
| Good | Nothing. Stop there. |

Every next step that renders is new paid work with its own card.

## When a task fails

1. Read the error Beatra returned and what was charged or refunded. Do not guess
   either.
2. Say it in plain words, without codes: what went wrong, and whether it cost
   anything.
3. Offer the one change most likely to fix it:
   - **Content refused:** rewrite or replace the part that was refused. If it is
     the point of the video, say that HappyWan will not make it.
   - **File refused:** the limit it broke, from
     [media requirements](media-requirements.md).
   - **Setting refused:** remove the field HappyWan does not take, or bring the
     length back to 2–45 seconds.
   - **Service trouble:** wait a few minutes and ask whether to try again.
4. Wait for the user. Never send a failed request again on your own, and never
   move it to another model without asking.

## When a reply or task is lost

- The reply to a submit never arrived: look for the task with
  `beatra.tasks.list` and follow it. When it is not there and the user still
  wants this version, send exactly the same request with the same
  `client_request_id`. Beatra returns the original task instead of making a
  second one.
- The task is lost: go through `beatra.tasks.list`, then confirm the match with
  `beatra.tasks.get` by kind, length, and time. If two could match, ask.
- Still running after a long wait: keep following the same task within the
  limits in [tasks and results](tasks-and-results.md), then tell the user it is
  still being made and that you can pick it up later.

## When the balance is short

Relay Beatra's message in the user's language and keep the link as it is. When
the message names another way forward, pass that on too and let the user choose.
After they say they have topped up, call `beatra.wallet.get` once (it lifts the
hold the bundled client keeps after a refusal), then send the same request with
the same `client_request_id`.

A shorter or smaller version, or another way forward the message names, is a new
request with a new `client_request_id`, and a new card when it charges. If the
client is still holding the tool, run it once with `--recheck-balance`.
