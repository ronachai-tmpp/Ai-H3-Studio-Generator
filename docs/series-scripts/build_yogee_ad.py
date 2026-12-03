"""Cut the YOGEE MATRIX Shopee ad from the rendered series scenes plus a product end card.

Story scenes are graded (warm, light grain, vignette), joined with a short white flash at each
cut, then a 6 s hero end card made from the real product photo is appended. Thai overlays are
burned in with libass (Thai shaping via HarfBuzz), as in cut_episode.py.

Usage:
  backend/venv/Scripts/python.exe docs/series-scripts/build_yogee_ad.py --series yogee-matrix-6d02ba
  # optional per-scene trim, seconds:  --trim 1=0:4.6 --trim 4=0.5:8
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "outputs"
AD_DIR = OUTPUTS / "ads" / "yogee-matrix"
PRODUCT = AD_DIR / "refs" / "product_front.png"
OUT = AD_DIR / "yogee-matrix-shopee.mp4"
W, H, FPS = 1080, 1920, 24
EDGE_FADE = 0.04   # audio fade at every cut, removes clicks
FLASH = 0.17       # white flash at the start of every scene after the first
END_DUR = 6.0
FONT_DIR = "C\\:/Windows/Fonts"

FEATURES = ["ปลั๊กในตัว", "สายในตัว", "ชาร์จไว 22.5W", "จอบอก %"]   # spec copy, split on " • "
CTA = "฿828 (ปกติ ฿1,690) — กดตะกร้าเลย"
SCENE_TAGS = {3: "ชาร์จไว 22.5W", 5: "ปลั๊กในตัว"}


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], check=True, capture_output=True,
                         text=True).stdout.strip()
    return float(out)


def grade(clip: Path, start: float, end: float, flash: bool, dest: Path) -> float:
    """Trim, upscale to 1080x1920 and give one scene the cinematic look; return its duration."""
    dur = end - start
    vf = (f"trim=start={start}:end={end},setpts=PTS-STARTPTS,"
          f"scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,"
          "eq=contrast=1.06:saturation=1.08,"
          "colorbalance=rs=0.04:gs=0.01:bs=-0.04:rh=0.03:bh=-0.03,"
          "vignette=angle=PI/5,noise=alls=6:allf=t")
    if flash:
        vf += f",fade=t=in:st=0:d={FLASH}:color=white"
    af = (f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,aresample=48000,"
          f"afade=t=in:d={EDGE_FADE},afade=t=out:st={dur - EDGE_FADE:.3f}:d={EDGE_FADE}")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf", vf, "-af", af,
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(dest)])
    return dur


def make_end_card(photo: Path, ambience: Path, amb_end: float, dest: Path, tmp: Path) -> None:
    """Hero shot of the real product photo: blurred backdrop, lime glow, slow push-in, light sweeps.

    Audio is the 2 s of `ambience` (scene 5 room tone) before `amb_end` (the scene's trimmed end),
    repeated four times with 0.4 s crossfades so the loop has no seam, then faded out.
    """
    glow = tmp / "glow.png"
    band = tmp / "band.png"
    # radial lime glow behind the product, and one soft vertical light band for the sweeps
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{W}:d=1",
         "-vf", "format=rgba,geq=r=182:g=240:b=0:"
                "a='255*0.55*exp(-(pow(X-W/2,2)+pow(Y-H/2,2))/(2*pow(W/4.5,2)))'",
         "-frames:v", "1", str(glow)])
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=260x{H + 600}:d=1",
         "-vf", "format=rgba,geq=r=255:g=255:b=255:a='255*0.6*exp(-pow(X-W/2,2)/(2*pow(W/7,2)))',"
                "rotate=0.35:c=none:ow=rotw(0.35):oh=roth(0.35)",
         "-frames:v", "1", str(band)])
    amb_start = max(amb_end - 2.0, 0.0)
    sweep_x = (f"if(lt(t,3),-overlay_w+(t-0.3)*{(W + 900) / 1.3:.1f},"
               f"-overlay_w+(t-3.7)*{(W + 900) / 1.3:.1f})")
    fc = (
        # backdrop from the photo's empty top-left corner: a pale mint wash without a product blob
        f"[0:v]crop=iw/8:ih/8:4:4,scale={W}:{H},boxblur=30:2,setsar=1[bg];"
        f"[bg][1:v]overlay=x=(W-w)/2:y=(H-h)/2-200[bgg];"
        # full-width photo with feathered top/bottom edges so it melts into its own blurred copy
        f"[0:v]scale=w='{W}*(1+0.05*t/{END_DUR})':h=-1:eval=frame:flags=lanczos,format=rgba,"
        f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,min(Y,H-Y)/110)'[fg];"
        f"[bgg][fg]overlay=x=(W-w)/2:y=(H-h)/2-200:eval=frame[card];"
        f"[card][2:v]overlay=x='{sweep_x}':y=-300:eval=frame,"
        f"fps={FPS},format=yuv420p,noise=alls=4:allf=t,"
        f"fade=t=in:st=0:d={FLASH}:color=white[v];"
        f"[3:a]atrim=start={amb_start:.3f}:end={amb_end:.3f},asetpts=PTS-STARTPTS,"
        f"aresample=48000,asplit=4[t0][t1][t2][t3];"
        f"[t0][t1]acrossfade=d=0.4[x1];[x1][t2]acrossfade=d=0.4[x2];"
        f"[x2][t3]acrossfade=d=0.4,apad,atrim=end={END_DUR},volume=0.6,"
        f"afade=t=in:d=0.3,afade=t=out:st={END_DUR - 1.5}:d=1.5[a]"
    )
    run(["ffmpeg", "-y", "-v", "error",
         "-loop", "1", "-t", str(END_DUR), "-i", str(photo),
         "-loop", "1", "-t", str(END_DUR), "-i", str(glow),
         "-loop", "1", "-t", str(END_DUR), "-i", str(band),
         "-i", str(ambience),
         "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(END_DUR),
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(dest)])


def ass_time(t: float) -> str:
    h, rem = divmod(max(t, 0.0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(starts: dict[int, tuple[float, float]], end_start: float, dest: Path) -> None:
    """Scene tags during the story, then feature pops and the price/CTA over the end card."""
    pop = r"{\fad(120,200)\fscx55\fscy55\t(0,180,\fscx100\fscy100)}"
    styles = [
        # name, size, primary, outline, back, bold, borderstyle, outline w, shadow, align, marginV
        ("Tag", 62, "&H00FFFFFF", "&H0000F0B6", "&H96000000", 1, 3, 14, 0, 2, round(H * 0.24)),
        ("Title", 92, "&H001A1A1A", "&H00FFFFFF", "&H00000000", 1, 1, 5, 0, 8, round(H * 0.07)),
        ("Feat", 76, "&H001A1A1A", "&H00FFFFFF", "&H00000000", 1, 1, 6, 0, 2, 0),
        ("Cta", 64, "&H00FFFFFF", "&H002D4DEE", "&H002D4DEE", 1, 3, 18, 0, 2, round(H * 0.12)),
    ]
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, "
             "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV"]
    for n, fs, pc, oc, bc, b, bs, o, sh, al, mv in styles:
        lines.append(f"Style: {n},Leelawadee UI,{fs},{pc},{oc},{bc},{b},{bs},{o},{sh},{al},60,60,{mv}")
    lines += ["", "[Events]", "Format: Layer, Start, End, Style, Text"]

    def cue(a: float, b: float, style: str, text: str) -> None:
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},{text}")

    for scene, text in SCENE_TAGS.items():
        if scene in starts:
            a, b = starts[scene]
            cue(a + 0.8, min(a + 3.6, b - 0.1), "Tag", pop + text)
    t0 = end_start
    cue(t0 + 0.3, t0 + END_DUR, "Title", r"{\fad(200,0)}YOGEE MATRIX 10000mAh")
    for i, text in enumerate(FEATURES):   # stacked under the product, one pop every 0.6 s
        y = round(H * 0.67) + i * 104
        cue(t0 + 0.5 + 0.6 * i, t0 + 3.6, "Feat", rf"{{\an5\pos({W // 2},{y})}}" + pop + text)
    cue(t0 + 3.6, t0 + END_DUR, "Cta", pop + CTA)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


def parse_trims(items: list[str]) -> dict[int, tuple[float, float]]:
    trims = {}
    for item in items:
        scene, span = item.split("=")
        a, b = span.split(":")
        trims[int(scene)] = (float(a), float(b))
    return trims


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", required=True)
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--trim", action="append", default=[], help="scene=start:end in seconds")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    series = json.loads((OUTPUTS / "series" / args.series / "series.json").read_text("utf-8"))
    episode = next(e for e in series["episodes"] if e["number"] == args.episode)
    clips = {s["index"]: OUTPUTS / s["video_path"] for s in episode["scenes"] if s.get("video_path")}
    if len(clips) != len(episode["scenes"]) or not all(p.exists() for p in clips.values()):
        raise SystemExit("not every scene has a rendered clip yet")
    trims = parse_trims(args.trim)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        files, starts, t = [], {}, 0.0
        unknown = set(trims) - set(clips)
        if unknown:
            raise SystemExit(f"--trim names scenes that do not exist: {sorted(unknown)}")
        for n in sorted(clips):
            length = probe_duration(clips[n])
            a, b = trims.get(n, (0.0, length))
            b = min(b, length)
            if not 0 <= a < b:
                raise SystemExit(f"--trim for scene {n} must satisfy 0 <= start < end <= {length:.2f}")
            f = tmp / f"s{n:02d}.mp4"
            dur = grade(clips[n], a, b, flash=bool(files), dest=f)
            files.append(f)
            starts[n] = (t, t + dur)
            last_end = b
            t += dur
        card = tmp / "end.mp4"
        last = max(clips)
        make_end_card(PRODUCT, clips[last], last_end, card, tmp)
        files.append(card)
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{f.as_posix()}'\n" for f in files), encoding="utf-8")
        joined = tmp / "joined.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-c", "copy", str(joined)])
        ass = tmp / "overlays.ass"
        write_ass(starts, t, ass)
        ass_arg = ass.as_posix().replace(":", "\\:")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(joined),
             "-vf", f"ass='{ass_arg}':fontsdir='{FONT_DIR}'",
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
             "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print(f"wrote {out} · {len(clips)} scenes + end card · {t + END_DUR:.1f}s")


if __name__ == "__main__":
    main()
