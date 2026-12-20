"""Recomputable measures.

Each measure in spec/measures.json has a formula over named inputs. This module holds the
same formulas as code, so that a record's stated value can be worked out again from the
inputs it carries. A test checks that every measure in the register has a function here
and that the two agree on their inputs.
"""

from typing import Dict

from .register import load_measures


def _real_amount(i):
    return i["nominal"] * i["index_then"] / i["index_now"]


def _real_wage_change_percent(i):
    return ((i["pay_now"] / i["pay_then"]) / (i["index_now"] / i["index_then"]) - 1) * 100


def _margin_percent(i):
    return (i["revenue"] - i["cost"]) / i["revenue"] * 100


def _margin_change_points(i):
    return i["margin_now"] - i["margin_then"]


def _import_cost_local(i):
    return i["foreign_amount"] * i["rate"]


def _replacement_cost_change_percent(i):
    return (i["rate_now"] / i["rate_then"] - 1) * 100


def _currency_exposure_percent(i):
    return i["foreign_amount"] / i["total_amount"] * 100


def _runway_days(i):
    return i["cash"] / (i["monthly_outflow"] / 30)


def _debt_service_ratio_percent(i):
    return i["repayments"] / i["income"] * 100


def _monthly_interest(i):
    return i["balance"] * i["annual_rate_percent"] / 100 / 12


def _real_return_percent(i):
    return ((1 + i["nominal_return_percent"] / 100) / (1 + i["inflation_percent"] / 100) - 1) * 100


def _receivable_days(i):
    return i["receivables"] / i["revenue"] * i["period_days"]


def _stock_cover_days(i):
    return i["stock_value"] / (i["cost_of_sales"] / i["period_days"])


def _payroll_share_percent(i):
    return i["payroll"] / i["revenue"] * 100


def _effective_tax_rate_percent(i):
    return i["tax_paid"] / i["taxable_base"] * 100


def _booking_utilisation_percent(i):
    return i["booked_slots"] / i["available_slots"] * 100


FORMULAS = {
    "real_amount": _real_amount,
    "real_wage_change_percent": _real_wage_change_percent,
    "margin_percent": _margin_percent,
    "margin_change_points": _margin_change_points,
    "import_cost_local": _import_cost_local,
    "replacement_cost_change_percent": _replacement_cost_change_percent,
    "currency_exposure_percent": _currency_exposure_percent,
    "runway_days": _runway_days,
    "debt_service_ratio_percent": _debt_service_ratio_percent,
    "monthly_interest": _monthly_interest,
    "real_return_percent": _real_return_percent,
    "receivable_days": _receivable_days,
    "stock_cover_days": _stock_cover_days,
    "payroll_share_percent": _payroll_share_percent,
    "effective_tax_rate_percent": _effective_tax_rate_percent,
    "booking_utilisation_percent": _booking_utilisation_percent,
}


def measure_input_errors(measure_id: str, inputs) -> list:
    """Plain-language problems with the inputs given for a measure. An empty list means they fit."""
    register = load_measures()
    if measure_id not in register:
        return [f"Unknown measure '{measure_id}'."]
    spec = register[measure_id]
    if not isinstance(inputs, dict):
        return [f"The inputs of {measure_id} must be an object."]
    errors = []
    missing = [name for name in spec["inputs"] if name not in inputs]
    extra = [name for name in inputs if name not in spec["inputs"]]
    if missing:
        errors.append(f"{measure_id} needs the inputs {', '.join(missing)}.")
    if extra:
        errors.append(f"{measure_id} does not take the inputs {', '.join(extra)}.")
    for name, value in inputs.items():
        if name in spec["inputs"] and (isinstance(value, bool) or not isinstance(value, (int, float))):
            errors.append(f"The input {name} of {measure_id} must be a number.")
    if errors:
        return errors
    for name, bound in spec["input_bounds"].items():
        if not inputs[name] > bound["exclusive_minimum"]:
            errors.append(f"The input {name} of {measure_id} must be above {bound['exclusive_minimum']}.")
    return errors


def compute(measure_id: str, inputs: Dict[str, float]) -> float:
    """Work out a measure from its inputs. Raises ValueError when the inputs do not fit."""
    problems = measure_input_errors(measure_id, inputs)
    if problems:
        raise ValueError(" ".join(problems))
    return FORMULAS[measure_id](inputs)


def tolerance(measure_id: str) -> float:
    return load_measures()[measure_id]["tolerance"]
