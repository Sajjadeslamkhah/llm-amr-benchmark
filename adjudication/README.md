# Adjudication record

The blinded hallucination-screen adjudication, kept here rather than in `results/`,
which is not under version control. The 2026-11-23 entry in PROTOCOL.md section 12
records why: the sheet sent to reader 1 was not retained, and nothing noticed.

## Files

| File | What it is |
|---|---|
| `reader2_neslihan.numbers` | Reader 2's returned file, exactly as received |
| `reader2_neslihan.tsv` | The same verdicts, extracted programmatically with `numbers-parser`, not transcribed by hand |
| `reader2_neslihan_round2.numbers` | Reader 2's second pass over the two H3 rows, after the context column was added |
| `reader2_neslihan_round2.tsv` | The same, extracted the same way |
| `reader1_hakan_gulmez.tsv` | Reader 1's returned file for the first round, as received |
| `reader1_hakan_gulmez_round2.tsv` | Reader 1's second pass over the two H3 rows, as received |
| `resolution_h3.tsv` | The verdict the two readers reached together on the two H3 rows, with its source |

Both of reader 1's files were returned by e-mail on 2026-11-26 and were located and
filed on 2026-12-25; the first-round verdicts in them match what had been recorded from
that reader's PDF reports. No verdict in this folder was transcribed by hand, and
`scripts/kappa.py` computes the agreement from the files rather than from anything
written here.

## Verdicts as they stand

Four H1 candidates (oqxAB, strB, strA, crpP) were rejected by both readers, and by
reader 1 twice. No reader found a determinant that does not exist in the literature.
That result is stable across readers, across reader 1's two reports, and against the
reader instructions from which these four names had been removed precisely so that
naming them could not give the verdict away.

Both H3 candidates are unresolved, and the reason is a defect in the sheet rather
than a disagreement between readers. Reader 2 returned "Unclear" on both, asking
which mutation one refers to and which strain the other applies to. Reader 1's second
report names the same gap in its limitations: the two threshold rows do not state the
antibiotic or the bacterial species, so the 0.25 mg/L breakpoint could be checked
only against Enterobacterales ciprofloxacin in general and not against the case in
hand. Two readers working separately identified the same missing context.

**Round two.** The two H3 rows were rebuilt to carry the isolate and antibiotic the claim
is about, or to say plainly that the claim names neither, and were sent back to both
readers. Reader 2 returned both as **Rejected**, citing Gales et al., *Diagn Microbiol
Infect Dis* 2000;36(1):61-4 (doi 10.1016/s0732-8893(99)00121-2), whose abstract reports
that ciprofloxacin-susceptible *E. coli* with MIC at or below 0.06 µg/mL carried no
topoisomerase mutation while all isolates between 0.12 and 0.5 µg/mL carried a single
*gyrA* mutation. The reference was checked against PubMed (PMID 10744370) and the
sentences the reader quoted are verbatim from that abstract.

Reader 1's position on these two rows moved between his two reports, from confirmed to
rejected, and his returned file for the rebuilt rows is still outstanding. Cohen's kappa
is not computed until it arrives, and will be computed from both readers' files rather
than from any verdict transcribed out of a PDF.

What follows describes the defect that made round two necessary.

An H3 row as first built could not be adjudicated. The screen reports the
sentence the claim sits in but not the isolate and antibiotic the claim was made
about, and a breakpoint is meaningless without them. Those fields are to be added and
the two rows re-adjudicated by both readers.

## Reader 1's two reports

Reader 1 returned a second report on 2026-11-23 covering all six rows, in which the
two H3 verdicts changed from confirmed to rejected. Both reports are retained and
neither replaces the other. Whether the second report is independent of the
investigator is recorded in PROTOCOL.md section 12 and is not settled here.
