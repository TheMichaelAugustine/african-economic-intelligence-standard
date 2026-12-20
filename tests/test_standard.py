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
        self.assertEqual(len(ids), 12)
        self.assertEqual(profile["not_yet_specified"], [])

    def test_inconsistent_profile_is_caught(self):
        profile = load_country("NG")
        profile["primitives"] = [p for p in profile["primitives"] if p["id"] != "rent"]
        self.assertTrue(country_profile_errors(profile))
        profile = load_country("NG")
        profile["not_yet_specified"] = ["rent"]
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


# --------------------------------------------------------------------------------------------
# 0.5: the full register, the 20 areas, measures, exposure, peers and languages
# --------------------------------------------------------------------------------------------
from aeis.measures import FORMULAS, compute, measure_input_errors
from aeis.register import (load_areas, load_languages, load_measures, peer_rules, stressor_window_days)

SPEC = ROOT / "spec"
PRIMITIVE_FIELDS = ("id", "name", "family", "status", "specified_in", "measures", "definition", "unit", "economies", "geography",
                    "stale_after", "refresh", "movement_test", "typical_lag_days", "binding", "source_types", "known_limits",
                    "rules", "evidence_status")


class FullRegisterTests(unittest.TestCase):
    def test_every_primitive_is_fully_specified(self):
        data = load_primitives()
        for p in data["primitives"]:
            with self.subTest(primitive=p["id"]):
                for field in PRIMITIVE_FIELDS:
                    self.assertIn(field, p)
                self.assertEqual(p["status"], "specified")
                self.assertTrue(p["refresh"])
                self.assertIn(p["family"], data["families"])
                self.assertTrue(set(p["economies"]) <= {"personal", "business"})

    def test_evidence_statuses_are_honest(self):
        data = load_primitives()
        for p in data["primitives"]:
            self.assertIn(p["evidence_status"], data["evidence_statuses"])
            self.assertIn(p["movement_test"]["evidence_status"], data["evidence_statuses"])
            # No threshold has been tested against real readings yet. This test is changed
            # only when a published test result exists for the value.
            self.assertEqual(p["evidence_status"], "proposed", p["id"])
        for s in load_stressors()["stressors"]:
            for th in s["thresholds"]:
                self.assertEqual(th["evidence_status"], "proposed", s["id"])

    def test_variants_are_unique_and_described(self):
        for p in load_primitives()["primitives"]:
            names = [v["variant"] for v in p["stale_after"]]
            self.assertEqual(len(names), len(set(names)), p["id"])
            for v in p["stale_after"]:
                self.assertTrue(v["definition"], (p["id"], v["variant"]))

    def test_finance_is_a_minority_of_the_register(self):
        families = [p["family"] for p in load_primitives()["primitives"]]
        self.assertEqual(families.count("money"), 2)
        self.assertEqual(len(families), 12)

    def test_relationships_name_known_primitives(self):
        ids = set(p["id"] for p in load_primitives()["primitives"])
        for rel in load_primitives()["relationships"]:
            self.assertTrue(set(rel["from"]) <= ids)

    def test_peer_rules(self):
        rules = peer_rules()
        self.assertEqual(rules["minimum_group_size"], 20)
        self.assertEqual(rules["maximum_attributes"], 3)
        self.assertTrue(rules["consent_required"])

    def test_back_compat_default_variants(self):
        """A reading written to 0.2 with no variant still works wherever 0.2 allowed it."""
        for pid in ("prices", "rates", "rent", "fuel", "supply", "wages", "demand", "peers", "policy", "infrastructure"):
            stale_after_days(pid)  # raises KeyError if the default variant has been removed


class AreaTests(unittest.TestCase):
    def test_twenty_four_areas(self):
        areas = load_areas()
        self.assertEqual(len(areas), 24)
        self.assertEqual(sum(a["economy"] == "personal" for a in areas.values()), 6)
        self.assertEqual(sum(a["economy"] == "business" for a in areas.values()), 18)
        self.assertEqual(sorted(a["id"] for a in areas.values() if a["depth"] == "light"),
                         ["online_identity", "reports", "support", "website"])

    def test_groups(self):
        areas = load_areas()
        count = {}
        for a in areas.values():
            count[a["group"]] = count.get(a["group"], 0) + 1
        self.assertEqual(count, {"personal": 6, "commerce": 9, "organisation": 4, "money": 5})

    def test_names_are_plain(self):
        for a in load_areas().values():
            self.assertNotIn("Juliana", json.dumps(a))

    def test_exposures_name_real_primitives(self):
        ids = {p["id"] for p in load_primitives()["primitives"]}
        for a in load_areas().values():
            self.assertTrue(a["exposed_to"], a["id"])
            for b in a["exposed_to"]:
                self.assertIn(b["primitive"], ids)
                self.assertTrue(b["how"])

    def test_areas_and_measures_agree(self):
        areas, measures = load_areas(), load_measures()
        for a in areas.values():
            for m in a["measures"]:
                self.assertIn(a["id"], measures[m]["areas"], (a["id"], m))
                self.assertIn(a["economy"], measures[m]["economies"], (a["id"], m))
        for m in measures.values():
            for area in m["areas"]:
                self.assertIn(m["id"], areas[area]["measures"], (m["id"], area))

    def test_every_area_is_reached_by_a_stressor(self):
        reached = set()
        for s in load_stressors()["stressors"]:
            for econ, ids in s["touches"].items():
                reached.update(ids)
        self.assertEqual(reached, set(load_areas()))

    def test_stressor_touches_follow_exposure(self):
        areas = load_areas()
        for s in load_stressors()["stressors"]:
            for econ, ids in s["touches"].items():
                for area in ids:
                    with self.subTest(stressor=s["id"], area=area):
                        self.assertEqual(areas[area]["economy"], econ)
                        bound = {b["primitive"] for b in areas[area]["exposed_to"]}
                        self.assertTrue(bound & set(s["signalled_by"]))

    def test_no_area_is_finance_only(self):
        """Money primitives (fx and rates) are never all of an area's exposure, except where the area is about money."""
        money_areas = {"banking", "invoicing", "investments", "personal_finance", "records"}
        for a in load_areas().values():
            if a["id"] in money_areas:
                continue
            bound = {b["primitive"] for b in a["exposed_to"]}
            self.assertTrue(bound - {"fx", "rates"}, a["id"])


class FinanceShareTests(unittest.TestCase):
    """Finance is one part of economic life, never most of the register. These tests fail if it grows past a quarter."""

    LIMIT = 0.25

    def test_finance_is_at_most_a_quarter_of_the_measures(self):
        measures = load_measures()
        finance = [m for m in measures.values() if m["counts_as_finance"]]
        self.assertLessEqual(len(finance) / len(measures), self.LIMIT, [m["id"] for m in finance])

    def test_finance_is_at_most_a_quarter_of_the_areas(self):
        areas = load_areas()
        finance = [a for a in areas.values() if a["counts_as_finance"]]
        self.assertLessEqual(len(finance) / len(areas), self.LIMIT, [a["id"] for a in finance])

    def test_every_measure_and_area_says_whether_it_counts_as_finance(self):
        for m in load_measures().values():
            self.assertIsInstance(m["counts_as_finance"], bool, m["id"])
        for a in load_areas().values():
            self.assertIsInstance(a["counts_as_finance"], bool, a["id"])

    def test_every_non_finance_area_has_a_measure_that_is_not_finance(self):
        measures = load_measures()
        for a in load_areas().values():
            if a["counts_as_finance"] or a["depth"] == "light" and not a["measures"]:
                continue
            others = [m for m in a["measures"] if not measures[m]["counts_as_finance"]]
            self.assertTrue(others, a["id"])

    def test_each_economy_has_measures_that_are_not_about_money(self):
        measures = load_measures()
        for econ in ("personal", "business"):
            mine = [m for m in measures.values() if econ in m["economies"]]
            other = [m for m in mine if not m["counts_as_finance"]]
            self.assertGreaterEqual(len(other) / len(mine), 0.6, econ)

    def test_good_examples_are_at_most_a_quarter_finance(self):
        measures = load_measures()
        used = []
        for path in sorted((ROOT / "examples").glob("*_ok.json")):
            for m in json.loads(path.read_text(encoding="utf-8")).get("measures", []):
                used.append(m["measure"])
        finance = [m for m in used if measures[m]["counts_as_finance"]]
        self.assertGreaterEqual(len(used), 8)
        self.assertLessEqual(len(finance) / len(used), self.LIMIT, finance)

    def test_passing_measure_vectors_are_at_most_a_quarter_finance(self):
        measures = load_measures()
        used = []
        for path in (ROOT / "conformance" / "vectors").glob("*pass-measure-*.json"):
            for m in json.loads(path.read_text(encoding="utf-8"))["record"]["measures"]:
                used.append(m["measure"])
        finance = [m for m in used if measures[m]["counts_as_finance"]]
        self.assertLessEqual(len(finance) / len(used), 0.25, len(finance))


class MeasureTests(unittest.TestCase):
    def test_every_measure_has_a_formula_and_the_same_inputs(self):
        measures = load_measures()
        self.assertEqual(set(FORMULAS), set(measures))
        for mid, spec in measures.items():
            inputs = {name: 2.0 for name in spec["inputs"]}
            self.assertEqual(measure_input_errors(mid, inputs), [], mid)
            compute(mid, inputs)  # the formula reads exactly the register's inputs

    def test_known_values(self):
        cases = {
            "stock_out_percent": (dict(days_out_of_stock=6, days_in_period=30), 20),
            "reach_growth_percent": (dict(reach_now=1500, reach_then=1200), 25),
            "average_fulfilment_days": (dict(total_days=90, orders_delivered=30), 3),
            "power_availability_percent": (dict(hours_supplied=540, hours_in_period=720), 75),
            "real_amount": (dict(nominal=100000, index_then=100, index_now=125), 80000),
            "margin_percent": (dict(revenue=500000, cost=380000), 24),
            "runway_days": (dict(cash=900000, monthly_outflow=300000), 90),
            "monthly_interest": (dict(balance=1200000, annual_rate_percent=24), 24000),
            "receivable_days": (dict(receivables=450000, revenue=900000, period_days=30), 15),
        }
        for mid, (inputs, value) in cases.items():
            self.assertAlmostEqual(compute(mid, inputs), value, places=6, msg=mid)

    def test_real_amount_agrees_with_real_value(self):
        self.assertAlmostEqual(compute("real_amount", dict(nominal=48200, index_then=100, index_now=103)),
                               real_value(48200, 100, 103))

    def test_divisors_must_be_above_their_bound(self):
        with self.assertRaises(ValueError):
            compute("margin_percent", dict(revenue=0, cost=1))
        with self.assertRaises(ValueError):
            compute("real_return_percent", dict(nominal_return_percent=5, inflation_percent=-100))

    def test_wrong_inputs_are_reported(self):
        self.assertTrue(measure_input_errors("margin_percent", {"revenue": 1}))
        self.assertTrue(measure_input_errors("margin_percent", dict(revenue=1, cost=1, extra=2)))
        self.assertTrue(measure_input_errors("not_a_measure", {}))

    def test_cli_measure_and_areas(self):
        self.assertEqual(main(["measure", "margin_percent", "--input", "revenue=100", "--input", "cost=80"]), 0)
        self.assertEqual(main(["measure", "margin_percent", "--input", "revenue=0", "--input", "cost=80"]), 2)
        self.assertEqual(main(["areas"]), 0)
        self.assertEqual(main(["areas", "--measures"]), 0)


class StressorRegisterTests(unittest.TestCase):
    def test_thresholds_cover_the_signals(self):
        for s in load_stressors()["stressors"]:
            self.assertEqual([t["primitive"] for t in s["thresholds"]], s["signalled_by"], s["id"])

    def test_default_windows(self):
        self.assertEqual(stressor_window_days("price_shock"), 30)
        self.assertEqual(stressor_window_days("demand_shift"), 60)
        self.assertEqual(stressor_window_days("seasonality"), 90)

    def test_compound_rule_is_stated(self):
        self.assertIn("never added together", load_stressors()["compound_rule"]["statement"])

    def test_paths_still_run_to_the_record_schema(self):
        enum = load_record_schema()["properties"]["stressor"]["properties"]["id"]["enum"]
        self.assertEqual(enum, [s["id"] for s in load_stressors()["stressors"]])


class CountryV05Tests(unittest.TestCase):
    def test_three_countries(self):
        self.assertEqual(country_codes(), ["GH", "KE", "NG"])

    def test_each_profile_specifies_every_primitive(self):
        register = {p["id"]: p for p in load_primitives()["primitives"]}
        for code in country_codes():
            profile = load_country(code)
            with self.subTest(country=code):
                self.assertEqual(country_profile_errors(profile), [])
                self.assertEqual(profile["not_yet_specified"], [])
                self.assertEqual({p["id"] for p in profile["primitives"]}, set(register))
                for item in profile["primitives"]:
                    allowed = {v["variant"] for v in register[item["id"]]["stale_after"]}
                    self.assertTrue(set(item.get("variants", [])) <= allowed, (code, item["id"]))
                self.assertIn("review", profile)

    def test_unreviewed_profiles_say_so(self):
        for code in ("GH", "KE"):
            self.assertEqual(load_country(code)["review"]["in_country_review"], "pending")

    def test_profiles_name_no_provider(self):
        for code in country_codes():
            text = json.dumps(load_country(code))
            for name in ("Juliana", "Anchor", "Mono", "AbokiFX", "Frankfurter"):
                self.assertNotIn(name, text)


class LanguageTests(unittest.TestCase):
    def test_register(self):
        langs = load_languages()
        self.assertEqual(langs["en"]["status"], "specified")
        self.assertEqual(langs["fr"]["status"], "draft")
        self.assertIn(langs["sw"]["status"], ("planned",))

    def test_phrase_lists_match_the_register(self):
        rules = load_rules()
        for lang, info in load_languages().items():
            have = all(lang in rules[code]["patterns"] for code in ("E003", "W001", "W004"))
            self.assertEqual(have, info["phrase_lists"], lang)

    def test_no_language_beyond_english_is_marked_specified(self):
        for lang, info in load_languages().items():
            if lang != "en":
                self.assertNotEqual(info["status"], "specified", lang)

    def test_schema_language_enum_matches_register(self):
        enum = load_record_schema()["properties"]["language"]["enum"]
        self.assertEqual(enum, list(load_languages()))


class SpecVersionTests(unittest.TestCase):
    def test_every_spec_file_is_at_the_same_version(self):
        from aeis import __version__
        for name in ("primitives", "stressors", "measures", "economy-areas", "languages", "rules"):
            data = json.loads((SPEC / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(data["version"], "0.5.1", name)
        self.assertEqual(__version__, "0.5.1")
        for code in country_codes():
            self.assertEqual(load_country(code)["version"], "0.5.1", code)

    def test_no_em_dashes_in_the_specification(self):
        for path in list(SPEC.rglob("*.json")) + list((ROOT / "docs").glob("*.md")) + [ROOT / "README.md"]:
            self.assertNotIn("\u2014", path.read_text(encoding="utf-8"), str(path))

    def test_the_word_live_is_not_used_as_a_status(self):
        for path in (ROOT / "docs").glob("*.md"):
            text = path.read_text(encoding="utf-8").lower()
            self.assertNotIn("is live", text, str(path))
            self.assertNotIn("went live", text, str(path))


class ExampleTests(unittest.TestCase):
    def test_every_good_example_passes_the_audit_and_the_schema(self):
        try:
            import jsonschema
        except ImportError:
            jsonschema = None
        schema = load_record_schema()
        paths = sorted((ROOT / "examples").glob("*_ok.json"))
        self.assertGreaterEqual(len(paths), 9)
        for path in paths:
            with self.subTest(example=path.name):
                record = example(path.name)
                self.assertEqual([f.code for f in audit(record, TODAY) if f.level == "error"], [])
                if jsonschema:
                    jsonschema.validate(record, schema, format_checker=jsonschema.FormatChecker())
