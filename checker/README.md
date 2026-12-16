# Paired accuracy checker

Compare a classifier on two views of the same examples using four counts per group. The checker runs locally with Python 3.12 and the standard library. It needs no model weights, network connection or third-party packages.

## Run the example

From the repository root, run

```sh
python3 checker/paired.py checker/runs.csv
python3 -m unittest discover -s checker -v
```

The [example CSV](runs.csv) contains one row for each of six matched pairs of synthetic runs. Overhead is the reference and Hard-Sim is the variant.

```text
36 matched pairs
Reference 88.9%
Variant   38.9%
Change    -50.0 percentage points
Lost 19 correct, gained 1
```

The net loss of 18 correct predictions hides a small reversal. On one pair the model got the step right only in the shifted view.

## Use your own results

Match each example across the two conditions before counting. For each pair, compare both predictions with the same reference label. Count the pair in exactly one column. Use the following header order and enter nonnegative integers, with at least one pair per row.

| Column | Reference prediction | Variant prediction | LabStep total |
| --- | --- | --- | ---: |
| `both_correct` | Correct | Correct | 13 |
| `reference_only` | Correct | Wrong | 19 |
| `variant_only` | Wrong | Correct | 1 |
| `both_wrong` | Wrong | Wrong | 3 |

The checker pools counts across rows so each example carries the same weight. It calculates the change in percentage points as `100 × (variant_only − reference_only) / total_pairs`. A negative result means accuracy fell.

These totals reproduce the [reported step accuracies](../README.md). The checker cannot verify the original pairing, rerun inference or recover confidence scores from counts alone.

The [MIT license](LICENSE) covers the checker and its tests. The LabStep demo, project architecture and underlying ML system are outside its scope.
