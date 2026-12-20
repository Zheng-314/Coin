"""Build a local search index from tracked metadata, without replacing an existing catalog."""
import csv
import json
import sqlite3
from pathlib import Path

from utils.helpers import extract_dynasty, extract_province

ROOT = Path(__file__).resolve().parents[1]


def seed_catalog(conn, source):
    if conn.execute("SELECT 1 FROM sqlite_master WHERE name='item'").fetchone():
        return None
    conn.execute("BEGIN IMMEDIATE")
    conn.execute("CREATE TABLE item(pid TEXT PRIMARY KEY, url TEXT, text TEXT, c0 TEXT)")
    count = missing = duplicates = 0
    for row in csv.DictReader(source):
        pid, name = row["pcgs_id"].strip(), row["coin_name"].strip()
        if not pid or not name:
            missing += 1
            continue
        year = row["year"].strip()
        grade = (row["kind"] + row["score"]).strip()
        record = dict(title=" ".join([name, year, grade]).strip(), category="机制银币",
                      year=int(year) if year.isdecimal() else None, grade=grade,
                      dynasty=extract_dynasty(name), province=extract_province(name),
                      source=row["source"])
        inserted = conn.execute(
            "INSERT INTO item VALUES (?, '', ?, 'jizhiyinbi') ON CONFLICT(pid) DO NOTHING",
            (pid, json.dumps(record, ensure_ascii=False)),
        ).rowcount
        count += inserted
        duplicates += 1 - inserted
    return dict(indexed=count, missing=missing, duplicates=duplicates)


if __name__ == "__main__":
    from database_setup import setup_database

    instance = ROOT / "backend" / "instance"
    setup_database(instance / "user.db")
    with sqlite3.connect(instance / "item.db") as db:
        with (ROOT / "data" / "metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
            print(seed_catalog(db, stream) or "Existing item table preserved")
