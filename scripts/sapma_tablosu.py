"""Emit the deviation table for the supplement straight from PROTOCOL.md section 12.

A hand-written copy of the log drifts from the log, and this one is the study's own
evidence of how it was run. The table is therefore generated: each row carries the entry's
date, whether it was made before or after outcome data had been seen, the protocol sections
it touches, and the entry's own first sentence.

Usage: python3 scripts/sapma_tablosu.py > /dev/null   (prints the markdown table)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| (20\d{2}-\d{2}-\d{2})([^|]*)\|\s*([^|]*?)\s*\|\s*(.*?)\s*\|", re.M)


def first_sentence(text: str) -> str:
    """The entry's opening claim, with the bold markers and any trailing detail removed."""
    text = text.strip()
    bold = re.match(r"\*\*(.+?)\*\*", text, re.S)
    if bold:
        return " ".join(bold.group(1).split())
    # entries written without a bold opening: take up to the first full stop that ends a
    # sentence rather than an abbreviation or a version number
    m = re.match(r"(.+?[.!?])(?:\s|$)", text, re.S)
    return " ".join((m.group(1) if m else text[:200]).split())


def rows() -> list[tuple[str, str, str, str]]:
    log = (ROOT / "PROTOCOL.md").read_text()
    out = []
    for date, qualifier, sections, body in ROW.findall(log):
        seen = "before" if "pre-freeze" in qualifier else "after"
        out.append((date, seen, sections.replace("s", "").strip(), first_sentence(body)))
    return out


def main() -> None:
    data = rows()
    if not data:
        sys.exit("no deviation entries parsed from PROTOCOL.md")
    print("| Date | Outcome data seen | Protocol section | Deviation |")
    print("|---|---|---|---|")
    for date, seen, sections, what in data:
        print(f"| {date} | {seen} | {sections} | {what} |")
    print(f"\n{len(data)} entries.", file=sys.stderr)


if __name__ == "__main__":
    main()
