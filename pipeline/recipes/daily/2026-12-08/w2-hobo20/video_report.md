# B065 video report (video producer, 2026-12-08, updated after the P01 re-voice and the P03 shot fixes)

| version | length | coverage | footage audit | scorecard | decode | open (soft) |
|---|---|---|---|---|---|---|
| P01H1 | 59.5 s | 100% | 0 mismatch, 0 unverified | 59s · 182 wpm · speech 87% · longest pause 0.81s · shots 2.1s avg · -13.9 LUFS LRA 1.8 · 0 repeats · 0 held cards · 10/12 targets met | ok | - |
| P01H2 | 59.7 s | 100% | 0 mismatch, 0 unverified | 60s · 182 wpm · speech 86% · longest pause 0.81s · shots 2.1s avg · -14.0 LUFS LRA 1.7 · 0 repeats · 0 held cards · 10/12 targets met | ok | - |
| P01H3 | 59.8 s | 100% | 0 mismatch, 0 unverified | 60s · 182 wpm · speech 86% · longest pause 0.81s · shots 2.1s avg · -14.0 LUFS LRA 1.9 · 2 repeats · 0 held cards · 8/12 targets met | ok | - |
| P01H4 | 59.5 s | 100% | 0 mismatch, 0 unverified | 59s · 183 wpm · speech 87% · longest pause 0.81s · shots 2.1s avg · -13.9 LUFS LRA 1.8 · 2 repeats · 0 held cards · 9/12 targets met | ok | - |
| P02H1 | 56.0 s | 100% | 0 mismatch, 5 unverified | 56s · 191 wpm · speech 84% · longest pause 0.82s · shots 2.2s avg · -14.0 LUFS LRA 1.9 · 0 repeats · 0 held cards · 10/12 targets met | ok | footage unverified (uploaded render; later spec edits not rendered, on purpose) |
| P02H2 | 55.8 s | 100% | 0 mismatch, 5 unverified | 56s · 192 wpm · speech 83% · longest pause 0.82s · shots 2.1s avg · -14.0 LUFS LRA 1.9 · 0 repeats · 0 held cards · 10/12 targets met | ok | footage unverified (uploaded render; later spec edits not rendered, on purpose) |
| P02H3 | 55.9 s | 100% | 0 mismatch, 5 unverified | 56s · 191 wpm · speech 83% · longest pause 0.82s · shots 2.1s avg · -14.0 LUFS LRA 1.9 · 0 repeats · 0 held cards · 10/12 targets met | ok | footage unverified (uploaded render; later spec edits not rendered, on purpose) |
| P02H4 | 56.2 s | 100% | 0 mismatch, 5 unverified | 56s · 190 wpm · speech 83% · longest pause 0.82s · shots 2.2s avg · -14.0 LUFS LRA 1.9 · 0 repeats · 0 held cards · 10/12 targets met | ok | footage unverified (uploaded render; later spec edits not rendered, on purpose) |
| P03H1 | 54.4 s | 100% | 0 mismatch, 1 unverified | 54s · 202 wpm · speech 86% · longest pause 0.88s · shots 1.9s avg · -14.0 LUFS LRA 2.2 · 2 repeats · 0 held cards · 9/12 targets met | ok | length 54.4s (want 55-85s); footage unverified |
| P03H2 | 55.1 s | 100% | 0 mismatch, 1 unverified | 55s · 199 wpm · speech 85% · longest pause 0.88s · shots 2.0s avg · -14.0 LUFS LRA 2.3 · 2 repeats · 0 held cards · 10/12 targets met | ok | footage unverified |
| P03H3 | 54.5 s | 100% | 0 mismatch, 1 unverified | 55s · 199 wpm · speech 86% · longest pause 0.88s · shots 1.9s avg · -14.0 LUFS LRA 2.3 · 2 repeats · 0 held cards · 9/12 targets met | ok | length 54.5s (want 55-85s); footage unverified |
| P03H4 | 54.6 s | 100% | 0 mismatch, 2 unverified | 55s · 201 wpm · speech 85% · longest pause 0.88s · shots 2.0s avg · -14.0 LUFS LRA 2.3 · 2 repeats · 0 held cards · 9/12 targets met | ok | length 54.6s (want 55-85s); footage unverified |

Fixes (round 2):
- The edit director's body edits sat only in _before_hooks (P01 c4-c6, P03 c1/c4/c7/c8); the version specs still had the old shots, so the first P03 re-render did not show them. Copied the _before_hooks body blocks into each P01/P03 H1-H4 spec (no projects.py expand; hooks untouched; _shotlist_verify: 0 bad picks). Backups: _tmp/specbak/.
- P03 'every time she goes out.' (new pick 1l_GYJ @21.25) showed the woman's face (hard 'face in the picture' at ~9 s in all 4). Moved the pick to @18.2 of the same clip: she walks out the door from behind. Face flag gone.
- P01 rendered with the slower voice: 59.5-59.8 s.
Round 1: P02 'cut-resistant' -> Cut Resistant Strap Knife clip; shotmatch negation fix for 'no plastic clips, no bulky buckles' (uncommitted code change in pipeline/shotmatch.py).
