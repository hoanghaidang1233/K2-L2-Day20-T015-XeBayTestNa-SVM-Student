"""Task 2: compare a pre-label export with the human-corrected export of the same clip.

Usage
    python code/prelabel_eval.py cvat_export/XeBayTestNa_c02_prelabel.xml cvat_export/XeBayTestNa_c02_ann1.xml \
                                 [--limit 10] [--md reports/prelabel_c02.md]

Each pre-label track is paired with at most one corrected track of the same label: the pair score is
the share of the pre-label track's frames where the two shapes match (IoU >= 0.5, or line distance
<= line_thr). Pairs are taken greedily from best score, a pair needs score >= 0.5.
    accept   paired, same frames, every shape almost unchanged (IoU >= 0.95 / line <= 2 px), same attributes
    edit     paired but shape, frames or attributes changed
    delete   pre-label track with no corrected partner
    missed   corrected track with no pre-label partner (drawn by a human)
ID switch before correction = for each corrected track, how often its matching pre-label track changes
from frame to frame (the model broke one object into several IDs).
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

from cvat_io import ATTRS, greedy_match, line_distance, load, similarity

SAME_IOU, SAME_LINE_PX = 0.95, 2.0


def unchanged(a, b) -> bool:
    if a.kind != b.kind or any(a.attr(n) != b.attr(n) for n in ATTRS):
        return False
    if a.kind == "polyline":
        return line_distance(a.points, b.points) <= SAME_LINE_PX
    return similarity(a, b, 15.0) >= SAME_IOU


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("prelabel")
    ap.add_argument("corrected")
    ap.add_argument("--line-thr", type=float, default=15.0)
    ap.add_argument("--limit", type=int, default=0, help="only judge the first N pre-label tracks (lab: 10)")
    ap.add_argument("--md")
    args = ap.parse_args()

    pre, cor = load(args.prelabel), load(args.corrected)
    pre_ids = sorted(pre.tracks)[: args.limit or None]

    # frame-level matches give both the track-pair scores and the ID-switch count
    hits = defaultdict(int)  # (pre_id, cor_id) -> matched frames
    pairs_by_frame = defaultdict(list)
    for f in range(max(pre.n_frames, cor.n_frames)):
        for label in sorted(set(pre.labels) | set(cor.labels)):
            # match against ALL pre-label tracks; --limit only restricts which ones are judged,
            # so "missed" never counts a human track that matches pre-label track N+1
            sp = pre.frame_shapes(f, label)
            sc = cor.frame_shapes(f, label)
            for i, j, _ in greedy_match(sp, sc, args.line_thr):
                hits[(sp[i][0], sc[j][0])] += 1
                pairs_by_frame[f].append((sp[i][0], sc[j][0]))

    cand = sorted(((n / len(pre.tracks[p].shapes), p, c) for (p, c), n in hits.items()), reverse=True)
    pre_to_cor, used = {}, set()
    for score, p, c in cand:
        if score >= 0.5 and p not in pre_to_cor and c not in used:
            pre_to_cor[p] = c
            used.add(c)

    rows, counts = [], defaultdict(int)
    for p in pre_ids:
        tp = pre.tracks[p]
        if p not in pre_to_cor:
            verdict = "delete"
        else:
            tc = cor.tracks[pre_to_cor[p]]
            same = tp.shapes.keys() == tc.shapes.keys() and all(
                unchanged(tp.shapes[f], tc.shapes[f]) for f in tp.shapes)
            verdict = "accept" if same else "edit"
        counts[verdict] += 1
        rows.append((p, tp.label, verdict, pre_to_cor.get(p, "")))
    missed = [c for c in cor.tracks if c not in used]
    counts["missed"] = len(missed)

    # ID switches counted only on the corrected side (one real object split into several model IDs)
    last, idsw_cor_side = {}, 0
    for f in sorted(pairs_by_frame):
        for p, c in pairs_by_frame[f]:
            if c in last and last[c] != p:
                idsw_cor_side += 1
            last[c] = p

    judged = len(pre_ids)
    pct = lambda k: f"{counts[k]} ({counts[k] / judged:.0%})" if judged else str(counts[k])
    out = [f"## Pre-label: {Path(args.prelabel).stem} → {Path(args.corrected).stem}", "",
           f"Số track pre-label được xét: {judged}" + (f" (giới hạn {args.limit} track đầu)" if args.limit else ""), "",
           "| Giữ | Sửa | Xoá | Bỏ sót | ID switch trước sửa |", "|---|---|---|---|---|",
           f"| {pct('accept')} | {pct('edit')} | {pct('delete')} | {counts['missed']} | {idsw_cor_side} |", "",
           "| Track pre-label | Lớp | Kết luận | Track sau sửa |", "|---|---|---|---|"]
    out += [f"| {p} | `{lab}` | {v} | {c} |" for p, lab, v, c in rows]
    if missed:
        out += ["", "Track người vẽ thêm (model bỏ sót): " + ", ".join(
            f"{c} (`{cor.tracks[c].label}`)" for c in missed)]
    text = "\n".join(out)
    print(text)
    if args.md:
        Path(args.md).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
