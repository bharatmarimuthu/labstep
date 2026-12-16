# SPDX-License-Identifier: MIT
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from paired import Outcomes, read_groups


class ComparisonTests(unittest.TestCase):
    def test_reversing_views_reverses_change(self) -> None:
        comparison = Outcomes(6, 2, 1, 1)
        reverse = Outcomes(6, 1, 2, 1)
        self.assertEqual(comparison.reference_accuracy, 0.8)
        self.assertEqual(comparison.variant_accuracy, 0.7)
        self.assertEqual(comparison.change_pp, -10)
        self.assertEqual(reverse.change_pp, 10)

    def test_weight_by_pairs(self) -> None:
        result = Outcomes.combine([Outcomes(0, 1, 0, 0), Outcomes(0, 0, 3, 0)])
        self.assertEqual(result.change_pp, 50)

    def test_equal_accuracy_can_hide_changes(self) -> None:
        result = Outcomes(0, 2, 2, 0)
        self.assertEqual(result.change_pp, 0)
        self.assertEqual(result.reference_only + result.variant_only, 4)

    def test_reject_invalid_counts(self) -> None:
        with self.assertRaises(ValueError):
            Outcomes(1, -1, 1, 1)
        with self.assertRaises(ValueError):
            Outcomes.combine([])

    def test_reject_bad_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "groups.csv"
            path.write_text(
                "both_correct,reference_only,variant_only,both_wrong\n1,3,1\n"
            )
            with self.assertRaisesRegex(ValueError, "line 2"):
                list(read_groups(path))
            path.write_text(
                "variant_only,both_wrong,reference_only,both_correct\n1,3,1,1\n"
            )
            with self.assertRaisesRegex(ValueError, "ordered"):
                list(read_groups(path))

    def test_published_counts(self) -> None:
        path = Path(__file__).with_name("runs.csv")
        self.assertEqual(Outcomes.combine(read_groups(path)), Outcomes(13, 19, 1, 3))

    def test_example_cli(self) -> None:
        directory = Path(__file__).resolve().parent
        result = subprocess.run(
            [sys.executable, "paired.py", "runs.csv"],
            cwd=directory,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.stderr.splitlines(),
            [
                "36 matched pairs",
                "Reference 88.9%",
                "Variant   38.9%",
                "Change    -50.0 percentage points",
                "Lost 19 correct, gained 1",
            ],
        )

    def test_incomplete_csv_fails_without_reporting_scores(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            bad = Path(temp) / "incomplete.csv"
            bad.write_text(
                'both_correct,reference_only,variant_only,both_wrong\n1,0,1,"5'
            )
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("paired.py")), str(bad)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("unexpected end of data", result.stderr)
            self.assertNotIn("Change", result.stderr)
