from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, Iterable


def tokenize(value: str, salt: str = "portfolio-demo") -> str:
    return sha256(f"{salt}:{value}".encode()).hexdigest()[:20]


def to_bronze(records: Iterable[dict[str, Any]], source_file: str) -> list[dict[str, Any]]:
    loaded_at = datetime.now(timezone.utc).isoformat()
    return [{**record, "_source_file": source_file, "_loaded_at": loaded_at, "_raw_sequence": index} for index, record in enumerate(records)]


def to_silver(records: Iterable[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    latest: dict[str, dict[str, Any]] = {}
    rejected: list[dict[str, Any]] = []
    for record in records:
        reasons = []
        if not record.get("event_id"): reasons.append("MISSING_EVENT_ID")
        if record.get("event_type") not in {"ADMISSION", "DISCHARGE", "CLAIM"}: reasons.append("INVALID_EVENT_TYPE")
        try: datetime.fromisoformat(str(record.get("event_time", "")).replace("Z", "+00:00"))
        except ValueError: reasons.append("INVALID_EVENT_TIME")
        if reasons:
            rejected.append({**record, "_reason_codes": reasons})
            continue
        clean = {**record, "patient_token": tokenize(str(record.get("patient_id", "")))}
        clean.pop("patient_id", None)
        previous = latest.get(clean["event_id"])
        if previous is None or clean["event_time"] > previous["event_time"]:
            latest[clean["event_id"]] = clean
    return list(latest.values()), rejected


def to_gold(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], int] = defaultdict(int)
    for record in records:
        day = str(record["event_time"])[:10]
        grouped[(day, record["event_type"])] += 1
    return [{"event_date": day, "event_type": event_type, "event_count": count} for (day, event_type), count in sorted(grouped.items())]
