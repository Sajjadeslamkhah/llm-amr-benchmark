"""Tests for scripts/mekanizma.py.

The first version of the family patterns anchored on \\b and so did not match "blaNDM-5",
because there is no word boundary between "bla" and "NDM". An NDM-positive isolate was
classified as carrying no carbapenemase, which overstated the share of meropenem
resistance that no assembly-based method could have found — the very conclusion the
table was written to test. These cases pin the symbols as AMRFinderPlus writes them.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("mekanizma", ROOT / "scripts" / "mekanizma.py")
mek = importlib.util.module_from_spec(spec)
sys.modules["mekanizma"] = mek
spec.loader.exec_module(mek)


def test_strong_carbapenemase_matches_the_bla_prefixed_symbols():
    for sym in ("blaNDM-5", "blaKPC-2", "blaVIM-1", "blaIMP-26", "NDM-1"):
        assert mek.STRONG_CARBAPENEMASE.search(sym), sym


def test_strong_carbapenemase_does_not_match_unrelated_symbols():
    for sym in ("blaOXA-48", "blaCTX-M-15", "blaEC", "mcr-1.1", "sul1", "aac(3)-IId"):
        assert not mek.STRONG_CARBAPENEMASE.search(sym), sym


def test_oxa48_like_is_separate_from_other_oxa_enzymes():
    for sym in ("blaOXA-48", "blaOXA-181", "blaOXA-232", "blaOXA-244"):
        assert mek.OXA48_LIKE.search(sym), sym
    for sym in ("blaOXA-1", "blaOXA-9", "blaOXA-10"):
        assert not mek.OXA48_LIKE.search(sym), sym


def test_esbl_and_ampc_match_the_bla_prefixed_symbols():
    for sym in ("blaCTX-M-15", "blaSHV-12", "blaCMY-2", "blaDHA-1", "blaTEM-1"):
        assert mek.ESBL_OR_AMPC.search(sym), sym
    assert not mek.ESBL_OR_AMPC.search("blaNDM-5")


def test_relevant_uses_the_catalogue_subclass_for_the_drug():
    rows = [{"symbol": "blaCTX-M-15", "cls": "BETA-LACTAM", "subclass": "CEPHALOSPORIN"},
            {"symbol": "sul1", "cls": "SULFONAMIDE", "subclass": "SULFONAMIDE"},
            {"symbol": "gyrA_S83L", "cls": "QUINOLONE", "subclass": "QUINOLONE"}]
    assert mek.relevant(rows, "cefotaxime") == ["blaCTX-M-15"]
    assert mek.relevant(rows, "ciprofloxacin") == ["gyrA_S83L"]
    assert mek.relevant(rows, "meropenem") == []
    assert mek.relevant(rows, "trimethoprim/sulfamethoxazole") == ["sul1"]


def test_every_scored_drug_has_a_token_mapping():
    """A drug missing from DRUG_TOKENS would raise mid-table, after the earlier tables
    had printed, which is how a partial result gets copied into a draft."""
    expected = {"ampicillin", "cefotaxime", "meropenem", "ciprofloxacin",
                "gentamicin", "trimethoprim/sulfamethoxazole"}
    assert expected <= set(mek.DRUG_TOKENS)


def test_porin_truncation_is_not_called_a_carbapenemase(tmp_path):
    """AMRFinderPlus files ompF/ompC truncations and mrdA substitutions under the
    carbapenem subclass. An earlier version of carb_class subdivided that subclass by
    enzyme-family regex alone and so reported them as carbapenemases, which put four
    porin-only isolates into the carbapenemase count in the manuscript."""
    import csv
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "mekanizma", Path(__file__).resolve().parent.parent / "scripts" / "mekanizma.py")
    mek = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mek)

    raw = tmp_path / "raw"
    raw.mkdir()
    rows = {
        "ISO_900": [("blaNDM-1", "AMR", "BETA-LACTAM", "CARBAPENEM")],
        "ISO_901": [("ompF_Y253EfsTer3", "POINT_DISRUPT", "BETA-LACTAM", "CARBAPENEM"),
                    ("mrdA_A543V", "POINT", "BETA-LACTAM", "CARBAPENEM")],
        "ISO_902": [("blaOXA-48", "AMR", "BETA-LACTAM", "CARBAPENEM")],
    }
    for iso, elems in rows.items():
        with open(raw / f"{iso}.amrfinder.tsv", "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(["Type", "Subtype", "Element symbol", "Class", "Subclass"])
            for sym, sub, cls, subcls in elems:
                w.writerow(["AMR", sub, sym, cls, subcls])

    det = mek.determinants(raw)
    got = {iso: mek.carbapenemase_class(det, iso) for iso in rows}
    assert "strong" in got["ISO_900"]
    assert "OXA-48-like" in got["ISO_902"]
    assert got["ISO_901"].startswith("no carbapenemase"), got["ISO_901"]
    assert "porin or PBP" in got["ISO_901"]
