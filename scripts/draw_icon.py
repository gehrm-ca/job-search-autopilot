#!/usr/bin/env python3
"""Draw the plugin icon (an open door with someone in it), 1024 x 1024 PNG.

  python3 scripts/draw_icon.py <out.png>

A maintainer tool, not part of the plugin: it needs cairocffi (pip install cairocffi). The same picture is committed
as .claude-plugin/icon.png in both editions; Anthropic's directory wants a square PNG of 512 to 2048 pixels.
"""
import math, sys
import cairocffi as cairo

S = 1024
def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
NAVY, DEEP, CREAM, AMBER, GLOW = rgb("18325c"), rgb("10233f"), rgb("fff4dc"), rgb("f2a93b"), rgb("2b4f8a")

def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def draw(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    # a full square of color: the directory rounds the corners itself
    g = cairo.LinearGradient(0, 0, 0, S); g.add_color_stop_rgb(0, *NAVY); g.add_color_stop_rgb(1, *DEEP)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()
    # the doorway: a tall opening with an arched top, lit from inside
    dx, dy, dw, dh = 434, 196, 328, 600
    floor = dy + dh
    # light spilling out across the floor
    c.move_to(dx, floor); c.line_to(dx + dw, floor); c.line_to(dx + dw + 150, S - 86); c.line_to(dx - 250, S - 86); c.close_path()
    lg = cairo.LinearGradient(0, floor, 0, S - 86); lg.add_color_stop_rgba(0, *CREAM, 0.30); lg.add_color_stop_rgba(1, *CREAM, 0.02)
    c.set_source(lg); c.fill()
    c.new_path(); c.move_to(dx, floor); c.line_to(dx, dy + dw / 2)
    c.arc(dx + dw / 2, dy + dw / 2, dw / 2, math.pi, 0); c.line_to(dx + dw, floor); c.close_path()
    c.set_source_rgb(*CREAM); c.fill()
    # the door, swung open toward the viewer on the left
    c.move_to(dx, dy + 150); c.line_to(dx - 176, dy + 214); c.line_to(dx - 176, floor + 62); c.line_to(dx, floor); c.close_path()
    c.set_source_rgb(*AMBER); c.fill()
    c.arc(dx - 134, dy + 440, 15, 0, 2 * math.pi); c.set_source_rgb(*NAVY); c.fill()
    # someone in the doorway, waving you in
    px, head = dx + dw / 2 + 6, dy + 258
    c.arc(px, head, 50, 0, 2 * math.pi); c.set_source_rgb(*NAVY); c.fill()
    rounded(c, px - 74, head + 70, 148, floor - head - 70 + 2, 62); c.set_source_rgb(*NAVY); c.fill()
    c.rectangle(px - 74, floor - 64, 148, 64); c.fill()
    s.write_to_png(path)

draw(sys.argv[1])
