"""Command line: aeis audit | conformance | real-value | measure | areas."""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .audit import audit, has_errors
from .conformance import level_for
from .measures import compute
from .register import load_areas, load_measures
from .stressors import real_value


def _load(path: Path) -> list:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else [data]


def _files(paths) -> list:
    found = []
    for raw in paths:
        p = Path(raw)
        found.extend(sorted(p.rglob("*.json")) if p.is_dir() else [p])
    return found


def cmd_audit(args) -> int:
    today = date.fromisoformat(args.today) if args.today else date.today()
    failed = False
    report = []
    for path in _files(args.paths):
        for record in _load(path):
            findings = audit(record, today)
            failed = failed or has_errors(findings)
            report.append({"file": str(path), "record_id": record.get("record_id"),
                           "findings": [f.as_dict() for f in findings]})
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in report:
            if not item["findings"]:
                print(f"{item['file']}: {item['record_id']}: ok")
            for f in item["findings"]:
                print(f"{item['file']}: {item['record_id']}: {f['level'].upper()} {f['code']} {f['message']}")
    return 1 if failed else 0


def cmd_conformance(args) -> int:
    today = date.fromisoformat(args.today) if args.today else date.today()
    records, findings = [], []
    for path in _files(args.paths):
        for record in _load(path):
            records.append(record)
            findings.append(audit(record, today))
    result = level_for(records, findings)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Level {result['level']}: {result['name']}. {result['reason']}")
    return 0 if result["level"] >= args.minimum else 1


def cmd_real_value(args) -> int:
    print(round(real_value(args.nominal, args.index_then, args.index_now), 2))
    return 0


def cmd_measure(args) -> int:
    """Work out a measure from its inputs, given as name=value."""
    inputs = {}
    for pair in args.input:
        name, _, value = pair.partition("=")
        try:
            inputs[name] = float(value)
        except ValueError:
            print(f"Input {pair!r} must be written name=number.", file=sys.stderr)
            return 2
    try:
        value = compute(args.measure, inputs)
    except ValueError as err:
        print(str(err), file=sys.stderr)
        return 2
    print(round(value, 2))
    return 0


def cmd_areas(args) -> int:
    """List the areas of economic life, or the measures of the register."""
    if args.measures:
        for m in load_measures().values():
            print(f"{m['id']}: {m['name']} ({', '.join(m['inputs'])})")
        return 0
    for a in load_areas().values():
        if args.economy and a["economy"] != args.economy:
            continue
        print(f"{a['economy']:9} {a['group']:13} {a['id']:17} {a['depth']:5} {a['name']}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="aeis", description="African Economic Intelligence Standard tools")
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("audit", help="test intelligence records against the standard")
    a.add_argument("paths", nargs="+", help="JSON files or folders of intelligence records")
    a.add_argument("--today", help="the day to test freshness on, YYYY-MM-DD (default: today)")
    a.add_argument("--json", action="store_true", help="print findings as JSON")
    a.set_defaults(func=cmd_audit)
    c = sub.add_parser("conformance", help="the conformance level these records reach")
    c.add_argument("paths", nargs="+", help="JSON files or folders of intelligence records")
    c.add_argument("--today", help="the day to test freshness on, YYYY-MM-DD (default: today)")
    c.add_argument("--minimum", type=int, default=1, choices=[0, 1, 2], help="exit non-zero below this level")
    c.add_argument("--json", action="store_true", help="print the result as JSON")
    c.set_defaults(func=cmd_conformance)
    r = sub.add_parser("real-value", help="what an amount held now buys, in earlier prices")
    r.add_argument("--nominal", type=float, required=True)
    r.add_argument("--index-then", type=float, required=True)
    r.add_argument("--index-now", type=float, required=True)
    r.set_defaults(func=cmd_real_value)
    m = sub.add_parser("measure", help="work out a recomputable measure from its inputs")
    m.add_argument("measure", help="a measure id from spec/measures.json")
    m.add_argument("--input", action="append", default=[], metavar="NAME=VALUE", help="an input, repeated for each one")
    m.set_defaults(func=cmd_measure)
    ar = sub.add_parser("areas", help="list the 20 areas of economic life, or the measures")
    ar.add_argument("--economy", choices=["personal", "business"])
    ar.add_argument("--measures", action="store_true", help="list the measures instead")
    ar.set_defaults(func=cmd_areas)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
