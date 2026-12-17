# B-roll model bake-off (2026-12-08)

The owner: "the videos are coming very AI like ... the street doesn't look like a real street ... go to Pinterest ... research the
models ... quality should be on the agency level". Two story shots made the new way: a Pinterest photo as the scene reference + the
real packshot -> a GPT Image 2.6 high start frame (9:16) -> 5 s image-to-video, the same prompt on five models.

| Model | Credits / 5 s | Notes from the frames |
|---|---|---|
| Seedance 2.5 (1080p, omni reference) | 80 | camera walks in close; bag holds; most "filmic" |
| Kling 4.0 (1080p, image-to-video) | 18.75 | natural walk, street holds, bag holds |
| Cinema Studio 3.0 (1080p) | 65 | natural walk; the car shot pushes in hard |
| MiniMax H3 | 10 | good walk; a stray red object appears in the car shot |
| Kling 3.0 pro (what we used) | 8.75 | fine; the street lighting shifts the most |

The start frame decides most of the realism: the Pinterest reference + GPT Image 2.6 frames already look like phone photos.
Watch `shot1_side_by_side.mp4` (the Christmas street) and `shot2_side_by_side.mp4` (the car seat) for the motion; the owner picks.
