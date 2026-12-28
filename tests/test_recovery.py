"""Regression tests include deliberately altered instruction streams."""
import os
import unittest

from optrecover import arith, binary, dot, filter
from optrecover.__main__ import ROOT, CASES, experiment


class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        os.environ["LC_ALL"] = "C"
        (ROOT / "build").mkdir(exist_ok=True)
        cls.data = {key: experiment(key) for key in CASES}

    def test_arithmetic(self):
        rows = self.data["arith"]["functions"]
        for key, divisor in [("quotient10", 10), ("quotient7", 7), ("signed_quotient10", 10),
                             ("remainder10", 10), ("remainder7", 7)]:
            kind = "remainder" if key.startswith("remainder") else "quotient"
            self.assertEqual((rows[key]["kind"], rows[key]["divisor"]), (kind, divisor))
        self.assertEqual(rows["signed_quotient10"]["method"], "signed")
        self.assertEqual(rows["quotient7"]["error"], 3)

    def test_arithmetic_negative(self):
        row = self.data["arith"]["functions"]["near10"]
        self.assertEqual(row["kind"], "counterexample")
        self.assertEqual((row["x"], row["expected"], row["actual"]),
                         (4294967289, 429496728, 429496729))
        self.assertEqual(arith.recover(["imul rax,rdx", "ret"])["kind"], "unknown")

    def test_dfa(self):
        data = self.data["fsm"]
        self.assertEqual((data["states"], data["classes"], data["minimal_states"]), (9, 5, 9))
        self.assertEqual(data["accepting"], [2, 4, 7])
        self.assertEqual(data["traces"]["-3.5e+2"], list(range(8)))
        self.assertIn({"a": 3, "b": 6, "suffix": "0E0"}, data["pair_witnesses"])
        self.assertEqual(len(data["pair_witnesses"]), 36)

    def test_dot(self):
        cases = self.data["dot"]["functions"]
        for name, kind, stride, tail in [
            ("dot_scalar", "scalar", 4, "none"),
            ("dot_unrolled", "unrolled", 16, "scalar_loop"),
            ("dot_auto", "simd", 16, "guarded_scalar")
        ]:
            row = cases[name]
            self.assertEqual(row["kind"], kind, row)
            self.assertEqual((row["stride_bytes"], row["tail"]), (stride, tail))
            self.assertEqual(row["elements_per_iteration"] * 4, stride)

    def test_duplicate_lane(self):
        code = binary.addressed(ROOT / "build/dot.o")["dot_auto"]
        broken = [(pc, op.replace("0x8", "0x0") if op.startswith("pshufd ") else op)
                  for pc, op in code]
        self.assertNotEqual(code, broken)
        self.assertEqual(dot.recover(broken)["kind"], "unknown")

    def test_filters(self):
        data = self.data["filter"]
        self.assertEqual(data["replayed_pixels"], 5880)
        box, tent = (data["functions"][name] for name in ("box", "tent"))
        self.assertEqual((box["weights"], box["divisor"]), ([[1]*3]*3, 9))
        self.assertEqual((tent["weights"], tent["divisor"]),
                         ([[1, 2, 1], [2, 4, 2], [1, 2, 1]], 16))
        # A different multiplier changes the result; do not just round 2^k/M.
        with self.assertRaises(ValueError):
            filter.recover([op.replace("0x38e38e39", "0x38e38e38") for op in box["evidence"]])


if __name__ == "__main__":
    unittest.main()
