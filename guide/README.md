# The setup guide

`guide.html` is the source of the printable guide in `docs/`. The screenshots use made-up data.

To rebuild after editing:

1. Fonts: download Inter 4 (rsms.me/inter, SIL Open Font License) and put TTF files in `guide/fonts/`: Inter-Regular, Inter-Italic, Inter-Medium, Inter-SemiBold, Inter-Bold, InterDisplay-SemiBold, InterDisplay-Bold. Inter ships as OTF; convert with fontTools (`otf2ttf`) so the PDF embeds TrueType rather than Type 3 fonts, which some readers can't search. The fonts folder is not committed. The three-doors picture uses Figtree and Gabarito instead (both SIL Open Font License, from the npm packages `@fontsource/figtree` and `@fontsource/gabarito`): put the latin 500 and 600 Figtree files and the latin 600 Gabarito file there too, then run `python3 guide/render_diagrams.py three-doors`.
2. `pip install playwright && playwright install chromium`
3. `python3 guide/render.py "docs/Job Search Autopilot - Setup Guide.pdf"`
4. Check it's still 9 pages and nothing spills onto a nearly empty page. A small wording change on the cover can reflow every later page, so look at all of them.

Don't use the `cv11` font feature: it breaks copying the letter "a" out of the PDF.
