import json
import unittest
from datetime import date
from pathlib import Path

from aeis.audit import audit, has_errors
from aeis.cli import main
from aeis.record import count_sentences, structure_errors
from aeis.conformance import level_for
from aeis.register import (country_codes, country_profile_errors, is_stale, load_country, load_primitives,
                           load_record_schema, load_rules, load_stressors, stale_after_days)
from aeis.stressors import (beyond_normal, beyond_range, evaluate_path, get_path,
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


class CountryTests(unittest.TestCase):
    def test_nigeria_profile_loads(self):
        self.assertIn("NG", country_codes())
        profile = load_country("NG")
        self.assertEqual(profile["currency"]["code"], "NGN")

    def test_nigeria_profile_is_consistent(self):
        self.assertEqual(country_profile_errors(load_country("NG")), [])

    def test_profile_limits_match_the_register(self):
        profile = load_country("NG")
        ids = {item["id"] for item in profile["primitives"]}
        self.assertEqual(ids, {"prices", "fx", "rates"})
        self.assertEqual(len(ids) + len(profile["not_yet_specified"]), 12)

    def test_inconsistent_profile_is_caught(self):
        profile = load_country("NG")
        profile["not_yet_specified"].remove("rent")
        self.assertTrue(country_profile_errors(profile))

    def test_unknown_country(self):
        with self.assertRaises(KeyError):
            load_country("ZZ")

    def test_unknown_country_is_a_warning(self):
        record = example("contextual_prices_ok.json")
        record["country"] = "ZZ"
        self.assertIn("W005", {f.code for f in audit(record, TODAY)})


class EconomyTests(unittest.TestCase):
    def test_unauthorised_cross_economy_is_an_error(self):
        findings = audit(example("cross_economy_unauthorised.json"), TODAY)
        self.assertIn("E008", {f.code for f in findings})

    def test_authorised_cross_economy_passes(self):
        record = example("cross_economy_unauthorised.json")
        record["cross_economy"]["authorised"] = True
        self.assertNotIn("E008", {f.code for f in audit(record, TODAY)})

    def test_bad_economy_value(self):
        record = example("activity_ok.json")
        record["economy"] = "household"
        self.assertTrue(structure_errors(record))


class ConformanceTests(unittest.TestCase):
    def level(self, *names):
        records = [example(n) for n in names]
        return level_for(records, [audit(r, TODAY) for r in records])["level"]

    def test_good_examples_reach_level_two(self):
        self.assertEqual(self.level("activity_ok.json", "contextual_prices_ok.json"), 2)

    def test_a_rule_break_stays_at_level_one(self):
        self.assertEqual(self.level("activity_ok.json", "fails_stale_and_cause.json"), 1)

    def test_cross_economy_break_stays_at_level_one(self):
        self.assertEqual(self.level("cross_economy_unauthorised.json"), 1)

    def test_no_country_stays_at_level_one(self):
        record = example("activity_ok.json")
        del record["country"]
        self.assertEqual(level_for([record], [audit(record, TODAY)])["level"], 1)

    def test_malformed_record_is_level_zero(self):
        record = example("activity_ok.json")
        del record["comparator"]
        self.assertEqual(level_for([record], [audit(record, TODAY)])["level"], 0)

    def test_empty_set_is_level_zero(self):
        self.assertEqual(level_for([], [])["level"], 0)

    def test_cli_minimum(self):
        good = str(ROOT / "examples" / "activity_ok.json")
        bad = str(ROOT / "examples" / "fails_stale_and_cause.json")
        self.assertEqual(main(["conformance", good, "--today", "2026-12-10", "--minimum", "2"]), 0)
        self.assertEqual(main(["conformance", bad, "--today", "2026-12-10", "--minimum", "2"]), 1)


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
        schema = json.loads((ROOT / "spec" / "intelligence-record.schema.json").read_text(encoding="utf-8"))
        for path in sorted((ROOT / "examples").glob("*.json")):
            jsonschema.validate(example(path.name), schema)

    def test_country_profiles_match_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        schema = json.loads((ROOT / "spec" / "country-profile.schema.json").read_text(encoding="utf-8"))
        for code in country_codes():
            jsonschema.validate(load_country(code), schema)


class RecomputeTests(unittest.TestCase):
    """The audit recomputes what a record claims, from the inputs it carries."""

    def codes(self, record):
        return {f.code for f in audit(record, TODAY)}

    def test_good_examples_recompute(self):
        for name in ("contextual_prices_ok.json", "contextual_stressor_ok.json"):
            self.assertEqual(self.codes(example(name)), set(), name)

    def test_real_figure_that_does_not_follow(self):
        record = example("contextual_prices_ok.json")
        record["figures"]["real"] = 48200
        self.assertIn("E009", self.codes(record))

    def test_real_figure_rounding_is_allowed(self):
        record = example("contextual_prices_ok.json")
        record["figures"]["real"] = 46797  # 46796.12 rounded up
        self.assertNotIn("E009", self.codes(record))

    def test_real_figure_without_indexes_cannot_be_recomputed(self):
        record = example("contextual_prices_ok.json")
        del record["figures"]["index_then"], record["figures"]["index_now"]
        codes = self.codes(record)
        self.assertIn("W006", codes)
        self.assertFalse(any(c.startswith("E") for c in codes))

    def test_one_index_without_the_other(self):
        record = example("contextual_prices_ok.json")
        del record["figures"]["index_now"]
        self.assertEqual(self.codes(record), {"E001"})

    def test_self_declared_trigger_is_caught(self):
        record = example("contextual_stressor_ok.json")
        record["stressor"]["observations"]["input cost"]["moved"] = False
        record["stressor"]["observations"]["margin"]["moved"] = False
        self.assertIn("E010", self.codes(record))

    def test_wrong_order_is_caught(self):
        record = example("contextual_stressor_ok.json")
        record["stressor"]["observations"]["prices"]["on"] = "2026-11-29"
        self.assertIn("E010", self.codes(record))

    def test_links_triggered_must_match(self):
        record = example("contextual_stressor_ok.json")
        record["stressor"]["links_triggered"] = ["prices", "input cost"]
        self.assertIn("E010", self.codes(record))

    def test_window_is_applied(self):
        record = example("contextual_stressor_ok.json")
        record["stressor"]["window_days"] = 10
        self.assertIn("E010", self.codes(record))

    def test_link_not_on_path(self):
        record = example("contextual_stressor_ok.json")
        record["stressor"]["observations"]["savings drawn down"] = {"moved": False}
        self.assertIn("E010", self.codes(record))

    def test_not_triggered_matches_observations(self):
        record = example("contextual_stressor_ok.json")
        record["note"] = "Your margin fell while your input cost rose."
        record["stressor"]["triggered"] = False
        for link in ("input cost", "margin"):
            record["stressor"]["observations"][link]["moved"] = False
            del record["stressor"]["observations"][link]["on"]
        self.assertEqual(self.codes(record), set())

    def test_triggered_without_observations(self):
        record = example("contextual_stressor_ok.json")
        del record["stressor"]["observations"]
        self.assertIn("W006", self.codes(record))

    def test_no_economy_means_no_path(self):
        record = example("contextual_stressor_ok.json")
        del record["economy"]
        self.assertIn("W006", self.codes(record))

    def test_moved_needs_a_date(self):
        record = example("contextual_stressor_ok.json")
        del record["stressor"]["observations"]["margin"]["on"]
        self.assertEqual(self.codes(record), {"E001"})


VECTORS = sorted((ROOT / "conformance" / "vectors").glob("*.json"))


def load_vector(path):
    return json.loads(path.read_text(encoding="utf-8"))


class VectorTests(unittest.TestCase):
    """The reference engine passes every conformance vector."""

    def test_there_are_vectors(self):
        self.assertGreater(len(VECTORS), 0)

    def test_engine_matches_every_vector(self):
        for path in VECTORS:
            vector = load_vector(path)
            with self.subTest(vector=path.name):
                found = audit(vector["record"], date.fromisoformat(vector["today"]))
                got = {"errors": sorted({f.code for f in found if f.level == "error"}),
                       "warnings": sorted({f.code for f in found if f.level == "warning"})}
                self.assertEqual(got, vector["expect"])

    def test_every_rule_has_a_vector(self):
        covered = {code for path in VECTORS for code in load_vector(path)["rules"]}
        self.assertEqual(set(load_rules()) - covered, set())

    def test_vectors_use_registered_codes(self):
        rules = load_rules()
        for path in VECTORS:
            vector = load_vector(path)
            for code in vector["expect"]["errors"]:
                self.assertEqual(rules[code]["severity"], "error", path.name)
            for code in vector["expect"]["warnings"]:
                self.assertEqual(rules[code]["severity"], "warning", path.name)

    def test_schema_agrees_on_validity(self):
        """A vector passes the JSON Schema exactly when it does not expect E001."""
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        validator = jsonschema.Draft202012Validator(load_record_schema(),
                                                    format_checker=jsonschema.FormatChecker())
        for path in VECTORS:
            vector = load_vector(path)
            with self.subTest(vector=path.name):
                invalid = any(True for _ in validator.iter_errors(vector["record"]))
                self.assertEqual(invalid, "E001" in vector["expect"]["errors"])


class SingleSourceTests(unittest.TestCase):
    """The specification is the one place a value is defined. These tests catch drift."""

    def test_schema_primitives_match_the_register(self):
        enum = load_record_schema()["properties"]["primitives"]["items"]["properties"]["primitive"]["enum"]
        self.assertEqual(sorted(enum), sorted(p["id"] for p in load_primitives()["primitives"]))

    def test_schema_stressors_match_the_register(self):
        enum = load_record_schema()["properties"]["stressor"]["properties"]["id"]["enum"]
        self.assertEqual(sorted(enum), sorted(s["id"] for s in load_stressors()["stressors"]))

    def test_schema_requires_a_variant_where_there_is_no_default(self):
        no_default = sorted(p["id"] for p in load_primitives()["primitives"]
                            if "default" not in [r["variant"] for r in p["stale_after"]])
        rule = load_record_schema()["properties"]["primitives"]["items"]["allOf"][0]
        self.assertEqual(sorted(rule["if"]["properties"]["primitive"]["enum"]), no_default)

    def test_rules_register_is_well_formed(self):
        for code, rule in load_rules().items():
            self.assertRegex(code, r"^[EW]\d{3}$")
            self.assertEqual(rule["severity"], "error" if code.startswith("E") else "warning", code)
            if rule["severity"] == "warning":
                self.assertIsNone(rule["blocks_level"], code)
            else:
                self.assertIn(rule["blocks_level"], (1, 2), code)

    def test_every_code_the_engine_can_emit_is_registered(self):
        import re
        source = (ROOT / "src" / "aeis" / "audit.py").read_text(encoding="utf-8")
        emitted = set(re.findall(r'finding\("([EW]\d{3})"', source))
        self.assertEqual(emitted, set(load_rules()))

    def test_severity_comes_from_the_register(self):
        rules = load_rules()
        for f in audit(example("fails_stale_and_cause.json"), TODAY):
            self.assertEqual(f.level, rules[f.code]["severity"])


class RobustnessTests(unittest.TestCase):
    """A malformed record is reported as E001. The audit never raises."""

    def mutations(self):
        def set_(key, value):
            return lambda r: r.__setitem__(key, value)

        def set_primitive(value):
            return lambda r: r["primitives"].__setitem__(0, value)

        return {
            "primitive without as_of": lambda r: r["primitives"][0].pop("as_of"),
            "unknown variant": set_primitive({"primitive": "fx", "variant": "black", "as_of": "2026-12-01"}),
            "fx without a variant": set_primitive({"primitive": "fx", "as_of": "2026-12-01"}),
            "primitives not a list": set_("primitives", "prices"),
            "primitive not an object": set_primitive("prices"),
            "stressor not an object": set_("stressor", "price_shock"),
            "triggered not a boolean": set_("stressor", {"id": "price_shock", "triggered": "yes"}),
            "note not text": set_("note", 5),
            "nominal not a number": lambda r: r["figures"].__setitem__("nominal", "48200"),
            "bad date": set_("as_of", "05/12/2026"),
        }

    def test_mutations_are_reported_not_raised(self):
        for name, mutate in self.mutations().items():
            record = example("contextual_prices_ok.json")
            mutate(record)
            codes = {f.code for f in audit(record, TODAY)}
            self.assertEqual(codes, {"E001"}, name)

    def test_non_object_record(self):
        for value in ("hello", 5, None, []):
            self.assertEqual({f.code for f in audit(value, TODAY)}, {"E001"})


if __name__ == "__main__":
    unittest.main()
