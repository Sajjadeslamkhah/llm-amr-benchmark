"""The calls-made-only restriction must keep exactly the pairs every arm called."""
import csv
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def write(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(header)
        w.writerows(rows)


def test_restriction_drops_only_the_uncalled_pairs(tmp_path):
    genomes = [f"5.{i}" for i in range(1, 7)]
    write(tmp_path / "ref.tsv", ["genome_id", "abx", "pheno"],
          [[g, "ampicillin", "R" if i % 2 else "S"] for i, g in enumerate(genomes)])
    write(tmp_path / "key.tsv", ["genome_id", "isolate_id"],
          [[g, f"ISO_{i:03d}"] for i, g in enumerate(genomes, 1)])
    # arm A calls every pair; arm B abstains on the last two
    write(tmp_path / "a.tsv", ["genome_id", "antibiotic", "prediction"],
          [[g, "ampicillin", "R"] for g in genomes])
    write(tmp_path / "b.tsv", ["genome_id", "antibiotic", "prediction"],
          [[g, "ampicillin", "NA" if g in genomes[-2:] else "S"] for g in genomes])

    out = subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "kumelenme.py"),
         "--ref", str(tmp_path / "ref.tsv"), "--key", str(tmp_path / "key.tsv"),
         "--pred", f"a={tmp_path / 'a.tsv'}", "--pred", f"b={tmp_path / 'b.tsv'}",
         "--out", str(tmp_path / "o.tsv"), "--calls-only"],
        capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "calls-made-only: 4 pairs called by every arm" in out.stdout, out.stdout
    assert "\n4 cift" in out.stdout, out.stdout
