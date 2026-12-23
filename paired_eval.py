"""Pair binary evaluations by case, quantify churn, and gate regressions."""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


def load(path):
    rows = {}
    with Path(path).open(encoding="utf-8") as lines:
        for i, line in enumerate(lines, 1):
            try:
                row = json.loads(line)
            except ValueError:
                raise ValueError(f"invalid JSON at line {i}") from None
            if type(row) is not dict or set(row) != {"id", "suite", "passed"}:
                raise ValueError(f"expected id, suite and passed only at line {i}")
            if type(row["passed"]) is not bool:
                raise ValueError(f"expected boolean at line {i}")
            if not all(isinstance(row[k], str) and
                       re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", row[k])
                       for k in ("id", "suite")):
                raise ValueError(f"use opaque lowercase labels at line {i}")
            if row["id"] in rows:
                raise ValueError(f"duplicate id at line {i}")
            rows[row["id"]] = (row["suite"], row["passed"])
    if not rows:
        raise ValueError("empty evaluation")
    return rows


def summary(counts):
    n = sum(counts.values())
    before = counts["kept"] + counts["lost"]
    after = counts["kept"] + counts["gained"]
    return dict(n=n, before=before, after=after, gained=counts["gained"],
                lost=counts["lost"], kept=counts["kept"], missed=counts["missed"],
                delta_pp=round(100 * (after-before) / n, 4))


def compare(before, after):
    if not before or before.keys() != after.keys():
        raise ValueError("case sets must be identical and nonempty")
    by_suite = defaultdict(Counter)
    total = Counter()
    for key, (suite, was) in before.items():
        new_suite, now = after[key]
        if new_suite != suite:
            raise ValueError("case changed suite")
        state = (("missed", "gained"), ("lost", "kept"))[was][now]
        by_suite[suite][state] += 1
        total[state] += 1
    suites = {k: summary(v) for k, v in sorted(by_suite.items())}
    return dict(overall=summary(total), suites=suites,
                regressed=[k for k, v in suites.items() if v["lost"] > v["gained"]])


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline")
    cli.add_argument("candidate")
    cli.add_argument("--gate", choices=("suite", "case"))
    args = cli.parse_args(argv)
    try:
        report = compare(load(args.baseline), load(args.candidate))
    except (ValueError, OSError) as exc:
        cli.error(str(exc) if isinstance(exc, ValueError) else "input unavailable")
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.gate == "case":
        return int(report["overall"]["lost"] > 0)
    return int(args.gate == "suite" and bool(report["regressed"]))


if __name__ == "__main__":
    raise SystemExit(main())
