#!/usr/bin/env python3
"""Build an ATS-friendly resume or academic CV PDF from Markdown.

Harness layout: one folder per job target, each holding one document:

    resumes/<target>/resume.md          the resume for that target (source of truth)
    resumes/<target>/<Name>_Resume.pdf  the generated PDF, written beside it
    resumes/<target>/cv.md              the CV, where the target takes one
    resumes/<target>/<Name>_CV.pdf

Edit the markdown, then run:

    python3 build_resume.py resumes/<target>/resume.md [--kind {resume,cv}] [--pages N]
                            [--font NAME] [--divider SYM] [--open] [--note "what changed"]

The PDF lands next to the input, named <Name>_Resume.pdf or <Name>_CV.pdf, where
Name is the bold name on the first line of the markdown. Use --out to write elsewhere.

Two document kinds. --kind picks one; without it the build reads the input's file
name: a stem of "cv" or one that starts with "cv" (cv.md, cv-short.md) is a CV,
anything else is a resume. The build rejects a folder that holds both resume.md and
cv.md, because versions/ names its copies by date alone and two documents would
overwrite each other's history.

  resume   Four sections (SKILLS, EXPERIENCE, PROJECTS, EDUCATION); the text before
           the first section becomes a "Summary". 9.1 to 9.5pt type, 0.5in margins,
           a two-page limit by default.
  cv       Any number of sections, each opened by a single bold all-capitals line
           (**RESEARCH INTERESTS**, **PUBLICATIONS & PRESENTATIONS**); no summary.
           10 to 11pt type, 0.75in margins, no page limit unless --pages sets one.
           A CV longer than one page carries the last name and "page N of M" in
           small grey type at the foot of every page after the first.
           A block renders by its shape, not by its section: a bold-led block is an
           entry header, an italic-led one with a " — " (*Role* — dates) a
           sub-entry, a lone italic line a subheading, "* " lines a bullet list,
           anything else a plain item (a citation, an award, a language, a
           reference), a line led by a bold label and colon (**Latin:** ...) included.

What it does:
  1. Parses the markdown structure (name/contact header, section headings, job
     lines, bullets, footnotes, hard line breaks).
  2. Renders single-column ATS-safe HTML: one font from the FONTS allowlist
     (--font, default Helvetica), no tables/images, uppercase section
     headings, ligatures disabled (Helvetica's "fi" ligature breaks keyword
     extraction in strict ATS parsers). --divider swaps the separator symbol
     in the contact line (the line under the name) for another.
  3. Prints to PDF with headless Chrome (no Chrome page header/footer), AUTO-FITTING
     to the page limit (--pages; default 2 for a resume, none for a CV): it renders
     the kind's spacing presets from roomiest to tightest and keeps the first
     that fits. A CV without --pages keeps the roomiest preset and reports
     its page count. No manual tuning needed.
  4. Verifies with pypdf: reports page count, checks that every long word
     from the markdown survives text extraction (catches ligature/encoding
     regressions), and warns if the chosen font is not embedded in the PDF
     (Chrome substituted a fallback because the font is not installed).
  5. Makes each page open on a section heading or the header of a role or
     project (in a CV also a subheading, a sub-entry or a plain item). A few
     leftover lines at the top of a page are pulled back, and an entry that has
     barely started at the foot of a page is moved whole. It says what it did,
     and where the page limit leaves no room it says how many lines to cut. A long
     entry split in its middle is left alone. A CV without --pages reports
     leftover lines but cannot pull them back, since pulling back needs a limit.
  6. Measures each bullet's last line and lists the bullets that wrap onto a
     line under half full, so each can be cut to one line less or extended.
  7. Keeps the day's last build as versions/YYYY-MM-DD.md and .pdf beside the
     document. A later build the same day overwrites it, so the history holds
     one version per day the document changed.

Chrome is found via the RESUME_CHROME environment variable (full path to a
Chrome or Chromium binary), then the macOS default install, then google-chrome,
chromium or chromium-browser on PATH.

If even the tightest preset spills past the page limit, the tightest render is
kept and a warning is printed. At that point the fix is trimming content, not
adding smaller presets — below ~9pt a resume (10pt a CV) starts to look cramped.
"""

import argparse
import html
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable, Optional

MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME_ON_PATH = ("google-chrome", "chromium", "chromium-browser")
SECTION_NAMES = {"SKILLS", "EXPERIENCE", "PROJECTS", "EDUCATION"}
# A CV section heading: one bold all-capitals line, any wording.
CV_SECTION = re.compile(r"\*\*([A-Z][A-Z &,/\-]*)\*\*")

DEFAULT_PAGES = 2
# ATS-safe fonts: common system fonts every parser and recruiter's machine
# handles. Each maps to (CSS font stack, name prefix expected in the PDF's
# embedded fonts). Calibri and Cambria ship with Microsoft Office, not macOS;
# without Office installed Chrome falls back and the build warns.
FONTS = {
    "helvetica": ("Helvetica, Arial, sans-serif", "Helvetica"),
    "arial": ("Arial, Helvetica, sans-serif", "Arial"),
    "verdana": ("Verdana, Arial, sans-serif", "Verdana"),
    "calibri": ("Calibri, Carlito, Arial, sans-serif", "Calibri"),
    "georgia": ("Georgia, 'Times New Roman', serif", "Georgia"),
    "palatino": ("Palatino, 'Palatino Linotype', 'Book Antiqua', serif", "Palatino"),
    "cambria": ("Cambria, Caladea, Georgia, serif", "Cambria"),
    "times": ("'Times New Roman', Times, serif", "Times"),
}
DEFAULT_FONT = "helvetica"
# Separators the contact line may already use; --divider replaces any of them.
CONTACT_SEPARATORS = "♦|·•◆▪"
DIVIDERS = ("♦", "|", "·", "•", "◆", "▪")
# (font-size pt, line-height) presets, roomiest first. The build keeps the
# first one whose render fits the page limit.
FIT_STEPS = [
    (9.5, 1.30),
    (9.4, 1.27),
    (9.4, 1.24),
    (9.3, 1.22),
    (9.3, 1.20),
    (9.2, 1.18),
    (9.1, 1.16),
]
CV_FIT_STEPS = [
    (11.0, 1.35),
    (11.0, 1.30),
    (10.5, 1.30),
    (10.5, 1.25),
    (10.0, 1.25),
    (10.0, 1.20),
]
# One entry per document kind: the fit presets, the page margin and the printable
# width it leaves on a Letter page, the output-name suffix, and the default page
# limit (None: no limit).
KINDS = {
    "resume": {"fit": FIT_STEPS, "margin": "0.5in", "width": "7.5in", "suffix": "Resume", "pages": DEFAULT_PAGES},
    "cv": {"fit": CV_FIT_STEPS, "margin": "0.75in", "width": "7in", "suffix": "CV", "pages": None},
}


def resume_name(md_text: str) -> str:
    """The person's name: first line of the markdown, bold markers stripped."""
    for line in md_text.splitlines():
        if line.strip():
            return " ".join(re.sub(r"[\*_]", "", line).split())
    return ""


def default_out(md_path: Path, name: str, kind: str = "resume") -> Path:
    """<Name>_Resume.pdf or <Name>_CV.pdf beside the markdown file."""
    suffix = KINDS[kind]["suffix"]
    stem = re.sub(r"\s+", "_", name.strip()) or suffix
    stem = re.sub(r"[/\\:]", "", stem)
    return md_path.parent / f"{stem}_{suffix}.pdf"


def document_kind(md_path: Path, requested: Optional[str]) -> str:
    """--kind if given; else a CV when the file stem is "cv" or starts with "cv"."""
    if requested:
        return requested
    return "cv" if md_path.stem.lower().startswith("cv") else "resume"


def css_string(text: str) -> str:
    """A CSS string literal for text."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def find_chrome() -> Optional[str]:
    """RESUME_CHROME, then the macOS default, then Chrome/Chromium on PATH."""
    env = os.environ.get("RESUME_CHROME")
    if env and Path(env).exists():
        return env
    if Path(MAC_CHROME).exists():
        return MAC_CHROME
    for cmd in CHROME_ON_PATH:
        found = shutil.which(cmd)
        if found:
            return found
    return None


def css(body_pt: float, line_height: float, font_stack: str, kind: str = "resume", last_name: str = "") -> str:
    """The stylesheet. A CV scales the name and section headings with the body type and,
    when last_name is given, adds the footer of every page after the first."""
    cv = kind == "cv"
    margin = KINDS[kind]["margin"]
    h1_pt = round(body_pt * 1.8, 1) if cv else 16  # 19.8pt over 11pt body
    h2_pt = round(body_pt * 1.1, 1) if cv else 10  # 12.1pt over 11pt body
    base = f"""
  @page {{ size: Letter; margin: {margin}; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: {font_stack};
    font-size: {body_pt}pt;
    line-height: {line_height};
    color: #111;
    margin: 0;
    font-variant-ligatures: none;
    font-feature-settings: "liga" 0, "clig" 0;
  }}
  h1 {{ font-size: {h1_pt}pt; margin: 0 0 2pt 0; letter-spacing: 0.3px; }}
  .contact {{ margin: 0 0 6pt 0; }}
  .pagebreak {{ break-before: page; margin-top: 0 !important; }}
  h2 {{ break-after: avoid; }}
  h2 {{
    font-size: {h2_pt}pt;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    border-bottom: 1px solid #888;
    padding-bottom: 1pt;
    margin: 11pt 0 3.5pt 0;
  }}
  p {{ margin: 0 0 3.5pt 0; }}
  p.skill {{ margin: 0 0 3pt 0; }}
  p.job {{ margin: 5pt 0 1pt 0; }}
  p.job:first-of-type {{ margin-top: 2pt; }}
  ul {{ margin: 1pt 0 3pt 0; padding-left: 13pt; }}
  li {{ margin: 0 0 1pt 0; break-inside: avoid; }}
  p.job {{ break-after: avoid; }}
  p.job.sub, ul.sub {{ margin-left: 13pt; }}
  .note {{ font-style: italic; font-size: {body_pt - 0.1}pt; margin: 4pt 0 0 0; }}
  .edu {{ margin: 4pt 0 2pt 0; }}
"""
    if not cv:
        return base
    # CV blocks. An entry header keeps with its bullets only where bullets follow
    # (class "keep"), so a run of header-only entries (degrees, awards) never chains.
    base += """
  p.job { margin: 7pt 0 2pt 0; break-after: auto; break-inside: avoid; }
  p.job.keep { break-after: avoid; }
  p.subhead { font-style: italic; margin: 7pt 0 3pt 0; break-after: avoid; }
  p.item { margin: 0 0 4.5pt 0; break-inside: avoid; }
"""
    if last_name:
        base += (
            f"  @page {{ @bottom-right {{ content: {css_string(last_name + ' · page ')} counter(page) ' of ' counter(pages); "
            f"font-family: {font_stack}; font-size: 8.5pt; color: #777; }} }}\n"
            "  @page :first { @bottom-right { content: none; } }\n"
        )
    return base


def inline(md: str) -> str:
    """Markdown inline formatting → HTML. Links become plain text (ATS-safe)."""
    s = html.escape(md, quote=False)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)  # [text](url) → text
    s = s.replace(r"\*", "&#42;")  # escaped literal asterisk (footnote markers)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s


def paragraph_html(lines: list[str], cls: str) -> str:
    """Join a block's lines; markdown hard breaks (trailing two spaces) → <br>."""
    parts = []
    for i, line in enumerate(lines):
        parts.append(inline(line.rstrip()))
        if i < len(lines) - 1:
            parts.append("<br>")
    cls_attr = f' class="{cls}"' if cls else ""
    return f"<p{cls_attr}>{''.join(parts)}</p>"


def cv_block_kind(lines: list[str]) -> str:
    """The shape of a CV block: section, list, note, subhead, entry, sub or item."""
    first = lines[0].strip()
    if len(lines) == 1 and CV_SECTION.fullmatch(first):
        return "section"
    if first.startswith("* "):
        return "list"
    if first.startswith(r"*\*"):
        return "note"
    if len(lines) == 1 and re.fullmatch(r"\*[^*]+\*", first):
        return "subhead"  # the whole line is one italic span
    if re.match(r"\*\*[^*]+:\*\*", first):
        return "item"  # a bold label and colon leads a plain line (**Latin:** reading, advanced)
    if first.startswith("**"):
        return "entry"
    if first.startswith("*") and " — " in first:
        return "sub"  # *Role* — dates; a citation that opens on an italic title stays an item
    return "item"


def cv_sections(md_text: str) -> list[str]:
    """Section names of a CV in document order, as written (capitals)."""
    found = []
    for block in re.split(r"\n\s*\n", md_text):
        lines = [l for l in block.split("\n") if l.strip()]
        if lines and cv_block_kind(lines) == "section":
            found.append(CV_SECTION.fullmatch(lines[0].strip()).group(1).strip())
    return found


def build_body(
    md_text: str,
    divider: Optional[str] = None,
    break_before: frozenset[str] = frozenset(),
    kind: str = "resume",
) -> str:
    cv = kind == "cv"
    blocks = [b for b in re.split(r"\n\s*\n", md_text) if b.strip()]
    out = []
    section = None
    entry = 0  # index of the next entry header (a role or a project)
    other = 0  # CV only: index of the next subheading or plain item
    sub = False  # inside a sub-entry (an italic-led job line nested under a bold one)
    for idx, block in enumerate(blocks):
        lines = [l for l in block.split("\n") if l.strip()]
        first = lines[0].strip()

        if idx == 0:
            # Header block: bold name line + contact line.
            name = re.sub(r"\*", "", lines[0]).strip()
            out.append(f"<h1>{html.escape(name)}</h1>")
            if len(lines) > 1:
                contact = lines[1:]
                if divider:
                    sep = re.compile(r"\s+[" + re.escape(CONTACT_SEPARATORS) + r"]\s+")
                    contact = [sep.sub(f" {divider} ", l.rstrip()) + ("  " if l.endswith("  ") else "") for l in contact]
                out.append(paragraph_html(contact, "contact"))
            continue

        if cv:
            m = CV_SECTION.fullmatch(first) if len(lines) == 1 else None
            is_section = bool(m)
        else:
            m = re.fullmatch(r"\*\*([A-Z &]+)\*\*", first)
            is_section = bool(m and m.group(1).strip() in SECTION_NAMES)
        if is_section:
            section = m.group(1).strip()
            sub = False
            cls = ' class="pagebreak"' if f"section:{section.lower()}" in break_before else ""
            out.append(f"<h2{cls}>{html.escape(section.title())}</h2>")
            continue

        if section is None:
            # Paragraph(s) before the first named section = the summary (a CV has none).
            if not cv:
                out.append("<h2>Summary</h2>")
            out.append(paragraph_html(lines, ""))
            continue

        if first.startswith("* "):
            items = "".join(
                f"<li>{inline(l.strip()[2:])}</li>" for l in lines if l.strip().startswith("* ")
            )
            out.append(f'<ul class="sub">{items}</ul>' if sub else f"<ul>{items}</ul>")
        elif first.startswith(r"*\*"):
            out.append(paragraph_html(lines, "note"))
        elif cv:
            # A CV block renders by its shape, not by its section's name.
            shape = cv_block_kind(lines)
            if shape in ("entry", "sub"):
                sub = shape == "sub"
                cls = "job sub" if sub else "job"
                nxt = cv_block_kind([l for l in blocks[idx + 1].split("\n") if l.strip()]) if idx + 1 < len(blocks) else ""
                if nxt in ("list", "sub"):
                    cls += " keep"  # keep the header with the bullets or sub-entry under it
                if f"entry:{entry}" in break_before:
                    cls += " pagebreak"
                entry += 1
            else:
                sub = False  # a subheading or plain item ends any sub-entry
                cls = "subhead" if shape == "subhead" else "item"
                if f"block:{other}" in break_before:
                    cls += " pagebreak"
                other += 1
            out.append(paragraph_html(lines, cls))
        elif section == "SKILLS":
            out.append(paragraph_html(lines, "skill"))
        elif section == "EDUCATION":
            out.append(paragraph_html(lines, "edu"))
        else:  # EXPERIENCE / PROJECTS entry headers
            # A header led by italics (*Role* — dates) is a sub-entry of the bold
            # header above it: it and its bullets indent, so one employer with
            # several roles, or one company with several products and clients,
            # reads as a single listing. Indent is CSS margin only (ATS-safe).
            sub = first.startswith("*") and not first.startswith("**")
            cls = "job sub" if sub else "job"
            if f"entry:{entry}" in break_before:
                cls += " pagebreak"
            entry += 1
            out.append(paragraph_html(lines, cls))
    return "\n".join(out)


def render_pdf(
    body_html: str,
    body_pt: float,
    line_height: float,
    out: Path,
    chrome: str,
    title: str,
    font_stack: str,
    kind: str = "resume",
    last_name: str = "",
) -> None:
    page = (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title><style>{css(body_pt, line_height, font_stack, kind, last_name)}</style></head>"
        f"<body>\n{body_html}\n</body></html>"
    )
    with tempfile.TemporaryDirectory() as td:
        html_path = Path(td) / "resume.html"
        html_path.write_text(page, encoding="utf-8")
        result = subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out}",
                html_path.as_uri(),
            ],
            capture_output=True,
            text=True,
        )
    if not out.exists():
        sys.exit(f"Chrome failed to produce a PDF:\n{result.stderr}")


MIN_LAST_LINE = 0.5  # a wrapped bullet's last line must fill at least this share of the line

MEASURE_JS = """
<script>
const out = [];
for (const li of document.querySelectorAll('li')) {
  const range = document.createRange();
  range.selectNodeContents(li);
  const lines = new Map();
  for (const r of range.getClientRects()) {
    if (r.width === 0) continue;
    const key = Math.round(r.top);
    const cur = lines.get(key) || [Infinity, -Infinity];
    lines.set(key, [Math.min(cur[0], r.left), Math.max(cur[1], r.right)]);
  }
  const tops = [...lines.keys()].sort((a, b) => a - b);
  const last = lines.get(tops[tops.length - 1]);
  out.push([tops.length, (last[1] - last[0]) / li.getBoundingClientRect().width, li.textContent.slice(0, 48)]);
}
document.title = 'WRAPS' + JSON.stringify(out) + 'ENDWRAPS';
</script>
"""


def short_last_lines(
    body_html: str, body_pt: float, line_height: float, chrome: str, font_stack: str, kind: str = "resume"
) -> list[tuple[int, float, str]]:
    """Bullets that wrap onto a last line filling under MIN_LAST_LINE of the width.

    Lays the page out in headless Chrome in the chosen font at the printable width
    (Letter less the kind's margins) and measures each bullet's last line. A wrap that carries
    only a few words spends a whole line on them: the bullet should be cut to
    fit the line above or extended to use the line it has taken.
    """
    import json

    page = (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>measuring</title>"
        f"<style>{css(body_pt, line_height, font_stack, kind)} body {{ width: {KINDS[kind]['width']}; }}</style></head>"
        f"<body>\n{body_html}\n{MEASURE_JS}</body></html>"
    )
    with tempfile.TemporaryDirectory() as td:
        html_path = Path(td) / "measure.html"
        html_path.write_text(page, encoding="utf-8")
        result = subprocess.run(
            [chrome, "--headless", "--disable-gpu", "--dump-dom", html_path.as_uri()],
            capture_output=True,
            text=True,
        )
    m = re.search(r"WRAPS(\[.*?\])ENDWRAPS", html.unescape(result.stdout), re.S)
    if not m:
        return []
    return [(n, fill, text) for n, fill, text in json.loads(m.group(1)) if n > 1 and fill < MIN_LAST_LINE]


STRANDED_MAX = 6  # this many leftover lines or fewer at the top of a page are stranded
ENTRY_START_MAX = 4  # an entry with this many lines or fewer at the foot of a page has barely started


def entry_headers(body_html: str) -> list[str]:
    """Plain text of each entry header (a role or a project), in page order."""
    found = re.findall(r'<p class="job[^"]*">(.*?)</p>', body_html, re.S)
    return [html.unescape(re.sub(r"<[^>]+>", "", h)) for h in found]


def cv_boundaries(body_html: str) -> list[tuple[str, str]]:
    """(break key, first line of text) for each CV entry header, sub-entry header,
    subheading and plain item, in page order. Entries key as entry:N, the rest as block:N."""
    found, entry, other = [], 0, 0
    for cls, inner in re.findall(r'<p class="(job|subhead|item)[^"]*">(.*?)</p>', body_html, re.S):
        text = html.unescape(re.sub(r"<[^>]+>", "", inner.split("<br>")[0]))
        if cls == "job":
            found.append((f"entry:{entry}", text))
            entry += 1
        else:
            found.append((f"block:{other}", text))
            other += 1
    return found


def footer_lines(last_name: str):
    """Pattern for the CV footer line ("Ellery · page 2 of 4") in extracted text, or None."""
    if not last_name:
        return None
    return re.compile(re.escape(last_name) + r"\s*·?\s*page\s*\d+\s*of\s*\d+", re.I)


def page_openings(
    pdf_path: Path,
    entries_found: list[tuple[str, str]],
    sections_found: Iterable[str] = SECTION_NAMES,
    last_name: str = "",
    cv: bool = False,
) -> list[dict]:
    """Pages that open in the middle of an entry or a section.

    A reader who turns the page should meet a section heading or the header of a
    role or project (in a CV also a subheading, a sub-entry or a plain item; a
    wrapped first line of one counts). The CV footer is ignored. For each page that opens otherwise, report how many leftover
    lines sit above the next clean boundary, which boundary that is, how many
    lines of the split entry sit on the page before, and which entry it is. The
    caller uses these to pull the leftover back or push the entry forward.
    """
    from pypdf import PdfReader

    def squash(text: str) -> str:
        return re.sub(r"\s+", "", text).lower()

    sections = {squash(n): f"section:{n.lower()}" for n in sections_found}
    entries = {squash(h): key for key, h in entries_found}
    footer = footer_lines(last_name)

    def boundary(line: str) -> Optional[str]:
        key = squash(line)
        hit = sections.get(key) or entries.get(key)
        if hit or not cv or len(key) < 20:
            return hit
        # A long first line wraps: the page's first line is then the start of the block's.
        return next((k for text, k in entries.items() if text.startswith(key)), None)

    pages = [
        [l.strip() for l in (p.extract_text() or "").splitlines() if l.strip() and not (footer and footer.fullmatch(l.strip()))]
        for p in PdfReader(str(pdf_path)).pages
    ]
    found = []
    for n in range(1, len(pages)):
        lines, before = pages[n], pages[n - 1]
        if not lines or boundary(lines[0]):
            continue
        leftover, next_key = len(lines), None
        for i, line in enumerate(lines):
            if boundary(line):
                leftover, next_key = i, boundary(line)
                break
        started, split_key = 0, None
        for i in range(len(before) - 1, -1, -1):
            key = boundary(before[i])
            if key:
                if key.startswith("entry:"):
                    started, split_key = len(before) - i, key
                break
        found.append(
            {"page": n + 1, "leftover": leftover, "next": next_key, "started": started,
             "split": split_key, "first": lines[0]}
        )
    return found


def page_count(pdf_path: Path) -> int:
    from pypdf import PdfReader

    return len(PdfReader(str(pdf_path)).pages)


def embedded_fonts(pdf_path: Path) -> set[str]:
    """Base names of the fonts embedded in the PDF, subset prefixes stripped."""
    from pypdf import PdfReader

    names = set()
    for page in PdfReader(str(pdf_path)).pages:
        fonts = (page.get("/Resources") or {}).get("/Font") or {}
        for ref in fonts.values():
            base = str(ref.get_object().get("/BaseFont", ""))
            names.add(base.lstrip("/").split("+")[-1])
    return names


def verify_words(pdf_path: Path, md_text: str, last_name: str = "") -> list[str]:
    """Return long words from the markdown missing from the PDF text layer (CV footer ignored)."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    footer = footer_lines(last_name)
    extracted = " ".join(page.extract_text() or "" for page in reader.pages).lower()
    if footer:
        extracted = re.sub(footer.pattern, " ", extracted, flags=re.I)
    plain = re.sub(r"[\*\\\[\]\(\)]", " ", md_text).lower()
    words = {w for w in re.findall(r"[a-z][a-z\-]{7,}", plain)}
    # Words may hyphen-wrap across lines in the PDF; check with hyphens/newlines stripped too.
    squashed = re.sub(r"[\s\-]", "", extracted)
    return sorted(w for w in words if w not in extracted and w.replace("-", "") not in squashed)


def log_header(kind: str = "resume", md_name: str = "resume.md") -> str:
    noun = "resume" if kind == "resume" else "CV"
    return (
        f"# Versions\n\nOne dated version per day the {noun} changed: the last build of that day. "
        f"Restore one by copying it over `{md_name}` and building.\n\n"
    )


def archive(md_path: Path, pdf_path: Path, note: Optional[str], kind: str = "resume") -> Optional[Path]:
    """Keep the day's last build as versions/YYYY-MM-DD.md, with its PDF beside it.

    Every build calls this. A later build on the same day overwrites the day's
    version, so working drafts from a review session leave nothing behind and the
    history holds one entry per day the resume changed. A build whose Markdown
    equals the newest version of an earlier day archives nothing.

    Versions are files, not git history, because a user's resumes are gitignored.
    The log (versions/log.md) holds one line per version: date and note.
    """
    import datetime

    vdir = md_path.parent / "versions"
    vdir.mkdir(exist_ok=True)
    today = datetime.date.today().isoformat()
    dest = vdir / f"{today}.md"
    earlier = sorted(v for v in vdir.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md") if v != dest)
    if earlier and earlier[-1].read_bytes() == md_path.read_bytes():
        if dest.exists():  # today's drafts were all reverted: the day changed nothing
            dest.unlink()
            dest.with_suffix(".pdf").unlink(missing_ok=True)
            drop_log_line(vdir / "log.md", today, kind, md_path.name)
        return None
    shutil.copy2(md_path, dest)
    shutil.copy2(pdf_path, dest.with_suffix(".pdf"))
    log = vdir / "log.md"
    lines = drop_log_line(log, today, kind, md_path.name)
    kept = note or next((l.split(": ", 1)[1] for l in lines if l.startswith(f"- {today}: ")), "")
    with log.open("a", encoding="utf-8") as f:
        f.write(f"- {today}: {kept}\n" if kept else f"- {today}\n")
    return dest


def positive_int(value: str) -> int:
    """argparse type for --pages: an integer of at least 1."""
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {value!r}")
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1: {n}")
    return n


def drop_log_line(log: Path, day: str, kind: str = "resume", md_name: str = "resume.md") -> list[str]:
    """Remove the log line for one day; return the lines the log held before."""
    if not log.exists():
        log.write_text(log_header(kind, md_name if kind == "cv" else "resume.md"), encoding="utf-8")
        return []
    lines = log.read_text(encoding="utf-8").splitlines()
    log.write_text(
        "\n".join(l for l in lines if not l.startswith(f"- {day}")) + "\n", encoding="utf-8"
    )
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("md", type=Path, help="path to the resume or CV Markdown file")
    ap.add_argument(
        "--kind",
        choices=sorted(KINDS),
        default=None,
        help="document kind (default: cv when the file name starts with 'cv', as in cv.md or "
        "cv-short.md; otherwise resume)",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output PDF path (default: <Name>_Resume.pdf or <Name>_CV.pdf beside the input)",
    )
    ap.add_argument(
        "--pages",
        type=positive_int,
        default=None,
        metavar="N",
        help=f"page limit to auto-fit to (default: {DEFAULT_PAGES} for a resume, none for a CV, which "
        "keeps its roomiest preset and reports its page count); take it from the page limit in profile.md",
    )
    ap.add_argument(
        "--font",
        choices=sorted(FONTS),
        default=DEFAULT_FONT,
        help=f"body font, from an ATS-safe allowlist (default: {DEFAULT_FONT}); take it from profile.md",
    )
    ap.add_argument(
        "--divider",
        choices=DIVIDERS,
        default=None,
        metavar="SYM",
        help="separator symbol for the contact line, one of " + " ".join(DIVIDERS)
        + " (default: whatever the Markdown uses); take it from profile.md",
    )
    ap.add_argument(
        "--break-before",
        default=None,
        metavar="SECTION",
        help="force this section to the top of a new page. A resume accepts experience, projects, "
        "skills or education; a CV accepts any of its section headings, in any case. "
        "Rarely needed: the build already moves a section to the next page when a few leftover lines "
        "of the one before it would open the page",
    )
    ap.add_argument("--open", action="store_true", help="open the PDF when done")
    ap.add_argument(
        "--note",
        default=None,
        help="what changed and why, logged against today's version in versions/log.md",
    )
    args = ap.parse_args()
    kind = document_kind(args.md, args.kind)
    cfg = KINDS[kind]
    cv = kind == "cv"
    if args.break_before is not None and not cv:
        choices = sorted(n.lower() for n in SECTION_NAMES)
        if args.break_before not in choices:
            ap.error(
                f"argument --break-before: invalid choice: {args.break_before!r} "
                f"(choose from {', '.join(map(repr, choices))})"
            )

    if not args.md.exists():
        sys.exit(f"{kind} markdown not found: {args.md}")
    if (args.md.parent / "resume.md").exists() and (args.md.parent / "cv.md").exists():
        sys.exit(
            f"{args.md.parent} holds both resume.md and cv.md. versions/ names its dated copies by date "
            "alone, so two documents in one folder overwrite each other's history. "
            "Give the CV its own folder under resumes/ (the untargeted CV is resumes/base-cv/cv.md)."
        )
    md_text = args.md.read_text(encoding="utf-8")

    if args.break_before is not None and cv:
        found = cv_sections(md_text)
        match = next((n for n in found if n.lower() == args.break_before.lower()), None)
        if match is None:
            sys.exit(
                f"--break-before: no section named {args.break_before!r} in {args.md.name}; "
                f"sections found: {', '.join(found) or 'none'}"
            )
        args.break_before = match.lower()
    chrome = find_chrome()
    if chrome is None:
        sys.exit(
            "Chrome not found. Set the RESUME_CHROME environment variable to the full path "
            "of a Chrome or Chromium binary (or install google-chrome, chromium or "
            "chromium-browser on PATH)."
        )

    name = resume_name(md_text)
    title = f"{name} — {cfg['suffix']}" if name else cfg["suffix"]
    out = args.out if args.out else default_out(args.md, name, kind)
    font_stack, font_prefix = FONTS[args.font]
    last_name = name.split()[-1] if cv and name else ""  # the footer of a CV past one page
    limit = args.pages if args.pages is not None else (cfg["pages"] or math.inf)

    def fit(html_body: str) -> tuple[int, float, float]:
        """Render at the roomiest preset that fits the page limit; the tightest if none does."""
        for pt, lh in cfg["fit"]:
            render_pdf(html_body, pt, lh, out, chrome, title, font_stack, kind, last_name)
            count = page_count(out)
            if count <= limit:
                break
        return count, pt, lh

    breaks = frozenset([f"section:{args.break_before}"] if args.break_before else [])
    body_html = build_body(md_text, args.divider, breaks, kind)
    pages, body_pt, line_height = fit(body_html)

    # A page must open on a section heading or the header of a role or project.
    # Where a few leftover lines open the page, break at the next boundary and refit,
    # which pulls them back. Where an entry has barely started at the foot of the page
    # before, break before that entry, which moves it whole. A change is kept only if
    # the page limit still holds. A long entry split in its middle is left alone.
    # With no page limit (a CV without --pages) the pull-back cannot work, since it
    # relies on the limit to refit tighter, so those leftover lines are only reported.
    def boundaries() -> list[tuple[str, str]]:
        if cv:
            return cv_boundaries(body_html)
        return [(f"entry:{i}", h) for i, h in enumerate(entry_headers(body_html))]

    def openings() -> list[dict]:
        sections = cv_sections(md_text) if cv else SECTION_NAMES
        return page_openings(out, boundaries(), sections, last_name, cv)

    def label(key: str) -> str:
        kind_, _, value = key.partition(":")
        if kind_ == "section":
            return value.title()
        text = dict(boundaries())[key]
        return text[:50] if kind_ == "block" else text.split(" — ")[0]

    moved, unresolved = [], []
    for _ in range(8):
        if pages > limit:
            break
        opening = next(
            (o for o in openings()
             if o["leftover"] <= STRANDED_MAX or 0 < o["started"] <= ENTRY_START_MAX),
            None,
        )
        if opening is None:
            break
        tries = []
        if opening["leftover"] <= STRANDED_MAX and opening["next"] and limit != math.inf:
            tries.append((opening["next"], "pulled back"))
        if 0 < opening["started"] <= ENTRY_START_MAX and opening["split"]:
            tries.append((opening["split"], "moved whole"))
        done = False
        for key, how in tries:
            if key in breaks:
                continue
            trial = breaks | {key}
            trial_html = build_body(md_text, args.divider, trial, kind)
            trial_fit = fit(trial_html)
            if trial_fit[0] <= limit:
                breaks, body_html = trial, trial_html
                pages, body_pt, line_height = trial_fit
                moved.append((opening["page"], label(key), how))
                done = True
                break
        if not done:
            render_pdf(body_html, body_pt, line_height, out, chrome, title, font_stack, kind, last_name)
            if opening["leftover"] <= STRANDED_MAX:
                unresolved.append(opening)
            break

    missing = verify_words(out, md_text, last_name)
    print(
        f"wrote {out} ({out.stat().st_size:,} bytes, {pages} page(s) "
        f"at {body_pt}pt / line-height {line_height})"
    )
    status = 0
    if missing:
        print(f"WARNING: {len(missing)} word(s) did not survive text extraction: {missing[:10]}")
        status = 1
    else:
        print("text extraction verified: all long words from the markdown are present")
    fonts = embedded_fonts(out)
    if not any(f.startswith(font_prefix) for f in fonts):
        print(
            f"WARNING: font {args.font!r} is not embedded (got {sorted(fonts)}); it is not installed "
            f"on this machine, so Chrome substituted a fallback"
        )
        status = 1
    if pages > limit:
        print(
            f"WARNING: still {pages} pages (limit {limit}) even at the tightest preset — "
            f"trim content in {args.md.name}; do not shrink type further"
        )
        status = 1

    short = short_last_lines(body_html, body_pt, line_height, chrome, font_stack, kind)
    if short:
        print(
            f"NOTE: {len(short)} bullet(s) wrap onto a last line under {MIN_LAST_LINE:.0%} full. "
            "Cut each to fit the line above, or extend it to use the line:"
        )
        for n, fill, text in short:
            print(f"  {fill:4.0%} of line {n}: {text}...")
    else:
        print("every wrapped bullet fills its last line")

    for number, name, how in moved:
        if how == "pulled back":
            print(f"page {number} now opens with {name}: the leftover lines before it were pulled back a page")
        else:
            print(f"page {number} now opens with {name}: the entry was moved whole from the foot of the page before")
    for o in unresolved:
        if limit == math.inf:
            print(
                f"NOTE: page {o['page']} opens with {o['leftover']} leftover line(s) (\"{o['first'][:50]}...\"). "
                f"Pass --pages N to pull them back, or cut {o['leftover']} line(s) from the content before the page break."
            )
        else:
            print(
                f"NOTE: page {o['page']} opens with {o['leftover']} leftover line(s) (\"{o['first'][:50]}...\") "
                f"and the page limit leaves no room to pull them back. Cut {o['leftover']} line(s) from the "
                "content before the page break."
            )

    if args.out is None:  # a build written elsewhere is a one-off, not the document in use
        dest = archive(args.md, out, args.note, kind)
        print(f"version {dest}" if dest else "no version written: unchanged since the last one")

    if args.open:
        subprocess.run(["open", str(out)])
    return status


if __name__ == "__main__":
    sys.exit(main())
