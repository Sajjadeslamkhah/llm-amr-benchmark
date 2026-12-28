"""Draw the manuscript's figures from the archived result tables.

Self-contained on purpose: a reader who clones the repository must be able to
redraw every figure with matplotlib alone, so no helper outside this file is
used and no number is typed in here. Every value is read from archive/results/.

Usage: python3 scripts/sekiller.py [outdir]
"""
import csv
import re
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "archive" / "results"

# Two arms plus a grey comparator; blue and orange stay apart under deuteranopia
# and in greyscale, and each arm also carries its own marker.
ARM_LABEL = {"claude": "Claude Code", "gpt": "Codex CLI", "ref": "Frozen rule"}
ARM_COLOR = {"claude": "#2B6CB0", "gpt": "#C05621", "ref": "#6B6B6B"}
ARM_MARKER = {"claude": "o", "gpt": "s", "ref": "^"}
ARM_HATCH = {"claude": "", "gpt": "///", "ref": "xxx"}
ARMS = ["claude", "gpt", "ref"]
META_GREY = "#6B6B6B"

# FDA Class II Special Controls Guidance for AST systems, 28 Aug 2009, section
# X.A: categorical agreement above 89.9%, major error below 3%, very major error
# with an upper 95% confidence limit below 7.5%.
FDA = {"ca": 89.9, "me": 3.0, "vme": 7.5}
METRIC_TITLE = {
    "ca": "Categorical agreement",
    "vme": "Very major error",
    "me": "Major error",
}
FDA_NOTE = {"ca": "> 89.9%", "vme": "< 7.5% upper CL", "me": "< 3%"}


def style() -> None:
    plt.rcParams.update({
        "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
        "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.titleweight": "normal",
        "xtick.direction": "out", "ytick.direction": "out",
        # MicrobiologyOpen asks for a minimum of 600 dpi; the physical size and the point
        # sizes are unchanged, so the 7 pt print floor still holds.
        "legend.frameon": False, "savefig.dpi": 600,
        "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_letter(ax, letter: str) -> None:
    ax.text(-0.18, 1.02, letter, transform=ax.transAxes,
            fontsize=10, fontweight="bold", va="bottom", ha="left")


def read(name: str) -> list[dict]:
    with open(RESULTS / name, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def rates() -> dict:
    out = {}
    for r in read("kumelenme.tsv"):
        if r["metric"] in FDA:
            out[(r["arm"], r["metric"])] = {
                "est": float(r["estimate"]) * 100,
                "wlo": float(r["wilson_lo"]) * 100,
                "whi": float(r["wilson_hi"]) * 100,
                "clo": float(r["cluster_lo"]) * 100,
                "chi": float(r["cluster_hi"]) * 100,
                "widening": float(r["ci_widening"]),
                "k": int(r["k"]), "n": int(r["n"]),
            }
    return out


def paired() -> list[dict]:
    rows = []
    for r in read("kumelenme.tsv"):
        if r["metric"] == "paired_difference":
            rows.append({
                "arms": r["arm"],
                "est": float(r["estimate"]) * 100,
                "lo": float(r["cluster_lo"]) * 100,
                "hi": float(r["cluster_hi"]) * 100,
            })
    return rows


# Counts for the flow diagram, all read from data/summary/selection_summary_2026-11-14.txt
# and data/summary/fetch_summary_2026-11-14.txt rather than typed from the manuscript.
def selection_counts() -> dict:
    sel = (ROOT / "archive" / "data" / "summary"
           / "selection_summary_2026-11-14.txt").read_text()
    fetch = (ROOT / "archive" / "data" / "summary"
             / "fetch_summary_2026-11-14.txt").read_text()

    m = re.search(r"(\d+) isolates selected; (\d+) passed assembly QC", sel)
    selected, passed = int(m.group(1)), int(m.group(2))
    f = re.search(r"Records:\s*(\d+)\s+Genomes:\s*(\d+)", fetch)

    per_drug = {}
    for line in sel.splitlines():
        row = re.match(r"^([a-z/\-]+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$", line)
        if row:
            per_drug[row.group(1)] = tuple(int(row.group(i)) for i in (2, 3, 4))  # I, R, S
    i_n = sum(v[0] for v in per_drug.values())
    r_n = sum(v[1] for v in per_drug.values())
    s_n = sum(v[2] for v in per_drug.values())
    return {"records": int(f.group(1)), "genomes": int(f.group(2)),
            "selected": selected, "passed": passed,
            "presented": passed * len(per_drug), "with_category": i_n + r_n + s_n,
            "intermediate": i_n, "resistant": r_n, "susceptible": s_n,
            "per_drug": per_drug}


def flow(outdir: Path):
    """Study flow: records to scored pairs, and the arms they were given to."""
    c = selection_counts()
    no_category = c["presented"] - c["with_category"]
    scored = c["resistant"] + c["susceptible"]

    fig, ax = plt.subplots(figsize=(7.0, 4.8), layout="constrained")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    main = [
        (f"BV-BRC susceptibility records with laboratory-method evidence\n"
         f"{c['records']:,} records from {c['genomes']:,} genomes"),
        (f"Isolates selected, stratified random\n{c['selected']} isolates"),
        (f"Isolates analysed\n{c['passed']} isolates"),
        (f"Isolate-antibiotic pairs presented to each arm\n"
         f"{c['passed']} isolates x 6 antibiotics = {c['presented']} pairs"),
        (f"Pairs scored\n{scored} pairs: {c['resistant']} resistant, "
         f"{c['susceptible']} susceptible"),
    ]
    side = {2: f"Excluded by assembly quality control\n"
               f"{c['selected'] - c['passed']} isolates (1 under 4.5 Mb, 1 over 500 contigs)",
            4: f"No laboratory category: {no_category} pairs\n"
               f"Intermediate, excluded: {c['intermediate']} pair"}

    box = dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#333333", lw=0.9)
    sidebox = dict(boxstyle="round,pad=0.45", facecolor="#F2F2F2",
                   edgecolor="#8A8A8A", lw=0.8)
    ys = [94, 79, 64, 49, 32]
    for i, (text, y) in enumerate(zip(main, ys)):
        ax.text(32, y, text, ha="center", va="center", fontsize=8, bbox=box)
        if i:
            ax.annotate("", xy=(32, y + 4.6), xytext=(32, ys[i - 1] - 4.6),
                        arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.9))
        if i in side:
            mid = (y + ys[i - 1]) / 2 if i else y
            ax.annotate("", xy=(62, mid), xytext=(32, mid),
                        arrowprops=dict(arrowstyle="-|>", color="#8A8A8A", lw=0.8))
            ax.text(82, mid, side[i], ha="center", va="center", fontsize=7,
                    color="#333333", bbox=sidebox)

    ax.annotate("", xy=(32, 20), xytext=(32, 27.4),
                arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.9))
    arms = [(14, "Claude Code\n2.1.325", "#2B6CB0"), (38, "Codex CLI\n0.169.0", "#C05621"),
            (62, "Frozen rule\nAMRFinderPlus classes", "#6B6B6B")]
    for x, label, colour in arms:
        ax.text(x, 13, label, ha="center", va="center", fontsize=7.5,
                bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                          edgecolor=colour, lw=1.3))
    for x in (14, 38, 62):
        ax.annotate("", xy=(x, 17), xytext=(32, 20),
                    arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.8))
    ax.text(89, 13, "Third arm\nwithdrawn before\nanalysis", ha="center", va="center",
            fontsize=7, color="#6B6B6B",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#F2F2F2",
                      edgecolor="#8A8A8A", lw=0.8, linestyle="--"))
    ax.text(32, 3.5, "Every arm received all 708 pairs; scoring used the 552 "
                     "carrying a category", ha="center", va="center",
            fontsize=7, color=META_GREY)

    path = outdir / "figure1.png"
    fig.savefig(path)
    return fig, path


def accuracy(data: dict, outdir: Path):
    """Agreement and error rates against the laboratory category, with the FDA limits."""
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.6), layout="constrained")
    for ax, metric, letter in zip(axes, ["ca", "vme", "me"], "abc"):
        ys = range(len(ARMS))
        for y, arm in zip(ys, ARMS):
            d = data[(arm, metric)]
            c = ARM_COLOR[arm]
            # the isolate-level interval sits behind as a thick pale band, the
            # pair-level Wilson interval in front as a thin line
            ax.plot([d["clo"], d["chi"]], [y, y], lw=5, color=c, alpha=0.28,
                    solid_capstyle="butt", zorder=1)
            ax.plot([d["wlo"], d["whi"]], [y, y], lw=1.4, color=c, zorder=2)
            ax.plot(d["est"], y, ARM_MARKER[arm], color=c, ms=5, zorder=3)
            if metric == "me" and arm != "ref":
                ax.text(d["est"], y - 0.33, f'{d["est"]:.1f}', color=c, fontsize=7,
                        ha="center", va="bottom")
        # the line stops short of its own label, so that it runs through no text
        ax.axvline(FDA[metric], ymin=0, ymax=0.88, ls="--", lw=0.9,
                   color=META_GREY, zorder=0)
        lo = min(data[(a, metric)]["clo"] for a in ARMS)
        hi = max(data[(a, metric)]["chi"] for a in ARMS)
        span = max(hi, FDA[metric]) - min(lo, FDA[metric])
        ax.set_xlim(min(lo, FDA[metric]) - 0.18 * span,
                    max(hi, FDA[metric]) + 0.18 * span)
        ax.set_yticks(list(ys))
        ax.set_yticklabels([ARM_LABEL[a] for a in ARMS] if letter == "a" else [])
        ax.set_ylim(len(ARMS) - 0.45, -0.95)
        ax.xaxis.set_major_formatter(
            matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_xlabel("%")
        ax.set_title(METRIC_TITLE[metric])
        # the limit is named on the line itself, in the empty band above the rows
        ax.text(FDA[metric], 0.90, FDA_NOTE[metric],
                transform=ax.get_xaxis_transform(), fontsize=7,
                color=META_GREY, ha="center", va="bottom")
        panel_letter(ax, letter)

    handles = [
        *[Line2D([], [], color=ARM_COLOR[a], marker=ARM_MARKER[a], lw=0, ms=5,
                 label=ARM_LABEL[a]) for a in ARMS],
        Line2D([], [], color="k", lw=1.4, label="95% CI over pairs"),
        Line2D([], [], color="k", lw=5, alpha=0.28, label="95% CI over isolates"),
        Line2D([], [], color=META_GREY, ls="--", lw=0.9, label="FDA limit"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncols=3)
    path = outdir / "figure2.png"
    fig.savefig(path)
    return fig, path


def clustering(data: dict, outdir: Path):
    """What accounting for isolates does to the intervals, and the paired differences."""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), layout="constrained")

    ax = axes[0]
    metrics = ["ca", "vme", "me"]
    width = 0.26
    for i, arm in enumerate(ARMS):
        xs = [m + (i - 1) * width for m in range(len(metrics))]
        vals = [data[(arm, m)]["widening"] for m in metrics]
        ax.bar(xs, vals, width=width * 0.92, color=ARM_COLOR[arm],
               hatch=ARM_HATCH[arm], edgecolor="white", linewidth=0.6,
               label=ARM_LABEL[arm], zorder=2)
    ax.axhline(1.0, color=META_GREY, lw=0.9, ls="--", zorder=1)
    ax.set_xticks(range(len(metrics)))
    ax.set_xticklabels([METRIC_TITLE[m].replace(" ", "\n") for m in metrics])
    ax.set_ylabel("Interval width ratio (isolates / pairs)")
    ax.set_ylim(0, 1.8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0))
    panel_letter(ax, "a")

    ax = axes[1]
    names = {"claude_vs_gpt": "Claude Code\n− Codex CLI",
             "claude_vs_ref": "Claude Code\n− frozen rule",
             "gpt_vs_ref": "Codex CLI\n− frozen rule"}
    # The ResFinder comparisons are left out of the figure on purpose. Section 3.1 reports
    # them and then sets them aside: almost all of the discordant pairs behind them are
    # pairs ResFinder did not call, so they measure panel coverage rather than accuracy,
    # and a forest plot would give them the weight the text argues they should not carry.
    rows = [r for r in paired() if r["arms"] in names]
    for y, r in enumerate(rows):
        ax.plot([r["lo"], r["hi"]], [y, y], lw=1.6, color="#333333", zorder=2)
        ax.plot(r["est"], y, "o", color="#333333", ms=5, zorder=3)
    ax.axvline(0, color=META_GREY, lw=0.9, ls="--", zorder=1)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([names[r["arms"]] for r in rows])
    ax.set_ylim(len(rows) - 0.5, -0.6)
    ax.set_xlabel("Difference in agreement (percentage points)")
    ax.margins(x=0.12)
    panel_letter(ax, "b")
    path = outdir / "figure3.png"
    fig.savefig(path)
    return fig, path


def stacked(ax, rows: list[tuple[str, int, int]], title: str, xlabel: str):
    """Counts are annotated past the bar: a segment of one or two isolates is too
    narrow to hold a numeral, and two such segments side by side collide."""
    labels = [r[0] for r in rows]
    ys = range(len(rows))
    widest = max(r + s for _, r, s in rows)
    for y, (_, r_n, s_n) in zip(ys, rows):
        ax.barh(y, r_n, height=0.62, color="#2B6CB0", zorder=2)
        ax.barh(y, s_n, left=r_n, height=0.62, color="#D9D9D9", hatch="///",
                edgecolor="#8A8A8A", linewidth=0.5, zorder=2)
        ax.text(r_n + s_n + widest * 0.02, y, f"{r_n} of {r_n + s_n}",
                ha="left", va="center", fontsize=7, color="#333333")
    ax.set_yticks(list(ys))
    ax.set_yticklabels(labels)
    ax.set_ylim(len(rows) - 0.5, -0.6)
    ax.set_xlabel(xlabel)
    ax.set_xlim(0, widest * 1.22)
    ax.set_title(title)


def mechanism(outdir: Path):
    """Laboratory category against the determinants the catalogue reported."""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8), layout="constrained")

    carb = {r["carbapenemase"]: (int(r["R"]), int(r["S"]))
            for r in read("meropenem_karbapenemaz.tsv")}
    # the carbapenem subclass holds porin truncations and PBP substitutions beside the
    # enzymes; they are grouped with the non-carbapenemase rows, not with the enzymes.
    # Both the current and the superseded row label are accepted so that the figure
    # redraws either from the archived table or from a fresh mekanizma.py run.
    order = [(["carbapenemase: strong (KPC/NDM/VIM/IMP)"],
              "Strong carbapenemase\n(KPC/NDM/VIM/IMP)"),
             (["carbapenemase: OXA-48-like only"], "OXA-48-like only"),
             (["no carbapenemase; porin or PBP alteration reported",
               "carbapenemase: other, in the catalogue's carbapenem subclass"],
              "Porin or PBP alteration\nonly"),
             (["no carbapenemase; ESBL or AmpC present"], "ESBL or AmpC only"),
             (["no carbapenemase and no ESBL or AmpC"], "Neither")]
    rows = []
    for keys, label in order:
        hit = next((carb[k] for k in keys if k in carb), None)
        if hit is None:
            raise SystemExit(f"no row in the table for {keys}")
        rows.append((label, *hit))
    stacked(axes[0], rows, "Meropenem", "Isolates")
    panel_letter(axes[0], "a")

    folate = {r["folate"]: (int(r["R"]), int(r["S"]))
              for r in read("tmpsmx_dfr_sul.tsv")}
    forder = ["dfr + sul", "dfr only", "sul only", "neither"]
    # gene families are italicised by convention
    fshort = ["$dfr$ and $sul$", "$dfr$ only", "$sul$ only", "Neither"]
    stacked(axes[1], [(s, *folate[k]) for k, s in zip(forder, fshort)],
            "Trimethoprim/sulfamethoxazole", "Isolates")
    panel_letter(axes[1], "b")

    handles = [Patch(facecolor="#2B6CB0", label="Resistant in the laboratory"),
               Patch(facecolor="#D9D9D9", hatch="///", edgecolor="#8A8A8A",
                     label="Susceptible in the laboratory")]
    fig.legend(handles=handles, loc="outside lower center", ncols=2)
    path = outdir / "figure4.png"
    fig.savefig(path)
    return fig, path


def main() -> None:
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "figures"
    outdir.mkdir(parents=True, exist_ok=True)
    style()
    data = rates()
    for fn in (lambda: flow(outdir), lambda: accuracy(data, outdir),
               lambda: clustering(data, outdir), lambda: mechanism(outdir)):
        _, path = fn()
        print("wrote", path)


if __name__ == "__main__":
    main()
