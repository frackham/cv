"""Build an editable .docx (and optionally .pdf) from a simple Markdown file.

Uses the latest generic CV docx as the template, so fonts, page size, margins
and bullet numbering match the master CV.

Supported Markdown (deliberately small):
  # Title            -> bold line
  ## Section         -> bold, upper-cased section heading (blank line before)
  ### Sub-heading    -> bold line
  - item             -> bullet
  *whole line*       -> italic line
  **bold** inline    -> bold run
  [text](url)        -> clickable hyperlink
  blank line         -> empty paragraph
  other text         -> normal paragraph

Usage:
  python tools/md2docx.py SOURCE.md OUT.docx [--size 20] [--pdf]
  (--size is in half-points: 20 = 10pt, 22 = 11pt)
"""
import argparse
import os
import re
import subprocess
import tempfile
import zipfile
from xml.sax.saxutils import escape

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(REPO, "CV (Fraser Rackham) July 2026.docx")
BULLET_NUM_ID = "1"  # bullet list defined in the template's numbering.xml


def run(text, size, bold=False, italic=False):
    rpr = ""
    if bold:
        rpr += "<w:b/><w:bCs/>"
    if italic:
        rpr += "<w:i/><w:iCs/>"
    rpr += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


LINKS = []  # (rId, url) collected while converting; written to document.xml.rels


def link(text, url, size):
    rid = f"rIdMdLink{len(LINKS) + 1}"
    LINKS.append((rid, url))
    rpr = f'<w:color w:val="0563C1"/><w:u w:val="single"/><w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return (f'<w:hyperlink r:id="{rid}" w:history="1"><w:r><w:rPr>{rpr}</w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:hyperlink>')


def runs(text, size, bold=False, italic=False):
    out = []
    for j, chunk in enumerate(re.split(r"(\[[^\]]+\]\([^)]+\))", text)):
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", chunk)
        if m:
            out.append(link(m.group(1), m.group(2), size))
            continue
        for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", chunk)):
            if part:
                out.append(run(part, size, bold=bold or i % 2 == 1, italic=italic))
    return "".join(out)


def para(content, size, bullet=False):
    num = f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{BULLET_NUM_ID}"/></w:numPr>' if bullet else ""
    ppr = f'<w:pPr>{num}<w:spacing w:after="0"/><w:rPr><w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr></w:pPr>'
    return f"<w:p>{ppr}{content}</w:p>"


def convert(md, size):
    body = []
    for line in md.splitlines():
        s = line.rstrip()
        if not s.strip():
            body.append(para("", size))
        elif s.startswith("### "):
            body.append(para(runs(s[4:], size, bold=True), size))
        elif s.startswith("## "):
            if body and body[-1] != para("", size):
                body.append(para("", size))
            body.append(para(runs(s[3:].upper(), size, bold=True), size))
        elif s.startswith("# "):
            body.append(para(runs(s[2:], size + 4, bold=True), size))
        elif s.lstrip().startswith("- "):
            body.append(para(runs(s.lstrip()[2:], size), size, bullet=True))
        elif re.fullmatch(r"\*[^*].*[^*]\*", s.strip()):
            body.append(para(runs(s.strip()[1:-1], size, italic=True), size))
        else:
            body.append(para(runs(s, size), size))
    return "".join(body)


def build(src, out, size):
    with open(src, encoding="utf-8") as f:
        md = f.read()
    with zipfile.ZipFile(TEMPLATE) as z:
        doc = z.read("word/document.xml").decode("utf-8")
        start = doc.index("<w:body>") + len("<w:body>")
        sect = doc.index("<w:sectPr", start)
        new_doc = doc[:start] + convert(md, size) + doc[sect:]
        tmp = out + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for item in z.infolist():
                if item.filename == "word/document.xml":
                    zo.writestr(item, new_doc.encode("utf-8"))
                elif item.filename == "word/_rels/document.xml.rels":
                    rels = z.read(item).decode("utf-8")
                    extra = "".join(
                        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="{escape(url)}" TargetMode="External"/>'
                        for rid, url in LINKS)
                    zo.writestr(item, rels.replace("</Relationships>", extra + "</Relationships>").encode("utf-8"))
                elif item.filename == "docProps/core.xml":
                    title = escape(os.path.splitext(os.path.basename(out))[0])
                    core = z.read(item).decode("utf-8")
                    core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title\s*/>", "", core)
                    core = core.replace("</cp:coreProperties>", f"<dc:title>{title}</dc:title></cp:coreProperties>")
                    zo.writestr(item, core.encode("utf-8"))
                else:
                    zo.writestr(item, z.read(item))
    os.replace(tmp, out)


def to_pdf(docx):
    """Export via Microsoft Word (Windows). Quits the Word instance it starts."""
    pdf = os.path.splitext(docx)[0] + ".pdf"
    ps = (
        "$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
        "try { $d = $w.Documents.Open($args[0], $false, $true); "
        "$d.SaveAs2($args[1], 17); $d.Close($false) } "
        "finally { $w.Quit(); [Runtime.InteropServices.Marshal]::ReleaseComObject($w) | Out-Null }"
    )
    fd, script = tempfile.mkstemp(suffix=".ps1")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(ps)
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script,
             os.path.abspath(docx), os.path.abspath(pdf)],
            check=True,
        )
    finally:
        os.remove(script)
    return pdf


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--size", type=int, default=20)
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    build(a.src, a.out, a.size)
    print("wrote", a.out)
    if a.pdf:
        print("wrote", to_pdf(a.out))
