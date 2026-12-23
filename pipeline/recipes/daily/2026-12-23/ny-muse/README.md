# New Year weekly batch: 4 Muse UGC videos (2026-12-23)

Host: Maya (the brand's AI presenter, Muse Video 2.0, her own lip-synced voice), each body + 1 alternative hook.
Every zip, pocket, inside, strap, card and wallet shot is REAL library footage (owner 2026-12-18 rule); the AI bag is on
screen only closed. Boards: `v*_H*.json` (storyboard.py talk blocks), cut-ins: `cutins.json`, ad copy: `video_copy.json`.

| Batch | Ad | Remakes winner | Hook H1 / H2 | Length |
|---|---|---|---|---|
| B086 Hobo Bag | P01 daughter | 290-H5 "The bag your daughter won't give back" | "Your daughter will say this bag is too young for you." / "Buy this bag, and your daughter will try to keep it." | 40 s / 36 s |
| B086 Hobo Bag | P02 fullprice | 339-H5 "Don't pay full price. It's 50% off" | "Before you spend your Christmas money on a bag at full price, watch this." / "Don't pay full price for your next handbag." | 27 s |
| B084 3-Piece Set | P01 reasonsnot | 368-H3 "Four reasons not to buy this" | "Three reasons not to start the new year with this set." (H2 dropped: it repeated reason one) | 30 s |
| B087 Hobo 2.0 | P01 onebag | 350-H2 "Five reasons to travel with this bag" | "Going away? This is the one bag to bring." / "The one bag to bring through airport security." | 34 s |

Cost: 188 credits (Muse 1 credit a second: 4 x 30 s takes + 48 s extensions + 4 x 5 s alt hooks).

QA (qa_verdict.json is the first pass) and the fixes made after it:
- P01 daughter: a worn shot ran into an empty frame -> worn365 starts at 17.2; the AI bag looked open for a moment under
  "the strap adjusts" -> real strap footage for the whole line.
- B087: bank cards with a bank's name (h20_cards) -> the real pocket zip close-up (h20_hung 9.6); a phone's logo in
  h20_crossbody -> starts at 2.6; H1 "Going away for New Year?" (a day, stale on 1 Jan) -> "for New Year" cut out.
- B084: the set packshot was cropped -> shown whole (`fit: pad`).
- P02 fullprice: a car key fob with car brand logos (backkeys) -> backpocket footage.
- Muse extension first lines that came out garbled (P02, B084) were left out.
