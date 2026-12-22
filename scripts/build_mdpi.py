"""Build the submission .docx by writing the manuscript into the journal's own template.

The template carries no standard Heading styles, only its own named ones (MDPI12title,
MDPI21heading1, ...), so a reference-doc conversion would leave every paragraph in Normal.
The body is therefore generated as WordprocessingML that names those styles directly, and
every other part of the package — styles, numbering, theme, fonts, headers, footers and
their images — is carried over from the template untouched, including the final sectPr so
that page size, margins and the running head survive.
"""
import re
import shutil
import sys
import zipfile
from pathlib import Path

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def esc(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def runs(text: str) -> str:
    """Inline <sup>, **bold**, *italic* and `code`; everything else is a plain run.

    Superscripts are split off before the emphasis pass: an author line is wrapped in **
    as a whole, so a single emphasis pass would swallow the sup tags inside it as text.
    """
    text = text.replace("\\*", "\u0001")
    pieces, pos = [], 0
    for m in re.finditer(r"<sup>(.+?)</sup>", text):
        if m.start() > pos:
            pieces.append((False, text[pos:m.start()]))
        pieces.append((True, m.group(1)))
        pos = m.end()
    if pos < len(text):
        pieces.append((False, text[pos:]))

    out = []
    for sup, chunk in pieces:
        if sup:
            out.append(("s", chunk))
            continue
        q = 0
        for m in re.finditer(r"\*\*(.+?)\*\*|(?<!\*)\*([^*]+?)\*(?!\*)|`([^`]+?)`", chunk):
            if m.start() > q:
                out.append(("", chunk[q:m.start()]))
            if m.group(1) is not None:
                out.append(("b", m.group(1)))
            elif m.group(2) is not None:
                out.append(("i", m.group(2)))
            else:
                out.append(("c", m.group(3)))
            q = m.end()
        if q < len(chunk):
            out.append(("", chunk[q:]))

    xml = []
    for kind, piece in out:
        if not piece:
            continue
        pr = {"b": "<w:b/>", "i": "<w:i/>",
              "s": '<w:vertAlign w:val="superscript"/>',
              "c": '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/>'}.get(kind, "")
        rpr = f"<w:rPr>{pr}</w:rPr>" if pr else ""
        xml.append(f'<w:r>{rpr}<w:t xml:space="preserve">'
                   f'{esc(piece).replace(chr(1), "*")}</w:t></w:r>')
    return "".join(xml)


def para(style: str, text: str = "") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{runs(text)}</w:p>'


def table(rows: list[list[str]]) -> str:
    """Three-line table in the template's own table style; first row is the header."""
    cols = max(len(r) for r in rows)
    width = int(9000 / cols)
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for _ in range(cols))
    body = []
    for i, row in enumerate(rows):
        cells = []
        for j in range(cols):
            cell = row[j] if j < len(row) else ""
            content = runs(f"**{cell}**") if i == 0 else runs(cell)
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="MDPI42tablebody"/></w:pPr>'
                f'{content}</w:p></w:tc>')
        hdr = "<w:trPr><w:tblHeader/></w:trPr>" if i == 0 else ""
        body.append(f"<w:tr>{hdr}{''.join(cells)}</w:tr>")
    return (f'<w:tbl><w:tblPr><w:tblStyle w:val="MDPI41threelinetable"/>'
            f'<w:tblW w:w="0" w:type="auto"/></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{"".join(body)}</w:tbl>')


IMAGES: list[tuple[str, Path]] = []   # (relationship id, file) in insertion order
BASE = Path(".")                      # figure paths in the markdown resolve against this
EMU_PER_IN = 914400
FIGURE_DPI = 400
BODY_WIDTH_IN = 10466 / 1440          # page width less margins, from the template's sectPr


def drawing(path: Path) -> str:
    """An inline picture at the size it was drawn for.

    The figures are drawn at 400 dpi to a width that already fits the body measure, and
    their smallest type is set for that width; scaling them down in the document would
    put it under the 7 pt floor, so the width is taken from the file and only capped.
    """
    from struct import unpack
    raw = path.read_bytes()
    px_w, px_h = unpack(">II", raw[16:24])       # PNG IHDR
    cx = int(min(px_w / FIGURE_DPI, BODY_WIDTH_IN) * EMU_PER_IN)
    cy = int(cx * px_h / px_w)
    rid = f"rIdFig{len(IMAGES) + 1}"
    IMAGES.append((rid, path))
    n = len(IMAGES)
    return (
        '<w:p><w:pPr><w:pStyle w:val="MDPI52figure"/></w:pPr><w:r><w:drawing>'
        f'<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        f'distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{900 + n}" name="Figure {n}"/><wp:cNvGraphicFramePr/>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{900 + n}" name="Figure {n}"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill>'
        f'<a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="{rid}"/>'
        '<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


BACKMATTER = ("Supplementary Materials", "Author Contributions", "Funding",
              "Institutional Review Board Statement", "Informed Consent Statement",
              "Data Availability Statement", "Use of Artificial Intelligence",
              "Conflicts of Interest", "Acknowledgments")


def build(md: str) -> str:
    lines = md.split("\n")
    out, i, in_refs = [], 0, False
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip() or line.strip() == "---":
            i += 1
            continue

        if line.startswith(">"):
            # a quoted block is content here, not an aside: the task prompt is reproduced
            # as one, so its paragraphs and its fenced code are both kept
            block, fenced = [], False
            while i < len(lines) and lines[i].startswith(">"):
                text = re.sub(r"^>\s?", "", lines[i])
                if text.strip().startswith("```"):
                    fenced = not fenced
                    block.append(("", None))
                else:
                    block.append((text, fenced))
                i += 1
            buf, mono = [], False
            for text, in_code in block:
                if text.strip() and in_code == mono:
                    buf.append(text if mono else text.strip())
                    continue
                if buf:
                    joined = "\n".join(buf) if mono else " ".join(buf)
                    out.append(para("MDPI32textnoindent",
                                    f"`{joined}`" if mono else joined))
                buf, mono = ([text] if text.strip() else []), bool(in_code)
            if buf:
                joined = "\n".join(buf) if mono else " ".join(buf)
                out.append(para("MDPI32textnoindent", f"`{joined}`" if mono else joined))
            continue

        if line.startswith("*Article*"):
            out.append(para("MDPI11articletype", "Article"))
        elif line.startswith("# "):
            out.append(para("MDPI12title", line[2:].strip()))
        elif line.strip() == "## Abstract":
            pass
        elif line.startswith("## References"):
            out.append(para("MDPI21heading1", "References"))
            in_refs = True
        elif line.startswith("## "):
            head = line[3:].strip()
            style = "MDPI62backmatter" if head in BACKMATTER else "MDPI21heading1"
            out.append(para(style, head))
        elif line.startswith("### "):
            out.append(para("MDPI22heading2", line[4:].strip()))
        elif line.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", line.strip())
            out.append(drawing(BASE / m.group(1)))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(table(rows))
            continue
        elif in_refs and re.match(r"^\d+\.\s", line):
            body = re.sub(r"^\d+\.\s", "", line)
            num = re.match(r"^(\d+)\.", line).group(1)
            out.append(para("MDPI81references", f"{num}. {body}"))
        elif line.startswith("**Keywords:**"):
            out.append(para("MDPI18keywords", line.replace("**Keywords:**", "Keywords:")))
        elif line.startswith("**Abstract") or line.startswith("**Background/Objectives:**"):
            buf = [line]
            while i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].startswith(("**Keywords", "#", "|")):
                i += 1
                buf.append(lines[i].strip())
            out.append(para("MDPI17abstract", "Abstract: " + " ".join(buf)))
        else:
            buf = [line]
            while i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].startswith(("#", "|", ">")):
                i += 1
                buf.append(lines[i].strip())
            text = " ".join(buf)
            if text.startswith("**Figure"):
                out.append(para("MDPI51figurecaption", text))
            elif text.startswith("**Table"):
                out.append(para("MDPI41tablecaption", text))
            elif text.startswith("<sup>") or text.startswith("Correspondence:"):
                out.append(para("MDPI16affiliation", text))
            elif re.match(r"^\*\*.+\*\*$", text) and "," in text:
                out.append(para("MDPI13authornames", text.strip("*")))
            else:
                out.append(para("MDPI31text", text))
        i += 1
    return "".join(out)


def main() -> None:
    global BASE
    template, md_path, out_path = (Path(a) for a in sys.argv[1:4])
    BASE = md_path.resolve().parent.parent   # the repository root
    md = md_path.read_text()
    with zipfile.ZipFile(template) as z:
        doc = z.read("word/document.xml").decode("utf-8")
        parts = {n: z.read(n) for n in z.namelist()}

    m = re.search(r"<w:sectPr\b.*?</w:sectPr>", doc, re.S)
    sect = m.group(0) if m else ""
    new_doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               f'<w:document {NS}><w:body>{build(md)}{sect}</w:body></w:document>')

    rels = parts["word/_rels/document.xml.rels"].decode("utf-8")
    added = "".join(
        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
        f'officeDocument/2006/relationships/image" Target="media/{rid}.png"/>'
        for rid, _ in IMAGES)
    parts["word/_rels/document.xml.rels"] = rels.replace(
        "</Relationships>", added + "</Relationships>").encode("utf-8")
    for rid, src in IMAGES:
        parts[f"word/media/{rid}.png"] = src.read_bytes()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, new_doc.encode("utf-8") if name == "word/document.xml" else data)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
