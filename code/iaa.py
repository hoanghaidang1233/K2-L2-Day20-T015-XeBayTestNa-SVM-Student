"""Task 4 / Task 6: inter-annotator agreement between two CVAT for video 1.1 exports.

Usage
    python code/iaa.py --pair cvat_export/XeBayTestNa_c03_ann1.xml cvat_export/XeBayTestNa_c03_ann2.xml \
                       --pair cvat_export/XeBayTestNa_c10_ann1.xml cvat_export/XeBayTestNa_c10_ann2.xml \
                       [--md reports/iaa_v0.md] [--line-thr 15]
    Compare an annotator with team-gold the same way (gold as the second file).

Metrics (definitions from the lab, Task 4)
    F1 per class    shapes matched one-to-one per frame and label, greedy from best score;
                    box/polygon need IoU >= 0.5, polyline needs mean distance <= line_thr px.
                    precision = matched / shapes of A, recall = matched / shapes of B.
    line deviation  mean symmetric distance (px) of matched polylines; pass when <= 5 px.
    Cohen's kappa   per attribute (color, style, group, occluded) over matched pairs.
    ID switch       for each track of A, number of times its matched track in B changes between
                    consecutive matched frames, plus the same from B to A.
    flicker         per annotator: attribute changes between consecutive frames that revert within
                    <= 2 frames (e.g. red -> green -> red counts 1).
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from cvat_io import ATTRS, cohen_kappa, greedy_match, line_distance, load

FLICKER_WINDOW = 2


def count_flicker(ann) -> int:
    total = 0
    for t in ann.tracks.values():
        frames = sorted(t.shapes)
        for name in ATTRS:
            seq = [(f, t.shapes[f].attr(name)) for f in frames]
            for i in range(1, len(seq)):
                f_prev, v_prev = seq[i - 1]
                f, v = seq[i]
                if f != f_prev + 1 or v == v_prev or v is None:
                    continue
                # does the value go back to v_prev within the window (consecutive frames only)?
                for k in range(i + 1, min(i + 1 + FLICKER_WINDOW, len(seq))):
                    if seq[k][0] != seq[k - 1][0] + 1:
                        break
                    if seq[k][1] == v_prev:
                        total += 1
                        break
    return total


def id_switches(pairs_by_frame: dict) -> int:
    """pairs_by_frame: frame -> [(track_a, track_b)]. Counts partner changes in both directions."""
    total = 0
    for side in (0, 1):
        last = {}
        for f in sorted(pairs_by_frame):
            for p in pairs_by_frame[f]:
                me, other = p[side], p[1 - side]
                if me in last and last[me] != other:
                    total += 1
                last[me] = other
    return total


def compare(path_a: str, path_b: str, line_thr: float):
    a, b = load(path_a), load(path_b)
    clip = Path(path_a).stem
    stats = defaultdict(lambda: {"tp": 0, "na": 0, "nb": 0})
    line_dev = []
    kappa_pairs = defaultdict(lambda: ([], []))
    pairs_by_frame = defaultdict(list)
    worst = []  # (unmatched, clip, frame, label)
    for f in range(max(a.n_frames, b.n_frames)):
        for label in sorted(set(a.labels) | set(b.labels)):
            sa, sb = a.frame_shapes(f, label), b.frame_shapes(f, label)
            m = greedy_match(sa, sb, line_thr)
            st = stats[label]
            st["tp"] += len(m)
            st["na"] += len(sa)
            st["nb"] += len(sb)
            unmatched = len(sa) + len(sb) - 2 * len(m)
            if unmatched:
                worst.append((unmatched, clip, f, label))
            for i, j, _ in m:
                (ta, shp_a), (tb, shp_b) = sa[i], sb[j]
                pairs_by_frame[f].append((ta, tb))
                if shp_a.kind == "polyline":
                    line_dev.append(line_distance(shp_a.points, shp_b.points))
                for name in ATTRS:
                    va, vb = shp_a.attr(name), shp_b.attr(name)
                    if va is not None and vb is not None:
                        kappa_pairs[(label, name)][0].append(va)
                        kappa_pairs[(label, name)][1].append(vb)
    return {
        "stats": stats, "line_dev": line_dev, "kappa_pairs": kappa_pairs,
        "idsw": id_switches(pairs_by_frame),
        "flicker": (count_flicker(a), count_flicker(b)), "worst": worst,
    }


def f1(tp, na, nb):
    p = tp / na if na else 0.0
    r = tp / nb if nb else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", nargs=2, action="append", required=True, metavar=("A_XML", "B_XML"))
    ap.add_argument("--line-thr", type=float, default=15.0, help="max mean distance (px) to match two lines")
    ap.add_argument("--md", help="also write the report to this markdown file")
    args = ap.parse_args()

    stats = defaultdict(lambda: {"tp": 0, "na": 0, "nb": 0})
    line_dev, worst = [], []
    kappa_pairs = defaultdict(lambda: ([], []))
    idsw = flick_a = flick_b = 0
    for pa, pb in args.pair:
        r = compare(pa, pb, args.line_thr)
        for k, v in r["stats"].items():
            for kk in v:
                stats[k][kk] += v[kk]
        line_dev += r["line_dev"]
        worst += r["worst"]
        for k, (x, y) in r["kappa_pairs"].items():
            kappa_pairs[k][0].extend(x)
            kappa_pairs[k][1].extend(y)
        idsw += r["idsw"]
        flick_a += r["flicker"][0]
        flick_b += r["flicker"][1]

    out = ["## Đồng thuận", "", f"Cặp so sánh: {', '.join(Path(a).stem + ' vs ' + Path(b).stem for a, b in args.pair)}", "",
           "| Lớp | Khớp | Nhãn A | Nhãn B | Precision | Recall | F1 |", "|---|---|---|---|---|---|---|"]
    tot = {"tp": 0, "na": 0, "nb": 0}
    for label in sorted(stats):
        s = stats[label]
        for k in tot:
            tot[k] += s[k]
        p, r, f = f1(s["tp"], s["na"], s["nb"])
        out.append(f"| `{label}` | {s['tp']} | {s['na']} | {s['nb']} | {p:.3f} | {r:.3f} | {f:.3f} |")
    p, r, f = f1(tot["tp"], tot["na"], tot["nb"])
    out.append(f"| **Tổng** | {tot['tp']} | {tot['na']} | {tot['nb']} | {p:.3f} | {r:.3f} | **{f:.3f}** |")

    dev = float(np.mean(line_dev)) if line_dev else None
    out += ["", "| Chỉ số | Giá trị |", "|---|---|",
            f"| Độ lệch đường vạch (px, đạt ≤ 5) | {fmt(dev, 2)} {'✅' if dev is not None and dev <= 5 else ('❌' if dev is not None else '')} ({len(line_dev)} cặp) |",
            f"| ID switch | {idsw} |", f"| Flicker (A / B) | {flick_a} / {flick_b} |"]

    out += ["", "| Lớp | Thuộc tính | Số cặp | Cohen's kappa |", "|---|---|---|---|"]
    for (label, name), (x, y) in sorted(kappa_pairs.items()):
        k = cohen_kappa(x, y)
        flag = "" if k is None else (" ✅" if k >= 0.8 else (" ❌ cần sửa quy tắc" if k < 0.6 else ""))
        out.append(f"| `{label}` | `{name}` | {len(x)} | {fmt(k)}{flag} |")

    out += ["", "3 chỗ đồng thuận thấp nhất (nhiều nhãn không khớp nhất):", ""]
    for n, clip, fr, label in sorted(worst, reverse=True)[:3]:
        out.append(f"- `{clip}` frame {fr + 1:03d}, lớp `{label}`: {n} nhãn không khớp")
    text = "\n".join(out)
    print(text)
    if args.md:
        Path(args.md).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
