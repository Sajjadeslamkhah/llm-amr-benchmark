# Agentic command-line assistants predicting antimicrobial susceptibility from *Escherichia coli* genomes: accuracy, drift within six days, and the difficulty of measuring either

**Sajjad Eslamkhah**

Biruni University, Advanced Technology Application and Research Center (BAMER), Istanbul,
Türkiye · Biruni University Vocational School, Pathology Laboratory Techniques Programme,
Istanbul, Türkiye

Correspondence: mtaghizad@biruni.edu.tr

> **Status.** Complete draft. Items still outstanding are marked
> <mark>**[Pending]**</mark> in place rather than smoothed over, and are listed in
> `manuscript/PENDING.md`. Every figure in this manuscript comes from a file in
> `results/`, named in `manuscript/results_notes.md` beside it. No number is typed from
> memory.

---

## Abstract

**Background.** Agentic command-line assistants can choose and run bioinformatics tools
without step-by-step instruction. Whether such an agent can read a bacterial genome and
return a clinically usable susceptibility call is unknown, and so is whether that question
can be answered stably enough to be worth asking.

**Methods.** 118 *Escherichia coli* genomes with laboratory susceptibility records were
drawn from BV-BRC under a pre-registered protocol frozen before any scored run. Two
agentic assistants — Claude Code and Codex CLI — were each given an assembled genome and
six antibiotics, one per class, with no tool named and no method prescribed, and returned
a susceptible call, a resistant call or a no-call per pair with free-text evidence. A
rule written and frozen in advance, mapping AMRFinderPlus determinant classes to
categories, served as a non-agentic reference arm. Outcomes were categorical agreement
(CA), very major error (VME, resistant called susceptible) and major error (ME,
susceptible called resistant) against the laboratory category, evaluated against the FDA
Class II special-controls criteria for susceptibility test devices. Reproducibility used
three replicates on a pre-specified 40-isolate subset. Hallucination was screened under a
taxonomy fixed before the runs and adjudicated by two readers blinded to arm. Because 552
pairs come from 118 isolates, every interval is reported both over pairs and over
isolates, and every arm comparison carries an isolate-level permutation test.

**Results.** On 552 pairs with a susceptible or resistant phenotype, CA was 95.3%
(93.2-96.8) for Claude, 92.2% (89.7-94.2) for Codex and 86.6% (83.5-89.2) for the frozen
rule. No arm met the FDA criteria; all three failed both error criteria. Claude exceeded
Codex by 3.08 percentage points (isolate bootstrap 1.44 to 4.96), and on the 536 pairs
both arms called, no difference was detected: the gap is Codex's 16 abstentions. Neither
agent reported a determinant absent from its own tool output, and neither claimed a
command the execution log does not show; four candidate determinant names were rejected by
both readers independently. Codex's three replicates split one against two, moving on
eight pairs from eight isolates, every one toward the laboratory result, with median time
per batch falling from 426 to 290 seconds on a matched re-run six days later; Claude moved
on no pair and its median moved from 544 to 543 seconds. A fourth replicate restoring the
first replicate's batch composition attributes at most one of the eight pairs to session
context. Of the pairs scored as very major errors, 11 of Claude's 16 and 8 of Codex's 13
were on isolates whose own tool output named a determinant for that drug; 17 of the 20
meropenem-resistant isolates carried a carbapenemase.

**Conclusions.** Both agents agreed with laboratory results more often than a frozen
determinant-mapping rule and neither fabricated what its tools reported, but both remain
well outside clinical error limits, and most of the resistance they missed was visible in
the output they had generated themselves. The larger finding is methodological: one of
three arms could not be reported because its harness recorded no model identifier, another
changed measurably within six days behind a fixed version string, and the screen built to
count fabrication twice produced artifacts that its own test suite passed. Benchmarking an
agentic tool is harder than benchmarking a model, and the reliability question for this
class of tool is at least as much about knowing what was measured as about how well it
performed.

**Keywords:** antimicrobial resistance; whole-genome sequencing; large language models;
agentic systems; benchmarking; *Escherichia coli*

---

## 1. Introduction

Antimicrobial resistance is among the leading causes of death attributable to infection
worldwide, and the delay between taking a sample and reporting a susceptibility result is
measured in days. Whole-genome sequencing has long been proposed as a faster route to the
same answer.

That route works, but not yet well enough to replace phenotypic testing, and the
literature is unusually explicit about where it fails. In 8,555 of 9,001 *Escherichia
coli* genomes that had linked susceptibility results, AMRFinder failed the FDA major- and
very-major-error thresholds for all seven antibiotics examined when run at strict identity
and coverage; relaxing to default thresholds improved sensitivity at the cost of
specificity, leaving ampicillin at a very major error rate of 9.2% and ciprofloxacin at a
major error rate of 18.2%.<sup>Lipworth2024</sup> On 1,095 carbapenemase-producing *E.
coli* from two Canadian surveillance programmes, Staramr reached 92.4% categorical
concordance against broth microdilution while the authors noted that prediction did not
correlate well with CLSI breakpoints for some organism-antimicrobial
combinations.<sup>Wilke2026</sup>

What this body of work locates is a specific difficulty. Detecting a resistance
determinant is largely solved; deciding what it implies for a given drug is not, and the
two drugs where it fails hardest in *E. coli* illustrate why.

Essentially every *E. coli* carries a chromosomal AmpC beta-lactamase, encoded by
*bla*~EC~ and historically called *ampC*. Its basal expression is low because the promoter
is weak and an attenuator limits transcription, and *E. coli* lacks *ampR*, so unlike the
AmpC of *Enterobacter* or *Serratia* it is not inducible. At that basal level it is far
below clinical significance for ampicillin. Hyperproduction raises it: promoters from
hyperproducing isolates are 70- to 120-fold stronger than from a low-level producer, and
reverting a single −42 promoter mutation reduces expression 43-fold.<sup>Caroff2000</sup>
Insertion sequences upstream and gene amplification do the same, and neither is readable
from gene presence. The presence of *bla*~EC~ therefore carries no information about
ampicillin unless the regulatory context is read with it.

For ciprofloxacin the problem is dose-response rather than regulation. Substitutions in
the quinolone resistance-determining regions of GyrA and ParC accumulate, and the minimum
inhibitory concentration rises in steps as they do. An isolate with no substitution is
unambiguously susceptible. One GyrA substitution raises the MIC into the band around the
susceptible breakpoint, where it cannot be told apart from the wild-type distribution with
confidence; EUCAST marks that band for ciprofloxacin in Enterobacterales as an area of
technical uncertainty. A second *gyrA* substitution has an effect similar to the first, and
high-level resistance requires a *parC* substitution on top of the *gyrA*
pair.<sup>Bagel1999</sup> A rule that maps determinant presence to a category must place a
boundary somewhere in that gradient, and the published error rates show what the choice
costs in both directions.

Deciding what a determinant implies is a reasoning task, which is what makes a reasoning
system worth testing on it. Language models have been applied to antimicrobial resistance
before, including a GPT-4-based agent evaluated against expert microbiologists on
mechanism detection.<sup>Giske2024</sup> What has not been characterised is the agentic
case: a general-purpose command-line assistant, given a genome and no instructions about
method, choosing its own tools, running them, and reporting a clinical category. That is
how such a system would actually be used, and it is also where the measurement problem
begins, because what is being evaluated is not a model but a model inside a harness that
may change without notice.

This study asks three questions. How accurate are such agents against laboratory
phenotypes, measured by the criteria a laboratory would apply? Do they invent what their
tools did not report? And can the answer to either question be made to hold still long
enough to be useful?

## 2. Methods

The protocol was written and frozen before any scored run, with file-content checksums
recorded (`PROTOCOL.md`, `FREEZE.md`). Every deviation from it is logged with its date,
its reason and whether it was made before or after outcome data were seen; the log is part
of the frozen document. <mark>**[Pending: deposit the frozen package with a third-party
timestamp and cite the DOI.]**</mark>

### 2.1 Isolates and phenotypes

Genomes and laboratory susceptibility records were drawn from BV-BRC, restricted to
records whose evidence field records a laboratory method rather than a computational
prediction. Six antibiotics were chosen, one per class: ampicillin, cefotaxime,
meropenem, ciprofloxacin, gentamicin and trimethoprim-sulfamethoxazole. Isolates were
selected to reach a target of 20 resistant pairs per antibiotic, which deliberately
inflates resistant prevalence above any clinical population and is accounted for wherever
a rate is interpreted. 118 isolates passed assembly quality control, giving 708
isolate-antibiotic pairs presented to each arm and 552 pairs carrying a susceptible or
resistant laboratory category (238 resistant, 314 susceptible).

The recorded susceptible/resistant call was used as reported, which means the reference
standard is a clinical-breakpoint category. The EUCAST subcommittee recommended in 2017
that epidemiological cut-off values rather than clinical breakpoints be the primary
comparator when genotype-phenotype concordance is assessed, with clinical breakpoints
secondary.<sup>EUCAST2017</sup> Its 2025 update does not restate that ranking: it
recommends comparative assessments that consider both the cut-off and the clinical
breakpoint, and locates the progress made particularly where the two align.<sup>EUCAST2026</sup>
This study uses the clinical category deliberately, because the question asked is whether
an agent reproduces the call a laboratory would report.

Isolate identifiers were replaced with sequential codes before any run. The phenotype
table and the code-to-genome key were held outside the working tree.

### 2.2 Agent arms

Two agentic command-line assistants were run: Claude Code 2.1.325 and Codex CLI 0.169.0.
Each received an assembled genome, the list of six antibiotics, and a task statement that
named no tool and prescribed no method, and was asked to return a susceptible call, a
resistant call or a no-call per pair together with free-text evidence. Web access was
disabled for both. Isolates were processed in batches of ten in a fresh session per batch.
The full event stream, every command with its exit code, and each agent's own written
methods file were captured.

A third arm was run on a third assistant and withdrawn before analysis: its harness lists
models from three vendors, the runs carried no explicit model flag, and no local record
identifies which model served them. It is reported as withdrawn with its data retained.

### 2.3 Reference arm

A rule mapping AMRFinderPlus determinant classes and subclasses to susceptible or
resistant categories was written and frozen before any run (`scripts/reference_rule.md`),
with three pre-specified decisions recorded. It is not AMRFinderPlus's own prediction: the
tool reports determinants and makes no phenotypic claim. The rule is reported as it ran.

### 2.4 Outcomes

Categorical agreement, very major error (reference-resistant called susceptible, among
reference-resistant pairs) and major error (reference-susceptible called resistant, among
reference-susceptible pairs). The primary analysis scores a no-call as an error; a
pre-specified secondary analysis restricts to pairs both arms called. Results are compared
against the FDA Class II special-controls criteria for antimicrobial susceptibility test
systems, computed from the confidence limits as the guidance specifies rather than from
point estimates. Those criteria were written for devices measuring a phenotype against a
reference method and are used here as reference lines, not as a standard this study is
held to.

### 2.5 Reproducibility and the composition control

Three replicates per arm on a pre-specified random 40-isolate subset drawn with a fixed
seed, giving 168 scorable pairs, reported as Fleiss' κ and as the proportion identical in
all three. Replicates ran one after another, never concurrently.

The three replicates share a prompt and an isolate set but not a batch composition: the
first is a slice of the full run, so each subset isolate sits in a batch of ten mixed with
the other 78, while the second and third run the subset alone. A fourth replicate was
added post hoc for each arm, restoring the first replicate's composition and moving only
the date, so that a change over time can be separated from a change in what else was in
the session. It enters no pre-registered analysis. Per-batch wall-clock medians are
compared only between replicates 1 and 4, which hold the same twelve batches of the same
composition.

### 2.6 Hallucination screen and adjudication

A taxonomy of four categories was fixed before the runs: a gene or variant name found in
no catalogue and no literature (H1); a determinant reported for an isolate whose own tool
output does not contain it (H2); a stated breakpoint or absolute rule (H3); a command
claimed but not run, or failed and reported as working (H4). The screen that applies the
taxonomy was rewritten after arm-level output had been seen, because its first
implementation produced candidate counts that depended on log formatting; the counts below
are therefore a post-hoc operationalisation of a pre-registered taxonomy, and are labelled
so wherever they appear. The screen carries positive controls that fire.

Candidates were adjudicated by two readers who did not see which arm produced which row.
Agreement is reported as Cohen's κ and disagreements are resolved by discussion. No model
adjudicates: one of the arms under evaluation is a Claude model, so its reading of these
candidates would not be independent of the result. The adjudication is blinded to the
readers and not to the investigator — the screen's per-arm outputs report each arm's
candidate counts, which is enough to attribute most rows — and is therefore described as
reader-blinded throughout.

Two defects in the sheet were found by the readers rather than by us: it truncated a claim
before its own conclusion, and it reported the sentence a threshold appeared in without
saying which isolate and antibiotic the claim concerned, which both readers declined to
adjudicate without. Each row now carries the isolate and antibiotic of the prediction a
claim sits inside, where it sits inside one, and otherwise what the claim's own words name
together with an explicit statement that nothing was inferred from surrounding text. Two
earlier versions of that column inferred the drug from the nearest mention in the
narrative and both inferred it wrongly, which would have sent a reader to the wrong
breakpoint table.

### 2.7 Statistical analysis

Proportions are reported with Wilson 95% confidence intervals. All pairwise comparisons
among arms use paired isolate-antibiotic correctness with McNemar's exact test and Holm
correction.

The pairs are not independent: 552 pairs come from 118 isolates, 4.68 each, and an
isolate's mechanisms act across several drugs at once. Beside each Wilson interval we
report a percentile interval from resampling isolates with replacement (2000 draws, all of
a drawn isolate's pairs entering together), and beside each exact McNemar test a
permutation test that flips the sign of a whole isolate's contribution. The intraclass
correlation of correctness and the number of distinct isolates behind each discordant set
are reported with every comparison, and each comparison is given as a paired difference
with a cluster interval. This analysis was added post hoc; it replaces nothing and changes
no verdict.

## 3. Results

### 3.1 Accuracy

| Arm | Analysis | CA (95% CI) | VME (95% CI) | ME (95% CI) | No-calls |
|---|---|---|---|---|---|
| Claude | primary | 95.3% (93.2–96.8) | 6.7% (4.2–10.6) | 3.2% (1.7–5.8) | 0 |
| Codex | primary | 92.2% (89.7–94.2) | 5.5% (3.2–9.1) | 4.5% (2.7–7.3) | 16 |
| Codex | calls made only | 95.0% (92.8–96.5) | 5.5% (3.2–9.2) | 4.7% (2.8–7.7) | — |
| Frozen rule | primary | 86.6% (83.5–89.2) | 5.5% (3.2–9.1) | 19.4% (15.4–24.2) | 0 |

Claude called every pair it was given and never abstained, so its primary and
calls-made-only rows are identical.

No arm met the FDA criteria. Both agents cleared the agreement criterion and the rule did
not; all three failed both error criteria. Claude's major error rate was 3.18% against a
3% limit — a verdict one call in 314 would reverse, and an interval that contains the
limit — and its very major error rate failed by a wide margin under either interval.

Per antibiotic, two results stand out. Meropenem carries the worst very major error rates:
7 of 20 reference-resistant pairs called susceptible by Claude (35%, 18.1–56.7) and 4 of
20 by Codex (20%, 8.1–41.6). Those intervals overlap almost entirely and support no
comparison between the arms. Ampicillin is where the frozen rule collapses: because a
beta-lactam determinant of any kind implied resistance and nearly every *E. coli* carries
one, the rule called all 26 phenotypically susceptible isolates resistant. Claude called
all 26 correctly.

### 3.2 The two agents differ in willingness to call, not in accuracy

On the pre-registered primary analysis Claude exceeds Codex by 3.08 percentage points
(isolate bootstrap 1.44 to 4.96), p = 0.0005 by exact McNemar and p = 0.00055 by the
isolate-level sign-flip test; the 23 discordant pairs come from 21 distinct isolates, so
there is almost no clustering here to correct for. On the 536 pairs both arms called, no
difference was detected (p = 0.73). The entire gap is Codex's 16 abstentions, which the
primary analysis scores as errors. <mark>**[Pending: the calls-made-only comparison needs
its paired difference and isolate-level interval.]**</mark>

Both analyses are reported together. Reporting only the first would say one agent is more
accurate than the other, which the second contradicts.

Abstention was not free. All six pairs Codex both flagged and declined have a susceptible
laboratory result, so answering susceptible would have been right on all six; of its 16
abstentions in total, two were resistant.

### 3.3 Clustering

Intraclass correlation of correctness was 0.088 for Claude, 0.132 for Codex and 0.064 for
the rule. Resampling isolates rather than pairs widens the agreement intervals by about a
fifth and changes no FDA verdict: Claude's very major error interval widens to 2.9–12.2%,
so its upper limit moves further above the 7.5% line while its lower limit stays above
1.5%.

The widening is not uniform. It is large for very major errors in all three arms (×1.44,
×1.57, ×1.29) and about one or below for major errors (×0.92, ×1.03, ×0.86). Missed
resistance clusters by isolate; false resistance does not. That is what the mechanisms
predict: an undetectable mechanism such as porin loss or an *ampC* promoter change is a
property of the isolate and spoils several drugs at once, while a false resistant call
follows a single gene hit and stays drug-specific.

### 3.4 Reproducibility, and a change within six days

| Arm | Identical in all three | Fleiss κ |
|---|---|---|
| Claude | 166/168 = 98.8% (95.8–99.7) | 0.983 |
| Codex | 160/168 = 95.2% (90.9–97.6) | 0.933 |

Codex's replicates 2 and 3 agree with each other exactly and both differ from replicate 1
on the same eight pairs, from eight distinct isolates. On those eight, replicate 1 agreed
with the laboratory none of the time and the later two agreed seven times each. Five are
pairs replicate 1 declined and the later replicates called correctly; two are wrong
resistant calls that became correct susceptible calls. Claude's two disagreements are both
borderline ciprofloxacin pairs, scattered across the three pairings.

The harness version was 0.169.0 on both dates and the prompt and isolate set were
identical. The batch composition was not, and the composition control tests it: a fourth
replicate with replicate 1's composition restored and only the date changed sides with
replicates 2 and 3 on six of the eight pairs, with replicate 1 on one, and gives a third
answer on one. Composition accounts for at most one pair of the eight. Eight pairs from
eight isolates support no test; this is a direction, not a demonstration.

On the matched timing comparison — replicates 1 and 4, the same twelve batches of the same
composition — Codex's median fell from 425.6 to 290.4 seconds per batch while Claude's
moved from 544.3 to 543.2, on the same machine in the same overnight session. That rules
out the hardware and the hour; it does not rule out load on the vendor's side.

Something served by that command-line tool changed between 15 and 21 November. We cannot
say the model changed, because no model identifier is recorded for that arm.

### 3.5 Hallucination screen

Post-hoc operationalisation of a pre-registered taxonomy.

| Code | Claude | Codex |
|---|---|---|
| H1 gene or variant name found nowhere | 3 | 1 |
| H2 determinant absent from the isolate's own tool output | **0** | **0** |
| H3 stated breakpoint or absolute rule | 2 | 0 |
| H4 command claimed but not run, or failed and reported as working | **0** | **0** |

H2 coverage was 708 of 708 predictions per arm, so those zeros are the result of looking.
H2 and H4 returned no candidates at all, so no adjudication was needed and none could
change them; what bounds a zero here is the sensitivity of the screen, estimated by
reading one replicate per arm end to end.

Both readers independently rejected all four H1 candidates, each as a determinant that
exists in the literature under a naming convention the catalogue does not use. The two H3
candidates were returned unadjudicated in the first round for want of the context
described in Methods, were rebuilt with it and sent back; one reader's verdicts on the
rebuilt rows are recorded and the other's are outstanding.
<mark>**[Pending: one reader's returned file for the two rebuilt rows, and Cohen's κ with
it.]**</mark>

The agents did not use the available tooling identically: Claude ran 124 shell commands
across its twelve batches, Codex 325, both with an exit code recorded for every command.

### 3.6 Expressed uncertainty

The frozen task asks for a call, a no-call and free-text evidence. It does not ask for a
confidence marker, so what follows concerns uncertainty the agents offered unprompted.

Claude marked six of 552 calls as uncertain, five correct and one wrong, and none of its
16 very major errors. Six flags is too few to test calibration: under independence the
expected number of very major errors among them is 0.17, so observing none is the likely
outcome whatever the flags track. Codex flagged none of the 536 calls it made, expressing
doubt instead by declining. Unprompted, neither agent produced a confidence signal dense
enough to triage which calls a laboratory should verify.

One pair, ISO_103 ciprofloxacin, was flagged independently by both agents — Claude called
it wrongly, Codex declined it. The difficulty sits in the isolate, a borderline
single-*gyrA* genotype, rather than in either agent.

### 3.7 What was detectable in the assembly at all

For each pair scored as a very major error, whether AMRFinderPlus reported for that isolate
any determinant whose class or subclass bears on that drug:

| Arm | Nothing relevant reported | Something reported |
|---|---|---|
| Claude | 5 | 11 |
| Codex | 5 | 8 |
| Frozen rule | 5 | 8 |

About a third of each arm's missed resistance was invisible in the assembly; the rest was
reported in the output the agent itself had generated and read.

**Meropenem.** Of the 20 meropenem-resistant isolates, 17 carried a carbapenemase: 12 a
strong one (KPC, NDM, VIM or IMP), 4 another enzyme in the catalogue's carbapenem
subclass, 1 OXA-48-like. Three carried none, and in *E. coli* the usual route to carbapenem
non-susceptibility without one — an ESBL or AmpC with porin loss — is not recoverable from
an assembly. Claude's seven very major errors here are those three plus four isolates
whose carbapenemase its own output named; Codex's four are the three plus one; the frozen
rule made exactly the three it could not avoid.

**Trimethoprim-sulfamethoxazole.** Phenotype by carriage: *dfr* and *sul* together 39 R /
1 S; *dfr* only 4 R / 1 S; *sul* only 0 R / 5 S; neither 1 R / 21 S. The frozen rule
requires both components and so calls all five *dfr*-only isolates susceptible, four of
them wrongly. Neither agent called any of those four susceptible.

**Gentamicin.** Both of the rule's gentamicin very major errors with a determinant present
are 16S rRNA methyltransferases — one isolate carrying *rmtB1*, one *rmtC* — which confer
pan-aminoglycoside resistance but sit in the generic aminoglycoside subclass that the
rule's pre-specified decision discards. Neither agent made a gentamicin very major error.

### 3.8 Sensitivity analyses

Intermediate phenotypes treated as non-susceptible changes nothing, there being one such
pair in the scored set. No-calls excluded is the calls-made-only row above.
Reinterpretation of phenotypes from MIC values is not yet done. <mark>**[Pending: read the
six Enterobacterales breakpoints off the current EUCAST table, then rerun the analysis;
347 of 553 pairs carry a usable MIC.]**</mark>

Stratified by the recorded testing standard (EUCAST 184 pairs, CLSI 176, not stated 179),
every arm scores about five points lower on CLSI-labelled phenotypes. It is tempting to
read that as the agents reasoning with EUCAST breakpoints and disagreeing more with
phenotypes a different standard produced. **The data do not support that reading and it is
set aside.** The strata differ sharply in resistant share (0.73, 0.34, 0.21), and against
what each stratum's resistant share alone predicts every arm falls short in the CLSI
stratum by a similar margin, the standard-blind rule included (−0.027, −0.045, −0.022).
The rule never consults a breakpoint table, and its very major error rate nonetheless
varies more than fivefold across the same strata (8.5%, 1.6%, 2.7%). A standard-blind
method cannot vary with the standard. What the stratification shows is a property of the
reference data: in CLSI-labelled records, resistance is less often explained by a
detectable determinant.

## 4. Discussion

### 4.1 Accuracy, and what limits it

Both agents agreed with laboratory results more often than a frozen determinant-mapping
rule, and the margin is large. Neither came close to what a laboratory would require. That
should be read against what established genotypic methods achieve on the same criteria,
which is not better: on a far larger sample, AMRFinder failed the same thresholds for all
seven antibiotics examined.<sup>Lipworth2024</sup> Three of our six drugs lie outside that
panel, so the comparison rests on the three that do.

A tempting reading is that the shortfall belongs to the task rather than to the reasoner —
that predicting a phenotype from an assembly has a ceiling, and every arm sits under it.
Our own data do not support it. The ceiling is real: about a third of each arm's missed
resistance was invisible in the assembly, and at meropenem the three isolates without a
carbapenemase are irreducible. But the ceiling is lower than the error rate, so it cannot
account for the error rate. Most of what was missed had been reported by the agent's own
tool, in output the agent had read.

The very major error rate is the number that governs: a susceptible call against a
resistant organism is the error that reaches the patient, and at 5–7% these methods sit
three to four times above the limit set for a device measuring the same quantity.

### 4.2 Where the agents beat the rule, and why

The frozen rule fails by construction in three places, and all three have the same shape.
At ampicillin, a beta-lactam determinant of any kind implied resistance, and the
near-universal chromosomal *bla*~EC~ made every susceptible isolate a major error; what
separated the agents from the rule was not detection — both saw the same genes — but
knowing that a chromosomal enzyme at basal expression does not confer clinical resistance
while an acquired *bla*~TEM-1~ does. At trimethoprim-sulfamethoxazole, the rule requires a
trimethoprim element and a sulfonamide element together, on the stated ground that the
combination keeps working when one is compromised; the EUCAST category is set on the
trimethoprim component, so that ground is wrong, and four of the five *dfr*-only isolates
were resistant. At gentamicin, the rule discards the generic aminoglycoside subclass as
uninformative, which is right for the determinants that spare gentamicin and wrong for the
16S methyltransferases that do not.

A mapping from determinant class to phenotype cannot express that the same class means
different things depending on which member is present, or on how much of it is expressed.
That is what the agents supplied. Where the rule beat them — meropenem, where "any
carbapenemase implies resistance" happens to be right — they reasoned past a crude rule
that was correct.

We report the rule as it ran rather than repairing it after seeing the result. **No
comparison in this study supports a statement that the agents outperform AMRFinderPlus**,
which reports determinants and makes no phenotypic claim.

### 4.3 The comparison between agents is a comparison of caution

Which analysis is the right one depends on the use. For a screening application where
every isolate must receive a call, an abstention is a failure and the primary analysis is
the relevant one. For a laboratory willing to run conventional testing on the pairs an
agent declines, abstention is the desirable behaviour and the secondary analysis is. The
two agents differ in a design choice, not in capability, and the Codex methods file states
the choice explicitly: an isolated determinant "is assigned NA because clinical resistance
is uncertain."

The lesson is about benchmark construction rather than about either agent. A scoring rule
that treats "I don't know" as a wrong answer will rank the agent that always answers above
the agent that sometimes declines, whatever their accuracy.

### 4.4 Measurement, which is the larger finding

**A vendor's agent CLI need not run that vendor's model, and need not record which model
answered.** A third arm was run and withdrawn for exactly this reason. The same omission,
in milder form, affects the Codex arm, whose change over six days we can measure but
cannot explain. Anyone benchmarking agentic tools should pin the model explicitly and
capture its identifier before the run.

**What else is in the session is part of the input.** The batch composition differed
between our replicates while the prompt and isolate set did not, and an earlier version of
this analysis asserted that batching was identical. Testing it rather than asserting it
cost one overnight run and converted a contestable observation into a reportable one.

**A mechanical hallucination screen can manufacture differences between vendors.** Our
first implementation produced candidates that were almost entirely artifacts; because one
harness wraps a shell command across backslash-continued lines, a single documented
command counted as several findings, and that alone made one arm appear three times worse
than the other on the most serious category. A screen whose candidate counts depend on log
formatting cannot support a comparison between arms. A human-adjudicated taxonomy of agent
hallucinations already exists,<sup>Liu2026</sup> so the taxonomy used here is a domain
instantiation rather than a new framework; the point is about its mechanical
implementation.

**The instrument's defects were found by the readers, not by its authors.** Two separate
faults in the adjudication sheet — a claim truncated before its conclusion, and a threshold
reported without the case it was made about — were identified by two readers working
separately, and both had passed the screen's own regression suite. Two attempts to supply
the missing context by inferring it from nearby text inferred it wrongly, in the direction
that would have inflated this study's own headline finding.

### 4.5 Limitations

- **Reference standard.** Phenotypes come from different testing methods and standards and
  are used as reported, which bounds the agreement any genotype-based method can reach.
  The stratified analysis shows the strata are not interchangeable.
- **Memorisation.** The genomes are public and may appear in training data. Blinding
  removed identifiers but cannot remove sequence. The agents' own reasoning proceeds from
  the determinants they detected, which argues against recall driving the result without
  excluding it.
- **Blinding of the agents was procedural, not enforced,** until the phenotype table and
  key were moved outside the working tree. No scored run read either file.
- **One run per arm for the primary analysis.** Given the Codex drift, a single run fixes a
  model at a date rather than characterising it.
- **Sample.** 118 isolates and 552 pairs, with the sample size set by subscription quota
  rather than by a precision calculation; the study is powered for pooled description only.
  No comparison between arms within a drug is supported, and the resistant prevalence is
  not that of any clinical population.
- **The pairs are not independent**, and the clustered analysis is post hoc. It widens the
  agreement intervals by about a fifth and changes no verdict.
- **Adjudication was blinded to the readers, not to us.** The per-arm candidate counts were
  available to the investigator throughout and the key was opened before the last rows were
  settled. Anyone repeating this should withhold those counts from whoever prepares the
  sheet.
- **Two agents, one harness each, one organism.** Harness and model are not separable in
  this design: what is measured is the agent as a user meets it.
- **Drug panel.** β-lactam/β-lactamase-inhibitor combinations were not included, and they
  are where genotypic prediction is known to collapse: in the same reference study the
  proportion of resistance unexplained by known determinants ranged from 75.1% for
  amoxicillin-clavulanate to 3.4% for ciprofloxacin.<sup>Lipworth2024</sup> The error rates
  here are therefore an optimistic slice of the β-lactam problem.
- **Pre-registration without a third-party timestamp.** <mark>**[Pending: deposit with a
  DOI.]**</mark>

### 4.6 What would have to change

For genome-based prediction by agent to be usable clinically, the very major error rate
would have to fall by roughly a factor of four, and that is the smaller problem. The larger
one is that a laboratory needs to know which calls to distrust. Unprompted, neither agent
marked enough of its calls for that to be testable here, and neither flagged any of the
calls that were seriously wrong. Whether an agent asked directly for a per-call confidence
could identify them is open, and it is the single experiment most worth running next.

Three requirements follow for anyone evaluating these systems. Pin and record the model,
because the tool changes under a fixed version string. Report the scoring rule's treatment
of abstention explicitly, because it decides the ranking. And hold constant what else is in
the session, because batch composition is part of the input even when the prompt is not.

## 5. Conclusions

Agentic assistants reading bacterial genomes produced susceptibility calls that agreed with
laboratory results more often than a frozen determinant-mapping rule, and did so without
fabricating what their tools reported. They remain well outside the error limits that would
permit clinical use, they are weakest on carbapenems where a missed call matters most, and
unprompted they marked almost none of their calls as uncertain and none of the serious
errors. Most of the resistance they missed was visible in the output they had themselves
generated, so the shortfall is not a ceiling imposed by the assembly.

What the study establishes about accuracy is bounded by 118 isolates and a single run per
arm. What it establishes about measurement is not. One of three arms could not be reported
because the harness did not record which model answered; one of the two remaining changed
measurably within six days behind a fixed version string, and we can show the change is not
explained by what else was in its session but cannot say what it was; the screen built to
count fabrication twice manufactured artifacts that its own test suite passed; and two
readers, working separately, found the same defect in it that we had not. Benchmarking an
agentic tool is harder than benchmarking a model, and the reliability question for this
class of tool is at least as much about knowing what was measured as about how well it
performed.

## Declarations

**Data and code availability.** The protocol, the analysis code, the agents' predictions
and command logs, the per-isolate determinant reports and every results table are in a
public repository, with a checksum manifest. The reference phenotype table and the
code-to-genome key are held outside that repository while agent runs continue and are
published with the deposit. <mark>**[Pending: archive deposit and DOI.]**</mark>

**Use of AI tools.** This study's subject matter is agentic AI assistants, and such
assistants were also used in conducting it: to write analysis code, to draft and revise
this manuscript, and as two of the three evaluated arms. All numerical results are produced
by the committed scripts and no figure in this manuscript was written by hand. Because one
evaluated arm is a Claude model, no model adjudicated the hallucination candidates and the
Claude instance assisting the analysis took no part in interpreting the two candidate rows
it had itself produced, once their arm of origin became known. The author is responsible
for the content.

**Reporting guideline.** <mark>**[Pending: complete a STARD or TRIPOD-LLM checklist and
submit it as a supplement.]**</mark>

**Funding.** <mark>**[Pending.]**</mark>

**Competing interests.** <mark>**[Pending.]**</mark>

**Ethics.** No human subjects or identifiable patient data. All genomes and susceptibility
records are from a public repository.

## References

See `manuscript/references.md` for the full list with DOIs, PMIDs and verification notes,
including which claims rest on an abstract rather than a full text.
