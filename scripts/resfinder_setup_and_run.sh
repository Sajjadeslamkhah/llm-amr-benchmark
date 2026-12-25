#!/usr/bin/env bash
# Fourth arm, post hoc: install ResFinder, run it over every assembly, and build the
# predictions file in the shape the other arms use.
#
# Run from the repository root on the machine that holds the assemblies:
#
#     bash scripts/resfinder_setup_and_run.sh
#
# It is resumable. An assembly whose output directory already holds a pheno_table.txt is
# skipped, so after an interruption the same command carries on where it stopped.
#
# Acquired genes (-acq) and chromosomal mutations (-c) are both asked for, to match what
# the reference arm counts.

set -euo pipefail

PY="${PY:-$HOME/miniforge3/bin/python}"
CONDA="${CONDA:-$HOME/miniforge3/bin/conda}"
DB="${RESFINDER_DB:-$HOME/resfinder_db}"
POINT_DB="${POINTFINDER_DB:-$HOME/pointfinder_db}"

REPO="$(cd "$(dirname "$0")/.." && pwd)"
GENOMES="$REPO/data/genomes_raw"
OUT="$REPO/results/resfinder"

step() { printf '\n=== %s\n' "$*"; }
die()  { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }

[ -x "$PY" ] || die "no python at $PY. Set PY=/path/to/python and run again."
[ -d "$GENOMES" ] || die "no assemblies at $GENOMES"

step "1/5  ResFinder"
if "$PY" -c "import resfinder" 2>/dev/null; then
    echo "    already installed"
else
    "$PY" -m pip install --quiet resfinder || die "pip could not install resfinder"
fi
# resfinder 4.7 ships __main__.py and declares no console_scripts entry point, so there is
# no `resfinder` command to find; the module is run through the interpreter it was
# installed for, which also keeps the run on the same python as the rest of the pipeline.
"$PY" -c "import resfinder" 2>/dev/null || die "resfinder is not importable from $PY"
echo "    $("$PY" -c "import importlib.metadata as m; print('resfinder', m.version('resfinder'))")"

step "2/5  blastn"
# The database works with BLAST as it is cloned, so KMA and its indexing step are skipped.
if command -v blastn >/dev/null 2>&1; then
    echo "    $(command -v blastn)"
elif [ -x "$CONDA" ]; then
    echo "    not found, installing from bioconda (this takes a few minutes)"
    "$CONDA" install -y -q -c bioconda -c conda-forge blast >/dev/null \
        || die "conda could not install blast. Install BLAST+ yourself, then run this again."
    command -v blastn >/dev/null 2>&1 || export PATH="$(dirname "$CONDA"):$PATH"
    command -v blastn >/dev/null 2>&1 || die "blast installed but blastn is not on PATH"
    echo "    $(command -v blastn)"
else
    die "blastn not found and no conda at $CONDA. Install BLAST+ yourself, then run this again."
fi

step "3/5  Databases"
# Both are needed. -acq reads the acquired-gene database and -c reads PointFinder's
# chromosomal-mutation database; the reference arm counts AMRFinderPlus POINT determinants,
# so leaving PointFinder out would hand the fourth arm a worse ciprofloxacin than the arm
# it is being compared with.
clone_db() {
    local url="$1" dir="$2" name="$3"
    if [ -d "$dir/.git" ]; then
        echo "    $name already cloned at $dir"
    else
        git clone --quiet "$url" "$dir" || die "could not clone $name into $dir"
        echo "    $name cloned into $dir"
    fi
    ( cd "$dir" && git log -1 --format="$name %H %ad" --date=short )
}
mkdir -p "$REPO/results"
{
    clone_db https://bitbucket.org/genomicepidemiology/resfinder_db.git "$DB" resfinder_db
    clone_db https://bitbucket.org/genomicepidemiology/pointfinder_db.git "$POINT_DB" pointfinder_db
} > "$REPO/results/resfinder_db_version.txt"
cat "$REPO/results/resfinder_db_version.txt"
export CGE_RESFINDER_RESGENE_DB="$DB"
export CGE_RESFINDER_RESPOINT_DB="$POINT_DB"
echo "    versions recorded in results/resfinder_db_version.txt"

step "4/5  Run over the assemblies"
mkdir -p "$OUT"
total=$(ls -1 "$GENOMES"/*.fasta 2>/dev/null | wc -l | tr -d ' ')
[ "$total" -gt 0 ] || die "no .fasta files in $GENOMES"
echo "    $total assemblies"
n=0
for f in "$GENOMES"/*.fasta; do
    g=$(basename "$f" .fasta)
    n=$((n + 1))
    if [ -s "$OUT/$g/pheno_table.txt" ]; then
        printf '    [%3d/%3d] %-16s already done\n' "$n" "$total" "$g"
        continue
    fi
    printf '    [%3d/%3d] %-16s ' "$n" "$total" "$g"
    mkdir -p "$OUT/$g"
    if "$PY" -m resfinder -ifa "$f" -s "Escherichia coli" -acq -c -o "$OUT/$g/" \
         > "$OUT/$g/resfinder.log" 2>&1; then
        echo "ok"
    else
        echo "FAILED (see $OUT/$g/resfinder.log)"
    fi
done

done_count=$(ls -1 "$OUT"/*/pheno_table.txt 2>/dev/null | wc -l | tr -d ' ')
echo "    $done_count of $total assemblies have a phenotype table"
[ "$done_count" -gt 0 ] || die "no assembly produced a phenotype table; read one of the logs in $OUT"

step "5/5  Build the arm's predictions file"
"$PY" "$REPO/scripts/06_resfinder_arm.py" --resfinder "$OUT" --out "$REPO/runs/resfinder/rep1"

printf '\nDone. %s of %s assemblies called.\n' "$done_count" "$total"
if [ "$done_count" -lt "$total" ]; then
    printf 'Some assemblies failed. Run this script again to retry only those.\n'
fi
