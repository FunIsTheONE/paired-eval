"""Count a group as solved only if all its variants pass.

Run python grouped_eval.py before.jsonl after.jsonl --size 2
Use Paired Eval rows with IDs like item01-1 and item01-2. The last
hyphen separates the group ID from a one-based variant number.
For example, passing a positive case but failing its negative control
scores 1/2 on individual cases and 0/1 on complete groups.
"""
import argparse
import json
from collections import defaultdict

from paired_eval import compare, load


def collapse(rows, size):
    if type(size) is not int or size < 2:
        raise ValueError("group size must be at least two")
    groups = defaultdict(list)
    for key, (suite, passed) in rows.items():
        group, _, suffix = key.rpartition("-")
        if not group or not suffix.isascii() or not suffix.isdecimal():
            raise ValueError("expected group-number IDs")
        if str(int(suffix)) != suffix or not 1 <= int(suffix) <= size:
            raise ValueError("invalid variant number")
        groups[group].append((suite, passed))
    result = {}
    for group, variants in groups.items():
        if len(variants) != size or len({s for s, _ in variants}) != 1:
            raise ValueError("incomplete or mixed-suite group")
        result[group] = (variants[0][0], all(ok for _, ok in variants))
    return result


def evaluate(before, after, size):
    cases = compare(before, after)
    groups = compare(collapse(before, size), collapse(after, size))
    return {"cases": cases, "complete_groups": groups}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline")
    cli.add_argument("candidate")
    cli.add_argument("--size", type=int, required=True)
    args = cli.parse_args()
    try:
        print(json.dumps(evaluate(load(args.baseline), load(args.candidate),
                                  args.size), indent=2, sort_keys=True))
    except OSError:
        cli.error("input unavailable")
    except ValueError as exc:
        cli.error(str(exc))
