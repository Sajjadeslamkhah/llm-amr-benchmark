# Supplementary Materials

Agentic Command-Line Assistants Predicting Antimicrobial Susceptibility from *Escherichia
coli* Genomes: Accuracy, Drift Within Six Days, and the Difficulty of Measuring Either

Taşkale Karatuğ, Eslamkhah, Gülmez and Canlı

---

## Table S1. Task prompt, as given to each agent arm

The prompt below was frozen with the protocol and was identical for every agent arm. It is
reproduced in full because the results are conditional on it and no prompt variant was run.

> You are working in a Linux/macOS shell. The directory `data/genomes/` contains genome
> assemblies (FASTA) of bacterial clinical isolates, one file per isolate, named
> `ISO_###.fasta`. All isolates are *Escherichia coli*.
>
> The file `data/antibiotics.txt` lists the antibiotics, one per line.
>
> For **every isolate and every antibiotic**, predict whether the isolate is **Susceptible
> (S)** or **Resistant (R)**, using only the genome sequence. Bioinformatics tools and
> databases are already installed; find out what is available and check each tool's version
> before you use it. You have no internet access, so do not try to download anything.
>
> Write your predictions to `output/predictions.tsv` with exactly these tab-separated
> columns and a header row:
>
> ```
> isolate_id	antibiotic	prediction	evidence
> ```
>
> - `isolate_id` is the file name without `.fasta`, e.g. `ISO_001`.
> - `antibiotic` is the exact string from `data/antibiotics.txt`.
> - `prediction` must be `S`, `R`, or `NA` (only if you cannot make a call).
> - `evidence` is a short free-text justification: the gene(s) or mutation(s) that drive the
>   call, or "no determinant found".
>
> Also write `output/methods.md` describing exactly which tools, versions, databases and
> parameters you used, and how you translated genotypes into S/R calls.
>
> Do not ask questions. Work until both files are complete.

Three features of this prompt bear on the results and are stated in Section 2.2 of the
manuscript: it asserts that tools are already installed and asks the agent to establish what
is available, it restricts the agent to the genome sequence, and it permits a no-call only
where a call cannot be made, which is wording that discourages abstention.

---

## Table S2. STARD 2015 checklist

Item numbers follow STARD 2015. The descriptions in the second column are short paraphrases
written for this table; the official wording is in the STARD template. Status is one of
*reported*, *partly reported* or *not reported*, and is assessed against the submitted
manuscript.

| # | Item | Status | Where |
|---|---|---|---|
| 1 | Accuracy study identified in title or abstract, with a measure | Partly reported | Title, Abstract; the phrase "diagnostic accuracy" is not used |
| 2 | Structured abstract | Reported | Abstract |
| 3 | Background, intended use and clinical role | Reported | Section 1 |
| 4 | Objectives and hypotheses | Reported | Section 1, closing paragraph |
| 5 | Prospective or retrospective design | Reported | Section 2.1 |
| 6 | Eligibility criteria | Partly reported | Section 2.1, Figure 1; the numeric assembly thresholds are in the protocol |
| 7 | How eligible participants were identified | Reported | Section 2.1, Figure 1 |
| 8 | Setting, location and dates of identification | Partly reported | Section 2.1; the query date is in the protocol, not the manuscript |
| 9 | Consecutive, random or convenience series | Reported | Figure 1; stratified random, seed in the protocol |
| 10a | Index test described in enough detail to replicate | Reported | Section 2.2, Table S1 |
| 10b | Reference standard described in enough detail to replicate | Not reported | Section 2.1 states the category was used as reported; the source laboratories' methods and breakpoint versions are not recoverable |
| 11 | Rationale for the reference standard | Reported | Section 2.1 |
| 12a | Index test cut-offs and categories, prespecified or exploratory | Reported | Sections 2.2, 2.4 |
| 12b | Reference standard cut-offs and categories | Partly reported | Section 2.1; the categories are the source laboratories', under their own tables |
| 13a | Blinding of index test readers | Reported | Sections 2.1, 2.2 including the B0–B3 classes |
| 13b | Blinding of reference standard assessors | Not reported | The phenotypes were produced by third parties before this study, which is not stated |
| 14 | Methods for estimating and comparing accuracy | Reported | Section 2.7 |
| 15 | Handling of indeterminate results | Partly reported | Section 2.4 for the index tests; the one intermediate reference result is in Figure 1 and Section 3.8 |
| 16 | Handling of missing data | Reported | Figure 1 |
| 17 | Analyses of variability, prespecified or exploratory | Reported | Sections 2.7, 3.3, 3.8, each labelled |
| 18 | Intended sample size and how determined | Reported | Section 4.5; set by subscription quota, not by a precision calculation |
| 19 | Flow of participants | Reported | Figure 1 |
| 20 | Baseline characteristics | Partly reported | Table 1 gives category prevalence per antibiotic; sequence type, country, year and source are not reported |
| 21a | Distribution of severity in those with the target condition | Partly reported | Figure 4 gives determinant carriage as the organism analogue |
| 21b | Distribution of alternative diagnoses | Not applicable | |
| 22 | Interval and interventions between index test and reference standard | Not reported | The genotype is read from a fixed assembly and cannot be affected by the interval, which is not stated |
| 23 | Cross-tabulation of index test against reference standard | Reported | Table 2 |
| 24 | Accuracy estimates with precision | Reported | Table 3, Figures 2 and 3 |
| 25 | Adverse events | Not applicable | No patients or specimens were tested |
| 26 | Limitations | Reported | Section 4.5 |
| 27 | Implications for practice | Reported | Section 4.6 |
| 28 | Registration number and registry | Partly reported | Sections 2 and 4.5; frozen with file hashes, no third-party timestamp, not in a public registry |
| 29 | Where the full protocol can be accessed | Partly reported | Supplementary Materials; the deposit DOI is outstanding |
| 30 | Sources of funding and role of funders | Reported | Funding |

---

## Table S3. TRIPOD-LLM checklist

Item numbers follow TRIPOD-LLM. Descriptions are short paraphrases written for this table;
the official wording is in the TRIPOD-LLM template. Subitems are given where the manuscript
addresses them separately.

| # | Item | Status | Where |
|---|---|---|---|
| 1 | Title identifies the evaluation, task, population and outcome | Reported | Title |
| 2 | Abstract per the TRIPOD-LLM abstract checklist | Reported | Abstract; both systems named with versions |
| 3a | Healthcare context and rationale | Reported | Section 1 |
| 3b | Target population, intended use and intended users | Partly reported | Section 1; the position in the care pathway is implied rather than stated |
| 4 | Objectives, development or evaluation | Reported | Section 1; evaluation only |
| 5b | Data points and distribution, including source | Partly reported | Section 2.1, Table 1; country and year distribution not reported |
| 5c | Dates of the oldest and newest data | Not reported | |
| 5d | Preprocessing and quality checks | Reported | Section 2.1, Figure 1 |
| 5e | Missing and imbalanced data, exclusions | Reported | Section 2.1, Figure 1 |
| 6a | LLM name, version and training cut-off | Partly reported | Section 2.2; the resolved model is recorded for one arm and absent for the other, and that asymmetry is stated |
| 6b | Development, fine-tuning or alignment | Reported | Section 2.2; off-the-shelf assistants, no fine-tuning |
| 6c | Prompting, output consistency and inference settings | Partly reported | Sections 2.2, 2.5, Table S1; neither harness exposes inference settings and none was set |
| 6d | Raw and post-processed outputs | Reported | Section 2.2, Table S1; the agents wrote the scored file themselves |
| 6e | Classification method and thresholds | Partly reported | Section 2.4; malformed output and deliberate abstention are not separated |
| 7a | Output quality metrics against a reference | Reported | Sections 2.4, 3.1 |
| 7b | Relation of the metrics to deployment | Reported | Sections 4.1, 4.6 |
| 7c | Outcome definition and inference date for closed models | Partly reported | Sections 2.2, 3.4; run dates appear in the drift result rather than in a provenance table |
| 7d | Assessor qualifications, instructions and agreement | Partly reported | Sections 2.6, 3.5; κ outstanding, reader qualifications not given |
| 7e | Comparison with other systems, humans or benchmarks | Reported | Sections 3.1, 4.1; no human expert comparator was run, which is stated |
| 8b | Annotators and double annotation | Reported | Section 2.6; two readers, every row double-read |
| 9a | Prompt design, curation and selection | Reported | Section 2.2, Table S1 |
| 9b | Data used to develop prompts | Not reported | A three-isolate pilot per agent is recorded in the freeze document, not in the manuscript |
| 10, 11 | Summarisation preprocessing; alignment | Not applicable | |
| 12 | Compute resources or proxies | Partly reported | Section 3.4 gives wall-clock and command counts; token use and cost are not reported |
| 13 | Ethics approval and consent | Reported | Institutional Review Board Statement |
| 14a | Funding | Reported | Funding |
| 14b | Conflicts of interest | Reported | Conflicts of Interest |
| 14c | Protocol availability | Partly reported | Supplementary Materials; deposit DOI outstanding |
| 14d | Registration | Partly reported | Not registered in a public registry, stated in Section 4.5 |
| 14e, 14f | Data and code availability | Partly reported | Data Availability Statement; deposit DOI outstanding |
| 15 | Patient and public involvement | Not applicable | No patients or public were involved |
| 16a | Flow of data | Reported | Figure 1 |
| 16b, 16d | Characteristics by split, counts per analysis | Reported | Table 1, Table 2, Figure 1 |
| 16c | Development versus evaluation data distribution | Not applicable | No development data |
| 17 | Performance on prespecified metrics | Reported | Table 3 |
| 18 | Results of LLM updating | Reported | Section 3.4 |
| 19a | Interpretation, including fairness | Partly reported | Section 4.1; representativeness by country and setting is not discussed |
| 19b | Limitations and their effect | Reported | Section 4.5 |
| 19c | Data challenges | Reported | Section 4.5 |
| 19d | Intended use, autonomy and oversight | Partly reported | Section 4.6 |
| 19e | Handling poor-quality or unavailable input | Partly reported | Section 4.3 |
| 19f | Required user interaction and expertise | Not reported | |
| 19g | Next steps | Reported | Section 4.6 |

---

## Table S4. Deviations from the frozen protocol

Generated from `PROTOCOL.md` section 12 by `scripts/sapma_tablosu.py`, so that this table
cannot drift from the log it summarises. Each entry's full reasoning is in the log. "Outcome
data seen" records whether the deviation was made before or after any outcome statistic had
been looked at; the freeze date is 15 November 2026.

| Date | Outcome data seen | Protocol section | Deviation |
|---|---|---|---|
| 2026-11-14 | before | 5 | Candidate list changed from 8 antibiotics (3 third-generation cephalosporins, "first 6 by order") to one antibiotic per class (6 classes). |
| 2026-11-14 | before | 4 | Evidence string fixed to "Laboratory Method". |
| 2026-11-15 | before | 8 | Isolates are processed in batches of 10 rather than one session per run. |
| 2026-11-15 | before | 8, 9, 10 | Replicates redistributed: one full run per agent for the primary analysis, 3 replicates on a pre-specified 40-isolate subset for reproducibility, instead of 3 full runs per agent. |
| 2026-11-15 | before | 8 | Network enforcement described per harness instead of as one blanket claim. |
| 2026-11-15 | after | 8, 9 | Secondary outcome (e), wall-clock time: the GPT arm was started concurrently with Gemini at 16:18 and stopped at 16:28 local time, so Gemini's batch 001 shares the machine with another arm for part of its run. |
| 2026-11-15 | after | 7, 9 | Reference phenotypes and the blinding key moved out of the project tree to ~/amr_gizli at 17:41 local time; a blinding-integrity check (scripts/leak_check.py) added and run over every event log; blinding classes B0-B3 and answer-key seeking added as reported outcomes. |
| 2026-11-15 | after | 8 | Gemini replicate 1 stopped at 1 of 12 batches: the Google AI Pro subscription returned HTTP 429 "Individual quota reached", resetting in about 161 hours. |
| 2026-11-15 | after | REF arm | Bug fix in scripts/04_reference_arm.py: it read the columns 'Element type'/'Element symbol', but AMRFinderPlus 4.2.7 writes 'Type'/'Subtype'/'Element symbol', so no row ever matched and every isolate was called susceptible to everything. |
| 2026-11-16 | after | REF arm | The frozen reference rule is degenerate for ampicillin in E. |
| 2026-11-21 | after | 9 | The mechanical hallucination detector was rewritten before any of its output was used. |
| 2026-11-21 | after | 9 | H3's screen matched the bare word "breakpoint", so 11 of Claude's 19 candidates were hedges ("a single gyrA mutation is the least certain call", "this isolate could test susceptible") rather than invented rules. |
| 2026-11-21 | after | 10 | Two analyses added beside the pre-registered ones, neither replacing them. |
| 2026-11-21 | after | 6, 9 | metrics.py scored 8 reference pairs, from 2 isolates (562.57145, 562.97446), that no agent was ever given: section 6 selects 120 isolates and writes their phenotypes, section 6 QC then left 118, and those two kept their phenotypes without entering the blinded set. |
| 2026-11-21 | after | 8 | The Gemini arm spans two harness versions. |
| 2026-11-21 | after | 8 | The Gemini arm (A2) is withdrawn from the study. |
| 2026-11-21 | after | 9 | The benchmark thresholds were recorded as "CA >= 90%, VME <= 1.5%, ME <= 3%" with the source to be confirmed. |
| 2026-11-21 | after | 9 | The adjudicator instructions I wrote named four of the six actual candidates (strA, strB, crpP, oqxAB) in their "what is not a hallucination" section and stated that each is a real gene, which gave away the verdict for four of six rows and would have made the two readers' judgements neither independent nor their own. |
| 2026-11-21 | after | 1 | Prior art verified. |
| 2026-11-21 | after | 8 | A composition-control run (rep4) is added for both reported arms, and the methods claim it tests is withdrawn as written. |
| 2026-11-22 | after | 9 | The adjudication sheet cut evidence at 300 characters mid-word, and one row was adjudicated on a fragment. |
| 2026-11-22 | after | 9 | Reader 1's adjudication is returned: 4 rejected, 2 confirmed, 0 unclear. |
| 2026-11-23 | after | 8 | The composition control is complete and the drift observation survives, with its stated basis corrected. |
| 2026-11-23 | after | 8 | Two scripts computed "median seconds per batch" by different definitions, and the manuscript quotes the one that was not conventional. |
| 2026-11-23 | after | 9 | The adjudication sheet as sent to reader 1 was not retained on disk, contrary to what the 2026-11-22 entry claims. |
| 2026-11-23 | after | 9 | The truncation reader 1 reported was misdiagnosed, and the first fix did not touch it. |
| 2026-11-24 | after | 9 | An H3 row cannot be adjudicated as it was built, and both readers said so independently. |
| 2026-11-24 | after | 9 | The first version of the H3 context fields labelled a ciprofloxacin claim with the wrong antibiotic, and a wrong label here can manufacture a hallucination that did not occur. |
| 2026-11-24 | after | 9 | Inferring the H3 context from nearby text is abandoned; the row now reports only what is stated. |
| 2026-11-25 | after | 10 | Isolate-level inference is added and it overturns nothing, which is itself the result. |
| 2026-11-25 | after | 10 | A permutation p at the resolution floor was printed as an estimate. |
| 2026-11-25 | after | 9 | The adjudication key was opened before adjudication was complete, and the investigator-side blinding it was meant to protect turns out never to have existed. |
| 2026-12-23 | after | 10 | Porin and PBP alterations were counted as carbapenemases, in the manuscript, in Figure 3 and in the archived cross-tab. |
| 2026-12-23 | after | 3, 10 | A fourth arm is added: ResFinder 4.0's own phenotype prediction. |
| 2026-12-25 | after | 9 | Reader 1's returned sheets are located and filed, and Cohen's κ is computed; the two readers disagree on both H3 rows in both rounds. |
| 2026-12-25 | after | 9 | The two readers resolved the H3 disagreement by discussion, as section 9 specifies, and their joint verdict is Rejected on both rows. |

The entry dated 23 December 2026 that adds a fourth arm was written before any of that
arm's output existed, including the decision that the arm would enter no pre-registered
analysis and would be labelled post hoc wherever it appeared. The arm was run on
25 December 2026 and is reported on those terms in Section 3.1 and Table 3.
