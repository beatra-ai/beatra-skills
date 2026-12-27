# Clone execution and recovery

## Select the clone model

Select the clone model from `beatra.models.list` (`{"capability": "voice_clone"}`)
as described in [Speech, voices, cloning, and audio finishing](speech-and-audio.md) §5.

Never name upstream providers or expose internal model IDs; describe the choice
by what it does for the job. When the cloned voice will speak in multi-speaker
dialogue, be the target of speech-to-speech conversion, or carry expressive
reads, select the clone card that states it and lists the job's language;
other work keeps the default.

Use live pricing metadata (`meter`, `unit`, `billing_basis`, `unit_price_credits`,
`scale`, `estimate_formula`, or activation price fields). Never hardcode credit
numbers, treat promotional balances as guaranteed sufficient, or quote remembered prices.

## Path A — Free preview before purchase (`preview_first: true`, zero credits)

When the user asks to hear, preview, audition, or test the cloned voice before
paying or spending credits (whether they type `preview_first` explicitly or ask
in plain language to preview before paying), or when they choose the free
preview offered by an `insufficient_balance` refusal, and the selected clone
card in `beatra.models.list` (`{"capability": "voice_clone"}`) sets
`constraints.preview_first_supported: true`:

1. `beatra.voices.clone` with `"preview_first": true` charges **zero credits**
   and creates a `pending_activation` preview voice. **Do not pause behind a
   pre-clone six-field paid production card** once consent is attested and the
   sample is clean (offer a paid `isolate_voice` card first only when the sample
   is noisy).
2. Upload the local authorized sample via
   `python3 scripts/mcp_client.py upload <path> --mime-type <exact MIME>`, mint
   one fresh local `client_request_id`, and invoke `beatra.voices.clone` once in
   the same turn:

```bash
python3 scripts/mcp_client.py call beatra.voices.clone
```

```json
{
  "sample": {"type": "artifact", "artifact_id": "artifact_..."},
  "display_name": "Requested display name",
  "consent_attested": true,
  "preview_first": true,
  "client_request_id": "new-local-preview-id"
}
```

3. Omit `model` by default (pass the chosen `model` only when required for
   dialogue, speech-to-speech, or expressive reads) and omit unknown `language`;
   include optional `prompt`, `gender`, `age_group`, `use_case`, or `persona`
   only when supplied by the user. If this preview replaces a refused paid
   clone, drop the refused `client_request_id` and never replay it later.
4. Store `task_id` and poll `beatra.tasks.get` until terminal, then follow
   `Mandatory confirmation: Activate a pending clone` (§5 Step E) to deliver the
   preview + `expires_at` and present the six-field activation card with the
   live `activation.price_credits`.

## Path B — Freeze and approve one six-field clone card (default paid clone)

When the user has **not** asked to hear a preview before paying, do not add an
unsolicited free-preview offer to the default card. Before creating a paid
`client_request_id` or submitting a paid `beatra.voices.clone` call (without
`preview_first: true`), show the six-field production card with the live clone
price:

1. **Work:** the voice being cloned, described by what the selected clone does
   for the job (no model ID), `beatra.voices.clone`, sample reference,
   `display_name`, and optional profile metadata.
2. **Credits:** live `beatra.models.list` (`{"capability": "voice_clone"}`)
   estimate. Keep `beatra.wallet.get` optional for balance Q&A; never require
   balance pre-confirmation as a mandatory gate.
3. **Count:** one cloning request (`quantity: 1`).
4. **Identity:** fresh opaque local `client_request_id` minted once final (kept
   in the Agent's notes; never show the raw ID to the user).
5. **If stop:** state what free work remains usable at zero extra charge (consent
   check, readiness review, quote; nothing spent if this is the first paid step).
6. **If balance short:** relay Beatra's official `insufficient_balance` message
   and verbatim top-up URL (`topup_url`), and wait until the user confirms they
   have topped up before retrying with the same frozen `client_request_id`.

Consent alone is not paid approval; paid approval never replaces consent.
Planning, comparison, or "clone it now" (without a request to preview free
before paying) never substitutes for explicit confirmation after seeing live
pricing.

## Submit one exact paid clone request

After approval of the paid clone card, create one new, opaque, locally stored
`client_request_id`, invoke `beatra.voices.clone` once, and handle any refusal
per [Billing, errors, and recovery](billing-errors-and-recovery.md):

```bash
python3 scripts/mcp_client.py call beatra.voices.clone
```

```json
{
  "sample": {"type": "artifact", "artifact_id": "artifact_..."},
  "display_name": "Approved display name",
  "consent_attested": true,
  "language": "optional-BCP-47",
  "client_request_id": "new-local-opaque-id"
}
```

Omit `model` (`auto`) by default unless a specific card was selected for the
job; include optional `prompt`, `gender`, `age_group`, `use_case`, or `persona`
only when agreed in the card; omit unknown `language` (use `"preview_first": true`
only on Path A above). Store the returned `task_id` immediately and poll with
`beatra.tasks.get`.

## Mandatory confirmation: Activate a pending clone (`beatra.voices.activate`)

When a clone result or a listed voice has status `pending_activation`, follow §5
Step E of [Speech, voices, cloning, and audio finishing](speech-and-audio.md)
before using the voice. After the user approves the live activation price, a
single activation call takes this shape:

```bash
python3 scripts/mcp_client.py call beatra.voices.activate
```

```json
{
  "voice_id": "voice_...",
  "client_request_id": "new-local-activate-id"
}
```

## Mandatory confirmation: Two-step permanent deletion (`beatra.voices.delete`)

Deleting a cloned voice permanently removes it (`deleted: true` cannot be
reversed; using that voice again means cloning it again):

1. Call `beatra.voices.delete` with `voice_id` only (**omit `confirmation_token`**).
2. Present `voice`, `paid_slot_warning`, `irreversible_notice`, and the 15-minute
   `confirmation_token` expiry.
3. Only after the user explicitly confirms irreversible deletion in a reply, call
   `beatra.voices.delete` with `voice_id` and `confirmation_token`. If 15 minutes
   expire before confirmation (`invalid_request` on `confirmation_token`), repeat step 1.

## Poll, reconcile, and preserve the voice handle

For a known task, poll `beatra.tasks.get` until terminal. A slow, queued, or
running task is still the same job. Call `beatra.tasks.cancel` only when the
user requests it; on conflict, continue polling the same task.

If `task_id` was lost, paginate `beatra.tasks.list` for `capability: "voice_clone"`
across every `next_cursor` and verify candidates with `beatra.tasks.get`.
`client_request_id` stays local-only and is not filterable remotely. Replay the
field-for-field identical JSON with the same `client_request_id` only while
creation remains genuinely uncertain (if `request_in_progress`, poll instead);
any changed argument requires a new card, confirmation, and new ID. Never
auto-retry failed or canceled tasks.

On success, preserve the opaque `voice_id`, `status`, `display_name`, resolved
capabilities, usage, and actual billing (`null`/missing values stay unknown,
never zero). Never claim auditioning, similarity, or retention unless verified.
