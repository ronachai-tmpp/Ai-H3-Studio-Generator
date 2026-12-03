# YOGEE MATRIX power bank — Shopee ad video (design)

Date: 2026-11-30

## Intent

A vertical ad clip for a Shopee affiliate listing of the YOGEE MATRIX 10000 mAh power bank
(https://s.shopee.co.th/8KrUMfvUFN). The viewer should see a believable moment where the
product saves the day, then tap the basket. Thai dialogue, natural acting that does not read
as AI, cinematic look, a few effects that make the product stand out.

## Goals / non-goals / anti-goals

- Goals: hook in the first 3 s; show the three selling points (built-in lime-green cable,
  foldable AC prongs, LED % display) in real use; end on the real product with price and CTA.
- Non-goals: a multi-episode series, voice-over narration, background music baked into scenes.
- Anti-goals: product drawn wrong in the closing shot; garbled Thai text on screen;
  stiff "AI presenter" acting; claims the listing does not make (e.g. waterproof).

## Facts the ad may claim (from the listing)

10000 mAh, fast charge 22.5 W, built-in Type-C cable, foldable AC plug (90°), LED display in %,
can be taken on a plane, TIS (มอก.) certified, 63×29×88 mm. Price ฿828 (from ฿1,690).

## Approaches considered

- A. Drama only: every shot generated. Strongest mood, but product close-ups may drift.
- B. UGC selfie review: most "real person", not cinematic.
- C. Hybrid (picked by user): drama hook + real-use scenes generated with the product photo
  as reference, then a closing hero shot built in the edit from the real product photo.
  Picked because the closing sell shot stays 100% accurate while the story keeps the mood.

## Decided by the user

- Approach C. Situation: a hiking trip with friends.

## Story (≈40 s, 9:16)

Two friends hike up a misty mountain at dawn to catch the sea of mist.

| # | Mode | Len | What happens | Line (Thai) |
|---|------|-----|--------------|-------------|
| 1 | ref | 5 s | Hook. Close on her phone dying as the mist starts to glow. Handheld. | หญิง: "เฮ้ย ไม่นะ… แบตจะดับแล้ว หมอกกำลังมาเลยอ่ะ" |
| 2 | ref | 8 s | He pulls MATRIX from his backpack, unhooks the lime-green built-in cable, plugs it into her phone. | ชาย: "ใจเย็น ๆ เอานี่ไป สายอยู่ในตัวเลย" |
| 3 | ref | 5 s | Macro: LED display lights up, phone wakes. Her reaction. | หญิง: "เห้ย ขึ้นไวมาก!" |
| 4 | ref | 8 s | Sunrise over the sea of mist, she shoots photos, both laugh. | หญิง: "ทันพอดี! ถ่ายให้หน่อย ๆ" |
| 5 | ref | 8 s | Evening at the homestay: he flips out the AC prongs and plugs MATRIX straight into the wall. | ชาย: "ไม่ต้องพกหัวชาร์จแยกด้วยนะ ตัวเดียวจบ" |
| 6 | edit | 6 s | Hero shot from the real product photo: slow push-in, light sweep, glow; text pops for the features, price, CTA. | (no dialogue) |

## Claude's calls (correct any)

- Characters: two fictional Thai adults in their 20s from the naathai face gallery
  (her: casual hiker, him: calm friend), each with a fixed outfit repeated in every prompt.
- Product as a third "character" in h3-studio with two reference images: screenshot 200640
  (front, clean) and a crop of screenshot 200739 showing only the device with prongs out
  (Thai marketing text cropped away so it does not leak into the clip).
- Render: h3-studio series, one episode, 9:16, 0.75 MP, run_mode review, new seed on every
  regenerate. Each scene prompt opens with a dense location description, ends with
  "No subtitles"; spoken lines go into the soundscape field to avoid burned-in subtitles.
- Natural acting: handheld camera, real morning light, short lines with Thai interjections,
  pauses and glances instead of posing to camera.
- Scenes carry ambience and dialogue only (non_diegetic_music "none"), so the cut has no
  jarring music jumps. User adds a trending track inside the Shopee Video app when posting.
- Edit with ffmpeg: cut scenes, light film grain + warm grade for a cinematic look, flash
  transitions, Thai text overlays (font: Leelawadee UI) for "ปลั๊กในตัว • สายในตัว •
  ชาร์จไว 22.5W • จอบอก %" and "฿828 (ปกติ ฿1,690) — กดตะกร้าเลย".
- Output: `outputs/ads/yogee-matrix/yogee-matrix-shopee.mp4` (1080×1920 upscale of the cut).

## Left to the builder

Exact prompt wording, seeds, overlay timing, which take of each scene to keep.

## Checks

- Review frames of every scene for face and product drift before the cut.
- The user checks Thai dialogue and lip-sync on the /series page (Claude cannot hear audio).
