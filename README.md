# Paired Eval

A small offline regression checker for model evaluations. Two models can both
score 3/6 while solving different problems. This tool matches cases by ID and
shows exactly how many wins were offset by regressions in each suite.

## Run locally

Python 3.10+ and the standard library only. Run from the repository root.

```sh
python -m unittest -v
python paired_eval.py examples/before.jsonl examples/after.jsonl
python paired_eval.py examples/before.jsonl examples/after.jsonl --gate suite
```

The last command intentionally exits 1. In the synthetic example, one new
success on a familiar task hides a loss on a transfer task. Both runs get
3/6. The suite gate catches the loss. A stricter case gate also catches
swaps within the same suite.

| Suite | Before | After | Gained | Lost |
| --- | ---: | ---: | ---: | ---: |
| familiar | 2/3 | 3/3 | 1 | 0 |
| transfer | 1/3 | 0/3 | 0 | 1 |

## Contract

Use one JSON object per line. Order is irrelevant. Each file must contain the
same unique case IDs with the same suite assignments.

```json
{"id":"c01","suite":"transfer","passed":false}
```

Use opaque IDs and non-sensitive suite labels (1–63 lowercase ASCII letters,
digits, underscores or hyphens, starting with a letter or digit). Extra fields
and non-boolean scores are rejected. Only aggregate counts and suite labels are
printed. This is data minimization, not automatic anonymization.

- **kept** and **missed** count cases both runs passed or both failed.
- **gained** and **lost** count changes in opposite directions.
- **delta_pp** is 100 × (gained − lost) / n. Overall results weight each row equally.
- Exit 0 for a valid report, 1 for a failed optional gate, 2 for invalid input.
  `--gate suite` flags a net loss in any suite. `--gate case` flags any loss.

## Evaluation practice

Freeze case IDs, scoring criteria and suite labels before running either model.
Keep familiar formats separate from unseen paraphrases. Generate scores in
your private environment and export only the three fields above. The tool
cannot verify ground truth, detect training leakage or establish statistical
significance. Correlated variants should not be treated as independent trials.
No weights, model responses or production data are required.

MIT licensed. All examples are synthetic.
