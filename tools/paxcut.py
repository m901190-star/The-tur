#!/usr/bin/env python3
"""Cut a passenger out of their photo.

  python3 tools/paxcut.py <photo> <slug> [--cx N] [--cy N] [--side N] [--precut]

Writes assets/pax/<slug>.png      — head & shoulders, square, 320px, transparent
        assets/pax/<slug>-full.png — the whole figure, 560px tall, transparent

The head crop is guessed from the top of the silhouette; --cx/--cy/--side
override it in the coordinates of <slug>-full.png's own pixel grid.
"""
import sys, os, argparse
from PIL import Image
from rembg import remove, new_session

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT  = os.path.join(ROOT, "assets", "pax")

def largest_blob(im, keep=0.92):
    """Keep only the figure: drop every blob smaller than `keep` of the biggest."""
    import numpy as np
    from scipy import ndimage
    a = np.array(im)[:, :, 3] > 24
    lab, n = ndimage.label(a)
    if n < 2:
        return im
    sizes = ndimage.sum(a, lab, range(1, n + 1))
    big = sizes.max()
    drop = [i + 1 for i, s in enumerate(sizes) if s < big * keep]
    if not drop:
        return im
    arr = np.array(im)
    mask = np.isin(lab, drop)
    arr[mask] = 0
    return Image.fromarray(arr)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("photo"); ap.add_argument("slug")
    ap.add_argument("--cx", type=int); ap.add_argument("--cy", type=int)
    ap.add_argument("--side", type=int)
    ap.add_argument("--model", default="isnet-general-use",
                    help="u2net_human_seg keeps light clothing that isnet drops")
    ap.add_argument("--precut", action="store_true",
                    help="<photo> is already a cut-out RGBA; skip rembg and the "
                         "speck pass, and just do the crops")
    ap.add_argument("--harden", type=int, default=0, metavar="N",
                    help="drop every pixel under alpha N. Kills the soft halo and "
                         "the translucent smears rembg leaves around a busy "
                         "background. 150 works; 0 is off")
    a = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    src = Image.open(a.photo).convert("RGBA")
    if a.precut:
        cut = src
    else:
        cut = remove(src, session=new_session(a.model),
                     alpha_matting=True, alpha_matting_foreground_threshold=250,
                     alpha_matting_background_threshold=15, alpha_matting_erode_size=8)
        if a.harden:
            import numpy as np
            arr = np.array(cut)
            soft = (arr[:, :, 3] > 0) & (arr[:, :, 3] < a.harden)
            arr[soft] = 0
            cut = Image.fromarray(arr)
            print("  hardened %d semi-transparent px" % soft.sum())
        try:
            cut = largest_blob(cut)
        except Exception as e:
            print("  (speck removal skipped: %s)" % e)
    cut = cut.crop(cut.getbbox())
    W, H = cut.size

    # head & shoulders
    side = a.side or int(H * 0.30)
    if a.cx is None:
        import numpy as np
        band = np.array(cut)[: max(1, int(H * 0.12)), :, 3] > 24
        cols = band.sum(axis=0)
        cx = int((cols * np.arange(W)).sum() / max(1, cols.sum()))
    else:
        cx = a.cx
    cy = a.cy if a.cy is not None else int(side * 0.42)
    box = (cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)
    head = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    head.paste(cut.crop(box), (0, 0))
    head = head.resize((320, 320), Image.LANCZOS)
    head.save(os.path.join(OUT, a.slug + ".png"))

    full = cut.copy()
    full.thumbnail((560, 560), Image.LANCZOS)
    full.save(os.path.join(OUT, a.slug + "-full.png"))

    # head and torso, for the figure that bleeds off a key card
    cw, ch = int(side * 2.0), int(side * 2.7)
    ctop = int(cy - side * 0.62)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    card.paste(cut.crop((cx - cw // 2, ctop, cx + cw // 2, ctop + ch)), (0, 0))
    bb = card.getbbox()
    if bb:
        card = card.crop(bb)
    card.thumbnail((620, 620), Image.LANCZOS)
    card.save(os.path.join(OUT, a.slug + "-card.png"))

    print("%s: figure %dx%d · head box %s · wrote %s.png + %s-full.png %s"
          % (a.slug, W, H, box, a.slug, a.slug, full.size))

main()
