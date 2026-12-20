"""The audit checker.

Tests an intelligence record against the standard and returns findings. An error means the
reading breaks a rule of the standard. A warning means it probably does and needs a human look.
"""

import re
from dataclasses import dataclass
from datetime import date
from typing import List

from .record import MAX_SENTENCES, card_sentence_count, parse_date, structure_errors
from .register import country_codes, is_stale, load_rules, load_stressors
from .stressors import evaluate_path, get_path, real_value

CAUSAL = re.compile(
    r"\b(because|caused by|due to|as a result of|driven by|owing to|thanks to|results? from|led to|the reason)\b",
    re.IGNORECASE,
)
ADVICE = re.compile(
    r"\b(you should|you must|you need to|we recommend|consider|try to|make sure|ought to)\b",
    re.IGNORECASE,
)
PREDICTION = re.compile(
    r"\b(will (rise|fall|increase|decrease|drop|go up|go down|grow|keep|continue)|is expected to|are expected to|expect|forecast|likely to|going to)\b",
    re.IGNORECASE,
)
PRICE_LINKED = {"prices", "fx"}
# The real figure must follow from its index readings to within one unit of the currency,
# which allows for rounding to whole units.
REAL_TOLERANCE = 1.0


@dataclass
class Finding:
    level: str  # "error" or "warning"
    code: str
    message: str

    def as_dict(self) -> dict:
        return {"level": self.level, "code": self.code, "message": self.message}


RULES = load_rules()


def finding(code: str, message: str) -> Finding:
    """A finding whose severity is taken from the rules register (spec/rules.json)."""
    return Finding(RULES[code]["severity"], code, message)


def audit(record: dict, today: date) -> List[Finding]:
    findings: List[Finding] = []
    problems = structure_errors(record)
    if problems:
        return [finding("E001", problem) for problem in problems]

    parts = {name: record.get(name, "") for name in ("primary", "context", "note")}
    text = " ".join(parts.values())

    # E002: a stale source must pause the reading.
    stale = []
    for item in record["primitives"]:
        as_of = parse_date(item["as_of"], "primitives.as_of")
        variant = item.get("variant", "default")
        if is_stale(item["primitive"], as_of, today, variant):
            stale.append(item["primitive"])
    if stale and record["status"] != "paused":
        findings.append(finding("E002",
            f"The reading draws on a stale source ({', '.join(stale)}) and is not paused."))
    if record["status"] == "paused" and not stale:
        findings.append(finding("W003",
            "The reading is paused but no source is past its limit."))

    # E003: a cause may be named only when a stressor trigger rule was met.
    stressor = record.get("stressor")
    triggered = bool(stressor and stressor.get("triggered"))
    if CAUSAL.search(text) and not triggered:
        findings.append(finding("E003",
            "The text names a cause, but no stressor trigger rule was met. State co-movement instead."))
    if stressor and stressor.get("triggered") and len(stressor.get("links_triggered", [])) < 2:
        findings.append(finding("E007",
            "A stressor is marked triggered with fewer than two links moved."))

    # E004: every reading needs a comparator.
    if record["comparator"]["type"] == "none":
        findings.append(finding("E004",
            "The reading has no comparator. Set it against the operator's usual or a named outside reading."))

    # E005: sentence limit for the three parts.
    count = card_sentence_count(record)
    if count > MAX_SENTENCES:
        findings.append(finding("E005",
            f"The reading runs {count} sentences. The limit is {MAX_SENTENCES}."))

    # E008: a record that draws on both economies needs the operator's authorisation.
    cross = record.get("cross_economy")
    if cross and cross.get("authorised") is not True:
        findings.append(finding("E008",
            "The record draws on both economies without the operator's authorisation."))

    # W005: the country has no profile in this release.
    country = record.get("country")
    if country and country not in country_codes():
        findings.append(finding("W005",
            f"There is no country profile for '{country}'. Add one before claiming conformance."))

    # W001 and W002: advice, prediction, nominal figures without a real figure.
    if ADVICE.search(text):
        findings.append(finding("W001", "The text may give advice. Describe, do not advise."))
    if PREDICTION.search(text):
        findings.append(finding("W004", "The text may predict. Predictions are out of scope in v0.2."))
    figures = record.get("figures")
    linked = PRICE_LINKED & {item["primitive"] for item in record["primitives"]}
    if figures and linked and "real" not in figures:
        findings.append(finding("W002",
            "A nominal figure is shown with a price-linked reading but no real figure beside it."))

    # E009, E010 and W006: recompute what the record claims, from the inputs it carries.
    findings.extend(_recompute_real(figures))
    findings.extend(_recompute_stressor(record))
    return findings


def _recompute_real(figures) -> List[Finding]:
    if not figures or "real" not in figures:
        return []
    if "index_then" not in figures:
        return [finding("W006",
            "The real figure cannot be recomputed: give index_then and index_now beside it.")]
    expected = real_value(figures["nominal"], figures["index_then"], figures["index_now"])
    if abs(figures["real"] - expected) > REAL_TOLERANCE:
        return [finding("E009",
            f"The real figure is {figures['real']}, but the index readings give {expected:.2f}.")]
    return []


def _recompute_stressor(record: dict) -> List[Finding]:
    stressor = record.get("stressor")
    if not stressor:
        return []
    observations = stressor.get("observations")
    if observations is None:
        if stressor["triggered"]:
            return [finding("W006",
                "The stressor is marked triggered but cannot be recomputed: give the observations for each link.")]
        return []
    economy = record.get("economy")
    if economy is None:
        return [finding("W006",
            "The stressor cannot be recomputed: the record does not name its economy, so the path is unknown.")]
    path = get_path(stressor["id"], economy)
    off_path = [link for link in observations if link not in path]
    if off_path:
        return [finding("E010",
            f"The observations name links that are not on the {economy} path of {stressor['id']}: "
            f"{', '.join(off_path)}.")]
    parsed = {link: {"moved": obs["moved"], "on": parse_date(obs["on"], "on") if "on" in obs else None}
              for link, obs in observations.items()}
    window = stressor.get("window_days") or load_stressors()["trigger_rule"]["default_window_days"]
    result = evaluate_path(path, parsed, window)
    if result["triggered"] != stressor["triggered"]:
        stated = "triggered" if stressor["triggered"] else "not triggered"
        return [finding("E010",
            f"The record says the stressor was {stated}, but its observations give a different result: "
            f"{result['reason']}")]
    if result["triggered"] and set(result["links_triggered"]) != set(stressor.get("links_triggered", [])):
        return [finding("E010",
            f"The links that moved, by the observations, are {', '.join(result['links_triggered'])}. "
            "links_triggered does not match.")]
    return []


def has_errors(findings: List[Finding]) -> bool:
    return any(f.level == "error" for f in findings)
