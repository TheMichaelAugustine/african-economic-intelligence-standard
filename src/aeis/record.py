"""Intelligence records: structure checks and the sentence count for the card standard."""

import re
from datetime import date

from .measures import measure_input_errors
from .register import load_areas, load_languages, load_primitives, load_record_schema, load_stressors

# The allowed values are read from the record schema, so the schema is the one place
# they are defined.
_SCHEMA = load_record_schema()
_FIELDS = _SCHEMA["properties"]
KINDS = tuple(_FIELDS["kind"]["enum"])
CONFIDENCE = tuple(_FIELDS["confidence"]["enum"])
STATUS = tuple(_FIELDS["status"]["enum"])
ECONOMIES = tuple(_FIELDS["economy"]["enum"])
COMPARATORS = tuple(_FIELDS["comparator"]["properties"]["type"]["enum"])
REQUIRED = tuple(_SCHEMA["required"])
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


def _is_text(value) -> bool:
    return isinstance(value, str)


def structure_errors(record) -> list:
    """Return a list of plain-language problems with the record's structure.

    Any record, however malformed, gets a list of problems back rather than an exception,
    so that the audit can report it.
    """
    if not isinstance(record, dict):
        return ["A record must be a JSON object."]
    errors = []
    for field in REQUIRED:
        if field not in record or record[field] in (None, ""):
            if field == "primitives" and record.get(field) == []:
                continue
            errors.append(f"Missing required field '{field}'.")
    if errors:
        return errors
    for field in ("record_id", "primary", "context"):
        if not _is_text(record[field]):
            errors.append(f"{field} must be text.")
    if "note" in record and not _is_text(record["note"]):
        errors.append("note must be text.")
    if record["kind"] not in KINDS:
        errors.append(f"kind must be one of {', '.join(KINDS)}.")
    if record["confidence"] not in CONFIDENCE:
        errors.append(f"confidence must be one of {', '.join(CONFIDENCE)}.")
    if record["status"] not in STATUS:
        errors.append(f"status must be one of {', '.join(STATUS)}.")
    comparator = record["comparator"]
    if not isinstance(comparator, dict) or comparator.get("type") not in COMPARATORS:
        errors.append(f"comparator.type must be one of {', '.join(COMPARATORS)}.")
    errors.extend(_primitive_errors(record["primitives"]))
    try:
        parse_date(record["as_of"], "as_of")
    except ValueError as err:
        errors.append(str(err))
    stressor = record.get("stressor")
    if stressor is not None:
        ids = {s["id"] for s in load_stressors()["stressors"]}
        if not isinstance(stressor, dict):
            errors.append("stressor must be an object or null.")
        elif stressor.get("id") not in ids:
            errors.append(f"Unknown stressor '{stressor.get('id')}'.")
        elif not isinstance(stressor.get("triggered"), bool):
            errors.append("stressor.triggered must be true or false.")
        elif not isinstance(stressor.get("links_triggered", []), list):
            errors.append("stressor.links_triggered must be a list.")
        else:
            errors.extend(_observation_errors(stressor))
    figures = record.get("figures")
    if figures is not None:
        if not isinstance(figures, dict) or not _is_number(figures.get("nominal")):
            errors.append("figures must be an object or null, with a numeric nominal.")
        else:
            errors.extend(_figure_errors(figures))
    if "standard_version" in record and not re.fullmatch(r"\d+\.\d+(\.\d+)?", str(record["standard_version"])):
        errors.append("standard_version must be written like 0.3 or 0.3.0.")
    if "country" in record and not re.fullmatch(r"[A-Z]{2}", str(record["country"])):
        errors.append("country must be a two-letter ISO 3166-1 code in capitals.")
    if "economy" in record and record["economy"] not in ECONOMIES:
        errors.append(f"economy must be one of {', '.join(ECONOMIES)}.")
    if "cross_economy" in record:
        cross = record["cross_economy"]
        if not isinstance(cross, dict) or not isinstance(cross.get("authorised"), bool):
            errors.append("cross_economy must state authorised as true or false.")
    if record["kind"] in ("contextual", "external") and record["primitives"] == []:
        errors.append("A contextual or external reading must name at least one primitive.")
    errors.extend(_v05_errors(record))
    return errors


def _v05_errors(record: dict) -> list:
    """Checks on the fields added in 0.5: language, measures, exposure and peer groups."""
    errors = []
    if "language" in record and record["language"] not in load_languages():
        errors.append(f"language must be one of {', '.join(load_languages())}.")
    stressor = record.get("stressor")
    if isinstance(stressor, dict) and "also_triggered" in stressor:
        ids = {s["id"] for s in load_stressors()["stressors"]}
        also = stressor["also_triggered"]
        if not isinstance(also, list) or any(x not in ids for x in also) or len(set(map(str, also))) != len(also):
            errors.append("stressor.also_triggered must be a list of distinct, known stressors.")
    if "measures" in record:
        if "economy" not in record:
            errors.append("A record that states measures names its economy.")
        if not isinstance(record["measures"], list):
            errors.append("measures must be a list.")
        else:
            for item in record["measures"]:
                if not isinstance(item, dict) or not _is_number(item.get("value")) or "measure" not in item:
                    errors.append("Each measure needs a measure id, its inputs and a numeric value.")
                    continue
                errors.extend(measure_input_errors(item["measure"], item.get("inputs")))
    if "exposure" in record:
        if "economy" not in record:
            errors.append("A record that states an exposure names its economy.")
        if not isinstance(record["exposure"], list):
            errors.append("exposure must be a list.")
        else:
            areas = load_areas()
            primitives = {p["id"] for p in load_primitives()["primitives"]}
            for item in record["exposure"]:
                if not isinstance(item, dict):
                    errors.append("Each exposure must be an object.")
                    continue
                if item.get("area") not in areas:
                    errors.append(f"Unknown area '{item.get('area')}' in an exposure.")
                if item.get("primitive") not in primitives:
                    errors.append(f"Unknown primitive '{item.get('primitive')}' in an exposure.")
                share = item.get("share")
                if not _is_number(share) or not 0 <= share <= 1:
                    errors.append("An exposure share must be a number from 0 to 1.")
                if not isinstance(item.get("basis"), str) or not item["basis"].strip():
                    errors.append("An exposure needs a basis: how its share was worked out.")
    group = record.get("peer_group")
    if "peer_group" in record:
        if (not isinstance(group, dict) or not isinstance(group.get("size"), int) or isinstance(group.get("size"), bool)
                or group["size"] < 1 or not isinstance(group.get("attributes"), list)
                or not all(isinstance(a, str) and a.strip() for a in group["attributes"])
                or not isinstance(group.get("consent"), bool)):
            errors.append("peer_group needs a size of at least 1, a list of attributes and consent as true or false.")
    if isinstance(record["comparator"], dict) and record["comparator"].get("type") == "peer_group" and "peer_group" not in record:
        errors.append("A peer comparison must name its peer_group.")
    return errors


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _primitive_errors(primitives) -> list:
    if not isinstance(primitives, list):
        return ["primitives must be a list."]
    errors = []
    register = {p["id"]: p for p in load_primitives()["primitives"]}
    for item in primitives:
        if not isinstance(item, dict):
            errors.append("Each entry in primitives must be an object.")
            continue
        pid = item.get("primitive")
        if pid not in register:
            errors.append(f"Unknown primitive '{pid}'.")
            continue
        variants = [rule["variant"] for rule in register[pid]["stale_after"]]
        variant = item.get("variant", "default")
        if variant not in variants:
            if "variant" in item:
                errors.append(f"{pid} has no variant '{variant}'. Use one of {', '.join(variants)}.")
            else:
                errors.append(f"{pid} needs a variant: one of {', '.join(variants)}.")
        if "as_of" not in item:
            errors.append(f"The {pid} reading needs an as_of date.")
        for key in ("as_of", "stale_after"):
            if item.get(key) is not None:
                try:
                    parse_date(item[key], f"primitives.{key}")
                except ValueError as err:
                    errors.append(str(err))
    return errors


def _figure_errors(figures: dict) -> list:
    errors = []
    if "real" in figures and not _is_number(figures["real"]):
        errors.append("figures.real must be a number.")
    has_then, has_now = "index_then" in figures, "index_now" in figures
    if has_then != has_now:
        errors.append("figures.index_then and figures.index_now are given together or not at all.")
    for key in ("index_then", "index_now"):
        if key in figures and not (_is_number(figures[key]) and figures[key] > 0):
            errors.append(f"figures.{key} must be a positive number.")
    return errors


def _observation_errors(stressor: dict) -> list:
    observations = stressor.get("observations")
    if observations is None:
        return []
    if not isinstance(observations, dict):
        return ["stressor.observations must map each link to what was observed."]
    errors = []
    for link, obs in observations.items():
        if not isinstance(obs, dict) or not isinstance(obs.get("moved"), bool):
            errors.append(f"The observation for '{link}' must state moved as true or false.")
            continue
        if obs["moved"] and "on" not in obs:
            errors.append(f"The observation for '{link}' moved, so it needs the date it moved, in 'on'.")
        if "on" in obs:
            try:
                parse_date(obs["on"], f"observations.{link}.on")
            except ValueError as err:
                errors.append(str(err))
    window = stressor.get("window_days")
    if window is not None and not (isinstance(window, int) and not isinstance(window, bool) and window >= 1):
        errors.append("stressor.window_days must be a whole number of days, at least 1.")
    return errors
