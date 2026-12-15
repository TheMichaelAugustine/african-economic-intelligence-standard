"""Loads the primitive register and stressor rules from the spec folder."""

import json
import os
from datetime import date
from pathlib import Path


def spec_dir() -> Path:
    """Return the spec folder. Set ECONREADING_SPEC_DIR to override it."""
    override = os.environ.get("ECONREADING_SPEC_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / "spec"


def load_primitives() -> dict:
    return json.loads((spec_dir() / "primitives.json").read_text(encoding="utf-8"))


def load_stressors() -> dict:
    return json.loads((spec_dir() / "stressors.json").read_text(encoding="utf-8"))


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
