# Circular silkscreen text

Install uv, then run from the repository root:

    uv sync
    uv run python tools/circular_text.py --font "C:\Windows\Fonts\arial.ttf" --text "UMD DBF 2027" --radius 12 --size 2 --output logo.svg

The radius is measured to the text baseline. Size is the font em height in mm;
visible capitals are usually shorter. Use `--spacing 0.15` to add 0.15 mm
between glyphs, `--angle 45` to rotate clockwise from the top, and `--bottom`
to place upright text along the lower arc. With `--bottom`, the angle starts
from the bottom. The default is centered at the top. Basic font kerning is
supported. Complex script shaping and ligatures are not applied.

In KiCad's PCB Editor, select F.SilkS or B.SilkS, then use File > Import >
Graphics (or the Import Graphics tool, depending on version) to import the SVG.
Keep the SVG at 1:1 scale. For a reusable footprint, import the graphics in the
Footprint Editor and save the footprint. Check the result in the 3D viewer and
run DRC for your board manufacturer's silkscreen clearance and minimum feature
requirements. Thin strokes and small counters may need a bolder font.
