"""Conformance levels.

Level 1, Structured: every record is valid and keeps to the sentence limit.
Level 2, Verified: no record breaks any rule, and every record names a country that has a profile.
Level 3, Audited: Level 2 plus an outside review. The tool cannot check this level.
"""

from typing import Dict, List

from .audit import Finding, has_errors
from .register import country_codes, load_rules

LEVEL_NAMES = {0: "Not conformant", 1: "Structured", 2: "Verified", 3: "Audited"}
STRUCTURE_CODES = {code for code, rule in load_rules().items() if rule["blocks_level"] == 1}


def level_for(records: List[dict], findings_per_record: List[List[Finding]]) -> Dict:
    """Return the highest level the tool can confirm, and why the next one is not reached."""
    if not records:
        return {"level": 0, "name": LEVEL_NAMES[0], "reason": "No records were given."}
    structured = all(not any(f.level == "error" and f.code in STRUCTURE_CODES for f in fs)
                     for fs in findings_per_record)
    if not structured:
        return {"level": 0, "name": LEVEL_NAMES[0],
                "reason": "At least one record is malformed or runs past the sentence limit."}
    verified = all(not has_errors(fs) for fs in findings_per_record)
    if not verified:
        return {"level": 1, "name": LEVEL_NAMES[1],
                "reason": "At least one record breaks a rule of the standard."}
    known = set(country_codes())
    if not all(r.get("country") in known for r in records):
        return {"level": 1, "name": LEVEL_NAMES[1],
                "reason": "Every record must name a country that has a profile."}
    return {"level": 2, "name": LEVEL_NAMES[2],
            "reason": "Level 3 needs an outside review, which a tool cannot confirm."}
