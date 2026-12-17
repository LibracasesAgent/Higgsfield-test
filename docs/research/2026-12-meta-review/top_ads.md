# Libra Cases: what the top Meta ads say and show (pulled 2026-12-17, read-only)

Source: Meta Marketing API via Higgsfield meta_ads_read (meta_ads.list, meta_creatives.get/list full, meta_media.images / video_thumbnails). Nothing in Meta was changed.
Files: `/tmp/claude-0/s/462442870652/scratchpad/research/ads/<ad_id>.*` (`.mp4` video, `_transcript.txt` faster-whisper small, `_sheet.jpg` 8 evenly spaced frames, `_open.jpg` frames at 0.2 / 1 / 2 / 3 s, `.jpg` statics).
[I] = my inference, not verified.

## Source caveats
- **YURA-142-H1 (120246176795280741)**: Meta gives no video file (creative's video has no `source`; Page post read refused: missing `pages_read_engagement`; not in Drive). Only creative metadata + 13 full-size (1080x1920) Meta-generated thumbnails, tiled in `120246176795280741_thumbs.jpg`. No primary text in the creative (it is a promoted Page post; text not readable). No transcript.
- **YEVH-123-H4 (120245743165980741)** and **YRK-86(2) (120238596570090741)**: Meta gives no video file and no text (promoted Page posts; YRK sits on a different Page). The `.mp4` files are the winner RAWs from Drive (`clip_bank.json` raw123_H4, 81.3 s = the ad's 81.28 s; raw86_2, 105 s). The live YRK ad may be a cut of the RAW [I]. RAWs have no burned captions; the live ads may have them [I].
- All other videos are the exact files Meta serves (720p).
- Statics DEC08_1 (120236434547610741): no primary text readable (promoted post). US-Flexible: dynamic creative (5 bodies / 5 titles / 5 descriptions).
- No performance numbers were pulled here; ranks are from the brief.

---

## VIDEOS

### 1. ACH - YURA - 142 - H1 - Copy (120246176795280741), 21% of spend
- Format: 9:16 video, 49.3 s. Creative name/headline: "The Most Organized Bag Yet." CTA Shop Now. Primary text: not readable.
- Transcript: not available. Captions visible in thumbnails (order not known): "This is the most organized bag" / "so I never worry about pickpockets" / "more expensive than it is" / "that keep my daily essentials organized" / "comes with a free matching wallet" / "who's been making these bags for 31 years" / "jeans" / "and this is literally the most perfect thing ever" / "so every hobo bag is **50% off** right now" (50% off in red) / "this hobo bag is just stunning to look at".
- Who speaks: [I] first-person creator voiceover ("I never worry..."); no face shown in any thumbnail.
- First 3 s [I, from the preferred thumbnail + repeats]: hands opening the zip of a brown hobo bag on a white fluffy chair; caption "This is the most organized bag" (bold, black on white box, top-centre).
- Beats [I]: organized claim -> pickpocket problem (B&W subway crowd, red X over a woman's back bag) -> looks more expensive than it is (hands on leather) -> compartments (pen into inner pocket) -> free matching wallet -> Susan 31 years (tool on leather edge, close-up) -> styling (worn with jeans, striped top, outdoors; hanging in car) -> 50% off (black + brown bags) -> "stunning".
- Offer: 50% off every hobo bag + free matching wallet; Susan's 31 years.
- Style: phone-shot real-footage UGC, product-and-hands only, warm home light, white-box captions with one red keyword.

### 2. ACH - Viktor - 290 - H5 (120247773468180741), current #1 (7 days)
- 134.1 s. Headline "The Bag Your Daughter Won't Give Back." Primary text: "Your daughter will say it's too young for you. Then she'll borrow it and never give it back. Inside, divided compartments keep your keys away from your phone, and if a lipstick leaks, it ruins one pocket, not the whole bag. The zip top closes everything... a hidden pocket on the back sits flat against your body... The strap adjusts in seconds, from handbag to shoulder bag to crossbody. Susan is closing her workshop after 31 years, so her last bags are 50% off right now, with a free pouch wallet and free shipping. Get one for you, and one for her." Link: luxury-hobo-handbag-special-gift-1.
- Transcript: see `120247773468180741_transcript.txt` (full). Key lines: "The worst mistake of my life was showing my daughter this bag. She hasn't given it back. She thinks it's too young for me. Sweetheart, I've been dressing myself for 60 years..." -> "I don't need a giant logo or a price tag worth three months' pay. I got this one at 50% off, which normally makes me suspicious. But this time, the reason is a sad one. I'll get to it." -> problems (lipstick, keys scratch phone, wallet at bottom, "walking ATM for brands") -> Susan, 31 years -> divided compartments, zip, hidden back pocket ("after her sister was robbed on a trip"), strap 3 ways, daughter wore it crossbody to a concert -> "Here's the sad part and why it's 50% off. Susan's hands are giving out..." -> "So I ordered my daughter her own. 50% off with a free pouch wallet and a 30-day money-back guarantee... It was never too young for me. Take my advice. Order at the link below."
- Who speaks: first-person voice of a ~60-year-old mother character. Visuals look **AI-generated cinematic scenes** [I: very clean light, consistent actors] with on-screen actors (mother, daughter, Susan in a workshop, market pickpocket scene).
- First 3 s: living room; mother (green sweater) wearing the brown hobo, daughter on the sofa reacting open-mouthed; caption "The worst mistake / of my life / was showing my daughter".
- Beats: confession hook (mistake) -> family conflict (age objection) -> "half price is suspicious, sad reason, I'll get to it" (open loop) -> old-bag pains -> discovery of Susan -> features each shown in a scene (inside pockets, market theft scene for back pocket) -> pay-off of open loop (closing workshop) -> offer + gift + guarantee -> callback ending ("never too young").
- Offer: 50% off, free pouch wallet, 30-day money-back (VO); copy adds free shipping. Framed as a by-product of the sad story, not a sale.
- Style: story-driven mini drama, 9:16, small white-box captions mid-lower frame, red "50% OFF" keyword, many scene changes.

### 3. ACH - VIK - 237 - H2 (120247139084850741)
- 46.0 s. Headline "Your Dream Bag, at Half Price." Primary text: "Been waiting for the right price on this bag? This is it. Every Luxury Hobo Bag is 50% off right now, and every one comes with a free matching wallet in the same quality leather. That's the bag and the wallet for half the price of just the bag. Leather that only gets more beautiful... Divided compartments... A hidden back pocket that keeps your cash and cards safe in any crowd. Handmade by Susan, who's closing her workshop for good, so this is the final collection. Don't miss it twice."
- Transcript (full): "Is it too late to get this bag at the sale price? Today's your lucky day, because tonight is the final night of the sale. Every luxury hobo bag is 50% off, and that's not all. Every single one comes with a free matching wallet, the same quality leather as the bag. So you're getting the bag and the wallet for half the price of just the bag. And do I really need to tell you what you're getting? Quality leather that only gets more beautiful the longer you carry it. Divided compartments so you're never digging for your keys. The hidden back pocket that keeps your cash and cards safe in any crowd. It's handmade by a woman named Susan, who's closing her workshop for good. So this is the final collection. Once tonight is over, this price is gone. And once these bags sell out, they're gone forever. So don't miss it twice. Grab yours before midnight. Link's below."
- Who speaks: female voiceover; several women wear the bag on camera (real UGC footage, some faces visible), one shot of "Susan" with the bag in a leather workshop.
- First 3 s: unboxing in a kitchen (hands on brown hobo in a gift box with tissue), top banner "‼️ Luxury Hobo Bag 50% OFF ‼️" (white + red text on black pill); VO asks the question. At ~3 s cut to a woman walking outdoors wearing the bag, caption "Today's your lucky day".
- Beats: price-objection question -> last night of sale -> 50% + free wallet ("bag + wallet for half the price of the bag") -> 3 features fast -> Susan/closing -> double urgency (price tonight, stock forever) -> CTA.
- Style: UGC b-roll montage, sunny outdoor + home, white-box captions, red "50%OFF".

### 4. C135_V03 (120246949723960741), Vintage Bag
- 102.1 s. Headline "I Decide What I'm Too Old For." Primary text (first person): "I'm 61, and I decided this bag wasn't for my age. I've rarely been so wrong. I got it in Desert Orange for the fall, at half price, which normally makes me suspicious... divided sections... lipstick leaks, it ruins one pocket... I feel more confident walking out with it. The sad part: Susan, who's made these by hand for 31 years, is closing her workshop because of her hands. So everything is half price. This really is the last collection." Link: libra-vintage-bag.
- Transcript (full in file): "Too flashy for me. I've said that to myself for years. Then I realized it isn't me saying it. It's Linda from work, still in my head after all this time. This bag is definitely not too much for me, not for a woman who actually has taste..." then the same skeleton as #2 (logo / three months' pay, Desert Orange at half price, suspicious, sad reason, problems, "cash machine for brands", Susan 31 years, divided sections, leather, "I feel more confident", sad part, leather and fittings ordered long ago, Susan isn't placing new orders, "Take my advice, order at the link below").
- Who speaks: first-person female voiceover (older woman persona); footage is hands + bag, a few women wearing it, faces sometimes visible.
- First 3 s: POV hands holding the orange Vintage Bag over a counter, caption "too flashy for me" (small white box, centre); cross-dissolve to a hand on the orange strap ("I've said that to myself"), then double-exposure transition ("then I realized it").
- Beats: self-doubt hook (internal critic) -> reframe (taste vs logo) -> half price is suspicious, sad reason (open loop) -> pains -> Susan -> features -> confidence -> pay-off + scarcity -> advice CTA.
- Style: lo-fi UGC, cross-dissolves, emoji stickers (eye-roll, heart-eyes), small captions. Offer mentioned in VO only ("half price"), no % card visible in the sheet.

### 5. ACH - SVIT - 190 - H3 (120246684891650741)
- 27.5 s. Headline "Last Day. Then the Link Goes Dead." Primary text: "This is your final warning. Today is the last day... Click the link, add it to your cart, and go all the way to checkout. That's where you'll see the 50% off applied automatically, plus a free matching wallet... this is Susan's closing sale. Once she shuts the workshop, this link goes dead..."
- Transcript (full): "Once this is gone, I promise you it's gone, because today is the absolute last day to grab the luxury hobo bag at this insane price. Here's the secret. Click the link below, add it to your cart, and go all the way to checkout. That's where you'll see the 50% off applied automatically, plus a free matching wallet added to your order. But this is Susan's closing sale. Once she shuts the workshop, this link goes dead and these bags are gone for good. So don't wait. Grab your handmade bag now before it's gone forever."
- Who speaks: female voiceover; no face (one woman shown from the nose down).
- First 3 s: black hobo lifted off a wooden bench against a white wall; red top text "‼️ THIS DEAL WON'T LAST ‼️"; captions "Once this is gone" / "I promise you it's gone".
- Beats: scarcity hook -> "here's the secret" how-to-buy (discount at checkout) -> wallet -> Susan closing -> link dies -> CTA. No features at all.
- Style: black bag, product + hands, desk/table flat shots, white-box captions.

### 6. ACH-YEVH-123-H4 - Copy (120245743165980741) [RAW from Drive]
- 81.3 s. Creative name "103 Left. 50% Off. This Really Is the End." (headline/primary text not readable).
- Transcript (full): "Hi, I'm Susan, and this is the biggest discount I've ever offered in 31 years. As you may already know, my arthritis has forced me to close my workshop after three decades of making these bags by hand. And instead of letting my remaining bags sit in boxes collecting dust, I'd rather see them carried by real women who will actually use them. Which is why I'm offering 50% off every single one of them, plus a free matching wallet with every order. These last few luxury hobo bags are made to the same standards I've upheld for 31 years. The highest quality leather that ages beautifully. Hand stitched seams with 3.5mm spacing. Solid brass hardware. A hidden back pocket I designed after my own sister was robbed. Divided compartments. An adjustable strap you can wear three different ways. Nothing about the quality has changed. Just the price... once my remaining bags are gone, that's it. There's no next batch and no one is taking over my workshop. As sad as it may sound, this really is the end. So if you've been waiting for the right bag, if you're tired of ones that fall apart in six months... Check the link below and get your luxury hobo bag at 50% off... Thank you to everyone who's been supporting my work for the past 31 years."
- Who speaks: "Susan" on camera, talking head to camera in an apron in a bag workshop (shelves of bags) [I: looks like an AI avatar or actor]. Cut-aways: other creators holding the bag, B&W "bad bag" shots with red X, torn seams, a woman with a red hobo on city steps.
- First 3 s: Susan, close medium shot, speaking "Hi, I'm Susan, and this is the biggest discount..." (founder intro + offer in one line).
- Beats: founder intro + biggest discount -> why (arthritis, closing) -> generosity framing ("rather see them carried by real women") -> offer -> spec list (3.5 mm stitching, brass, back pocket + sister story) -> "nothing changed, just the price" -> finality -> pain callout -> CTA -> thank-you.
- Style: founder talking head + b-roll, problem shots desaturated with red X. (Note: the arthritis line is a health-adjacent story our rulebook flags.)

### 7. ACH-YRK-86(2) - Copy (120238596570090741) [RAW from Drive], low hook rate, high ROAS
- RAW 105.2 s (live ad length unknown; the bank's edit cuts it to ~87 s [I]). Creative name "50% OFF + Free Pouch Wallet"; text not readable (other Page).
- Transcript (full in file): "My mom has made luxury bags by hand for 31 years. I grew up falling asleep to the sound of her stitching in the workshop... When I was 20, she made me my first luxury hobo bag. I'm 36 now. Still carrying the same bag, still looks perfect... after 16 years. But now, mom can barely hold her tools anymore. The arthritis in her hands... Her doctor told her she has to stop... So she's closing the workshop after 31 years and I'm watching my childhood disappear with it... She's doing one final sale. Everything is 50% off with a free matching wallet. These are the last bags she'll ever make with her own hands. Quality leather that gets better with age, hidden back pocket for security, organized compartments..., adjustable strap... Once they sell out, that's it... This is your last chance to own a piece of that dedication. Shop now before it's too late."
- Who speaks: the daughter as narrator (VO + on camera as a talking head later: woman with long hair at a table with a parcel); emotional scenes of the mother stitching. [I: the people look AI-generated.]
- First 3 s: a brown hobo hanging in a car window in sunlight (no person, no text in the RAW); VO "My mom has made luxury bags by hand for 31 years."
- Beats: heritage story (childhood, 31 years) -> proof of durability (16-year-old bag) -> tragedy (arthritis) -> loss (childhood disappearing) -> final sale offer -> 4 features -> finality CTA. Offer arrives at ~72 s.
- Why low hook rate [I]: quiet product-only opener, slow sentimental first 10 s, no offer or problem up front. Why high ROAS [I]: those who stay get a long, credible emotional story + durability proof.

### 8. ACH - YAR - 113 - H2 (120245263970340741), low hook rate, high ROAS
- 16.1 s. Headline "Ends Tonight. 50% Off." Primary text: "The sale everyone's been waiting for ends tonight. 50% off the Luxury Hobo Bag, plus a free matching wallet. These deals don't come around often... Don't wait until it's too late."
- Transcript (full): "This crazy deal ends tonight. This type of sale doesn't come around often, so if you don't act quickly, it will be gone before you know it. These are the last few hours. You're going to regret not taking advantage, so tap on the shopping cart and buy right now."
- Who speaks: female voiceover; no person on camera (hands only).
- First 3 s and whole video: one continuous shot, black and brown hobo held up against a white panelled wall, hand swapping them; fixed banner top-third "⚠️ 50% OFF + FREE Wallet ⚠️ / Ends Tonight" (black text on white, "Ends Tonight" white on red). No captions.
- Beats: deadline -> rarity -> last hours -> regret -> tap. Zero features.
- Style: bare product + offer banner, pure urgency. [I: works on warm/retargeted buyers who already know the bag.]

### 9. ACH-SAN-ANKIT-339-H5 (120248062340370741), highest hook rate
- 79.8 s. Headline "Don't Pay Full Price. It's 50% Off." Primary text: "Before you buy a bag at full price, check for a sale. The Libra Hobo is 50% off right now. It has divided compartments..., a hidden back pocket..., a strap you can wear three ways. And it looks like a designer bag, minus the logo. Plus a free pouch wallet and a 30-day money-back guarantee."
- Transcript (full): "If you're about to buy a new handbag, don't make the mistake I just made because I just bought this Libra hobo bag and now I have to return it. And it's not because of the buttery soft leather that resists scratches and water, unlike most bags that start looking beat up and crusty after a few months or even because it has divided compartments inside so you're not digging around like a raccoon every time you need your keys or wallet. It's not because of the hidden back pocket that sits flat against your body when you wear it cross body... It's not even because the strap switches from handbag to shoulder bag to cross body in seconds... Jeans, dresses, blazers, done. And it's definitely not because it looks like a designer bag without a flashy logo on it. It's not because it's rated 4.9 out of five from over 4,500 reviews. I'm actually returning mine because I bought it at full price. Good thing they have a 30 day money back guarantee but right now they're running an insane sale. 50% off plus a free pouch wallet for cards and cash worth almost $25 thrown in with every order. So it's really two gifts in one box and they're almost out of stock. So if you want one at that price, I put the link below."
- Who speaks: first-person female voiceover (buyer persona).
- First 3 s: a real-looking phone clip at a restaurant patio: a man pulls a tan bag from a chair while a woman with a drink talks (pattern interrupt, faces visible); top banner "😡 RETURNING 😡 MY HANDBAG" (red on black); caption "if you're about to buy a new handbag" -> "don't make the mistake I just made".
- Beats: warning hook + "returning it" curiosity -> reverse-psychology list ("it's not because...") that delivers 5 features + social proof (4.9 / 4,500 reviews) -> twist (bought at full price) -> guarantee -> sale 50% + wallet worth ~$25 -> "two gifts" -> low stock -> CTA.
- Style: UGC b-roll from many sources (brown, burgundy, black, beige-strap bags [I: some may be other models]), white rounded captions with red keywords ("4,500 reviews", "50% off").

---

## STATICS

### 10. "5" (120247052295590741), 3 Piece Bag Set, 1080x1080
- Layout: dark black/red studio backdrop with gold thin frame; packshot of the brown 3-piece set (hobo, crossbody, pouch) right; text column left; red ribbon button bottom.
- Words on image: "SALE ENDS TONIGHT" (huge white) / "Save 60% on the Luxury Leather 3-Piece Hobo Bag Set." / icons "Free Shipping", "Limited Stock" / button "CLAIM YOURS".
- Copy: headline "3 Bags. 1 Set. Up to 60% Off." Primary: "One set for every plan: office days, brunch, errands and getaways." + 5 check-mark bullets (hobo+crossbody+wallet, compartments/zip/back pocket, soft leather feel scratch- and water-resistant, lightweight adjustable strap, six colours) + "Up to 60% off right now, with a 30-day money-back guarantee and a 1-year warranty."
- Offer framing: deadline first, % second.

### 11. "14" (120247157712330741), Hobo, 1080x1080
- Layout: cream background, brown hobo + pouch packshot right; left: fleur ornament line, "2 Bags. Complete Set." (big dark serif-ish sans), "Hobo Bag + Wallet"; dark brown box with gold border "CLEARANCE SALE / 50%"; "SHOP NOW ▸" button; gold-scalloped "BEST SELLER ★" seal top right; brown swoosh bottom.
- Copy: headline "The Complete Set. 50% Off." Primary: "The complete everyday set: our best-selling hobo bag, plus a matching pouch wallet for free." + 5 bullets + "50% off in our clearance sale, with a 30-day money-back guarantee."
- Offer framing: the free wallet reframed as a "2-bag set"; clearance + best-seller badge.

### 12. LIBRA DEC08_1 - Copy (120236434547610741), 3 Piece Set, 2000x2000
- Layout: peach background, rounded dusty-pink card with the brown 3-piece packshot; headline top; black pill sub-line; black footer bar with arrow.
- Words: "Get the Viral 3-Piece Luxury Hobo Bag Set - Now at 60% OFF!" / "Feel confident every time you step out." / footer "Buy Once, Use for Years ›".
- Creative name "Luxury Bags Now 60% OFF"; primary text not readable.

### 13. US-Flexible (120233105236280741), 3 Piece Set, 1080x1080 (Nov 2025, still active)
- Layout: white background, packshot right, giant condensed black headline left, colour dots row, "LIBRA" wordmark.
- Words: "Selling Out for the 7th Time!" / "Limited stock. Get yours now!" / 6 colour circles (black, grey, navy, brown, red, purple) / "LIBRA".
- Copy: dynamic creative, 5 bodies such as "This 3-Piece Luxury Hobo Set is AMAZING 😍 / Black Friday Exclusive — 60% OFF! / 3-in-1: Tote, Crossbody & Pouch / Anti-Theft Design | Limited Time Only!", titles "Black Friday Luxury Deal 🖤", "60% OFF Black Friday Steal ⚡"..., CTA Learn More, link to the 3-piece set. Image itself carries no % (social-proof/scarcity only). (Copy uses "Anti-Theft" and "Sale Ends Midnight", which our rulebook does not allow.)

### 14. LC_261117_HoboBag3PieceSet_BlackFriday_B052_S05_doorstepparc (120247787020140741), ours, 1080x1350
- Layout: AI-designed realistic photo: an open cardboard parcel on a doorstep mat in front of a dark green door, tissue paper, the burgundy 3-piece set inside; a big "60% OFF" sticker label (dark red on off-white) on the box front; white headline on the door.
- Words: "Three bags. One parcel." / "60% OFF".
- Copy: headline "Black Friday: 3 Bags, 60% Off". Primary: "Black Friday: the Hobo Bag 3-Piece Set is 60% off. ✅ A hobo bag, a crossbody and a matching mini pouch ✅ The hobo for every day, the crossbody for going light ✅ The pouch for your cards and cash ✅ Free shipping. The sale ends 30 November." (now outdated: ends 30 Nov, still active 17 Dec).
- vs the top statics: ours is a lifestyle "moment" photo (delivery/unboxing) with 2 text elements and no button/badges/frame; the account's other winners are classic e-com templates (packshot on flat backdrop + big headline + % box + button + trust icons/badges). Ours is 4:5, theirs 1:1.

---

## Cross-ad patterns

**What the video winners share**
1. **One recurring brand myth: "Susan", 31 years of hand-making, closing her workshop** appears in 8 of 9 videos (all except SAN-ANKIT). It explains the discount ("half price makes me suspicious... the reason is a sad one"), creates finality ("no next batch", "link goes dead") and adds craftsmanship credibility. The offer is framed as a consequence of a story, not as a sale.
2. **Same offer stack everywhere**: 50% off + free matching (pouch) wallet; often 30-day money-back; "bag + wallet for half the price of just the bag" (VIK-237); "two gifts in one box" (SAN).
3. **Same 3-4 features, always as problem -> fix**: divided compartments (keys vs phone, lipstick leaks ruin one pocket, wallet at the bottom), hidden back pocket (crowds / "sister was robbed"), strap 3 ways, leather that ages well. Specs like "3.5 mm stitching, solid brass" only in the founder ad.
4. **First-person voice dominates**: a persona (60-year-old mum, 61-year-old woman, buyer returning the bag, daughter of the maker, Susan herself). Only the urgency cuts (SVIT, YAR, VIK) are a neutral "you" voice.
5. **Hooks are emotional/conflict or warning lines, spoken in second 0**: "The worst mistake of my life was showing my daughter this bag", "Too flashy for me", "If you're about to buy a new handbag, don't make the mistake I just made", "Is it too late to get this bag at the sale price?", "Hi, I'm Susan, and this is the biggest discount... in 31 years", "This is the most organized bag".
6. **Open loops**: "the reason is a sad one. I'll get to it", "it's not because... it's not because..." (reverse psychology list), paid off near the end.
7. **Visual style**: 9:16, real phone UGC (hands, unboxing, bag worn outdoors) or AI cinematic drama (Viktor 290, YRK, probably YEVH's Susan); white-box captions with one red keyword (50% OFF); a fixed top banner on urgency cuts ("‼️ THIS DEAL WON'T LAST ‼️", "⚠️ 50% OFF + FREE Wallet ⚠️ Ends Tonight", "😡 RETURNING MY HANDBAG"). Faces are on screen in most winners.
8. **Length spread is wide**: 16 s to 134 s; the current #1 is the longest (134 s) and is a full story.

**Low hook rate but high ROAS (YRK-86(2), YAR-113)**: neither opens with conflict or a face. YRK opens on a quiet product shot and a slow heritage line, offer only at ~72 s; YAR is 16 s of bags on a wall with "ends tonight" urgency and no features. [I] They filter for warm/ready buyers: YRK gives long emotional proof (16-year-old bag) to those who stay; YAR is a pure deadline reminder for people who already know the bag (likely converts retargeting traffic).

**Highest hook rate (SAN-ANKIT-339)**: a real-life pattern-interrupt clip (restaurant, man grabbing the bag) + a red-on-black "RETURNING MY HANDBAG" banner + a warning line. The body is the reverse-psychology feature list, plus social proof (4.9 / 4,500 reviews) and a twist ("bought it at full price").

**Our LC static vs the top statics**: the account's long-running statics ("5", "14", DEC08, US-Flexible) are plain direct-response templates: packshot on a flat or studio backdrop, one big headline (deadline "SALE ENDS TONIGHT", "2 Bags. Complete Set.", "Viral... 60% OFF", "Selling Out for the 7th Time!"), a framed % box, trust icons (free shipping, limited stock, best seller), and a button graphic. Their selling devices are urgency, set value ("2 bags", "3 bags") and social proof, all on 1:1. Our B052_S05 is a realistic scene ("Three bags. One parcel.") with a single % sticker, no button and no badges, in 4:5. It shares the "set value" idea ("three bags") with "5"/"14", but swaps the template look for a lifestyle unboxing moment. Our primary text still says "The sale ends 30 November".
