"""Refresh candidate inventory without activating unreviewed sources."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from source_discovery import discover
from unified_engine import write_private

def refresh(directories, inventory, scanner=None):
    scanner = scanner or discover
    path = Path(inventory)
    previous = json.loads(path.read_text()) if path.exists() else {}
    records = previous.get("candidates", {})
    now = datetime.now(timezone.utc).isoformat()
    failures = 0
    for directory in dict.fromkeys(directories):
        try:
            candidates = scanner(directory)
        except Exception:
            failures += 1
            continue
        for candidate in candidates:
            url = candidate["url"]
            record = records.setdefault(url, {"first_seen": now, "directories": [], "status": "review_required"})
            record["last_seen"] = now
            if directory not in record["directories"]:
                record["directories"].append(directory)
    write_private(path, json.dumps({"candidates": records, "directory_failures": failures}, indent=2) + "\n")
    return len(records), failures

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", help="Local file of approved public directory URLs")
    parser.add_argument("inventory")
    args = parser.parse_args()
    directories = [line.strip() for line in Path(args.directories).read_text().splitlines() if line.strip() and not line.lstrip().startswith("#")]
    count, failures = refresh(directories, args.inventory)
    print(f"Review inventory: {count}; directory failures: {failures}")
    return int(bool(failures))

if __name__ == "__main__":
    raise SystemExit(main())
