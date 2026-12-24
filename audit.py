import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

AUDIT_PATH = Path("data/audit.jsonl")
_LOCK = Lock()


def append_audit(record: dict) -> dict:
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {**record, "recorded_at": datetime.now(timezone.utc).isoformat()}
    encoded = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(encoded.encode()).hexdigest()
    row = {**payload, "record_hash": digest}
    with _LOCK, AUDIT_PATH.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    return row
