"""The fourth arm reads ResFinder's own phenotype table; these pin how it is read."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "resfinder_arm", Path(__file__).resolve().parent.parent / "scripts" / "06_resfinder_arm.py")
rf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rf)

TABLE = """# ResFinder phenotype results.
# Sample: ISO_001
# Antimicrobial\tClass\tWGS-predicted phenotype\tMatch\tGenetic background
ampicillin\tbeta-lactam\tResistant\t3\tblaTEM-1B (blaTEM-1B_AY458016)
cefotaxime\tbeta-lactam\tNo resistance\t0\t
meropenem\tbeta-lactam\tNo resistance\t0\t
ciprofloxacin\tquinolone\tResistant\t2\tgyrA p.S83L
gentamicin\taminoglycoside\tNo resistance\t0\t
trimethoprim\tfolate pathway antagonist\tResistant\t3\tdfrA17
sulfamethoxazole\tfolate pathway antagonist\tNo resistance\t0\t
"""


@pytest.fixture
def table(tmp_path):
    d = tmp_path / "ISO_001"
    d.mkdir()
    (d / "pheno_table.txt").write_text(TABLE)
    return rf.read_pheno_table(d / "pheno_table.txt")


def test_columns_are_found_by_name_not_position(table):
    assert table["ampicillin"][0] == "Resistant"
    assert "blaTEM-1B" in table["ampicillin"][1]
    assert table["cefotaxime"][0] == "No resistance"


def test_the_five_direct_drugs_are_called(table):
    got = {d: p for d, p, _ in rf.predictions(table, "nocall")}
    assert got["ampicillin"] == "R"
    assert got["cefotaxime"] == "S"
    assert got["meropenem"] == "S"
    assert got["ciprofloxacin"] == "R"
    assert got["gentamicin"] == "S"


def test_the_combination_is_left_uncalled_by_default(table):
    """The panel has no trimethoprim/sulfamethoxazole row, and inventing a rule to
    combine the two components is the decision whose degeneracy this study reports."""
    got = {d: (p, e) for d, p, e in rf.predictions(table, "nocall")}
    pred, evidence = got["trimethoprim/sulfamethoxazole"]
    assert pred == "NA"
    assert "no combination row" in evidence


def test_both_components_required_under_the_alternative(table):
    got = {d: p for d, p, _ in rf.predictions(table, "both")}
    # trimethoprim resistant, sulfamethoxazole not: the components disagree
    assert got["trimethoprim/sulfamethoxazole"] == "NA"


def test_an_unrecognised_phenotype_is_not_read_as_susceptible():
    assert rf.call("Resistant") == "R"
    assert rf.call("No resistance") == "S"
    assert rf.call("Unknown") == "NA"
    assert rf.call("") == "NA"


def test_a_drug_absent_from_the_panel_is_a_no_call():
    got = {d: (p, e) for d, p, e in rf.predictions({"ampicillin": ("Resistant", "x")}, "nocall")}
    assert got["meropenem"][0] == "NA"
    assert "no row" in got["meropenem"][1]


def test_a_file_without_a_header_fails_loudly(tmp_path):
    p = tmp_path / "pheno_table.txt"
    p.write_text("ampicillin\tbeta-lactam\tResistant\t3\tblaTEM-1B\n")
    with pytest.raises(SystemExit):
        rf.read_pheno_table(p)


def _run(tmp_path, folder_name):
    import subprocess
    import sys
    d = tmp_path / "rf" / folder_name
    d.mkdir(parents=True)
    (d / "pheno_table.txt").write_text(TABLE)
    out = tmp_path / "out"
    script = Path(__file__).resolve().parent.parent / "scripts" / "06_resfinder_arm.py"
    subprocess.run([sys.executable, "-I", str(script), "--resfinder", str(tmp_path / "rf"),
                    "--out", str(out)], check=True, capture_output=True)
    return (out / "predictions.tsv").read_text().splitlines()[0]


def test_bvbrc_named_folders_are_written_as_genome_id(tmp_path):
    """The assemblies were downloaded under their BV-BRC identifiers, and ResFinder needs no
    blinding, so its output carries the genome id and metrics.py takes it without the key."""
    assert _run(tmp_path, "562.100145").startswith("genome_id\t")


def test_iso_named_folders_still_go_through_the_key(tmp_path):
    assert _run(tmp_path, "ISO_001").startswith("isolate_id\t")
