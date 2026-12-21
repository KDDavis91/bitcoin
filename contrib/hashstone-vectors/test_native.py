"""Checks of the reporting layer. These do not compile or run either verifier."""
from pathlib import Path
import sys
import tempfile
import unittest

import native


def line(name, verdict, reason=""):
    return f"{native.PREFIX}{name}\t{verdict}\t{reason}\n"


class TestReplay(unittest.TestCase):
    def setUp(self):
        self.core = {"a": {"success": {}}, "b": {"failure": {}, "error": "reason"}}
        self.rust = dict(self.core, c={"success": {}})
        self.cpp_log = line("a", "accept") + line("b", "reject", "reason")
        self.rs_log = line("b", "reject", "mapped") + line("a", "accept") + line("c", "accept")

    def test_pairs_by_name_and_preserves_native_reasons(self):
        data = native.report(self.core, self.rust, self.cpp_log, self.rs_log)
        self.assertEqual(data["summary"], {
            "shared": 2, "accepted_by_both": 1, "rejected_by_both": 1,
            "rbitcoin_only_checked_separately": 1,
        })
        self.assertEqual(data["results"][1]["core_error"], "reason")
        self.assertEqual(data["results"][1]["rbitcoin_error"], "mapped")

    def test_zero_filtered_or_incomplete_runs_do_not_pass(self):
        for log in ("test result: ok. 0 passed", line("a", "accept")):
            with self.subTest(log=log), self.assertRaisesRegex(ValueError, "missing"):
                native.observations(log, self.core, "core")

    def test_missing_rust_only_case_is_detected(self):
        subset = self.rs_log.removesuffix(line("c", "accept"))
        with self.assertRaisesRegex(ValueError, "missing"):
            native.report(self.core, self.rust, self.cpp_log, subset)

    def test_duplicate_and_unknown_names(self):
        for name in ("a", "unlisted"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "duplicate or unknown"):
                native.observations(self.cpp_log + line(name, "accept"), self.core, "core")

    def test_misreported_outcome_or_reason(self):
        for verdict, reason in [("accept", ""), ("reject", ""), ("reject", "other")]:
            log = line("a", "accept") + line("b", verdict, reason)
            with self.subTest(log=log), self.assertRaisesRegex(ValueError, "unexpected"):
                native.observations(log, self.core, "core")

    def test_different_input_records_stop_comparison(self):
        self.rust["a"] = {"success": {"witness": ["01"]}}
        with self.assertRaisesRegex(ValueError, "fixtures changed"):
            native.check_inputs(self.core, self.rust)

    def test_failed_native_assertion_prevents_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, "-c", "raise SystemExit(1)"]
            with self.assertRaisesRegex(RuntimeError, "failed"):
                native.run(cmd, tmp, Path(tmp) / "output.txt")


if __name__ == "__main__":
    unittest.main()
