"""Round 2 (AUTOMATIC, clearly labelled): apply the machine-checkable rules of guideline v1 to an
annotator's own Round 1 file. This is NOT a human Round 2 — reports must say "v1 (áp quy tắc tự động)".

Rules applied
    CR-T015-01  one bbox per traffic-light housing: light boxes of one frame that touch or lie within
                PAD (fraction of the smaller box) of each other are merged into their union box, then
                re-linked into tracks.
    color       traffic_light.color read from pixels (bright, saturated pixels -> red / yellow / green;
                too few -> unknown), smoothed per track with a 3-frame majority to avoid flicker.
Rules NOT applied (need a human eye): CR-04 back-facing signs, CR-05 bus-stop sign, CR-06 drivable
through vehicles, traffic_sign.group, lane / crosswalk drawing.

Usage: python code/round2_auto.py cvat_export/XeBayTestNa_c10_ann2.xml [--frames frames] [--out ...]
       default output: cvat_export/round2_auto/<name>_r2auto.xml
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cvat_io import Annotation, Shape, Track, load, save  # noqa: E402
from prelabel_sam3 import link  # noqa: E402

PAD = 0.25
MIN_PIXELS = 6


def merge_boxes(boxes):
    """Union-find over boxes whose PAD-expanded rectangles intersect; returns list of (union_box, members)."""
    n = len(boxes)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            a, b = boxes[i], boxes[j]
            pad = PAD * min((a[1] - a[0]).min(), (b[1] - b[0]).min())
            if (a[0, 0] - pad <= b[1, 0] and b[0, 0] - pad <= a[1, 0] and
                    a[0, 1] - pad <= b[1, 1] and b[0, 1] - pad <= a[1, 1]):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return [(np.array([np.min([boxes[k][0] for k in g], 0), np.max([boxes[k][1] for k in g], 0)]), g)
            for g in groups.values()]


def light_color(img, box) -> str:
    (x1, y1), (x2, y2) = np.round(box).astype(int)
    crop = img[max(y1, 0):max(y2, y1 + 1), max(x1, 0):max(x2, x1 + 1)]
    if crop.size == 0:
        return "unknown"
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    lit = (v > 170) & (s > 90)
    if lit.sum() < MIN_PIXELS:
        return "unknown"
    hues = h[lit]
    votes = {"red": ((hues < 12) | (hues > 165)).sum(), "yellow": ((hues >= 12) & (hues < 35)).sum(),
             "green": ((hues >= 40) & (hues < 100)).sum()}
    best = max(votes, key=votes.get)
    return best if votes[best] >= MIN_PIXELS else "unknown"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("xml")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--out")
    args = ap.parse_args()

    src = Path(args.xml)
    ann = load(str(src))
    clip = src.stem.split("_")[1]
    imgs = sorted(Path(args.frames, clip).glob("*.jpg"))
    out = Path(args.out) if args.out else src.parent / "round2_auto" / f"{src.stem}_r2auto.xml"
    out.parent.mkdir(parents=True, exist_ok=True)

    keep = {tid: t for tid, t in ann.tracks.items() if t.label != "traffic_light"}
    light_tracks = [t for t in ann.tracks.values() if t.label == "traffic_light"]
    before = sum(len(t.shapes) for t in light_tracks)

    # CR-01: merge per frame, then re-link
    frames_dets = {}
    for f in range(ann.n_frames):
        boxes = [t.shapes[f].points for t in light_tracks if f in t.shapes]
        frames_dets[f] = [("traffic_light", "box", ub, 1.0) for ub, _ in merge_boxes(boxes)]
    relinked = link(frames_dets, ann.n_frames)

    # colour from pixels, 3-frame majority per track
    next_id = max(ann.tracks, default=-1) + 1
    new_tracks = dict(keep)
    for t in relinked:
        fr = sorted(t["shapes"])
        raw = {f: light_color(cv2.imread(str(imgs[f])), t["shapes"][f]) for f in fr}
        shapes = {}
        for i, f in enumerate(fr):
            window = [raw[g] for g in fr[max(0, i - 1): i + 2]]
            col = Counter(window).most_common(1)[0][0]
            shapes[f] = Shape("box", t["shapes"][f], attrs={"color": col})
        new_tracks[next_id] = Track(next_id, "traffic_light", shapes)
        next_id += 1

    res = Annotation(new_tracks, ann.width, ann.height, ann.n_frames)
    save(res, str(out), src.stem)
    after = [s for t in new_tracks.values() if t.label == "traffic_light" for s in t.shapes.values()]
    print(f"{src.name}: traffic_light {len(light_tracks)} track/{before} nhãn → "
          f"{sum(t.label == 'traffic_light' for t in new_tracks.values())} track/{len(after)} nhãn; "
          f"màu {dict(Counter(s.attrs['color'] for s in after))} → {out}")


if __name__ == "__main__":
    main()
