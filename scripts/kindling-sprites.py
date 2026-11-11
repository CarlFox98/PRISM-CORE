#!/usr/bin/env python3
"""
Pack the Blender-rendered Kindling fox into the sprite sheets the set ships.

    blender --background --factory-startup --python blender/kindling_fox.py -- both
    python scripts/kindling-sprites.py

Reads blender/out/<pose>/0001.png ... and writes themes/kindling/fox-<pose>.webp:
every frame in a grid, row by row, scaled to SCALE. kindling-scene.js steps
through a sheet with two transform-only CSS animations (columns on the image,
rows on its wrapper), so playing it never repaints.

The grids, frame sizes and frame rate here MUST match FOX_SPRITES in
kindling-scene.js; this script prints what it wrote so a mismatch is easy to
spot, and refuses to pack a pose with the wrong number of frames.
Needs Pillow with WebP (pip install pillow).
"""
import glob, os, sys
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCALE = 0.8   # Blender renders 2 px per SVG unit; ship 1.6 (the set draws ~1.4-1.6 css px per unit)
POSES = {"sit": (8, 6), "sit-night": (8, 6), "sleep": (6, 4)}          # columns, rows

def main():
    for pose, (cols, rows) in POSES.items():
        frames = sorted(glob.glob(os.path.join(REPO, "blender", "out", pose, "*.png")))
        if len(frames) != cols * rows:
            sys.exit("%s: expected %d frames, found %d (render it first)" % (pose, cols * rows, len(frames)))
        first = Image.open(frames[0])
        fw, fh = round(first.width * SCALE), round(first.height * SCALE)
        sheet = Image.new("RGBA", (fw * cols, fh * rows), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            im = Image.open(f).convert("RGBA")
            if im.size != first.size:
                sys.exit("%s: frame %s is %s, not %s" % (pose, os.path.basename(f), im.size, first.size))
            sheet.paste(im.resize((fw, fh), Image.LANCZOS), ((i % cols) * fw, (i // cols) * fh))
        out = os.path.join(REPO, "themes", "kindling", "fox-%s.webp" % pose)
        sheet.save(out, "WEBP", quality=90, alpha_quality=100, method=6)
        print("%-6s %d x %d frames of %dx%d -> %s (%d KB)" % (pose, cols, rows, fw, fh, os.path.relpath(out, REPO), os.path.getsize(out) // 1024))

if __name__ == "__main__":
    main()
