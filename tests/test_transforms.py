import unittest
from lakehouse.transforms import tokenize, to_bronze, to_gold, to_silver


class TransformTest(unittest.TestCase):
    def test_token_is_stable_and_not_plaintext(self):
        self.assertEqual(tokenize("patient-1"), tokenize("patient-1"))
        self.assertNotIn("patient-1", tokenize("patient-1"))

    def test_silver_deduplicates_and_removes_phi(self):
        raw = [{"event_id":"e1","patient_id":"p1","event_type":"CLAIM","event_time":"2026-01-01T00:00:00Z"}, {"event_id":"e1","patient_id":"p1","event_type":"CLAIM","event_time":"2026-01-02T00:00:00Z"}]
        silver, rejected = to_silver(to_bronze(raw, "x.json"))
        self.assertEqual(len(silver), 1)
        self.assertNotIn("patient_id", silver[0])
        self.assertFalse(rejected)

    def test_invalid_record_is_quarantined(self):
        silver, rejected = to_silver([{"event_id":"e1","event_type":"BAD","event_time":"nope"}])
        self.assertFalse(silver)
        self.assertEqual(rejected[0]["_reason_codes"], ["INVALID_EVENT_TYPE", "INVALID_EVENT_TIME"])

    def test_gold_aggregates_by_day_and_type(self):
        gold = to_gold([{"event_time":"2026-01-01T01:00:00Z","event_type":"CLAIM"}, {"event_time":"2026-01-01T02:00:00Z","event_type":"CLAIM"}])
        self.assertEqual(gold[0]["event_count"], 2)


if __name__ == "__main__": unittest.main()
