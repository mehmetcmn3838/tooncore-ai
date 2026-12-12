"""TOONCORE AI v0.1: deterministic episode planning prototype."""
import argparse
import json
import sqlite3
from pathlib import Path
from uuid import uuid4

def plan_episode(title):
    if not title.strip():
        raise ValueError("Episode title is required")
    return {"title": title.strip(), "status": "draft", "scenes": [
        {"beat": "setup", "seconds": 5},
        {"beat": "problem", "seconds": 8},
        {"beat": "attempt", "seconds": 10},
        {"beat": "resolution", "seconds": 7}
    ], "publish_allowed": False}

def save_episode(db_path, plan):
    job_id = str(uuid4())
    with sqlite3.connect(db_path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS episodes (id TEXT PRIMARY KEY, plan TEXT NOT NULL)")
        db.execute("INSERT INTO episodes VALUES (?, ?)", (job_id, json.dumps(plan, ensure_ascii=False)))
    return job_id

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="The Lost Bolt")
    parser.add_argument("--db", default="data/studio.db")
    args = parser.parse_args()
    path = Path(args.db)
    path.parent.mkdir(parents=True, exist_ok=True)
    plan = plan_episode(args.title)
    print(json.dumps({"id": save_episode(path, plan), **plan}, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
