"""Intelligence records: structure checks and the sentence count for the card standard."""

import re
from datetime import date

from .register import primitive_ids, load_stressors

KINDS = ("activity", "contextual", "external")
CONFIDENCE = ("high", "medium", "low")
STATUS = ("current", "paused")
ECONOMIES = ("personal", "business")
COMPARATORS = ("own_usual", "outside_reading", "previous_period", "none")
REQUIRED = ("record_id", "kind", "primary", "context", "primitives",
            "comparator", "as_of", "confidence", "status")
MAX_SENTENCES = 5


def parse_date(value, field: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a date written YYYY-MM-DD")


def count_sentences(text: str) -> int:
    """Count sentences. Decimals and common abbreviations do not end a sentence."""
    if not text or not text.strip():
        return 0
    t = re.sub(r"(?<=\d)\.(?=\d)", "<d>", text.strip())
    t = re.sub(r"\b(e\.g|i\.e|vs|approx|etc)\.", lambda m: m.group(0).replace(".", "<d>"), t, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(“₦$])", t)
    return len([p for p in parts if p.strip()])


def card_sentence_count(record: dict) -> int:
    return sum(count_sentences(record.get(part, "")) for part in ("primary", "context", "note"))


def structure_errors(record: dict) -> list:
    """Return a list of plain-language problems with the record's structure."""
    errors = []
    for field in REQUIRED:
        if field not in record or record[field] in (None, ""):
            if field == "primitives" and record.get(field) == []:
                continue
            errors.append(f"Missing required field '{field}'.")
    if errors:
        return errors
    if record["kind"] not in KINDS:
        errors.append(f"kind must be one of {', '.join(KINDS)}.")
    if record["confidence"] not in CONFIDENCE:
        errors.append(f"confidence must be one of {', '.join(CONFIDENCE)}.")
    if record["status"] not in STATUS:
        errors.append(f"status must be one of {', '.join(STATUS)}.")
    comparator = record["comparator"]
    if not isinstance(comparator, dict) or comparator.get("type") not in COMPARATORS:
        errors.append(f"comparator.type must be one of {', '.join(COMPARATORS)}.")
    known = set(primitive_ids())
    for item in record["primitives"]:
        if item.get("primitive") not in known:
            errors.append(f"Unknown primitive '{item.get('primitive')}'.")
        for key in ("as_of", "stale_after"):
            if item.get(key) is not None:
                try:
                    parse_date(item[key], f"primitives.{key}")
                except ValueError as err:
                    errors.append(str(err))
    try:
        parse_date(record["as_of"], "as_of")
    except ValueError as err:
        errors.append(str(err))
    stressor = record.get("stressor")
    if stressor:
        ids = {s["id"] for s in load_stressors()["stressors"]}
        if stressor.get("id") not in ids:
            errors.append(f"Unknown stressor '{stressor.get('id')}'.")
    if "country" in record and not re.fullmatch(r"[A-Z]{2}", str(record["country"])):
        errors.append("country must be a two-letter ISO 3166-1 code in capitals.")
    if "economy" in record and record["economy"] not in ECONOMIES:
        errors.append(f"economy must be one of {', '.join(ECONOMIES)}.")
    if "cross_economy" in record:
        cross = record["cross_economy"]
        if not isinstance(cross, dict) or not isinstance(cross.get("authorised"), bool):
            errors.append("cross_economy must state authorised as true or false.")
    if record["kind"] in ("contextual", "external") and not record["primitives"]:
        errors.append("A contextual or external reading must name at least one primitive.")
    return errors
