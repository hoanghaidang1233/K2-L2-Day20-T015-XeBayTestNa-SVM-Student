"""Each member labels on their OWN local CVAT, using only what is in the repo.

    python code/cvat_member.py --member TV2            # create my project + my tasks, load SAM 3 pre-label
    python code/cvat_member.py --member TV2 --export   # write my annotations to cvat_export/ (names from assignments.csv)
    python code/cvat_member.py --member TV2 --dry-run  # only show my tasks

Sources in the repo: assignments.csv (who does which task), frames/cXX/ (20 images per clip),
cvat/labels_v0.json (labels), cvat_export/prelabel/XeBayTestNa_cXX_prelabel.xml (SAM 3 pre-label).
Setup never touches a task that already exists, so labels you made are never overwritten
(use --reload-prelabel to reset a task to the pre-label on purpose).
Credentials: env CVAT_USER / CVAT_PASSWORD or CVAT_TOKEN, else prompted. Nothing is stored.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

TEAM = "XeBayTestNa"
EXPORT_FORMAT = "CVAT for video 1.1"
IMPORT_FORMAT = "CVAT 1.1"


def my_rows(assignments: str, member: str):
    with open(assignments, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["member"].strip().upper() == member.upper()]
    if not rows:
        sys.exit(f"Không có dòng nào cho {member} trong {assignments}")
    return sorted(rows, key=lambda r: int(r["order"]))


def export_target(row) -> Path:
    """export_file may list 'prelabel.xml + ann1.xml' (c02): the member's file is the *_annN.xml one."""
    files = [p.strip() for p in row["export_file"].split("+")]
    return Path(next((p for p in files if "_ann" in p), files[-1]))


def client_from_env(host):
    from cvat_sdk import make_client
    token = os.environ.get("CVAT_TOKEN")
    if token:
        return make_client(host, access_token=token)
    user = os.environ.get("CVAT_USER") or input("CVAT user (trên máy bạn): ")
    pw = os.environ.get("CVAT_PASSWORD") or getpass.getpass("CVAT password: ")
    return make_client(host, credentials=(user, pw))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", required=True, help="TV1 … TV5 as in assignments.csv")
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--project", default=f"{TEAM}_Road")
    ap.add_argument("--assignments", default="assignments.csv")
    ap.add_argument("--labels", default="cvat/labels_v0.json")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--prelabel", default="cvat_export/prelabel")
    ap.add_argument("--export", action="store_true", help="download my annotations into cvat_export/")
    ap.add_argument("--reload-prelabel", action="store_true", help="overwrite my tasks with the pre-label again")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = my_rows(args.assignments, args.member)
    plan = []
    for r in rows:
        clip = r["clip"].strip()
        imgs = sorted(Path(args.frames, clip).glob("*.jpg"))
        pre = Path(args.prelabel, f"{TEAM}_{clip}_prelabel.xml")
        if len(imgs) != 20:
            sys.exit(f"{clip}: thấy {len(imgs)} ảnh trong {args.frames}/{clip} (cần 20) — tải XeBayTestNa_frames.zip từ Drive và giải nén vào thư mục repo")
        plan.append((r["task"].strip(), clip, imgs, pre if pre.exists() else None, export_target(r), r["kind"]))

    print(f"{args.member} ({rows[0]['role_r1']}): {len(plan)} task, {20 * len(plan)} frame")
    for k, (task, clip, imgs, pre, out, kind) in enumerate(plan, 1):
        print(f"  {k}. {task:<24} {kind:<16} pre-label: {'có' if pre else 'KHÔNG'}   export → {out}")
    if args.dry_run:
        return

    with client_from_env(args.host) as client:
        project = next((p for p in client.projects.list() if p.name == args.project), None)
        if args.export:
            if not project:
                sys.exit(f"Chưa có project {args.project} trên {args.host}")
            tasks = {t.name: t for t in client.tasks.list() if t.project_id == project.id}
            for task_name, clip, _, _, out, _ in plan:
                t = tasks.get(task_name)
                if not t:
                    print(f"  ⚠️ không thấy task {task_name}")
                    continue
                with tempfile.TemporaryDirectory() as tmp:
                    z = Path(tmp) / "export.zip"
                    t.export_dataset(EXPORT_FORMAT, z, include_images=False)
                    with zipfile.ZipFile(z) as zf:
                        xml = zf.read("annotations.xml")
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(xml)
                print(f"  đã xuất {task_name} → {out}")
            print("Tiếp theo: git add cvat_export && git commit && git push")
            return

        if not project:
            labels = json.loads(Path(args.labels).read_text(encoding="utf-8"))
            project = client.projects.create({"name": args.project, "labels": labels})
            print(f"Đã tạo project #{project.id}")
        tasks = {t.name: t for t in client.tasks.list() if t.project_id == project.id}
        for task_name, clip, imgs, pre, _, _ in plan:
            t = tasks.get(task_name)
            new = t is None
            if new:
                t = client.tasks.create_from_data(
                    spec={"name": task_name, "project_id": project.id},
                    resources=[str(p) for p in imgs],
                    data_params={"image_quality": 100, "sorting_method": "lexicographical"},
                )
            if pre and (new or args.reload_prelabel):
                t.import_annotations(IMPORT_FORMAT, str(pre))
            state = "đã tạo + nạp pre-label" if new else ("nạp lại pre-label" if args.reload_prelabel else "có sẵn, giữ nguyên nhãn")
            print(f"  {task_name} (#{t.id}): {state}")
        print(f"Xong. Mở {args.host}/projects/{project.id} và gán theo thứ tự trên.")


if __name__ == "__main__":
    main()
