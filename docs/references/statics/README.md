# Static playbook + reference library (owner 2026-12-08)

The owner, 2026-12-08, on the B060 / B061 AI statics (a woman's hand on the bag, a fake street): *"see the hand. It's like not even real
human ... these will cost us our client ... use the best possible model you can using Higgsfield ... look into Pinterest references.
Put a place or playbook where you will put all the references in. Take like hundreds of references ... We need a good looking static
that converts."*

## The library

- `sheets/*.jpg`: hundreds of Pinterest bag / product ads, numbered R001 ..., one contact sheet per kind (editorial_photo,
  flatlay_callout, typography_poster, sale_offer, christmas_gift, social_post). `index.json`: each pin's id, kind, search and url.
- The full pictures: Google Drive, `Static References (Pinterest)` next to `Outputs`, one folder per kind (R001.jpg ...).
- More: add searches to `queries.txt`, then `python3 pipeline/static_refs.py fetch --work /tmp/refs-lib` and
  `python3 pipeline/static_refs.py build --work /tmp/refs-lib --drive` (new pins get the next numbers; nothing is ever removed).
- A batch's own fresh pins: `python3 pipeline/pinterest_refs.py --out $OUT --theme <theme>` (`$OUT/refs/`).
- References are for the idea (layout, type, colour, the one graphic trick, the props). Never copy a pin 1:1, never put a pin in an ad.

## The recipe (what made the 2026-12-08 bake-off look real)

Bake-off: the same 4 Pinterest-style ads from the real packshot on 4 Higgsfield models (`docs/research/2026-12-static-model-bakeoff.jpg`).

| Model | Bag kept | Words | Look | Verdict |
|---|---|---|---|---|
| **GPT Image 2.6, quality high, 2k** (`gpt_image_2_6`) | exact (seams, zips, wallet) | exact | real studio photo | **the model for every AI static** (2 credits) |
| Nano Banana Pro | close (flat lay lost the front seam) | exact | real | second |
| Seedream 5.5 | redesigned the bag in the flat lay | exact | real | no |
| FLUX 3.1 quality | close, bag small | a label garbled | real | no |

What the old statics did wrong (B058-B061): a person or a hand in the picture (hands and faces are what models still get wrong),
GPT Image **2.5** at **medium** quality, busy invented street scenes. What works:

1. **The bag and objects only.** No person, no hand, no arm, no face, not even blurred. `ideas.py check` refuses an AI static with
   people (sheets from 2026-12-08) and the formats with people are retired in `pipeline/data/static_formats.json`.
2. **One idea from the references.** A giant word behind the bag (R-sheets typography_poster), the bag on a plinth / stone / chair /
   book stack / car seat / hung on a door in hard window light (editorial_photo), a flat lay with handwritten notes (flatlay_callout),
   a printed poster on a wall, a solid-colour sale poster. Proven formats: `bigword_editorial`, `sale_bigword`, `flatlay_notes`,
   `street_poster`, `editorial_still_life`, `bold_poster`, `giant_numerals`.
3. **Few words, set big.** One story line of 4-8 words a stranger gets at a glance, the % once, LIBRA CASES small. No dates (Julian).
4. **The real packshot as the reference**, the colour the sheet names; the prompt says keep it exactly (ai_gen adds that).
5. **Look at every one at full size** before it ships: the bag identical to the packshot (shape, seams, zips, strap, wallet), every
   word spelled right, nothing melted or plastic. When in doubt, reject: a poster (`poster_statics.py`, 2D, no AI) takes its place.

Christmas is a light touch: one line or one prop (a wrapped gift, a ribbon), never the whole picture. The ad has to sell the bag first.
