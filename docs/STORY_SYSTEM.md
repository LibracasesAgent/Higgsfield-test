# The story system (owner 2026-12-08)

The owner, 2026-12-08: *"the main issue with the ads ... is the lack of story ... every single part inside of a static or a video should
be a story. A video should tell a story, and in the end, it should tell why this would be a better fit for you ... the narrator, whatever
narrator is saying, is not matching to the video ... very minimum part of the video is matching ... this is for winning ads ... just get
the winning ad, what it's saying, and we need to improve on it, put our own unique creativeness on it ... don't invent a story ... if
there is no b-roll for the type of narration, you can create the b-roll ... go to Pinterest, take whatever you want and put references
into Higgsfield ... quality should be on the agency level, top tier."*

This file is the order of work for every video project and every static. It ranks above anything older in CLAUDE.md section S and the
agents' files where they disagree.

## 1. A video starts from a winner, not from a blank page

1. **Pick the winner.** Every project names ONE winning ad it remakes: from the weekly brief ("increase budget" / "keep"), the long
   runners in the Meta Ad Library, or the winner transcripts in `pipeline/data/transcripts/*_words.json` (read the whole transcript).
   Today's winners are mostly two stories: **Susan the maker** (31 years of hand-making, closing the workshop, the last bags, 50% off +
   the wallet: raw123_H4, raw147_H1, raw198_H5, raw94_H4, raw158_H2, raw86_2, raw33_H5) and **the honest customer turn** ("I almost
   didn't buy this because I'm 44 ..." c9_V2, "Grandma, you're in love with this bag" raw121_H2, "I caved and bought the bag everyone
   won't stop talking about" raw139_H4, "I genuinely regret buying this bag" raw172_H4).
2. **Write down what it says** in `$OUT/strategy_notes.md`: who speaks, the premise, the tension, the promise, the proof, where the offer
   sits, the closing reason. That is the story. Do not invent a new person, a new premise or a new world (no "Rita", no "Joanne").
3. **Improve it, keep it.** Change only what makes it better: a sharper first 3 seconds, a cleaner order, a stronger proof the footage
   can show, a tighter sentence, the theme as one touch (a Christmas line, a gift beat), our offer. The viewer must still recognise the
   winner's story. The client approved the Susan story for his own ads (PLAYBOOK section 1); never add a NEW claim to it (no new health
   claim, no new number), and keep the speaker the winner had (Susan in first person, or the customer voice as the winner tells it;
   our narrator never claims to be a customer who bought it unless the winner's script is exactly that and the client approved it).
4. **End on why it fits YOU.** The last story beat before the offer turns the story to the viewer: what this bag changes for her
   ("so if you're the one who always digs for her keys, this is the bag that gives them a home"), then the offer, then
   "Tap the link below." Never a list of features at the end.

## 2. Every word has its picture (the shot list)

The voiceover is the story; the picture shows exactly what is being said, all the way through, not 25% of it (B059 measured 23-31%).

1. **The edit director writes a shot list before anything renders**: the script split into phrases of 1.5-3 s, each with the picture it
   needs in one line ("her hand pulls keys out of the side zip", "a lit Christmas street, she walks away with the bag on her shoulder",
   "Susan's hands stitching a seam").
2. **Every phrase gets a source, in this order:**
   - a library moment that shows it (labels and the moment description, `clip_index.json`; look at the frame);
   - else **AI b-roll made for that line** (section 3);
   - never a random shot of the bag "because it fits the time".
3. **The segment carries `"shows_line": "<the phrase>"`** when its picture was chosen or made for that phrase.
   `python3 pipeline/shotmatch.py --coverage $OUT/_<name>_longform.json` measures the share of narration that shows what is said
   (label match + planned). **Target: 90% or more of every video.** The QA reviewer watches every phrase and fails the video below that.

## 3. AI b-roll that looks real

1. **Pinterest first.** For every b-roll shot, pull references for that exact scene (`python3 pipeline/pinterest_refs.py --out
   $OUT/refs/<shot> --q "<the scene in plain words>" --no-base --max 24`), look at the sheet and pick the most real photo (a real
   phone photo beats a styled render).
2. **Start frame:** GPT Image 2.6, quality high, 2k, 9:16, with TWO references: the Pinterest photo (the scene, the light, the framing)
   and the real packshot (the bag). People only from behind or far away; no face; no hands in close-up (they come out fake).
3. **Motion:** the image-to-video model chosen in the 2026-12-08 b-roll bake-off (`docs/research/2026-12-broll-model-bakeoff.md`),
   5 s, 1080p, sound off, a short prompt of what moves (her walk, light through a window, steam), "the bag stays exactly the same". Under the weekly cap (owner 2026-12-17: 250 credits a weekly batch) the model is Kling 3.0 pro 5 s (8.75 credits), at most 8 AI clips a weekly batch: write each line around footage the library has first; AI is for the one scene a project cannot do without.
4. **Look at every frame** before it ships: the bag identical, nothing morphing, no extra bag, the street / room a real place. When in
   doubt, rewrite the line to something the library shows.

## 4. A static is a story too

One picture of one moment + one line that tells that moment + the offer. The picture and the line say the same thing: a gift box
beside the bag with "The gift she'll carry every day."; keys on the side zip with "Keys on the side. Always." A static's line comes
from the same winners (the Susan promise, the customer's turn) as often as from a new moment. Never a feature list, never a line that
only names the bag.

## 5. Quality over credits

Agency level or it does not ship. A clip, a still or a voice take that looks or sounds fake is made again or the line is rewritten; the
credits to do it right are spent (owner 2026-12-08: "it doesn't matter if with less credits we're giving some bullshit").
