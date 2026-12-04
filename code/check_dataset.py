"""QCD-25 / QCD-27 checks on sources.csv and frames/.

Usage: python code/check_dataset.py --team teamA [--sources sources.csv] [--frames frames]
Exit code 1 if any problem is found.
"""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

REQUIRED = ["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
            "recorded_date", "location", "start_time", "scene", "conditions", "overlap", "note"]
SOURCE_TYPES = {"tu_quay", "dashcam_nguoi_than", "creative_commons"}
SCENES = ["giao lộ có đèn", "vạch rõ", "hẻm", "nhiều biển"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True)
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--frames", default="frames")
    args = ap.parse_args()
    problems = []

    with open(args.sources, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing_cols = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        rows = list(reader)
    if missing_cols:
        problems.append(f"sources.csv thiếu cột: {missing_cols}")

    # QCD-25: source + licence/consent
    for r in rows:
        cid = r.get("clip_id", "?")
        st = r.get("source_type", "").strip()
        if st not in SOURCE_TYPES:
            problems.append(f"QCD-25 {cid}: source_type '{st}' không hợp lệ")
        for col in ("url_or_owner", "licence_or_consent"):
            if not r.get(col, "").strip():
                problems.append(f"QCD-25 {cid}: thiếu {col}")
        if st == "creative_commons" and "cc" not in r.get("licence_or_consent", "").lower():
            problems.append(f"QCD-25 {cid}: creative_commons nhưng licence không ghi CC")

    # Data spec: distinct videos, 2 overlap clips, scene coverage
    vids = Counter(r.get("video_file", "").strip() for r in rows)
    dup = [v for v, n in vids.items() if n > 1]
    if dup:
        problems.append(f"Mỗi video chỉ lấy 1 đoạn, nhưng trùng: {dup}")
    n_overlap = sum(r.get("overlap", "").strip().lower() == "yes" for r in rows)
    if n_overlap != 2:
        problems.append(f"Cần đúng 2 overlap clip, đang có {n_overlap}")
    scene_text = " | ".join(r.get("scene", "").lower() for r in rows)
    for s in SCENES:
        n = scene_text.count(s)
        if n < 2:
            problems.append(f"Loại cảnh '{s}': cần >= 2, đang có {n}")

    # QCD-27: 20 frames, width 1280, naming/order, no duplicate frames
    name_re = re.compile(rf"^{re.escape(args.team)}_(c\d\d)_(\d{{3}})\.jpg$")
    hashes = {}
    for r in rows:
        cid = r.get("clip_id", "").strip()
        d = Path(args.frames) / cid
        files = sorted(d.glob("*.jpg")) if d.is_dir() else []
        if len(files) != 20:
            problems.append(f"QCD-27 {cid}: {len(files)} frame (cần 20)")
        expected = [f"{args.team}_{cid}_{i:03d}.jpg" for i in range(1, 21)]
        if files and [p.name for p in files] != expected[: len(files)]:
            bad = [p.name for p in files if not name_re.match(p.name)]
            problems.append(f"QCD-27 {cid}: tên/thứ tự sai, ví dụ {bad[:3] or [p.name for p in files[:3]]}")
        for p in files:
            with Image.open(p) as im:
                if im.width != 1280:
                    problems.append(f"QCD-27 {p.name}: rộng {im.width}px (cần 1280)")
            h = hashlib.md5(p.read_bytes()).hexdigest()
            if h in hashes:
                problems.append(f"QCD-27 frame trùng: {p.name} == {hashes[h]}")
            hashes[h] = p.name

    total = sum(len(list((Path(args.frames) / r.get("clip_id", "").strip()).glob("*.jpg"))) for r in rows)
    print(f"{len(rows)} clip, {total} frame")
    if problems:
        print(f"{len(problems)} vấn đề:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("OK: đạt QCD-25 / QCD-27 và yêu cầu dữ liệu")


if __name__ == "__main__":
    main()
