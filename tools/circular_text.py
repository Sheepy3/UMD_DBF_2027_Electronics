#!/usr/bin/env python3
"""Place font outlines on a circular baseline and export a KiCad-importable SVG."""
import argparse
import math
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, help="Path to TTF or OTF font")
    parser.add_argument("--text", required=True)
    parser.add_argument("--radius", type=float, required=True, help="Baseline radius in mm")
    parser.add_argument("--size", type=float, default=2, help="Font em size in mm (default 2)")
    parser.add_argument("--spacing", type=float, default=0, help="Extra spacing per glyph in mm")
    parser.add_argument("--angle", type=float, default=0, help="Center angle clockwise from top in degrees")
    parser.add_argument("--bottom", action="store_true", help="Read left to right along bottom arc")
    parser.add_argument("--output", default="circular_text.svg")
    args = parser.parse_args()
    if args.radius <= 0 or args.size <= 0:
        parser.error("radius and size must be positive")
    font = TTFont(args.font)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = args.size / font["head"].unitsPerEm
    names = [cmap.get(ord(ch), ".notdef") for ch in args.text]
    if any(name == ".notdef" for name in names):
        parser.error("font lacks one or more requested characters")
    metrics = font["hmtx"].metrics
    kern = {}
    if "kern" in font:
        for table in font["kern"].kernTables:
            if table.version == 0 and table.coverage & 1:
                kern.update(table.kernTable)
    positions = []
    cursor = 0.0
    for i, name in enumerate(names):
        if i:
            cursor += kern.get((names[i-1], name), 0) * scale + args.spacing
        advance = metrics[name][0] * scale
        positions.append(cursor + advance / 2)
        cursor += advance
    if cursor > 2 * math.pi * args.radius:
        parser.error("text exceeds one full circumference")
    paths = []
    points = []
    from fontTools.pens.boundsPen import BoundsPen
    direction = -1 if args.bottom else 1
    center = math.radians(args.angle + (180 if args.bottom else 0))
    for name, position in zip(names, positions):
        theta = center + direction * (position - cursor / 2) / args.radius
        # SVG coordinates have positive Y downward. Font coordinates have positive Y upward.
        x = args.radius * math.sin(theta)
        y = -args.radius * math.cos(theta)
        rotation = theta + (math.pi if args.bottom else 0)
        c, s = math.cos(rotation), math.sin(rotation)
        advance_units = metrics[name][0]
        a, b, c2, d = scale*c, scale*s, scale*s, -scale*c
        dx = x - a * advance_units / 2
        dy = y - b * advance_units / 2
        transform = (a, b, c2, d, dx, dy)
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(TransformPen(pen, transform))
        commands = pen.getCommands()
        if commands:
            paths.append(f'<path d="{commands}"/>')
        bounds = BoundsPen(glyphs)
        glyphs[name].draw(TransformPen(bounds, transform))
        if bounds.bounds:
            points.append(bounds.bounds)
    if not points:
        parser.error("text has no visible outlines")
    margin = 0.1
    left = min(p[0] for p in points) - margin
    top = min(p[1] for p in points) - margin
    width = max(p[2] for p in points) + margin - left
    height = max(p[3] for p in points) + margin - top
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.6f}mm" '
           f'height="{height:.6f}mm" viewBox="{left:.6f} {top:.6f} {width:.6f} {height:.6f}">\n'
           '<g fill="black" stroke="none">\n' + '\n'.join(paths) + '\n</g>\n</svg>\n')
    Path(args.output).write_text(svg, encoding="utf-8")
    font.close()
    print(f"Wrote {args.output} ({width:.2f} x {height:.2f} mm)")


if __name__ == "__main__":
    main()
