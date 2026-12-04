"""Task 3 / Task 6: automatic track checks + random QC sample sheet.

Usage
    python code/qc_tracks.py cvat_export/XeBayTestNa_c0*_ann*.xml [--sample 60 --seed 1 --sheet reports/qc2_sheet.csv]

Checks (Phiếu QC 2 mở rộng)
    QCV-22  flicker: attribute changes and reverts within <= 2 consecutive frames
    QCV-23  jitter: a shape jumps > 10 px away from the straight path between its two neighbours
            (|p[f] - (p[f-1] + p[f+1]) / 2| > 10 px), i.e. a jump the car's own motion does not explain
    QCV-24  track gap: a track disappears (outside) and reappears inside the clip -> check that the
            occlusion rule in the guideline was applied (same object? occluded flag set?)
--sample draws N random (track, frame) labels over all files and writes a QC sheet whose
qc_code / severity / note columns the reviewer fills in; then run code/qc_decide.py on it.
"""
from __future__ import annotations

import argparse
import sys
import csv
import glob
import random
from pathlib import Path

import numpy as np

from cvat_io import ATTRS, load, resample

JITTER_PX = 10.0


def anchor(shape) -> np.ndarray:
    """Points used to measure motion: box -> 2 corners, polygon/polyline -> 20 resampled points."""
    if shape.kind == "box":
        return shape.points
    pts = shape.points if shape.kind == "polyline" else np.vstack([shape.points, shape.points[:1]])
    return resample(pts, 20)


def check(path: str):
    ann = load(path)
    clip = Path(path).stem
    issues = []
    for t in ann.tracks.values():
        frames = sorted(t.shapes)
        # QCV-22 flicker
        for name in ATTRS:
            for i in range(1, len(frames) - 1):
                f0, f1 = frames[i - 1], frames[i]
                v0, v1 = t.shapes[f0].attr(name), t.shapes[f1].attr(name)
                if f1 != f0 + 1 or v1 == v0 or v1 is None:
                    continue
                for k in range(i + 1, min(i + 3, len(frames))):
                    if frames[k] != frames[k - 1] + 1:
                        break
                    if t.shapes[frames[k]].attr(name) == v0:
                        issues.append((clip, t.id, t.label, f1, "QCV-22", f"{name}: {v0}→{v1}→{v0}"))
                        break
        # QCV-23 jitter
        for i in range(1, len(frames) - 1):
            fa, fb, fc = frames[i - 1], frames[i], frames[i + 1]
            if fc - fa != 2:
                continue
            a, b, c = (anchor(t.shapes[f]) for f in (fa, fb, fc))
            if not (a.shape == b.shape == c.shape):
                continue
            dev = float(np.linalg.norm(b - (a + c) / 2, axis=1).mean())
            if dev > JITTER_PX:
                issues.append((clip, t.id, t.label, fb, "QCV-23", f"lệch {dev:.1f}px so với 2 frame bên cạnh"))
        # QCV-24 gaps
        for f0, f1 in zip(frames, frames[1:]):
            if f1 - f0 > 1:
                issues.append((clip, t.id, t.label, f0 + 1, "QCV-24",
                               f"track mất {f1 - f0 - 1} frame ({f0 + 2:03d}–{f1:03d}) rồi hiện lại"))
    return ann, clip, issues


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sheet", default="reports/qc2_sheet.csv")
    args = ap.parse_args()
    files = [f for p in args.files for f in (glob.glob(p) or [p])]

    all_issues, population, hints = [], [], {}
    for path in files:
        ann, clip, issues = check(path)
        all_issues += issues
        population += [(clip, t.id, t.label, f) for t in ann.tracks.values() for f in t.shapes]
        for t in ann.tracks.values():
            for f, sh in t.shapes.items():
                hint = {"traffic_light": ("color", "unknown"), "traffic_sign": ("group", "cam")}.get(t.label)
                if hint and sh.attr(hint[0]) == hint[1]:
                    hints[(clip, t.id, f)] = f"{hint[0]}={hint[1]} (giá trị mặc định pre-label — kiểm lại)"

    print(f"{len(files)} file, {len(population)} nhãn (track × frame), {len(all_issues)} lỗi tự phát hiện\n")
    print("| Clip | Track | Lớp | Frame | Mã | Chi tiết |\n|---|---|---|---|---|---|")
    for clip, tid, label, f, code, msg in all_issues:
        print(f"| {clip} | {tid} | `{label}` | {f + 1:03d} | {code} | {msg} |")

    if args.sample:
        rng = random.Random(args.seed)
        sample = rng.sample(population, min(args.sample, len(population)))
        auto = {(c, t, f): code for c, t, _, f, code, _ in all_issues}
        Path(args.sheet).parent.mkdir(parents=True, exist_ok=True)
        with open(args.sheet, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["sample_id", "clip", "track_id", "label", "frame", "auto_flag", "hint", "qc_code", "severity", "note"])
            for k, (clip, tid, label, f) in enumerate(sorted(sample), 1):
                w.writerow([f"S{k:03d}", clip, tid, label, f"{f + 1:03d}", auto.get((clip, tid, f), ""),
                            hints.get((clip, tid, f), ""), "", "", ""])
        print(f"\nĐã ghi {len(sample)} nhãn mẫu vào {args.sheet}: reviewer điền qc_code (để trống nếu đúng), "
              f"severity (nặng/chính/nhẹ) và note.")


if __name__ == "__main__":
    main()
