#!/usr/bin/env python3
"""Render the README diagrams to PNG, light and dark: docs/img/how-it-works-{light,dark}.png and one-role-{light,dark}.png.

  python3 guide/render_diagrams.py

Needs Playwright (see guide/README.md) and, for the exact look, the Inter TTFs in guide/fonts/ and the Charter font.
"""
import asyncio
import os
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "img"


def shrink(path):
    """Flat diagrams lose nothing visible at 128 colors, and the files get about 70% smaller (needs Pillow)."""
    try:
        from PIL import Image
    except ImportError:
        return
    im = Image.open(path).convert("RGB")
    im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None,
                                    args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1200, "height": 300}, device_scale_factor=2)
        for name in ("how-it-works", "one-role"):
            for theme in ("light", "dark"):
                await pg.goto((HERE / "diagrams" / f"{name}.html").as_uri() + ("?dark" if theme == "dark" else ""))
                await pg.evaluate("document.fonts.ready")
                await pg.wait_for_timeout(300)
                out = OUT / f"{name}-{theme}.png"
                await pg.screenshot(path=str(out), full_page=True)
                shrink(out)
                print(out)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
