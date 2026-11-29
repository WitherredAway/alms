"""Render report.html to ALMS-Project-Report.pdf (A4, page numbers in the footer).

Usage:  pip install playwright && playwright install chromium
        python docs/report/build.py
Diagrams are regenerated from diagrams/*.dot when Graphviz (`dot`) is installed.
"""
import pathlib
import shutil
import subprocess

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
FOOTER = """<div style="width:100%;font-family:Georgia,serif;font-size:8px;color:#777;padding:0 17mm;display:flex;justify-content:space-between">
<span>Project Report — Automated Library Management System (ALMS)</span>
<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>"""


def build_diagrams():
    if not shutil.which("dot"):
        return
    for dot in sorted((HERE / "diagrams").glob("*.dot")):
        subprocess.run(["dot", "-Tsvg", str(dot), "-o", str(dot.with_suffix(".svg"))], check=True)


def main():
    build_diagrams()
    out = HERE / "ALMS-Project-Report.pdf"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto((HERE / "report.html").as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(out),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template="<span></span>",
            footer_template=FOOTER,
        )
        browser.close()
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
