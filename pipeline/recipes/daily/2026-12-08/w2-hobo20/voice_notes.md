# B065 voice notes (voice-director, 2026-12-08)

## Susan (P01, first person maker, remake of raw198_H5)

**Voice: Seed Audio 1.0 preset "Nora"**, `voice_type: preset`, `voice_id: d081b915-6623-4a44-bacf-80d0f1c90a03`,
speech_rate 0-21 per line (see the re-voice section below); other params as voice.json engine (mp3, 44100). Used for all 11 P01 lines
(V01_hook, V01_c1..c7, P01H2/H3/H4_hook).

Why: the owner wants a woman in her 50s-60s, calm and sincere, a maker talking to you. Nora's own preview describes her as
"the wisdom of years and the warmth of a life well lived". Her median pitch is ~176 Hz in her preview and 139-165 Hz
across every finished Susan take (steady, a mature register). The brand voice sits at ~200+ Hz, and the
young-sounding presets sit at 205-250 Hz. In the first-chapter test she read calmly with clean sentence breaks. The
speech_rate went up from 15 to 25 because at 15 she read at ~174 wpm (slow, under the 185-215 target). At 22 she read
183 wpm, and at 25 the finished chapters run 181-204 wpm over the whole file.

Test (same line, V01_c1, Seed Audio, speech_rate 15, all in `$OUT/voice_test/`):

| voice | preset id | median F0 | pace | notes |
|---|---|---|---|---|
| **Nora** (picked) | d081b915-6623-4a44-bacf-80d0f1c90a03 | 176 Hz | 174 wpm | preview: "wisdom of years, warmth of a life well lived" |
| Mabel | fa64fba4-ad02-405e-99d0-1f085d87c706 | 205 Hz | 204 wpm | "seasoned, southern heart": higher, younger read |
| Ginger | 8d261e04-3a3a-5853-96fc-0d89cca28bb4 | 129 Hz | 167 wpm | very low, documentary narrator; 0.86 s gap |
| Soraya | 5c1d2f7f-cdb4-5b1d-bca9-156439e3275e | 150 Hz | 203 wpm | low, clean; no age cue |
| Celine | 57ccb351-84d7-54ba-afd4-26b566ca6023 | 193 Hz | 200 wpm | 0.92 s gap, wide pitch swing |
| Vera | 0c51919f-0756-5f8d-8169-026a339d8fd7 | 178 Hz | fast | 1.7 s before speech |

Chosen by measurement and the preset descriptions, not by ear. The owner can compare the six mp3s in `voice_test/`
and swap the voice_id if Nora doesn't sound right. Not a clone and not a real person's voice: it's a Higgsfield
built-in preset.
`pipeline/data/voice.json` has no per-speaker slot, so this pick is recorded only here.

## P02 / P03 narrator

The brand voice from tts_needed.json (element 241459b6..., Seed Audio, speech_rate 15), unchanged.

Note for the render: this element carries a constant room tone (~-38 dB, never below -50 dB). The render's -42 dB edge
trim and 0.16 s gap cap don't touch it, so a take's lead-in or tail of room tone, breath or murmur would play as dead
air. Takes with that problem were remade, or (where the read itself was best) cut at the quiet point next to the first
or last word, with the words re-verified.

## P01 re-voice, slower (orchestrator, after QA: the Susan videos ran 49.8-51.0 s, under the 55 s ugc floor)

The rate-25 takes are kept in `voice_takes/rate25/`. **Same voice (Nora, d081b915...).**

**What counts is pace after render.** The render cuts every silence below -42 dB at the edges and caps inner pauses at 0.16 s, so
pace has to be measured on the rendered take. I measured every take through the render's own chain (`storyboard.voice_prep`
silence filters, speed 1.0).
- At rate 25 the chapters rendered at 209-241 wpm (body 45.2 s).
- At rate 21 they rendered at 188-232 wpm (body 47.6 s, only +2.4 s: still about 52-53 s videos).
- So I went slower: rates 0-12, choosing per line the take nearest 180-195 rendered wpm with no inner pause over 0.8 s.
  Seed's rate steps are noisy (rate 8 and rate 12 read the same), so the per-take pick mattered more than the number.

| file | speech_rate | file s | rendered s | words | wpm (rendered) |
|---|---|---|---|---|---|
| V01_hook | 21 | 4.55 | 3.53 | 11 | 187 |
| V01_c1 | 6 | 8.36 | 6.92 | 20 | 173 |
| V01_c2 | 6 | 9.33 | 7.92 | 26 | 197 |
| V01_c3 | 6 | 11.39 | 9.24 | 28 | 182 |
| V01_c4 | 12 | 11.86 | 9.97 | 32 | 193 |
| V01_c5 | 6 | 7.39 | 6.36 | 21 | 198 |
| V01_c6 | 0 | 10.29 | 7.93 | 25 | 189 |
| V01_c7 | 21 | 6.77 | 5.73 | 18 | 189 |
| P01H2_hook | 21 | 4.73 | 3.76 | 12 | 191 |
| P01H3_hook | 21 | 5.09 | 3.83 | 12 | 188 |
| P01H4_hook | 21 | 4.39 | 3.57 | 12 | 202 |

- **Body (c1-c7): 54.1 s rendered, up from 45.2 s.** At the same overhead as before, the P01 videos should land at about 59-60 s.
- **Gaps shortened:** c3, c6 and c7 kept a 0.85-1.5 s breath at one sentence break in every take. I shortened that silence to
  0.5 s with a sample-exact WAV cut (the render would cut it to 0.16 s anyway).
- **Checks:** every file's words match tts_needed.json (faster-whisper). Pitch stays 140-170 Hz across all 11, one steady
  mature voice.
