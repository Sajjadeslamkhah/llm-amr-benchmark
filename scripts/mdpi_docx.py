"""Render the manuscript into the MDPI Antibiotics Word template.

The template's own styles are kept and the body is rebuilt from the Markdown, because
pandoc's reference-doc mechanism maps only its fixed style names and would drop every
MDPI style (MDPI31text, MDPI41tablecaption and the rest) that the journal's production
process keys on.
"""
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "manuscript/antibiotics-template.dot"
MD = ROOT / "manuscript/MANUSCRIPT_MDPI.md"
FIGDIR = ROOT / "results/figures"
OUT = ROOT / "manuscript/Antibiotics_manuscript.docx"
WORK = Path(tempfile.mkdtemp(prefix="mdpi_"))

# Width of the text block in EMU: A4 (11906 twips) less the template's 1701-twip margins,
# converted at 635 EMU per twip. Figures are scaled to this so none overflows the column.
TEXT_WIDTH_EMU = (11906 - 2 * 1701) * 635


def xml_escape(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def runs(text: str, props: str = "") -> str:
    """Inline Markdown to runs. Bold, italic and superscript only; MDPI needs no more.

    Recursive because the markers nest: the author line is bold as a whole and carries
    <sup> affiliation marks inside it, and a flat pass emitted those tags as literal text.
    """
    out = []
    # The split keeps the delimiters so each fragment can be classified by its own marks.
    # Caret notation is readable in Markdown but not typeset: 10^-9 becomes a real
    # superscript here so the p values print as the journal sets them.
    text = re.sub(r"\^(-?\d+)", r"<sup>\1</sup>", text)
    for part in re.split(r"(\*\*\*.+?\*\*\*|\*\*.+?\*\*|\*[^*]+?\*|<sup>.+?</sup>)", text,
                         flags=re.S):
        if not part:
            continue
        if part.startswith("***") and part.endswith("***"):
            out.append(runs(part[3:-3], props + "<w:b/><w:i/>"))
        elif part.startswith("**") and part.endswith("**"):
            out.append(runs(part[2:-2], props + "<w:b/>"))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(runs(part[1:-1], props + "<w:i/>"))
        elif part.startswith("<sup>"):
            out.append(runs(part[5:-6], props + '<w:vertAlign w:val="superscript"/>'))
        else:
            # The template has no character style for code, and the journal sets such
            # terms in ordinary type, so the backticks are dropped rather than shown.
            body = part.replace("\\*", "*").replace("`", "")
            rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
            out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{xml_escape(body)}</w:t></w:r>')
    return "".join(out)


def para(style: str, text: str = "") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{runs(text)}</w:p>'


def table(rows: list[list[str]]) -> str:
    """A three-line table: rule above the header, below it, and below the last row."""
    def border(top: bool, bottom: bool) -> str:
        # The schema fixes the child order as top, left, bottom, right; out of order the
        # file fails validation and Word offers to repair it.
        b = ['<w:tcBorders>']
        b.append('<w:top w:val="single" w:sz="8" w:color="000000"/>' if top
                 else '<w:top w:val="nil"/>')
        b.append('<w:left w:val="nil"/>')
        b.append('<w:bottom w:val="single" w:sz="8" w:color="000000"/>' if bottom
                 else '<w:bottom w:val="nil"/>')
        b += ['<w:right w:val="nil"/>', '</w:tcBorders>']
        return "".join(b)

    ncol = max(len(r) for r in rows)
    width = int(TEXT_WIDTH_EMU / 635 / ncol)  # twips per column, evenly divided
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="MDPItable"/>'
           '<w:tblW w:w="0" w:type="auto"/><w:tblLayout w:type="fixed"/></w:tblPr>'
           '<w:tblGrid>' + f'<w:gridCol w:w="{width}"/>' * ncol + '</w:tblGrid>']
    last = len(rows) - 1
    for i, row in enumerate(rows):
        xml.append("<w:tr>")
        for cell in (row + [""] * (ncol - len(row))):
            body = runs(f"**{cell}**" if i == 0 else cell)
            xml.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>'
                f'{border(top=i == 0, bottom=i in (0, last))}</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="MDPI42tablebody"/></w:pPr>{body}</w:p></w:tc>')
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    # Word merges two adjacent tables unless a paragraph separates them.
    return "".join(xml) + '<w:p><w:pPr><w:pStyle w:val="MDPI33textspaceafter"/></w:pPr></w:p>'


def figure(rid: str, path: Path, idx: int) -> str:
    from PIL import Image
    w, h = Image.open(path).size
    cx = TEXT_WIDTH_EMU
    cy = int(cx * h / w)
    return (f'<w:p><w:pPr><w:pStyle w:val="MDPI52figure"/></w:pPr><w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{900 + idx}" name="Figure {idx}"/>'
            f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{900 + idx}" name="figure{idx}.png"/><pic:cNvPicPr/>'
            f'</pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/>'
            f'</a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/>'
            f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


def main() -> None:
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(WORK)

    lines = MD.read_text(encoding="utf-8").split("\n")
    body: list[str] = []
    media: list[tuple[str, Path]] = []
    i, nfig = 0, 0
    in_front = True

    while i < len(lines):
        ln = lines[i].rstrip()

        if ln.startswith("*Article*"):
            body.append(para("MDPI11articletype", "Article"))
            i += 1
            continue
        if ln.startswith("# "):
            body.append(para("MDPI12title", ln[2:]))
            i += 1
            continue
        if in_front and ln.startswith("**") and "<sup>" in ln:
            body.append(para("MDPI13authornames", ln))
            i += 1
            continue
        if in_front and ln.startswith("<sup>"):
            body.append(para("MDPI16affiliation", ln))
            i += 1
            continue
        if ln == "---":
            i += 1
            continue
        if ln == "## Abstract":
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("**Keywords:"):
                buf.append(lines[i].strip())
                i += 1
            body.append(para("MDPI17abstract", "**Abstract:** " +
                             " ".join(x for x in buf if x)))
            continue
        if ln.startswith("**Keywords:**"):
            buf = [ln]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith("#"):
                buf.append(lines[i].strip())
                i += 1
            body.append(para("MDPI18keywords", " ".join(buf)))
            in_front = False
            continue
        if ln.startswith("### "):
            body.append(para("MDPI22heading2", ln[4:]))
            i += 1
            continue
        if ln.startswith("## "):
            body.append(para("MDPI21heading1", ln[3:]))
            i += 1
            continue
        if ln.startswith("!["):
            nfig += 1
            src = FIGDIR / f"figure{nfig}.png"
            rid = f"rIdFig{nfig}"
            media.append((rid, src))
            body.append(figure(rid, src, nfig))
            i += 1
            continue
        if ln.startswith("**Table "):
            cap = [ln]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith("|"):
                cap.append(lines[i].strip())
                i += 1
            body.append(para("MDPI41tablecaption", " ".join(cap)))
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            body.append(table(rows))
            continue
        if not ln:
            i += 1
            continue

        # A numbered reference occupies one line and the next one starts a new entry, so
        # it is taken alone; the list carries no blank lines and joining ran it together.
        if re.match(r"^\d+\.\s", ln):
            # MDPI81references numbers the list itself, so the Markdown's own "12. " is
            # dropped; left in, every entry came out numbered twice.
            body.append(para("MDPI81references", re.sub(r"^\d+\.\s+", "", ln)))
            i += 1
            continue

        # Everything else is a paragraph: gather its wrapped lines.
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#|\||!\[|\*\*Table |\d+\.\s)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        text = " ".join(buf)
        if text.startswith("**") and text.split("**")[1].rstrip(":") in (
                "Supplementary Materials", "Author Contributions", "Funding"):
            style = "MDPI62backmatter"
        else:
            style = "MDPI31text"
        body.append(para(style, text))

    doc = (WORK / "word/document.xml").read_text(encoding="utf-8")
    sect = re.search(r"<w:sectPr\b.*?</w:sectPr>", doc, re.S).group(0)
    head = doc[:doc.index("<w:body>") + len("<w:body>")]
    new = head + "".join(body) + sect + "</w:body></w:document>"
    (WORK / "word/document.xml").write_text(new, encoding="utf-8")

    # Pictures need a media part and a relationship each.
    (WORK / "word/media").mkdir(exist_ok=True)
    rels_path = WORK / "word/_rels/document.xml.rels"
    rels = rels_path.read_text(encoding="utf-8")
    add = []
    for rid, src in media:
        shutil.copy(src, WORK / "word/media" / src.name)
        add.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                   f'officeDocument/2006/relationships/image" Target="media/{src.name}"/>')
    rels_path.write_text(rels.replace("</Relationships>", "".join(add) + "</Relationships>"),
                         encoding="utf-8")

    ct = WORK / "[Content_Types].xml"
    t = ct.read_text(encoding="utf-8")
    if 'Extension="png"' not in t:
        t = t.replace("<Types ", '<Types ', 1).replace(
            "</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')
        ct.write_text(t, encoding="utf-8")

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(WORK).as_posix())
    print(f"{OUT} yazildi, {len(body)} paragraf, {len(media)} sekil")


if __name__ == "__main__":
    sys.exit(main())
