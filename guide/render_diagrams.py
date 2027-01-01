#!/usr/bin/env python3
"""Render the README diagrams to PNG: docs/img/how-it-works-{light,dark}.png, one-role-{light,dark}.png and three-doors.png.

  python3 guide/render_diagrams.py                render all of them
  python3 guide/render_diagrams.py three-doors    render only the ones named

three-doors has one version for light and dark pages, and is also written to the directory edition's images/ folder.
Needs Playwright and, for the exact look, the fonts in guide/fonts/ (see guide/README.md) and the Charter font.
"""
import asyncio
import os
import shutil
import sys
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "img"
EDITION_IMAGES = HERE.parent / "directory" / "job-search-autopilot" / "images"
DIAGRAMS = {"how-it-works": ("light", "dark"), "one-role": ("light", "dark"), "three-doors": (None,)}


def shrink(path):
    """Flat diagrams lose nothing visible at 128 colors, and the files get about 70% smaller (needs Pillow)."""
    try:
        from PIL import Image
    except ImportError:
        return
    im = Image.open(path).convert("RGB")
    im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


async def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None,
                                    args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1200, "height": 300}, device_scale_factor=2)
        for name in names:
            for theme in DIAGRAMS[name]:
                await pg.goto((HERE / "diagrams" / f"{name}.html").as_uri() + ("?dark" if theme == "dark" else ""))
                await pg.evaluate("document.fonts.ready")
                await pg.wait_for_timeout(300)
                out = OUT / (f"{name}-{theme}.png" if theme else f"{name}.png")
                await pg.screenshot(path=str(out), full_page=True)
                shrink(out)
                print(out)
                if name == "three-doors":
                    EDITION_IMAGES.mkdir(exist_ok=True)
                    print(shutil.copyfile(out, EDITION_IMAGES / out.name))
        await b.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(DIAGRAMS)))
