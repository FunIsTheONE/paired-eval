import unittest

from grouped_eval import collapse, evaluate


class TestGroups(unittest.TestCase):
    def test_equal_totals_hide_inconsistency(self):
        def rows(bits):
            return {key: ("demo", bit == "1") for key, bit in
                    zip(["a-1", "a-2", "b-1", "b-2"], bits)}
        report = evaluate(rows("1100"), rows("1010"), 2)
        self.assertEqual(report["cases"]["overall"]["delta_pp"], 0)
        self.assertEqual(report["complete_groups"]["overall"]["lost"], 1)

    def test_reject_malformed_groups(self):
        for keys in [("a-1",), ("a-0", "a-1"), ("a-1", "a-02"),
                     ("a", "b"), ("-1", "-2"), ("a-1", "a-3")]:
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                collapse({k: ("demo", True) for k in keys}, 2)
        with self.assertRaises(ValueError):
            collapse({"a-1": ("x", True), "a-2": ("y", True)}, 2)

    def test_order_and_size(self):
        rows = {f"x-y-{i}": ("s", True) for i in [3, 1, 4, 2]}
        self.assertEqual(collapse(rows, 4), {"x-y": ("s", True)})
        with self.assertRaises(ValueError):
            collapse(rows, 1)
