"""Cohen's kappa between the two adjudication readers.

Reads each reader's returned sheet from adjudication/ and reports the contingency
table and kappa, for the first round over all six items and for the second round over
the two rebuilt H3 rows. Verdict strings are compared case-folded because the two
readers' sheets capitalise them differently; nothing else about them is normalised, so
a reader who wrote a verdict the instructions did not offer shows up as its own
category rather than being folded into a neighbouring one.

    python3 scripts/kappa.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ADJ = Path(__file__).resolve().parent.parent / "adjudication"

ROUND1 = {"reader1": "reader1_hakan_gulmez.tsv", "reader2": "reader2_neslihan.tsv"}
ROUND2 = {"reader1": "reader1_hakan_gulmez_round2.tsv",
          "reader2": "reader2_neslihan_round2.tsv"}


def read_verdicts(path: Path) -> dict[str, str]:
    """item_id -> verdict, case-folded. Blank spacer rows are skipped."""
    with path.open(newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh, delimiter="\t") if r.get("item_id")]
    out = {}
    for r in rows:
        v = (r.get("verdict") or "").strip().casefold()
        if not v:
            sys.exit(f"{path.name}: item {r['item_id']} has no verdict")
        out[r["item_id"].strip()] = v
    if not out:
        sys.exit(f"{path.name}: no items read")
    return out


def cohen_kappa(a: list[str], b: list[str]) -> tuple[float, float, float]:
    """Returns kappa, observed agreement, expected agreement."""
    n = len(a)
    labels = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(k) / n) * (b.count(k) / n) for k in labels)
    if pe == 1.0:
        # Every rating in one category: kappa is undefined, not 1.
        return float("nan"), po, pe
    return (po - pe) / (1 - pe), po, pe


def report(name: str, files: dict[str, str]) -> None:
    v1 = read_verdicts(ADJ / files["reader1"])
    v2 = read_verdicts(ADJ / files["reader2"])
    items = sorted(set(v1) & set(v2), key=int)
    only1, only2 = set(v1) - set(v2), set(v2) - set(v1)

    print(f"=== {name}")
    print(f"  {files['reader1']}  vs  {files['reader2']}")
    if only1 or only2:
        print(f"  items in one sheet only: reader1 {sorted(only1)}, reader2 {sorted(only2)}")
    print(f"  {len(items)} items rated by both")
    for i in items:
        mark = "  " if v1[i] == v2[i] else " <"
        print(f"    item {i:>2}   reader1 {v1[i]:<10} reader2 {v2[i]:<10}{mark}")

    a = [v1[i] for i in items]
    b = [v2[i] for i in items]
    k, po, pe = cohen_kappa(a, b)
    print(f"  observed agreement {po:.4f}   expected {pe:.4f}")
    if k != k:
        print("  Cohen's kappa undefined (every rating falls in one category)")
    else:
        print(f"  Cohen's kappa {k:.4f}")
    print()


def main() -> None:
    report("Round 1, all items", ROUND1)
    report("Round 2, the rebuilt H3 rows", ROUND2)


if __name__ == "__main__":
    main()
