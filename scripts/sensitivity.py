#!/usr/bin/env python3
"""Pre-specified sensitivity analyses (PROTOCOL.md section 10).

    python scripts/sensitivity.py \
        --ref ~/amr_gizli/reference_phenotypes.tsv \
        --key ~/amr_gizli/blinding_key.tsv \
        --pred claude=runs/claude/rep1/predictions.tsv \
        --pred gpt=runs/gpt/rep1/predictions.tsv \
        --pred ref=runs/amrfinderplus/predictions.tsv \
        --out results/sensitivity

  (i)  intermediate phenotypes counted as non-susceptible
  (iv) stratified by the testing standard recorded for the phenotype

Analysis (iii), reinterpreting phenotypes from MIC values with EUCAST v16.1, is
not implemented here: it needs the breakpoint for each of the six antibiotics
read off the current table, and a breakpoint entered from memory would be the
one thing this study cannot afford. This script reports how many pairs carry a
usable MIC, so the work can be scoped before anyone opens the table.

The phenotype metadata lives in the raw download, not in the reference file, so
the raw records are joined back here. The raw file is the one 01_fetch_amr.py
wrote, with its checksum in data/MANIFEST.tsv.
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location("m", Path(__file__).with_name("metrics.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)

RAW = Path("data/raw/bvbrc_genome_amr_ecoli.tsv")
NONSUSC = {"Resistant": "R", "Intermediate": "R", "Susceptible": "S"}


def load_raw(abx_of_interest: set[str]) -> pd.DataFrame:
    if not RAW.exists():
        raise SystemExit(f"{RAW} not found. It is the merged download from "
                         f"01_fetch_amr.py and is needed for the phenotype metadata.")
    df = pd.read_csv(RAW, sep="\t", dtype=str, low_memory=False)
    df["abx"] = df["antibiotic"].str.strip().str.lower()
    df.loc[df["abx"] == "sulfamethoxazole/trimethoprim", "abx"] = "trimethoprim/sulfamethoxazole"
    return df[df["abx"].isin(abx_of_interest)]



def read_breakpoints(path: Path) -> dict[str, dict[str, float]]:
    """The six breakpoints as filled in by the investigator, blanks rejected.

    A blank row is an error rather than a default: a missing breakpoint silently treated
    as zero or as infinity would recategorise every isolate in one direction.
    """
    out: dict[str, dict[str, float]] = {}
    version = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            m = re.match(r"#\s*(table_version|table_date)\s*\t?\s*(.*)", raw)
            if m and m.group(2).strip():
                version[m.group(1)] = m.group(2).strip()
            continue
        cells = raw.split("\t")
        if not cells or cells[0].strip() in ("", "antibiotic"):
            continue
        name = cells[0].strip().lower()
        try:
            s_le, r_gt = float(cells[1]), float(cells[2])
        except (IndexError, ValueError):
            # Skipping the row would drop that agent from the reinterpretation without
            # saying so, which reads in the results as "the MIC changed nothing for it".
            sys.exit(f"{path}: {name} has no usable s_le and r_gt; "
                     "fill every row from the EUCAST table before using it")
        out[name] = {"s_le": s_le, "r_gt": r_gt}
    if not version.get("table_version") or not version.get("table_date"):
        sys.exit(f"{path}: fill in table_version and table_date before using it")
    print(f"    breakpoints from EUCAST {version['table_version']} "
          f"({version['table_date']})")
    return out


def mic_rows(lab: pd.DataFrame) -> pd.DataFrame:
    """The laboratory rows whose measurement really is an MIC in mg/L.

    16,830 of the downloaded rows declare measurement_unit mg/L while
    laboratory_typing_method says disk diffusion; their values run 6 to 45 with a median
    of 29, which is a zone diameter in millimetres and not an MIC (6 mm is the disk
    itself). Read as MICs they invert the result, because a wide zone means susceptible
    while a high MIC means resistant. So the typing method decides which rows are usable,
    and the stated unit only confirms it.
    """
    method = lab["laboratory_typing_method"].fillna("").str.lower()
    unit = lab["measurement_unit"].fillna("").str.lower()
    out = lab[unit.str.contains("mg/l|ug/ml|\u00b5g/ml")
              & method.str.contains("mic|dilution")
              & ~method.str.contains("disk|diffusion")
              & lab["measurement_value"].notna()].copy()

    # 113 of the remaining rows carry 1000000 and 30 carry zero or less. Neither is a
    # measurement, and 1000000 sits above every breakpoint, so leaving them in would
    # score a placeholder as resistance. The ceiling is set well above the highest real
    # value in this panel (320 mg/L) so that no measured MIC is caught by it.
    v = pd.to_numeric(out["measurement_value"], errors="coerce")
    return out[(v > 0) & (v <= 1024)]


def reinterpret(lab: pd.DataFrame, key: pd.DataFrame,
                bp: dict[str, dict[str, float]], ref: pd.DataFrame) -> pd.DataFrame:
    """Recategorise every pair carrying an MIC, leaving the rest as recorded."""
    mic = mic_rows(lab)
    mic = mic[mic["genome_id"].isin(set(key["genome_id"]))]
    mic["value"] = pd.to_numeric(mic["measurement_value"], errors="coerce")
    mic = mic[mic["value"].notna()]

    def call(row):
        abx = str(row["abx"]).lower()
        # BV-BRC records this drug on two scales: the trimethoprim component (0.016 to
        # 32, a doubling series) and the combined concentration at the 1:19 ratio (6, 20,
        # 320). Which scale a row uses is not recorded, and the EUCAST 0.5 mg/L cut-off
        # is on the trimethoprim component, so a combined value read against it would
        # move the pair towards resistance. The drug keeps its recorded phenotype.
        if abx == "trimethoprim/sulfamethoxazole":
            return None
        b = bp.get(abx)
        if b is None:
            return None
        v = row["value"]
        sign = str(row.get("measurement_sign") or "").strip()
        # Most values are censored at the ends of the dilution series: 18,200 rows carry
        # <= and 9,699 carry >. Such a value fixes the category only on the side it is
        # censored towards; on the other side the true MIC is anywhere beyond the
        # reported one, so the pair is left uncalled rather than read off the limit.
        if sign in ("<", "<="):
            return "S" if v <= b["s_le"] else None
        if sign in (">", ">="):
            return "R" if v > b["r_gt"] else None
        if v <= b["s_le"]:
            return "S"
        if v > b["r_gt"]:
            return "R"
        return "I"

    mic["pheno_mic"] = mic.apply(call, axis=1)
    mic = mic[mic["pheno_mic"].isin(["S", "R"])]
    mic = mic[["genome_id", "abx", "pheno_mic", "value"]].drop_duplicates()

    # A pair can carry more than one MIC row, and two of them can fall on opposite sides
    # of the breakpoint. Choosing one would decide the category by row order, so the pair
    # is dropped and the count reported instead.
    per_pair = mic.groupby(["genome_id", "abx"])["pheno_mic"].nunique()
    split = set(per_pair[per_pair > 1].index)
    if split:
        print(f"    {len(split)} pairs carry MICs on both sides of the breakpoint "
              "and are left out of the reinterpretation")
        mic = mic[~mic.set_index(["genome_id", "abx"]).index.isin(split)]
    mic = mic.drop_duplicates(subset=["genome_id", "abx"], keep="first")

    # The phenotype of record is in the reference table; the BV-BRC rows the MIC is read
    # from do not carry it. Without this join there is nothing to compare the
    # reinterpreted category against.
    out = mic.merge(ref[["genome_id", "abx", "pheno"]].drop_duplicates(),
                    on=["genome_id", "abx"], how="inner")
    if out.empty:
        sys.exit("no reinterpreted pair matched the reference table; check that --ref "
                 "and the BV-BRC rows use the same genome_id and abx spellings")
    return out[["genome_id", "abx", "pheno", "pheno_mic", "value"]]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--pred", action="append", required=True, help="arm=path.tsv")
    ap.add_argument("--out", default="results/sensitivity")
    ap.add_argument("--breakpoints", help="filled copy of "
                    "data/eucast_breakpoints_TEMPLATE.tsv; without it, analysis (iii) is "
                    "scoped but not run")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    key = pd.read_csv(a.key, sep="\t", dtype=str)
    ref_all = pd.read_csv(a.ref, sep="\t", dtype=str)
    ref_all = ref_all[ref_all["genome_id"].isin(set(key["genome_id"]))]
    abx = set(ref_all["abx"].unique())

    preds = {}
    for spec in a.pred:
        arm, path = spec.split("=", 1)
        preds[arm] = _m.load_pred(path, key)

    def table(ref: pd.DataFrame, label: str) -> list[dict]:
        rows = []
        for arm, p in preds.items():
            merged = ref.merge(p, on=["genome_id", "abx"], how="left")
            rows.append({"analysis": label, "arm": arm, "abx": "ALL",
                         **_m.evaluate(merged, True)})
        return rows

    rows: list[dict] = []

    # (i) intermediate counted as non-susceptible. The primary analysis keeps only S
    # and R; this adds the intermediate pairs back as R.
    raw = load_raw(abx)
    lab = raw[raw["evidence"] == "Laboratory Method"]
    inter = lab[lab["resistant_phenotype"] == "Intermediate"][["genome_id", "abx"]].drop_duplicates()
    inter = inter[inter["genome_id"].isin(set(key["genome_id"]))]
    print(f"(i) intermediate pairs among the scored isolates: {len(inter)}")
    if len(inter) == 0:
        print("    none, so this analysis cannot differ from the primary one")
    ref_i = pd.concat([ref_all[ref_all["pheno"].isin(["S", "R"])],
                       inter.assign(pheno="R")], ignore_index=True).drop_duplicates(
                           subset=["genome_id", "abx"], keep="first")
    rows += table(ref_i, "i_intermediate_as_nonsusceptible")

    # (iv) stratified by the testing standard recorded for the phenotype. Standards and
    # their versions differ between submitting studies, and a disagreement that follows
    # the standard rather than the genotype is a property of the reference, not the agent.
    std = (lab[["genome_id", "abx", "testing_standard"]]
           .fillna({"testing_standard": "not stated"})
           .drop_duplicates(subset=["genome_id", "abx"], keep="first"))
    ref_s = ref_all[ref_all["pheno"].isin(["S", "R"])].merge(std, on=["genome_id", "abx"], how="left")
    # BV-BRC records the standard inconsistently: CLSI and clsi, EUCAST and eucast, and
    # both names together in either order. Left as written, one stratum was split into
    # four and three of the pieces fell below the reporting threshold.
    def norm_std(v: str) -> str:
        t = (v or "").strip().upper().replace(" ", "")
        if not t:
            return "not stated"
        names = {n for n in ("EUCAST", "CLSI") if n in t}
        if names == {"EUCAST", "CLSI"}:
            return "both named"
        if names:
            return names.pop()
        return v.strip()

    ref_s["testing_standard"] = ref_s["testing_standard"].fillna("").map(norm_std)
    print("\n(iv) pairs per recorded testing standard:")
    for s, n in ref_s["testing_standard"].value_counts().items():
        print(f"    {s}: {n}")
    # The strata are not matched on antibiotic, and a difference between them could
    # follow from which drugs fell into each one rather than from the standard. Printed
    # so the comparison is read with that in view.
    comp = (ref_s.pivot_table(index="abx", columns="testing_standard", values="genome_id",
                              aggfunc="count", fill_value=0))
    print("\n     antibiotic composition of each stratum:")
    print(comp.to_string().replace("\n", "\n     "))
    rfrac = (ref_s.assign(isR=ref_s["pheno"].eq("R"))
             .groupby("testing_standard")["isR"].mean())
    print("\n     resistant share of each stratum: " +
          ", ".join(f"{k}={v:.2f}" for k, v in rfrac.items()))
    comp.to_csv(out / "standard_composition.tsv", sep="\t")

    for s, g in ref_s.groupby("testing_standard"):
        if len(g) < 20:
            print(f"    skipped '{s}' ({len(g)} pairs, too few to report)")
            continue
        rows += table(g.drop(columns=["testing_standard"]), f"iv_standard_{s}")

    # (iii) scoping only: how many pairs carry an MIC that could be reinterpreted.
    mic = mic_rows(lab)
    mic = mic[mic["genome_id"].isin(set(key["genome_id"]))][["genome_id", "abx"]].drop_duplicates()
    print(f"\n(iii) pairs with a usable MIC value: {len(mic)} of {len(ref_all)}")
    if not a.breakpoints:
        print("    not reinterpreted: each breakpoint must be read off the current EUCAST")
        print("    table, not entered from memory. Fill in a copy of")
        print("    data/eucast_breakpoints_TEMPLATE.tsv and pass it with --breakpoints")
    else:
        bp = read_breakpoints(Path(a.breakpoints))
        missing = sorted({a.lower() for a in ref_all['abx'].unique()}
                         - set(bp))
        if missing:
            sys.exit(f"--breakpoints has no value for: {', '.join(missing)}")
        recat = reinterpret(lab, key, bp, ref_all)
        recat.to_csv(out / "mic_reinterpreted.tsv", sep="\t", index=False)
        changed = int((recat["pheno"] != recat["pheno_mic"]).sum())
        print(f"    reinterpreted {len(recat)} pairs against the supplied table; "
              f"{changed} change category")
        # Which way the categories move decides whether agreement rises or falls, so the
        # directions are counted separately; the total alone does not say.
        flips = recat.groupby(["pheno", "pheno_mic"]).size()
        print("    " + ", ".join(f"{was}->{now}: {n}" for (was, now), n in flips.items()
                                 if was != now))
        # table() scores every arm against the reference it is given, so the
        # MIC-derived reference is built once and passed once, as in the analyses above.
        rows += table(recat[["genome_id", "abx", "pheno_mic"]]
                      .rename(columns={"pheno_mic": "pheno"}), "iii_mic_reinterpreted")

    df = pd.DataFrame(rows)

    # Is a stratified difference about the standard, or about the strata? Two checks,
    # both needed before the comparison means anything.
    #
    #  (a) expected agreement from each stratum's resistant share alone, using the arm's
    #      overall very major and major error rates. A stratum that is mostly resistant
    #      scores lower whenever an arm errs more often on resistant pairs, with no
    #      involvement of the standard.
    #  (b) the reference arm is standard-blind: it reads determinants and never consults
    #      a breakpoint table. Any variation in ITS error rate across the strata must
    #      come from the isolates, so it bounds how much of the agents' variation can be
    #      attributed to the standard at all.
    overall = {r["arm"]: r for r in table(ref_all[ref_all["pheno"].isin(["S", "R"])], "overall")}
    print("\n     observed vs expected agreement per stratum (expected from the")
    print("     stratum's resistant share and the arm's overall VME and ME):")
    for _, r in df[df["analysis"].str.startswith("iv_standard_")].iterrows():
        st = r["analysis"].replace("iv_standard_", "")
        f = float(rfrac.get(st, float("nan")))
        o = overall[r["arm"]]
        exp = 1 - (f * o["VME"] + (1 - f) * o["ME"])
        print(f"     {st:12s} {r['arm']:7s} resistant share {f:.2f}  "
              f"observed {r['CA']:.3f}  expected {exp:.3f}  difference {r['CA'] - exp:+.3f}")
    refrows = df[(df["analysis"].str.startswith("iv_standard_")) & (df["arm"] == "ref")]
    if len(refrows) > 1:
        print(f"\n     the standard-blind reference arm's VME across strata: " +
              ", ".join(f"{r['analysis'].replace('iv_standard_', '')}={r['VME']:.3f}"
                        for _, r in refrows.iterrows()))
        print("     a method that never reads a breakpoint table should not vary with the")
        print("     standard; where it does, the strata differ in the isolates they hold.")

    df.to_csv(out / "sensitivity.tsv", sep="\t", index=False)
    cols = ["analysis", "arm", "n_pairs", "CA", "VME", "ME", "fda_all_met"]
    print("\n" + df[cols].to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\n{out / 'sensitivity.tsv'}")


if __name__ == "__main__":
    main()
