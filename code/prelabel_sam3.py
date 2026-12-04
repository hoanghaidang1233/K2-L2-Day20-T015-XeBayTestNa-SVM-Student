"""Pre-label every clip with the SAM 3 nuclio function and write CVAT for video 1.1 files with tracks.

SAM 3 (text prompt) returns per-frame masks + polygons. We keep the classes of guideline v0 it knows:
    "traffic light" -> traffic_light (box = polygon bbox)       attribute color = unknown
    "traffic sign"  -> traffic_sign  (box = polygon bbox)       attribute group = cam (default, to fix)
    "road"          -> drivable      (polygon, simplified)
lane (polyline) and crosswalk are not in the function's prompt list: they are drawn by hand.
Per-frame detections are linked into tracks greedily by IoU (gap of up to MAX_GAP frames keeps the ID,
like rule 2 of the guideline). Raw SAM 3 answers are cached, so a re-run only calls the model for new frames.

Usage
    python code/prelabel_sam3.py                       # all clips in frames/
    python code/prelabel_sam3.py --clips c02 c10       # some clips
    python code/prelabel_sam3.py --upload              # then import into every CVAT task of the clip
Output: cvat_export/prelabel/XeBayTestNa_cXX_prelabel.xml (+ c02 copied to cvat_export/ for Task 2)
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import sys
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import quoteattr

import cv2
import numpy as np

TEAM = "XeBayTestNa"
MAP = {"traffic light": "traffic_light", "traffic sign": "traffic_sign", "road": "drivable"}
DEFAULT_ATTRS = {"traffic_light": {"color": "unknown"}, "traffic_sign": {"group": "cam"}}
LINK_IOU = 0.3      # IoU with the predicted box that always continues a track
LINK_DIST = 1.0     # or: centre distance / box size below this
MIN_TRACK = 2       # tracks seen in fewer frames are dropped as SAM 3 noise (logged)
MAX_GAP = 3         # frames a track may vanish and keep its ID
MIN_BOX = 8         # px, smaller boxes are dropped (guideline ignores < 12 px; keep a margin)


def call_sam3(url: str, img_path: Path, threshold: float):
    body = json.dumps({"image": base64.b64encode(img_path.read_bytes()).decode(), "threshold": threshold}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


def detections(raw):
    """SAM 3 answer -> [(label, kind, points ndarray, score)] for our classes only."""
    out = []
    for d in raw:
        label = MAP.get(d["label"])
        if not label:
            continue
        pts = np.array(d["points"], dtype=float).reshape(-1, 2)
        if label == "drivable":
            approx = cv2.approxPolyDP(pts.astype(np.float32).reshape(-1, 1, 2), 3.0, True).reshape(-1, 2)
            if len(approx) >= 3:
                out.append((label, "polygon", approx.astype(float), float(d["confidence"])))
        else:
            x1, y1 = pts.min(0)
            x2, y2 = pts.max(0)
            if min(x2 - x1, y2 - y1) >= MIN_BOX:
                out.append((label, "box", np.array([[x1, y1], [x2, y2]]), float(d["confidence"])))
    return out


def iou_box(a, b):
    iw = max(0, min(a[1, 0], b[1, 0]) - max(a[0, 0], b[0, 0]))
    ih = max(0, min(a[1, 1], b[1, 1]) - max(a[0, 1], b[0, 1]))
    inter = iw * ih
    ua = np.prod(a[1] - a[0]) + np.prod(b[1] - b[0]) - inter
    return inter / ua if ua > 0 else 0.0


def predict(t, f):
    """Box expected at frame f: last box moved by the track's last per-frame velocity."""
    fr = sorted(t["shapes"])
    last = t["shapes"][fr[-1]]
    if len(fr) < 2:
        return last
    prev = t["shapes"][fr[-2]]
    v = (last.mean(0) - prev.mean(0)) / (fr[-1] - fr[-2])
    return last + v * (f - fr[-1])


def link(frames_dets, n_frames):
    """Greedy tracker. Boxes: centre distance to the velocity-predicted box, divided by box size,
    must be < LINK_DIST and sizes within x2 (small far signs move ~0.5 box per frame at 5 fps, so IoU
    alone breaks tracks). Returns [{label, kind, shapes: {frame: points}}]."""
    tracks = []
    for f in range(n_frames):
        dets = frames_dets.get(f, [])
        used = set()
        cand = []
        for ti, t in enumerate(tracks):
            if f - t["last"] > MAX_GAP + 1:
                continue
            for di, (label, kind, pts, _) in enumerate(dets):
                if label != t["label"]:
                    continue
                if kind == "polygon":  # one drivable region per frame: always continue the same track
                    cand.append((1.0, ti, di))
                    continue
                pred = predict(t, f)
                size_p, size_d = np.sqrt(np.prod(pred[1] - pred[0])), np.sqrt(np.prod(pts[1] - pts[0]))
                if not 0.5 <= size_d / max(size_p, 1e-6) <= 2.0:
                    continue
                d = np.linalg.norm(pred.mean(0) - pts.mean(0)) / max(size_p, 1e-6)
                if d < LINK_DIST or iou_box(pred, pts) >= LINK_IOU:
                    cand.append((1 / (1 + d), ti, di))
        taken_t = set()
        for score, ti, di in sorted(cand, reverse=True):
            if ti in taken_t or di in used:
                continue
            taken_t.add(ti)
            used.add(di)
            tracks[ti]["shapes"][f] = dets[di][2]
            tracks[ti]["last"] = f
        for di, (label, kind, pts, _) in enumerate(dets):
            if di not in used:
                tracks.append({"label": label, "kind": kind, "shapes": {f: pts}, "last": f})
    return tracks


def to_xml(tracks, n_frames, w, h, task_name):
    pts_str = lambda p: ";".join(f"{x:.2f},{y:.2f}" for x, y in p)
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<annotations>", "  <version>1.1</version>",
             f"  <meta><task><name>{task_name}</name><size>{n_frames}</size><mode>annotation</mode>"
             f"<original_size><width>{w}</width><height>{h}</height></original_size></task></meta>"]
    for tid, t in enumerate(tracks):
        lines.append(f'  <track id="{tid}" label="{t["label"]}" source="auto">')
        frames = sorted(t["shapes"])
        attrs = "".join(f'<attribute name="{k}">{v}</attribute>' for k, v in DEFAULT_ATTRS.get(t["label"], {}).items())
        for i, f in enumerate(frames):
            p = t["shapes"][f]
            for ff, outside in ((f, 0),) + (((f + 1, 1),) if (i + 1 == len(frames) or frames[i + 1] > f + 1) and f + 1 < n_frames else ()):
                if t["kind"] == "box":
                    geo = f'xtl="{p[0,0]:.2f}" ytl="{p[0,1]:.2f}" xbr="{p[1,0]:.2f}" ybr="{p[1,1]:.2f}"'
                    lines.append(f'    <box frame="{ff}" keyframe="1" outside="{outside}" occluded="0" {geo} z_order="0">{attrs}</box>')
                else:
                    lines.append(f'    <polygon frame="{ff}" keyframe="1" outside="{outside}" occluded="0" points={quoteattr(pts_str(p))} z_order="0">{attrs}</polygon>')
        lines.append("  </track>")
    lines.append("</annotations>")
    return "\n".join(lines) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:32004")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--clips", nargs="*")
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--out", default="cvat_export/prelabel")
    ap.add_argument("--upload", action="store_true", help="import into every CVAT task of each clip")
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--project", default=f"{TEAM}_Road")
    args = ap.parse_args()

    out = Path(args.out)
    cache = out / "raw"
    cache.mkdir(parents=True, exist_ok=True)
    clips = args.clips or sorted(p.name for p in Path(args.frames).iterdir() if p.is_dir())
    written = {}
    for cid in clips:
        imgs = sorted(Path(args.frames, cid).glob("*.jpg"))
        frames_dets = {}
        t0 = time.time()
        for f, img in enumerate(imgs):
            cf = cache / f"{cid}_{f + 1:03d}.json"
            if cf.exists():
                raw = json.loads(cf.read_text(encoding="utf-8"))
            else:
                raw = call_sam3(args.url, img, args.threshold)
                cf.write_text(json.dumps(raw), encoding="utf-8")
            frames_dets[f] = detections(raw)
        h, w = cv2.imread(str(imgs[0])).shape[:2]
        all_tracks = link(frames_dets, len(imgs))
        tracks = [t for t in all_tracks if len(t["shapes"]) >= MIN_TRACK]
        dropped = len(all_tracks) - len(tracks)
        path = out / f"{TEAM}_{cid}_prelabel.xml"
        path.write_text(to_xml(tracks, len(imgs), w, h, f"{TEAM}_{cid}"), encoding="utf-8")
        written[cid] = path
        by = {}
        for t in tracks:
            by[t["label"]] = by.get(t["label"], 0) + 1
        print(f"{cid}: {len(imgs)} frame, {len(tracks)} track {by}, bỏ {dropped} track chỉ có 1 frame "
              f"({time.time() - t0:.0f}s) -> {path}", flush=True)
        if cid == "c02":
            shutil.copy(path, Path("cvat_export") / path.name)

    if not args.upload:
        return
    from cvat_sdk import make_client
    import getpass
    token = os.environ.get("CVAT_TOKEN")
    auth = {"access_token": token} if token else {"credentials": (
        os.environ.get("CVAT_USER") or input("CVAT user: "),
        os.environ.get("CVAT_PASSWORD") or getpass.getpass("CVAT password: "))}
    with make_client(args.host, **auth) as client:
        project = next(p for p in client.projects.list() if p.name == args.project)
        for task in client.tasks.list():
            if task.project_id != project.id:
                continue
            cid = task.name.split("_")[1] if task.name.startswith(TEAM + "_") else None
            if cid in written:
                task.import_annotations("CVAT 1.1", str(written[cid]))
                print(f"  đã nạp pre-label vào {task.name} (#{task.id})")


if __name__ == "__main__":
    main()
