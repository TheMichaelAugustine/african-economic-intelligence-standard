import json
import unittest
from datetime import date
from pathlib import Path

from econreading.audit import audit, has_errors
from econreading.cli import main
from econreading.record import count_sentences, structure_errors
from econreading.register import is_stale, load_primitives, load_stressors, stale_after_days
from econreading.stressors import (beyond_normal, beyond_range, evaluate_path, get_path,
                                   real_value)

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2026, 12, 10)


def example(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class RegisterTests(unittest.TestCase):
    def test_twelve_primitives(self):
        self.assertEqual(len(load_primitives()["primitives"]), 12)

    def test_eight_stressors(self):
        self.assertEqual(len(load_stressors()["stressors"]), 8)

    def test_limits(self):
        self.assertEqual(stale_after_days("prices"), 50)
        self.assertEqual(stale_after_days("fx", "official"), 5)
        self.assertEqual(stale_after_days("fx", "parallel"), 3)
        self.assertIsNone(stale_after_days("policy"))

    def test_unknown_primitive(self):
        with self.assertRaises(KeyError):
            stale_after_days("weather")

    def test_staleness_boundary(self):
        self.assertFalse(is_stale("prices", date(2026, 10, 21), date(2026, 12, 10)))  # 50 days
        self.assertTrue(is_stale("prices", date(2026, 10, 20), date(2026, 12, 10)))   # 51 days
        self.assertFalse(is_stale("policy", date(2020, 1, 1), TODAY))


class StressorTests(unittest.TestCase):
    path = ["prices", "input cost", "margin", "price resistance", "demand"]

    def obs(self, *moves):
        return {link: {"moved": True, "on": on} for link, on in moves}

    def test_two_links_in_order_trigger(self):
        result = evaluate_path(self.path, self.obs(("prices", date(2026, 11, 1)), ("margin", date(2026, 11, 20))))
        self.assertTrue(result["triggered"])

    def test_one_link_does_not(self):
        result = evaluate_path(self.path, self.obs(("prices", date(2026, 11, 1))))
        self.assertFalse(result["triggered"])

    def test_wrong_order_does_not(self):
        result = evaluate_path(self.path, self.obs(("prices", date(2026, 11, 20)), ("margin", date(2026, 11, 5))))
        self.assertFalse(result["triggered"])
        self.assertIn("order", result["reason"])

    def test_outside_window_does_not(self):
        result = evaluate_path(self.path, self.obs(("prices", date(2026, 1, 1)), ("margin", date(2026, 11, 20))))
        self.assertFalse(result["triggered"])

    def test_paths_load(self):
        self.assertEqual(get_path("price_shock", "business")[0], "prices")

    def test_thresholds(self):
        history = [10, 11, 12, 11, 10, 12]
        self.assertTrue(beyond_range(13, history))
        self.assertFalse(beyond_range(11, history))
        self.assertTrue(beyond_normal(20, history))
        self.assertFalse(beyond_normal(11, history))

    def test_real_value(self):
        self.assertAlmostEqual(real_value(100, 100, 103), 97.09, places=2)


class RecordTests(unittest.TestCase):
    def test_sentence_count(self):
        self.assertEqual(count_sentences("Prices rose 3.1% in your state. Your spending rose 12%."), 2)
        self.assertEqual(count_sentences("You spent ₦48,200. That is more."), 2)
        self.assertEqual(count_sentences(""), 0)

    def test_missing_field(self):
        record = example("activity_ok.json")
        del record["comparator"]
        self.assertTrue(structure_errors(record))

    def test_contextual_needs_primitive(self):
        record = example("contextual_prices_ok.json")
        record["primitives"] = []
        self.assertTrue(structure_errors(record))


class AuditTests(unittest.TestCase):
    def codes(self, record):
        return {f.code for f in audit(record, TODAY)}

    def test_good_examples_pass(self):
        for name in ("activity_ok.json", "contextual_prices_ok.json"):
            self.assertFalse(has_errors(audit(example(name), TODAY)), name)

    def test_bad_example_fails_each_rule(self):
        codes = self.codes(example("fails_stale_and_cause.json"))
        self.assertTrue({"E002", "E003", "E004"} <= codes)
        self.assertTrue({"W001", "W002", "W004"} <= codes)

    def test_paused_reading_is_not_an_error(self):
        record = example("contextual_prices_ok.json")
        record["primitives"][0]["as_of"] = "2026-08-01"
        record["status"] = "paused"
        self.assertNotIn("E002", self.codes(record))

    def test_stale_reading_must_pause(self):
        record = example("contextual_prices_ok.json")
        record["primitives"][0]["as_of"] = "2026-08-01"
        self.assertIn("E002", self.codes(record))

    def test_cause_allowed_when_rule_met(self):
        record = example("contextual_prices_ok.json")
        record["note"] = "Your spending rose because food prices rose."
        record["stressor"] = {"id": "price_shock", "triggered": True,
                              "links_triggered": ["prices", "real income"], "window_days": 30}
        self.assertNotIn("E003", self.codes(record))

    def test_cause_refused_when_rule_not_met(self):
        record = example("contextual_prices_ok.json")
        record["note"] = "Your spending rose because food prices rose."
        self.assertIn("E003", self.codes(record))

    def test_sentence_limit(self):
        record = example("contextual_prices_ok.json")
        record["note"] = "One. Two. Three. Four."
        self.assertIn("E005", self.codes(record))


class CliTests(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(main(["audit", str(ROOT / "examples" / "activity_ok.json"), "--today", "2026-12-10"]), 0)
        self.assertEqual(main(["audit", str(ROOT / "examples" / "fails_stale_and_cause.json"), "--today", "2026-12-10"]), 1)


class SchemaTests(unittest.TestCase):
    def test_examples_match_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        schema = json.loads((ROOT / "spec" / "reading-record.schema.json").read_text(encoding="utf-8"))
        for name in ("activity_ok.json", "contextual_prices_ok.json", "fails_stale_and_cause.json"):
            jsonschema.validate(example(name), schema)


if __name__ == "__main__":
    unittest.main()
