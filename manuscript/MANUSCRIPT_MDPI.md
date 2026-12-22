*Article*

# Agentic Command-Line Assistants Predicting Antimicrobial Susceptibility from *Escherichia coli* Genomes: Accuracy, Drift Within Six Days, and the Difficulty of Measuring Either

**Sajjad Eslamkhah <sup>1,2,\*</sup>, Hakan Gülmez <sup>3</sup> and Neslihan Taşkale Karatuğ <sup>1</sup>**

<sup>1</sup> Advanced Technology Application and Research Center (BAMER), Biruni University, Istanbul, Türkiye

<sup>2</sup> Pathology Laboratory Techniques Programme, Vocational School, Biruni University, Istanbul, Türkiye

<sup>3</sup> [Affiliation to be completed]

<sup>\*</sup> Correspondence: mtaghizad@biruni.edu.tr

> Draft prepared for submission to an MDPI journal; *Antibiotics* is the intended venue.
> Items still outstanding are marked **[Pending]** where they occur and are listed in
> `manuscript/PENDING.md`. Every figure in this manuscript is produced by the committed
> analysis scripts and recorded in `manuscript/results_notes.md` beside the file it comes
> from.

---

## Abstract

**Background/Objectives:** Agentic command-line assistants can select and run
bioinformatics tools without step-by-step instruction. Whether such an agent can read a
bacterial genome and return a clinically usable antimicrobial susceptibility call is
unknown, and so is whether that question can be answered stably enough to be worth
asking. **Methods:** Under a protocol frozen before any scored run, two agentic
assistants were each given 118 assembled *Escherichia coli* genomes and six antibiotics,
one per class, with no tool named and no method prescribed, and returned a susceptible
call, a resistant call or a no-call per pair. A rule mapping AMRFinderPlus determinant
classes to categories, frozen in advance, served as a non-agentic reference. Outcomes
were categorical agreement, very major error and major error against the laboratory
category, evaluated against FDA criteria for susceptibility test devices. Because 552
pairs come from 118 isolates, intervals are reported over pairs and over isolates.
**Results:** Categorical agreement was 95.3% for the first agent, 92.2% for the second
and 86.6% for the rule, and no arm met the FDA criteria. The agents differed by 3.08
percentage points on the primary analysis and showed no detected difference on the pairs
both called, the gap being one agent's 16 abstentions. Neither agent reported a
determinant absent from its own tool output. One agent's replicates moved on eight pairs
within six days behind an unchanged version string, and a control run attributes at most
one of those to session context. Most resistance missed by either agent occurred in
isolates whose own tool output named a relevant determinant. **Conclusions:** Both agents
outperformed the frozen rule without fabricating tool output, yet remain far outside
clinical error limits. Benchmarking an agentic tool proved harder than benchmarking a
model.

**Keywords:** antimicrobial resistance; whole-genome sequencing; large language models;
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
detection [6]. What has not been characterised is the agentic case: a general-purpose
command-line assistant given a genome and no instruction about method, selecting its own
tools, running them, and reporting a clinical category. This is how such a system would be
used in practice. It is also where the measurement problem starts, because what is
evaluated is not a model but a model inside a harness that can change without notice.

Three questions follow. How accurate are such agents against laboratory phenotypes,
measured by the criteria a laboratory would apply? Do they report determinants their tools
did not find? And can either answer be made to hold still long enough to be useful?

## 2. Materials and Methods

The protocol was written and frozen before any scored run, with file-content checksums
recorded. Deviations from it are logged with date, reason, and whether they were made
before or after outcome data had been seen; the log forms part of the frozen document.
**[Pending: deposit the frozen package with a third-party timestamp and cite the DOI.]**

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
secondary [7]. The 2025 update does not restate that ranking; it recommends comparative
assessments that consider both the cut-off and the clinical breakpoint, and locates the
progress made particularly where the two align [8]. The clinical category was used here
deliberately, because the question is whether an agent reproduces the call a laboratory
would report.

Isolate identifiers were replaced with sequential codes before any run. The phenotype table
and the code-to-genome key were held outside the working tree.

### 2.2. Agent Arms

Two agentic command-line assistants were run: Claude Code 2.1.325 and Codex CLI 0.169.0.
Each received an assembled genome, the list of six antibiotics, and a task statement that
named no tool and prescribed no method, and returned a susceptible call, a resistant call
or a no-call for each pair with free-text evidence. Web access was disabled for both.
Isolates were processed in batches of ten, in a fresh session per batch. The full event
stream, every command with its exit code, and each agent's own written methods file were
captured.

A third arm was run on a third assistant and withdrawn before analysis. Its harness lists
models from three vendors, the runs carried no explicit model flag, and no local record
identifies which model served them. The arm is reported as withdrawn and its data retained.

### 2.3. Reference Arm

A rule mapping AMRFinderPlus [9] determinant classes and subclasses to susceptible or
resistant categories was written and frozen before any run, with three pre-specified
decisions recorded. It is not AMRFinderPlus's own prediction: the tool reports the
determinants it detects and makes no phenotypic claim. The rule is reported as it ran,
without post hoc repair.

### 2.4. Outcomes

Categorical agreement (CA), very major error (VME; reference-resistant called susceptible,
among reference-resistant pairs) and major error (ME; reference-susceptible called
resistant, among reference-susceptible pairs), all against the laboratory category. The
primary analysis scores a no-call as an error; a pre-specified secondary analysis restricts
to pairs that both arms called. Results are compared with the FDA Class II special-controls
criteria for antimicrobial susceptibility test systems, computed from the confidence limits
as that guidance specifies rather than from point estimates. Those criteria were written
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

A taxonomy of four categories was fixed before the runs: a gene or variant name found in no
catalogue and no literature (H1); a determinant reported for an isolate whose own tool
output does not contain it (H2); a stated breakpoint or absolute rule (H3); and a command
claimed but not run, or failed and reported as working (H4). The screen applying the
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

Proportions are reported with Wilson 95% confidence intervals. Pairwise comparisons among
arms use paired isolate–antibiotic correctness with McNemar's exact test and Holm
correction.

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

Agreement and error rates for the three arms are given in Table 1.

**Table 1.** Agreement and error rates against the laboratory category, 552
isolate–antibiotic pairs from 118 isolates.

| Arm | Analysis | CA (95% CI) | VME (95% CI) | ME (95% CI) | No-calls |
|---|---|---|---|---|---|
| Claude Code | primary | 95.3 (93.2–96.8) | 6.7 (4.2–10.6) | 3.2 (1.7–5.8) | 0 |
| Codex CLI | primary | 92.2 (89.7–94.2) | 5.5 (3.2–9.1) | 4.5 (2.7–7.3) | 16 |
| Codex CLI | calls made only | 95.0 (92.8–96.5) | 5.5 (3.2–9.2) | 4.7 (2.8–7.7) | — |
| Frozen rule | primary | 86.6 (83.5–89.2) | 5.5 (3.2–9.1) | 19.4 (15.4–24.2) | 0 |

All values are percentages. Claude Code called every pair it was given and never abstained,
so its primary and calls-made-only rows are identical.

![Agreement and error rates by arm](results/figures/figure1.png)

**Figure 1.** Both agents agreed with the laboratory category more often than the frozen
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

### 3.2. The Two Agents Differ in Willingness to Call

On the pre-registered primary analysis Claude Code exceeded Codex CLI by 3.08 percentage
points (isolate bootstrap 1.44 to 4.96), with p = 0.0005 by exact McNemar and p = 0.00055
by the isolate-level sign-flip test. The 23 discordant pairs came from 21 distinct isolates,
leaving almost no clustering to correct for. On the 536 pairs both arms called, no
difference was detected (p = 0.73). The gap is accounted for by the 16 abstentions of Codex
CLI, which the primary analysis scores as errors. **[Pending: the calls-made-only
comparison needs its paired difference and isolate-level interval.]**

Both analyses are reported together. Reporting only the first would state that one agent is
more accurate than the other, which the second contradicts.

Abstention was not free. All six pairs that Codex CLI both flagged and declined have a
susceptible laboratory result, so answering susceptible would have been correct on all six.
Of its 16 abstentions in total, two were resistant.

### 3.3. Clustering

The intraclass correlation of correctness was 0.088 for Claude Code, 0.132 for Codex CLI
and 0.064 for the rule. Resampling isolates rather than pairs widened the agreement
intervals by about a fifth and changed no FDA verdict. The very major error interval for
Claude Code widened to 2.9–12.2%, moving its upper limit further above the 7.5% line while
its lower limit stayed above 1.5%.

The widening was not uniform. It was large for very major errors in all three arms (×1.44,
×1.57, ×1.29) and about one or below for major errors (×0.92, ×1.03, ×0.86). Missed
resistance clusters by isolate; false resistance does not. This is what the mechanisms
predict, since an undetectable mechanism such as porin loss or an *ampC* promoter change is
a property of the isolate and affects several drugs at once, whereas a false resistant call
follows a single gene hit and remains drug-specific.

![Effect of clustering, and paired differences](results/figures/figure2.png)

**Figure 2.** Resampling isolates rather than pairs widens the interval for missed
resistance but not the interval for falsely called resistance. (**a**) Width of the 95%
interval over isolates divided by its width over pairs, by arm and outcome; the dashed line
at 1.0 is the value expected if the pairs from one isolate carried independent information.
(**b**) Paired differences in categorical agreement, each with its 95% interval over
isolates. 552 pairs from 118 isolates throughout.

### 3.4. Reproducibility, and a Change Within Six Days

Replicate agreement is given in Table 2.

**Table 2.** Reproducibility across three replicates on the 40-isolate subset, 168 scorable
pairs per arm.

| Arm | Identical in all three | Fleiss κ |
|---|---|---|
| Claude Code | 166/168 = 98.8% (95.8–99.7) | 0.983 |
| Codex CLI | 160/168 = 95.2% (90.9–97.6) | 0.933 |

Replicates 2 and 3 of Codex CLI agreed with each other exactly and both differed from
replicate 1 on the same eight pairs, drawn from eight distinct isolates. On those eight,
replicate 1 agreed with the laboratory on none and the later two agreed on seven each. Five
are pairs that replicate 1 declined and the later replicates called correctly; two are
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
[10], as is behaviour change behind a fixed interface over months [11]; run-to-run
variability has been measured for coding-agent harnesses on bioinformatics tasks [12] and,
within antimicrobial decision support, twelve scenarios submitted 100 times each showed
reproducibility and clinical correctness moving independently [13]. What is reported here
is an instance of both in per-drug susceptibility calls. Something served by that
command-line tool changed between 15 and 21 November 2026. Whether the model changed cannot
be determined, because no model identifier is recorded for that arm.

### 3.5. Hallucination Screen

Candidate counts are given in Table 3. They are a post hoc operationalisation of a
pre-registered taxonomy.

**Table 3.** Candidates returned by the hallucination screen, before adjudication.

| Code | Claude Code | Codex CLI |
|---|---|---|
| H1 gene or variant name found nowhere | 3 | 1 |
| H2 determinant absent from the isolate's own tool output | 0 | 0 |
| H3 stated breakpoint or absolute rule | 2 | 0 |
| H4 command claimed but not run, or failed and reported as working | 0 | 0 |

Coverage for H2 was 708 of 708 predictions per arm, so those zeros are the result of a
check that ran. H2 and H4 returned no candidates, so no adjudication was required and none
could alter them; what bounds a zero of this kind is the sensitivity of the screen, which
is estimated by reading one replicate per arm end to end.

Both readers independently rejected all four H1 candidates, each as a determinant that
exists in the literature under a naming convention the catalogue does not use. The two H3
candidates were returned unadjudicated in the first round for want of the context described
in Section 2.6, were rebuilt with it and sent back. One reader's verdicts on the rebuilt
rows are recorded; the other's are outstanding. **[Pending: one reader's returned file for
the two rebuilt rows, and Cohen's κ with it.]**

The agents did not use the available tooling identically. Claude Code ran 124 shell
commands across its twelve batches and Codex CLI ran 325, both with an exit code recorded
for every command.

### 3.6. Expressed Uncertainty

The frozen task asks for a call, a no-call and free-text evidence. It does not ask for a
confidence marker, so what follows concerns uncertainty the agents offered unprompted. A
human-adjudicated taxonomy of agent hallucinations already exists [14], and the taxonomy
used here is a domain instantiation of that idea rather than a new framework.

Claude Code marked six of 552 calls as uncertain, five correct and one incorrect, and none
of its 16 very major errors. Six flags are too few to test calibration: under independence
the expected number of very major errors among them is 0.17, so observing none is the
likely outcome whatever the flags track. Codex CLI flagged none of the 536 calls it made,
expressing doubt by declining instead. Unprompted, neither agent produced a confidence
signal dense enough to triage which calls a laboratory should verify.

One pair, ISO_103 ciprofloxacin, was flagged independently by both agents: Claude Code
called it incorrectly and Codex CLI declined it. The difficulty lies in the isolate, a
borderline single-*gyrA* genotype, rather than in either agent.

### 3.7. What Was Detectable in the Assembly

For each pair scored as a very major error, we asked whether AMRFinderPlus had reported for
that isolate any determinant whose class or subclass bears on that drug, that is, whether
anything relevant was visible to be reasoned from (Table 4).

**Table 4.** Very major errors by whether a relevant determinant was reported for the same
isolate.

| Arm | Nothing relevant reported | Something reported |
|---|---|---|
| Claude Code | 5 | 11 |
| Codex CLI | 5 | 8 |
| Frozen rule | 5 | 8 |

About a third of each arm's missed resistance was invisible in the assembly. The remainder
had been reported in output the agent itself generated and read.

Of the 20 meropenem-resistant isolates, 17 carried a carbapenemase: 12 a strong one (KPC,
NDM, VIM or IMP), 4 another enzyme in the catalogue's carbapenem subclass, and 1 OXA-48-like.
Three carried none. In *E. coli* the usual route to carbapenem non-susceptibility without a
carbapenemase is an extended-spectrum β-lactamase or AmpC combined with porin loss, which
is not recoverable from an assembly. The seven very major errors of Claude Code on this
drug comprise those three isolates plus four whose carbapenemase its own output had named;
the four of Codex CLI comprise the three plus one; the rule made exactly the three it could
not avoid.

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

![Laboratory category by determinant class](results/figures/figure3.png)

**Figure 3.** Meropenem resistance tracked carbapenemase carriage closely, whereas for
trimethoprim/sulfamethoxazole the two folate determinants behaved differently. (**a**)
Meropenem category against carbapenemase status; 17 of the 20 resistant isolates carried a
carbapenemase, and 2 of the 48 isolates carrying only an ESBL or AmpC enzyme were
resistant. (**b**) Trimethoprim/sulfamethoxazole category against folate-pathway
determinants: none of the 5 isolates carrying a sulfonamide determinant alone was
resistant, while 4 of the 5 carrying a trimethoprim determinant alone were, so a rule keyed
on either determinant alone is wrong on one of these groups by construction. Counts beside
each bar are resistant of total. Determinant calls are AMRFinderPlus output; categories are
the laboratory results from BV-BRC.

### 3.8. Sensitivity Analyses

Treating intermediate phenotypes as non-susceptible changes nothing, there being one such
pair in the scored set. Excluding no-calls gives the calls-made-only row of Table 1.
Reinterpretation of phenotypes from MIC values has not been carried out. **[Pending: read
the six Enterobacterales breakpoints off the current EUCAST table, then rerun the analysis;
347 of 553 pairs carry a usable MIC.]**

Stratified by the recorded testing standard (EUCAST 184 pairs, CLSI 176, not stated 179),
every arm scored about five points lower on CLSI-labelled phenotypes. One reading is that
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
rule, by a wide margin, and neither came close to what a laboratory would require. That
should be read against what established genotypic methods achieve on the same criteria,
which is no better: on a far larger sample, AMRFinder failed the same thresholds for all
seven antibiotics examined [2]. Three of the six drugs used here lie outside that panel, so
the comparison rests on the three that do.

One interpretation of the shortfall is that it belongs to the task rather than to the
reasoner, that predicting a phenotype from an assembly has a ceiling under which every arm
sits. The present data do not support it. The ceiling is real: about a third of each arm's
missed resistance was invisible in the assembly, and at meropenem the three isolates
without a carbapenemase are irreducible. The ceiling is nonetheless lower than the error
rate and so cannot account for it. Most of what was missed had already been reported by the
agent's own tool, in output the agent had read.

The very major error rate is the governing number. A susceptible call against a resistant
organism is the error that reaches the patient, and at 5–7% these methods sit three to four
times above the limit set for a device measuring the same quantity.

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
analysis is post hoc, widening the agreement intervals by about a fifth without changing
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
pre-registration carries no third-party timestamp. **[Pending: deposit with a DOI.]**

### 4.6. What Would Have to Change

For genome-based prediction by agent to be usable clinically, the very major error rate
would have to fall by roughly a factor of four, and that is the smaller problem. The larger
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

Agentic assistants reading bacterial genomes produced susceptibility calls that agreed with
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

The protocol, the deviation log, the analysis code, the agents' predictions and command
logs, the per-isolate determinant reports and every results table are available in the
project repository with a checksum manifest. **[Pending: archive deposit and DOI.]**

## Author Contributions

Conceptualization, S.E.; methodology, S.E.; software, S.E.; formal analysis, S.E.;
investigation, S.E.; validation, H.G. and N.T.K.; data curation, S.E.; writing—original
draft preparation, S.E.; writing—review and editing, S.E., H.G. and N.T.K.; visualization,
S.E.; supervision, S.E.; project administration, S.E. H.G. and N.T.K. served as the two
blinded adjudicators of the hallucination screen, were not involved in building the screen
or in running the agents, and were not shown which arm produced any candidate. All authors
have read and agreed to the published version of the manuscript.

## Funding

**[Pending.]**

## Institutional Review Board Statement

Not applicable. The study used no human subjects and no identifiable patient data.

## Informed Consent Statement

Not applicable.

## Data Availability Statement

All genomes and susceptibility records are from BV-BRC, a public repository. The analysis
code, predictions, command logs and results tables are in the project repository. The
reference phenotype table and the code-to-genome key are held outside that repository while
agent runs continue and are released with the archive deposit. **[Pending: DOI.]**

## Use of Artificial Intelligence

The subject of this study is agentic AI assistants, and such assistants were also used in
conducting it. Two of the three evaluated arms are commercial AI coding assistants. An AI
assistant was additionally used to write analysis code and to draft and revise this
manuscript. All numerical results are produced by the committed analysis scripts, and no
figure reported here was entered by hand. Because one evaluated arm is a Claude model, no
model adjudicated the hallucination candidates, and the Claude instance assisting the
analysis took no part in interpreting the two candidate rows it had itself produced once
their arm of origin became known. The authors are responsible for the content of this
article.

## Conflicts of Interest

**[Pending.]**

## References

1. World Health Organization. *WHO Bacterial Priority Pathogens List, 2024*; World Health Organization: Geneva, Switzerland, 2024. **[Pending: cite the report with its own publication date and ISBN rather than the news release.]**
2. Lipworth, S.; Crook, D.; Walker, A.S.; Peto, T.; Stoesser, N. Exploring uncatalogued genetic variation in antimicrobial resistance gene families in *Escherichia coli*: an observational analysis. *Lancet Microbe* **2024**, *5*, 100913. https://doi.org/10.1016/S2666-5247(24)00152-6
3. Wilke, M.A.P.; Mataseje, L.F.; Lerminiaux, N.; et al. Genomic prediction of antimicrobial resistance in priority healthcare pathogens using Staramr. *Microbiol. Spectr.* **2026**, *14*, e0165226. https://doi.org/10.1128/spectrum.01652-26
4. Caroff, N.; Espaze, E.; Gautreau, D.; Richet, H.; Reynaud, A. Analysis of the effects of −42 and −32 *ampC* promoter mutations in clinical isolates of *Escherichia coli* hyperproducing AmpC. *J. Antimicrob. Chemother.* **2000**, *45*, 783–788. https://doi.org/10.1093/jac/45.6.783
5. Bagel, S.; Hüllen, V.; Wiedemann, B.; Heisig, P. Impact of *gyrA* and *parC* mutations on quinolone resistance, doubling time, and supercoiling degree of *Escherichia coli*. *Antimicrob. Agents Chemother.* **1999**, *43*, 868–875. https://doi.org/10.1128/AAC.43.4.868
6. Giske, C.G.; Bressan, M.; Fiechter, F.; Hinic, V.; Mancini, S.; Nolte, O.; Egli, A. GPT-4-based AI agents—the new expert system for detection of antimicrobial resistance mechanisms? *J. Clin. Microbiol.* **2024**, *62*, e0068924. https://doi.org/10.1128/jcm.00689-24
7. Ellington, M.J.; Ekelund, O.; Aarestrup, F.M.; et al. The role of whole genome sequencing in antimicrobial susceptibility testing of bacteria: report from the EUCAST Subcommittee. *Clin. Microbiol. Infect.* **2017**, *23*, 2–22. https://doi.org/10.1016/j.cmi.2016.11.012
8. Samuelsen, Ø.; López-Causapé, C.; Aarestrup, F.M.; et al. The role of whole genome sequencing in antimicrobial susceptibility prediction of bacteria: 2025 update from the EUCAST Subcommittee. *Clin. Microbiol. Infect.* **2026**, *32* (Suppl. 7), S1–S34. https://doi.org/10.1016/j.cmi.2026.05.012
9. Feldgarden, M.; Brover, V.; Gonzalez-Escalona, N.; et al. AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci. Rep.* **2021**, *11*, 12728. https://doi.org/10.1038/s41598-021-91456-0
10. Atil, B.; Aykent, S.; Chittams, A.; et al. Non-determinism of "deterministic" LLM settings. *arXiv* **2025**, arXiv:2408.04667.
11. Chen, L.; Zaharia, M.; Zou, J. How is ChatGPT's behavior changing over time? *arXiv* **2023**, arXiv:2307.09009.
12. Fa, D.; Čuljak, M.; Pandža, B.; Čupić, M. BioAgent Bench: an AI agent evaluation suite for bioinformatics. *arXiv* **2026**, arXiv:2601.21800.
13. De Vito, A.; Geremia, N.; Russo, A.; Colpani, A.; Vaira, L.A.; Madeddu, G. Reproducibility of AI-generated antibiotic recommendations in standardised clinical scenarios: a proof-of-concept experimental study. *Int. J. Antimicrob. Agents* **2026**, *67*, 107881. https://doi.org/10.1016/j.ijantimicag.2026.107881
14. Liu, X.; Yang, X.; Li, Z.; Li, P.; He, R. AgentHallu: benchmarking automated hallucination attribution of LLM-based agents. *arXiv* **2026**, arXiv:2601.06818.
