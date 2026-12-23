# The Libra Cases ad rulebook

**Read this before writing any hook, script, static or ad copy.** It is the short, ranked version of everything the account's money,
the client and the media buyer have taught us (B001-B038, the creator winners, Halbert's *349 Great Headlines*). The machine half is
`pipeline/data/rulebook.json`; `pipeline/playbook_check.py` enforces it inside `ideas.py check`, `ad_copy.py` and `make_batch.py check`.
`docs/PLAYBOOK.md` keeps the history and the how-it-was-built detail; when the two disagree, this file and the JSON win.

Read order every batch: `CLAUDE.md` (the process) → this file (the craft) → `$OUT/strategy_packet.md` (the product's facts, its
footage, its past batches, last weeks' Meta numbers, and this rulebook again as data).

---

## 1. What we are trying to hit

| Metric (Meta) | Good | Floor | Why |
|---|---|---|---|
| **Hook rate** = 3-s video plays / impressions | **40-50%** | 25% | Julian 2026-11-05: "45% would be amazing, 40 to 50% crazy good"; ours 44% on average (Oct 6 - Nov 4) |
| Hold rate = ThruPlays / impressions | 10-15% | 5% | Julian: "of 1,000 people that saw the ad, 12% watched the entire ad" |
| ROAS | **2.1** (scale at 2.5) | 1.8 | Julian: "ideal 2.1 or above; 2.5 we can increase budgets"; our first batches 2.57, B016-B029 1.67 |
| CPA (cost per purchase) | **≤ 30 AUD** | 40 | Julian: "cost per result around 30 max" (the account reports in AUD) |
| CTR (link) | 5% | 2% | creator winners run 4.7-10.5% |
| CPM | not a creative KPI | - | Q4 lifts it (Vintage ~90-100 AUD, Hobo ~46-78); only a very high CPM hints Meta dislikes a claim |

The hook rate is decided in the first three seconds by three things together: **the spoken hook, the first picture, the on-screen
label.** All three must say the same concrete thing.

## 2. The non-negotiables (hard: the check stops the batch)

1. **Only true claims.** Every property word must be in the product's facts (packet section 1). The claim words that need a fact
   (RFID, lockable, cut-resistant, lightweight, "fits a laptop", vegan, genuine leather, handmade, lifetime, a 2-year warranty, free
   returns) are refused when the product's facts don't say them. "Waterproof" is never true (water-resistant).
2. **No invented proof.** No "everyone is talking about it", "thousands of women", "best-selling", "#1"; no named person's story in
   the brand voice ("Sarah carried hers through Rome"); verbatim reviews only, and only on statics.
3. **No invented urgency.** No "selling out", "only 3 left", "while stocks last", "hurry", "before it's gone". The dated campaign words
   ("last chance" from 20 Nov, "ends tonight" on 30 Nov) follow `campaign.json`.
4. **'You' form.** The narrator and the presenter talk to the viewer; never "I bought / I love / my bag".
5. **Meta's personal-attributes rule.** Never assert who the viewer is: no age ("women your age", "over 50"), no crime that happened
   to them ("if you've been pickpocketed"), no condition. Never health, drugs, politics, religion, blood (compliance.py).
6. **No price figures** in hooks, statics, headlines: the % only (prices changed twice in October and six statics went stale).
7. **The footage shows what the words say** (section 5). Never a stand-in.
8. **Counts are delivered.** A hook that says "three reasons" has three numbered chapters.

## 3. Hooks: the first three seconds

**Shape:** 4-14 words, ideally 12 or fewer (about 3 s spoken). Names something the picture can show (keys, the zip, the back pocket, a
packed train, a crowd, coffee in one hand) or a number. Opens on a different picture of the bag *doing something* than the other three
hooks (a hand at the zip, the bag worn), never on the bag just sitting there. Never the first four words of a hook from the product's
last 8 batches (Meta groups ads with one look and story as one ad: B030-B034 opened 14 hooks with "Black Friday prices are live now").

**Human hooks first (section 3b):** take a project's hooks from `data/hook_library.json` and its opening scenes from
`data/scene_openers.json`, then check them against these formulas. The formulas are shapes the check recognises (three or more
different ones per project; it warns when a hook follows none, and refuses it when it also names nothing to see), never a template to
fill: a hook that reads like a headline formula is the AI copy the owner rejected on 2026-12-23.

| Formula | Halbert's original | Our bag version |
|---|---|---|
| How to ... | "How To Make A Fortune Today Starting From Scratch" | "How to carry your cards through a crowd without checking your bag." |
| A question only the target says yes to | "Are You Ever Tongue-Tied At A Party?" | "Still digging for your keys at the front door?" |
| A number of specific things | "7 Ways To Collect Your Unpaid Bills" | "Four reasons not to buy this." (368-H3, ROAS 2.86; four numbered chapters) |
| The costly mistake | "The 5 Most Costly Mistakes In Business" | "The mistake that leaves your phone at the bottom of your bag." |
| A warning / before you buy | "Using A Lawyer May Be Dangerous To Your Wealth" + winners 158-H2, 190-H3, 198-H1/H5 | "Whatever you do, don't show your daughter this bag." (the winners' warnings carry a person and a reason: "Before you buy one of my bags, I need to warn you about something.", never "Before you X, look at this one") · closers: "Once this is gone, it's gone." "Don't pay full price for a handbag this month." |
| Contrast | "Don't Try This With Any Other Copier" + our winner B017 | "Your old bag eats your keys. This one has a zip for them." (never "Unlike most ...") |
| Look / see / listen (a demo said like a person) | "Throw Away Your Oars!" | "Listen to that zip." (never "Watch ...": banned in hooks 2026-12-23) |
| A specific moment | "Suppose This Happened On Your Wedding Day!" | "Packed train, both hands on the rail. Where's your phone?" |
| News: at last / finally / new | "At Last ..." | "At last, a soft bag that zips all the way shut." |
| The real reason | "The Truth About Getting Rich" | "The real reason your keys sink is one big open bag." (never "The truth about" / "what nobody tells you": banned) |
| Imagine / what if | "Imagine Working Until 4 A.M. - And Loving It" | "What if your keys had their own place in your bag?" |
| If you can X, you can Y | "If You Can Lick A Stamp - You Can Lick Your Weight Problem" | "If you can snap a clasp, you can close this bag one-handed." |
| Who else | "For The Woman Who Is Older Than She Looks" | "Who else has a bag that eats their keys?" ("To the woman who ..." is warned: a dedication, not a moment) |
| The hidden one (literal features only) | "Profits That Lie Hidden In Your Farm" | "The pocket nobody behind you can reach." |
| The offer as news (one hook a project at most) | "Take Any 3 Of These ... For Only $8.95" | "Three bags for the price of one this Black Friday." |

**Attention words that fit the brand:** at last, finally, new, now, imagine, buyer's guide, test drive, show
me, timely, just in time, savvy, insider, spotlight, revisited, word of mouth, measure up, stash, heritage, upscale, affordable.
**What we never take from Halbert:** his health, weight, income, "miracle", "secret to", "guaranteed", "amazing" headlines: they break
Meta's rules and our compliance, and read as hype. We borrow his *shapes*, never his claims.

**Banned openers and filler:** "Meet the / Introducing / Say hello to / Check out ...", a line that only names the bag ("The everyday
hobo."), "game changer", "must-have", "obsessed", "you won't believe", "you need this", "elevate your", "look no further". Soft
(warned): amazing, incredible, stunning, perfect, ultimate.

The hook's `type` must fit its words: a `question` ends with "?", a `price` hook says the offer.

## 3b. Human hooks (owner 2026-12-23)

*"The hooks we're providing are not human-like ... very Claude kind of hooks that won't interest people. The best hook you ever did: a
woman walking, a guy bumps into her, she gets scared, then Susan comes. Hook, then value."* What wins in this account is a person and a
moment: "The worst mistake of my life was showing my daughter this bag." (290-H5, A$27.8k in 14 days), "I love your mom's bags, but can
you ask her to lower the price?" (147-H1), "I genuinely regret buying this bag." (172-H4).

1. **Scene first, then the line.** The first 1.5-3 s show a small real moment (someone bumps into her on the street, the bag dropped on
   a car seat, keys going into the side zip at the door); then ONE short line a person would say or text (a reaction, a confession, an
   overheard line); then the value. The picture and the line are one beat: the line reacts to what the viewer just saw.
2. **Take them from the library first.** `pipeline/data/hook_library.json` (96 hooks: the winners' real openings verbatim, then the
   customers' own words, then new lines in that voice; each with its pattern, source, products, the opening picture in footage tags and
   its voice) and `pipeline/data/scene_openers.json` (21 scenes the library shows with 5+ clips per product, each with 3 lines of at most
   8 words; the winner multiplier's opener versions use them as is). A line in `hook_library.json` with `"voice": "creator"` is first
   person: only a real person who used the bag says it (the winner RAW as is, or a real creator's brief), never our AI voice or the
   presenter. `"voice": "any"` lines are true for anyone. `use` says where a line goes (story, closer, label, static, raw, brief).
3. **Writing a new one:** say it out loud as a voice note to a friend. Short (most under 10 words), specific (keys, the car seat, the
   checkout, your daughter), a little messy ("Okay,", "Wait,", "Hold on,"), a reaction or a confession or an overheard line, contractions.
   A question only when a real person would ask it ("Mom, where did you get that bag?"), never a quiz the ad answers itself. Then check
   it: would anyone say this in a kitchen? If it sounds like a headline, rewrite it. Add a good new one to `hook_library.json` (source
   "new") so the next batch has it.
4. **Banned in hooks** (`rulebook.json`, hard unless marked): "Watch ..." · "Unlike ..." · "The truth about" / "what nobody tells you" /
   "the secret to" · rhetorical openers ("Think ...?", "Thought ...?", "Ever wonder", "Did you know", "Would you guess", "Know someone")
   · "Before you / If you X, look at / check / hold / hear this one" · "Here's why / how / what ..." · a colon or a semicolon (lists and
   triads with a colon: "Car, cafe, shops, home: one bag") · "Discover / Say goodbye to / Ready to / Picture this / Stop scrolling" ·
   "not just a bag" · "Whether you're ...". Warned (soft): effortless, seamless, elevated, sleek, versatile, "everyday companion", "you
   deserve", "you'll ever need", three stacked fragments ("One snap. Shut. Done."), "To the woman who ...", "Designed for ...".
5. **The rules that stay:** only the packet's true facts (PLAYBOOK section 1), no health words, US English, no dates, no price in a story
   hook, our AI voice and the presenter never say "I bought / my bag" (a real creator's own words stay as said).

## 4. Scripts: one story, shown not told

What the money says (docs/research/2026-11-all-time-best-ad.md):
- **Contrast beats lists.** "An ordinary bag vs this one" is our only AI winner (ROAS 2.97). The engine's "n things" lists lose (1.69-2.21).
- **One idea, at most three features**, a different lead feature per project, a structure from `data/story_structures.json` (or a new one), never the product's last batch's.
- **Open a loop in sentence one** (a warning, a question, a doubt said out loud), close it in the body.
- **Say the doubt out loud**, then answer it ("a secure bag doesn't have to look tactical").
- **A person beats a faceless voiceover**: the bag worn in two chapters, the presenter in about half the projects (section 6).
- 55-80 s, 185-215 wpm, the price only in the last chapter, ending "Tap the link below."
- Every chapter names the picture it needs (`show` tags) **from the tags the packet says the footage has** (4+ good moments).

**Closers** (`"format": "closer"`, 25-35 s, docs/PLAYBOOK.md 4i): the offer video of the account's biggest ad (190-H3, $19.9k: all ten openings of 190 and 198 are warnings). They open on a warning or the offer, say how to get it and the sale's real end date, and obey every hook rule above (concrete or on a formula, no price figures in a hook, no urgency the campaign does not date). They never count toward the presenter quota.

## 5. The footage must show what the words say (the blocker)

Julian 2026-10-21 ("the snap close showed the strap"), owner 2026-11-05 ("it should not happen"). Three gates, all automatic:

1. **Plan** (`ideas.check`): a chapter whose words name a feature (the clasp, a zip, the back pocket, the inside, the strap, a lock, the
   pouch, the tie) that the product's labelled footage has fewer than 4 good moments of is **refused**. Rewrite the line around what the
   footage shows (packet section 2). Shot picking (`ugc_board.choose`) only takes labelled moments that show what the phrase names.
2. **Render** (`storyboard.plan_block`): the real voice groups the words differently from the plan's estimate, so before each shot is
   cut the words under it are checked against the picture; a pick that shows none of them swaps with a later pick or a spare that does.
3. **After render** (`make_batch.footage_match`): every shot of the finished video is checked against the caption words over it
   (`_<name>_longform.json`). A shot still showing none of what is said is **`shot mismatch`: hard, the version is not uploaded**;
   `qa/<id>_footage.json` lists each shot. A shot from an unlabelled source (a photo, an AI clip, a new product's clip) under such words
   is listed as `footage unverified` (look at it on the contact sheet). Fix: the shot in the spec, `render --only` that version.

What counts as "shows it": the labelled frame's tags (`clip_index.json` moments within 2 s of the shot) contain one of the line's wants,
or a near equivalent (`shotmatch.ALSO`: the compartments ~ the inner pocket; a lock ~ the zip; the strap ~ the bag worn). Lines about a
mood, a place or the offer are not judged.

## 5b. What the money says so far (Oct 6 - Nov 4, AUD; `docs/reviews/2026-10-06.md`)

- **Our best ads are simple real-photo statics** from the first batches: `S09_pick_your_colour` ROAS 2.93 (76 purchases, CPA 30),
  `S07_set3_value` 2.57 (70), `S18_selling_fast` 2.84 (31), B017 `S04_native` "Yes, the zip locks." 2.46 (21). Every batch of 6+ statics
  keeps a **colours** and a **value** static next to the new formats (`keep_winners`).
- **Videos hook well but convert worse:** 44% hook rate, ROAS 1.45, CPA 56. The body and the close are the lever, not the opening.
- **Question hooks beat offer hooks:** 52% hook rate / ROAS 2.45 against 43% / 1.39 for hooks that open on the sale.

## 6. The presenter: more of it

Owner 2026-11-05: "the presenter UGC videos are good, we need to make more of that." Default (`rulebook.json presenter.per_batch`):
2 projects → 1 presenter, 3-4 → 2, 5 → 3 (about 225 credits each; the 1000-credit presenter cap holds 3-4). The request's own number
(`"presenter_count"` in the sheet) or "no presenter" (`"no_presenter"`) wins. She is a host, never a customer: 'you' form, no
invented use or result; soft natural phone-photo skin (never "pores / fine lines / unretouched"). Give her the story beats that need a
face (`cam: full`), and cut footage in where a line describes something the hands do.

Julian 2026-11-05 on B028 P02 (Vintage; good metrics, weak hook at 32-33%):
- **No sale in her hooks** (the check refuses it): a UGC host "has to look less aggressive"; the moment first, the sale at the end.
- **No label over her hook**: she says it and the caption shows it ("keep either this one or this one, not both").
- **The footage comes ON the words**: a phrase that names something to see (coffee, the crossbody, phone and keys inside) cuts to that
  clip while she says it, never after (`make_batch.ugc_board.on_cam`: a phrase naming a feature is footage; picks anchored on their first word).
- **No dead pauses**: `presenter.py gate` notes a pause over 0.6 s and fails a take with one over 1 s (remake it once).

## 7. Statics

**Fewer, better:** a batch with no numbers makes **12 statics** (Julian 2026-11-05: "better 12 very good ads instead of 25 average").
Julian's review of B036-B038 (`rulebook.json statics.art`, printed in every packet):
- The bag big and centred, no empty space; words never over the bag or its strap.
- **The offer once and big**, never again in the headline (the check refuses a second %).
- **A catchy benefit headline, never a feature name** ("hidden pocket doesn't say much"; "Looks expensive, works three ways" is better).
  The check refuses a headline that is only feature words or a list of them.
- Post-it statics: a real-looking note and aggressive words. No review card on story statics (only the quote look).
- **Us vs them shows them**: an ordinary tote, grey, a bit green and low quality (`brand_statics.them_half`), ours in rich colour.
- Show the bag, not only the free pouch. The 3-Piece Set is 60% off, never 50%. Shop-window decals sit on the glass.

Every static shows the offer (the % as a hero element) **and** tells a story: one 3-8 word line that says why to buy, over the picture
of that moment. About a third `story` (hook + moment + one promise + a verbatim review with stars + the % sticker + gift + brand mark),
about half AI `ad` formats (each once a batch, at least one new format), the rest real. No faces, no price figures, no fake buttons.

## 8. Ad copy

Say **"free shipping"**, never "free US shipping" (we target the US, UK and Australia; UK ships free too: Julian 2026-11-05).
Primary text 1: two lines, ≤125 characters, a hook that obeys section 3 + the product with its offer. Headlines ≤40, description ≤30, no
em dashes, ≤2 emojis, no prices, no urgency the campaign does not confirm. The template lines that break a rule are skipped by
`ad_copy.py` itself; a hand edit is judged by `make_batch.py check --out $OUT` (compliance + this rulebook).

## 9. The weekly review loop (how this rulebook changes)

The weekly call with Julian: same time every week, **15:00 Italy / 19:30 IST**. He reviews the ads that got spend (not every ad), and
both sides look at a batch before launch (tracker Status `🔍 Review` → `✅ Ready`). He tests in CBO now (Meta spreads the budget).

After each weekly performance meeting (20 minutes, `pipeline/weekly_review.py`; the Ads Manager export: Ads level, the
`Weekly review` columns incl. **3-second video plays, ThruPlays and Purchases conversion value**, CSV):

```
python3 pipeline/weekly_review.py ingest <Ads Manager export, Ads level>.csv --week <Monday>
python3 pipeline/weekly_review.py report --week <Monday>          # docs/reviews/<Monday>.md: every ad vs the targets, best/worst hooks,
                                                                   # hook rate by formula / structure / batch / H1-H4, suggested changes
python3 pipeline/weekly_review.py add win  "<what worked>"  --evidence "<ads, numbers>"
python3 pipeline/weekly_review.py add lose "<what lost>"    --evidence "<ads, numbers>"
python3 pipeline/weekly_review.py add ban  "<phrase>" --why "<who, why>" [--level soft] [--where hook|statics|copy]
python3 pipeline/weekly_review.py set kpi.hook_rate.good 0.42 --why "<meeting>"
python3 pipeline/weekly_review.py set presenter.per_batch.5 4 --why "<meeting>"
```

Every change gets a dated line in `rulebook.json` → `changelog`; the next strategy packet prints the last weeks' best and worst hooks and
the newest changes, and the checker enforces new bans at once. Commit `pipeline/data/rulebook.json`, `pipeline/data/performance.json`
and `docs/reviews/`. Anyone can also edit `rulebook.json` by hand (every rule has `level` hard/soft and `why`); `python3
pipeline/tests/test_playbook.py` checks it still reads.

## 10. Changelog

- 2026-11-05: rulebook created (owner): Halbert hook formulas, banned phrases and claim words from B001-B038, hook rate target 40-45%,
  the three-gate footage blocker, presenter in about half the projects, the weekly review loop.
- 2026-11-05 (Julian's call + the Oct 6 - Nov 4 export): KPIs (hook 40-50%, hold 10-15%, ROAS 2.1 / 2.5, CPA 30 AUD), 12 statics a
  batch, presenter rules (no sale hook, no label, footage on the words, no pauses), statics rules (offer once, benefit headlines, no
  review card, us vs them, the bag big), "free shipping", keep the colours + value winners in every batch.
- 2026-11-09 (the 30-day winners check): the warning formula takes the proven closer openers of 190/198; closers (25-35 s offer videos) live next to the 55-80 s stories and never count toward the presenter quota.
- 2026-12-23 (owner: "the hooks are not human-like ... very Claude kind of hooks"): section 3b Human hooks; `data/hook_library.json`
  (96 hooks) and `data/scene_openers.json` (21 library scenes) come first; 16 hook bans (Watch, Unlike, The truth about, rhetorical
  openers, "Before you X, look at this one", Here's why, colons, AI openers, not just a bag, Whether you; soft: AI vocabulary, you
  deserve, you'll ever need, stacked fragments, To the woman who, Designed for); the win rule "scene first, then the line"; the formula
  examples rewritten in a person's voice.
