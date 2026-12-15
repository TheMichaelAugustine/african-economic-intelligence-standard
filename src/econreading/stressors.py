"""The stressor trigger rule.

A connection is asserted only when at least two links on a path have each moved
beyond their threshold in the same window, and the order of movement fits the path.
Otherwise the system reports separate facts and names no cause.
"""

from datetime import date
from statistics import mean, stdev
from typing import Dict, List, Sequence

from .register import load_stressors


def beyond_range(value: float, history: Sequence[float]) -> bool:
    """True when value is outside the range of the history (use 12 months of readings)."""
    if not history:
        raise ValueError("history is empty")
    return value > max(history) or value < min(history)


def beyond_normal(value: float, history: Sequence[float], k: float = 2.0) -> bool:
    """True when value is more than k standard deviations from the history's mean.

    The default k of 2.0 is an initial value to be tested, not a settled constant.
    """
    if len(history) < 3:
        raise ValueError("need at least three readings to set a normal range")
    spread = stdev(history)
    if spread == 0:
        return value != mean(history)
    return abs(value - mean(history)) > k * spread


def get_path(stressor_id: str, context: str) -> List[str]:
    """Return the ordered links for a stressor in the personal or business context."""
    for stressor in load_stressors()["stressors"]:
        if stressor["id"] == stressor_id:
            return list(stressor["paths"][context])
    raise KeyError(f"unknown stressor '{stressor_id}'")


def evaluate_path(path: Sequence[str], observations: Dict[str, dict], window_days: int = 30) -> dict:
    """Apply the trigger rule to a path.

    observations maps a link name to {"moved": bool, "on": date}. A link missing from
    observations counts as not moved. Returns a dict with "triggered", "links_triggered"
    and a plain "reason".
    """
    moved = []
    for link in path:
        obs = observations.get(link)
        if obs and obs.get("moved"):
            moved.append((link, obs["on"]))
    names = [link for link, _ in moved]
    if len(moved) < 2:
        return {"triggered": False, "links_triggered": names,
                "reason": "Fewer than two links on the path moved beyond their threshold."}
    dates = [on for _, on in moved]
    if (max(dates) - min(dates)).days > window_days:
        return {"triggered": False, "links_triggered": names,
                "reason": f"The moves were more than {window_days} days apart."}
    if any(later < earlier for earlier, later in zip(dates, dates[1:])):
        return {"triggered": False, "links_triggered": names,
                "reason": "The order of movement does not fit the path."}
    return {"triggered": True, "links_triggered": names,
            "reason": "At least two links moved beyond their threshold, in order, in the same window."}


def real_value(nominal: float, index_then: float, index_now: float) -> float:
    """What an amount held now buys, measured in the prices of the earlier date.

    A figure that has not moved can still buy less: 100 held while the operator's own
    price basket rose 3% is worth about 97 in the earlier prices. index_then and
    index_now are readings of that basket.
    """
    if index_then <= 0 or index_now <= 0:
        raise ValueError("price indexes must be positive")
    return nominal * index_then / index_now
