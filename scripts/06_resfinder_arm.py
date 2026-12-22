"""Fourth arm: ResFinder 4.0's own phenotype prediction, scored like the others.

The frozen rule is a comparator we wrote, and we recorded before analysis that it fails by
construction in three places. Beating it therefore establishes nothing about how the agents
stand against the tools a laboratory could actually use. ResFinder 4.0 carries a curated
genotype-to-phenotype key and emits an antibiogram directly, so it is the comparator a
reader expects.

This arm is post hoc. It enters no pre-registered analysis and is reported as a descriptive
fourth column beside the three arms the protocol fixed.

Trimethoprim/sulfamethoxazole has no row of its own in the ResFinder panel: trimethoprim
and sulfamethoxazole appear separately. Combining them would require exactly the kind of
decision whose degeneracy this study is about, so by default that pair is left as a no-call
and the arm is scored on the five drugs ResFinder reports directly. --tmpsmx both makes the
alternative explicit for a sensitivity line: resistant only when both components are.

Usage:
    resfinder -ifa <assembly.fna> -s "Escherichia coli" -acq -c -o out/<ISO_ID>/
    python3 scripts/06_resfinder_arm.py --out runs/resfinder/rep1 --resfinder out/
"""
import argparse
import csv
import re
from pathlib import Path

# ResFinder is not an agent, so it needs no blinding and runs directly on the assemblies as
# they were downloaded, whose names are BV-BRC genome identifiers. A folder named that way
# is written out as genome_id, which metrics.py takes without the code-to-genome key; a
# folder named ISO_### is written as isolate_id and goes through the key like the agents.
GENOME_ID = re.compile(r"^\d+\.\d+$")

# the six drugs the protocol fixed, as they appear in the ResFinder panel
DRUG_ROW = {
    "ampicillin": ["ampicillin"],
    "cefotaxime": ["cefotaxime"],
    "meropenem": ["meropenem"],
    "ciprofloxacin": ["ciprofloxacin"],
    "gentamicin": ["gentamicin"],
}
TMPSMX_PARTS = ["trimethoprim", "sulfamethoxazole"]
RESISTANT = re.compile(r"^resistant", re.I)
SUSCEPTIBLE = re.compile(r"^no resistance", re.I)


def read_pheno_table(path: Path) -> dict[str, tuple[str, str]]:
    """{drug: (call, genetic background)} from one ResFinder pheno_table.txt.

    The file carries comment lines, a header, then tab-separated rows. Column names have
    changed between ResFinder releases, so the columns are found by name rather than by
    position, and a row whose phenotype is neither recognised form is returned as given so
    that the caller fails loudly rather than silently calling it susceptible.
    """
    rows: dict[str, tuple[str, str]] = {}
    header: list[str] | None = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        cells = [c.strip() for c in line.lstrip("#").split("\t")]
        if header is None:
            while cells and not cells[0]:
                cells.pop(0)          # some releases put a tab after the comment mark
            if any(c.lower().startswith("antimicrobial") for c in cells):
                header = [c.lower() for c in cells]
            continue
        if len(cells) < 3:
            continue
        row = dict(zip(header, cells))
        drug = row.get("antimicrobial", "").lower()
        pheno = next((row[k] for k in row if "phenotype" in k), "")
        background = next((row[k] for k in row if "genetic background" in k), "")
        if drug:
            rows[drug] = (pheno, background)
    if header is None:
        raise SystemExit(f"no header row found in {path}")
    return rows


def call(pheno: str) -> str:
    if RESISTANT.match(pheno):
        return "R"
    if SUSCEPTIBLE.match(pheno):
        return "S"
    return "NA"


def predictions(table: dict[str, tuple[str, str]], tmpsmx: str) -> list[tuple[str, str, str]]:
    """[(antibiotic, prediction, evidence)] for the protocol's six drugs."""
    out = []
    for drug, names in DRUG_ROW.items():
        hit = next((table[n] for n in names if n in table), None)
        if hit is None:
            out.append((drug, "NA", "no row in the ResFinder panel"))
        else:
            pheno, background = hit
            out.append((drug, call(pheno), f"{pheno}; {background}".strip("; ")))

    parts = {p: table.get(p) for p in TMPSMX_PARTS}
    if tmpsmx == "nocall" or any(v is None for v in parts.values()):
        detail = "; ".join(f"{p}: {v[0]}" for p, v in parts.items() if v)
        out.append(("trimethoprim/sulfamethoxazole", "NA",
                    f"no combination row in the panel ({detail})" if detail
                    else "no combination row in the panel"))
    else:
        calls = {p: call(v[0]) for p, v in parts.items()}
        joint = "R" if all(c == "R" for c in calls.values()) else (
            "S" if all(c == "S" for c in calls.values()) else "NA")
        out.append(("trimethoprim/sulfamethoxazole", joint,
                    "; ".join(f"{p}: {c}" for p, c in calls.items())))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resfinder", required=True, type=Path,
                    help="directory holding one ResFinder output folder per isolate")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--tmpsmx", choices=["nocall", "both"], default="nocall",
                    help="nocall (default): leave the combination uncalled; "
                         "both: resistant only when both components are")
    a = ap.parse_args()

    tables = sorted(a.resfinder.glob("*/pheno_table.txt"))
    if not tables:
        raise SystemExit(f"no */pheno_table.txt under {a.resfinder}")

    a.out.mkdir(parents=True, exist_ok=True)
    names = [t.parent.name for t in tables]
    id_column = "genome_id" if all(GENOME_ID.match(n) for n in names) else "isolate_id"
    rows = []
    for t, name in zip(tables, names):
        for drug, pred, evidence in predictions(read_pheno_table(t), a.tmpsmx):
            rows.append({id_column: name, "antibiotic": drug,
                         "prediction": pred, "evidence": evidence})

    path = a.out / "predictions.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=[id_column, "antibiotic", "prediction",
                                           "evidence"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    calls = sum(1 for r in rows if r["prediction"] in ("R", "S"))
    print(f"{len(tables)} isolates keyed by {id_column}, {len(rows)} pairs, {calls} calls, "
          f"{len(rows) - calls} no-calls -> {path}")


if __name__ == "__main__":
    main()
