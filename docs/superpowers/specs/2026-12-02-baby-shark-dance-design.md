# Baby Shark dance clip — design (short)

Date: 2026-12-02. Status: awaiting owner approval.

## Intent
A video of the owner's baby (reference photo `C:\Users\zzz\1185E7F2-A350-4DA7-90C6-9BCC7452A11D.jpg`,
mustard bear-print outfit) dancing to the Pinkfong "Baby Shark" mp3
(`C:\Users\zzz\Downloads\Baby Shark ｜ Animal Songs ｜ PINKFONG Songs for Children.mp3`, 116.3 s).
For family viewing only (no publishing, so copyright and Content ID do not matter).
The owner said any setting is fine.

## Goals / non-goals / anti-goals
- Goal: the whole song (1:56), with the baby recognisable in every shot and changing scenes.
- Non-goal: exact beat-by-beat choreography (the video model cannot hear the song).
- Anti-goal: a baby that looks older, has distorted limbs or a different face. The baby
  moves the way a baby does: bouncing, swaying, clapping, "shark chomp" arms, waving. No adult dance moves.
- Anti-goal: other people in the frame. A new person invents a face. The "shark family" appears as plush toys.

## Approaches considered
- **A. h3-studio series, full song (chosen by owner).** 11 scenes of 12 s each, followed by an ffmpeg edit with the mp3 laid over.
- B. 3-4 clips looped across the song: faster, but visibly repetitive.
- C. Motion transfer from a real dance video (ComfyUI): tighter on the beat, but needs a driving video and a new
  node pack, and toddler proportions distort.

## Decided
- Method A, full length, vertical 9:16 (my call: it will be watched on phones).

## My calls (owner can correct)
- Song map, from silencedetect: 0-10.3 s is the intro (logo, sounds); 10.3-105.2 s is the sung part
  (9 verses: baby, mommy, daddy, grandma, grandpa, let's go hunt, run away, safe at last, it's the end).
  The outro runs 106-116 s. That gives 11 scenes: intro, 9 verses (~10.5 s each), outro.
- Scene settings follow the verses: colorful playroom with plush sharks (baby → grandpa verses, a different
  plush and color each time), blue "underwater" playroom with bubbles (hunt), playful scoot (run away),
  beach at sunset (safe at last), waving bye-bye close-up (end).
- Every scene is `ref` (new setting, keeps the face). Outfit stays the bear-print shirt from the photo, as an
  identity anchor. The prompt opens with a dense description of the new setting, because ref scenes drift
  toward the reference photo's background.
- Reference image: crop the photo to the baby's head and torso (dropping the TV, room and walker) and save it under
  `outputs/refs/baby-shark/` so the background leaks less.
- Render at 0.5 MP, 12 s per scene, with `non_diegetic_music` "upbeat children's song" so the motion is rhythmic.
  Expected ~1-1.5 h.
- Edit: `docs/series-scripts/build_baby_shark.py` (same pattern as `build_yogee_ad.py`). It trims each scene to its
  section length, cuts on section boundaries, drops the generated audio and lays the full mp3 over the cut.
  Output: `outputs/videos/baby-shark/baby-shark-dance.mp4`, 1080x1920.

## Left to the builder
- Exact verse boundaries inside 10.3-105.2 s (from onset/loudness analysis or even division, checked by frames).
- Seeds, and regenerating any scene where the face drifts or the limbs break (review frames of every scene).

## Verification
- Every scene reviewed with `series_review` frames: same baby face, no extra people, no garbled text.
- ffprobe on the output: duration ≈116 s, 1080x1920, one audio stream (the mp3).
- The owner checks the music/motion feel by watching it, because Claude cannot hear audio.
