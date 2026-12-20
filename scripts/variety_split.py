"""Build and verify the paired variety manifests. Uses only the standard library."""
import argparse
import csv
import json
import random
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"
PARTS = ("train", "val", "test", "reserve")
FIELDS = ("front_img", "back_img", "class_id")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [tuple(row[k] for k in FIELDS) for row in csv.DictReader(stream)]


def identity(row):
    match = re.fullmatch(r"(\d+)_front_crop\.jpg", row[0])
    if not match or row[1] != match[1] + "_back_crop.jpg":
        raise ValueError(f"Mismatched pair: {row[:2]}")
    return match[1]


def partition(rows, seed=42):
    groups = defaultdict(list)
    seen = set()
    for entry in rows:
        row = tuple(str(x) for x in entry[:3])
        pid = identity(row)
        if pid in seen:
            raise ValueError(f"Duplicate coin id: {pid}")
        seen.add(pid)
        groups[row[2]].append(row)
    if not seen:
        raise ValueError("Empty catalog")
    result = {k: [] for k in PARTS}
    rng = random.Random(seed)
    for label in sorted(groups):
        group = sorted(groups[label])
        rng.shuffle(group)
        if len(group) < 3:
            result["reserve"].extend(group)
            continue
        n = max(1, round(len(group) * 0.15))
        result["val"].extend(group[:n])
        result["test"].extend(group[n:2*n])
        result["train"].extend(group[2*n:])
    for values in result.values():
        rng.shuffle(values)
    return result


def audit(rows, parts):
    ids = {k: {identity(r) for r in v} for k, v in parts.items()}
    all_rows = [r for v in parts.values() for r in v]
    return dict(
        rows=len(rows), classes=len({r[2] for r in rows}),
        sizes={k: len(v) for k, v in parts.items()},
        coverage={k: len({r[2] for r in v}) for k, v in parts.items()},
        overlaps={a+"_"+b: len(ids[a] & ids[b]) for a, b in combinations(parts, 2)},
        repeated=len(all_rows)-len(set.union(*ids.values())),
        missing=len(set(rows)-set(all_rows)), unexpected=len(set(all_rows)-set(rows)),
    )


def write_splits(rows, directory):
    parts = partition(rows)
    directory.mkdir(parents=True, exist_ok=True)
    for name, records in parts.items():
        with (directory / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows(records)
    return parts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--data", type=Path, default=DATA)
    args = parser.parse_args()
    folder = args.data / "splits"
    source = read(args.data / "labels.csv")
    if args.rebuild:
        write_splits(source, folder)
    saved = {k: read(folder / (k + ".csv")) for k in PARTS if (folder / (k + ".csv")).exists()}
    report = audit(source, saved)
    print(json.dumps(report, indent=2))
    if saved != partition(source):
        raise SystemExit("Manifest differs from deterministic split. Review before rebuilding.")
