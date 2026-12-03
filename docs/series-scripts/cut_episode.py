"""Cut one episode from rendered series clips, following the `edit` plan of the shot builder.

Each plan block has one audio window (from its base shot) and one or more picture windows;
pictures from insert shots are laid over the base shot while the base audio keeps playing.
Overlay text is burned in with libass (Thai shaping via HarfBuzz).

Usage:
  python docs/series-scripts/cut_episode.py --series v3-ep3-8b7642 --series-episode 1 \
      --plan EP3 --out outputs/series/v3-ep3-8b7642/export/EP03-v3.mp4
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "outputs"
PLAN = Path(__file__).with_name("pak-wa-mai-ep1-3-v3.json")
FPS = 24
EDGE_FADE = 0.04  # short audio fade at every block edge, removes clicks at hard cuts
FONT_DIR = "C\\:/Windows/Fonts"


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe_size(path: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout.strip()
    w, h = out.split(",")
    return int(w), int(h)


def cut_block(block: dict, clips: dict[int, Path], size: tuple[int, int], dest: Path) -> float:
    """Render one block to its own file; return its duration."""
    shots = sorted({p["shot"] for p in block["picture"]} | {block["audio"]["shot"]})
    idx = {n: i for i, n in enumerate(shots)}
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for n in shots:
        cmd += ["-i", str(clips[n])]
    w, h = size
    parts = []
    for k, p in enumerate(block["picture"]):
        parts.append(f"[{idx[p['shot']]}:v]trim=start={p['in']}:end={p['out']},setpts=PTS-STARTPTS,"
                     f"scale={w}:{h},fps={FPS},setsar=1[v{k}]")
    n_pics = len(block["picture"])
    parts.append("".join(f"[v{k}]" for k in range(n_pics)) + f"concat=n={n_pics}:v=1:a=0[v]")
    a = block["audio"]
    dur = a["out"] - a["in"]
    parts.append(f"[{idx[a['shot']]}:a]atrim=start={a['in']}:end={a['out']},asetpts=PTS-STARTPTS,"
                 f"aresample=48000,afade=t=in:d={EDGE_FADE},"
                 f"afade=t=out:st={dur - EDGE_FADE:.3f}:d={EDGE_FADE}[a]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(dest)]
    run(cmd)
    return dur


def ass_time(t: float) -> str:
    h, rem = divmod(max(t, 0.0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(cues: list[tuple[float, float, str]], size: tuple[int, int], dest: Path) -> None:
    w, h = size
    fs = round(h * 0.04)
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, "
             "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
             f"Style: Card,Leelawadee UI,{fs},&H00FFFFFF,&H00000000,&H80000000,1,1,"
             # bottom-center, above the area that phone apps cover with captions and buttons;
             # a top card sat on the actor's forehead in close-ups
             f"{round(fs * 0.08)},{round(fs * 0.05)},2,60,60,{round(h * 0.24)}", "",
             "[Events]", "Format: Layer, Start, End, Style, Text"]
    for start, end, text in cues:
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Card,"
                     f"{{\\fad(250,250)}}{text}")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", required=True)
    ap.add_argument("--series-episode", type=int, required=True)
    ap.add_argument("--plan", required=True, help="episode key in the plan JSON, e.g. EP3")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    series = json.loads((OUTPUTS / "series" / args.series / "series.json").read_text("utf-8"))
    episode = next(e for e in series["episodes"] if e["number"] == args.series_episode)
    clips = {s["index"]: OUTPUTS / s["video_path"] for s in episode["scenes"]}
    missing = [n for n, p in clips.items() if not p.exists()]
    if missing:
        raise SystemExit(f"missing clips for scenes {missing}")
    blocks = json.loads(PLAN.read_text("utf-8"))[args.plan]["edit"]
    size = probe_size(clips[1])

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        files, cues, t = [], [], 0.0
        for i, block in enumerate(blocks):
            f = tmp / f"b{i:02d}.mp4"
            dur = cut_block(block, clips, size, f)
            files.append(f)
            if block["overlay"]:
                if i == len(blocks) - 1 and i > 0:
                    cues.append((t + max(dur - 3.0, 0.0), t + dur, block["overlay"]))
                else:
                    cues.append((t + 0.2, t + min(2.8, dur), block["overlay"]))
            t += dur
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{f.as_posix()}'\n" for f in files), encoding="utf-8")
        joined = tmp / "joined.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-c", "copy", str(joined)])
        ass = tmp / "cards.ass"
        write_ass(cues, size, ass)
        ass_arg = ass.as_posix().replace(":", "\\:")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(joined),
             "-vf", f"ass='{ass_arg}':fontsdir='{FONT_DIR}'",
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
             "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print(f"wrote {out} · {len(blocks)} blocks · "
          f"{sum(len(b['picture']) for b in blocks)} pictures · {t:.1f}s")


if __name__ == "__main__":
    main()
