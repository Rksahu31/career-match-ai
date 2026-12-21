"""Export the Markdown project report as a paginated PDF with PyMuPDF."""

from html import escape
from pathlib import Path
import re

import pymupdf


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "project-report.md"
OUTPUT = ROOT / "output" / "pdf" / "career-match-project-report.pdf"


def inline(value: str) -> str:
    value = escape(value.strip())
    value = value.replace("\u2011", "-").replace("\u2013", "-").replace("\u2014", "-")
    value = value.replace("\u2192", "-&gt;")
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"`(.+?)`", r"<code>\1</code>", value)
    return value


def table_html(lines: list[str]) -> str:
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    if len(rows) > 1 and all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[1]):
        rows.pop(1)
    parts = ["<table><thead><tr>"]
    parts += [f"<th>{inline(cell)}</th>" for cell in rows[0]]
    parts.append("</tr></thead><tbody>")
    for row in rows[1:]:
        parts.append("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def markdown_to_html(source: str) -> str:
    lines = source.splitlines()
    parts = ["<html><body>"]
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue
        if stripped.startswith("|"):
            group = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                group.append(lines[index])
                index += 1
            parts.append(table_html(group))
            continue
        if stripped.startswith("```"):
            group = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith("```"):
                group.append(escape(lines[index]))
                index += 1
            parts.append("<pre>" + "\n".join(group) + "</pre>")
            index += 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading:
            level = len(heading.group(1))
            parts.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            index += 1
            continue
        bullet = re.match(r"^-\s+(.+)$", stripped)
        if bullet:
            group = []
            while index < len(lines) and (match := re.match(r"^-\s+(.+)$", lines[index].strip())):
                group.append(f"<li>{inline(match.group(1))}</li>")
                index += 1
            parts.append("<ul>" + "".join(group) + "</ul>")
            continue
        numbered = re.match(r"^\d+\.\s+(.+)$", stripped)
        if numbered:
            group = []
            while index < len(lines) and (match := re.match(r"^\d+\.\s+(.+)$", lines[index].strip())):
                question = match.group(1).rstrip()
                index += 1
                answer = []
                while index < len(lines) and lines[index].strip() and not re.match(r"^\d+\.\s+", lines[index].strip()):
                    answer.append(lines[index].strip())
                    index += 1
                body = inline(question)
                if answer:
                    body += "<br/>" + inline(" ".join(answer))
                group.append(f"<li>{body}</li>")
                while index < len(lines) and not lines[index].strip():
                    index += 1
            parts.append("<ol>" + "".join(group) + "</ol>")
            continue
        paragraph = [stripped]
        index += 1
        while index < len(lines) and lines[index].strip() and not re.match(r"^(#|\||-|\d+\.|```)", lines[index].strip()):
            paragraph.append(lines[index].strip())
            index += 1
        parts.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    parts.append("</body></html>")
    return "".join(parts)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    source = SOURCE.read_text(encoding="utf-8")
    first, questions = source.split("## 6. Interview questions with short answers", 1)
    sections = [first, "## 6. Interview questions with short answers" + questions]
    css = """
        body { font-family: sans-serif; font-size: 9.5pt; line-height: 1.35; color: #183044; }
        h1 { font-size: 21pt; color: #083c48; margin: 0 0 16pt; }
        h2 { font-size: 14pt; color: #0b716d; margin: 18pt 0 7pt; }
        h3 { font-size: 11pt; color: #0b716d; margin: 12pt 0 5pt; }
        p { margin: 0 0 9pt; }
        ul, ol { margin: 5pt 0 12pt 15pt; padding-left: 12pt; }
        li { margin: 0 0 5pt; }
        strong { color: #102b3d; }
        table { border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: 8pt 0 12pt; }
        th { background: #dcefeb; color: #083c48; text-align: left; font-weight: bold; }
        td, th { border: 0.5pt solid #c5d9dc; padding: 5pt; vertical-align: top; }
        tr:nth-child(even) td { background: #f3f8f7; }
        pre { font-family: monospace; font-size: 8.5pt; background: #edf5f4; padding: 10pt; }
        code { font-family: monospace; font-size: 8.5pt; }
    """
    page_rect = pymupdf.paper_rect("a4")
    body_rect = pymupdf.Rect(43, 54, page_rect.width - 43, page_rect.height - 52)
    writer = pymupdf.DocumentWriter(str(OUTPUT))
    for section in sections:
        story = pymupdf.Story(html=markdown_to_html(section), user_css=css, em=12)
        story.write(writer, lambda number, filled: (page_rect, body_rect, pymupdf.Matrix(1, 1)))
    writer.close()
    with pymupdf.open(OUTPUT) as document:
        for number, page in enumerate(document, 1):
            page.draw_line((43, 34), (page_rect.width - 43, 34), color=(0.07, 0.47, 0.44), width=0.7)
            page.insert_text((43, 28), "CAREERMATCH AI  /  PROJECT REPORT", fontsize=7.5,
                             color=(0.06, 0.38, 0.39))
            page.draw_line((43, page_rect.height - 36), (page_rect.width - 43, page_rect.height - 36),
                           color=(0.75, 0.84, 0.84), width=0.5)
            page.insert_text((page_rect.width - 80, page_rect.height - 24), f"Page {number} of {len(document)}",
                             fontsize=7.5, color=(0.34, 0.43, 0.46))
        document.saveIncr()
    print(OUTPUT)


if __name__ == "__main__":
    main()
