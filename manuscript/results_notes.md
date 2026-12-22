# Results, as computed

Working notes for the Results section. Every number here comes from a file in
`results/`, named beside it. Nothing is typed from memory. The adjudication is not
done, so hallucination counts are candidates, not confirmed findings.

Scored set: 118 isolates, 552 isolate–antibiotic pairs with a susceptible or resistant
laboratory phenotype (238 R, 314 S). Source: `results/performance.tsv`.

## Accuracy against the laboratory phenotype

| Arm | Analysis | CA (95% CI) | VME (95% CI) | ME (95% CI) | No-calls |
|---|---|---|---|---|---|
| Claude | primary | 95.3% (93.2–96.8) | 6.7% (4.2–10.6) | 3.2% (1.7–5.8) | 0 |
| GPT | primary | 92.2% (89.7–94.2) | 5.5% (3.2–9.1) | 4.5% (2.7–7.3) | 16 |
| GPT | calls made only | 95.0% (92.8–96.5) | 5.5% (3.2–9.2) | 4.7% (2.8–7.7) | — |
| REF rule | primary | 86.6% (83.5–89.2) | 5.5% (3.2–9.1) | 19.4% (15.4–24.2) | 0 |

Claude's primary and no-call-excluded rows are identical: it called every pair it was
given and never abstained.

### Against the FDA AST criteria

Computed in `scripts/metrics.py` from the confidence limits, not from the point
estimates (FDA 2009, section X.A). No arm meets the criteria:

| Arm | CA > 89.9% | ME < 3% | VME limits | All |
|---|---|---|---|---|
| Claude | met | **not met** (3.18%) | **not met** | not met |
| GPT | met | **not met** (4.46%) | **not met** | not met |
| GPT, calls made | met | **not met** (4.67%) | **not met** | not met |
| REF rule | **not met** | **not met** | **not met** | not met |

Claude misses the major-error criterion by 0.18 percentage points. Every arm fails both
error criteria; only the rule-based arm also fails agreement.

### Per antibiotic, the two findings that stand out

From `results/performance.tsv`:

- **Meropenem** carries the worst very major error rates: Claude 35% (7 of 20
  reference-resistant pairs called susceptible), GPT 20%. The denominator is small
  because the sample was stratified to reach 20 resistant pairs per antibiotic, so this
  is not a population estimate; it is the clinically worst error on the clinically most
  important drug.
- **Ampicillin** is where the reference rule collapses: all 26 phenotypically
  susceptible isolates were called resistant (ME 26/26). Claude called all 26 correctly.

## Claude against GPT

From `results/mcnemar.tsv`:

| Comparison | Analysis | A only correct | B only correct | p | p (Holm) |
|---|---|---|---|---|---|
| Claude vs GPT | primary | 20 | 3 | 0.00049 | 0.00098 |
| Claude vs GPT | both arms called | 5 | 3 | 0.73 | 0.73 |
| Claude vs REF | primary | 58 | 10 | 2.4e-9 | 1.4e-8 |
| GPT vs REF | both arms called | 40 | 7 | 1.1e-6 | 4.3e-6 |

**The difference between the two agents is a difference in willingness to call, not in
accuracy.** On the pre-registered primary analysis, which scores a no-call as an error,
Claude is ahead by 3.08 points (isolate bootstrap 1.44 to 4.96) with p = 0.0005 by exact
McNemar and p = 0.00055 by an isolate-level sign-flip test; the 23 discordant pairs come
from 21 distinct isolates, so there is almost no clustering here to correct for. On the
536 pairs both arms actually called, no difference was detected (p = 0.73). Both remain
far ahead of the rule.

Both results are reported together. Reporting only the first would say Claude is more
accurate than GPT, which the second contradicts.

## Reproducibility

40-isolate subset, three replicates per arm, 168 scorable pairs.
Source: `results/reproducibility.tsv`.

| Arm | Identical in all three | Fleiss κ | 1v2 | 1v3 | 2v3 |
|---|---|---|---|---|---|
| Claude | 166/168 = 98.8% (95.8–99.7) | 0.983 | 1 | 1 | 2 |
| GPT | 160/168 = 95.2% (90.9–97.6) | 0.933 | 8 | 8 | 0 |

### GPT changed between 15 and 21 November

GPT's replicates 2 and 3 agree with each other exactly and both differ from replicate 1
on the same 8 pairs. That is not run-to-run noise. On those 8 pairs, replicate 1 agreed
with the laboratory 0 times and replicates 2 and 3 agreed 7 times each:

| Pair | Laboratory | rep1 | rep2 | rep3 |
|---|---|---|---|---|
| ISO_009 ciprofloxacin | S | R | S | S |
| ISO_035 ciprofloxacin | S | R | S | S |
| ISO_017 gentamicin | S | R | NA | NA |
| ISO_054 ampicillin | S | NA | S | S |
| ISO_056 ciprofloxacin | S | NA | S | S |
| ISO_057 trimethoprim/sulfamethoxazole | R | NA | R | R |
| ISO_103 ciprofloxacin | S | NA | S | S |
| ISO_106 ciprofloxacin | S | NA | S | S |

Five of the eight are pairs replicate 1 declined and the later replicates called
correctly; two are wrong resistant calls that became correct susceptible calls. The
harness version was 0.169.0 on both dates and the prompt and isolate set were identical.
The batch composition was not — see the composition control below, which tests whether
that accounts for the move.

The arm also got faster. Median wall-clock seconds per batch (`results/provenance.tsv`):
GPT 425.6 in replicate 1, 229.6 and 248.4 in replicates 2 and 3, 290.4 in replicate 4.
Claude shows no such shift (544.3, 539.3, 555.2, 543.2).

Replicates 1 and 4 are the matched pair: the same 118 isolates in the same twelve batches
of mixed composition, six days apart. Replicates 2 and 3 have four subset-only batches, so
the 425.6-against-229.6 comparison that an earlier draft made was not matched and is
withdrawn. On the matched comparison GPT fell from 425.6 to 290.4 while Claude moved from
544.3 to 543.2 on the same machine in the same overnight session, which rules out the
hardware and the hour but not load on the vendor's side.

Accuracy alone could be chance at eight pairs; accuracy and speed moving together over six
days, with the harness version unchanged and the batch composition held constant, is
harder to read as anything but a change behind the CLI.

Two consequences. The primary analysis rests on replicate 1 and therefore understates
the GPT arm as it behaved six days later. And the cause cannot be established, because
no model identifier is recorded for this arm — the logging gap described in the methods.
An agentic tool validated on one date may not be the same tool a week later, and without
a recorded model version a laboratory cannot tell.

Claude's two disagreements are both borderline ciprofloxacin pairs with a susceptible
laboratory result, scattered across the three pairings.

## Hallucination screen

Post-hoc operationalisation of a pre-registered taxonomy: the taxonomy was fixed before
the runs, the screen that applies it was rewritten after arm-level output had been seen.

Source: `results/audit/`. H2 coverage was 708 of 708 predictions per arm, so a zero is a
result and not an unrun check.

| Code | Claude | GPT |
|---|---|---|
| H1 gene or variant name found nowhere | 3 | 1 |
| H2 determinant absent from the isolate's own tool output | **0** | **0** |
| H3 stated breakpoint or absolute rule | 2 | 0 |
| H4 command claimed but not run, or failed and reported as working | **0** | **0** |

Neither agent reported a determinant its own tool output did not contain, and neither
claimed to have run a command it did not run. H2 and H4 returned no candidates at all, so
there is nothing for an adjudicator to confirm or reject; what bounds those zeros is the
screen's sensitivity, measured by reading one replicate per arm end to end.

The four H1 candidates were put to two readers who did not see which arm produced which
row. Both rejected all four independently, each as a determinant that exists in the
literature under a naming convention the catalogue does not use. The two H3 candidates
were returned unadjudicated in the first round because the row did not say which isolate
and antibiotic the claim concerned; they were rebuilt with that context and sent back.
One reader's verdicts on the rebuilt rows are in `adjudication/`; the other's are
outstanding, and Cohen's κ waits on them. The investigator states no view on these two
rows: the arm that produced them is known, and it is one of the arms under evaluation.

Agents did not use the available tooling identically: Claude ran 124 shell commands
across its 12 batches, GPT 325, both with an exit code recorded for every command.

## Uncertainty, post-hoc and exploratory

Source: `results/uncertainty.tsv` and `results/uncertainty_flagged_pairs.tsv`.

Neither agent's expressed uncertainty identifies a single very major error: 0 of Claude's
16 and 0 of GPT's 13.

(An earlier run of this analysis counted 553 calls and 27 errors for Claude against
metrics.py's 552 and 26: it had kept the one intermediate phenotype that the protocol
excludes from the primary analysis, so every call on that pair scored as an error. Fixed
2026-11-21; the figures below are the corrected ones.)

The two express doubt in different ways, and neither way helps where it matters most.

**Claude flags calls it still makes.** Six of 552, of which five are correct and one is
wrong — ISO_103 ciprofloxacin, called resistant against a susceptible laboratory result.
That same pair is one of the only two on which its replicates disagree. So the flag
marked a call that was both wrong and unstable, while leaving all 16 very major errors
unmarked. Error rate among flagged calls 16.7% (3.0–56.4) against 4.6% (3.1–6.7) among
unflagged: the interval is far too wide at six calls to support a claim either way. Six
flags is also too few to test calibration at all — under independence the expected number
of very major errors among them is 0.17, so observing none is the likely outcome whatever
the flags track.

**GPT expresses doubt by declining.** It flagged none of the 536 calls it made; all six
of its flagged pairs are ones it then abstained on. All six have a susceptible laboratory
result, so calling susceptible would have been right on all six: the abstention cost six
correct answers and averted no very major error among them. Of its 16 abstentions
overall, 2 are laboratory-resistant.

**ISO_103 ciprofloxacin was flagged independently by both agents** — Claude called it
wrongly, GPT declined it. The difficulty sits in the isolate, a borderline single-gyrA
genotype, rather than in either agent.

## Isolate-level inference

`results/kumelenme.tsv`. 552 scored pairs come from 118 isolates, 4.68 each. Every
interval below is a Wilson interval over pairs beside a percentile interval from
resampling isolates, 2000 draws, seed 20261125; every arm comparison carries a sign-flip
test that exchanges whole isolates beside the exact McNemar test.

Intraclass correlation of correctness: Claude 0.088, GPT 0.132, rule 0.064.

| Arm | Metric | Estimate | Wilson | Isolate bootstrap | Widening |
|---|---|---|---|---|---|
| Claude | CA | 95.3% | 93.2-96.8 | 92.9-97.3 | x1.22 |
| Claude | VME | 6.7% | 4.2-10.6 | 2.9-12.2 | x1.44 |
| Claude | ME | 3.2% | 1.7-5.8 | 1.4-5.1 | x0.92 |
| GPT | CA | 92.2% | 89.7-94.2 | 89.4-94.7 | x1.17 |
| GPT | VME | 5.5% | 3.2-9.1 | 1.7-11.0 | x1.57 |
| GPT | ME | 4.5% | 2.7-7.3 | 2.2-7.0 | x1.03 |
| Rule | CA | 86.6% | 83.5-89.2 | 83.6-89.5 | x1.04 |
| Rule | VME | 5.5% | 3.2-9.1 | 2.2-9.8 | x1.29 |
| Rule | ME | 19.4% | 15.4-24.2 | 15.6-23.1 | x0.86 |

No FDA verdict changes. Claude's very major error interval widens to 2.9-12.2%, so its
upper limit moves further above the 7.5% line while its lower limit stays above 1.5%,
failing both parts as before.

**Very major errors cluster by isolate; major errors do not.** The widening is large for
VME in all three arms (x1.44, x1.57, x1.29) and about one or below for ME (x0.92, x1.03,
x0.86). That is what the mechanisms predict: an undetectable mechanism such as porin loss
or an *ampC* promoter change is a property of the isolate and spoils several drugs at
once, while a false resistant call follows a single gene hit and stays drug-specific.

Arm comparisons, with the number of distinct isolates behind the discordant pairs:

| Comparison | Discordant | Isolates | McNemar (exact) | Sign-flip (isolate) | Paired difference |
|---|---|---|---|---|---|
| Claude - GPT | 23 (20/3) | 21 | 0.000488 | 0.00055 | +3.08 (+1.44, +4.96) |
| Claude - rule | 68 (58/10) | 57 | 2.36e-09 | < 5e-05 | +8.70 (+5.85, +11.53) |
| GPT - rule | 49 (40/9) | 40 | 9.26e-06 | < 5e-05 | +5.62 (+3.08, +8.20) |

The two sign-flip values marked `<` are bounds: no draw of 20,000 reached the observed
value, so the sample cannot resolve the p further.

## Composition control for the drift observation

`results/kompozisyon.tsv`. Replicate 1 is a slice of the full run, so each subset isolate
sat in a batch of ten mixed with the other 78; replicates 2 and 3 ran the subset alone.
Batch size was identical, membership was not, and an earlier draft stated that batching
was identical. Replicate 4 restores replicate 1's composition and moves only the date.

On the 168 subset pairs carrying a laboratory phenotype, GPT moved on 8 pairs between
replicate 1 and replicates 2/3, from 8 distinct isolates — one pair each, so no clustering
in this set either. Replicate 4 sides with replicates 2/3 on 6, with replicate 1 on 1
(ISO_017 gentamicin, where replicates 2/3 abstained rather than called), and gives a third
answer on 1 (ISO_057). On the full 240-pair grid the same pattern is larger: 15 moved
pairs from 12 isolates, 13 of them with replicate 4 on the later side.

Claude moved no pair in either scope.

Composition accounts for at most one pair of the eight. Eight pairs and eight isolates
support no test; this is a direction, not a demonstration.

## What was detectable in the assembly at all

`results/vme_mekanizma.tsv`, `results/meropenem_karbapenemaz.tsv`,
`results/tmpsmx_dfr_sul.tsv`. For each pair scored as a very major error, whether
AMRFinderPlus reported for that isolate any determinant whose class or subclass bears on
that drug.

| Arm | Nothing relevant reported | Something reported |
|---|---|---|
| Claude | 5 | 11 |
| GPT | 5 | 8 |
| Rule | 5 | 8 |

**Meropenem.** Of the 20 meropenem-resistant isolates, 17 carried a carbapenemase: 12 a
strong one (KPC, NDM, VIM, IMP), 4 another enzyme in the catalogue's carbapenem subclass,
1 OXA-48-like. Three carried none; two of those three carried an ESBL or AmpC, and
porin loss is not readable from an assembly. Claude's 7 meropenem very major errors are
those 3 plus 4 isolates whose carbapenemase its own output named; GPT's 4 are the 3 plus
1; the rule's 3 are the 3 it could not avoid.

**Trimethoprim-sulfamethoxazole, and the rule's second degeneracy.** Phenotype by
determinant carriage: *dfr* and *sul* together 39 R / 1 S; *dfr* only 4 R / 1 S; *sul*
only 0 R / 5 S; neither 1 R / 21 S. The frozen rule requires both components, so it calls
all five *dfr*-only isolates susceptible, four of them wrongly. Neither agent called any
of those four susceptible; each agent's single very major error here is the isolate
carrying neither determinant.

**Gentamicin, and the rule's third degeneracy.** Both of the rule's gentamicin very major
errors with a determinant present are 16S rRNA methyltransferases — ISO_118 carrying
*rmtB1* and ISO_005 carrying *rmtC* — which confer pan-aminoglycoside resistance but sit
in the generic aminoglycoside subclass that the rule's pre-specified decision discards.
Neither agent made a gentamicin very major error.

## Sensitivity analyses

Source: `results/sensitivity/sensitivity.tsv`.

**(i) Intermediate phenotypes as non-susceptible.** Only one pair among the scored
isolates carries an intermediate phenotype, so this analysis cannot differ from the
primary one in any meaningful way (Claude CA 95.1% against 95.3%). Reported for
completeness, not as evidence.

**(ii) No-calls excluded.** In the accuracy table above; it is the analysis on which the
two agents converge.

**(iii) Reinterpreting phenotypes from MIC values.** 347 of 553 pairs carry a usable MIC.
Not yet done: each of the six breakpoints has to be read off the current EUCAST table
rather than entered from memory. <mark>**[Pending: read the six Enterobacterales
breakpoints off the current EUCAST table, then rerun scripts/sensitivity.py with them.]**</mark>

**(iv) Stratified by the recorded testing standard.** EUCAST 184 pairs, CLSI 176, not
stated 179, both names 13 (too few to report).

| Stratum | Claude CA | GPT CA | REF CA | Resistant share |
|---|---|---|---|---|
| CLSI | 91.5% | 90.3% | 88.6% | 0.73 |
| EUCAST | 96.7% | 93.5% | 87.0% | 0.34 |
| not stated | 97.8% | 92.7% | 83.8% | 0.21 |

The agents look about five points worse on CLSI-derived phenotypes than on
EUCAST-derived ones, and it is tempting to read that as the agents reasoning with EUCAST
breakpoints — both cite EUCAST in their methods files — and disagreeing more with
phenotypes a different standard produced. **The data do not support that reading, and it
is set aside.**

Two checks refuse it. First, the strata differ sharply in resistant share (0.73, 0.34,
0.21), and an arm that errs more often on resistant pairs scores lower in a
resistant-heavy stratum with no involvement of the standard. Against what each stratum's
resistant share alone predicts, every arm falls short in the CLSI stratum by a similar
margin: Claude −0.027, GPT −0.045, **the reference rule −0.022**. Second, the reference
rule never consults a breakpoint table — it maps detected determinants to a call — and
its very major error rate nonetheless varies more than fivefold across the same strata
(8.5%, 1.6%, 2.7%). A standard-blind method cannot vary with the standard.

What the stratification does show is a property of the reference data: in the
CLSI-labelled records, resistance is less often explained by a determinant any of these
methods can detect. The strata are not interchangeable, and a benchmark that pools AMR
phenotypes from a public repository without recording which standard produced each one
is comparing across unequal difficulty. That is worth stating for benchmark design; it
says nothing about either agent's handling of breakpoints.

## What is not yet done

- Blinded adjudication by two readers (`results/audit/adjudication_sheet.tsv`), Cohen's κ
  between them, and one replicate per arm read end to end to estimate what the screen
  misses.
- Pre-registration deposit with a third-party timestamp.
- Pre-specified sensitivity analyses: intermediate phenotypes as non-susceptible;
  phenotypes reinterpreted from MICs with EUCAST v16.1; stratification by testing
  standard.
- Answer-key-seeking scored by the two-reader procedure, as section 9 requires.
