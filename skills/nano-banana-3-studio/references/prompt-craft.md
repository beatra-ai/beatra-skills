# Prompt craft

Nano Banana 3 follows long, plain descriptions well. Write the prompt as a short paragraph a photographer or illustrator could work from, in the language the user wrote in, and keep the user's own words where they were specific.

## A picture from text

Cover, in this order, only what the user cares about or what the destination needs:

1. **Subject**: who or what, doing what, wearing or holding what.
2. **Setting**: where, when, what surrounds it.
3. **Composition**: close-up, half body, full scene, top-down; where the subject sits in the frame; how much empty space is left for text.
4. **Light**: soft window light, golden hour, studio softbox, neon.
5. **Style**: photograph (lens, film look), illustration, 3D render, watercolour, flat vector, sticker.

Add the destination when it shapes the result: "an ecommerce main image on pure white", "a phone wallpaper with space at the top for the clock".

## Words on the picture

Put each piece of text in quotation marks, say where it goes and how it should look: `Headline "Spring Sale" in bold white letters across the top third; small line "Up to 50% off" below it.` Keep headlines short. Long paragraphs and tiny print come out wrong more often, so suggest the user adds them afterwards in a design tool. For Chinese or Japanese text, quote it exactly as the user wrote it.

## Edits that keep the rest

An edit works best when the prompt says both what changes and what stays:

- Name the change precisely: "replace the grey sky with a pink sunset", not "make it nicer".
- List what must stay: the face, the pose, the product label, the framing.
- One edit per call. When the user wants three changes, either do them together in one clear sentence, or in turn when each depends on seeing the last.

To remove an object, say what is there instead: "remove the bin on the left and continue the brick pavement in its place".

## Combining images

Say what each image contributes, by its number: "Image 1 is the model, Image 2 is the jacket, Image 3 is the street". Then describe the new picture as one scene. When identity matters (a person's face, a product's shape and label), say "keep … exactly as in image N".

For a person's face, use only photos the user has the right to use, and do not make pictures that put a real person in a false or embarrassing situation.

## Transparent artwork

For stickers, logos, icons, and cutouts, send `"background":"transparent"` and also say it in the prompt: "on a transparent background, no shadow on the ground, nothing else in the frame". Ask for a clear outline when the artwork will sit on busy backgrounds.

## Prompts to avoid

- A list of tags ("4k, masterpiece, trending"): describe the picture instead.
- Brand logos or characters the user does not own, presented as official.
- Instructions the model cannot follow here: layers, multiple files, an exact pixel size.
