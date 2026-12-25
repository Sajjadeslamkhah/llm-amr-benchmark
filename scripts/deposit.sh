#!/usr/bin/env bash
# Build the archive deposit as one zip, ready to upload.
#
#     bash scripts/deposit.sh
#
# The zip holds every tracked file at the current commit, which is the protocol, the
# deviation log, the analysis code, the agents' predictions and command logs, the
# per-isolate determinant reports and the results tables under archive/ with their
# checksum manifest. It then adds the two files the Data Availability statement says are
# released with the deposit and that are deliberately kept outside the repository while
# agent runs continue: the reference phenotype table and the code-to-genome key.
#
# The script refuses to build from a tree that does not match what a reader could fetch,
# because a deposit whose contents are not reconstructible from the repository is worth
# less than no deposit at all.

set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
GIZLI="${GIZLI:-$HOME/amr_gizli}"
OUT="${OUT:-$REPO/deposit}"

cd "$REPO"
die() { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }

echo "=== 1/5  Repository state"
# Only tracked changes matter: the zip is built with `git archive HEAD`, so a modified
# tracked file would be archived in its committed state and the deposit would not be the
# tree it claims to be.
git diff --quiet HEAD -- || die "tracked files have uncommitted changes; commit or stash them first"

# Untracked files are not archived. They are listed rather than ignored, because the one
# that matters is the one the author meant to include and did not notice was never added.
UNTRACKED="$(git ls-files --others --exclude-standard)"
if [ -n "$UNTRACKED" ]; then
    echo "    not in the zip, because git does not track them:"
    printf '      %s\n' $UNTRACKED
fi

# What a reader must be able to reconstruct is the content, not the commit. Merge commits
# made locally while pushing was unavailable carry the same tree as origin, and that tree
# is what the deposit contains, so the trees are compared rather than the commit ids.
git fetch -q origin 2>/dev/null || echo "    (could not reach origin; comparing against the last fetch)"
UPSTREAM="$(git rev-parse --abbrev-ref '@{u}' 2>/dev/null || echo origin/main)"
if [ "$(git rev-parse HEAD^{tree})" != "$(git rev-parse "$UPSTREAM^{tree}")" ]; then
    die "this tree differs from $UPSTREAM; push it first, or a reader could not fetch what is deposited"
fi
COMMIT="$(git rev-parse "$UPSTREAM")"
echo "    tracked files clean, tree matches $UPSTREAM at $COMMIT"

echo "=== 2/5  Archive manifest"
python3 scripts/arsiv.py >/dev/null || die "arsiv.py reports the archive does not match its manifest"
echo "    archive/ matches its manifest"

echo "=== 3/5  Reference files"
REF="$GIZLI/reference_phenotypes.tsv"
KEY="$GIZLI/blinding_key.tsv"
for f in "$REF" "$KEY"; do
    [ -f "$f" ] || die "not found: $f  (set GIZLI=/path/to/folder if it lives elsewhere)"
done
echo "    found both"

echo "=== 4/5  Build"
rm -rf "$OUT"; mkdir -p "$OUT/staging"
git archive --format=tar HEAD | tar -x -C "$OUT/staging"
mkdir -p "$OUT/staging/reference"
cp "$REF" "$KEY" "$OUT/staging/reference/"

# The two reference files are the only thing in the zip that is not in the repository, so
# a reader needs to be able to tell them apart from it without reading this script.
cat > "$OUT/staging/reference/README.md" <<EOF
# Reference phenotypes and blinding key

These two files are **not** in the project repository. They were held outside it while the
agent runs continued, so that an agent able to read outside its working directory could not
reach the answers it was being scored against, and they are released here as the Data
Availability statement says they would be.

- \`reference_phenotypes.tsv\` — the laboratory susceptibility category per isolate and antibiotic
- \`blinding_key.tsv\` — the code-to-genome key

Everything else in this deposit is the project repository at commit \`$COMMIT\`, which can
be fetched independently and compared.
EOF

( cd "$OUT/staging" && find . -type f -print0 | sort -z | xargs -0 shasum -a 256 ) \
    > "$OUT/staging/DEPOSIT_MANIFEST.sha256"

ZIP="$OUT/llm-amr-benchmark-deposit-$(date +%Y%m%d).zip"
( cd "$OUT/staging" && zip -qr "$ZIP" . )
echo "    $ZIP"

echo "=== 5/5  What to check before publishing"
echo "    files in zip: $(unzip -l "$ZIP" | tail -1 | awk '{print $2}')"
echo "    size:         $(du -h "$ZIP" | cut -f1)"
echo "    commit:       $COMMIT"
echo
echo "The metadata to enter is in DEPOSIT.md. Read it before publishing: the licence"
echo "field is a decision no script should make for you, and publishing a Zenodo record"
echo "cannot be undone."
