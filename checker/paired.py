# SPDX-License-Identifier: MIT
"""Compare two views of matched examples using only four counts per group."""

import argparse
import csv
import logging
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Self


@dataclass(frozen=True)
class Outcomes:
    both_correct: int
    reference_only: int
    variant_only: int
    both_wrong: int

    def __post_init__(self) -> None:
        for count in (
            self.both_correct,
            self.reference_only,
            self.variant_only,
            self.both_wrong,
        ):
            if type(count) is not int or count < 0:
                raise ValueError("All counts must be nonnegative integers")
        if not self.total:
            raise ValueError("Each group needs at least one pair")

    @property
    def total(self) -> int:
        return (
            self.both_correct
            + self.reference_only
            + self.variant_only
            + self.both_wrong
        )

    @property
    def reference_accuracy(self) -> float:
        return (self.both_correct + self.reference_only) / self.total

    @property
    def variant_accuracy(self) -> float:
        return (self.both_correct + self.variant_only) / self.total

    @property
    def change_pp(self) -> float:
        """Variant minus reference, in percentage points."""
        return 100 * (self.variant_only - self.reference_only) / self.total

    @classmethod
    def combine(cls, groups: Iterable[Self]) -> Self:
        """Weight each pair equally even when groups are different sizes."""
        both = ref = var = neither = 0
        for row in groups:
            both += row.both_correct
            ref += row.reference_only
            var += row.variant_only
            neither += row.both_wrong
        return cls(both, ref, var, neither)


def read_groups(path: Path) -> Iterable[Outcomes]:
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != [
            "both_correct",
            "reference_only",
            "variant_only",
            "both_wrong",
        ]:
            raise ValueError("Expected four ordered outcome columns")
        for line, row in enumerate(rows, start=2):
            try:
                both, ref, var, neither = map(int, row)
                yield Outcomes(both, ref, var, neither)
            except ValueError as error:
                raise ValueError(f"Invalid group on line {line}: {error}") from error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    try:
        result = Outcomes.combine(read_groups(args.csv))
    except (OSError, csv.Error, ValueError) as error:
        parser.error(str(error))
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger = logging.getLogger(__name__)
    logger.info("%d matched pairs", result.total)
    logger.info("Reference %.1f%%", 100 * result.reference_accuracy)
    logger.info("Variant   %.1f%%", 100 * result.variant_accuracy)
    logger.info("Change    %+.1f percentage points", result.change_pp)
    logger.info(
        "Lost %d correct, gained %d", result.reference_only, result.variant_only
    )


if __name__ == "__main__":
    main()
