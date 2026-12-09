# Review and recovery

## Check the result before handing it over

Open the delivered image when the host can show it. Check, and say plainly what you found:

- **The request**: the subject, the shape, and every must-keep the user named.
- **Text**: read each word on the picture against what was asked. A word you cannot read clearly is not confirmed; say so instead of assuming it is right.
- **Edits**: the parts that should not change did not change: faces, hands, product labels, framing.
- **Transparency**: when a transparent background was asked, the PNG has an alpha channel and the edges are clean. Say whether you checked the alpha channel or only looked at it.
- **Size**: report the real width and height from the file, not the tier name.

When something is wrong, say what, and offer one fix as new paid work: a clearer prompt, a different reference order, or an edit of the delivered picture (upload it and use the edit route). Never present a flawed result as finished.

## One next step

Suggest at most one next step that fits: the same design in another shape, a transparent version, a larger size for print, a small edit, or a set built from this picture as the reference. A moving version of the picture belongs to a video Skill.

## When a task fails

- Read the error code and message Beatra returned. Explain them in plain words.
- A refusal for content (the picture or prompt was not allowed) needs a changed prompt or image, which is new paid work with a new card. Do not try wording around a safety refusal.
- An unsupported size, shape, or option means the request did not match the live card: fix it from the card and show the new card.
- An upstream or timeout failure is not repeated on your own. Tell the user, and ask before sending it again; a new submission with any change is a new `client_request_id`.
- `insufficient_balance` follows field 6 of the production card.

## When the reply is lost

If the submit command's reply never arrived, replay only the same bytes with the same `client_request_id`; Beatra returns the existing task instead of starting another. If the task ID is lost, find the task with `beatra.tasks.list` and match it to the call in your notes before considering anything new.

## Cancelling

Call `beatra.tasks.cancel` only when the user asks. A `409` means the task continues: do not promise a stop or a refund, do not submit a replacement, and keep following it with `beatra.tasks.get`.
