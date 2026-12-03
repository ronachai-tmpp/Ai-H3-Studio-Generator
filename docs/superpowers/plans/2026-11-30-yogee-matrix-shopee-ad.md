# YOGEE MATRIX Shopee Ad Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce one ≈40 s vertical Thai ad clip for the YOGEE MATRIX power bank: 5 generated story scenes plus a closing hero shot made from the real product photo.

**Architecture:** Story scenes render through the h3-studio series MCP (one series, one episode, product registered as a reference "character"). A one-off edit script cuts the scenes, grades them, builds the hero end card from the product photo with ffmpeg, burns Thai overlays with libass (same technique as `docs/series-scripts/cut_episode.py`), and writes a 1080×1920 MP4.

**Tech Stack:** h3-studio MCP (ComfyUI, MiniMax H3), naathai MCP (face refs), ffmpeg/ffprobe, Python 3 (`backend/venv/Scripts/python.exe`), Pillow for the crop.

**Spec:** `docs/superpowers/specs/2026-11-30-yogee-matrix-shopee-ad-design.md`

## Global Constraints

- Aspect 9:16, megapixels 0.75, scene lengths 5/8/5/8/8 s, run_mode `review`.
- Every scene prompt opens with a dense location description and ends with "No subtitles"; spoken Thai lines go in `overall_soundscape`; `non_diegetic_music` = `"none"`.
- Repeat each character's full physical + outfit description in every scene.
- New `seed` on every regenerate.
- `series_wait` timeout_seconds ≤ 45.
- Claims limited to: 10000 mAh, 22.5W, built-in Type-C cable, foldable AC plug, LED %, plane-safe, มอก. Price ฿828 (ปกติ ฿1,690).
- Overlay copy exactly: `ปลั๊กในตัว • สายในตัว • ชาร์จไว 22.5W • จอบอก %` and `฿828 (ปกติ ฿1,690) — กดตะกร้าเลย`. Font Leelawadee UI.
- All working files under `outputs/ads/yogee-matrix/`; final `outputs/ads/yogee-matrix/yogee-matrix-shopee.mp4`.
- Downloading face images from naathai needs the user's yes first (file names, source, size).

## Review Focus

1. Product drawn wrong in scenes 2, 3, 5 (missing lime-green cable loop, prongs on wrong side, no circuit window) — review frames per scene; regenerate or shorten the shot in the cut.
2. Garbled subtitles / Thai text burned into a scene — check sampled frames of every dialogue scene.
3. Face drift between scenes 1→5 (two characters) — compare last frames of all scenes side by side.
4. Thai overlay rendering (tone marks, ฿ sign) broken in the final file — extract a frame inside each overlay window and look at it.
5. Audio pops / silence at cuts and on the silent end card — add 0.04 s edge fades; end card keeps ambient room tone from scene 5 tail, not dead silence.

---

### Task 1: Reference images

**Files:**
- Create: `outputs/ads/yogee-matrix/refs/product_front.png` (copy of `C:\Users\zzz\Pictures\Screenshots\Screenshot 2026-11-30 200640.png`)
- Create: `outputs/ads/yogee-matrix/refs/product_prongs.png` (crop of `Screenshot 2026-11-30 200739.png` to the device only, Thai text removed)
- Create: `outputs/ads/yogee-matrix/refs/her.jpg`, `him.jpg` (naathai faces, after user approval)

- [ ] **Step 1:** Copy the front photo; crop the prongs photo with Pillow to the device's bounding box (roughly x 340–700, y 80–620 of the 757-wide image — tune by viewing).
- [ ] **Step 2:** View both refs. Pass = no Thai text visible, whole device visible.
- [ ] **Step 3:** `search_faces` for a woman ~24, outdoorsy, and a man ~26, calm look; pick one each; ask user to approve downloading the two images (name, URL host, size); download into `refs/`.
- [ ] **Step 4:** View both faces. Pass = adult, natural, distinct from each other.

### Task 2: Series, characters, episode

**Interfaces:**
- Consumes: the four ref files from Task 1.
- Produces: `series_id` used by Tasks 3–4; scene clips under `outputs/series/<series_id>/`.

- [ ] **Step 1:** `series_create` (title "YOGEE MATRIX — ทริปทะเลหมอก", 9:16, 0.75 MP, run_mode review).
- [ ] **Step 2:** `series_add_character` ×3: `Mild` (her.jpg; fixed outfit: mustard fleece jacket, black leggings, grey beanie, small backpack), `Tor` (him.jpg; olive windbreaker, black cap, hiking backpack), `MATRIX` (product_front.png + product_prongs.png; description: silver aluminium power bank, clear window over circuit board with green X logo, small LED screen, lime-green built-in cable loop on right side, fold-out AC prongs on left side, "#01" on top).
- [ ] **Step 3:** `series_write_episode` with the 5 scenes from the spec table (all `ref`; scene 1: Mild; 2–3: Mild, Tor, MATRIX; 4: Mild, Tor; 5: Tor, MATRIX). Handheld camera, dawn light, natural pauses; scene 5 "locked-off static camera" for the plug-in action.
- [ ] **Step 4:** `series_status` shows 1 episode, 5 scenes, PENDING. Pass = no validation error.

### Task 3: Render and review

- [ ] **Step 1:** `series_control start`; loop `series_wait(timeout_seconds=45)` until episode done (≈30 min).
- [ ] **Step 2:** `series_review` each scene's sampled frames against Review Focus 1–3. Regenerate failing scenes with fixed prompt + new seed (max 2 tries each; then keep the best take and trim in the cut).
- [ ] **Step 3:** Ask the user to check Thai dialogue + lip-sync on `/series`. Pass = user OK, or the named scenes regenerated.

### Task 4: Edit script and final cut

**Files:**
- Create: `docs/series-scripts/build_yogee_ad.py`

**Interfaces:**
- Consumes: `--series <series_id>`, scene clips from Task 3, `refs/product_front.png`.
- Produces: `outputs/ads/yogee-matrix/yogee-matrix-shopee.mp4`.

- [ ] **Step 1:** Implement `make_end_card(photo: Path, dur: float, dest: Path) -> None` — 1080×1920, blurred-and-darkened photo as background, sharp photo centred, slow zoompan push-in, diagonal light sweep (moving white gradient, `blend=screen`), soft glow.
- [ ] **Step 2:** Implement `grade(clip: Path, dest: Path) -> None` — scale/pad to 1080×1920, warm curves, light `noise=alls=6:allf=t`, 0.04 s audio edge fades; short white flash (`fade` in from white, 4 frames) at each cut.
- [ ] **Step 3:** Implement `main()` — grade 5 scenes, make 6 s end card, concat, burn ASS overlays: feature line pops one item at a time over the end card's first 3.5 s; price/CTA line from 3.5 s to end; small feature tag during scene 3 ("ชาร์จไว 22.5W") and scene 5 ("ปลั๊กในตัว"). End-card audio = last 2 s of scene 5 ambience looped/faded.
- [ ] **Step 4:** Run `backend/venv/Scripts/python.exe docs/series-scripts/build_yogee_ad.py --series <series_id>`. Pass = `ffprobe` shows 1080×1920, 38–42 s, one video + one audio stream.
- [ ] **Step 5:** Extract frames at the hook (1 s), each overlay window, and the end card; view them against Review Focus 1, 2, 4. Pass = Thai renders correctly, product matches photo.
- [ ] **Step 6:** Hand the file path to the user; ask them to watch with sound (Review Focus 5). Do not commit unless the user asks.
