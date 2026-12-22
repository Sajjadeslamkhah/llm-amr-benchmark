"""The submission manuscript's citations must resolve and must ascend by first appearance.

MDPI numbers references by order of first appearance. Every edit to the Introduction or to
the Discussion can break that silently, and a citation pointing at the wrong paper is the
one defect a reader cannot detect from the text.
"""
import re
from pathlib import Path

import pytest

MS = Path(__file__).resolve().parent.parent / "manuscript" / "MANUSCRIPT_MDPI.md"
CITATION = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


@pytest.fixture(scope="module")
def parts():
    text = MS.read_text()
    body, sep, reflist = text.partition("## References\n")
    assert sep, "no reference list"
    entries = {int(m.group(1)): m.group(2)
               for m in (re.match(r"^(\d+)\.\s+(.*)$", line.strip())
                         for line in reflist.splitlines()) if m}
    return body, entries


def cited_numbers(body: str) -> list[int]:
    out = []
    for m in CITATION.finditer(body):
        out.extend(int(n) for n in m.group(1).split(","))
    return out


def test_every_citation_resolves_to_an_entry(parts):
    body, entries = parts
    missing = sorted({n for n in cited_numbers(body) if n not in entries})
    assert not missing, f"cited with no entry: {missing}"


def test_every_entry_is_cited(parts):
    body, entries = parts
    used = set(cited_numbers(body))
    assert not sorted(set(entries) - used), f"entry never cited: {sorted(set(entries) - used)}"


def test_numbers_are_consecutive_from_one(parts):
    _, entries = parts
    assert sorted(entries) == list(range(1, len(entries) + 1))


def test_first_appearances_ascend(parts):
    body, _ = parts
    seen, expected = set(), 1
    for n in cited_numbers(body):
        if n not in seen:
            assert n == expected, f"reference {n} first appears before {expected}"
            seen.add(n)
            expected += 1


def test_no_unresolved_placeholder_keys(parts):
    body, _ = parts
    assert "[[" not in body, "a reference key was left unrenumbered"
