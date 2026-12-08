# 2D poster statics from Pinterest (2026-12-08)

**Why:** the owner, 2026-12-08, on the weekly batches' AI statics: "the statics are fully AI generated and they look really bad ...
go to Pinterest, check for bags ... use them as references ... try not to do 3D stuff. Use 2D stuff, put the bag and make the text and
everything do the work, or put some graphics ... you can just check into Pinterest for references [every time]."

**What we looked at:** 135 pins from 8 Pinterest searches (handbag sale ad design, bag product poster graphic design, handbag
instagram ad minimal typography, fashion bag social media post design, bag discount banner design, purse sale flyer design,
christmas handbag sale poster, handbag ad flat lay). Fetched from this container with the pre-installed Chromium
(`pipeline/pinterest_refs.py`); every batch fetches fresh ones into `$OUT/refs/` (never committed, never in an ad).

## What the good ones do [V = seen on the pins]

- [V] **The real product, cut out, on a flat colour.** No rendered room, no 3D podium: a clean packshot on a solid or two-tone page.
  The 3D / glossy ones (gold baubles, podiums, AI rooms: pins 98-111, 122, 129) are exactly the look the owner calls "very AI".
- [V] **Type is the picture.** A giant word or numeral behind the bag, the bag overlapping it (SALE, STYLE, HUSH, BAGS, 50%).
- [V] **One clever graphic idea.** The bag stands in for a letter (M[bag]M "deserves the best"), handwritten callouts on thin lines,
  a taped polaroid + sticky note, a torn paper strip, a street poster ("Have you seen this bag?").
- [V] **Few words, big.** A 2-6 word headline, at most 3 short ticks, the % as a hero element.
- [V] **Two or three colours.** Cream / blush / sage / butter / pine / cranberry + one accent; serif (Didone) or condensed caps.

## The looks we built (pipeline/poster_statics.py, layout `poster`)

| look | from the pins | what it is |
|---|---|---|
| bigword | 029 STYLE, 046 SALE, 085 SALE, 096 HUSH | one giant word tone on tone, the bag over it, a line, the % sticker |
| letter | 067 M[bag]M "deserves the best" | a word whose O is the bag, an italic line, the % pill |
| callout | 027, 030, 073, 097 | serif headline, the bag, 2-3 handwritten labels on thin lines to its features |
| split | 026 LUMORA, 032 CANVAS, 040 | two-tone page, the name vertical in the dark strip, 3 ticks, the % big |
| bigpct | 039 40%, 047 25% OFF, 094, 130 30% | the % in giant numerals on a bold colour, the bag over it |
| paper | 034 MEET YOUR MATCH, 075, 118 torn paper | the bag in a taped polaroid, the line on a sticky note, a torn strip with the % |
| poster | 037 / 041 HAVE YOU SEEN THIS BAG? | a printed street poster: a bold question, the bag, one bold line, the % sticker |

Pins (736 px): 026 https://i.pinimg.com/736x/47/61/84/47618464f3a4719b2a81e25b5550a820.jpg ·
029 https://i.pinimg.com/736x/3f/d5/7e/3fd57e75b646e140c8ebd1b2738763bc.jpg ·
030 https://i.pinimg.com/736x/3b/ff/5e/3bff5e1ee6cbb796e2a03d54b47fc18c.jpg ·
034 https://i.pinimg.com/736x/61/bb/aa/61bbaab671431c9cdccd05aa223bd6ab.jpg ·
037 https://i.pinimg.com/736x/3b/68/20/3b682059bce781fd04278424f9fa2b29.jpg ·
039 https://i.pinimg.com/736x/fc/41/10/fc411009e4111ba436521330bfebe5e2.jpg ·
046 https://i.pinimg.com/736x/bb/21/df/bb21df257b9b9848295dbc303a5cdc87.jpg ·
047 https://i.pinimg.com/736x/f5/d3/9a/f5d39a22d682ee3d8406351f3b9cd7ac.jpg ·
067 https://i.pinimg.com/736x/7c/b6/4e/7cb64ee209e04631540fdcd279fc2614.jpg ·
073 https://i.pinimg.com/736x/16/02/aa/1602aaa393f36e05560566bd99530562.jpg ·
075 https://i.pinimg.com/736x/90/40/6e/90406ecd2511b0574d33365c50bd49d5.jpg ·
085 https://i.pinimg.com/736x/98/e0/48/98e048425eb96d6decd762680096b338.jpg ·
096 https://i.pinimg.com/736x/91/25/f4/9125f4268687478fd0efaca4d8e02305.jpg ·
097 https://i.pinimg.com/736x/3d/0d/ec/3d0decaa28936d997716ba8b738d68c8.jpg ·
118 https://i.pinimg.com/736x/1f/1c/b6/1f1cb64972184f393b50f2f768f7b792.jpg ·
130 https://i.pinimg.com/736x/b4/50/6a/b4506ad21ad316a3f5e67d1ba4c27643.jpg

## Rules (sheets from 2026-12-08)

- Every static is `poster` or a real layout (studio, quotes, value, stars, colours ...). No `ad`, no `concept`, no AI story scene:
  `ideas.py check` refuses them. 0 credits for statics.
- Each look at most twice a batch; the words still follow every static rule (offer once, a story line, US English, no dates, no
  price figures, only true claims).
- Before writing the statics: `python3 pipeline/pinterest_refs.py --out $OUT --theme <theme>` and look at `$OUT/refs/sheet_*.jpg`.
  When the pins show a strong 2D idea none of the looks has, say so in the reply (a new look is a code change for a person).
