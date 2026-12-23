import io
import json
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from paired_eval import compare, load, main


class TestPaired(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "rows.jsonl"

    def test_bad_rows(self):
        row = dict(id="x", suite="math", passed=True)
        for data in [[], [row, row], [dict(row, passed=1)], [dict(row, prompt="x")],
                     [dict(row, suite="")], [dict(row, id="a@b")], [None]]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.path.write_text("".join(json.dumps(r)+"\n" for r in data))
                load(self.path)

    def test_mismatch(self):
        a = {"a": ("s", True)}
        for b in [{}, {"z": ("s", True)}, {"a": ("t", True)}]:
            with self.assertRaises(ValueError):
                compare(a, b)

    def test_compensating_errors(self):
        a = {"x": ("s", True), "y": ("s", False)}
        b = {"y": ("s", True), "x": ("s", False)}
        result = compare(a, b)
        self.assertEqual(result["overall"], dict(n=2, before=1, after=1, gained=1,
                                                 lost=1, kept=0, missed=0, delta_pp=0))
        self.assertFalse(result["regressed"])

    def test_reverse_invariants(self):
        rng = random.Random(426)
        for n in range(1, 101):
            a, b = [{i: (str(i%4), rng.choice([True, False])) for i in range(n)}
                    for _ in range(2)]
            x, y = [compare(i, j)["overall"] for i, j in [(a, b), (b, a)]]
            self.assertEqual(x["gained"], y["lost"])
            self.assertEqual(x["before"], y["after"])
            self.assertEqual(x["after"]-x["before"], x["gained"]-x["lost"])
            self.assertEqual(n, sum(x[k] for k in ("gained","lost","kept","missed")))

    def test_demo(self):
        args = ["examples/before.jsonl", "examples/after.jsonl"]
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(args), 0)
        self.assertEqual(json.loads(out.getvalue())["regressed"], ["transfer"])
        for gate in ["case", "suite"]:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(args+["--gate",gate]), 1)


if __name__ == "__main__":
    unittest.main()
