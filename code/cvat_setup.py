"""Create the CVAT project (labels from cvat/labels_v0.json) and one task per clip from frames/.

Overlap clips (sources.csv overlap=yes) get one task per annotator: XeBayTestNa_c03_ann1, _ann2, ...
Other clips get one task: XeBayTestNa_c01. Existing project/tasks with the same name are reused/skipped,
so the script can be re-run safely.

Usage
    python code/cvat_setup.py --dry-run                       # only print what would be created
    python code/cvat_setup.py --annotators 3                  # asks for CVAT user / password
    python code/cvat_setup.py --host http://localhost:8080 --annotators 2
Credentials: env CVAT_USER / CVAT_PASSWORD, or CVAT_TOKEN (personal access token), else prompted.
Nothing is stored on disk.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import json
import os
import sys
from pathlib import Path

TEAM = "XeBayTestNa"


def plan_tasks(frames_dir: Path, sources: Path, annotators: int):
    with open(sources, encoding="utf-8-sig", newline="") as f:
        overlap = {r["clip_id"] for r in csv.DictReader(f) if r.get("overlap", "").strip().lower() == "yes"}
    tasks = []
    for clip_dir in sorted(p for p in frames_dir.iterdir() if p.is_dir()):
        imgs = sorted(clip_dir.glob("*.jpg"))
        if not imgs:
            continue
        cid = clip_dir.name
        names = [f"{TEAM}_{cid}_ann{k}" for k in range(1, annotators + 1)] if cid in overlap else [f"{TEAM}_{cid}"]
        tasks += [(n, imgs) for n in names]
    return tasks


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--project", default=f"{TEAM}_Road")
    ap.add_argument("--labels", default="cvat/labels_v0.json")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--annotators", type=int, default=3, help="annotators in the team (3 for a team of 5, 2 for 4)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    labels = json.loads(Path(args.labels).read_text(encoding="utf-8"))
    tasks = plan_tasks(Path(args.frames), Path(args.sources), args.annotators)
    print(f"Project: {args.project} ({len(labels)} lớp: {', '.join(l['name'] for l in labels)})")
    for name, imgs in tasks:
        print(f"  task {name}: {len(imgs)} ảnh ({imgs[0].name} … {imgs[-1].name})")
    print(f"Tổng: {len(tasks)} task")
    if args.dry_run:
        return

    from cvat_sdk import make_client
    from cvat_sdk.core.proxies.tasks import ResourceType

    token = os.environ.get("CVAT_TOKEN")
    if token:
        auth = {"access_token": token}
    else:
        user = os.environ.get("CVAT_USER") or input("CVAT user: ")
        pw = os.environ.get("CVAT_PASSWORD") or getpass.getpass("CVAT password: ")
        auth = {"credentials": (user, pw)}

    with make_client(args.host, **auth) as client:
        project = next((p for p in client.projects.list() if p.name == args.project), None)
        if project:
            print(f"Dùng project có sẵn #{project.id}")
        else:
            project = client.projects.create({"name": args.project, "labels": labels})
            print(f"Đã tạo project #{project.id}")

        existing = {t.name for t in client.tasks.list() if t.project_id == project.id}
        for name, imgs in tasks:
            if name in existing:
                print(f"  bỏ qua {name}: đã có")
                continue
            task = client.tasks.create_from_data(
                spec={"name": name, "project_id": project.id},
                resources=[str(p) for p in imgs],
                resource_type=ResourceType.LOCAL,
                data_params={"image_quality": 100, "sorting_method": "lexicographical"},
            )
            print(f"  đã tạo {name} (#{task.id}, {task.size} frame)")
        print(f"Xong. Mở {args.host}/projects/{project.id}")


if __name__ == "__main__":
    main()
