"""PROPOSED team-gold for an overlap clip (automatic; the Reviewer must check it in CVAT before it is gold).

For each frame and label, shapes of the annotators are clustered with the same greedy matching as the
IAA (IoU >= 0.5); a cluster becomes gold when >= MIN_VOTES annotators drew it. Box = mean of the members,
polygon/polyline = the first member's, attributes = majority. Gold shapes are then re-linked into tracks.

Guideline v1 rules that a majority vote can get wrong are applied with --add / --drop (team commands below).

Usage: python code/make_gold.py c10 [--src cvat_export/round2_auto --suffix _r2auto] [--votes 2]
Team:  python code/make_gold.py c03                          # CR-T015-05: biển xe buýt không gán → không cần --add
       python code/make_gold.py c10 --drop 3 --drop 4         # CR-T015-04: 2 biển quay lưng dưới cột đèn
       ⚠ chạy lại sẽ ghi đè gold đã sửa tay trên CVAT — dùng --out để ghi ra file khác.
       → cvat_export/XeBayTestNa_c10_gold.xml
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cvat_io import Annotation, Shape, Track, greedy_match, load, save  # noqa: E402
from prelabel_sam3 import link  # noqa: E402


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--src", default="cvat_export/round2_auto")
    ap.add_argument("--suffix", default="_r2auto")
    ap.add_argument("--annotators", default="1,2,3")
    ap.add_argument("--votes", type=int, default=2)
    ap.add_argument("--add", action="append", default=[], metavar="K:TID[:attr=val]",
                    help="guideline override: add track TID of annotator K (from --src) to gold")
    ap.add_argument("--drop", action="append", type=int, default=[], metavar="GOLD_TID",
                    help="guideline override: remove this gold track")
    ap.add_argument("--out")
    args = ap.parse_args()

    anns = [load(str(Path(args.src, f"XeBayTestNa_{args.clip}_ann{k}{args.suffix}.xml")))
            for k in args.annotators.split(",")]
    base = anns[0]
    labels = sorted({l for a in anns for l in a.labels})
    dets, attrs_of = {}, {}
    stats = Counter()
    for f in range(base.n_frames):
        dets[f] = []
        for lab in labels:
            clusters = []  # list of [Shape, ...]
            for a in anns:
                shapes = a.frame_shapes(f, lab)
                reps = [(None, c[0]) for c in clusters]
                matched = {j: i for i, j, _ in greedy_match(reps, shapes)}
                for j, (_, s) in enumerate(shapes):
                    if j in matched:
                        clusters[matched[j]].append(s)
                    else:
                        clusters.append([s])
            for c in clusters:
                stats[(lab, len(c) >= args.votes)] += 1
                if len(c) < args.votes:
                    continue
                kind = c[0].kind
                pts = np.mean([s.points for s in c], 0) if kind == "box" else c[0].points
                attrs = {k: Counter(s.attrs.get(k) for s in c if k in s.attrs).most_common(1)[0][0]
                         for k in {k for s in c for k in s.attrs}}
                occ = sum(s.occluded for s in c) * 2 > len(c)
                dets[f].append((lab, kind, pts, 1.0))
                attrs_of[(f, id(pts))] = (attrs, occ)

    tracks = {}
    for tid, t in enumerate(link(dets, base.n_frames)):
        shapes = {}
        for f, p in t["shapes"].items():
            attrs, occ = attrs_of[(f, id(p))]
            shapes[f] = Shape(t["kind"], p, occluded=occ, attrs=attrs)
        tracks[tid] = Track(tid, t["label"], shapes)
    for tid in args.drop:
        print(f"  override: bỏ gold track {tid} ({tracks.pop(tid).label})")
    keys = args.annotators.split(",")
    for spec in args.add:
        k, src_tid, *kv = spec.split(":")
        t = anns[keys.index(k)].tracks[int(src_tid)]
        new = max(tracks, default=-1) + 1
        shapes = {f: Shape(s.kind, s.points, s.occluded, attrs={**s.attrs, **dict(x.split("=") for x in kv)})
                  for f, s in t.shapes.items()}
        tracks[new] = Track(new, t.label, shapes)
        print(f"  override: thêm track {src_tid} của ann{k} ({t.label}, {len(shapes)} nhãn) {' '.join(kv)}")
    gold = Annotation(tracks, base.width, base.height, base.n_frames)
    out = args.out or f"cvat_export/XeBayTestNa_{args.clip}_gold.xml"
    save(gold, out, f"XeBayTestNa_{args.clip}_gold (ĐỀ XUẤT tự động — Reviewer kiểm)")
    print(f"{args.clip}: gold {len(tracks)} track, {sum(len(t.shapes) for t in tracks.values())} nhãn → {out}")
    for lab in labels:
        print(f"  {lab:<14} cụm đủ ≥{args.votes} phiếu: {stats[(lab, True)]:>4} · bị loại (1 người): {stats[(lab, False)]}")


if __name__ == "__main__":
    main()
