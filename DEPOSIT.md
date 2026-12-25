# Archive deposit

The manuscript cites a DOI in four places and has none. This file holds everything needed
to mint one, so that depositing is a matter of uploading a zip and pasting fields rather
than composing anything new.

Build the zip first:

    bash scripts/deposit.sh

It refuses to build from a tree with uncommitted or unpushed changes, verifies `archive/`
against its checksum manifest, and adds the reference phenotype table and the blinding key
from `~/amr_gizli` under `reference/`, which is the release the Data Availability statement
promises.

## Metadata

**Title**

    Agentic command-line assistants predicting antimicrobial susceptibility from
    Escherichia coli genomes: protocol, data and analysis code

**Authors**

    Eslamkhah, Sajjad — Biruni University, BAMER, Istanbul, Türkiye
    Gülmez, Hakan — Biruni University, BAMER, Istanbul, Türkiye
    Taşkale Karatuğ, Neslihan — Biruni University, BAMER, Istanbul, Türkiye

**Resource type** — Dataset (the zip is protocol, data and code together, and Zenodo's
"Software" type would describe only part of it)

**Description**

    The frozen protocol, deviation log, analysis code, agent predictions and command
    logs, per-isolate determinant reports and results tables for a study comparing two
    agentic command-line assistants, a frozen determinant-mapping rule and ResFinder
    4.7.3 against laboratory susceptibility categories for 118 Escherichia coli isolates
    from BV-BRC.

    The protocol was frozen before any scored run; its state at that point is the
    repository tag protocol-v1.0, and every change made afterwards is recorded with its
    date and reason in PROTOCOL.md section 12. This deposit also contains the reference
    phenotype table and the code-to-genome key, which were held outside the repository
    while the agent runs continued so that an agent able to read outside its working
    directory could not reach the answers it was being scored against.

**Related identifiers**

    is supplement to    https://github.com/Sajjadeslamkhah/llm-amr-benchmark
    is supplement to    https://github.com/Sajjadeslamkhah/llm-amr-benchmark/releases/tag/protocol-v1.0
    is supplement to    the article, once it has a DOI

**Keywords**

    antimicrobial resistance; antimicrobial susceptibility testing; genotype-phenotype
    prediction; whole-genome sequencing; large language models; agentic systems;
    benchmarking; Escherichia coli

**Version** — 1.0.0

**Language** — English

## The one field no script should fill in

**Licence.** Zenodo requires one and the choice has legal effect, so it is yours to make.
Two conventional options:

- **CC BY 4.0** for the whole deposit. Simple, matches what MDPI applies to the article,
  and lets anyone reuse the data and code with attribution.
- **CC BY 4.0 for the data and text, MIT for the code.** More precise, since a code
  licence answers questions a content licence does not, but it means stating in the
  description which directories each covers.

The repository currently carries no LICENSE file either. Whichever you choose, add it
there too, so the deposit and the repository do not disagree.

## After publishing

The DOI replaces four `[Pending]` markers in `manuscript/MANUSCRIPT_MDPI.md`:

| Section | What the sentence needs |
|---|---|
| 2 (end of the protocol paragraph) | the deposit DOI, as the third-party timestamp for the frozen protocol |
| 4.5 | the same DOI, in the sentence saying the pre-registration carries no timestamp |
| Supplementary Materials | the DOI of the archive |
| Data Availability | the DOI, in the sentence releasing the reference table and the key |

Send the DOI and these are written in.

## What a reviewer will check, and what they will find

The deposit is dated after the protocol freeze, and says so. A timestamp created in
December 2026 does not prove a protocol was frozen in November 2026; what it proves is
that nothing has changed since the deposit. The release note on `protocol-v1.0` states
this plainly rather than leaving a reader to work it out, and the deviation log carries
every change with its date. That is the honest strength of the claim, and overstating it
is the one thing that would turn a careful record into a liability.
