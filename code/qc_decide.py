"""Task 6: Release / Hold / Rework from a filled QC sheet (rules from the lab, applied in order).

Usage
    python code/qc_decide.py reports/qc2_sheet.csv [--pending-cr 0] [--qcd QCD-25:thieu_thong_tin ...]

Sheet columns: sample_id, ..., qc_code (empty = correct label), severity (nặng / chính / nhẹ), note.
Missing severity is taken from the code when known (QCV-xx, QCD-xx); QC1/QC2 codes must be filled in.
Data checks QCD-25..27 cover the whole dataset, not a sample row: pass them with --qcd.
    QCD-25:thieu_thong_tin   source info missing   -> Hold
    QCD-25:khong_hop_le      source not allowed     -> severe error -> Rework (and drop the clip)
Rules
    1. sample < 60 labels                      -> check more
    2. >= 1 severe error                       -> Rework (QCD-25 missing info only -> Hold)
    3. major errors > 5% of checked labels     -> Rework
    4. guideline cases still waiting for coach -> Hold
    5. otherwise                               -> Release
"""
from __future__ import annotations

import argparse
import sys
import csv
from collections import Counter

SEVERITY = {"QCV-21": "chính", "QCV-22": "chính", "QCV-23": "nhẹ", "QCV-24": "chính",
            "QCD-25": "nặng", "QCD-26": "chính", "QCD-27": "nhẹ"}
NORM = {"nang": "nặng", "nặng": "nặng", "chinh": "chính", "chính": "chính", "nhe": "nhẹ", "nhẹ": "nhẹ"}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--pending-cr", type=int, default=0, help="number of guideline forms still waiting for the coach")
    ap.add_argument("--qcd", nargs="*", default=[], help="dataset-level QCD findings, e.g. QCD-26 or QCD-25:thieu_thong_tin")
    args = ap.parse_args()

    with open(args.sheet, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    sev = Counter()
    unknown = []
    for r in rows:
        code = (r.get("qc_code") or "").strip()
        if not code:
            continue
        s = NORM.get((r.get("severity") or "").strip().lower()) or SEVERITY.get(code)
        if s is None:
            unknown.append(r["sample_id"])
            continue
        sev[s] += 1
    qcd_missing_info = any(q.startswith("QCD-25:thieu") for q in args.qcd)
    qcd_counts = Counter()
    for q in args.qcd:
        code = q.split(":")[0]
        s = "chính" if code == "QCD-25" and qcd_missing_info and q.startswith("QCD-25:thieu") else SEVERITY.get(code, "chính")
        qcd_counts[s] += 1

    severe = sev["nặng"] + qcd_counts["nặng"]
    major_pct = 100 * sev["chính"] / n if n else 0.0
    if n < 60:
        decision, why = "Kiểm thêm", f"mẫu mới có {n} nhãn (< 60)"
    elif severe:
        decision, why = "Rework", f"{severe} lỗi nặng"
    elif qcd_missing_info:
        decision, why = "Hold", "QCD-25: thiếu thông tin nguồn, chờ bổ sung"
    elif major_pct > 5:
        decision, why = "Rework", f"lỗi chính {major_pct:.1f}% > 5%"
    elif args.pending_cr:
        decision, why = "Hold", f"còn {args.pending_cr} form chờ coach duyệt"
    else:
        decision, why = "Release", f"0 lỗi nặng, lỗi chính {major_pct:.1f}% ≤ 5%, không còn ca chờ duyệt"

    print(f"Mẫu kiểm: {n} nhãn · lỗi nặng: {severe} · lỗi chính: {sev['chính']} ({major_pct:.1f}%) · "
          f"lỗi nhẹ: {sev['nhẹ']} · lỗi dữ liệu (QCD): {', '.join(args.qcd) or '0'}")
    print(f"Quyết định: {decision} — lý do: {why}")
    if unknown:
        print(f"⚠️ Chưa có severity cho {len(unknown)} dòng: {', '.join(unknown[:10])} — điền cột severity rồi chạy lại.")


if __name__ == "__main__":
    main()
