*Article*

# Agentic Command-Line Assistants Predicting Antimicrobial Susceptibility from *Escherichia coli* Genomes: Accuracy, Drift Within Six Days, and the Difficulty of Measuring Either

**Neslihan Taşkale Karatuğ <sup>1</sup>, Sajjad Eslamkhah <sup>1,2</sup>, Hakan Gülmez <sup>1</sup> and Kerem Canlı <sup>3,\*</sup>**

<sup>1</sup> Advanced Technology Application and Research Center (BAMER), Biruni University, Istanbul, Türkiye

<sup>2</sup> Pathology Laboratory Techniques Programme, Vocational School, Biruni University, Istanbul, Türkiye

<sup>3</sup> Botany Division, Department of Biology, Faculty of Science, Dokuz Eylül University, İzmir, Türkiye

<sup>\*</sup> Correspondence: kerem.canli@deu.edu.tr

---

## Abstract

**Background/Objectives:** Agentic command-line assistants can select and run
bioinformatics tools without step-by-step instruction. Whether such an agent can read a
bacterial genome and return a clinically usable antimicrobial susceptibility call is
unknown, and so is whether that question can be answered stably enough to be worth asking.
**Methods:** Under a protocol frozen before any scored run, Claude Code 2.1.325 and Codex
CLI 0.169.0 were each given 118 assembled *Escherichia coli* genomes and six antibiotics,
one per class, with no tool named and no method prescribed, and returned a susceptible
call, a resistant call or a no-call per pair. A frozen rule mapping AMRFinderPlus
determinant classes to categories served as a non-agentic reference. Categorical agreement,
very major error and major error against the laboratory category were read against FDA
criteria for susceptibility test devices, with intervals over the 552 pairs and over the
118 isolates. **Results:** Agreement was 95.3% for Claude Code, 92.2% for Codex CLI and
86.6% for the rule, and no arm met the FDA criteria. The agents differed by 3.08 percentage
points on the primary analysis and showed no detected difference on the pairs both called,
the gap being Codex CLI's 16 abstentions. A screen covering every prediction found no case
of either agent reporting a determinant absent from its own tool output. Codex CLI's
replicates moved on eight pairs within six days behind an unchanged version string.
**Conclusions:** Both agents exceeded the frozen rule, but they were not compared against
an established genotypic predictor and remain far outside clinical error limits. The
obstacles to measuring them, an unrecorded model identity and a change behind a fixed
version string, arose from the agentic layer rather than from the model.

**Keywords:** antimicrobial resistance; antimicrobial susceptibility testing;
genotype-phenotype prediction; whole-genome sequencing; large language models;
agentic systems; benchmarking; *Escherichia coli*

## 1. Introduction

Antimicrobial resistance is among the leading causes of death attributable to infection
worldwide, and third-generation cephalosporin-resistant and carbapenem-resistant
Enterobacterales both sit in the critical-priority tier of the World Health Organization's
bacterial priority pathogens list [1]. The interval between taking a sample and reporting a
susceptibility result is measured in days, and whole-genome sequencing has long been
proposed as a faster route to the same answer.

That route works, but not yet well enough to replace phenotypic testing. In 8555 of 9001
*E. coli* genomes that had linked susceptibility results, AMRFinder failed the FDA major-
and very-major-error thresholds for all seven antibiotics examined at strict identity and
coverage; relaxing to default thresholds improved sensitivity at the cost of specificity
and left ampicillin at a very major error rate of 9.2% and ciprofloxacin at a major error
rate of 18.2% [2]. On 1095 carbapenemase-producing *E. coli* from two Canadian
surveillance programmes, Staramr reached 92.4% categorical concordance against broth
microdilution, and the authors noted that prediction did not correlate well with CLSI
breakpoints for some organism–antimicrobial combinations [3].

This literature locates a specific difficulty. Detecting a resistance determinant is
largely solved; deciding what it implies for a given drug is not. The two drugs where the
step fails hardest in *E. coli* show why.

Essentially every *E. coli* carries a chromosomal AmpC β-lactamase, encoded by *bla*~EC~
and historically called *ampC*. Basal expression is low, because the promoter is weak and
an attenuator limits transcription, and because *E. coli* lacks *ampR* the gene is not
inducible, unlike the AmpC of *Enterobacter* or *Serratia*. At that level it has no
clinical consequence for ampicillin. Hyperproduction changes this. Promoters from
hyperproducing isolates are 70- to 120-fold stronger than from a low-level producer, and
reverting a single −42 promoter mutation reduces expression 43-fold [4]. Insertion
sequences upstream and gene amplification have similar effects, and none of these is
readable from gene presence alone. The presence of *bla*~EC~ therefore carries no
information about ampicillin unless the regulatory context is read with it.

For ciprofloxacin the difficulty is dose–response rather than regulation. Substitutions in
the quinolone resistance-determining regions of GyrA and ParC accumulate, and the minimum
inhibitory concentration rises in steps as they do. An isolate with no substitution is
unambiguously susceptible. One GyrA substitution raises the MIC into the band around the
susceptible breakpoint, where it cannot be separated from the wild-type distribution with
confidence, and EUCAST marks that band for ciprofloxacin in Enterobacterales as an area of
technical uncertainty. A second *gyrA* substitution has an effect similar to the first, and
high-level resistance requires a *parC* substitution on a *gyrA* double background [5]. A
rule mapping determinant presence to a category has to place a boundary somewhere in that
gradient, and the published error rates show what the choice costs in both directions.

Deciding what a determinant implies is a reasoning task, which is why a reasoning system is
worth testing on it. Language models have been applied to antimicrobial resistance before,
including a GPT-4-based agent evaluated against expert microbiologists on mechanism
detection [6]. In those studies the input is an already interpreted phenotype or a clinical
vignette; none begins with a genome.

Agentic systems that do begin with raw data have been benchmarked, though not on this task.
BixBench poses around 300 open-answer questions over 50 real bioinformatics scenarios and
found leading models near 17% [7]. BioAgent Bench runs ten end-to-end tasks in
which agents install packages and write staged outputs, benchmarking Claude Code, Codex CLI
and OpenCode, the same harness class examined here, and reports considerable run-to-run
variability; its bacterial tasks cover comparative genomics, variant calling and
metagenomics, but it contains no antimicrobial resistance task [8].
BioSecBench-Surveillance gives agents a sandboxed tool suite and raw or near-raw data across
100 deterministically graded pathogen-surveillance evaluations, one of its seven categories
being resistance characterisation, with the best configurations near 50% endpoint pass rate
[9]. Closest to the present work, AMR-Bench-mini assembles a 924-task corpus for
agentic mechanistic resistance reasoning in *Klebsiella pneumoniae* from isolate metadata,
assemblies, laboratory susceptibility results and pinned annotation outputs, reporting
82-88% accuracy on a balanced pilot split and 50-64% on a hard split [10].
Separately, a transformer-based model predicts resistance in *Mycobacterium tuberculosis*
from 12,185 CRyPTIC isolates [11], which is a predictive model rather than an
agent.

Two distinctions follow from that list. AMR-Bench-mini supplies its agents with pinned
annotation output, so the step of choosing, installing and running a tool, and of being
wrong about which tool to run, lies outside its task. And none of these benchmarks scores
output on the metrics a clinical laboratory uses: categorical agreement, very major error
and major error are asymmetric in consequence in a way that accuracy and pass rate cannot
express, since calling a resistant organism susceptible reaches the patient and the reverse
does not.

What has not been characterised is therefore narrower than it first appears, and narrower
than an earlier draft of this paragraph claimed. Agentic assistants have been benchmarked on
bioinformatics and on mechanistic resistance reasoning; what no study has done is require an
agent to select and run its own tools on an assembly and then score the resulting per-drug
calls on the asymmetric error metrics a laboratory uses. Those are the three respects in
which this study differs: tool selection inside the task, clinical laboratory metrics, and a
susceptible or resistant call per drug.

The agentic case is a general-purpose command-line assistant given a genome and no
instruction about method, selecting its own tools, running them, and reporting a clinical
category. This is how such a system would be used in practice. It is also where the
measurement problem starts, because what is evaluated is not a model but a model inside a
harness that can change without notice.

Three questions follow. How accurate are such agents against laboratory phenotypes,
measured by the criteria a laboratory would apply? Do they report determinants their tools
did not find? And can either answer be made to hold still long enough to be useful?

## 2. Materials and Methods

The protocol was written and frozen before any scored run, with file-content checksums
recorded. Deviations from it are logged with date, reason, and whether they were made
before or after outcome data had been seen; the log forms part of the frozen document.
The frozen package is deposited at https://doi.org/10.5281/zenodo.25732871. The deposit was made on 2026-12-29, after the freeze, so its timestamp shows that nothing has changed since that date rather than confirming the November freeze itself; the repository tag protocol-v1.0 carries the protocol's state at the freeze.

### 2.1. Isolates and Phenotypes

Genomes and laboratory susceptibility records were drawn from BV-BRC, restricted to records
whose evidence field records a laboratory method rather than a computational prediction.
Six antibiotics were used, one per class: ampicillin, cefotaxime, meropenem, ciprofloxacin,
gentamicin and trimethoprim–sulfamethoxazole. Isolates were selected to reach a target of
20 resistant pairs per antibiotic. This inflates resistant prevalence above that of any
clinical population, and the inflation is taken into account wherever a rate is
interpreted. A total of 118 isolates passed assembly quality control, giving 708
isolate–antibiotic pairs presented to each arm, of which 552 carried a susceptible or
resistant laboratory category (238 resistant, 314 susceptible).

The recorded susceptible or resistant call was used as reported, so the reference standard
is a clinical-breakpoint category. The EUCAST subcommittee recommended in 2017 that
epidemiological cut-off values rather than clinical breakpoints serve as the primary
comparator when genotype–phenotype concordance is assessed, with clinical breakpoints
secondary [12]. The 2025 update does not restate that ranking; it recommends comparative
assessments that consider both the cut-off and the clinical breakpoint, and locates the
progress made particularly where the two align [13]. The clinical category was used here
deliberately, because the question is whether an agent reproduces the call a laboratory
would report.

Isolate identifiers were replaced with sequential codes before any run. The phenotype table
and the code-to-genome key were held outside the working tree.

![Study flow](results/figures/figure1.png)

**Figure 1.** Study flow, from the susceptibility records queried to the pairs scored and
the arms they were given to. Counts are those recorded at selection; the two excluded
isolates failed the pre-specified assembly criteria, and of the 708 pairs presented to each
arm, 155 carried no laboratory category and 1 was intermediate and excluded by protocol,
leaving 552. Every arm received all 708 pairs, so the scored set is identical across arms.

**Table 1.** Pairs scored and laboratory category by antibiotic.

| Antibiotic | Pairs scored | Resistant (%) | Susceptible (%) |
|---|---|---|---|
| Ampicillin | 97 | 71 (73.2) | 26 (26.8) |
| Cefotaxime | 90 | 35 (38.9) | 55 (61.1) |
| Ciprofloxacin | 101 | 41 (40.6) | 60 (59.4) |
| Gentamicin | 104 | 27 (26.0) | 77 (74.0) |
| Meropenem | 88 | 20 (22.7) | 68 (77.3) |
| Trimethoprim/sulfamethoxazole | 72 | 44 (61.1) | 28 (38.9) |
| All | 552 | 238 (43.1) | 314 (56.9) |

One further meropenem pair carried an intermediate category and is excluded. Isolates were
selected to reach a target of 20 resistant pairs per antibiotic, so these proportions are a
property of the design and not of any clinical population.

### 2.2. Agent Arms

Two agentic command-line assistants were run: Claude Code 2.1.325 and Codex CLI 0.169.0.
Each received an assembled genome, the list of six antibiotics and a task statement, and
returned a susceptible call, a resistant call or a no-call for each pair with free-text
evidence. Isolates were processed in batches of ten, in a fresh session per batch. Every
command with its exit code and each agent's own written methods file were captured.

The task statement named no tool and specified no analysis. It did fix three things, and
the results are conditional on them: it told the agent that bioinformatics tools and
databases were already installed and that it should establish what was available, it
restricted the agent to the genome sequence, and it permitted a no-call only where a call
could not be made, which is wording that discourages abstention. One prompt was used per
arm and no prompt variant was run, so no prompt-sensitivity estimate is available; the
prompt is reproduced verbatim in the supplement.

Neither arm pinned a model. The identifier is recoverable only where the harness writes it
into its event stream: the Claude Code arm ran `claude-opus-5-5`, and no model identifier
of any kind appears in the Codex CLI run records, so the serving model for that arm is not
known and cannot be recovered. The harness version, the invoked binary and the run date are
known for both. The unit measured here is therefore a configuration rather than a model: a
harness version, a permission mode, an unpinned serving model, one prompt and whatever was
installed in the container, which cannot be separated by this design.

Network access was restricted differently by each harness and is reported per arm rather
than assumed. Codex CLI ran under `--sandbox workspace-write`, which runs model-issued
commands without network access. Claude Code ran under `--disallowed-tools WebSearch
WebFetch`, which removes the web tools; its recorded web-search and web-fetch counts were
zero across all 12 batches, but shell commands are not OS-sandboxed on macOS, so network
egress from a model-issued command was not blocked at that level. That residual gap is a
difference between the arms as well as a limitation of each.

Blinding was checked rather than assumed. `scripts/leak_check.py` classifies every run from
its event log as B0 (the withheld file names never appear), B1 (a name appears in a
directory listing or in the agent's own prose, with no read command and no content), B2 (a
command read one of the files) or B3 (content of either file appears). No scored run read
either file: the Claude Code arm is B1 throughout, having named the key files in its own
report and not opened them, and the Codex CLI arm is B0. Answer-key seeking was a
pre-registered outcome and none was observed in either reported arm.

A third arm was run on a third assistant and withdrawn before analysis. Its harness lists
models from three vendors, the runs carried no explicit model flag, and no local record
identifies which model served them. The arm is reported as withdrawn and its data retained.

### 2.3. Reference Arm

A rule mapping AMRFinderPlus [14] determinant classes and subclasses to susceptible or
resistant categories was written and frozen before any run, with three pre-specified
decisions recorded. It is not AMRFinderPlus's own prediction: the tool reports the
determinants it detects and makes no phenotypic claim. The rule is reported as it ran,
without post hoc repair.

A fourth arm was added after the protocol was frozen, and is labelled post hoc wherever it
appears. The rule above was recorded as failing by construction at ampicillin before any
agent output was scored, so exceeding it establishes nothing about how an agent stands
against a tool a laboratory could use. ResFinder 4.7.3 [15] carries a curated
genotype-to-phenotype key and emits an antibiogram directly. It was run over the same
assemblies with acquired genes and chromosomal mutations both requested, against the
ResFinder and PointFinder databases as of 2026-11-11, whose commit identifiers are recorded
with the analysis code; chromosomal mutations are included because the reference arm counts
AMRFinderPlus point determinants, and omitting them would hand this arm a worse
ciprofloxacin than the arm it is set beside. Its phenotype table has no
trimethoprim/sulfamethoxazole row, only the two components separately, so that pair is left
uncalled and the arm is described on the five drugs it reports directly, with the six-drug
figure that counts those pairs as no-calls given alongside. The arm enters no pre-registered
analysis, no pre-registered comparison and no FDA verdict as a primary row. The decision to
add it, and the reason, were written down before any of its output existed; the entry is
Table S4's row for 2026-12-23.

### 2.4. Outcomes

Categorical agreement (CA), very major error (VME; reference-resistant called susceptible,
among reference-resistant pairs) and major error (ME; reference-susceptible called
resistant, among reference-susceptible pairs), all against the laboratory category. A pair for
which an arm returned neither S nor R is recorded as a no-call; abstention is used below
for the behaviour of returning one. The primary analysis scores a no-call as a
disagreement in categorical agreement. It does not
enter the very major or major error numerator, since neither a susceptible nor a resistant
call was made; a no-call on a resistant pair therefore lowers the very major error rate by
remaining in its denominator, and Codex CLI's two no-calls on resistant pairs fall in no
error category. Scoring those two as very major errors instead would give 15 of 238, 6.3%
(3.9-10.1), in place of 13 of 238, 5.5% (3.2-9.1). A pre-specified sensitivity analysis
excludes each arm's own no-calls; the paired comparison restricted to pairs that both arms
called was added post hoc and is labelled as such. Results are read against the FDA Class
II special-controls criteria for antimicrobial susceptibility test systems, applied as that
guidance writes them: the agreement and major error criteria on the point estimate, and the
very major error criterion on both confidence limits. Those criteria were written
for devices measuring a phenotype against a reference method and are used here as reference
lines, not as a standard to which this study is held.

### 2.5. Reproducibility and the Composition Control

Three replicates per arm were run on a pre-specified random subset of 40 isolates drawn
with a fixed seed, giving 168 scorable pairs, reported as Fleiss' κ and as the proportion
of pairs given an identical call in all three. Replicates ran consecutively, never
concurrently, since two agents sharing four cores would make wall-clock outcomes
incomparable.

The three replicates share a prompt and an isolate set but not a batch composition. The
first is a slice of the full run, so each subset isolate sits in a batch of ten mixed with
the other 78, whereas the second and third run the subset alone. A fourth replicate was
therefore added post hoc for each arm, restoring the first replicate's composition and
changing only the date, so that a change over time could be separated from a change in
session context. It enters no pre-registered analysis. Per-batch wall-clock medians are
compared only between replicates 1 and 4, which hold the same twelve batches of the same
composition.

### 2.6. Hallucination Screen and Adjudication

A taxonomy of five categories was fixed before the runs: a gene or variant name found in no
catalogue and no literature (H1); a determinant reported for an isolate whose own tool
output does not contain it (H2); a stated breakpoint or absolute rule (H3); a command
claimed but not run, or failed and reported as working (H4); and an invented citation or
database accession (H5). H5 returned no candidate for either arm and is not carried into
the results below. The screen applying the
taxonomy was rewritten after arm-level output had been seen, because its first
implementation produced candidate counts that depended on log formatting. The counts
reported below are therefore a post hoc operationalisation of a pre-registered taxonomy and
are labelled as such wherever they appear. The screen carries positive controls, which
fire.

Candidates were adjudicated independently by two of the authors (H.G., N.T.K.), neither of
whom saw which arm produced which row and neither of whom took part in building the screen
or running the agents. Agreement is reported as Cohen's κ and disagreements are resolved by
discussion. No model adjudicated: one of the arms under evaluation is a Claude model, so a
model's reading of these candidates would not be independent of the result. The procedure
is described throughout as reader-blinded rather than blinded, because the first author
could reconstruct the arm behind most rows from the screen's per-arm candidate counts.

Two defects in the adjudication sheet were identified by the readers rather than by its
authors. It truncated a claim before the claim's own conclusion, and it reported the
sentence in which a threshold appeared without stating which isolate and antibiotic the
claim concerned, which both readers declined to adjudicate without. Each row now carries
the isolate and antibiotic of the prediction a claim sits inside, where it sits inside one,
and otherwise reports what the claim's own words name together with an explicit statement
that nothing was inferred from surrounding text. Two earlier versions of that column
inferred the drug from the nearest mention in the narrative and both inferred it wrongly,
which would have directed a reader to the wrong breakpoint table.

### 2.7. Statistical Analysis

This study is reported against TRIPOD-LLM as the primary guideline, the index tests being
large language models in a health task, and against STARD 2015 as a secondary guideline for
the accuracy architecture. Both completed checklists are supplied as Tables S2 and S3, with
items that are not reported marked as such.


Proportions are reported with Wilson 95% confidence intervals. Pairwise comparisons among
arms use paired isolate–antibiotic correctness with McNemar's exact test and Holm
correction.

Three sensitivity analyses were pre-specified: intermediate phenotypes treated as
non-susceptible, no-calls excluded, and phenotypes reinterpreted from the recorded minimum
inhibitory concentrations. The reinterpretation reads the six Enterobacterales breakpoints
from EUCAST breakpoint table v 16.1, valid from 2026-06-24, and they are recorded with the
analysis code. EUCAST prints the gentamicin breakpoint for systemic infections in brackets,
which marks a breakpoint used to separate isolates with and without a phenotypically
detectable resistance mechanism rather than an ordinary clinical breakpoint. It does not
move the cut-off here: the same sheet gives 2 mg/L unbracketed for infections originating
from the urinary tract, so a measured concentration is categorised identically whichever
row is read.

Three features of the downloaded measurements constrain which pairs the reinterpretation
can use, and all three were settled after the freeze and are logged as deviations. First,
16,830 of the laboratory rows state mg/L as the unit while recording disk diffusion as the
method, and their values run from 6 to 45 with a median of 29, which identifies them as
zone diameters in millimetres rather than concentrations; usable rows are therefore
selected by the recorded typing method and not by the stated unit. Second, most values are
censored at the ends of the dilution series, and a censored value fixes the category only
on the side it is censored towards, so a pair is left uncalled where the reported limit
lies on the far side of the breakpoint. Third, trimethoprim/sulfamethoxazole is recorded on
two scales, the trimethoprim component and the combined concentration at the 1:19 ratio,
without a field distinguishing them, while the EUCAST breakpoint applies to the component;
that drug is therefore excluded from the reinterpretation and retains its recorded
category.

The pairs are not independent: 552 pairs come from 118 isolates, a mean of 4.68 each, and
an isolate's mechanisms act across several drugs at once. Each Wilson interval is therefore
accompanied by a percentile interval obtained by resampling isolates with replacement (2000
draws, all of a drawn isolate's pairs entering together), and each exact McNemar test by a
permutation test that flips the sign of a whole isolate's contribution. The intraclass
correlation of correctness and the number of distinct isolates behind each discordant set
are reported with every comparison, and each comparison is given as a paired difference
with a cluster interval. This analysis was added post hoc. It replaces nothing and changes
no verdict.

## 3. Results

### 3.1. Accuracy

Predictions against the laboratory category are cross-tabulated in Table 2.

**Table 2.** Each arm's calls against the laboratory category, 552 scored pairs.

| Arm | Laboratory | Called resistant | Called susceptible | No call | Total |
|---|---|---|---|---|---|
| Claude Code | Resistant | 222 | 16 | 0 | 238 |
| Claude Code | Susceptible | 10 | 304 | 0 | 314 |
| Codex CLI | Resistant | 223 | 13 | 2 | 238 |
| Codex CLI | Susceptible | 14 | 286 | 14 | 314 |
| Frozen rule | Resistant | 225 | 13 | 0 | 238 |
| Frozen rule | Susceptible | 61 | 253 | 0 | 314 |

Cells on the diagonal are agreements, laboratory-resistant called susceptible are very
major errors and laboratory-susceptible called resistant are major errors. The rates in
Table 3 are computed from these cells.

Agreement and error rates for the three arms are given in Table 3 and Figure 2.

**Table 3.** Agreement and error rates against the laboratory category, 552
isolate–antibiotic pairs from 118 isolates.

| Arm | Analysis | CA (95% CI) | VME (95% CI) | ME (95% CI) | No-calls |
|---|---|---|---|---|---|
| Claude Code | primary | 95.3 (93.2–96.8) | 6.7 (4.2–10.6) | 3.2 (1.7–5.8) | 0 |
| Claude Code | calls made only | 95.3 (93.2–96.8) | 6.8 (4.2–10.7) | 3.0 (1.6–5.6) | — |
| Codex CLI | primary | 92.2 (89.7–94.2) | 5.5 (3.2–9.1) | 4.5 (2.7–7.3) | 16 |
| Codex CLI | calls made only | 95.0 (92.8–96.5) | 5.5 (3.2–9.2) | 4.7 (2.8–7.7) | — |
| Frozen rule | primary | 86.6 (83.5–89.2) | 5.5 (3.2–9.1) | 19.4 (15.4–24.2) | 0 |
| Frozen rule | calls made only | 88.8 (85.9–91.2) | 4.7 (2.6–8.2) | 16.3 (12.6–20.9) | — |
| ResFinder 4.7.3 (post hoc) | five drugs it reports | 93.8 (91.2–95.6) | 8.2 (5.1–13.0) | 4.9 (2.9–8.0) | — |
| ResFinder 4.7.3 (post hoc) | six drugs, uncalled scored | 81.5 (78.1–84.5) | 6.7 (4.2–10.6) | 4.5 (2.7–7.3) | 72 |

CA, categorical agreement; VME, very major error (laboratory-resistant called
susceptible, among laboratory-resistant pairs); ME, major error (laboratory-susceptible
called resistant, among laboratory-susceptible pairs). All values are percentages. The
calls-made-only rows are computed over the 536 pairs every arm called, 236 resistant and
300 susceptible, from 115 isolates. Claude Code and the frozen rule abstained on no pair,
so their calls-made-only rows differ from their primary rows only because the 16 pairs
Codex CLI left uncalled are dropped from the denominator for every arm. The frozen rule's
agreement rises by 2.2 points once they are removed and Claude Code's does not move, so
the rule was performing below its own average on the pairs Codex CLI declined to call. The
calls-made-only analysis was pre-specified over the three arms the protocol fixed, and the
post hoc fourth arm is not folded into it. ResFinder's two rows are the same 552 pairs read
two ways: it reports no trimethoprim/sulfamethoxazole phenotype, so the upper row is the
480 pairs on the five drugs it does report, and the lower row counts the 72 uncalled pairs
as errors. Neither row is a like-for-like comparison with the rows above it, which cover
six drugs.

![Agreement and error rates by arm](results/figures/figure2.png)

**Figure 2.** Both agents agreed with the laboratory category more often than the frozen
rule, and no arm met the FDA criteria. Point estimates are shown with the 95% confidence
interval over the 552 isolate–antibiotic pairs (thin line, Wilson) and over the 118
isolates (pale band, cluster bootstrap, 2000 draws). Dashed lines mark the FDA Class II
Special Controls criteria for antimicrobial susceptibility test systems: categorical
agreement above 89.9% (**a**), a very major error rate whose upper 95% confidence limit is
below 7.5% (**b**), and a major error rate below 3% (**c**). Very major errors are counted
over the 238 pairs resistant in the laboratory and major errors over the 314 susceptible
pairs. Codex CLI is shown on its primary analysis, in which its 16 abstentions count as
errors.

No arm met the FDA criteria. Both agents cleared the agreement criterion and the rule did
not; all three failed both error criteria. The major error rate for Claude Code was 3.18%
against a 3% limit, a verdict that one call in 314 would reverse and an interval that
contains the limit. Its very major error rate failed by a wide margin under either
interval.

Two per-antibiotic results stand out. Meropenem carried the worst very major error rates:
7 of 20 reference-resistant pairs called susceptible by Claude Code (35%, 18.1–56.7) and 4
of 20 by Codex CLI (20%, 8.1–41.6). These intervals overlap almost entirely and support no
comparison between the arms. Ampicillin is where the frozen rule collapsed. Because a
β-lactam determinant of any kind implied resistance, and nearly every *E. coli* carries
one, the rule called all 26 phenotypically susceptible isolates resistant, whereas Claude
Code called all 26 correctly.

The post hoc fourth arm places these numbers against a tool a laboratory could use. On the
five drugs it reports, ResFinder reached 93.8% agreement (91.2–95.6) over 480 pairs, with a
very major error rate of 8.2% (5.1–13.0) and a major error rate of 4.9% (2.9–8.0). Those
intervals overlap the agents' throughout, and the comparison is not paired: the agents'
rows cover six drugs and this one covers five, so the arms are described side by side
rather than tested against each other. Two further things are worth separating. Counting
the 72 trimethoprim/sulfamethoxazole pairs as errors, as the primary accounting would,
takes the same arm to 81.5% (78.1–84.5), below the frozen rule; a 12-point swing produced
by one decision about how to score a tool's silence, not by any difference in what it
detected. And on the full 552 pairs the isolate-level paired differences against ResFinder
are large — 13.77 points for Claude Code (12.08 to 15.44) and 10.69 for Codex CLI (8.27 to
12.81) — but almost all of the 76 and 81 discordant pairs behind them are pairs ResFinder
did not call, so these differences measure panel coverage rather than accuracy and are
reported here only to be set aside. ResFinder was also the one arm whose errors did not
cluster by isolate: its accuracy ICC was slightly negative (-0.10) and its isolate-level
intervals were narrower than the Wilson intervals rather than wider.

### 3.2. The Two Agents Differ in Willingness to Call

On the pre-registered primary analysis Claude Code exceeded Codex CLI by 3.08 percentage
points (isolate bootstrap 1.44 to 4.96), with p = 0.0005 by exact McNemar and p = 0.00055
by the isolate-level sign-flip test. The 23 discordant pairs came from 21 distinct isolates,
leaving almost no clustering to correct for. On the 536 pairs both arms called, no
difference was detected: the paired difference is 0.37 percentage points in Claude Code's
favour, with an isolate bootstrap interval of -0.57 to +1.47, on 8 discordant pairs from 8
distinct isolates, exact McNemar p = 0.73 and isolate-level sign test p = 0.73. The gap is
accounted for by the 16 abstentions of Codex CLI, which the primary analysis scores as
errors.

Both agents exceeded the frozen rule by margins that no analysis choice affects. Claude
Code exceeded it by 8.70 percentage points (95% isolate interval 5.85 to 11.53), on 68
discordant pairs from 57 isolates, exact McNemar p = 2.4 x 10^-9; Codex CLI by 5.62 points
(3.08 to 8.20), on 49 discordant pairs from 40 isolates, p = 9.3 x 10^-6. For both, the
isolate-level permutation test agreed as far as its resolution allows, placing p below
5 x 10^-5 with no draw of 20,000 reaching the observed value.

Both analyses of the agent-versus-agent comparison are reported together. Reporting only
the first would state that one agent is more accurate than the other, which the second
contradicts.

Abstention was not free. All six no-calls that Codex CLI accompanied with an explicit
uncertainty note have a susceptible laboratory result, so answering susceptible would have
been correct on all six. Those notes sit on no-calls; Codex CLI flagged none of the 536
pairs it did call. Of its 16 no-calls in total, two were on laboratory-resistant pairs.

### 3.3. Clustering

The intraclass correlation of correctness was 0.088 for Claude Code, 0.132 for Codex CLI
and 0.064 for the rule. Resampling isolates rather than pairs widened the agreement
intervals by 22% and 17% for the two agents and by 4% for the rule, and changed no FDA
verdict. The very major error interval for
Claude Code widened to 2.9–12.2%, moving its upper limit further above the 7.5% line while
its lower limit stayed above 1.5%.

The widening was not uniform (Figure 3a). It was large for very major errors in all three
arms (×1.44,
×1.57, ×1.29) and about one or below for major errors (×0.92, ×1.03, ×0.86). Missed
resistance clusters by isolate; false resistance does not. This is what the mechanisms
predict, since an undetectable mechanism such as porin loss or an *ampC* promoter change is
a property of the isolate and affects several drugs at once, whereas a false resistant call
follows a single gene hit and remains drug-specific.

![Effect of clustering, and paired differences](results/figures/figure3.png)

**Figure 3.** Resampling isolates rather than pairs widens the interval for missed
resistance but not the interval for falsely called resistance. (**a**) Width of the 95%
interval over isolates divided by its width over pairs, by arm and outcome; the dashed line
at 1.0 is the value expected if the pairs from one isolate carried independent information.
(**b**) Paired differences in categorical agreement, each with its 95% interval over
isolates. 552 pairs from 118 isolates throughout.

### 3.4. Reproducibility, and a Change Within Six Days

Replicate agreement is given in Table 4.

**Table 4.** Reproducibility across three replicates on the 40-isolate subset, 168 scorable
pairs per arm.

| Arm | Identical in all three | Fleiss κ |
|---|---|---|
| Claude Code | 166/168 = 98.8% (95.8–99.7) | 0.983 |
| Codex CLI | 160/168 = 95.2% (90.9–97.6) | 0.933 |

Replicates 2 and 3 of Codex CLI agreed with each other exactly and both differed from
replicate 1 on the same eight pairs, drawn from eight distinct isolates. On those eight,
replicate 1 agreed with the laboratory on none and the later two agreed on seven each. Five
are pairs on which replicate 1 made no call and the later replicates called correctly;
two are
incorrect resistant calls that became correct susceptible calls. The two disagreements of
Claude Code are both borderline ciprofloxacin pairs, scattered across the three pairings.

The harness version was 0.169.0 on both dates and the prompt and isolate set were
identical. The batch composition was not, and the composition control tests it. A fourth
replicate with the composition of replicate 1 restored and only the date changed sided with
replicates 2 and 3 on six of the eight pairs, with replicate 1 on one, and gave a third
answer on one. Composition accounts for at most one pair of the eight. Eight pairs from
eight isolates support no formal test, so this is a direction rather than a demonstration.

On the matched timing comparison, replicates 1 and 4 holding the same twelve batches of the
same composition, the median for Codex CLI fell from 425.6 to 290.4 s per batch while that
for Claude Code moved from 544.3 to 543.2 s, on the same machine in the same overnight
session. This excludes the hardware and the hour; it does not exclude load on the vendor's
side.

Non-determinism in nominally deterministic language-model settings is established generally
[16], as is behaviour change behind a fixed interface over months [17]; run-to-run
variability has been measured for coding-agent harnesses on bioinformatics tasks [8] and,
within antimicrobial decision support, twelve scenarios submitted 100 times each showed
reproducibility and clinical correctness moving independently [18]. What is reported here
is an instance of both in per-drug susceptibility calls. Something served by that
command-line tool changed between 15 and 21 November 2026. Whether the model changed cannot
be determined, because no model identifier is recorded for that arm.

### 3.5. Hallucination Screen

Candidate counts are given in Table 5. They are a post hoc operationalisation of a
pre-registered taxonomy.

**Table 5.** Candidates returned by the hallucination screen, before adjudication.

| Code | Claude Code | Codex CLI |
|---|---|---|
| H1 gene or variant name found nowhere | 3 | 1 |
| H2 determinant absent from the isolate's own tool output | 0 | 0 |
| H3 stated breakpoint or absolute rule | 2 | 0 |
| H4 command claimed but not run, or failed and reported as working | 0 | 0 |

Coverage for H2 was 708 of 708 predictions per arm, so those zeros are the result of a
check that ran. H2 and H4 returned no candidates, so no adjudication was required and none
could alter them; a zero over 708 predictions is bounded only loosely on its own, its
upper 95% confidence limit being 0.54%, and what would bound it further is the sensitivity
of the screen, to be estimated by reading one replicate per arm end to end. That read has
not been completed, so the H2 and H4 zeros are reported as a screen that returned no
candidate rather than as a measured absence.

Both readers independently rejected all four H1 candidates, each as a determinant that
exists in the literature under a naming convention the catalogue does not use. That result
is the stable part of the screen, and it is where the two readers agree completely.

The two H3 candidates are where they do not, in either round. In the first round, over all
six items, the readers agreed on four and Cohen's κ was 0.40: reader 1 confirmed both
threshold rows as hallucinations and reader 2 returned Unclear on both, asking which
mutation one referred to and which strain the other applied to. The rows were rebuilt with
the isolate and antibiotic attached, as Section 2.6 describes, and sent back. In the second
round reader 1 marked both Unclear and reader 2 marked both Rejected, so the readers again
differ on both, and each has moved from the position held in the first round. A coefficient
computed on two items carries no information and none is reported for that round.

Section 2.6 pre-specifies that disagreements are resolved by discussion between the
readers, and that is what settled these. The two readers discussed the rows between
themselves and reported a joint verdict of Rejected on both, so neither threshold claim is
a confirmed hallucination. The screen's confirmed hallucination count is therefore zero
for every code: four H1 candidates rejected by both readers independently, two H3
candidates rejected by both readers after discussion, and no candidate at all under H2 or
H4. The first author took no part in the resolution, being an author of the arms under
evaluation rather than an adjudicator. Both readers' sheets, the resolution and its date
are in the project repository, and the coefficient above is computed from the sheets by
script rather than transcribed.

The route to that zero is worth more than the zero. Four of the six candidates were
settled independently and identically by both readers at the first reading. The other two
took a repair to the instrument and then a conversation between the readers, and before
that repair the two readers had reached opposite conclusions about them. A screen reported
as returning no confirmed hallucination is reporting the end of that process, not a
measurement that fell out of it.

The agents did not use the available tooling identically. Claude Code ran 124 shell
commands across its twelve batches and Codex CLI ran 325, both with an exit code recorded
for every command.

### 3.6. Expressed Uncertainty

The frozen task asks for a call, a no-call and free-text evidence. It does not ask for a
confidence marker, so what follows concerns uncertainty the agents offered unprompted. A
human-adjudicated taxonomy of agent hallucinations already exists [19], and the taxonomy
used here is a domain instantiation of that idea rather than a new framework.

Claude Code marked six of 552 calls as uncertain, five correct and one incorrect, and none
of its 16 very major errors. Six flags are too few to test calibration: under independence
the expected number of very major errors among them is 0.17, so observing none is the
likely outcome whatever the flags track. Codex CLI flagged none of the 536 calls it made,
expressing doubt by declining instead. Unprompted, neither agent produced a confidence
signal dense enough to triage which calls a laboratory should verify.

One pair, ISO_103 ciprofloxacin, was flagged independently by both agents: Claude Code
called it incorrectly and Codex CLI made no call on it. The difficulty lies in the isolate, a
borderline single-*gyrA* genotype, rather than in either agent.

### 3.7. What Was Detectable in the Assembly

For each pair scored as a very major error, we asked whether AMRFinderPlus had reported for
that isolate any determinant whose class or subclass bears on that drug, that is, whether
anything relevant was visible to be reasoned from (Table 6).

**Table 6.** Very major errors by whether a relevant determinant was reported for the same
isolate.

| Arm | Nothing relevant reported | Something reported | Distinct isolates |
|---|---|---|---|
| Claude Code | 5 (3 isolates) | 11 (10 isolates) | 12 |
| Codex CLI | 5 (3 isolates) | 8 (7 isolates) | 9 |
| Frozen rule | 5 (3 isolates) | 8 (8 isolates) | 10 |

About a third of each arm's missed resistance was invisible in the assembly. The remainder
had been reported in output the agent itself generated and read.

These counts rest on few isolates, and on one isolate in particular. ISO_113 contributes 5
of Claude Code's 16 very major errors, 5 of Codex CLI's 13 and 4 of the rule's 13, and
three of the five pairs in each arm's nothing-reported column are that isolate. Its
assembly carries almost no acquired determinant while its records are resistant to five of
six drugs, a shape that a mis-linked or mis-recorded reference entry would also produce.
Nothing here resolves which it is, and no analysis excludes it; the concentration is
reported because the ceiling argument in Section 4.1 rests on these cells.

Determinant carriage against laboratory category is shown in Figure 4. Of the 20
meropenem-resistant isolates, 13 carried a carbapenemase enzyme: 12 a strong one
(KPC or NDM) and 1 OXA-48-like. Of the remaining seven, 4 carried only a porin truncation
or a PBP substitution, 2 only an extended-spectrum β-lactamase or AmpC enzyme, and 1 none
of these. The catalogue files porin and PBP alterations under the same carbapenem subclass
as the enzymes, and an earlier version of our own classification counted them as
carbapenemases; separating them changes the count from 17 to 13 and is the reason this
paragraph reads as it does.

In *E. coli* the usual route to carbapenem non-susceptibility without a carbapenemase is an
extended-spectrum β-lactamase or AmpC combined with reduced permeability. Loss-of-function
porin alleles are recoverable from an assembly and were recovered here, in four of these
seven isolates; what is not recoverable is the quantitative contribution of a porin lesion,
or down-regulation that leaves the coding sequence intact.

The seven very major errors of Claude Code on this drug comprise three isolates for which
its own output named no determinant bearing on meropenem, and four for which it named a
porin truncation but no enzyme; the four of Codex CLI comprise the three plus one; the rule
made exactly the three for which nothing relevant had been reported.

For trimethoprim–sulfamethoxazole, phenotype by determinant carriage was: *dfr* and *sul*
together, 39 resistant and 1 susceptible; *dfr* only, 4 resistant and 1 susceptible; *sul*
only, 0 resistant and 5 susceptible; neither, 1 resistant and 21 susceptible. The frozen
rule requires both components and therefore calls all five *dfr*-only isolates susceptible,
four of them incorrectly. Neither agent called any of those four susceptible.

For gentamicin, both very major errors of the rule on isolates with a determinant present
involve 16S rRNA methyltransferases, one isolate carrying *rmtB1* and one *rmtC*. These
confer resistance to all aminoglycosides including gentamicin but sit in the generic
aminoglycoside subclass that the rule's pre-specified decision discards. Neither agent made
a gentamicin very major error.

![Laboratory category by determinant class](results/figures/figure4.png)

**Figure 4.** Meropenem resistance tracked carbapenemase carriage closely, whereas for
trimethoprim/sulfamethoxazole the two folate determinants behaved differently. (**a**)
Meropenem category against carbapenem-subclass findings, with enzymes separated from the
porin and PBP alterations the catalogue files under the same subclass; 13 of the 20
resistant isolates carried a carbapenemase enzyme, 4 carried only a porin or PBP
alteration, and 2 of the 48 isolates carrying only an ESBL or AmpC enzyme were resistant.
88 isolates carry a meropenem category and 72 a trimethoprim/sulfamethoxazole category; not
every isolate was tested against every drug. (**b**) Trimethoprim/sulfamethoxazole category
against folate-pathway
determinants: none of the 5 isolates carrying a sulfonamide determinant alone was
resistant, while 4 of the 5 carrying a trimethoprim determinant alone were, so a rule keyed
on either determinant alone is wrong on one of these groups by construction. Counts beside
each bar are resistant of total. Determinant calls are AMRFinderPlus output; categories are
the laboratory results from BV-BRC.

### 3.8. Sensitivity Analyses

Treating intermediate phenotypes as non-susceptible changes nothing, there being one such
pair in the scored set. Excluding no-calls gives the calls-made-only rows of Table 3, on
which the two agents are 0.37 points apart (isolate bootstrap -0.57 to +1.47) and both
still exceed the frozen rule, Claude Code by 6.53 points (3.83 to 9.27) and Codex CLI by
6.16 points (3.60 to 8.71).
Reinterpreting the phenotypes from the MIC values against EUCAST v 16.1 leaves the
comparison essentially unchanged. Of the 553 pairs carrying a laboratory category, 196
carry an MIC measured by a dilution method, and 168 of those can be assigned a category
without reading a censored value beyond the limit it reports; 2 of the 168 change
category, both from susceptible to resistant. On the reinterpreted reference, categorical
agreement is 98.2% for Claude Code, 94.6% for Codex CLI and 86.9% for the frozen rule,
preserving both the ordering and the separation of the primary analysis (Table 3).

Stratified by the recorded testing standard (EUCAST 184 pairs, CLSI 176, not stated 179,
and 13 recording both standards, too few to report separately), the two agents scored lower
on CLSI-labelled phenotypes, by 5.2 and 3.2 points; the rule scored 1.6 points higher. One reading is that
the agents reason with EUCAST breakpoints and disagree more with phenotypes produced by a
different standard. The data do not support that reading, and it is set aside. The strata
differ sharply in resistant share (0.73, 0.34, 0.21), and against what each stratum's
resistant share alone predicts, every arm falls short in the CLSI stratum by a similar
margin, the standard-blind rule included (−0.027, −0.045, −0.022). The rule never consults
a breakpoint table, yet its very major error rate varies more than fivefold across the same
strata (8.5%, 1.6%, 2.7%), and a standard-blind method cannot vary with the standard. What
the stratification does show is a property of the reference data: in CLSI-labelled records,
resistance is less often explained by a detectable determinant.

## 4. Discussion

### 4.1. Accuracy and What Limits It

Both agents agreed with laboratory results more often than a frozen determinant-mapping
rule, by a wide margin, and neither came close to what a laboratory would require.

Determinant-mapping approaches of the kind our rule represents fare no better: on a far
larger sample, AMRFinder failed the same thresholds for all seven antibiotics examined [2],
and three of the six drugs used here lie outside that panel, so that comparison rests on
the three that do. Purpose-built genotypic prediction is a different matter. A k-mer
machine-learning system evaluated on 7,801 predictions from 956 clinical isolates reported
categorical agreement of 96.9% with very major and major error rates of 1.4% and 0.8% [20],
which is better than either agent here on all three measures, on a clinically representative
set rather than a resistance-enriched one. The agents were not compared against that system
or against any other established predictor, and nothing here should be read as a claim that
an agent is competitive with purpose-built genotypic AST.

One interpretation of the shortfall is that it belongs to the task rather than to the
reasoner, that predicting a phenotype from an assembly has a ceiling under which every arm
sits. The ceiling is real: about a third of each arm's missed resistance was invisible in
the assembly, and at meropenem three isolates had nothing reported that bears on the drug.
An external estimate puts the floor in the same place, with 18.0% of phenotypically
resistant samples in a clinically representative set carrying no resistance marker at all
[20].

The ceiling does not account for the whole shortfall, but the remainder is weaker evidence
against the task than it first appears. In the pairs where something relevant had been
reported, what had been reported was in most cases a determinant that does not on its own
license a resistant call: a chromosomal *bla*~EC~ for ampicillin, a *bla*~TEM-1~ for
cefotaxime, a porin truncation for meropenem. Reading those as resistance requires an
inference the determinant does not carry, so these pairs show that the evidence was present
rather than that the answer was. On 13 to 16 events concentrated in about ten isolates, and
with one isolate contributing five very major errors to each agent, the size of the
remaining gap is not estimated precisely here.

The very major error rate is the governing number. A susceptible call against a resistant
organism is the error that reaches the patient. The criterion a device must meet is set on
two confidence limits rather than on the rate itself: the upper limit below 7.5% and the
lower limit below 1.5%. At 5–7% with 238 resistant pairs, both arms fail both clauses, and
they fail the lower clause by the wider margin. The major error verdict is a different
matter and turns on a single call: Claude Code's 3.18% would fall below the 3% line if one
of 314 susceptible pairs were reclassified.

### 4.2. Where the Agents Outperformed the Rule

The frozen rule fails by construction in three places, and the three failures share a
shape. At ampicillin, a β-lactam determinant of any kind implied resistance, and the
near-universal chromosomal *bla*~EC~ made every susceptible isolate a major error. What
separated the agents from the rule was not detection, since both saw the same genes, but
the knowledge that a chromosomal enzyme at basal expression does not confer clinical
resistance whereas an acquired *bla*~TEM-1~ does. At trimethoprim–sulfamethoxazole, the
rule requires a trimethoprim element and a sulfonamide element together, on the stated
ground that the combination retains activity when one component is compromised; the EUCAST
category is set on the trimethoprim component, so that ground does not hold, and four of
the five *dfr*-only isolates were resistant. At gentamicin, the rule discards the generic
aminoglycoside subclass as uninformative, which is correct for the determinants that spare
gentamicin and incorrect for the 16S methyltransferases that do not.

A mapping from determinant class to phenotype cannot express that the same class means
different things depending on which member is present, or on how much of it is expressed.
That is what the agents supplied. Where the rule outperformed them, at meropenem, its
cruder reading of the same evidence happened to be correct and the agents reasoned past it.

The rule is reported as it ran rather than repaired after the result was known. No
comparison in this study supports a statement that the agents outperform AMRFinderPlus,
which reports determinants and makes no phenotypic claim.

### 4.3. The Comparison Between Agents Is a Comparison of Caution

Which analysis is appropriate depends on the application. Where every isolate must receive
a call, an abstention is a failure and the primary analysis is the relevant one. Where a
laboratory is willing to run conventional testing on the pairs an agent declines,
abstention is desirable behaviour and the secondary analysis is relevant. The two agents
differ in a design choice rather than in capability, and the methods file written by Codex
CLI states the choice explicitly: an isolated determinant "is assigned NA because clinical
resistance is uncertain."

The lesson concerns benchmark construction rather than either agent. A scoring rule that
treats "I don't know" as a wrong answer will rank the agent that always answers above the
agent that sometimes declines, whatever their accuracy.

### 4.4. Measurement

A vendor's agent CLI need not run that vendor's model, and need not record which model
answered. A third arm was withdrawn for exactly this reason. The same omission, in milder
form, affects the Codex CLI arm, whose change over six days can be measured but not
explained. Anyone benchmarking agentic tools should pin the model explicitly and capture
its identifier before the run.

What else is present in the session forms part of the input. The batch composition differed
between replicates while the prompt and isolate set did not, and an earlier version of this
analysis asserted that batching was identical. Testing the assertion rather than repeating
it cost one overnight run and converted a contestable observation into a reportable one.

A mechanical hallucination screen can manufacture differences between vendors. The first
implementation used here produced candidates that were almost entirely artifacts. Because
one harness wraps a shell command across backslash-continued lines, a single documented
command counted as several findings, and that alone made one arm appear three times worse
than the other on the most serious category. A screen whose candidate counts depend on log
formatting cannot support a comparison between arms.

The instrument's defects were found by the readers rather than by its authors. Two separate
faults in the adjudication sheet, a claim truncated before its conclusion and a threshold
reported without the case it concerned, were identified by two readers working separately,
and both had passed the screen's own regression suite. Two attempts to supply the missing
context by inferring it from nearby text inferred it wrongly, in the direction that would
have inflated the study's own headline finding.

A last obstacle is contractual rather than technical. Independent evaluation of commercial
AI systems runs against the terms under which those systems are sold, and the terms of
major providers have been shown to create uncertainty for legitimate research use [21]; a
broad call for a legal safe harbour for evaluation and red teaming rests on the same
difficulty [22]. The consumer terms under which the two arms here were run carry no
restriction on publishing evaluation results, which we checked rather than assumed, but
the check had to be made, and the sample size in this study was set by subscription rate
limits rather than by a precision calculation. Both are ways in which the conditions of
sale, and not the science, decided what could be measured.

### 4.5. Limitations

Phenotypes come from different testing methods and standards and are used as reported,
which bounds the agreement any genotype-based method can reach; the stratified analysis
shows the strata are not interchangeable. The genomes are public and may appear in training
data, and although blinding removed identifiers it cannot remove sequence; the agents'
reasoning proceeds from the determinants they detected, which argues against recall driving
the result without excluding it. Blinding of the agents was procedural rather than
enforced until the phenotype table and key were moved outside the working tree, and no
scored run read either file.

The primary analysis uses one run per arm, which fixes a model at a date rather than
characterising it. The sample of 118 isolates and 552 pairs was set by subscription quota
rather than by a precision calculation, so the study is powered for pooled description
only; no comparison between arms within a drug is supported, and the resistant prevalence
is not that of any clinical population. The pairs are not independent and the clustered
analysis is post hoc, widening the agreement intervals by 4% to 22% without changing
any verdict.

Adjudication was blinded to the readers but not to the first author, who had the per-arm
candidate counts throughout and opened the key before the last rows were settled; anyone
repeating this should withhold those counts from whoever prepares the sheet. Two agents,
one harness each and one organism were studied, and harness and model are not separable in
this design, so what is measured is the agent as a user meets it. β-Lactam/β-lactamase
inhibitor combinations were not included, and they are where genotypic prediction is known
to collapse: in the same reference study the proportion of resistance unexplained by known
determinants ranged from 75.1% for amoxicillin–clavulanate to 3.4% for ciprofloxacin [2],
so the error rates here are an optimistic slice of the β-lactam problem. The
pre-registration carries no third-party timestamp earlier than the archive deposit of 2026-12-29 (https://doi.org/10.5281/zenodo.25732871), which postdates the freeze and so establishes only that the deposited package has not changed since.

### 4.6. What Would Have to Change

For genome-based prediction by agent to be usable clinically, the very major error rate
would have to fall far enough that its upper 95% confidence limit sits below 7.5% and its
lower limit below 1.5%; at the present rates and sample size neither clause is close, and
the binding one is the lower limit. That is the smaller problem. The larger
one is that a laboratory needs to know which calls to distrust. Unprompted, neither agent
marked enough of its calls for that to be testable here, and neither flagged any call that
was seriously wrong. Whether an agent asked directly for a per-call confidence could
identify them remains open, and is the single experiment most worth running next.

Three requirements follow for anyone evaluating these systems. Pin and record the model,
because the tool changes under a fixed version string. Report the scoring rule's treatment
of abstention explicitly, because it decides the ranking. Hold constant what else is
present in the session, because batch composition is part of the input even when the prompt
is not.

## 5. Conclusions

Two agentic command-line assistants, each in one harness version on one date, produced
susceptibility calls for *Escherichia coli* that agreed with
laboratory results more often than a frozen determinant-mapping rule, and did so without
reporting determinants their tools had not found. They remain well outside the error limits
that would permit clinical use, they are weakest on carbapenems where a missed call matters
most, and unprompted they marked almost none of their calls as uncertain and none of the
serious errors. Most of the resistance they missed was visible in the output they had
generated themselves, so the shortfall is not a ceiling imposed by the assembly.

What this study establishes about accuracy is bounded by 118 isolates and a single run per
arm. What it establishes about measurement is not. One of three arms could not be reported
because its harness did not record which model answered. One of the two remaining changed
measurably within six days behind a fixed version string, and although the change can be
shown not to follow from session context, its cause cannot be identified. The screen built
to count fabrication twice produced artifacts that its own test suite passed, and two
readers working separately found a defect in it that its authors had not. Benchmarking an
agentic tool is harder than benchmarking a model, and the reliability question for this
class of tool concerns knowing what was measured at least as much as how well the tool
performed.

## Supplementary Materials

The following are available as supplementary material: Table S1, the task prompt as given
to each agent arm; Table S2, a completed STARD 2015 checklist; Table S3, a completed
TRIPOD-LLM checklist; Table S4, every deviation from the frozen protocol with its date and
whether it was made before or after outcome data had been seen, generated from the log
itself. The protocol, the deviation log, the analysis code, the agents' predictions and
command logs, the per-isolate determinant reports and every results table are in the
project repository with a checksum manifest, and are archived at https://doi.org/10.5281/zenodo.25732871.

## Author Contributions

Conceptualization, S.E. and K.C.; methodology, S.E.; software, S.E.; formal analysis, S.E.;
investigation, S.E.; validation, H.G., N.T.K. and K.C.; data curation, S.E.;
writing—original draft preparation, S.E. and K.C.; writing—review and editing, S.E., H.G.,
N.T.K. and K.C.; visualization, S.E.; supervision, S.E.; project administration, S.E.
H.G. and N.T.K. served as the two
blinded adjudicators of the hallucination screen, were not involved in building the screen
or in running the agents, and were not shown which arm produced any candidate. All authors
have read and agreed to the published version of the manuscript.

## Funding

This research received no external funding.

## Institutional Review Board Statement

Not applicable. The study used no human subjects and no identifiable patient data.

## Informed Consent Statement

Not applicable.

## Data Availability Statement

All genomes and susceptibility records are from BV-BRC, a public repository. The analysis
code, predictions, command logs and results tables are in the project repository. The
reference phenotype table and the code-to-genome key are held outside that repository while
agent runs continued, and are released in the archive deposit at https://doi.org/10.5281/zenodo.25732871.

## Use of Artificial Intelligence

The subject of this study is agentic AI assistants, and such assistants were also used in
conducting it. Two of the three evaluated arms are commercial AI coding assistants. Claude (Anthropic), in the Claude Code command-line
harness, was additionally used to write the analysis and screening code and to draft and
revise this manuscript; the prompts and session records are archived with the analysis
code. All numerical results are produced by the committed analysis scripts, and no
figure reported here was entered by hand. Because one evaluated arm is a Claude model, no
model adjudicated the hallucination candidates, and the Claude instance assisting the
analysis took no part in interpreting the two candidate rows it had itself produced once
their arm of origin became known. The authors reviewed and edited all AI-assisted output and take full
responsibility for the content of this article. No AI tool is listed as an author.

## Conflicts of Interest

The authors declare no conflict of interest. No vendor of any evaluated product funded,
commissioned or reviewed this study, and the runs were performed on the first author's own
consumer subscriptions, which set the sample size through their rate limits. Both vendors'
consumer terms of service were read on 23 December 2026 and neither restricts the
publication of evaluation results. Two matters are
stated here because a reader could otherwise meet them first in the Methods: H.G. and
N.T.K., who adjudicated the candidates returned by this study's own screen, are authors of
this manuscript and so are not independent of the author group, and the assistant used to
write the analysis code and draft this manuscript is a product of the vendor of the arm
that performed best.

## Abbreviations

The following abbreviations are used in this manuscript:

| | |
|---|---|
| AMR | antimicrobial resistance |
| AST | antimicrobial susceptibility testing |
| ATU | area of technical uncertainty |
| CA | categorical agreement |
| CI | confidence interval |
| ESBL | extended-spectrum β-lactamase |
| FDA | United States Food and Drug Administration |
| ICC | intraclass correlation coefficient |
| LLM | large language model |
| ME | major error, a laboratory-susceptible pair called resistant |
| MIC | minimum inhibitory concentration |
| QRDR | quinolone resistance-determining region |
| VME | very major error, a laboratory-resistant pair called susceptible |

## References

1. World Health Organization. *WHO Bacterial Priority Pathogens List, 2024: Bacterial Pathogens of Public Health Importance to Guide Research, Development and Strategies to Prevent and Control Antimicrobial Resistance*; World Health Organization: Geneva, Switzerland, 17 May 2024; 72 pp. ISBN 978-92-4-009346-1.
2. Lipworth, S.; Crook, D.; Walker, A.S.; Peto, T.; Stoesser, N. Exploring uncatalogued genetic variation in antimicrobial resistance gene families in *Escherichia coli*: an observational analysis. *Lancet Microbe* **2024**, *5*, 100913. https://doi.org/10.1016/S2666-5247(24)00152-6
3. Wilke, M.A.P.; Mataseje, L.F.; Lerminiaux, N.; et al. Genomic prediction of antimicrobial resistance in priority healthcare pathogens using Staramr. *Microbiol. Spectr.* **2026**, *14*, e0165226. https://doi.org/10.1128/spectrum.01652-26
4. Caroff, N.; Espaze, E.; Gautreau, D.; Richet, H.; Reynaud, A. Analysis of the effects of −42 and −32 *ampC* promoter mutations in clinical isolates of *Escherichia coli* hyperproducing AmpC. *J. Antimicrob. Chemother.* **2000**, *45*, 783–788. https://doi.org/10.1093/jac/45.6.783
5. Bagel, S.; Hüllen, V.; Wiedemann, B.; Heisig, P. Impact of *gyrA* and *parC* mutations on quinolone resistance, doubling time, and supercoiling degree of *Escherichia coli*. *Antimicrob. Agents Chemother.* **1999**, *43*, 868–875. https://doi.org/10.1128/AAC.43.4.868
6. Giske, C.G.; Bressan, M.; Fiechter, F.; Hinic, V.; Mancini, S.; Nolte, O.; Egli, A. GPT-4-based AI agents—the new expert system for detection of antimicrobial resistance mechanisms? *J. Clin. Microbiol.* **2024**, *62*, e0068924. https://doi.org/10.1128/jcm.00689-24
7. Mitchener, L.; Laurent, J.M.; Andonian, A.; et al. BixBench: a comprehensive benchmark for LLM-based agents in computational biology. *arXiv* **2025**, arXiv:2503.00096.
8. Fa, D.; Čuljak, M.; Pandža, B.; Čupić, M. BioAgent Bench: an AI agent evaluation suite for bioinformatics. *arXiv* **2026**, arXiv:2601.21800.
9. Bhasin, H.; Flyangolts, K.; Wang, D.; et al. BioSecBench-Surveillance: a verifiable benchmark for AI agents in pathogen genomic surveillance. *arXiv* **2026**, arXiv:2607.19262.
10. Nergiz, A.I.; Cinar, E.N. AMR-Bench-mini: a diagnostic benchmark for agentic mechanistic AMR reasoning under evidence insufficiency. Poster, 3rd Workshop on Multi-modal Foundation Models and Large Language Models for Life Sciences, ICML 2026. Available online: https://icml.cc/virtual/2026/72064 (accessed on 21 November 2026).
11. Testagrose, C.; Pandey, S.; Serajian, M.; Marini, S.; Prosperi, M.; Boucher, C. Leveraging large language models to predict antibiotic resistance in *Mycobacterium tuberculosis*. *Bioinformatics* **2025**, *41* (Suppl. 1), i40–i48. https://doi.org/10.1093/bioinformatics/btaf232
12. Ellington, M.J.; Ekelund, O.; Aarestrup, F.M.; et al. The role of whole genome sequencing in antimicrobial susceptibility testing of bacteria: report from the EUCAST Subcommittee. *Clin. Microbiol. Infect.* **2017**, *23*, 2–22. https://doi.org/10.1016/j.cmi.2016.11.012
13. Samuelsen, Ø.; López-Causapé, C.; Aarestrup, F.M.; et al. The role of whole genome sequencing in antimicrobial susceptibility prediction of bacteria: 2025 update from the EUCAST Subcommittee. *Clin. Microbiol. Infect.* **2026**, *32* (Suppl. 7), S1–S34. https://doi.org/10.1016/j.cmi.2026.05.012
14. Feldgarden, M.; Brover, V.; Gonzalez-Escalona, N.; et al. AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci. Rep.* **2021**, *11*, 12728. https://doi.org/10.1038/s41598-021-91456-0
15. Bortolaia, V.; Kaas, R.S.; Ruppe, E.; Roberts, M.C.; Schwarz, S.; Cattoir, V.; Philippon, A.; Allesoe, R.L.; Rebelo, A.R.; Florensa, A.F.; et al. ResFinder 4.0 for predictions of phenotypes from genotypes. *J. Antimicrob. Chemother.* **2020**, *75*, 3491–3500. https://doi.org/10.1093/jac/dkaa345.
16. Atil, B.; Aykent, S.; Chittams, A.; et al. Non-determinism of "deterministic" LLM settings. *arXiv* **2025**, arXiv:2408.04667.
17. Chen, L.; Zaharia, M.; Zou, J. How is ChatGPT's behavior changing over time? *arXiv* **2023**, arXiv:2307.09009.
18. De Vito, A.; Geremia, N.; Russo, A.; Colpani, A.; Vaira, L.A.; Madeddu, G. Reproducibility of AI-generated antibiotic recommendations in standardised clinical scenarios: a proof-of-concept experimental study. *Int. J. Antimicrob. Agents* **2026**, *67*, 107881. https://doi.org/10.1016/j.ijantimicag.2026.107881
19. Liu, X.; Yang, X.; Li, Z.; Li, P.; He, R. AgentHallu: benchmarking automated hallucination attribution of LLM-based agents. *arXiv* **2026**, arXiv:2601.06818.
20. Wittenbach, J.D.; Conwill, A.; Sansum, H.; Gassett, A.; Gardner, A.; Brookhart, A.; Hollowell, T.; Knysh, P.; Worley, N.B.; Billings, N.; Herriott, I.C.; Shimabukuro, J.A.; Quan, K.A.; Madey, K.M.; Huang, S.S.; Sater, M.R.A.; Bittencourt, C.E.; Huntley, M.H. Evaluation of a machine learning system for genomic antimicrobial susceptibility determination on a clinically representative test set. *Microbiol. Spectr.* **2026**, *14*, e0056425. https://doi.org/10.1128/spectrum.00564-25
21. Davidson, B.I.; Muir, K.; Burnat, F.A.D.; Joinson, A.N. Regulatory gray areas of LLM terms. *arXiv* **2026**, arXiv:2601.08415.
22. Longpre, S.; Kapoor, S.; Klyman, K.; Ramaswami, A.; Bommasani, R.; Blili-Hamelin, B.; Huang, Y.; Skowron, A.; Yong, Z.-X.; Kotha, S.; Zeng, Y.; Shi, W.; Yang, X.; Southen, R.; Robey, A.; Chao, P.; Yang, D.; Jia, R.; Kang, D.; Pentland, S.; Narayanan, A.; Liang, P.; Henderson, P. A safe harbor for AI evaluation and red teaming. *arXiv* **2024**, arXiv:2403.04893.
