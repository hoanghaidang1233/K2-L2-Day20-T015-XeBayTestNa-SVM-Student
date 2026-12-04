"""Pick N random 4 s segments spread over one long CC video, download only those segments, write sources.csv.

The video is split into N equal bins (skipping intro/outro); one random start is drawn per bin,
so clips are spread over the whole drive. Seeded, so the choice is reproducible.

Usage: python code/pick_segments.py URL --duration 2837 [--n 10] [--seed 20] [--skip 60]
Writes raw/c01.mp4 ... (each file already starts at the chosen time) and sources.csv.
Run cut_frames.py afterwards with --pre-cut.
"""
import argparse
import csv
import random
import shutil
import subprocess
from pathlib import Path

CLIP_SEC = 4
PAD = 1  # download 1 s extra so the 4 s window is never short


def hms(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--duration", type=float, required=True, help="video length in seconds")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20)
    ap.add_argument("--skip", type=float, default=60, help="seconds skipped at start and end (intro/outro)")
    ap.add_argument("--channel", default="")
    ap.add_argument("--licence", default="CC BY")
    ap.add_argument("--raw", default="raw")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    lo, hi = args.skip, args.duration - args.skip
    width = (hi - lo) / args.n
    starts = [int(lo + i * width + rng.uniform(0, width - CLIP_SEC - PAD)) for i in range(args.n)]

    ytdlp = shutil.which("yt-dlp") or "yt-dlp"
    raw = Path(args.raw)
    raw.mkdir(exist_ok=True)
    rows = []
    for i, s in enumerate(starts, 1):
        cid = f"c{i:02d}"
        out = raw / f"{cid}.mp4"
        if not out.exists():
            print(f"{cid}: {hms(s)} -> {out}", flush=True)
            subprocess.run(
                [ytdlp, "-q", "--no-warnings",
                 "-f", "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]",
                 "--download-sections", f"*{s}-{s + CLIP_SEC + PAD}", "--force-keyframes-at-cuts",
                 "-o", str(out), args.url],
                check=True,
            )
        rows.append({
            "clip_id": cid, "video_file": out.name, "source_type": "creative_commons",
            "url_or_owner": f"{args.url} ({args.channel})" if args.channel else args.url,
            "licence_or_consent": args.licence, "recorded_date": "", "location": "Hà Nội",
            "start_time": hms(s), "scene": "", "conditions": "đêm", "overlap": "",
            "note": "cùng 1 video gốc; file raw đã cắt sẵn tại start_time",
        })

    with open("sources.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("sources.csv written; fill in 'scene' and mark 2 overlap clips after viewing the contact sheet")


if __name__ == "__main__":
    main()
