"""Convert reports/project_report.md to PDF with Microsoft Edge or Chrome.

Usage: python scripts/build_report_pdf.py
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import mistune

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "project_report.md"
OUTPUT = SOURCE.with_suffix(".pdf")

CSS = """
@page { size: A4; margin: 18mm 17mm;
        @bottom-right { content: counter(page); font: 9pt 'Segoe UI'; color: #666; } }
body { font: 10.5pt/1.5 'Segoe UI', Arial, sans-serif; color: #191919; margin: 0; }
h1 { font-size: 26pt; line-height: 1.2; margin: 0 0 4pt; }
h2 { font-size: 16pt; margin: 22pt 0 6pt; }
h3 { font-size: 12pt; margin: 14pt 0 4pt; }
h1, h2, h3 { break-after: avoid; }
p, ul, ol { margin: 0 0 8pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 12pt; font-size: 9.5pt; }
th, td { border-bottom: 1px solid #ddd; padding: 4pt 7pt; text-align: left; vertical-align: top; }
th { background: #f3f5f8; }
table, img, pre, blockquote { break-inside: avoid; }
p:has(+ p img), p:has(+ pre), p:has(+ table) { break-after: avoid; }
blockquote { background: #f3f5f8; margin: 8pt 0 12pt; padding: 8pt 12pt; }
blockquote p { margin: 0; }
pre { background: #f7f7f7; padding: 8pt 10pt; font-size: 8pt; line-height: 1.4; }
code { font-family: Consolas, monospace; font-size: 0.92em; }
img { width: 100%; border: 1px solid #ddd; }
a { color: #1a5fb4; text-decoration: none; }
"""


def find_browser() -> str:
    """Return the path of an installed Edge or Chrome."""
    candidates = [shutil.which(name) for name in ("msedge", "chrome", "chromium")]
    for variable in ("ProgramFiles(x86)", "ProgramFiles"):
        base = Path(os.environ.get(variable, ""))
        candidates += [
            base / "Microsoft/Edge/Application/msedge.exe",
            base / "Google/Chrome/Application/chrome.exe",
        ]
    for path in candidates:
        if path and Path(path).is_file():
            return str(path)
    raise FileNotFoundError("Microsoft Edge or Google Chrome is required")


def build_html(markdown: str) -> str:
    """Render the report. Links to other project files become plain text,
    because they would not work in a PDF that is shared on its own."""
    body = mistune.create_markdown(plugins=["table"])(markdown)
    body = re.sub(r'<a href="(?!https?:)[^"]*">(.*?)</a>', r"\1", body)
    base = SOURCE.parent.as_uri() + "/"
    return (
        f'<!doctype html><html lang="en"><meta charset="utf-8"><base href="{base}">'
        f"<title>Retail Customer Behavior Analytics</title><style>{CSS}</style>{body}</html>"
    )


def main() -> None:
    html = build_html(SOURCE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / "report.html"
        new_pdf = Path(tmp) / "report.pdf"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            [find_browser(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
             f"--user-data-dir={tmp}/profile", f"--print-to-pdf={new_pdf}", page.as_uri()],
            check=True, capture_output=True, timeout=90,
        )
        if not new_pdf.is_file():
            raise RuntimeError("The browser did not create a PDF")
        shutil.copyfile(new_pdf, OUTPUT)
    print(f"Created {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
