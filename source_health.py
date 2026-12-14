"""Persist retrieval health, not playback health, for approved sources."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from unified_engine import write_private

def record_health(path, sources, report):
    path = Path(path)
    records = json.loads(path.read_text()) if path.exists() else {}
    now = datetime.now(timezone.utc).isoformat()
    for index, kind, status in report:
        source = sources[index - 1]
        key = hashlib.sha256(json.dumps([source.kind, source.url, source.credential_ref]).encode()).hexdigest()
        row = records.setdefault(key, {"kind":kind,"consecutive_failures":0})
        row["last_attempt"] = now
        row["status"] = status
        if status == "success":
            row["last_success"] = now
            row["consecutive_failures"] = 0
        else:
            row["consecutive_failures"] += 1
    write_private(path, json.dumps(records, indent=2) + "\n")
