"""Export a network-free replay of the checks. Run from repository root."""
import base64
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.variety_split import DATA, PARTS, audit, partition, read
from benchmark_quality import variants_for, inspect_photo


def export(dest):
    source = read(DATA / "labels.csv")
    parts = {k: read(DATA / "splits" / (k + ".csv")) for k in PARTS}
    if parts != partition(source):
        raise ValueError("Run scripts/variety_split.py to verify the manifests first")
    counts = [Counter(r[2] for r in records) for records in [source, *parts.values()]]
    with (DATA / "labels.csv").open(encoding="utf-8-sig") as stream:
        names = {r["class_id"]: r["class_path"] for r in csv.DictReader(stream)}
    rows = [[k, names[k], *[c[k] for c in counts]] for k, _ in counts[0].most_common()]
    photos = []
    for i in range(2):
        raw = cv2.imdecode(np.fromfile(ROOT / "img" / f"{i}.jpg", np.uint8), cv2.IMREAD_COLOR)
        side = []
        for variant in variants_for(raw).values():
            result = inspect_photo(variant)
            preview = cv2.resize(variant, (560, 560), interpolation=cv2.INTER_AREA)
            result["src"] = base64.b64encode(cv2.imencode(".jpg", preview)[1]).decode()
            side.append(result)
        photos.append(side)
    baseline = json.loads((ROOT / "docs/variety-baseline.json").read_text(encoding="utf-8-sig"))
    payload = dict(old=baseline, current=audit(source, parts), photos=photos, rows=rows)
    template = Path(__file__).with_name("replay.html").read_text(encoding="utf-8-sig")
    dest.write_text(template.replace("__PAYLOAD__", json.dumps(payload).replace("<", r"\u003c")), encoding="utf8")


if __name__ == "__main__":
    export(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("coin-replay.html"))
