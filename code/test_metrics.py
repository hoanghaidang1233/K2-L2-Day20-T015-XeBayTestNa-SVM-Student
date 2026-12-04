"""Hand-computed checks for the metric code (run: python code/test_metrics.py).

Each case is small enough to verify on paper, as the lab asks before running on real data.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from cvat_io import cohen_kappa, line_distance, load  # noqa: E402
from iaa import compare, count_flicker, f1  # noqa: E402
import numpy as np  # noqa: E402

HEAD = ('<?xml version="1.0" encoding="utf-8"?><annotations><version>1.1</version><meta><task><size>{n}</size>'
        '<original_size><width>1280</width><height>720</height></original_size></task></meta>')


def box(f, x, y, w=40, h=80, color=None, outside=0):
    a = f'<attribute name="color">{color}</attribute>' if color else ""
    return (f'<box frame="{f}" keyframe="1" outside="{outside}" occluded="0" xtl="{x}" ytl="{y}" '
            f'xbr="{x + w}" ybr="{y + h}" z_order="0">{a}</box>')


def line(f, pts):
    p = ";".join(f"{x},{y}" for x, y in pts)
    return f'<polyline frame="{f}" keyframe="1" outside="0" occluded="0" points="{p}" z_order="0"></polyline>'


def xml(tmp, name, tracks, n=3):
    body = "".join(f'<track id="{tid}" label="{lab}" source="manual">{"".join(sh)}</track>'
                   for tid, lab, sh in tracks)
    p = Path(tmp) / name
    p.write_text(HEAD.format(n=n) + body + "</annotations>", encoding="utf-8")
    return str(p)


def check(name, got, want, tol=1e-3):
    ok = abs(got - want) <= tol
    print(f"{'OK ' if ok else 'FAIL'} {name}: got {got:.4f}, want {want:.4f}")
    return ok


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        # F1: A has 4 lights in frame 0, B has 3 that sit on 3 of A's -> P=3/4, R=3/3, F1=6/7
        a = xml(tmp, "a.xml", [(i, "traffic_light", [box(0, 100 * i, 50)]) for i in range(4)], n=1)
        b = xml(tmp, "b.xml", [(10 + i, "traffic_light", [box(0, 100 * i + 2, 50)]) for i in range(3)], n=1)
        s = compare(a, b, 15)["stats"]["traffic_light"]
        ok &= check("F1 4 vs 3 lights", f1(s["tp"], s["na"], s["nb"])[2], 6 / 7)

        # kappa: x=[r,r,g,g], y=[r,g,g,g] -> po=0.75, pe=0.5*0.25+0.5*0.75=0.5 -> kappa=0.5
        ok &= check("kappa", cohen_kappa(list("rrgg"), list("rggg")), 0.5)

        # flicker: red,green,red,red -> 1 ; red,green,green,green -> 0 (a real change)
        fl = xml(tmp, "fl.xml", [(1, "traffic_light", [box(f, 10, 10, color=c) for f, c in enumerate(["red", "green", "red", "red"])]),
                                 (2, "traffic_light", [box(f, 300, 10, color=c) for f, c in enumerate(["red", "green", "green", "green"])])], n=4)
        ok &= check("flicker", count_flicker(load(fl)), 1)

        # ID switch: A track 1 matches B10 in frames 0-1, then B11 in frame 2 -> 1 (A side) + 0 (B side)
        a = xml(tmp, "ia.xml", [(1, "traffic_light", [box(f, 10, 10) for f in range(3)])])
        b = xml(tmp, "ib.xml", [(10, "traffic_light", [box(f, 10, 10) for f in range(2)]),
                                (11, "traffic_light", [box(2, 10, 10)])])
        ok &= check("ID switch", compare(a, b, 15)["idsw"], 1)

        # line deviation: two horizontal lines 3 px apart -> 3.0
        ok &= check("line distance", line_distance(np.array([[0, 100], [500, 100]]), np.array([[0, 103], [500, 103]])), 3.0)
        a = xml(tmp, "la.xml", [(1, "lane", [line(0, [(0, 600), (600, 300)])])], n=1)
        b = xml(tmp, "lb.xml", [(5, "lane", [line(0, [(0, 604), (600, 304)])])], n=1)
        r = compare(a, b, 15)
        ok &= check("lane matched (F1)", f1(r["stats"]["lane"]["tp"], 1, 1)[2], 1.0)

        # pre-label: P1 same as C1 (accept), P2 moved 15 px (edit), P3 gone (delete), C4 new (missed)
        pre = xml(tmp, "pre.xml", [(1, "traffic_sign", [box(f, 10, 10) for f in range(3)]),
                                   (2, "traffic_sign", [box(f, 300, 10) for f in range(3)]),
                                   (3, "traffic_sign", [box(f, 700, 10) for f in range(3)])])
        cor = xml(tmp, "cor.xml", [(1, "traffic_sign", [box(f, 10, 10) for f in range(3)]),
                                   (2, "traffic_sign", [box(f, 306, 10) for f in range(3)]),
                                   (4, "traffic_sign", [box(f, 1000, 10) for f in range(3)])])
        out = subprocess.run([sys.executable, str(HERE / "prelabel_eval.py"), pre, cor],
                             capture_output=True, text=True, encoding="utf-8").stdout
        want = "| 1 (33%) | 1 (33%) | 1 (33%) | 1 | 0 |"
        print(("OK " if want in out else "FAIL") + f" prelabel accept/edit/delete/missed row: {want}")
        ok &= want in out

        # QCV-23: box jumps 30 px in frame 1 and comes back -> flagged once
        jt = xml(tmp, "jt.xml", [(1, "traffic_sign", [box(0, 100, 100), box(1, 130, 100), box(2, 100, 100)])])
        out = subprocess.run([sys.executable, str(HERE / "qc_tracks.py"), jt],
                             capture_output=True, text=True, encoding="utf-8").stdout
        print(("OK " if out.count("QCV-23") == 1 else "FAIL") + " QCV-23 jitter flagged once")
        ok &= out.count("QCV-23") == 1

        # decision: 60 labels, 2 major (3.3%) -> Release ; 4 major (6.7%) -> Rework ; 1 severe -> Rework
        def decide(codes, *extra):
            p = Path(tmp) / "qc.csv"
            with open(p, "w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["sample_id", "qc_code", "severity"])
                for i in range(60):
                    w.writerow([f"S{i}", *(codes[i] if i < len(codes) else ("", ""))])
            return subprocess.run([sys.executable, str(HERE / "qc_decide.py"), str(p), *extra],
                                  capture_output=True, text=True, encoding="utf-8").stdout
        cases = [([("QCV-22", "")] * 2, [], "Release"), ([("QCV-22", "")] * 4, [], "Rework"),
                 ([("QC1-03", "nặng")], [], "Rework"), ([], ["--pending-cr", "1"], "Hold"),
                 ([], ["--qcd", "QCD-25:thieu_thong_tin"], "Hold")]
        for codes, extra, want in cases:
            got = decide(codes, *extra)
            good = f"Quyết định: {want}" in got
            print(("OK " if good else "FAIL") + f" decision {codes[:1]} {extra} -> {want}")
            ok &= good
    print("\nALL PASS" if ok else "\nSOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
