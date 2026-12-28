"""Tests for scripts/sensitivity.py — the MIC reinterpretation.

The reinterpretation is the one sensitivity analysis that rebuilds the phenotype itself
rather than reselecting pairs, so a column that goes missing here changes a reported
agreement rather than stopping the run.
"""
import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sensitivity", ROOT / "scripts" / "sensitivity.py")
sens = importlib.util.module_from_spec(spec)
sys.modules["sensitivity"] = sens
spec.loader.exec_module(sens)

BP = {"ciprofloxacin": {"s_le": 0.25, "r_gt": 0.5}}


def _lab(rows):
    return pd.DataFrame(
        [{"genome_id": g, "abx": a, "measurement_unit": "mg/L",
          "measurement_value": v} for g, a, v in rows])


def test_recorded_phenotype_comes_from_the_reference():
    """It is not in the BV-BRC rows the MIC is read from. The first run of this analysis
    failed on exactly this: the column was dropped silently and the comparison against
    the recorded category could not be made."""
    lab = _lab([("1.1", "ciprofloxacin", "0.03"), ("2.2", "ciprofloxacin", "4")])
    key = pd.DataFrame({"genome_id": ["1.1", "2.2"]})
    ref = pd.DataFrame({"genome_id": ["1.1", "2.2"],
                        "abx": ["ciprofloxacin"] * 2, "pheno": ["R", "R"]})
    out = sens.reinterpret(lab, key, BP, ref)
    assert list(out.columns) == ["genome_id", "abx", "pheno", "pheno_mic", "value"]
    assert out.set_index("genome_id")["pheno_mic"].to_dict() == {"1.1": "S", "2.2": "R"}
    # One of the two changes category; that count is what the manuscript reports.
    assert int((out["pheno"] != out["pheno_mic"]).sum()) == 1


def test_a_pair_with_mics_on_both_sides_is_dropped_not_picked():
    """Keeping the first row would let row order decide the category."""
    lab = _lab([("1.1", "ciprofloxacin", "0.03"), ("1.1", "ciprofloxacin", "4"),
                ("2.2", "ciprofloxacin", "4")])
    key = pd.DataFrame({"genome_id": ["1.1", "2.2"]})
    ref = pd.DataFrame({"genome_id": ["1.1", "2.2"],
                        "abx": ["ciprofloxacin"] * 2, "pheno": ["R", "R"]})
    out = sens.reinterpret(lab, key, BP, ref)
    assert out["genome_id"].tolist() == ["2.2"]


def test_no_match_against_the_reference_stops_the_run():
    """An empty frame here would otherwise be reported as 'nothing changed category',
    which is the same sentence a silent identifier mismatch produces."""
    lab = _lab([("1.1", "ciprofloxacin", "4")])
    key = pd.DataFrame({"genome_id": ["1.1"]})
    ref = pd.DataFrame({"genome_id": ["9.9"], "abx": ["ciprofloxacin"], "pheno": ["R"]})
    with pytest.raises(SystemExit):
        sens.reinterpret(lab, key, BP, ref)


def test_an_antibiotic_absent_from_the_table_is_left_alone():
    """main() exits earlier if a breakpoint is missing; this keeps the function itself
    from inventing a category for one."""
    lab = _lab([("1.1", "meropenem", "4")])
    key = pd.DataFrame({"genome_id": ["1.1"]})
    ref = pd.DataFrame({"genome_id": ["1.1"], "abx": ["meropenem"], "pheno": ["R"]})
    with pytest.raises(SystemExit):
        sens.reinterpret(lab, key, BP, ref)
