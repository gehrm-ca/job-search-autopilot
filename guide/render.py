#!/usr/bin/env python3
"""Render guide.html to the printable setup guide (Letter, 9 pages).

  python3 guide/render.py "docs/Job Search Autopilot - Setup Guide.pdf"

Needs Playwright (pip install playwright; playwright install chromium) and the Inter fonts as TTF files in
guide/fonts/ (see guide/README.md). Set CHROME=/path/to/chrome to use an installed Chrome instead.
After rendering, check the page count, and that pdffonts lists no Type 3 Inter fonts.
"""
import asyncio
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
FOOTER = ('<div style="width:100%;font:8px Helvetica,Arial,sans-serif;color:#8a93a3;padding:0 0.75in;'
          'display:flex;justify-content:space-between"><span>Job Search Autopilot setup guide</span>'
          '<span class="pageNumber"></span></div>')


async def main(out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None,
                                    args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto((HERE / "guide.html").as_uri())
        await pg.evaluate("Promise.all([...document.fonts].map(f => f.load())).then(() => document.fonts.ready)")
        await pg.wait_for_timeout(800)
        await pg.pdf(path=out, format="Letter", print_background=True, prefer_css_page_size=True,
                     display_header_footer=True, header_template="<div></div>", footer_template=FOOTER)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else str(HERE.parent / "docs" / "Job Search Autopilot - Setup Guide.pdf")))
