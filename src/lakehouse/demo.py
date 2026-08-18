import json
from .transforms import to_bronze, to_gold, to_silver


def main():
    raw = [
        {"event_id": "e1", "patient_id": "p100", "event_type": "ADMISSION", "event_time": "2026-08-16T10:00:00Z"},
        {"event_id": "e2", "patient_id": "p200", "event_type": "CLAIM", "event_time": "2026-08-16T11:00:00Z"},
        {"event_id": "e3", "patient_id": "p300", "event_type": "UNKNOWN", "event_time": "2026-08-16T12:00:00Z"},
    ]
    silver, rejected = to_silver(to_bronze(raw, "synthetic/events.json"))
    print(json.dumps({"silver": silver, "quarantine": rejected, "gold": to_gold(silver)}, indent=2))


if __name__ == "__main__": main()
