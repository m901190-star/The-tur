#!/usr/bin/env python3
"""Add photos to the Bossier ski archive.

  python3 tools/arch.py <photo> "<the name to show>" [more photo/name pairs...]

Writes assets/arch/<n>.jpg (1600px, for the full-screen view) and
<n>-th.jpg (440px, for the grid), then prints the ARCH rows to paste
into index.html. Orientation from EXIF is applied, so phone photos do
not come out on their side.
"""
import io, json, os, sys
from PIL import Image, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets", "arch")


def next_index():
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for f in os.listdir(OUT):
        if f.endswith(".jpg") and not f.endswith("-th.jpg"):
            try:
                n = max(n, int(os.path.splitext(f)[0]))
            except ValueError:
                pass
    return n + 1


def add(path, name, i):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    big = im.copy()
    big.thumbnail((1600, 1600), Image.LANCZOS)
    big.save(os.path.join(OUT, "%d.jpg" % i), quality=84, optimize=True, progressive=True)
    th = im.copy()
    th.thumbnail((440, 440), Image.LANCZOS)
    th.save(os.path.join(OUT, "%d-th.jpg" % i), quality=82, optimize=True)
    return {"src": "arch/%d.jpg" % i, "poster": "arch/%d-th.jpg" % i, "t": name,
            "ar": round(im.size[0] / float(im.size[1]), 2)}


def main():
    args = sys.argv[1:]
    if len(args) < 2 or len(args) % 2:
        print(__doc__)
        return
    i = next_index()
    rows = []
    for k in range(0, len(args), 2):
        rows.append(add(args[k], args[k + 1], i))
        print("  %s  ->  arch/%d.jpg" % (args[k], i))
        i += 1
    print("\n--- paste into ARCH ---")
    for r in rows:
        print('    {src:"%s", poster:"%s", photo:1, ar:%s, t:"%s"},'
              % (r["src"], r["poster"], r["ar"], r["t"]))


main()
