"""Load the automatic Round 2 files and the proposed gold into the LOCAL CVAT for checking.

Each XML becomes its own NEW task (named after the file, e.g. XeBayTestNa_c10_ann2_r2auto) in project
XeBayTestNa_Road, so the Round 1 tasks are never touched.

    python code/cvat_review_upload.py --dry-run
    python code/cvat_review_upload.py                       # round2_auto/*.xml + *_gold.xml
    python code/cvat_review_upload.py cvat_export/XeBayTestNa_c10_gold.xml --reload
    python code/cvat_review_upload.py --export              # pull your CVAT edits back, overwriting the XML files
    python code/cvat_review_upload.py cvat_export/XeBayTestNa_c10_gold.xml --export   # one file only
Credentials: env CVAT_USER / CVAT_PASSWORD or CVAT_TOKEN, else prompted (typed by you, never stored).
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cvat_member import EXPORT_FORMAT, IMPORT_FORMAT, TEAM, client_from_env  # noqa: E402


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("xml", nargs="*")
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--project", default=f"{TEAM}_Road")
    ap.add_argument("--labels", default="cvat/labels_v0.json")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--reload", action="store_true", help="re-import annotations into tasks that already exist")
    ap.add_argument("--export", action="store_true", help="download each task back into its XML file")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    files = [Path(p) for p in args.xml] or (sorted(Path("cvat_export/round2_auto").glob("*.xml"))
                                            + sorted(Path("cvat_export").glob("*_gold.xml")))
    plan = []
    for x in files:
        clip = x.stem.split("_")[1]
        imgs = sorted(Path(args.frames, clip).glob("*.jpg"))
        if len(imgs) != 20:
            sys.exit(f"{x.name}: thấy {len(imgs)} ảnh trong {args.frames}/{clip} (cần 20)")
        plan.append((x.stem, x, imgs))
    for name, x, _ in plan:
        print(f"  task {name:<34} {'→' if args.export else '←'} {x}")
    if args.dry_run:
        return

    with client_from_env(args.host) as client:
        project = next((p for p in client.projects.list() if p.name == args.project), None)
        if args.export:
            if not project:
                sys.exit(f"Chưa có project {args.project} trên {args.host}")
            tasks = {t.name: t for t in client.tasks.list() if t.project_id == project.id}
            for name, x, _ in plan:
                t = tasks.get(name)
                if not t:
                    print(f"  ⚠️ không thấy task {name}")
                    continue
                with tempfile.TemporaryDirectory() as tmp:
                    z = Path(tmp) / "export.zip"
                    t.export_dataset(EXPORT_FORMAT, z, include_images=False)
                    with zipfile.ZipFile(z) as zf:
                        x.write_bytes(zf.read("annotations.xml"))
                print(f"  đã xuất {name} (#{t.id}) → {x}")
            print("Xem thay đổi: git diff --stat cvat_export")
            return
        if not project:
            labels = json.loads(Path(args.labels).read_text(encoding="utf-8"))
            project = client.projects.create({"name": args.project, "labels": labels})
            print(f"Đã tạo project #{project.id}")
        tasks = {t.name: t for t in client.tasks.list() if t.project_id == project.id}
        for name, x, imgs in plan:
            t = tasks.get(name)
            new = t is None
            if new:
                t = client.tasks.create_from_data(
                    spec={"name": name, "project_id": project.id},
                    resources=[str(p) for p in imgs],
                    data_params={"image_quality": 100, "sorting_method": "lexicographical"},
                )
            if new or args.reload:
                t.import_annotations(IMPORT_FORMAT, str(x))
            print(f"  {name} (#{t.id}): {'đã tạo + nạp nhãn' if new else ('nạp lại nhãn' if args.reload else 'có sẵn, giữ nguyên')}")
        print(f"Xong. Mở {args.host}/projects/{project.id}")


if __name__ == "__main__":
    main()
