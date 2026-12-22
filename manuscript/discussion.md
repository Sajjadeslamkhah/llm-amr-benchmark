# Discussion

> Draft. The hallucination categories are a post-hoc operationalisation of a
> pre-registered taxonomy: the taxonomy was fixed before the runs, the screen that applies
> it was rewritten after arm-level output had been seen, and both facts are stated
> wherever its counts appear. Items still open are marked <mark>**[Pending]**</mark>. Every
> figure cited here is in `manuscript/results_notes.md` with the file it came from.

## What this study found

Two agentic command-line assistants, given only an assembled *E. coli* genome and a list
of six antibiotics, chose and ran their own tools and returned a susceptible or resistant
call for each pair. Both agreed with the laboratory phenotype more often than a
pre-registered rule applied to AMRFinderPlus output, and the margin is large and
significant. Neither was close to the agreement and error rates a laboratory would
require before using such a result.

The three findings that bear on whether this approach could be used are these.

**Neither agent fabricated what its tools reported.** No determinant was reported for an
isolate whose own tool output did not contain it, and no command was claimed that the
execution log does not show, with the comparison possible for every one of the 708
predictions per arm. These two categories returned no candidates at all, so no
adjudication was needed and none could change them: what bounds a zero here is the
sensitivity of the screen that produced it, not a reader's verdict, and we bound it by
having one replicate per arm read end to end against the screen's output. The screen
carries positive controls that fire — a determinant absent from the isolate's own output,
a claimed command missing from the log, an invented threshold — so the zeros are the
result of looking rather than of not looking.

The two categories that did return candidates were adjudicated by two readers who did not
see which arm produced which row. Four candidate determinants were put to them; both
readers rejected all four independently, each as a determinant that exists in the
literature under a naming convention the catalogue does not use. Two candidate threshold
statements remain open at the time of writing.

This is not what the literature on language-model reliability would lead one to expect,
and it matters for how such a system would be supervised: the failure mode here is not
invention but interpretation. The determinants the agents listed were really there; what
they concluded from them was sometimes wrong.

**Neither agent volunteered enough uncertainty for it to be useful.** The task we froze
asks for a susceptible or resistant call, a no-call, and free-text evidence. It does not
ask for a confidence marker, so what follows is about uncertainty the agents offered
unprompted, not about uncertainty they were asked for. Claude marked six of 552 calls as
uncertain, none of them among its 16 very major errors. GPT marked none of the calls it
made, expressing doubt instead by declining 16 pairs, of which only two were resistant.

Six flags is too few to test calibration: were flagging unrelated to error, the expected
number of very major errors among them would be 0.17, so observing none is the likely
outcome either way and carries almost no information. The honest statement is narrower
than the one a reader might want. Unprompted, neither agent produced a confidence signal
dense enough to triage which calls a laboratory should verify. Whether an elicited one
would work is a question this design cannot answer, and the way to answer it is to re-run
the subset with a required per-call confidence field.

**Agreement was not the same tool a week later.** That nominally deterministic
language-model output varies between runs is established generally,<sup>Atil2025</sup> for
coding-agent harnesses on bioinformatics tasks,<sup>Fa2026</sup> and within antimicrobial
decision support, where twelve scenarios submitted 100 times each showed reproducibility
and clinical correctness moving independently;<sup>DeVito2026</sup> that a model's
behaviour changes behind a fixed interface over months is equally
established.<sup>Chen2023</sup> What follows is an instance of both in per-drug
susceptibility calls, not a new phenomenon. GPT's three replicates on the
reproducibility subset split 1 against 2-and-3: the later two agree with each other
exactly and both differ from the first on the same eight pairs, from eight distinct
isolates, every one of them moving toward the laboratory result. Claude shows no such
shift.

The harness version, prompt and isolate set were identical across those replicates. The
batch composition was not, and an earlier version of this paper said it was. Replicate 1
is the corresponding slice of the full run, so each subset isolate sat in a batch of ten
mixed with the other 78; replicates 2 and 3 ran the subset alone, in batches of ten subset
isolates. For a system whose output depends on what else is in its session, that is a
first-order alternative explanation, so we tested it: a fourth replicate was run with
replicate 1's composition restored and only the date changed. It sides with replicates 2
and 3 on six of the eight pairs, with replicate 1 on one, and lands on a third answer on
one. Composition accounts for at most one pair of the eight.

The timing contrast survives the same test and is now matched. Over the twelve full-run
batches of each, GPT's median fell from 426 seconds in replicate 1 to 290 in replicate 4,
while Claude's was 544 and 543 — the same machine, the same composition, the same night.
That rules out the hardware and the hour; it does not rule out load varying on the
vendor's side, which no design available to us can.

Something served by that command-line tool changed between 15 and 21 November. We cannot
say that the model changed, because no model identifier is recorded for that arm, and that
is the point rather than a gap in it: the change is visible and its cause is not.

## Measured against what a laboratory would require

No arm met the FDA criteria for an antimicrobial susceptibility test device. Both agents
cleared the agreement criterion; all three arms failed both error criteria. Claude's major
error rate was 3.18% against a 3% limit — a verdict that one call in 314 would reverse, and
an interval that contains the limit, so it is reported as a point estimate falling just
above the line rather than as a near miss with a decimal attached. Its very major error
rate failed by a wide margin under either interval.

That result should be read against what established genotypic methods achieve on the same
criteria, which is not better. In 8,555 of 9,001 *E. coli* genomes that had linked
susceptibility results, AMRFinder failed the FDA major- and very-major-error thresholds for all seven
antibiotics examined, with ampicillin at a very major error rate of 9.2% and ciprofloxacin
at a major error rate of 18.2% at default thresholds.<sup>Lipworth2024</sup> Three of our
six drugs — cefotaxime, meropenem and trimethoprim-sulfamethoxazole as a combination —
have no counterpart in that panel, so the comparison rests on the three that do. The agents
here are therefore not failing a bar that genotype-based prediction otherwise clears; they
are in the same band as the field, on a sample two orders of magnitude smaller.

A tempting reading of that is that the shortfall belongs to the task rather than to the
reasoner — that predicting a phenotype from an assembly has a ceiling, and every arm sits
under it. Our own data do not support it. For each pair scored as a very major error we
asked whether AMRFinderPlus had reported, for that isolate, any determinant whose class or
subclass bears on that drug: whether anything was visible to be reasoned from. For
Claude 11 of 16 very major errors were on isolates where something was, for GPT 8 of 13,
and for the rule 8 of 13. About a third of each arm's missed resistance was invisible in
the assembly; the rest was reported in the output the agent itself had generated and read.

The ceiling is real and it is lower than the error rate, so it cannot account for the
error rate. Both parts of that matter, and the second is the one this study is positioned
to say.

The very major error rate is the number that governs. A call of susceptible against a
resistant organism is the error that reaches the patient, and at 5-7% these methods are
three to four times above the limit set for a device measuring the same quantity. Within
that, meropenem is the worst case: 35% of reference-resistant meropenem pairs were called
susceptible by Claude (7 of 20, 95% CI 18.1-56.7%) and 20% by GPT (4 of 20, 8.1-41.6%).
Those intervals overlap almost entirely and no comparison between the arms is supported at
this denominator; what the point estimates say is that both arms were at their worst on the
drug where a missed call is least recoverable.

Meropenem is also where the ceiling argument is easiest to make and where our data refuse
it most clearly. Seventeen of the 20 meropenem-resistant isolates carried a carbapenemase:
twelve a strong one (KPC, NDM, VIM or IMP), four another enzyme in the catalogue's
carbapenem subclass, one OXA-48-like. Only three carried none, and in *E. coli* the usual
route to carbapenem non-susceptibility without one — an ESBL or AmpC together with porin
loss — is not recoverable from an assembly by AMRFinderPlus or by anything built on it.
Those three are the irreducible part. Claude's seven very major errors here are those three
plus four isolates whose carbapenemase its own tool output named; GPT's four are the three
plus one. The frozen rule, which fires on the carbapenem subclass and asks nothing further,
made exactly the three it could not avoid.

These criteria were written for devices measuring a phenotype against a reference method,
and genotype-based prediction is a different task with a different error structure. They
are not a standard this study is held to. They are, however, the criteria a laboratory
would reach for, and the gap is not marginal.

## The comparison between the two agents is a comparison of caution

On the pre-registered primary analysis Claude agrees more often than GPT by 3.08
percentage points (95% CI from resampling isolates, 1.44 to 4.96). On the 536 pairs both
arms actually called, no difference was detected. The entire gap is GPT's 16 abstentions,
which the primary analysis scores as errors.

"No difference was detected" is not "the two are the same", and the distinction matters
because only eight discordant pairs remain once abstentions are set aside. What that
comparison can exclude is a question of interval rather than of p-value.
<mark>**[Pending: the calls-made-only comparison needs its paired difference and
isolate-level interval, from `scripts/kumelenme.py` restricted to that subset.]**</mark>

Which analysis is the right one depends on the use. For a screening application where
every isolate must receive a call, an abstention is a failure and the primary analysis is
the relevant one. For a laboratory willing to run conventional testing on the pairs an
agent declines, abstention is the desirable behaviour and the second analysis is. The two
agents differ in a design choice, not in capability, and GPT's methods file states the
choice explicitly: an isolated determinant "is assigned NA because clinical resistance is
uncertain."

The practical lesson is about benchmark construction rather than about either agent. A
scoring rule that treats "I don't know" as a wrong answer will rank the agent that always
answers above the agent that sometimes declines, whatever their accuracy. Reporting one
number would have produced a finding that the other number contradicts.

Abstention was not free here. All six of the pairs GPT both flagged and declined have a
susceptible laboratory result, so answering susceptible would have been right on all six;
of its 16 abstentions in total, two were resistant. On this sample, declining cost more
correct answers than it averted serious errors.

## What the reference arm does and does not show

The reference arm is a rule we wrote and froze, applied to AMRFinderPlus output. It is not
AMRFinderPlus's own prediction: the tool reports the determinants it detects and makes no
phenotypic claim. **No comparison in this study supports a statement that the agents
outperform AMRFinderPlus.**

The rule's failure for ampicillin makes the point concrete. Because a beta-lactam
determinant of any kind implied resistance, and nearly every *E. coli* carries one, the
rule called all 26 phenotypically susceptible isolates resistant. Claude called all 26
correctly. What separates them is not detection — both saw the same genes — but knowing
that a chromosomal *blaEC* at basal expression does not confer clinical ampicillin
resistance while an acquired *blaTEM-1* does. That distinction is exactly what a
class-level mapping cannot encode and what the agents supplied.

Two further places where the rule fails by construction emerged when we cross-tabulated
its inputs against the laboratory result, and both have the same shape.

For trimethoprim-sulfamethoxazole the rule requires a trimethoprim element and a
sulfonamide element together, on the stated ground that the combination keeps working when
one component is compromised. The EUCAST category for Enterobacterales is set on the
trimethoprim component, so that ground is wrong, and our own isolates say so: of the five
carrying an acquired *dfr* alone, four were phenotypically resistant, while none of the
five carrying *sul* alone was. The rule calls all five susceptible. Neither agent called
any of those four susceptible.

For gentamicin the rule matches whole tokens in the subclass field and, by a pre-specified
decision, discards the generic aminoglycoside subclass as uninformative. That decision is
right for the *aadA*, *aph(3')* and *aac(6')-Ib-cr* determinants it was written to exclude,
which spare gentamicin. It is wrong for the 16S rRNA methyltransferases, which sit in that
generic subclass and confer resistance to every aminoglycoside including gentamicin. Both
of the rule's gentamicin very major errors on isolates with a visible determinant are of
this kind, one carrying *rmtB1* and one *rmtC*. Neither agent made a gentamicin very major
error at all.

We report the rule as it ran rather than repairing it after seeing the result. A rule
rewritten once the numbers are known is not a pre-registered comparator, and the failures
are informative in themselves. All three are the same failure: a mapping from determinant
class to phenotype cannot express that the same class means different things depending on
which member of it is present, or on how much of it is expressed. That is what the agents
supplied at ampicillin, at trimethoprim-sulfamethoxazole and at gentamicin — and what
neither they nor the rule could supply at meropenem, where the crude mapping happens to be
right and the agents reasoned past it.

## Two findings about measurement rather than about models

**A vendor's own agent CLI need not run that vendor's model, and need not record which
model answered.** A third arm was run and withdrawn. Antigravity CLI, used for the Gemini
arm, turns out to list three Flash-tier Gemini variants alongside Claude Sonnet, Claude
Opus and GPT-OSS models; the runs carried no explicit model flag, and the identity of the
model that served them appears in no local record we could find. The arm was therefore
unusable and is reported as withdrawn with its data retained. The same omission, in
milder form, affects the GPT arm, whose drift we can measure but not explain. Anyone
benchmarking agentic tools should pin the model explicitly and capture its identifier
before the run; we did not, and it cost an arm and an explanation.

**A mechanical hallucination screen can manufacture differences between vendors.** A
human-adjudicated taxonomy of agent hallucinations already exists, with five categories and
fourteen subcategories across five domains,<sup>Liu2026</sup> so the taxonomy used here is a
domain instantiation rather than a new framework. The point that follows is about its
mechanical implementation. Our
first implementation produced 114 candidates that were almost entirely artifacts. One
class matters beyond this study: because one harness wraps a shell command across
backslash-continued lines, a single documented command counted as several findings, and
that alone made that arm appear three times worse than the other on the most serious
category. A screen whose candidate counts depend on log formatting cannot support a
comparison between arms. The taxonomy was unchanged; the implementation was rewritten
before any of its output was used, and ten regression tests now pin each artifact.

## Limitations

- **Reference standard.** The phenotypes come from different testing methods and
  standards in versions that differ between submitting studies, and the recorded call is
  used as reported. This bounds the agreement any genotype-based method can reach. The
  stratified analysis shows the strata are not interchangeable: resistance in the
  CLSI-labelled records is less often explained by a detectable determinant, and every
  arm — including the standard-blind rule — does worse there.
- **Memorisation.** The genomes are public and may appear in training data. Blinding
  removed identifiers but cannot remove sequence. Reading the agents' own reasoning,
  which proceeds from the determinants they detected, argues against recall driving the
  result, but does not exclude it.
- **Blinding was weaker than the protocol assumed.** The agents were not confined to
  their workspace. No scored run read the phenotype table or the code-to-genome key, and
  Claude's own report states that it saw those files and did not open them — but the
  control was procedural, not enforced, until the files were moved on 15 November.
- **One run per arm for the primary analysis**, with reproducibility measured on a
  40-isolate subset. Given the GPT drift, a single run fixes a model at a date rather
  than characterising it.
- **Sample.** 118 isolates and 552 pairs, stratified to reach 20 resistant pairs per
  antibiotic. The sample size was set by subscription quota rather than by a precision
  calculation, so the study is powered for pooled description only. Per-antibiotic error
  rates rest on small denominators, no comparison between arms within a drug is
  supported, and the resistant prevalence is not that of any clinical population.
- **The pairs are not independent.** 552 pairs come from 118 isolates, 4.68 each, and an
  isolate's mechanisms act across several drugs at once. Every interval is therefore
  reported both as a Wilson interval over pairs and as a bootstrap over isolates, and
  every comparison between arms carries an isolate-level sign-flip test beside the exact
  McNemar one. Clustering widens the agreement intervals by about a fifth and does not
  change any verdict; the number of distinct isolates behind each discordant set is
  reported so a reader can see why.
- **Adjudication was blinded to the readers, not to us.** The readers never saw which arm
  produced a row. We could have worked it out: the screen's own per-arm outputs give the
  candidate counts for each arm, which is enough to attribute most rows. The key that
  resolves them was in any case opened before the last two rows were settled. Anyone
  repeating this should withhold the per-arm counts from whoever prepares the sheet.
- **Two agents, one harness each, one organism.** Harness and model are not separable in
  this design: what is measured is the agent as a user meets it.
- **Pre-registration without a third-party timestamp.** The freeze is a commit in a
  repository we control. <mark>**[Pending: deposit with a DOI.]**</mark>

## What would have to change

For genome-based prediction by agent to be usable in a clinical workflow, the very major
error rate would have to fall by roughly a factor of four, and that is the smaller
problem. The larger one is that a laboratory needs to know which calls to distrust.
Unprompted, neither agent marked enough of its calls for that to be testable here, and
neither flagged any of the calls that were seriously wrong. Whether an agent asked
directly for a per-call confidence could identify them is open, and it is the single
experiment most worth running next: if it cannot, the only safe deployment is one in which
every call is confirmed conventionally, which removes the reason to use it.

Three requirements follow for anyone who evaluates these systems. Pin and record the
model, because the tool changes under a fixed version string. Report the scoring rule's
treatment of abstention explicitly, because it decides the ranking. And hold constant what
else is in the session, because batch composition is part of the input even when the
prompt is not.

## Conclusion

Agentic assistants reading bacterial genomes produced susceptibility calls that agreed
with laboratory results more often than a frozen determinant-mapping rule, and did so
without fabricating what their tools reported. They remain well outside the error limits
that would permit clinical use, they are weakest on carbapenems where a missed call
matters most, and unprompted they marked almost none of their calls as uncertain and none
of the serious errors. Most of the resistance they missed was visible in the output they
had themselves generated, so the shortfall is not a ceiling imposed by the assembly.

The difference between the two agents was a difference in willingness to answer rather
than in accuracy. Where they beat the frozen rule, they did it by knowing that a
determinant class means different things depending on which member is present; where the
rule beat them, its cruder reading of the same evidence happened to be right.

What the study was able to establish about accuracy is bounded by 118 isolates and a
single run per arm. What it establishes about measurement is not. One of three arms could
not be reported because the harness did not record which model answered; one of the two
remaining changed measurably within six days behind a fixed version string, and we can
show the change is not explained by what else was in its session but cannot say what it
was; the screen we built to count fabrication twice manufactured artifacts that its own
test suite passed; and two readers, working separately, found the same defect in it that
we had not. Benchmarking an agentic tool is harder than benchmarking a model, and the
reliability question for this class of tool is at least as much about knowing what was
measured as about how well it performed.
