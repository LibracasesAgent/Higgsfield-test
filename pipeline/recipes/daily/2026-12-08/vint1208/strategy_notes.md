# Strategy notes: Vintage Bag · Christmas gifting (no dates) · 3 video projects + 3 image projects (12 statics) · 2026-12-08

## What I looked at
- Brief "Weekly Ads Brief 30 Nov - 6 Dec" (0.9 days old). Vintage money: **ACH - YURA - 231 - H1** (Slouchy Vintage, $691, ROAS 3.41,
  CPA 25.6, CTR 5.94%, action increase, prior week 1.20) and **ACH - ANT - BRUNO - 288 H4** (Slouchy Vintage, $235, ROAS 2.87, CPA 26.2,
  CTR 5.18%, keep). Neither RAW is in `clip_bank.json` or `pipeline/data/transcripts/`; the Ad Library page (read from the Higgsfield
  sandbox today) shows the Vintage long runners' copy (Susan "three reasons" 203 d; "Introducing the new Vintage Bag") but not the
  231 / 288 transcripts. So their WHY below is built from what the brief shows (high CTR = the opening earns the click; low CPA = the
  body sells) and from the Vintage creator ads we do have word for word (C9_V2 "I almost didn't buy this ... too flashy",
  Becky's testimony "it opens up and all my stuff fits ... you can carry it as a handbag or across", the "I'm 61 / Linda from work" long runner).
- Transcripts read for rhythm: c9_V2, vin_becky_testimony, raw94_H4, raw123_H4: short spoken sentences, one doubt, every feature the
  end of an annoyance, the deal last.
- docs/research/2026-12-converting-stories.md, PLAYBOOK 4r / 4s / 4t / 4u, RULEBOOK, strategist.md.
- Earlier Vintage batches (packet section 3): B058 used night_before / live_test / friend_advice; B054 gift_reveal / four_places; B051
  closers. 34 AI formats already used (incl. the Hobo sheet's letter_board, claw_machine, toy_village, snow_globe). Vintage has no
  reviews in reviews.json, so no `story` layout (it needs a verbatim review): all 12 statics are `ad`, all formats invented.

## Why the two winners win (and what a better version changes)
**231-H1 (ROAS 3.41, CTR 5.94%)**: a creator holding the slouchy Vintage, one person, one everyday reason; the click comes from a
moment the viewer recognizes, the sale comes from seeing the bag DO it (the snap, the strap) rather than hearing a spec list; the offer
sits at the end. Better version (P01, P03): keep "one person, one moment, the bag does the thing on camera", make the moment sharper
and seasonal (Christmas shopping with both hands full; the holiday dinner and the cold walk home), make the one promise the one the
footage proves best (snap: 223 moments; strap: 209), and tell it as a narrator's character story so no invented customer speaks.

**288-H4 (ROAS 2.87, CPA 26)**: the Vintage creator ads that convert all say the doubt out loud ("too flashy", "too small", "wasn't for
my age") and then answer it by opening the bag on camera ("it opens up and all of my stuff fits"). Better version (P02): one named
woman with that doubt ("too small for my day"), the answer shown with the inside / packing footage, each item ending an annoyance
(keys that sink), the identity turn (she keeps it), the deal as the payoff.

## The 3 video projects (one sentence a 12-year-old gets)
- **P01 Rose's free hand** (one_moment, lead ONE-HAND CLASP, improves 231-H1): "Rose's hands are always full when she shops for
  Christmas, and this bag snaps shut with just one of them."
- **P02 Maria's 'too small'** (myth_fact told as a character story, lead ROOM FOR EVERYTHING, improves 288-H4): "Maria thought the bag
  looked too small; then her phone, wallet and keys each got their own spot."
- **P03 Dinner, then the walk home** (invented `dinner_then_home`, a 'you' story, lead ADJUSTABLE STRAP, improves 231-H1's demo):
  "Carry it by hand at the holiday dinner, then let the strap out and wear it crossbody for the cold walk home."
Two of three are character stories (Rose, Maria). No presenter (owner: "no presenter"). No dates, no day-bound premise ("the holiday
dinner", "Christmas shopping" are seasons, not days). Offer + "Tap the link below." only in the last chapter.
AI scene clips the library can't show: P01 "arms full of presents" / shopping (a street scene of the real bag worn crossbody, woman
from behind, paper shopping bags in hand); P03 "the holiday dinner table" (the real bag by a set table) and "the cold walk home"
(night street from behind). Everything else is on big tags: snap, strap, handheld, home, worn, car, inside, packing, walking, street.

## The 3 image projects (4 variations each = 12 statics, all `ad`, all formats invented, the whole bag closed, 50% OFF the hero)
- **IP1 "One free hand is enough"** (ONE-HAND CLASP; moment / problem_fix): S01 frosted_car_window, S02 cookie_icing,
  S03 parcel_string_tag, S04 barista_cup.
- **IP2 "Keys never sink"** (ROOM FOR EVERYTHING; problem_fix / proof; items lie NEXT to the closed bag, never inside): S05
  fridge_magnets, S06 museum_placard, S07 label_maker_tape, S08 sidewalk_chalk.
- **IP3 "Dinner by hand, home crossbody"** (ADJUSTABLE STRAP ways + the gift): S09 coat_check_ticket, S10 place_card,
  S11 wax_seal_letter, S12 wreath_tag.
Stories: problem_fix 4, moment 2, proof 2, ways 2, gift 2 (none over 40%); features: clasp 4, room 4, strap 2 (none over a third).
Colors spread over Red, Black, Chocolate, Ginger Brown.

## Sheet mechanics and kept warnings
- In ideas.json each static carries `image_project` (IP1/IP2/IP3); its `project` field points at the video project that tells the
  same story (IP1 -> P01 clasp, IP2 -> P02 room, IP3 -> P03 strap), because the check requires an existing project id.
- `ideas.py check`: 0 problems, 3 warnings kept:
  - keep_winners (no value static): the owner asked for every static to be a designed AI ad in a format Libra never ran; a fixed
    value / colours layout would be a static an earlier batch ran (B054, B058 both had them) and plan refuses static repeats.
  - hook_third_person P02 H1 ("Maria was sure this bag was too small. Then she packed it."): deliberate, the doubt / confession hook of
    the converting Vintage ads, told about the named character; the other three P02 hooks talk to "you".
  - 12 AI statics of 12: as the owner asked (weekly batch, no credit cap, 3 candidates per static).

## Round 2 (cold reads 2026-12-08)
- Videos rewritten simpler: P01 hands-full moment is now a shopping street with bags in her left hand (AI clips xmas_shop_street,
  xmas_station_walk); P02 answers "too small" with the compartments (PLAYBOOK 1: Vintage = compartments) and the turn "her big bag held
  more, but it also hid more"; P03 drops the padding chapter, uses xmas_party_table / xmas_station_walk, ends "get one for yourself, or
  wrap one for your sister". The bag is named in chapter 1 of every body; every hook says handbag / bag; the % is said once.
- Chapters carry `ai_clip` where the library cannot show the scene.
- Statics: S02, S05, S07, S11 kept; S01 (coat_pin_badge), S06 (shadow_box_frame), S08 (doormat_print), S09 (shop_awning) are new
  formats; S03, S04, S10, S12 rewritten so the picture shows what the words claim (a cropped hand at the clasp, arms full, the strap
  being lengthened, Mom's place card). Check: 0 problems; warnings kept: keep_winners (no fixed value layout, owner asked for designed
  ads only) and 12 AI statics.

## Cold-read test (owner 2026-12-08: "the story should make sense for a person other than us looking at it")
Fresh agents got only the script text / the static's words + picture, read as a stranger on Facebook. Full notes: coldread/round1*.md, round2.md, round3.md.
- Round 1: all 3 scripts FAIL (P01 hands-full logic, P02 weak payoff + vague "spot", P03 vague strap / padding); statics 5 FAIL, 3 weak.
- Round 2 (strategist rewrite): P02, P03 PASS; P01 FAIL on one line ("the only one she has"); statics S02, S05, S06, S07 FAIL (the claim shown on another object).
- Round 3: P01, P02, P03 PASS (one P03 line clarified: "Your handbag sits closed"); S05, S06, S07 PASS; S02 fixed (offer on a tag on the bag's strap, words name the bag) -> PASS.
