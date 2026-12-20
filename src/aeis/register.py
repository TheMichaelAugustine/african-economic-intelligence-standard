"""Loads the primitive register and stressor rules from the spec folder."""

import json
import os
from datetime import date
from pathlib import Path


def spec_dir() -> Path:
    """Return the spec folder. Set AEIS_SPEC_DIR to override it.

    An installed package carries the specification as aeis/spec. A source checkout reads
    the spec folder at the top of the repository.
    """
    override = os.environ.get("AEIS_SPEC_DIR")
    if override:
        return Path(override)
    installed = Path(__file__).resolve().parent / "spec"
    if (installed / "primitives.json").is_file():
        return installed
    return Path(__file__).resolve().parents[2] / "spec"


def load_primitives() -> dict:
    return json.loads((spec_dir() / "primitives.json").read_text(encoding="utf-8"))


def load_stressors() -> dict:
    return json.loads((spec_dir() / "stressors.json").read_text(encoding="utf-8"))


def load_rules() -> dict:
    """The register of audit findings, keyed by code."""
    data = json.loads((spec_dir() / "rules.json").read_text(encoding="utf-8"))
    return {rule["code"]: rule for rule in data["rules"]}


def load_record_schema() -> dict:
    return json.loads((spec_dir() / "intelligence-record.schema.json").read_text(encoding="utf-8"))


def primitive_ids() -> list:
    return [p["id"] for p in load_primitives()["primitives"]]


def stale_after_days(primitive_id: str, variant: str = "default"):
    """Days after which a reading of this primitive is stale.

    Returns None when the reading stays current until a newer notice replaces it.
    Raises KeyError for an unknown primitive or variant.
    """
    for primitive in load_primitives()["primitives"]:
        if primitive["id"] == primitive_id:
            for rule in primitive["stale_after"]:
                if rule["variant"] == variant:
                    return rule["days"]
            raise KeyError(f"{primitive_id} has no variant '{variant}'")
    raise KeyError(f"unknown primitive '{primitive_id}'")


def is_stale(primitive_id: str, as_of: date, today: date, variant: str = "default") -> bool:
    """True when a reading taken on as_of is past its limit on the given day."""
    days = stale_after_days(primitive_id, variant)
    if days is None:
        return False
    return (today - as_of).days > days


def country_codes() -> list:
    """The country codes that have a profile in the spec folder."""
    folder = spec_dir() / "countries"
    if not folder.is_dir():
        return []
    return sorted(f.stem for f in folder.glob("*.json") if not f.stem.startswith("_"))


def load_country(code: str) -> dict:
    """Load a country profile. Raises KeyError when the country has none."""
    path = spec_dir() / "countries" / f"{code}.json"
    if not path.is_file():
        raise KeyError(f"no country profile for '{code}'")
    return json.loads(path.read_text(encoding="utf-8"))


def country_profile_errors(profile: dict) -> list:
    """Plain-language problems with a country profile. An empty list means it is consistent."""
    errors = []
    known = set(primitive_ids())
    specified = [item["id"] for item in profile.get("primitives", [])]
    for pid in specified:
        if pid not in known:
            errors.append(f"Unknown primitive '{pid}' in the profile.")
    for pid in profile.get("not_yet_specified", []):
        if pid not in known:
            errors.append(f"Unknown primitive '{pid}' in not_yet_specified.")
    if set(specified) & set(profile.get("not_yet_specified", [])):
        errors.append("A primitive is listed as both specified and not yet specified.")
    missing = known - set(specified) - set(profile.get("not_yet_specified", []))
    if missing:
        errors.append(f"Primitives missing from the profile: {', '.join(sorted(missing))}.")
    return errors
