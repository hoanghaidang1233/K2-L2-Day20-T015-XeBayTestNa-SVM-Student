"""Task 0: cut 20 frames (4 s @ 5 fps, width 1280) per clip from sources.csv and build contact sheets.

Usage: python code/cut_frames.py --team teamA [--sources sources.csv] [--raw raw] [--out frames]
Uses ffmpeg if it is on PATH (same command as the lab sheet), otherwise falls back to OpenCV.
Clips with no source_type or licence_or_consent are skipped (lab rule: no source -> no labelling).
"""
import argparse
import csv
import shutil
import subprocess
from pathlib import Path

from PIL import Image

N_FRAMES, FPS, WIDTH = 20, 5, 1280


def to_seconds(hms: str) -> float:
    parts = [float(p) for p in hms.strip().split(":")]
    sec = 0.0
    for p in parts:
        sec = sec * 60 + p
    return sec


def cut_ffmpeg(video: Path, start: str, out_pattern: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-ss", start, "-i", str(video),
         "-vf", f"fps={FPS},scale={WIDTH}:-2", "-frames:v", str(N_FRAMES), "-q:v", "2",
         str(out_pattern)],
        check=True,
    )


def cut_opencv(video: Path, start: str, out_dir: Path, prefix: str) -> None:
    import cv2

    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV cannot open {video}")
    t0 = to_seconds(start)
    for i in range(N_FRAMES):
        cap.set(cv2.CAP_PROP_POS_MSEC, (t0 + i / FPS) * 1000)
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError(f"{video}: cannot read frame at {t0 + i / FPS:.2f}s")
        h, w = frame.shape[:2]
        new_h = round(h * WIDTH / w / 2) * 2
        frame = cv2.resize(frame, (WIDTH, new_h), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out_dir / f"{prefix}_{i + 1:03d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
    cap.release()


def contact_sheet(images: list[Path], out: Path, cols: int = 5, thumb_w: int = 256) -> None:
    thumbs = []
    for p in images:
        im = Image.open(p).convert("RGB")
        im.thumbnail((thumb_w, thumb_w * 2))
        thumbs.append(im)
    th = max(t.height for t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * th), "black")
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * thumb_w, (i // cols) * th))
    sheet.save(out, quality=90)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True)
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--out", default="frames")
    ap.add_argument("--pre-cut", action="store_true",
                    help="raw files already start at start_time (made by pick_segments.py): cut from 0")
    args = ap.parse_args()

    use_ffmpeg = shutil.which("ffmpeg") is not None
    print("backend:", "ffmpeg" if use_ffmpeg else "opencv")
    out_root = Path(args.out)
    sheets = []

    with open(args.sources, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        cid = row["clip_id"].strip()
        if not row["source_type"].strip() or not row["licence_or_consent"].strip():
            print(f"[skip] {cid}: thiếu source_type hoặc licence_or_consent")
            continue
        video = Path(args.raw) / row["video_file"].strip()
        if not video.exists():
            print(f"[skip] {cid}: không thấy {video}")
            continue
        clip_dir = out_root / cid
        clip_dir.mkdir(parents=True, exist_ok=True)
        for old in clip_dir.glob("*.jpg"):
            old.unlink()
        prefix = f"{args.team}_{cid}"
        start = "00:00:00" if args.pre_cut else (row["start_time"].strip() or "00:00:00")
        if use_ffmpeg:
            cut_ffmpeg(video, start, clip_dir / f"{prefix}_%03d.jpg")
        else:
            cut_opencv(video, start, clip_dir, prefix)
        imgs = sorted(clip_dir.glob("*.jpg"))
        print(f"[ok]   {cid}: {len(imgs)} frame")
        sheet = clip_dir.parent / f"contact_{cid}.jpg"
        contact_sheet(imgs, sheet)
        sheets.append((cid, imgs))

    # One overall contact sheet: first, middle, last frame of every clip (one row per clip).
    if sheets:
        picks = [p for _, imgs in sheets for p in (imgs[0], imgs[len(imgs) // 2], imgs[-1])]
        contact_sheet(picks, Path("contact_sheet.jpg"), cols=3)
        print("contact_sheet.jpg written")


if __name__ == "__main__":
    main()
