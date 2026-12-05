#!/usr/bin/env python3
"""Make small WebP versions of the exercise images.

    python3 scripts/thumbnails.py [--sizes 120,240,480] [--quality 72]

Output goes to dist/images/<width>/<exercise id>/<n>.webp, plus
dist/images/manifest.json listing every file with its size in bytes.
Needs Pillow.
"""
import argparse
import glob
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="120,240,480", help="comma separated widths in px")
    ap.add_argument("--quality", type=int, default=72)
    args = ap.parse_args()
    widths = [int(w) for w in args.sizes.split(",")]

    out_root = os.path.join(ROOT, "dist", "images")
    manifest = {"widths": widths, "format": "webp", "files": {}}
    sources = sorted(glob.glob(os.path.join(ROOT, "exercises", "*", "*.jpg")))

    for src in sources:
        ex_id = os.path.basename(os.path.dirname(src))
        n = os.path.splitext(os.path.basename(src))[0]
        with Image.open(src) as im:
            im = im.convert("RGB")
            entry = manifest["files"].setdefault(ex_id, {})
            for w in widths:
                h = round(im.height * w / im.width)
                dst_dir = os.path.join(out_root, str(w), ex_id)
                os.makedirs(dst_dir, exist_ok=True)
                dst = os.path.join(dst_dir, n + ".webp")
                im.resize((w, h), Image.LANCZOS).save(dst, "WEBP", quality=args.quality, method=6)
                entry.setdefault(n, {})[str(w)] = os.path.getsize(dst)

    with open(os.path.join(out_root, "manifest.json"), "w") as f:
        json.dump(manifest, f, separators=(",", ":"))
    total = sum(s for ex in manifest["files"].values() for img in ex.values() for s in img.values())
    print(f"{len(sources)} images, {total / 1e6:.1f} MB total in {len(widths)} sizes")


if __name__ == "__main__":
    main()
