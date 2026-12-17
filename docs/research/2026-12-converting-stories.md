# How the account's converting video ads tell a story (2026-12-07)

Why: the owner on our scripts: "fully AI scripted ... check their Facebook Ad Library, how they portray the story and how they get the
conversions." Sources: the Meta Ad Library (libracases.com, active ads, read from the Higgsfield sandbox on 2026-12-07: 30 ads with
start date and copy count, 7 video ads transcribed with faster-whisper) and the 15 winner RAW transcripts in `pipeline/data/transcripts/`
(spend / ROAS in `docs/research/2026-11-all-time-best-ad.md`). [V] = read in the ad itself, [I] = our inference.

## The long runners (active ads, days running, copies)

| Ad | Running | Speaker | Opening line |
|---|---|---|---|
| 3-Piece Set statics | 458, 386, 306 d | (static) | "'Spacious, lightweight, and so many compliments!' -Jenny H." / "Carry Elegance, Save 60%" |
| Susan "3 reasons" (Vintage) | 203 d | the maker | "I'm Susan, and here are three reasons why women have been choosing my vintage bag over designer bags for 30 years." |
| Susan "official website" (x2) | 145 d | the maker | "Hi, I'm Susan. If you didn't buy your Luxury Hobo Bag from my official website ..." |
| "The sale ... ends tonight" (x2) | 151 d | creator | closer |
| "I'm 61 ... wasn't for my age" (Vintage) | 68 d | an older customer | "Too flashy for me. I've said that to myself for years. Then I realized it isn't me saying it. It's Linda from work." |
| Daughter of the maker | 49 d | the daughter | "My mom has made luxury bags by hand for 31 years. I grew up falling asleep to the sound of her stitching." |
| "Most organized bag" | 49 d | a creator | "This is the most organized bag I've ever owned." |
| 3-piece "times three" | 44 d (x2) | a creator | "Okay, I have two non-negotiables for a bag. She has to be cute and she has to actually do her job." |
Our own ugc videos (a narrator saying "you") are not among the long runners. [V]

## What every one of them does [V]

1. **A person with a reason to speak.** Never a narrator: the maker (Susan), her daughter, a skeptical customer (44, 61), a creator.
   Who she is comes in the first 5 s ("I'm 61", "I'm Susan", "My mom has made bags for 31 years").
2. **The hook is a confession, a doubt, a warning or an overheard line**, never a question to the viewer followed by its answer:
   "I almost didn't buy this because I'm 44, and I thought it was too flashy." / "Before you buy one of my bags, I need to warn you." /
   "I love your mom's bags, but can you ask her to lower the price?" / "I genuinely regret buying this bag."
3. **Specific, lived details carry the belief**: "Linda from work", "31 years", "6 hours a bag", "When I was 20 she made me my first
   one. I'm 36 now", "my lipstick could leak and ruin everything", "my keys could scratch my phone", "it fit over my winter coat".
4. **Features arrive as the end of an annoyance, each with its consequence**: "If a lipstick leaks, it ruins one pocket, not the whole
   bag." / "Divided compartments, so I'm never digging for my keys again." Never a feature name on its own.
5. **An emotional turn about who she is**, not about the bag: "Not too much for me. Not for a woman who actually has taste." / "You
   shouldn't have to advertise for a brand to look put together." / "I stopped clutching my purse in crowds."
6. **A reason for the deal, set up as an open loop**: "at half price, which normally makes me suspicious. But this time the reason is
   actually a sad one. I'll get to it." The offer then lands as the payoff of the story, with value math ("the bag and the wallet for
   half the price of just the bag").
7. **Spoken, not written**: contractions, "Okay," "So," asides ("I can't even talk", "Okay, bye"), the bag called "she", one sentence
   leading into the next. 120-375 words, 45-110 s.

## What we may and may not copy

- Mechanics we can use today [I]: the confession / doubt / warning hook, one speaker with an identity, lived specifics, annoyance ->
  feature -> consequence, the identity turn, the open loop about the deal, the spoken rhythm.
- What our rules block today: the first person of an invented customer ("I'm 61 ... I got myself this one") is a fake testimonial under
  our CLAUDE.md rule 3 / PLAYBOOK section 9 and Meta / FTC endorsement rules; the Susan story's claims (arthritis, closing the workshop,
  "less than 100 left", "no next batch", "handmade", "full grain") need the owner's confirmation (the 2026-11 research flagged
  closing-workshop stories as a known scam pattern Meta looks into).
- **Decision (owner 2026-12-07: "you decide"):** character stories told by the narrator about a named woman (a dramatized scenario,
  not a testimonial), at least half of every batch's projects; "you" stories for demos. No invented first-person customer. Susan and
  her claims come back only when the owner confirms them in writing. (`.claude/agents/strategist.md`)
