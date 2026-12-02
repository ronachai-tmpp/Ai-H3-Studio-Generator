"""Cut the Baby Shark dance video: 11 rendered clips trimmed to the song's sections, joined, muxed with the mp3.

Sections: intro 0-INTRO_END, VERSES equal verses up to SUNG_END, then the outro to the end of the song.
Clip n of the episode covers section n, trimmed from its start; clips are scaled to 1080x1920 at 30 fps.

Usage:
  backend/venv/Scripts/python.exe docs/series-scripts/build_baby_shark.py --series <series_id>
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "outputs"
SONG = Path(r"C:\Users\zzz\Downloads\Baby Shark ｜ Animal Songs ｜ PINKFONG Songs for Children.mp3")
INTRO_END = 10.32
SUNG_END = 105.17
VERSES = 9
W, H, FPS = 1080, 1920, 30
OUT = OUTPUTS / "videos" / "baby-shark" / "baby-shark-dance.mp4"
TOTAL_TOLERANCE = 0.1


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], check=True, capture_output=True,
                         text=True).stdout.strip()
    return float(out)


def section_bounds(total: float, intro_end: float, sung_end: float,
                   verses: int) -> list[tuple[float, float]]:
    """Intro, `verses` equal verses between intro_end and sung_end, then the outro; edges are shared."""
    if not 0 < intro_end < sung_end < total:
        raise ValueError(f"need 0 < intro_end < sung_end < total, got {intro_end}, {sung_end}, {total}")
    if verses < 1:
        raise ValueError("verses must be >= 1")
    step = (sung_end - intro_end) / verses
    edges = [0, intro_end] + [intro_end + i * step for i in range(1, verses)] + [sung_end, total]
    return list(zip(edges[:-1], edges[1:]))


def trim_clip(clip: Path, length: float, dest: Path) -> None:
    """Take the first `length` seconds, scale to 1080x1920 at 30 fps, drop the audio."""
    vf = (f"trim=duration={length:.6f},setpts=PTS-STARTPTS,"
          f"scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf", vf, "-an",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", str(dest)])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", required=True)
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    series_json = OUTPUTS / "series" / args.series / "series.json"
    if not series_json.exists():
        raise SystemExit(f"series not found: {series_json}")
    series = json.loads(series_json.read_text("utf-8"))
    episode = next((e for e in series["episodes"] if e["number"] == args.episode), None)
    if episode is None:
        raise SystemExit(f"episode {args.episode} not found in series {args.series}")

    total = probe_duration(SONG)
    sections = section_bounds(total, INTRO_END, SUNG_END, VERSES)
    clips = {s["index"]: OUTPUTS / s["video_path"] for s in episode["scenes"] if s.get("video_path")}
    if len(episode["scenes"]) != len(sections) or len(clips) != len(sections):
        raise SystemExit(f"episode needs exactly {len(sections)} scenes with a rendered clip, "
                         f"found {len(episode['scenes'])} scenes / {len(clips)} clips")
    missing = [n for n, p in sorted(clips.items()) if not p.exists()]
    if missing:
        raise SystemExit(f"clip files missing for scenes {missing}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        files, video_total = [], 0.0
        for n, (a, b) in zip(sorted(clips), sections):
            length = b - a
            have = probe_duration(clips[n])
            if have < length:
                raise SystemExit(f"scene {n} clip {have:.2f}s shorter than section {length:.2f}s")
            f = tmp / f"s{n:02d}.mp4"
            trim_clip(clips[n], length, f)
            video_total += probe_duration(f)
            files.append(f)
        if abs(video_total - total) > TOTAL_TOLERANCE:
            raise SystemExit(f"video total {video_total:.2f}s differs from song {total:.2f}s "
                             f"by more than {TOTAL_TOLERANCE}s")
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{f.as_posix()}'\n" for f in files), encoding="utf-8")
        joined = tmp / "joined.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-c", "copy", str(joined)])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-i", str(SONG),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", str(out)])
    print(f"wrote {out} · {len(sections)} sections · {video_total:.1f}s")


if __name__ == "__main__":
    main()
