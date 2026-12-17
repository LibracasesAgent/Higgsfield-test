# Strategy notes: PU Leather Tote Bag image batch (4 image projects x 4 designs, Christmas as a light touch)

Request (owner, 2026-12-17): "we need statics for these also, like how we did previously, the only-statics batch we did". The model is
B070-B075 (2026-12-15, approved: "these are not bad, do for all remaining"): 16 statics = 4 image projects x 4 designs. Each project
tells ONE story in 4 clearly different designs, each design from its own Pinterest pin. Only one project is the gift story, and its
Christmas touch is one prop (a red bow, kraft paper, a pine page). The other three are year-round. No dates.

## What I studied and what it says

- **The product (new to the pipeline, product key "tote bag").** The only facts are the libracases.com product page and the packet.
  It is a roomy everyday tote for work, school and nights out. It is big enough for your notebooks, headphones and your whole makeup
  bag, and it never looks bulky. It has a timeless shape. It comes in soft PU leather in Black, White (it reads cream) and Brown. The
  offer is 50% off ($40, was $80; no price figures on the images). There is no gift, and the copy carries free shipping. The site also
  says "MacBooks": I left that out because the packet's facts drop it and no brand name goes on an image. The tote has no reviews, no
  footage, no earlier batch and no performance data. "Sale ends tonight" on the site is ignored (no dates).
- **The packshots** (looked at full size): S0 black, S3 brown and S6 white are the clean packshots. S1, S2, S4 and S5 are worn
  photos with people and appear in no static. The bag is a big, soft, slouchy shoulder tote with ONE tall handle and a slim patch pocket
  across the front with a small leather tab. In the worn photos it looks big on the body.
- **Poster looks, test-rendered with this bag first** (`poster_statics.render`, previews in `$OUT/poster_preview.jpg`):
  - The WHITE cutout fails: the cream bag disappears into the page, so there is no White poster.
  - The BLACK cutout loses the thin top of the handle, which reads like a broken wire.
  - The BROWN cutout is clean. **All 7 posters use Brown.** The AI ads carry Black and White, so every project shows all three colors.
  - The `poster` look puts its sticker over this bag's tall handle (measured 25-30 px inside the sticker), and `letter` makes the bag
    small. Neither is used.
  - bigword, bigpct and paper keep the bag at about 30% of the page, with the sticker 37-40 px clear of the handle. callout holds it
    at about 26%.
- **The approved model batches**: B070 Silhouette (a new product with packshots only: its notes, sheet and QA verdict) and B074 Hobo.
  Their QA lessons are built in:
  - nothing on the bag or the strap;
  - paper-look notes of 5 words or fewer, so the handwriting sets big;
  - no one-line poster headline that leaves a hole;
  - no UK words such as "Sorted" in the copy;
  - each project's copy tells its own pictures' story;
  - the sheet describes what ships.
- **Pinterest worked today**: 60 base pins (`$OUT/refs/sheet_0-2.jpg`) plus 200 pins from 11 searches made for these stories
  (`$OUT/more/refs/sheet_0-8.jpg`). The searches were: stacked still lifes, leather swatch books, bags on library tables, bags on
  restaurant chairs at night, kraft gift wrapping, us-vs-them ads, giant sale numerals, street posters, big type, totes on wall hooks
  and what's-in-my-tote flat lays. One pin per design: `$OUT/refs_chosen.jpg`.
- **What sells for Libra** (packet, performance, research): the pick-your-colour static (ROAS 2.93, 76 purchases, our best ad ever);
  the doubt said out loud and answered (172-H4, C9_V2); question hooks about a moment (B017 P03, 54% hook rate, vs 43% for offer
  hooks); contrast (B017 P04 ordinary bag vs ours, 2.97); Julian's gifting angle; the Ad Library long runner "she has to be cute and
  she has to actually do her job" (3-piece "times three", 44 days, 2 copies).

## I01: Your makeup bag fits too (problem_fix, ROOM FOR EVERYTHING; year-round)

**In one sentence:** your notebooks, headphones and your whole makeup bag all fit in this tote.

**The winner it improves:** the doubt said out loud and answered: 172-H4 "I thought a secure bag meant a tiny, cramped one. But this
fits ..." (ROAS 2.95) and C9_V2 (2.84). It also builds on the question-about-a-moment hook B017 P03, "Where does everything go when you
pack a weekend bag?" (54% hook rate).
- *Why it wins:* a tote buyer asks one question first: will my stuff fit? Naming her own things (notebooks, headphones, makeup bag)
  turns a size claim into a picture she recognizes. The answer is the site's own fact.
- *What the better version changes:* the winners SAY it fits. Here the pictures show the things next to the closed bag (a stack, a
  flat lay with handwritten labels), and the note asks and answers like a friend ("Notebooks, makeup? All in."). There is no
  "room for everything" (an absolute) and no laptop. No line names the makeup bag alone, since any tote holds a makeup bag.

| Static | Design | Pin and why | Words | Bag |
|---|---|---|---|---|
| S01 | AI `stack_still` (own): terracotta paper sweep, the tote next to a neat stack (2 notebooks, a makeup pouch, headphones on top), hard sun | more/000: a tall neat stack on terracotta in hard light | This whole stack fits inside. / 50% OFF | White |
| S02 | AI `tote_flatlay` (own): top-down on oatmeal linen, the tote lies flat, the day's things below it, two handwritten labels with arrows | more/183: "what's in my tote bag?" items with handwritten arrows | What fits in this tote? / notebooks and headphones / your whole makeup bag / 50% OFF | Black |
| S03 | 2D `bigword` (butter): ROOMY giant tone on tone, the bag over it, the % sticker | refs/027 HUSH: one giant word behind the bag | ROOMY / Fits your notebooks, headphones and makeup bag. | Brown |
| S04 | 2D `paper` (blush): the bag in a taped polaroid, a yellow sticky note, the torn 50% OFF strip | refs/052: a polaroid with a yellow sticky note | Notebooks, makeup? All in. | Brown |

## I02: Holds a lot, never bulky (proof, NEVER BULKY; year-round)

**In one sentence:** it holds a lot, but it never looks big and bulky.

**The winner it improves:** the contrast winner B017 P04 (ordinary bag vs ours, ROAS 2.97) and the media buyer's "us vs them: show
THEM too, an ordinary tote, grey". It also uses the Ad Library long runner's two non-negotiables ("she has to be cute and she has to
actually do her job").
- *Why it wins:* the fear with a big tote is looking like you carry a sack. The site's own fact ("roomy, but it never looks bulky")
  answers it, and a picture proves it: next to a stuffed grey tote, or hanging soft and flat from one peg.
- *What the better version changes:* one promise in plain words ("Holds a lot. Doesn't look it."). The proof is shown, never a feature
  list. The only other bag in the batch is the grey "them" tote in S05, and it is labelled as the bulky one. The "bulky" claim
  appears on two statics only (the S05 label and S06), in the site's own wording ("doesn't / never looks bulky"), never as "never bulky".
  Every line is one the picture shows: no "big inside" over a closed bag.

| Static | Design | Pin and why | Words | Bag |
|---|---|---|---|---|
| S05 | AI `split_compare` (library): left a grey canvas tote stuffed and bulging in dull light; right ours, closed and gently full too (so the test is fair), still soft and neat, on warm terracotta | more/105 "SAME FIZZ": dull desaturated half vs warm rich half | Holds a lot. Doesn't look it. / Bulky tote / Doesn't look bulky / 50% OFF | Black |
| S06 | 2D `bigpct` (red): 50% in giant cream numerals, the bag over them, one serif line | refs/034: giant 40% with the bags in front | Holds a lot. Never looks bulky. | Brown |
| S07 | AI `wall_peg_still` (own): the tote alone on one oak peg on a limewashed wall, closed and gently full, its shape still neat, long hard shadow | more/174: a tote alone on a single wall peg | Packed full. You'd never know. / 50% OFF | White |
| S08 | 2D `callout` (sage): serif headline, two handwritten labels on what makes it look neat from the outside | refs/041 ALLDAY BAG: thin lines to short labels | Fits a lot. Still looks neat. / soft PU leather / a timeless shape | Brown |

## I03: Class, work, then dinner (moment, WORK TO NIGHT; year-round)

**In one sentence:** you can take this one tote to class, to work and out to dinner.

**The winner it improves:** the identity turn of 198-H5 ("look put together", $4,074 at 2.82), told as the site's own fact ("a timeless
shape that works for school, work or a night out"). It also uses the moment openings that beat offer openings (question and moment
hooks: 52% / ROAS 2.45 vs 43% / 1.39).
- *Why it wins:* a real day almost every buyer has (no time to go home between class or work and dinner), one promise, and two places
  the AI can make real without a person (a library table, a candlelit restaurant chair).
- *What the better version changes:* B070's Silhouette ran "desk to dinner". This tote adds SCHOOL (its own fact) and shows the two ends
  of the day as two real places. It is always ONE bag and never a "switch bags" premise. The words are new: "Work bag by day. Dinner bag
  by night.", "Dinner after work? Same tote."

| Static | Design | Pin and why | Words | Bag |
|---|---|---|---|---|
| S09 | AI `library_table` (own): an old library reading table in late-afternoon light, notebooks, a green-shaded lamp, shelves soft behind | more/052: a hobo on a library desk, shelves behind | From class to dinner, one tote. / 50% OFF | Black |
| S10 | AI `dinner_chair` (own): the tote hanging from a bentwood chair at a candlelit marble dinner table, bokeh, every seat empty | more/065: a bag on a chair at a dark restaurant table | Work bag by day. Dinner bag by night. / 50% OFF | White |
| S11 | 2D `bigpct` (snow): 50% in giant red numerals on light grey, the bag over them | more/125: giant 70% numerals with the product above | One tote for class, work and nights out. | Brown |
| S12 | 2D `paper` (cream): the bag in a taped polaroid, a sticky note, the torn 50% OFF strip | refs/023 "MEET YOUR Match": a clipped polaroid | Dinner after work? Same tote. | Brown |

## I04: A gift she'll use every day (gift; the one Christmas project: a red bow, kraft paper, a pine page)

**In one sentence:** stuck on a gift for her? Give her this tote in her color: she'll use it every day.

**The winner it improves:** S09 pick your colour (ROAS 2.93, our best static ever), turned into Julian's gifting angle ("I like gifting
angle for Christmas. It's really good.").
- *Why it wins:* the gift-giver's two worries are "will she use it?" and "will she like it?". The answers are "every day: work, school,
  nights out" and her color. 50% off makes it easy. No line says Christmas, so it also works for birthdays later.
- *What the better version changes:* the old colour static was a catalog grid (a fixed design we may not run again). Here the three
  colors come back as a plain painted color card next to the bag (S14). In every picture the bag itself is the gift (a bow on the handle, no
  box, no tag). B074 ran "a gift in her color" for the Hobo, but every line here is new.

| Static | Design | Pin and why | Words | Bag |
|---|---|---|---|---|
| S13 | AI `wrapping_table` (own): a kraft-paper wrapping table, ribbon spool, brass scissors, a big red bow on the tote's handle | more/082: kraft rolls, red ribbon spool, scissors | For the friend who carries it all. / 50% OFF | White |
| S14 | AI `color_card` (own): the tote with a thin red bow beside a plain paper color card with three painted chips: black, white, warm brown (paint, not leather: no genuine-leather or custom-order hint for a PU bag) | more/039: three swatch cards side by side | Black, white or brown? Pick her color. / 50% OFF | Black |
| S15 | AI `giant_numerals` (library): giant cream 50% on deep cobalt, the tote in front with a red bow | more/110: giant -70% with the subject in front | 50% / OFF / A gift she'll use every day. | Black |
| S16 | 2D `bigword` (pine): GIFT giant tone on tone, the bag over it, the % sticker | refs/006 STYLE: a big word broken by the bag | GIFT / For work, school and nights out. | Brown |

## The batch as a whole

- **Four stories, four reasons to buy.** I01 what fits (problem_fix), I02 how it looks (proof), I03 where it goes (moment), I04 the gift.
  Three features lead (ROOM FOR EVERYTHING, NEVER BULKY, WORK TO NIGHT). The fourth fact, 3 COLORS, carries the gift (S14), and every
  project shows all three colors: Black 5, White 4, Brown 7.
- **16 designs from 16 pins**, no design twice inside a project:
  - 9 AI ads. 7 formats are my own (stack_still, tote_flatlay, wall_peg_still, library_table, dinner_chair, wrapping_table,
    color_card), and none of them was used by B070-B075. 2 come from the library (split_compare, giant_numerals).
  - 7 2D posters: bigword x2, bigpct x2, paper x2, callout x1.
  - Every AI picture shows the bag and objects only: no person, no hand, no face. The bag is always closed.
- **Every static**: 50% OFF once and big, one story line of 3-8 words, no dates, US English (color, favorite), no first person, no
  claim beyond the site's facts, no review (the tote has none of its own), no "room for everything" and no laptop.

## For the gate (look at every still at full size)

- **The bag**: a soft slouchy tote, ONE tall single handle, a slim patch pocket across the front with a small leather tab. Reject it if
  the model adds a second handle, a buckle, a logo, gold hardware it does not have, or a stiff boxy shape.
- **Top closure**: ai_gen always adds "closed and zipped". The site states no zip as a fact (one worn photo shows a pull at the top).
  If a still shows an invented, prominent zip track or opens the top, reject it.
- **Per static**:
  - S01: the stack is clearly shorter than the tote and stands BESIDE it, nothing in it. The pouch must read as a small makeup pouch,
    not a second handbag.
  - S02: the labels read "notebooks and headphones" and "your whole makeup bag" and point at those things.
  - S05: the left tote is plain grey canvas with no logo, stuffed but not torn or dirty. Ours is closed and gently full too, not empty.
  - S07: one peg, the tote alone, closed, gently full but neat (nothing sticking out of the top).
  - S09 / S10: every chair empty, no person in the blur, book spines unreadable (no text).
  - S13: the bow is on the handle and there is no box or tag.
  - S14: the color card is plain paper with three flat painted chips (black, white, warm brown), no leather look, no printing.
  - S15: the numerals read exactly 50% and OFF.
- **Fallback**: any AI still that is off gets ONE remake (rule: one candidate each). After that it becomes a Brown 2D poster with the
  same words. Use bigpct, bigword or paper, picking one its project does not already use. Every look already runs twice, so a fallback
  makes a third use: say so in the reply. Never fall back to the `poster` or `letter` looks (the sticker lands on the handle / the bag
  comes out small), and never use a Black or White packshot in a poster.

## Warnings kept

- `keep_winners: no value static`: an image-project batch is four stories in four designs each. A value (price struck through) or a
  colors catalog static tells none of them, and no price figures may appear while the price test runs. The value is the 50% OFF on all
  16, and the pick-your-colour winner comes back as S14 in a new design.
- `9 AI statics of 16`: about 18 credits on GPT Image 2.6 high with one candidate each (the weekly rule). The 7 posters cost nothing.

## Open points for the orchestrator

- **S08 callout offer pill is small** (the look's default, 44). B073's QA called the same thing non-blocking. If wanted, set
  `"pill_size": 80` in S08's rendered spec (the sheet cannot pass it).
- **Twins across projects**: S06/S11 (bigpct, red vs snow), S04/S12 (paper, blush vs cream) and S03/S16 (bigword, butter vs pine) are
  the same template with different words and colors. This follows the B070 precedent and is not a blocker.
- **A laptop-fits angle** may be the tote's strongest reason to buy, but it is not used: the packet drops "MacBook", and "fits a laptop"
  needs a fact. If the owner confirms a laptop size, it is the obvious next story.

## Cold read (2026-12-17) and what changed

A fresh reader passed most ads and flagged seven. All are fixed in `ideas.json`, and the changed posters were re-rendered
(`$OUT/poster_preview.jpg`).

- **S04**: "Even your makeup bag fits." made the bag sound small. It is now "Notebooks, makeup? All in.". The three-item version set at
  56 px handwriting, smaller than the notes QA passed; this one sets at 76 px. I01 headline_1 is now "Notebooks, Headphones, Makeup:
  All In" and the description "Room for your whole day".
- **S05**: the right label "Never bulky" is now "Doesn't look bulky". Our tote is now closed and gently full too, so the comparison is
  fair.
- **S07**: "Big inside. Never bulky." over a closed, empty-looking bag is now "Packed full. You'd never know." The scene is the tote
  gently full but neat on the peg, so the line says what the picture shows.
- **S08**: "Big bag. Doesn't look it." with a "roomy inside" callout on a closed bag is now "Fits a lot. Still looks neat." The labels
  are "soft PU leather" and "a timeless shape", which point at what makes it look neat from the outside.
- **S11**: "Class, work or a night out." is now "One tote for class, work and nights out." (with a verb).
- **S14**: the leather swatch book (it hinted at genuine leather or a custom order on a PU bag) is now a plain paper color card with
  three painted chips (own format `color_card`). The line is now "Black, white or brown? Pick her color."
- **S16**: "A tote she'll use every day." repeated S15. It is now "GIFT / For work, school and nights out." (the bigword look takes at
  most 8 words, so the suggested "Gift idea: the tote for work, school and nights out." is carried by the giant GIFT plus the line).
- The "bulky" claim now appears on 2 statics (S05 label, S06). The MacBook / laptop angle stays out until the owner confirms a size.
