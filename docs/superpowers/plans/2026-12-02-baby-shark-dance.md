# Baby Shark Dance Clip Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a 116 s vertical video of the owner's baby dancing to the Pinkfong "Baby Shark" mp3.

**Architecture:** An h3-studio series (1 character, 1 episode, 11 `ref` scenes of 12 s) renders the shots in ComfyUI.
Then `docs/series-scripts/build_baby_shark.py` trims each clip to its song section, concatenates them,
drops the generated audio and lays the mp3 over the cut.

**Tech Stack:** h3-studio MCP, ffmpeg/ffprobe, Python 3.13 (backend venv), pytest.

**Spec:** `docs/superpowers/specs/2026-12-02-baby-shark-dance-design.md`

## Global Constraints

- Song: `C:\Users\zzz\Downloads\Baby Shark ｜ Animal Songs ｜ PINKFONG Songs for Children.mp3`, 116.29 s.
- Reference photo: `C:\Users\zzz\1185E7F2-A350-4DA7-90C6-9BCC7452A11D.jpg` (1500x2000).
- Aspect 9:16, 0.5 MP, every scene 12 s, every scene mode `ref`.
- Output: `outputs/videos/baby-shark/baby-shark-dance.mp4`, 1080x1920, 30 fps, audio = mp3 only.
- Song sections: intro 0–10.32 s, 9 verses evenly dividing 10.32–105.17 s (10.54 s each), outro 105.17–end.
- Baby only in frame (no people); baby-like motion only; mustard bear-print long-sleeve outfit in every scene.
- `series_wait` with `timeout_seconds` ≤ 45. Fresh `seed` on every regenerate.
- Do not commit unless the owner asks.

## Review Focus

- A clip shorter than its section (render returned < 12 s): the build must fail with the scene number, not freeze or pad silently.
- The mp3 is longer than the summed clips: the output must end with the song (use `-shortest` only after checking that the totals match within 0.1 s).
- A scene where the face drifts or the baby looks older: catch it in frame review and regenerate it before the build.
- The background leaks from the reference (TV, walker): the crop removes it; frame review checks it.
- The filename contains Unicode (`｜`): pass paths as list arguments, never through a shell string.

---

### Task 1: Reference image

**Files:**
- Create: `outputs/refs/baby-shark/baby_ref.jpg`

- [ ] **Step 1:** Crop the photo to the baby's head and torso. Starting box: x 180–1280, y 500–1450. Adjust after looking at it. No TV, walker tray or room clutter may remain in view. Save at quality 95.
  Run: `ffmpeg -y -i "<photo>" -vf "crop=1100:950:180:500" -q:v 2 outputs/refs/baby-shark/baby_ref.jpg`
- [ ] **Step 2:** Read the image. Expected: the face is centered, the bear-print shirt is visible, the TV is not in frame. Re-crop if it fails.

### Task 2: Render the series

**Interfaces:**
- Produces: `series_id` (from `series_create`), and `outputs/series/<series_id>/series.json` with 11 scenes, each with a `video_path`.

- [ ] **Step 1:** `studio_status`: ComfyUI must be reachable and the queue empty.
- [ ] **Step 2:** `series_create`: title "Baby Shark — น้องเต้น", aspect 9:16, megapixels 0.5, run_mode review.
- [ ] **Step 3:** `series_add_character`: name "Baby", `image_paths=["outputs/refs/baby-shark/baby_ref.jpg"]`. Description: "a chubby Thai baby boy about 9 months old, very short dark buzz-cut hair, big round dark-brown eyes, round cheeks, wearing a mustard-yellow ribbed long-sleeve romper with a small dark-brown bear-face print, a thin silver bracelet on his left wrist, barefoot".
- [ ] **Step 4:** `series_write_episode` with 11 scenes, 12 s each, mode `ref`, characters `["Baby"]`.
  Every `integrated_multimodal_description` follows this pattern:
  `<dense setting first>. <Picture 1> the same baby: <description from Step 3>. <action>. Locked-off static camera, the baby centered and fully in frame from first to last frame, only the baby in the scene, no people, no subtitles, no text.`
  Every scene sets `overall_soundscape` to "baby giggles, soft room tone" and `non_diegetic_music` to "upbeat cheerful children's song, 115 BPM".

  | # | Section | Setting | Action |
  |---|---------|---------|--------|
  | 1 | intro | sunny pastel playroom, soft foam mat, a big blue plush shark beside him | baby looks at camera, smiles, starts bouncing |
  | 2 | baby shark | same playroom, small yellow plush shark | bounces on the spot and claps hands to the beat |
  | 3 | mommy shark | pink-walled corner, pink plush shark | sways side to side, opens and closes arms like a shark mouth |
  | 4 | daddy shark | blue-walled corner, big blue plush shark | bounces knees, big arm chomps |
  | 5 | grandma shark | warm cozy rug, purple plush shark with glasses | slow happy sway, little claps |
  | 6 | grandpa shark | wooden toy shelf, green plush shark | nods head and bounces, waves arms |
  | 7 | let's go hunt | blue underwater-themed playroom, ocean wall decals, floating bubbles | sways, reaches for bubbles, chomping arms |
  | 8 | run away | same underwater room, plush sharks on the floor behind him | excited bouncing, turns playfully, giggles |
  | 9 | safe at last | sandy beach at golden sunset, calm waves, sitting on a towel | sways happily, claps |
  | 10 | it's the end | same beach, plush shark in his lap | hugs plush shark, bounces gently |
  | 11 | outro | close-up, pastel playroom | waves bye-bye to the camera, big smile |
- [ ] **Step 5:** `series_control start`. Loop `series_wait(timeout_seconds=45)`. On every scene DONE, check frames with `series_review(episode=1, scene=N)`.
  Pass criteria: same face as the reference; looks like a baby (proportions); one baby only; no text; the setting matches the row.
  On failure: `series_update_scene(regenerate=true)` with a new seed and a fixed prompt. If the series pauses, `series_control resume`.
- [ ] **Step 6:** When all 11 pass, `series_control finish`. Expected: every scene has a `video_path` that exists, with a duration ≥ its section length (≈12 s).

### Task 3: Edit script

**Files:**
- Create: `docs/series-scripts/build_baby_shark.py`
- Test: `docs/series-scripts/test_build_baby_shark.py`

**Interfaces:**
- Consumes: `outputs/series/<series_id>/series.json` (episode 1 scenes: `index`, `video_path`).
- Produces: `section_bounds(total: float, intro_end: float, sung_end: float, verses: int) -> list[tuple[float, float]]`; CLI `python build_baby_shark.py --series <id> [--out PATH]`.

- [ ] **Step 1: Write failing tests**
  - `test_bounds_cover_song`: `b = section_bounds(116.29, 10.32, 105.17, 9)`. Assert `len(b) == 11`, `b[0] == (0, 10.32)`, `b[-1] == (105.17, 116.29)`, each `b[i][1] == b[i+1][0]`, and verse lengths within 1e-6 of 10.539.
  - `test_bounds_reject_bad_order`: `section_bounds(100, 50, 40, 9)` raises `ValueError`.
- [ ] **Step 2:** Run `backend\venv\Scripts\python -m pytest docs/series-scripts/test_build_baby_shark.py -v`. Expected: FAIL (import error).
- [ ] **Step 3:** Implement `section_bounds` and `main()`, reusing `run`/`probe_duration` patterns from `build_yogee_ad.py`. `main`:
  - `probe_duration(SONG)` gives the total.
  - For each scene n, trim the clip `0..len_n` (`len_n` = section length).
  - Exit with `SystemExit(f"scene {n} clip {d:.2f}s shorter than section {len_n:.2f}s")` if a clip is shorter.
  - Scale to 1080x1920 lanczos at 30 fps and drop the audio (`-an`).
  - Concat, then mux with the mp3 (`-map 0:v -map 1:a`, aac 192k, `-movflags +faststart`).
  - Exit if `abs(video_total - song_total) > 0.1`.
- [ ] **Step 4:** Run the tests again. Expected: 2 passed.

### Task 4: Build and verify

- [ ] **Step 1:** Run `backend\venv\Scripts\python docs/series-scripts/build_baby_shark.py --series <series_id>` with `PYTHONUTF8=1`.
- [ ] **Step 2:** `ffprobe` the output. Expected: duration 116.2–116.4 s, 1080x1920, exactly one audio stream.
- [ ] **Step 3:** Extract one frame per section (at the section midpoints) and view them. Expected: 11 frames, same baby, no text, no extra people.
- [ ] **Step 4:** Ask the owner to watch the video and check how the music fits the motion. Claude cannot hear audio.
