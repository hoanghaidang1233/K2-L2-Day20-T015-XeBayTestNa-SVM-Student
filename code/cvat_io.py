"""Read CVAT for video 1.1 XML and shared geometry / matching helpers.

Data model
    tracks: dict[track_id] -> Track(id, label, shapes={frame: Shape})
    Shape(kind 'box'|'polyline'|'polygon', points ndarray (N,2), occluded bool, keyframe bool, attrs dict)
Shapes with outside="1" are dropped (object not in frame). CVAT video export already contains the
interpolated shape for every frame of a track, so no interpolation is done here.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

KINDS = ("box", "polyline", "polygon")
# Attributes compared with kappa / flicker. "occluded" is the CVAT built-in flag.
ATTRS = ("color", "style", "group", "occluded")


@dataclass
class Shape:
    kind: str
    points: np.ndarray
    occluded: bool = False
    keyframe: bool = False
    attrs: dict = field(default_factory=dict)

    def attr(self, name):
        return str(self.occluded).lower() if name == "occluded" else self.attrs.get(name)


@dataclass
class Track:
    id: int
    label: str
    shapes: dict  # frame -> Shape


@dataclass
class Annotation:
    tracks: dict
    width: int
    height: int
    n_frames: int

    def frame_shapes(self, frame, label=None):
        """[(track_id, Shape)] visible in a frame, optionally one label only."""
        return [(t.id, t.shapes[frame]) for t in self.tracks.values()
                if frame in t.shapes and (label is None or t.label == label)]

    @property
    def labels(self):
        return sorted({t.label for t in self.tracks.values()})


def _points(el) -> np.ndarray:
    if el.tag == "box":
        x1, y1, x2, y2 = (float(el.get(k)) for k in ("xtl", "ytl", "xbr", "ybr"))
        return np.array([[x1, y1], [x2, y2]])
    return np.array([[float(v) for v in p.split(",")] for p in el.get("points").split(";")])


def load(path: str) -> Annotation:
    root = ET.parse(path).getroot()
    w = int(root.findtext(".//original_size/width") or 1280)
    h = int(root.findtext(".//original_size/height") or 720)
    size = root.findtext(".//task/size") or root.findtext(".//job/size")
    tracks = {}
    max_frame = -1
    for tr in root.iter("track"):
        tid = int(tr.get("id"))
        shapes = {}
        for el in tr:
            if el.tag not in KINDS or el.get("outside") == "1":
                continue
            f = int(el.get("frame"))
            max_frame = max(max_frame, f)
            shapes[f] = Shape(
                kind=el.tag,
                points=_points(el),
                occluded=el.get("occluded") == "1",
                keyframe=el.get("keyframe") == "1",
                attrs={a.get("name"): (a.text or "").strip() for a in el.findall("attribute")},
            )
        if shapes:
            tracks[tid] = Track(tid, tr.get("label"), shapes)
    n = int(size) if size else max_frame + 1
    return Annotation(tracks, w, h, n)


# ---------------------------------------------------------------- geometry

def box_iou(a: np.ndarray, b: np.ndarray) -> float:
    (ax1, ay1), (ax2, ay2) = a
    (bx1, by1), (bx2, by2) = b
    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union if union > 0 else 0.0


def polygon_iou(a: np.ndarray, b: np.ndarray, scale: float = 0.5) -> float:
    """IoU by rasterising both polygons on their joint bounding box (scale<1 for speed)."""
    pts = np.vstack([a, b])
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    W, H = int((x1 - x0) * scale) + 2, int((y1 - y0) * scale) + 2

    def mask(p):
        im = Image.new("1", (W, H), 0)
        ImageDraw.Draw(im).polygon([((x - x0) * scale, (y - y0) * scale) for x, y in p], fill=1)
        return np.asarray(im, dtype=bool)

    ma, mb = mask(a), mask(b)
    union = (ma | mb).sum()
    return float((ma & mb).sum() / union) if union else 0.0


def resample(line: np.ndarray, n: int = 50) -> np.ndarray:
    """n points evenly spaced along the polyline arc length."""
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] == 0:
        return np.repeat(line[:1], n, axis=0)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, line[:, 0]), np.interp(t, s, line[:, 1])], axis=1)


def line_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Symmetric mean nearest-point distance (px) between two polylines."""
    pa, pb = resample(a), resample(b)
    d = np.linalg.norm(pa[:, None] - pb[None], axis=2)
    return float((d.min(1).mean() + d.min(0).mean()) / 2)


def similarity(a: Shape, b: Shape, line_thr: float) -> float:
    """Score in [0,1]; a match needs score >= 0.5. Lines map distance d to 1 - d/(2*line_thr),
    so d == line_thr gives exactly 0.5."""
    if a.kind != b.kind:
        return 0.0
    if a.kind == "box":
        return box_iou(a.points, b.points)
    if a.kind == "polygon":
        return polygon_iou(a.points, b.points)
    return max(0.0, 1 - line_distance(a.points, b.points) / (2 * line_thr))


def greedy_match(shapes_a, shapes_b, line_thr: float = 15.0, thr: float = 0.5):
    """Greedy one-to-one matching, highest score first. Returns [(ia, ib, score)]."""
    cand = []
    for i, (_, sa) in enumerate(shapes_a):
        for j, (_, sb) in enumerate(shapes_b):
            s = similarity(sa, sb, line_thr)
            if s >= thr:
                cand.append((s, i, j))
    cand.sort(reverse=True)
    used_a, used_b, out = set(), set(), []
    for s, i, j in cand:
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            out.append((i, j, s))
    return out


def cohen_kappa(x: list, y: list) -> float | None:
    """Cohen's kappa for two raters. None when there are no pairs."""
    n = len(x)
    if n == 0:
        return None
    cats = sorted(set(x) | set(y), key=str)
    po = sum(a == b for a, b in zip(x, y)) / n
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in cats)
    if pe == 1:
        return 1.0  # both raters used one identical category everywhere
    return (po - pe) / (1 - pe)


# ---------------------------------------------------------------- writing

def save(ann: Annotation, path: str, task_name: str = "") -> None:
    """Write an Annotation as CVAT for video 1.1 (every shape a keyframe, outside=1 after each gap/end)."""
    from xml.sax.saxutils import escape, quoteattr

    out = ['<?xml version="1.0" encoding="utf-8"?>', "<annotations>", "  <version>1.1</version>",
           f"  <meta><task><name>{escape(task_name)}</name><size>{ann.n_frames}</size><mode>annotation</mode>"
           f"<original_size><width>{ann.width}</width><height>{ann.height}</height></original_size></task></meta>"]
    for t in sorted(ann.tracks.values(), key=lambda t: t.id):
        out.append(f'  <track id="{t.id}" label="{t.label}" source="manual">')
        frames = sorted(t.shapes)
        for i, f in enumerate(frames):
            sh = t.shapes[f]
            ends = (i + 1 == len(frames) or frames[i + 1] > f + 1) and f + 1 < ann.n_frames
            for ff, outside in [(f, 0)] + ([(f + 1, 1)] if ends else []):
                attrs = "".join(f'<attribute name="{k}">{escape(str(v))}</attribute>' for k, v in sh.attrs.items())
                common = f'frame="{ff}" keyframe="1" outside="{outside}" occluded="{int(sh.occluded)}" z_order="0"'
                if sh.kind == "box":
                    (x1, y1), (x2, y2) = sh.points
                    out.append(f'    <box {common} xtl="{x1:.2f}" ytl="{y1:.2f}" xbr="{x2:.2f}" ybr="{y2:.2f}">{attrs}</box>')
                else:
                    pts = ";".join(f"{x:.2f},{y:.2f}" for x, y in sh.points)
                    out.append(f'    <{sh.kind} {common} points={quoteattr(pts)}>{attrs}</{sh.kind}>')
        out.append("  </track>")
    out.append("</annotations>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
